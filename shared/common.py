"""A/B 两组共用的工具：数据读取、概率文件、温度缩放、conformal、示例检索、prompt、
LLM 推理、官方评分、bootstrap 置信区间、结果表。

两组的 notebook 都只从这里 import，不各自重写；修改本文件前在组群里说一声。

典型用法（ST2 为例，ST1 把 target 换成 hazard_cat / product_cat 即可）::

    import sys; sys.path.append("shared")
    import common as C

    manifest = C.load_manifest("shared/data_manifest.json")
    records = C.load_records("data")
    test_ids = manifest["splits"]["test"]

    probs = C.load_probs("ST2_运行结果/probs/tfidf_hazard_test.npy", manifest, "test", "hazard")
    q = C.conformal_threshold(C.calibration_scores(p_val, y_val), alpha=0.05)
    cands = C.ranked_candidates(probs, C.prediction_mask(probs, q), C.label_names(manifest, "hazard"), top_k=20)

    index = C.RetrievalIndex(records, manifest["splits"]["train"], test_ids, method="tfidf")
    retriever = C.DemoRetriever(index, "hazard")
    runner = C.VLLMRunner()                    # 需要 GPU + vllm
    preds, logs = C.cicle_predict(test_ids, records, dict(zip(test_ids, cands)), retriever, runner, "hazard")

固定设置见 shared/fixed_settings.md。
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable, Sequence
from uuid import uuid4

import numpy as np

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

SEED = 42
MODEL_REVISIONS = {
    "intfloat/e5-base-v2": "f52bf8ec8c7124536f0efb74aca902b2995e5bcd",
    "microsoft/deberta-v3-base": "8ccc9b6f36199bec6961081d44eb72fb3f7353f3",
    "meta-llama/Llama-3.1-8B-Instruct": "0e9e39f249a16976918f6564b8830bc894c89659",
}
TARGETS = ("hazard_cat", "product_cat", "hazard", "product")
CSV_COLUMNS = {"hazard_cat": "hazard-category", "product_cat": "product-category",
               "hazard": "hazard", "product": "product"}
CSV_FILES = {"train": "incidents_train.csv", "val": "incidents_valid.csv", "test": "incidents_test.csv"}
PROMPT_NOUN = {"hazard_cat": "hazard", "hazard": "hazard", "product_cat": "product", "product": "product"}

# 两组统一的 prompt，与 ST2 notebook 保持一致；不要各自修改。
PROMPT_TEMPLATE = (
    "We are looking for food {noun}s in texts. Here are some labeled examples sorted from most "
    "probable to least probable:\n\n{examples}\n\nPlease predict the correct class for the following "
    "sample. Only provide the class label.\n\n\"{title}\" => "
)

# results.csv 的统一列名。ST1 中 hazard / product 指 hazard_cat / product_cat。
RESULT_COLUMNS = (
    "task", "setting", "base_clf", "retrieval", "cand_set", "cat_source", "seed",
    "score", "f1_hazard", "f1_product", "f1_product_uncond", "n_hazard_correct",
    "cov_hazard", "cov_product", "cov_seen_hazard", "cov_seen_product",
    "cov20_hazard", "cov20_product", "size_hazard", "size_product",
    "prompt_tokens", "llm_calls", "fallback_rate", "rank1_rate", "llm_seconds",
    "cov20_all_hazard", "cov20_all_product",
)

FALLBACK_REASONS = ("invalid_llm_output", "context_limit")

# TF-IDF + LR 调参版的统一设置（A 组类别分类器、B 组细粒度和自训类别分类器都用这一套）
TFIDF_TUNED = {"ngram_range": (1, 2), "sublinear_tf": True, "min_df": 2}
LR_GRID = {"C": (3, 10, 30, 100), "class_weight": (None, "balanced")}
LR_TUNED_SOLVER = {"solver": "lbfgs", "max_iter": 300}
# 原版配置（v1 / CICLe 复现）：默认 TF-IDF + saga，不做温度缩放
LR_ORIG_SOLVER = {"solver": "saga", "max_iter": 200, "tol": 1e-3}


# ---------------------------------------------------------------------------
# 数据与划分
# ---------------------------------------------------------------------------

def load_manifest(path: str | Path) -> dict:
    """读取 B 组生成的 data_manifest.json，并检查结构。"""
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("seed", "splits", "label_maps", "hierarchy", "parent_weights"):
        if key not in manifest:
            raise KeyError(f"data_manifest 缺少 {key}")
    for split in ("train", "dev", "val", "test", "val_a", "val_b"):
        if split not in manifest["splits"]:
            raise KeyError(f"data_manifest.splits 缺少 {split}")
    for target in TARGETS:
        lookup = manifest["label_maps"][target]
        if sorted(lookup.values()) != list(range(len(lookup))):
            raise ValueError(f"label_maps[{target}] 的列号不连续")
    return manifest


def load_records(csv_dir: str | Path) -> dict[str, dict]:
    """读取三份官方 CSV，返回 {id: record}。id 规则与 ST2 notebook 相同：'<split>:<原行号>'。"""
    csv_dir = Path(csv_dir)
    records = {}
    for split, filename in CSV_FILES.items():
        with (csv_dir / filename).open(encoding="utf-8-sig", newline="") as stream:
            for line in csv.DictReader(stream):
                rid = f"{split}:{line['']}"
                if rid in records:
                    raise ValueError(f"重复的样本 id {rid}")
                record = {target: line[col] for target, col in CSV_COLUMNS.items()}
                record.update(id=rid, title=line["title"])
                records[rid] = record
    return records


def split_rows(records: dict, manifest: dict, split: str) -> list[dict]:
    """按 manifest 的顺序取出某个划分的样本。所有概率矩阵的行都按这个顺序。"""
    return [records[rid] for rid in manifest["splits"][split]]


def label_names(manifest: dict, target: str) -> list[str]:
    """按列号排列的标签名，对应概率矩阵的列。"""
    lookup = manifest["label_maps"][target]
    names = [None] * len(lookup)
    for name, col in lookup.items():
        names[col] = name
    return names


def label_indices(rows: Sequence[dict], manifest: dict, target: str) -> np.ndarray:
    """真实标签的列号；训练集里没出现过的标签记为 -1。"""
    lookup = manifest["label_maps"][target]
    return np.array([lookup.get(r[target], -1) for r in rows], dtype=int)


# ---------------------------------------------------------------------------
# 概率文件（对接格式）
# ---------------------------------------------------------------------------

def probs_path(root: str | Path, clf: str, target: str, split: str) -> Path:
    """例如 shared/cat_probs/tfidf_hazard_cat_test.npy。"""
    return Path(root) / f"{clf}_{target}_{split}.npy"


def check_probs(array, manifest: dict, split: str, target: str) -> np.ndarray:
    values = np.asarray(array, dtype=np.float32)
    shape = (len(manifest["splits"][split]), len(manifest["label_maps"][target]))
    if values.shape != shape:
        raise ValueError(f"{target}/{split} 概率形状 {values.shape}，应为 {shape}")
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError(f"{target}/{split} 概率含负数或非有限值")
    if not np.allclose(values.sum(axis=1), 1.0, atol=1e-4):
        raise ValueError(f"{target}/{split} 概率每行和不为 1")
    return values


def save_probs(path: str | Path, array, manifest: dict, split: str, target: str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, check_probs(array, manifest, split, target))
    return path


def load_probs(path: str | Path, manifest: dict, split: str, target: str) -> np.ndarray:
    return check_probs(np.load(path, allow_pickle=False), manifest, split, target)


CAT_TARGETS = ("hazard_cat", "product_cat")
CAT_SPLITS = ("dev", "val", "test")


def _atomic_json(path: Path, data) -> Path:
    """在目标所在目录完成写入后一次替换，读者始终看到完整 JSON。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        with temporary.open("x", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def _cat_layout(manifest: dict) -> dict:
    return {"seed": manifest["seed"],
            "splits": {s: manifest["splits"][s] for s in ("train", *CAT_SPLITS)},
            "label_order": {t: label_names(manifest, t) for t in CAT_TARGETS}}


def _component(value: str) -> str:
    if not isinstance(value, str) or not value or value in (".", "..") or Path(value).name != value:
        raise ValueError(f"需要单个文件名，得到 {value!r}")
    return value


def publish_cat_probs(root: str | Path, clf: str, probs_by_target_split: dict, manifest: dict) -> Path:
    """原子发布同一分类器的六个矩阵；返回可单独保留的版本文件。"""
    root = Path(root)
    clf = _component(clf)
    wanted = {(t, s) for t in CAT_TARGETS for s in CAT_SPLITS}
    if set(probs_by_target_split) != wanted:
        raise ValueError(f"{clf} 的类别概率需要两个目标的 dev、val、test 六个矩阵")
    arrays = {f"{t}_{s}": check_probs(probs_by_target_split[t, s], manifest, s, t)
              for t in CAT_TARGETS for s in CAT_SPLITS}
    meta = {"format": 1, "clf": clf, "layout": _cat_layout(manifest),
            "sha256": {k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in arrays.items()}}
    folder = root / "versions"
    folder.mkdir(parents=True, exist_ok=True)
    version = folder / f"{clf}-{uuid4().hex}.npz"
    with version.open("xb") as f:
        try:
            np.savez_compressed(f, metadata=json.dumps(meta, ensure_ascii=False), **arrays)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            version.unlink(missing_ok=True)
            raise
    _atomic_json(root / f"{clf}.latest.json", {"file": version.name})
    return version


def _load_cat_source(root: Path, clf: str, manifest: dict) -> dict | None:
    # 只解析一次指针；另一组可以同时发布下一版，下面始终读同一个版本文件。
    pointer = root / f"{clf}.latest.json"
    if pointer.is_file():
        filename = _component(json.loads(pointer.read_text(encoding="utf-8"))["file"])
        path = root / "versions" / filename
        with np.load(path, allow_pickle=False) as bundle:
            meta = json.loads(str(bundle["metadata"].item()))
            if meta["format"] != 1 or meta["clf"] != clf or meta["layout"] != _cat_layout(manifest):
                raise ValueError(f"{path} 的分类器、样本顺序或标签列与当前 manifest 不一致")
            probs = {t: {} for t in CAT_TARGETS}
            for target in CAT_TARGETS:
                for split in CAT_SPLITS:
                    name = f"{target}_{split}"
                    data = bundle[name]
                    if data.dtype != np.float32 or hashlib.sha256(data.tobytes()).hexdigest() != meta["sha256"][name]:
                        raise ValueError(f"{path} 中 {name} 的概率内容校验失败")
                    probs[target][split] = check_probs(data, manifest, split, target)
        return probs

    # 旧版六个裸数组没有行/列身份；检测读取期间的改写，禁止混用不同来源。
    paths = {(t, s): probs_path(root, clf, t, s) for t in CAT_TARGETS for s in CAT_SPLITS}
    present = {k: p for k, p in paths.items() if p.is_file()}
    if not present:
        return None
    if len(present) != len(paths):
        missing = [str(p) for k, p in paths.items() if k not in present]
        raise FileNotFoundError(f"{clf} 的旧版类别概率只交了一部分，缺少 {missing}")

    def stamps():
        return [(st.st_ino, st.st_size, st.st_mtime_ns) for st in (p.stat() for p in paths.values())]

    before = stamps()
    probs = {t: {s: load_probs(paths[t, s], manifest, s, t) for s in CAT_SPLITS} for t in CAT_TARGETS}
    if stamps() != before:
        raise RuntimeError(f"读取期间 {root} 的旧版概率发生变化，请在发布完毕后重试")
    return probs


def resolve_cat_probs(manifest: dict, clf: str, shared_dir: str | Path = "shared/cat_probs",
                      fallback_dir: str | Path | None = None, source: str = "auto") -> tuple[dict, str]:
    """取类别概率：A 组交付的 shared/cat_probs，或 B 组自训的备用版本（格式完全相同）。

    source="auto"：优先读取 A 组签发的版本，否则兼容原有六个矩阵（2 个类别 × dev/val/test）；
                   A 组完整缺席时才选 B。新版本记录有序 ID、标签列与内容校验值。已交付的
                   旧版只有裸矩阵，支持形状和概率检查，无法从旧文件还原行、列身份。
    source="A"：必须用 A 组的，缺文件就报错。
    source="B_self"：只用备用版本。
    A 组文件存在但格式不对时一律报错，不会悄悄退回备用版本。
    返回 ({target: {split: probs}}, 实际来源 "A" 或 "B_self")。
    """
    if source not in ("auto", "A", "B_self"):
        raise ValueError("source 只能是 auto、A 或 B_self")
    clf = _component(clf)
    if source != "B_self":
        probs = _load_cat_source(Path(shared_dir), clf, manifest)
        if probs is not None:
            return probs, "A"
        if source == "A":
            raise FileNotFoundError(f"{shared_dir} 中没有 A 组的 {clf} 类别概率")
    if fallback_dir is None:
        raise ValueError("使用备用类别概率时需要给出 fallback_dir")
    probs = _load_cat_source(Path(fallback_dir), clf, manifest)
    if probs is None:
        raise FileNotFoundError(f"{fallback_dir} 中没有 B 组的 {clf} 类别概率")
    return probs, "B_self"


# ---------------------------------------------------------------------------
# 温度缩放（LR 和 DeBERTa 共用）
# ---------------------------------------------------------------------------

def _log_softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    return z - np.log(np.exp(z).sum(axis=1, keepdims=True))


def apply_temperature(scores: np.ndarray, temperature: float, from_probs: bool = True) -> np.ndarray:
    """scores 是概率（from_probs=True，例如 LR 的 predict_proba）或 logits。"""
    z = np.log(np.clip(scores, 1e-12, None)) if from_probs else np.asarray(scores, dtype=np.float64)
    return np.exp(_log_softmax(z / temperature))


def fit_temperature(scores: np.ndarray, y: np.ndarray, from_probs: bool = True) -> float:
    """在 dev 上最小化 NLL 求温度；y 中的 -1（未见标签）不参与拟合。"""
    known = np.asarray(y) >= 0
    if not known.any():
        raise ValueError("没有可用于拟合温度的样本")
    z = np.log(np.clip(scores, 1e-12, None)) if from_probs else np.asarray(scores, dtype=np.float64)
    z, target = z[known], np.asarray(y)[known]

    def nll(log_t):
        logp = _log_softmax(z / math.exp(log_t))
        return -logp[np.arange(len(target)), target].mean()

    try:
        from scipy.optimize import minimize_scalar
        return float(math.exp(minimize_scalar(nll, bounds=(-3, 3), method="bounded").x))
    except ImportError:
        grid = np.linspace(-3, 3, 601)
        return float(math.exp(grid[int(np.argmin([nll(g) for g in grid]))]))


# ---------------------------------------------------------------------------
# DeBERTa 多头分类器（两组共用，需要 torch + transformers）
# ---------------------------------------------------------------------------

DEBERTA_DEFAULTS = dict(encoder="microsoft/deberta-v3-base", lr_encoder=2e-5, lr_head=1e-3, warmup=0.1,
                        epochs=15, patience=3, batch_size=16, max_length=128, weight_decay=0.01,
                        use_fast_tokenizer=False)


def train_encoder_heads(rows: dict, labels: dict, num_labels: dict, seed: int = SEED, config: dict | None = None,
                        eval_splits: Sequence[str] = ("dev", "val", "test"), checkpoint_dir: str | Path | None = None,
                        log: Callable = print) -> tuple[dict, dict]:
    """一个编码器 + 每个 target 一个分类头（如 A 组 2 个类别头，B 组 2 个细粒度头 + 2 个类别头）。

    rows：{split: [record]}，至少含 train 和 eval_splits；labels：{(target, split): 列号数组，-1 为未见}；
    num_labels：{target: 类别数}。编码器与分类头分开设学习率，linear warmup，按 dev 的平均 NLL 早停，
    每个头在 dev 上单独做温度缩放。返回 ({(target, split): 概率}, 训练信息)。
    """
    import copy
    import random
    import torch
    from torch import nn
    from torch.nn import functional as F
    from torch.utils.data import DataLoader
    from transformers import AutoModel, AutoTokenizer, get_linear_schedule_with_warmup

    cfg = dict(DEBERTA_DEFAULTS, **(config or {}))
    cfg.setdefault("revision", MODEL_REVISIONS.get(cfg["encoder"]))
    targets = list(num_labels)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(cfg["encoder"], revision=cfg["revision"], use_fast=cfg["use_fast_tokenizer"])

    class MultiHead(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = AutoModel.from_pretrained(cfg["encoder"], revision=cfg["revision"]).float()
            hidden = self.encoder.config.hidden_size
            self.dropout = nn.Dropout(getattr(self.encoder.config, "hidden_dropout_prob", 0.1))
            self.heads = nn.ModuleDict({t: nn.Linear(hidden, num_labels[t]) for t in targets})

        def forward(self, tokens):
            summary = self.dropout(self.encoder(**tokens).last_hidden_state[:, 0])
            return {t: head(summary) for t, head in self.heads.items()}

    model = MultiHead().to(device)

    def items(split):
        return [(r["title"], {t: int(labels[t, split][i]) for t in targets}) for i, r in enumerate(rows[split])]

    def collate(batch):
        tokens = tokenizer([title for title, _ in batch], padding=True, truncation=True,
                           max_length=cfg["max_length"], return_tensors="pt")
        return tokens, {t: torch.tensor([y[t] for _, y in batch]) for t in targets}

    loader = DataLoader(items("train"), batch_size=cfg["batch_size"], shuffle=True, collate_fn=collate,
                        generator=torch.Generator().manual_seed(seed))
    eval_loaders = {s: DataLoader(items(s), batch_size=64, collate_fn=collate) for s in eval_splits}
    weights = {}
    for t in targets:
        counts = np.bincount(labels[t, "train"], minlength=num_labels[t])
        if (counts == 0).any():
            raise ValueError(f"{t} 有训练集里没有样本的类别，检查 label_maps")
        weights[t] = torch.tensor(1 / np.sqrt(counts), dtype=torch.float32, device=device)
    optimizer = torch.optim.AdamW([{"params": model.encoder.parameters(), "lr": cfg["lr_encoder"]},
                                   {"params": model.heads.parameters(), "lr": cfg["lr_head"]}],
                                  weight_decay=cfg["weight_decay"])
    total = cfg["epochs"] * len(loader)
    scheduler = get_linear_schedule_with_warmup(optimizer, int(cfg["warmup"] * total), total)

    def logits_for(split):
        model.eval()
        out = {t: [] for t in targets}
        with torch.inference_mode():
            for tokens, _ in eval_loaders[split]:
                logits = model({k: v.to(device) for k, v in tokens.items()})
                for t in targets:
                    out[t].append(logits[t].float().cpu().numpy())
        return {t: np.concatenate(v) for t, v in out.items()}

    def dev_nll(logits):
        values = []
        for t in targets:
            y = labels[t, "dev"]
            known = y >= 0
            logp = _log_softmax(logits[t][known].astype(np.float64))
            values.append(-logp[np.arange(known.sum()), y[known]].mean())
        return float(np.mean(values))

    best, best_state, best_epoch, stale = float("inf"), None, 0, 0
    for epoch in range(1, cfg["epochs"] + 1):
        model.train()
        for tokens, batch_targets in loader:
            optimizer.zero_grad(set_to_none=True)
            logits = model({k: v.to(device) for k, v in tokens.items()})
            loss = torch.stack([F.cross_entropy(logits[t], batch_targets[t].to(device), weight=weights[t])
                                for t in targets]).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
        nll = dev_nll(logits_for("dev"))
        log(f"seed {seed} epoch {epoch} dev NLL {nll:.4f}")
        if not np.isfinite(nll):
            raise RuntimeError("dev NLL 不是有限值")
        if nll < best:
            best, best_epoch, stale = nll, epoch, 0
            best_state = copy.deepcopy({k: v.detach().cpu() for k, v in model.state_dict().items()})
        else:
            stale += 1
            if stale >= cfg["patience"]:
                break
    model.load_state_dict(best_state)
    logits = {s: logits_for(s) for s in eval_splits}
    temps = {t: fit_temperature(logits["dev"][t], labels[t, "dev"], from_probs=False) for t in targets}
    probs = {(t, s): apply_temperature(logits[s][t], temps[t], from_probs=False)
             for t in targets for s in eval_splits}
    if checkpoint_dir:
        path = Path(checkpoint_dir) / f"seed{seed}"
        path.mkdir(parents=True, exist_ok=True)
        model.encoder.save_pretrained(path)
        tokenizer.save_pretrained(path)
        torch.save(model.heads.state_dict(), path / "heads.pt")
    meta = dict(seed=seed, best_epoch=best_epoch, best_dev_nll=best, temperature=temps, device=device,
                checkpoint=str(path.resolve()) if checkpoint_dir else None, **cfg)
    return probs, meta


# ---------------------------------------------------------------------------
# Conformal 与候选集
# ---------------------------------------------------------------------------

def conformal_threshold(scores: Iterable[float], alpha: float = 0.05) -> float:
    """有限样本分位数 ceil((n+1)(1-alpha))；排名超出 n 时返回 +inf。"""
    scores = np.asarray(list(scores) if not isinstance(scores, np.ndarray) else scores, dtype=np.float64)
    if scores.ndim != 1 or scores.size == 0 or np.isnan(scores).any():
        raise ValueError("需要非空且不含 NaN 的一维分数")
    if not 0 < alpha < 1:
        raise ValueError("alpha 必须在 (0, 1) 内")
    rank = math.ceil((scores.size + 1) * (1 - alpha))
    if rank > scores.size:
        return float("inf")
    return float(np.partition(scores, rank - 1)[rank - 1])


def calibration_scores(probs: np.ndarray, y: np.ndarray, allowed: np.ndarray | None = None,
                       seen_only: bool = True) -> np.ndarray:
    """非一致性分数 1 - p(真实标签)。

    seen_only=True（固定设置）：真实标签不在训练词表里的样本不参与校准，
    保证的是 P(y ∈ C | y 在训练词表中) ≥ 1 - alpha。seen_only=False 时这些样本记为 +inf。
    allowed（如层级门控的布尔矩阵）把真实标签被排除的样本记为 +inf。
    """
    y = np.asarray(y, dtype=int)
    known = y >= 0
    scores = np.full(len(y), np.inf)
    rows = np.flatnonzero(known)
    scores[rows] = 1.0 - probs[rows, y[rows]]
    if allowed is not None:
        excluded = rows[~allowed[rows, y[rows]]]
        scores[excluded] = np.inf
    return scores[known] if seen_only else scores


def prediction_mask(probs: np.ndarray, threshold: float) -> np.ndarray:
    return 1.0 - probs <= threshold


def ranked_candidates(probs: np.ndarray, mask: np.ndarray, names: Sequence[str],
                      top_k: int | None = None, empty_to_top1: bool = True) -> list[list[str]]:
    """每行的候选标签，按概率从高到低排列（并列时按列号）。

    空集按 CICLe 规则退回概率最高的一类；top_k 为候选预算（ST2 统一 20）。
    """
    if probs.ndim != 2 or mask.shape != probs.shape or probs.shape[1] != len(names):
        raise ValueError("概率矩阵、候选掩码和标签列不匹配")
    out = []
    for row, keep in zip(probs, mask):
        idx = np.flatnonzero(keep)
        if idx.size == 0 and empty_to_top1:
            idx = np.array([int(np.argmax(row))])
        order = idx[np.argsort(-row[idx], kind="stable")][:top_k]
        out.append([names[i] for i in order])
    return out


def candidate_stats(candidates: Sequence[Sequence[str]], gold: Sequence[str],
                    vocabulary: Iterable[str]) -> dict:
    """coverage（全部样本）、coverage_seen（只算训练词表里的标签）、平均集合大小。"""
    if len(candidates) != len(gold):
        raise ValueError("候选集与真实标签的样本数不一致")
    vocab = set(vocabulary)
    hits = [g in set(c) for c, g in zip(candidates, gold)]
    seen = [g in vocab for g in gold]
    n_seen = sum(seen)
    return {
        "n": len(gold),
        "seen": n_seen,
        "coverage": sum(hits) / len(gold),
        "coverage_seen": sum(h for h, s in zip(hits, seen) if s) / n_seen if n_seen else float("nan"),
        "size": float(np.mean([len(c) for c in candidates])),
    }


def coverage_at_k(scores: np.ndarray, y: np.ndarray, k: int = 20, seen_only: bool = True,
                  allowed: np.ndarray | None = None) -> float:
    """按 scores 排序后前 k 个里包含正确答案的比例（coverage@k）。

    scores 可以是概率或排序分数；硬门控可传入 allowed，被排除的真值记为未命中。
    seen_only=False 时分母是全部样本，未见标签算未命中。
    """
    y = np.asarray(y, dtype=int)
    known = y >= 0
    if allowed is not None:
        scores = np.where(allowed, scores, -np.inf)
    top = np.argsort(-scores, axis=1, kind="stable")[:, :k]
    hit = np.zeros(len(y), dtype=bool)
    hit[known] = (top[known] == y[known, None]).any(axis=1)
    if allowed is not None:
        hit[known] &= allowed[np.flatnonzero(known), y[known]]
    return float(hit[known].mean() if seen_only else hit.mean())


# ---------------------------------------------------------------------------
# 示例检索
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Demo:
    id: str
    title: str
    label: str
    similarity: float


def _normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def training_title_matches(records: dict, train_ids: Sequence[str], query_ids: Sequence[str]) -> list[bool]:
    titles = {_normalize_title(records[i]["title"]) for i in train_ids}
    return [_normalize_title(records[i]["title"]) in titles for i in query_ids]


class RetrievalIndex:
    """在训练集标题上建索引，为查询样本算相似度。

    method="tfidf"：TF-IDF 只在训练集上拟合，余弦相似度。
    method="dense"：句向量（默认 intfloat/e5-base-v2）。E5 前缀：
        e5_prefix="symmetric"（固定设置）两边都加 "query: "；"asymmetric" 为 query/passage。
        模型名不含 "e5"（例如本地路径改了名字）时，用 query_prefix / passage_prefix 显式指定。
    revision：HuggingFace 上的模型版本（commit hash），用来固定 E5 版本。
    encoder 参数可以传入已加载的 SentenceTransformer（或任何有 encode 方法的对象）。
    """

    def __init__(self, records: dict, train_ids: Sequence[str], query_ids: Sequence[str],
                 method: str = "tfidf", dense_model: str = "intfloat/e5-base-v2",
                 e5_prefix: str = "symmetric", device: str = "cpu", encoder=None,
                 batch_size: int = 64, revision: str | None = None,
                 query_prefix: str | None = None, passage_prefix: str | None = None):
        self.records = records
        self.train_ids = list(train_ids)
        self.query_pos = {rid: i for i, rid in enumerate(query_ids)}
        train_titles = [records[r]["title"] for r in self.train_ids]
        query_titles = [records[r]["title"] for r in query_ids]
        self.method = method
        if method == "tfidf":
            from sklearn.feature_extraction.text import TfidfVectorizer
            vectorizer = TfidfVectorizer()
            self.train = vectorizer.fit_transform(train_titles)
            self.query = vectorizer.transform(query_titles)
        elif method == "dense":
            if encoder is None:
                from sentence_transformers import SentenceTransformer
                encoder = SentenceTransformer(dense_model, device=device, revision=revision or MODEL_REVISIONS.get(dense_model))
            is_e5 = "e5" in dense_model.lower()
            if e5_prefix not in ("symmetric", "asymmetric"):
                raise ValueError("e5_prefix 只能是 symmetric 或 asymmetric")
            q_prefix = "query: " if is_e5 else ""
            p_prefix = ("query: " if e5_prefix == "symmetric" else "passage: ") if is_e5 else ""
            if query_prefix is not None:
                q_prefix = query_prefix
            if passage_prefix is not None:
                p_prefix = passage_prefix
            self.prefixes = (q_prefix, p_prefix)

            def encode(titles, prefix):
                return np.asarray(encoder.encode([prefix + t for t in titles], batch_size=batch_size,
                                                 normalize_embeddings=True, convert_to_numpy=True,
                                                 show_progress_bar=False), dtype=np.float32)
            self.train = encode(train_titles, p_prefix)
            self.query = encode(query_titles, q_prefix)
        else:
            raise ValueError(f"未知的检索方法 {method}")
        self._cache_id, self._cache = None, None

    def similarities(self, query_id: str) -> np.ndarray:
        if query_id != self._cache_id:
            q = self.query[self.query_pos[query_id]]
            sims = self.train @ q.T
            self._cache = np.asarray(sims.toarray() if hasattr(sims, "toarray") else sims).ravel()
            self._cache_id = query_id
        return self._cache


class DemoRetriever:
    """把某个 target 的训练标签绑定到索引上，按标签取示例。"""

    def __init__(self, index: RetrievalIndex, target: str):
        self.index = index
        self.target = target
        groups = defaultdict(list)
        for i, rid in enumerate(index.train_ids):
            groups[index.records[rid][target]].append(i)
        self.groups = {label: np.array(rows, dtype=int) for label, rows in groups.items()}

    def get_demos(self, query_id: str, label: str, k: int = 2) -> list[Demo]:
        """该标签下与查询最相似、标题文本互不相同的至多 k 条训练样本（按相似度降序）。"""
        rows = self.groups.get(label)
        if rows is None or k < 1:
            return []
        sims = self.index.similarities(query_id)
        demos, seen = [], set()
        for i in rows[np.argsort(-sims[rows], kind="stable")]:
            rid = self.index.train_ids[i]
            title = self.index.records[rid]["title"]
            key = _normalize_title(title)
            if key in seen:
                continue
            seen.add(key)
            demos.append(Demo(rid, title, label, float(sims[i])))
            if len(demos) == k:
                break
        return demos


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace('"', "'")).strip()


def build_prompt(query_id: str, title: str, candidates: Sequence[str], retriever: DemoRetriever,
                 target: str, k: int = 2, template: str = PROMPT_TEMPLATE) -> tuple[str, list[str]]:
    """CICLe prompt：示例按候选的分类器概率排序（candidates 已按概率降序），同一候选内按相似度。"""
    demos = [d for label in candidates for d in retriever.get_demos(query_id, label, k=k)]
    examples = "\n".join(f'"{_clean(d.title)}" => {d.label}' for d in demos)
    prompt = template.format(noun=PROMPT_NOUN[target], examples=examples, title=_clean(title))
    return prompt, [d.id for d in demos]


# ---------------------------------------------------------------------------
# LLM 推理
# ---------------------------------------------------------------------------

def parse_answer(raw: str | None, candidates: Sequence[str]) -> str | None:
    """先保留标签本身的标点精确匹配，再尝试忽略大小写和句末标点。"""
    if not raw:
        return None
    line = next((s for s in raw.strip().splitlines() if s.strip()), "")
    answer = line.strip().removeprefix("=>").strip()
    unquoted = answer.strip("\"'").strip()
    forms = (answer, unquoted, unquoted.removesuffix(".").strip().strip("\"'").strip())
    for form in forms:
        if form in candidates:
            return form
        matches = [c for c in candidates if c.casefold() == form.casefold()]
        if len(matches) == 1:
            return matches[0]
    return None


@dataclass
class LLMOutput:
    text: str | None          # None 表示没有调用（如超出上下文）
    prompt_tokens: int       # 构建并分词后的 prompt 长度，超过上下文时仍可用于诊断
    skipped_reason: str | None = None


class VLLMRunner:
    """Llama-3.1-8B-Instruct + vLLM，chat 模板，确定性解码（temperature=0）。"""

    def __init__(self, model: str = "meta-llama/Llama-3.1-8B-Instruct", seed: int = SEED,
                 max_model_len: int | None = None, tensor_parallel_size: int = 1, max_tokens: int = 64,
                 revision: str | None = None):
        import vllm
        from vllm import LLM, SamplingParams
        options = {"max_model_len": max_model_len} if max_model_len else {}
        self.revision = revision or MODEL_REVISIONS.get(model)
        if self.revision:
            options.update(revision=self.revision, tokenizer_revision=self.revision)
        self.engine = LLM(model=model, seed=seed, tensor_parallel_size=tensor_parallel_size, **options)
        self.sampling = SamplingParams(temperature=0, max_tokens=max_tokens, seed=seed)
        self.tokenizer = self.engine.get_tokenizer()
        self.limit = self.engine.llm_engine.model_config.max_model_len
        self.version = vllm.__version__
        print(f"vLLM {self.version}，模型版本 {self.revision or model}，上下文上限 {self.limit}")

    def _tokens(self, prompt: str) -> list[int]:
        messages = [{"role": "user", "content": prompt}]
        try:   # 新版 transformers 默认返回 dict，这里明确要 token id 列表
            tokens = self.tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                                        return_dict=False)
        except TypeError:
            tokens = self.tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
        if hasattr(tokens, "keys"):
            tokens = tokens["input_ids"]
        return list(tokens)

    def generate(self, prompts: Sequence[str]) -> list[LLMOutput]:
        outputs: list[LLMOutput | None] = [None] * len(prompts)
        requests, positions = [], []
        for i, prompt in enumerate(prompts):
            tokens = self._tokens(prompt)
            if len(tokens) + self.sampling.max_tokens > self.limit:
                outputs[i] = LLMOutput(None, len(tokens), "context_limit")
                continue
            requests.append({"prompt_token_ids": tokens})
            positions.append(i)
        if requests:
            results = self.engine.generate(requests, sampling_params=self.sampling, use_tqdm=False)
            if len(results) != len(requests):
                raise RuntimeError("vLLM 返回的结果数量不对")
            for i, result in zip(positions, results):
                outputs[i] = LLMOutput(result.outputs[0].text, len(result.prompt_token_ids))
        return outputs


def cicle_predict(query_ids: Sequence[str], records: dict, candidates: dict[str, Sequence[str]],
                  retriever: DemoRetriever, runner, target: str, k: int = 2,
                  batch_size: int = 32, template: str = PROMPT_TEMPLATE) -> tuple[dict, list[dict]]:
    """CICLe 推理。candidates[id] 必须已按分类器概率降序。

    - 只有 1 个候选：直接输出，不调 LLM（reason=singleton）
    - 空集：退回 ranked_candidates 已处理；这里仍防御性地报错
    - 其余：调 LLM；回答不在候选中或超出上下文 → 回退为概率最高的候选并记录原因
    runner 需提供 generate(prompts) -> list[LLMOutput]（VLLMRunner 或测试用的假 runner）。
    """
    predictions, logs = {}, []
    pending: list[tuple[str, dict]] = []

    def flush():
        if not pending:
            return
        outputs = runner.generate([p for p, _ in pending])
        if len(outputs) != len(pending):
            raise RuntimeError(f"LLM 返回 {len(outputs)} 条结果，应为 {len(pending)} 条")
        for (_, log), out in zip(pending, outputs):
            log["constructed_prompt_tokens"] = out.prompt_tokens
            if out.skipped_reason:
                log["reason"] = out.skipped_reason
                continue
            log["prompt_tokens"] = out.prompt_tokens
            log["llm_calls"] = 1
            log["raw_output"] = out.text
            answer = parse_answer(out.text, log["_candidates"])
            if answer is None:
                log["reason"] = "invalid_llm_output"
            else:
                log["prediction"] = answer
        pending.clear()

    for rid in query_ids:
        cands = list(candidates[rid])
        if not cands:
            raise ValueError(f"{rid} 的候选集为空；请用 ranked_candidates(empty_to_top1=True)")
        log = {"id": rid, "target": target, "prediction": cands[0], "n_candidates": len(cands),
               "reason": "singleton" if len(cands) == 1 else "llm", "prompt_tokens": 0,
               "constructed_prompt_tokens": 0, "llm_calls": 0, "demo_ids": [],
               "raw_output": None, "_candidates": cands}
        logs.append(log)
        if len(cands) > 1:
            prompt, log["demo_ids"] = build_prompt(rid, records[rid]["title"], cands, retriever,
                                                   target, k=k, template=template)
            pending.append((prompt, log))
            if len(pending) >= batch_size:
                flush()
    flush()
    for log in logs:
        cands = log.pop("_candidates")
        log["chosen_rank"] = cands.index(log["prediction"])   # 0 = 分类器概率最高的候选
        predictions[log["id"]] = log["prediction"]
    return predictions, logs


def llm_summary(logs: Sequence[dict]) -> dict:
    """prompt_tokens 是每个 (id, target) 实际发送的平均 token 数。singleton 和超长跳过均计 0。
    constructed_prompt_tokens 单独计入已分词但超长的输入，可用于选择上下文长度。
    fallback_rate 的分母是多候选样本；rank1_rate 的分母是正常作答的样本。
    """
    needed = [l for l in logs if l["reason"] != "singleton"]
    fallbacks = sum(l["reason"] in FALLBACK_REASONS for l in needed)
    answered = [l for l in logs if l["reason"] == "llm"]
    return {
        "prompt_tokens": float(np.mean([l["prompt_tokens"] if l["llm_calls"] else 0 for l in logs])) if logs else 0.0,
        "constructed_prompt_tokens": float(np.mean([l.get("constructed_prompt_tokens", l["prompt_tokens"])
                                                    for l in logs])) if logs else 0.0,
        "llm_calls": int(sum(l["llm_calls"] for l in logs)),
        "fallback_rate": fallbacks / len(needed) if needed else 0.0,
        "rank1_rate": float(np.mean([l["chosen_rank"] == 0 for l in answered])) if answered else float("nan"),
        "reasons": dict(Counter(l["reason"] for l in logs)),
    }


# ---------------------------------------------------------------------------
# 评分
# ---------------------------------------------------------------------------

def per_label_f1(true: Sequence[str], pred: Sequence[str]) -> dict[str, float]:
    """每个标签的 F1，标签集合为真实与预测的并集（与 sklearn 的 macro 口径一致）。"""
    if len(true) != len(pred):
        raise ValueError("真实标签与预测标签的样本数不一致")
    gold, predicted = Counter(true), Counter(pred)
    hits = Counter(a for a, b in zip(true, pred) if a == b)
    return {label: 2 * hits[label] / (gold[label] + predicted[label])
            for label in sorted(gold.keys() | predicted.keys())}


def macro_f1(true: Sequence[str], pred: Sequence[str]) -> float:
    scores = per_label_f1(true, pred)
    return sum(scores.values()) / len(scores) if scores else 0.0


def official_score(hazard_true, product_true, hazard_pred, product_pred) -> dict:
    """SemEval-2025 Task 9 官方分数：(hazard macro-F1 + 条件 product macro-F1) / 2。

    product 的 F1 只在 hazard 预测正确的样本上计算。ST1 传类别标签即可。
    """
    if len({len(hazard_true), len(product_true), len(hazard_pred), len(product_pred)}) != 1:
        raise ValueError("预测与真实标签长度不一致")
    keep = [i for i, (a, b) in enumerate(zip(hazard_true, hazard_pred)) if a == b]
    f1_h = macro_f1(hazard_true, hazard_pred)
    f1_p = macro_f1([product_true[i] for i in keep], [product_pred[i] for i in keep])
    return {"score": (f1_h + f1_p) / 2, "f1_hazard": f1_h, "f1_product": f1_p, "n_hazard_correct": len(keep),
            "f1_product_uncond": macro_f1(list(product_true), list(product_pred))}


def paired_bootstrap(hazard_true, product_true, pred_a: tuple, pred_b: tuple,
                     n_boot: int = 1000, seed: int = SEED, alpha: float = 0.05) -> dict:
    """两个设置在同一测试集上的配对 bootstrap：返回 score(B) - score(A) 的均值和置信区间。

    pred_a / pred_b 为 (hazard_pred, product_pred)，顺序与真实标签一致。
    p_value 为单侧：重采样中差值 ≤ 0 的比例。
    """
    ht, pt = np.asarray(hazard_true, dtype=object), np.asarray(product_true, dtype=object)
    ha, pa = (np.asarray(x, dtype=object) for x in pred_a)
    hb, pb = (np.asarray(x, dtype=object) for x in pred_b)
    n = len(ht)
    rng = np.random.default_rng(seed)
    observed = (official_score(ht, pt, hb, pb)["score"] - official_score(ht, pt, ha, pa)["score"])
    deltas = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        deltas[b] = (official_score(ht[idx], pt[idx], hb[idx], pb[idx])["score"]
                     - official_score(ht[idx], pt[idx], ha[idx], pa[idx])["score"])
    low, high = np.quantile(deltas, [alpha / 2, 1 - alpha / 2])
    return {"delta": float(observed), "ci_low": float(low), "ci_high": float(high),
            "p_value": float((deltas <= 0).mean()), "n_boot": n_boot}


def frequency_bucket(train_count: int) -> str:
    if train_count == 0:
        return "unseen"
    if train_count <= 5:
        return "tail_1_5"
    return "mid_6_20" if train_count <= 20 else "head_21_plus"


# ---------------------------------------------------------------------------
# 结果文件
# ---------------------------------------------------------------------------

def start_run(result_root: str | Path, run_id: str | None = None) -> Path:
    """创建本轮的独立目录。重复的自定义名称会报错，以保留此前结果。"""
    if run_id is None:
        run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid4().hex[:10]}"
    path = Path(result_root) / "runs" / _component(run_id)
    path.mkdir(parents=True, exist_ok=False)
    return path


def finish_run(result_root: str | Path, run_dir: str | Path) -> None:
    """在所有实验产物写完后，将本轮结果原子设为最新一次成功运行。"""
    root, run = Path(result_root), Path(run_dir)
    if run.resolve().parent != (root / "runs").resolve() or not (run / "results.csv").is_file():
        raise ValueError(f"无法提交结果目录 {run}，需位于 {root}/runs 且包含 results.csv")
    marker = {"run_id": run.name}
    _atomic_json(run / "complete.json", marker)
    _atomic_json(root / "latest.json", marker)


def latest_run(result_root: str | Path) -> Path | None:
    """返回最新成功轮次；尚未签发过轮次时可以读取已有平铺结果。"""
    root = Path(result_root)
    pointer = root / "latest.json"
    if not pointer.exists():
        return root if (root / "results.csv").is_file() else None
    rid = _component(json.loads(pointer.read_text(encoding="utf-8"))["run_id"])
    run = root / "runs" / rid
    marker = run / "complete.json"
    if (not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")).get("run_id") != rid
            or not (run / "results.csv").is_file()):
        raise ValueError(f"{pointer} 指向的轮次未完整提交：{rid}")
    return run


def write_candidate_sets(path: str | Path, ids: Sequence[str], candidate_rows: Sequence[Sequence[str]]) -> Path:
    """写出按样本 ID 查找的候选标签列表；保留传入的候选排序。"""
    if len(ids) != len(candidate_rows) or len(set(ids)) != len(ids):
        raise ValueError("样本 ID 必须唯一，且每个 ID 对应一行候选")
    sets = {}
    for rid, labels in zip(ids, candidate_rows):
        if not isinstance(rid, str) or isinstance(labels, str):
            raise ValueError("候选集需要字符串 ID 和标签列表")
        row = list(labels)
        if any(not isinstance(label, str) for label in row) or len(set(row)) != len(row):
            raise ValueError(f"{rid} 的候选必须是不重复的字符串标签")
        sets[rid] = row
    return _atomic_json(Path(path), sets)


def results_row(**values) -> dict:
    """按统一列名生成 results.csv 的一行；没填的列写 NA，多出的列报错。"""
    unknown = set(values) - set(RESULT_COLUMNS)
    if unknown:
        raise KeyError(f"results.csv 没有这些列：{sorted(unknown)}")
    return {col: values.get(col, "NA") for col in RESULT_COLUMNS}


def write_csv(path: str | Path, rows: Sequence[dict], fieldnames: Sequence[str] | None = None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"{path} 没有要写的行")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(fieldnames or rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_predictions(path: str | Path, query_ids: Sequence[str], hazard: dict, product: dict) -> Path:
    """逐条预测文件：列为 id, hazard, product（ST1 中为类别）。"""
    return write_csv(path, [{"id": rid, "hazard": hazard[rid], "product": product[rid]} for rid in query_ids])


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


# (A, B) 表示在同一批逐条测试预测上计算 score(B) − score(A)。
EXPERIMENT_PAIRS = {
    "coarse": (
        ("c0_lr_top1", "c1_cicle_lr"),
        ("c3_deb_top1", "c2_cicle_deb"),
        ("c1_cicle_lr", "c2_deb_tfidf"),
        ("c1_lr_dense", "c2_cicle_deb"),
        ("c1_cicle_lr", "c1_lr_dense"),
        ("c2_deb_tfidf", "c2_cicle_deb"),
        ("ref_lr_orig_top1", "ref_cicle_orig"),
        ("ref_lr_orig_top1", "c0_lr_top1"),
    ),
    "fine": (
        ("f0_lr_top1", "f1_cicle_lr"),
        ("f0d_deb_top1", "f3_cicle_deb"),
        ("f1_cicle_lr", "f2_hier_lr"),
        ("f3_cicle_deb", "f4_hier_deb"),
        ("f2_hard_norecal_lr", "f2_hard_recal_lr"),
        ("f4_hard_norecal_deb", "f4_hard_recal_deb"),
        ("f2_hard_recal_lr", "f2_soft_agg_lr"),
        ("f4_hard_recal_deb", "f4_soft_agg_deb"),
        ("f1_cicle_lr", "f3_cicle_deb"),
        ("f2_hier_lr", "f4_hier_deb"),
        ("ref_lr_orig_top1", "ref_cicle_orig"),
        ("ref_lr_orig_top1", "f0_lr_top1"),
    ),
}
