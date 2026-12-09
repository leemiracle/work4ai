# NOTES-D-art-merge · adversarial-robustness-toolbox merge 链收口（主会话 2026-12-02 10:4x–10:58）

> 对象：`/usr-data/data2/aiplus/model-ops/repos/Trusted-AI/adversarial-robustness-toolbox`（HEAD `691f253`）。执行者＝TUI `a0480ec2`＝PID 513047 pts/10。数字全部工具现算；快照与脚本在 `/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/`（下称 `$A`）。

## 1. 步骤与读数

| 步 | 钟点 | 读数 | 快照／脚本 |
|---|---|---|---|
| 23 批验收齐 | 10:1x | LF 侧无关；ART 侧 b1–b23 全部有验收记录（`intermediate/_ART-A_MAIN-ACCEPT.md` 各节、`_ART-E_MAIN-ACCEPT.md`、`_ART-REST_MAIN-ACCEPT.md`） | — |
| 批文件快照 | 10:1x | 63 件 473,760 B | `$A/art-batch-files-pre-merge-1202.tar.gz` |
| unify（`unify_nodes.py --write`） | 10:1x | 85 个 `__init__.py` file 节点 name 改成目录名（`art/__init__.py`、`evaluations/__init__.py` …）；verify N4 WARN 85＝这 85 个（预期项） | 同上快照（改前） |
| E3 回补（fixer，glm-5.3） | 10:48–10:54 | 3 节点＋7 边＋3 锚：`class:art/attacks/attack.py:PoisoningAttackWhiteBox` [394,410]、`class:art/attacks/attack.py:ExtractionAttack` [413,429]、`function:conftest.py:get_default_framework` [82,90]；悬空边 10→0；主会话独立复核 `verify --final` `nodes 2500 edges 4107 | FAIL 0 WARN 85`。**任务书锚行号差 1 的偏差由 fixer 抓出并纠正**（`def poison`／`def extract` 在 L400／L419，L399／L418 是 `@abc.abstractmethod`） | `intermediate/_E3_snap/` 4 件；`intermediate/_ART-E3_backfill_apply.py` |
| merge（`merge-batch-graphs.py`） | 10:56 | `Recovered 37 imports edges from importMap (411 entries scanned)` → assembled 4144 边（2500 节点） | — |
| 剔回补的推断边（`art_prune_recovered.py`） | 10:57 | 37 条回补边经 `imports_truth_rootfix`（含 assembled）判定：TRUE 23／FALSE 12／REV 2；14 条假阳性全是「同词干 import: numpy」——源文件写 `import numpy`，扫描器配到同目录的 `numpy.py`（randomized_smoothing 下 8 条、l_filter 1、image_square_pad 2、standardisation_mean_std 3）→ 剔 14 留 23，**4130 边**（节点不变） | `intermediate/assembled-graph.pre-mainfix-1057.json`（4144 边） |
| 悬空边（`dangling_edges.py`） | 10:58 | `id set equal: True`；`batch edges not in assembled: 0 | assembled not in batch: 23`（＝保留的真回补边）；悬空 0 | — |
| imports 边对源（`imports_truth_rootfix.py`） | 10:58 | imports 边 1320：TRUE=1320（0 跳）；FALSE 0／REV 0／DYN 0／MISSING 0 | `$A/art_imports_truth_assembled_1202.json` |
| 压缩输入（`phase4_prep.py`，**位置参数**） | 10:58 | `phase4-input.json` 715,715 B：`fileNodes` 411（file 390／document 10／config 9／service 2）、`importEdges` 1320、`allEdges` 1362（imports 1320／depends_on 24／documents 17／configures 1）、`stats` {2500 节点／4130 边／fileLevelNodes 411} | — |

`assembled-graph.json`（2,9xx KB）：2500 节点／4130 边（contains 2091／imports 1320／inherits 353／calls 324／depends_on 24／documents 17／configures 1）。

## 2. 边口径备注

- **E3 回补**：10 条悬空边（inherits→`ExtractionAttack` ×3／`PoisoningAttackWhiteBox` ×6、calls→`get_default_framework` ×1）靠补 3 个「不足建点门槛」的最小节点闭合（同 b13 extraNode 先例），没让 merge 静默 drop。
- **imports 真值工具**：`$PB/understand/imports_truth.py` 对包根＝仓根的仓失准（`resolve()` 的 `r + '/' + rel` 在 r=='' 时多出前导斜杠）——本轮全程用拷贝件 `$A/imports_truth_rootfix.py`（加一行 `base = (r + '/') if r else ''`）；`$PB` 原件未动，是否回灌待用户裁决。
- **calls 边**：各批 `calls_check` UNVERIFIED 均为 0；b5/b13 的 11 条 `target-not-symbol`（小函数／两行工厂／跨批符号）中 4 个工厂节点与 1 个 Evaluation 节点已由工人补建、`get_default_framework` 已由 E3 回补闭合。
- **已知口径局限**：85 个 `__init__.py` 节点 name 是目录名、id 不变（取节点一律用 id）；复核覆盖＝b1/b10/b11 工人逐节点复核，其余主会话抽样（比例见各验收记录）。

## 3. 下一步

LT 工人按 `TASKBOOK-D-ART-LT.md`（16 层骨架＝`$A/art-layers-skeleton-1202.json`，411 节点全归层机验）写 `layers.json`／`tour.json` → 主会话回源核 LT 文本 → `community_layers.py` → `finalize_graph.py` → `graph_pagerank.py`／`onboard_prep.py` → DOCS（ONBOARDING＋explain 12）→ 归档 `讲透ModelOps/trusted-ai_adversarial-robustness-toolbox/`＋`UNDERSTAND.md` 行。舰队约束：本线 1 槽（用户 12-02「继续」后放行），LT 排在 LF-G 之后。

## 4. LT → finalize 收口（主会话 11:34–11:35）

- LT 工人（general-purpose／fable）首派 11:26 撞 1302 死（零落盘），11:28 `SendMessage` 复活，11:33 交 `layers.json`／`tour.json`：自检 `layers 16 tour 16 assigned 411 unique 411 total 411`、`skeleton match True []`、tour 每步 3–6 节点。唯一超标：骨架 L10 层名「回归／检测／跟踪／语音／生成估计器与毒缓解」21 字符 >20——**骨架是我写的、工人按任务书保留原名并上报**，主会话改成「回归／检测／语音等估计器与毒缓解」（16 字符），同步改 `layers.json`（快照 `intermediate/_LT_snap/layers.pre-mainfix.json`）与骨架 JSON。
- 主会话回源核 LT 文本：16 层摘要＋16 步描述逐条对目录树——`art/__init__.py:8` 聚合六大子包＋`:11` 版本 1.20.1＋`:37` dictConfig、`art/config.py:32-33`、`art/data_generators.py` 四生成器（Numpy/Keras/PyTorch/TensorFlowV2）、Makefile 五目标全是 Docker 便捷目标、object_detection 含 Faster R-CNN 双框架／YOLO／DETR、speech 含 DeepSpeech／Espresso、trainer 含 awp/fbf/madry_pgd/oaat/trades/certified/dp_instahide/ibp、metrics 含 gradient_check／verification_decisions_trees／privacy 两指标、defences/preprocessor 含 variance_minimization／cutmix／cutout／mixup——全部对上，LT 文本零更正。
- `finalize_graph.py --keep-intermediate` 11:34:48：`validate: totalNodes 2500 totalEdges 4130 totalLayers 16 tourSteps 16 issues=0 warnings=0`；`knowledge-graph.json` 2,584,859 B；`fingerprints.json` 411 文件 @691f253e；`meta.json` analyzedFiles 411、lastAnalyzedAt 2026-12-02T11:34:48+08:00。节点类型 function 1677／class 412／file 390／document 10／config 9／service 2；层大小 [19,8,6,38,36,25,18,27,34,34,29,15,34,44,13,31]（Σ411 distinct 411）；tour 16 步覆盖 77 个不同节点。
- `community_layers.py`（审计）：连通节点 767、8 个自然社区，按目录聚得干净（attacks／estimators／defences／preprocessing 各成社区），与 16 人工层方向一致（人工层更细）。
- `graph_pagerank.py`：前五 `art/utils.py` 0.077／`art/estimators/estimator.py` 0.057／`art/config.py` 0.053／`art/defences/preprocessor/preprocessor.py` 0.051／`art/estimators/classification/classifier.py` 0.035。
- `onboard_prep.py`（**位置参数**）11:35:10：`onboard-input.json` 361,826 B（layers 16／tour 16／hubs 30）。
- `intermediate/` 保留到 DOCS 落盘（264 条目：batch-*.json、assembled-graph*.json、layers/tour/phase4-input、_anchors/、_E3_snap/、_LT_snap/、各快照目录）。
- DOCS 任务书 `TASKBOOK-D-ART-DOCS.md`（11:4x）：输出根 `讲透ModelOps/trusted-ai_adversarial-robustness-toolbox/`（目录已有 repo-docs/ 12 文件），ONBOARDING 八节＋explain 12 篇按层分工，§3 列 11 条已核实的坑与勘误。待派（排在 LF-H 之后）。
