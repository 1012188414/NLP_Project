"""合并两组已完成的运行，按原始测试预测复核分数并计算配对区间。"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import os
import sys
import tempfile

import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR / "shared"))
import common as C

GROUPS = {
    "coarse": ("ST1_运行结果", "hazard_cat", "product_cat"),
    "fine": ("ST2_运行结果", "hazard", "product"),
}


def read_table(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(required).difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path} 缺列 {sorted(missing)}")
        return list(reader)


def run_folder(root, selected):
    if selected is None:
        return C.latest_run(root)
    if selected == "legacy":
        folder = root
    else:
        if selected in ("", ".", "..") or Path(selected).name != selected:
            raise ValueError("请指定 runs 下的运行 ID，或使用 legacy 指定旧结果")
        folder = root / "runs" / selected
        if not (folder / "complete.json").is_file():
            raise ValueError(f"{folder} 未完成")
    if not (folder / "results.csv").is_file():
        raise FileNotFoundError(folder / "results.csv")
    return folder


def verified_predictions(folder, row, ids, gold):
    path = folder / f"{row['setting']}_test.csv"
    table = read_table(path, ("id", "hazard", "product"))
    by_id = {r["id"]: r for r in table}
    if len(table) != len(by_id) or set(by_id) != set(ids):
        raise ValueError(f"{path} 有重复 ID 或与 manifest 的 test ID 不一致")
    predictions = tuple([by_id[i][target] for i in ids] for target in ("hazard", "product"))
    actual = C.official_score(*gold, *predictions)
    for key, value in actual.items():
        if not math.isclose(float(row[key]), value, rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError(f"{path} 复算 {key}={value}，results.csv 记录为 {row[key]}")
    return predictions


def check_number(row, key, expected, path):
    value = float(row[key])
    if not (math.isclose(value, expected, abs_tol=1e-9, rel_tol=1e-9)
            or math.isnan(value) and math.isnan(expected)):
        raise ValueError(f"{path} 的 {key}={value}，按逐条记录复算为 {expected}")


def verified_sets(folder, manifest, records, targets):
    """同时检查只生成候选、尚未运行 LLM 的设置。"""
    stages = read_table(folder / "candidate_stages.csv", ("setting", "target", "split", "coverage", "size"))
    test = {}
    seen_keys = set()
    for stage in stages:
        name, target, split = (stage[k] for k in ("setting", "target", "split"))
        if split == "dev":
            continue
        key = (name, target, split)
        if key in seen_keys or target not in targets or split not in ("val", "test") or Path(name).name != name:
            raise ValueError(f"{folder}/candidate_stages.csv 含无效或重复条目 {key}")
        seen_keys.add(key)
        path = folder / "sets" / f"{name}_{target}_{split}.json"
        sets = json.loads(path.read_text(encoding="utf-8"))
        ids = manifest["splits"][split]
        if set(sets) != set(ids):
            raise ValueError(f"{path} 的 ID 与 {split} 不一致")
        vocabulary = manifest["label_maps"][target]
        for rid, labels in sets.items():
            if (not isinstance(labels, list) or not labels or len(set(labels)) != len(labels)
                    or any(l not in vocabulary for l in labels) or target in ("hazard", "product") and len(labels) > 20):
                raise ValueError(f"{path} 的 {rid} 含无效候选")
        stats = C.candidate_stats([sets[i] for i in ids], [records[i][target] for i in ids], vocabulary)
        for col in ("size", "coverage", "coverage_seen"):
            check_number(stage, col, stats[col], path)
        if split == "test":
            test[name, target] = (sets, stage)
    if any((name, target, other) not in seen_keys
           for name, _, _ in seen_keys for target in targets for other in ("val", "test")):
        raise ValueError(f"{folder} 缺少一个设置的目标或划分")
    return test


def verify_inference(folder, row, predictions, targets, ids, candidates):
    if row["cand_set"] == "top1":
        return
    name = row["setting"]
    path = folder / f"{name}_logs.jsonl"
    with path.open(encoding="utf-8") as stream:
        logs = [json.loads(line) for line in stream]
    indexed = {(r["id"], r["target"]): r for r in logs}
    if len(logs) != len(indexed) or len(logs) != len(ids) * len(targets):
        raise ValueError(f"{path} 有重复或缺失的样本/目标")
    for target, predicted, col in zip(targets, predictions, ("hazard", "product")):
        sets, st = candidates[name, target]
        columns = {f"size_{col}": "size", f"cov_{col}": "coverage", f"cov_seen_{col}": "coverage_seen"}
        if target == col:  # ST2 的 cov_* 为截断前，cov20_* 为最终实际候选。
            columns.update({f"cov_{col}": "pre_coverage", f"cov_seen_{col}": "pre_coverage_seen",
                            f"cov20_{col}": "coverage_seen", f"cov20_all_{col}": "coverage"})
        for key, stage_key in columns.items():
            check_number(row, key, float(st[stage_key]), path)
        for rid, pred in zip(ids, predicted):
            log = indexed.get((rid, target))
            if (log is None or pred not in sets[rid] or log["prediction"] != pred
                    or log["n_candidates"] != len(sets[rid])):
                raise ValueError(f"{path} 中 {rid}/{target} 的候选、预测与日志不一致")
    summary = C.llm_summary(logs)
    for col in ("llm_calls", "prompt_tokens", "fallback_rate", "rank1_rate"):
        check_number(row, col, summary[col], path)


def verify_handoff(project_dir, folders):
    """正式交工时检查两组使用同一划分，且细组确实读取所选粗组批次的类别预测。"""
    expected = hashlib.sha256((project_dir / "shared" / "data_manifest.json").read_bytes()).hexdigest()
    configs = {}
    for task, folder in folders.items():
        config = json.loads((folder / "run_config.json").read_text(encoding="utf-8"))
        if config["manifest_sha256"] != expected:
            raise ValueError(f"{folder} 的划分或词表与本次交工不一致")
        configs[task] = config
    for clf in ("tfidf", "deberta"):
        if configs["fine"]["cat_sources"].get(clf) != "A":
            raise ValueError(f"正式 ST2 {clf} 未使用粗粒度组的类别概率")
        for target in C.CAT_TARGETS:
            for split in C.CAT_SPLITS:
                a = C.probs_path(folders["coarse"] / "probs", clf, target, split)
                b = C.probs_path(folders["fine"] / "probs", clf + "_cat_used", target, split)
                if not np.array_equal(np.load(a, allow_pickle=False), np.load(b, allow_pickle=False)):
                    raise ValueError(f"跨组概率不一致：{a} 与 {b}，请核对所选运行批次")


def merge(project_dir, selections, output_dir, require_complete=False):
    manifest = C.load_manifest(project_dir / "shared" / "data_manifest.json")
    records = C.load_records(project_dir / "data")
    ids = manifest["splits"]["test"]
    duplicate = C.training_title_matches(records, manifest["splits"]["train"], ids)
    distinct_rows = [i for i, match in enumerate(duplicate) if not match]
    results, comparisons, statuses, folders, overlap_rows = [], [], [], {}, []
    for task, (group, hazard, product) in GROUPS.items():
        root = project_dir / group
        folder = run_folder(root, selections.get(task))
        planned = sorted({setting for pair in C.EXPERIMENT_PAIRS[task] for setting in pair})
        run_id = "legacy" if folder == root else (folder.name if folder else "")
        status_map, predictions = {}, {}
        if folder:
            folders[task] = folder
            gold = ([records[i][hazard] for i in ids], [records[i][product] for i in ids])
            candidates = verified_sets(folder, manifest, records, (hazard, product)) if folder != root else {}
            score_cols = ("task", "setting", "score", "f1_hazard", "f1_product",
                          "f1_product_uncond", "n_hazard_correct")
            for row in read_table(folder / "results.csv", score_cols):
                name = row["setting"]
                if row["task"] != task or not name or Path(name).name != name or name in predictions:
                    raise ValueError(f"{folder}/results.csv 的任务或设置无效：{row['task']}/{name}")
                predictions[name] = verified_predictions(folder, row, ids, gold)
                if distinct_rows:
                    unique_score = C.official_score(*([values[i] for i in distinct_rows]
                                                      for values in (*gold, *predictions[name])))
                    overlap_rows.append(dict(task=task, run_id=run_id, setting=name, n_all=len(ids),
                                             n_overlap=sum(duplicate), n_disjoint=len(distinct_rows), **unique_score))
                if folder != root:
                    verify_inference(folder, row, predictions[name], (hazard, product), ids, candidates)
                results.append({col: row.get(col, "NA") for col in C.RESULT_COLUMNS})
            status_path = folder / "run_status.csv"
            if status_path.exists():
                for row in read_table(status_path, ("setting", "status")):
                    if row["setting"] in status_map:
                        raise ValueError(f"{status_path} 有重复设置 {row['setting']}")
                    status_map[row["setting"]] = row["status"]
                    if row["status"] in ("pending_llm", "candidate_diagnostic") and any(
                            (row["setting"], t) not in candidates for t in (hazard, product)):
                        raise ValueError(f"{status_path} 中 {row['setting']} 缺少待推理的候选")
                reported = {s for s, state in status_map.items() if state == "completed"}
                if reported != set(predictions):
                    raise ValueError(f"{status_path} 的 completed 设置与 results.csv 不一致")
            elif folder != root:
                raise FileNotFoundError(status_path)
            for a, b in C.EXPERIMENT_PAIRS[task]:
                if a in predictions and b in predictions:
                    stats = C.paired_bootstrap(*gold, predictions[a], predictions[b])
                    stats["fraction_delta_le_zero"] = stats.pop("p_value")
                    comparisons.append(dict(task=task, run_id=run_id, a=a, b=b, **stats))
        for name in sorted(set(planned) | set(predictions) | set(status_map)):
            default = "completed" if name in predictions else "not_run"
            statuses.append(dict(task=task, run_id=run_id, setting=name,
                                 status=status_map.get(name, default)))
        missing = set(planned).difference(predictions)
        if require_complete and missing:
            raise ValueError(f"{group}/{run_id} 待完成：{', '.join(sorted(missing))}")
        print(f"{group}/{run_id or '未运行'}：{len(predictions)} 项预测通过复核，{len(missing)} 项待跑")
    if not results:
        raise ValueError("两组都没有已完成的预测")
    if require_complete:
        verify_handoff(project_dir, folders)
    tables = (
        ("final_ablation.csv", C.RESULT_COLUMNS, results),
        ("bootstrap_ci.csv", ("task", "run_id", "a", "b", "delta", "ci_low", "ci_high", "fraction_delta_le_zero", "n_boot"), comparisons),
        ("run_status.csv", ("task", "run_id", "setting", "status"), statuses),
        ("title_overlap.csv", ("task", "run_id", "setting", "n_all", "n_overlap", "n_disjoint",
                               "score", "f1_hazard", "f1_product", "n_hazard_correct", "f1_product_uncond"), overlap_rows),
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_dir) as temp:
        for name, columns, rows in tables:
            with (Path(temp) / name).open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows)
        for name, _, _ in tables:
            os.replace(Path(temp) / name, output_dir / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--st1-run", metavar="ID", help="ST1 运行 ID，默认取最新成功批次")
    parser.add_argument("--st2-run", metavar="ID", help="ST2 运行 ID，默认取最新成功批次")
    parser.add_argument("--require-complete", action="store_true", help="主表与参考设置须已全部生成预测")
    args = parser.parse_args()
    merge(PROJECT_DIR, {"coarse": args.st1_run, "fine": args.st2_run},
          PROJECT_DIR / "final", args.require_complete)
