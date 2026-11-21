# 食品召回分类实验方案与四周分工

从项目根目录打开两份 Notebook。ST1 根据英文召回标题预测危害类别和产品类别，ST2 预测具体危害和具体产品。每组两人。主指标采用 SemEval 的官方 score；另报告候选覆盖、示例质量和推理成本。

## 研究问题与依据

1. **ST1**　在相同候选预算、prompt 和测试样本下，分类器、示例检索和 LLM 选择分别贡献多少？CICLe 原研究在其数据上发现，少样本类别的 TF-IDF + LR 有较强表现，因此本方案保留调参 LR 和原配置 LR 两种参考。[Randl 等，ACL Findings 2024](https://aclanthology.org/2024.findings-acl.459/)
2. **ST2**　在最多 20 个候选的预算下，预测的大类能否帮助正确的稀有产品进入候选？两阶段方法在同一任务已有研究，本实验进一步定位父类漏检、细类阈值、截断和 LLM 选择造成的损失。[Gensale 等，SemEval 2025](https://aclanthology.org/2025.semeval-1.99/)
3. **研究假设**　类别信号对细产品的帮助可能大于细危害。当前训练划分有 973 种产品，其中 437 种只有 1 个样本，789 种至多 5 个。此前在 582 条 dev 上，平面 LR 与外部类别概率软重排分别留下 431 和 439 个真实产品，稀有产品（训练出现 1–5 次）为 65/129 和 72/129。dev 已参与选参，这些数字作为研究动机。最终效果按冻结规则后的测试结果报告。

## 统一设置

| 项目 | 约定 |
|---|---|
| 输入 | 只用现有 `data/incidents_{train,valid,test}.csv` 的 title。标签词表、层级、IDF、检索示例仅来自 4,500 条训练数据。|
| 划分 | 主种子 42。原 train 5,082 分为 train 4,500 和 dev 582。官方 valid 565 专用于校准；双阶段校准使用 manifest 中互斥的 val_a 282 和 val_b 283。官方 test 997 用于最终报告。|
| 分类器 | LR 调参版使用词级 1–2 gram、sublinear TF、min_df=2，在 dev 按 macro-F1 选 C 和 class_weight 并拟合温度；原配置参考使用默认 TF-IDF 和 saga LR。DeBERTa-v3-base 共享编码器、每个目标独立分类头，按 dev NLL 早停、逐头温度缩放。|
| 推理 | Llama-3.1-8B-Instruct，经 vLLM 确定性解码；每标签取至多 2 个不同标题的训练示例。只有一个可用示例时只放一条，单候选直接返回。检索使用 TF-IDF 或 intfloat/e5-base-v2。两组共用同一 prompt。|
| 种子 | 42 供主实验和跨组交接；43、44 用于 DeBERTa 分类器稳定性，报告三个种子的 top‑1 均值与标准差。逐条预测的配对比较使用主种子。|
| 划分职责 | dev 负责超参、早停、温度和软重排权重。各设置在接触最终校准标签前冻结。α 网格和打乱层级均为开发诊断。已有测试基线曾被查看，后续主方案按此版固定，并在报告披露。|

主办方提供的 CICLe 实现使用 class-conditional 校准和跨类别按示例相似度排序。本项目统一采用 LAC 校准和按候选分数分组的示例顺序，用户消息沿用主办方模板，标题空白作统一处理。`ref_cicle_orig` 表示用原配置 LR 运行本项目 CICLe 流程。论文公开的 TITLE 基线可列在单独的文献对照栏，ST1 的 TF-IDF+LR / BERT 为 0.498 / 0.667，ST2 为 0.183 / 0.165。报告中注明本项目另划出了 dev。[主办方 CICLe Notebook](https://github.com/food-hazard-detection-semeval-2025/food-hazard-detection-semeval-2025.github.io/blob/main/code/The_Food_Hazard_Detection_Challenge_SemEval_2025_CICLe.ipynb) · [官方任务论文，表 2、3](https://aclanthology.org/2025.semeval-1.325.pdf)

默认模型按发布者的 commit 固定，两个 Notebook 共用同一张版本表。使用自定义本地模型时记录其快照目录。[DeBERTa 快照](https://huggingface.co/microsoft/deberta-v3-base/tree/8ccc9b6f36199bec6961081d44eb72fb3f7353f3) · [E5 快照](https://huggingface.co/intfloat/e5-base-v2/tree/f52bf8ec8c7124536f0efb74aca902b2995e5bcd) · [Llama 快照](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/tree/0e9e39f249a16976918f6564b8830bc894c89659)

## ST1　粗粒度组

| 基分类器 | TF-IDF 示例 | E5 示例 | 分类器直接预测 |
|---|---|---|---|
| 调参 LR | `c1_cicle_lr` | `c1_lr_dense` | `c0_lr_top1` |
| DeBERTa | `c2_deb_tfidf` | `c2_cicle_deb` | `c3_deb_top1` |
| 原配置 LR 参考 | `ref_cicle_orig` | — | `ref_lr_orig_top1` |

同一行的两个检索设置共享分类概率和候选，横向比较检索；纵向固定检索比较分类器。直接预测与同分类器的 CICLe 比较 LLM 的增量。在 val 上按 α=0.05 校准，主候选不设数量上限。报告两个目标各自的覆盖率、平均候选数及单候选比例。

**粗-1** 负责推理、官方评分和检索案例。从固定种子抽出的 20 条多候选 hazard_cat 标题中，两人分别评阅同一标签下的 TF-IDF 和 E5 示例；0/1/2 分别表示误导或无关、部分相关、支持真值。把真值漏筛单独计数。评分写入 `explain_ratings.csv`。

**粗-2** 负责 LR、DeBERTa、α 曲线及跨组类别概率交付。每个分类器一次发布两个类别目标、三个 split 的六个矩阵；保留分类器、样本 ID 顺序和标签列顺序。ST2 通过共享读取接口取得同一版本。

## ST2　细粒度组

| 候选方案 | 调参 LR + TF-IDF | DeBERTa + E5 | 主要比较 |
|---|---|---|---|
| 分类器直接预测 | `f0_lr_top1` | `f0d_deb_top1` | 与同列平面 CICLe 比较 LLM 收益 |
| 平面 CICLe | `f1_cicle_lr` | `f3_cicle_deb` | 不使用类别信息，完整 val 校准 |
| 硬筛选，沿用平面阈值 | `f2_hard_norecal_lr` | `f4_hard_norecal_deb` | 父类门控后沿用 val_b 的平面细类阈值 |
| 硬筛选，重新校准 | `f2_hard_recal_lr` | `f4_hard_recal_deb` | 同一门控下，计入父类漏检后重新确定细类阈值 |
| 聚合类别概率软重排 | `f2_soft_agg_lr` | `f4_soft_agg_deb` | 与重新校准的硬筛选使用相同类别概率和 val_b |
| ST1 类别概率软重排 | `f2_hier_lr` | `f4_hier_deb` | ST1→ST2 端到端方案，完整 val 校准 |

另跑原配置 LR 的 `ref_lr_orig_top1`、`ref_cicle_orig`。候选诊断 `flat_valb_lr`、`flat_valb_deb` 只在 val_b 定平面阈值，用于和第一种硬筛选比较门控本身的影响。ST2 的两列同时改变分类器和检索器，跨列差值代表组合效果。外部类别软重排与聚合软重排还使用了不同数量的校准样本，二者差值也只做端到端解释。

**细-1** 负责类别映射、校准、候选 JSON、覆盖分桶。用训练集估计细类到父类的归属权重，权重逐细类求和为 1。对有多个父类的细标签分摊概率质量，硬门控允许任一父类入选。聚合类别概率来自细类概率按该权重求和；外部类别概率采用 ST1 交付，开发时也可切到同格式的 ST2 备用类别头。

- **硬筛选。** 主实验固定类别层 α_c=0.01，细类目标 α=0.05。val_a 给出大类阈值，val_b 给出细类阈值。重新校准时把真细类被门控排除的分数记为正无穷。若有限样本分位数达到正无穷，就记录该退化，并在截断前包含全部训练词表。普通阈值造成空集时在门内补最高分标签；空类别集先补最高分大类。
- **软重排。** 将细类概率乘以其父类支持度的 λ 次方，再逐行归一。λ 从 0、0.25、0.5、1、2 中按 dev 已见标签的纯排名召回率 @20 选择，并列取较小者。细危害、细产品分别选择。冻结 λ 后，再用相应的 val 或 val_b 定细类阈值。
- **覆盖率。** 细类 LAC 校准用训练词表内的标签。在校准与未来样本可交换的前提下，目标为截断前、已见标签群体的边际覆盖；独立测试样本的经验值会波动。top‑20 截断后记录实际覆盖。val 的候选文件用于交接和核对，因参与阈值计算，其覆盖率仅作校准集描述。对当前训练词表，test 中 94/997 条产品真值未见，因此全体产品覆盖率上限为 903/997，即 90.57%。[Romano、Sesia 与 Candès，NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/244edd7e85dc81602b7615cd705545f5-Abstract.html)

**细-2** 负责细分类器、GPU 推理、官方评分和错误分析。按训练出现次数分为未见、1–5、6–20、21 次以上。候选阶段报告每桶样本数、命中数、覆盖率；最终预测报告 macro-F1。抽查真标签未见、被父类排除、被细类阈值筛掉、被 top‑20 截掉、在候选中却选错的案例。对“选错”再看推理日志，区分模型实际回答和解析/上下文回退。

## 本轮 CPU 验证

两组各完成两套独立的分类器预测，每套覆盖全部 997 个测试 ID。调参 LR 的官方分数为 ST1 **0.6441**、ST2 **0.3195**；原配置 LR 为 ST1 **0.4408**、ST2 **0.1231**。GPU 分类器和 LLM 的分数待第 2–3 周实测。[合并成绩](../final/final_ablation.csv) · [运行状态](../final/run_status.csv)

本轮 ST2 的 582 条 dev 产品标题中，平面 LR、硬筛选免重新校准、硬筛选并重新校准、聚合类别软重排、ST1 类别概率软重排分别留下 **431、431、431、436、439** 个真值。两种硬筛选的截断前平均候选数分别为 **268.52** 和 **274.41**，最终命中数相同。顶层筛选、阈值和 top‑20 会依次影响结果，报告需同时保留前后两阶段的数字。[本轮候选统计](../ST2_运行结果/runs/20261121T194427Z-f67449c42a/candidate_stages.csv)

## 四周安排与交付

| 时间 | 粗粒度组（粗-1 / 粗-2） | 细粒度组（细-1 / 细-2） | 验收 |
|---|---|---|---|
| 第 1 周 | 核对官方评分与 prompt，跑 CPU 基线，发布 LR 类别概率 | 核对 4,500/582/565/997 的 ID、词表及多父关系，跑平面、两种硬筛选和两种软重排 | 候选 JSON 可逐 ID 复核；val_a/val_b 互斥，完整覆盖 val；记录每档已见与未见数 |
| 第 2 周 | GPU 训练三个种子的 DeBERTa、发布主种子类别概率；验证 E5、Llama 的单批推理 | 训练细粒度多头 DeBERTa，完成 LR 敏感度和频率分析，检查真实 GPU 上的日志与回退 | 保存种子、阈值、λ、模型版本、候选与覆盖；正式跑前冻结每个设置和 GPU 环境 |
| 第 3 周 | 完成四格、两个 top‑1 和原配置参考；两人独立评 20 条检索案例 | 完成 ST2 全部设置；同时导出 test 预测、真实 token、调用次数和阶段错误 | 每条最终预测与本轮 ID 对齐，所有主设置有 997 条预测；汇总标明已跑与待跑 |
| 第 4 周 | 粗-1 合并全表，粗-2 复核区间及示例评分 | 细-1 复核门控漏检与长尾覆盖，细-2 撰写错误分析 | 两组各交约一页方法与结果、20 条错误分析；全员合成交工 PDF 和需要的展示材料 |

### 运行与复核

1. 在含 NumPy、SciPy、scikit-learn、Matplotlib 的 Python 环境，从项目根目录顺序执行对应 Notebook。CPU 默认生成 LR 概率、候选及分类器 top‑1 结果。GPU 阶段另需相容的 PyTorch、Transformers、SentencePiece、sentence-transformers、vLLM，以及 Llama 的模型访问权限。开始完整批次前记录硬件、库版本和模型 revision，检查模型路径与共享盘可写性。
2. 完整 GPU 批次使用 `RUN_DEBERTA=True`、`LLM_SETTINGS="all"`。把 `CHECKPOINT_DIR` 指到共享盘。默认公共模型已固定版本，自定义 E5 模型可设 `DENSE_REVISION`。先完成粗组的类别概率发布，再跑细组正式的跨组实验；细组正式运行用 `CAT_PROBS_SOURCE="A"` 固定来源。预演可使用默认自动选择或显式选择 `B_self`。
3. 每次完整执行会在各自 `ST1_运行结果/runs/` 或 `ST2_运行结果/runs/` 中创建独立目录；`latest.json` 指向最近成功的一次。查看该目录的 `run_status.csv`、`results.csv`、`sets/`、`candidate_stages.csv`、`calibration.json` 与逐条 `*_test.csv`。ST2 另交 `alpha_grid.csv`、`pareto.png`、`candidate_by_frequency.csv`、`freq_bucket_f1.csv` 及错误阶段统计。根目录平铺文件保留旧批次，正式汇总按指定 ID 取数。
4. 日常汇总运行 `python final/merge_results.py`。交工时用下列命令锁定两个完整批次。脚本检查 ID 唯一、样本齐全，逐项重算 hazard macro-F1、条件 product macro-F1、官方 score 和辅助得分；已完成的预设对照才计算 1,000 次 paired bootstrap 的 95% 区间。官方分数对两个目标各占一半，product 只在 hazard 预测正确的记录上计算，因此另报无条件 product macro-F1 和 hazard 正确条数。[官方评分定义](https://aclanthology.org/2025.semeval-1.325.pdf)

```bash
python final/merge_results.py --st1-run ST1运行ID --st2-run ST2运行ID --require-complete
```

`final/final_ablation.csv` 用于消融主表，`final/bootstrap_ci.csv` 用于配对结果，其中 fraction_delta_le_zero 为差值不大于零的重采样比例，`final/run_status.csv` 记录两组实际运行 ID、设置与状态。正式合并另核对两组 manifest 摘要，并把所选 ST1 的类别概率与 ST2 实际使用的矩阵逐项比较。报告区分纯排序 recall@20、阈值后且截断前的 conformal 覆盖、最终最多 20 个候选的实际覆盖，以及 LLM 最终预测。截断前后均给出全部样本和训练已见样本两种分母。token 成本按每条标题的每个预测目标取平均，只计实际送入模型的输入。

训练示例库与 test 有 46/997 条标题在忽略大小写、合并连续空白后完全相同。保留全部 997 条作为官方主表；`final/title_overlap.csv` 另报 951 条与训练标题不重合样本的官方分数及其分项，作为对检索结果的敏感性检查。
