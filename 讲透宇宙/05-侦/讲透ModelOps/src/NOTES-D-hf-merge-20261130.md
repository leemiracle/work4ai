# NOTES-D-hf-merge · huggingface_hub merge 链收口（主会话 2026-11-30 04:41–04:56）

> 对象：`/usr-data/data2/repos/agent-repos/huggingface/huggingface_hub`（HEAD `1092497`，2026-09-29；`src/huggingface_hub/__init__.py:49` `__version__ = "2.1.0.dev0"`）。执行者＝TUI `a0480ec2`＝PID 2661760 pts/17（04:55:39 自检，无无头副本）。本文件的数字全部是工具现算（04:56 复检输出存 `/tmp/mo-audit-20261129/_hf_merge_final_check.txt`、`_hf_verify_0456.txt`、`_hf_imptruth_0456.txt`；/tmp 会清空，结论已抄在下）。

## 1. 步骤与读数

| 步 | 钟点 | 读数 | 快照 |
|---|---|---|---|
| unify（`unify_nodes.py --write`） | 04:43 | 12 个 `__init__.py` file 节点 name 改成目录名（如 `huggingface_hub/__init__.py`）：name 改 12、tags 改 7、触及 12 个文件；35 个批文件的节点集合与边数与快照逐件一致 | `_mainfix_snap/batch-files-pre-unify-0441.tar.gz`（35 件） |
| 结构闸（`verify_batches.py --final`） | 04:56 复跑 | `TOTAL 批 17 \| nodes 2226 edges 3855 \| FAIL 0 WARN 14`；WARN＝N4 ×12（改名后的 name≠basename，预期）＋N3 ×2 行（`tags<3 的节点 3 个`／`4 个`，共 7 个节点） | — |
| merge（`merge-batch-graphs.py`） | 04:44 | `Recovered 42 imports edges from importMap (227 entries scanned)` → assembled 3897 边 | `assembled-graph.pre-mainfix-0444.json`（3897 边） |
| 剔回补的推断边（`hf_prune_recovered.py`） | 04:44 | 42 条全是 imports、source 全为 file 节点；按目标 `dataclasses.py` 37／`cli/collections.py` 2／`utils/logging.py` 2／`inference/_generated/types/__init__.py` 1——逐条回源，源文件并不 import 目标模块，属扫描器 importMap 推断边的假阳性 → 3855 边（removed 42／added 0，节点集合不变） | 同上 |
| 悬空边（`dangling_edges.py`） | 04:56 复跑 | `id set equal: True`；`batch edges not in assembled: 0 \| assembled not in batch: 0`（入图后与批文件并集完全一致）；悬空 0 | — |
| imports 边对源（`imports_truth.py`） | 04:56 复跑 | imports 边 766：TRUE=766（全为 0 跳＝直接 import）；作用域 module 661／TYPE_CHECKING 63／函数内 42；FALSE 0／REV 0／DYN 0／SKIP 0／待补 0 | — |
| 压缩输入（`phase4_prep.py`） | 04:44 | `phase4-input.json` 427,401 字节：`fileNodes` 227（file 204／document 17／config 6）、`importEdges` 766、`allEdges` 831（imports 766／depends_on 40／documents 23／configures 2）、`stats` {totalNodes 2226, totalEdges 3855, fileLevelNodes 227, condensedEdges 831} | — |

`assembled-graph.json`（2,589,293 字节）：2226 节点／3855 边（contains 2015／imports 766／calls 737／inherits 272／depends_on 40／documents 23／configures 2）。

## 2. 边口径备注

- **E3 回补**（11-29 11:41 验收）：13 条边＋1 条悬空边改目标已在批文件里，merge 自动带上。
- **calls 假边更正**（11-29 11:44–11:57）：删 7 补 6，3856 → 3855。
- **calls 未证实边**（`calls_check` 口径）56 条＝b4 48＋b16 2＋b1 3／b2 1／b8 1／b9 1，此前均已逐条回源为真（b4 的表在 `NOTES-D-hf-calls-b4.md`；b16 两条＝`utils/check_hardware_flavors.py` L209／L210；其余 6 条＝别名导入／继承／私有方法）。
- **复核覆盖**：H1–H14 逐节点复核 1651 节点（23 片）；附录后产出的 b2 六片／b8／b9／b10／b11／b13／b14 共 575 节点为抽样验收（22 个代码节点＋6 个文档节点逐条读整段源码，事实错 0）——这一局限须写进该仓 README。
- **已知口径局限**：同一全路径同名的多个定义（闭包／内层函数、同文件内重复 `def _` 注册实现）只建首个节点（附录 §7）；12 个 `__init__.py` 节点 name 是目录名、id 不变（取节点一律用 `id`）。

## 3. 下一步（写于 merge 收口时；LT → finalize 已完成，现行状态见 §4）

LT 工人按 `TASKBOOK-D-huggingface_hub-LT.md` 写 `layers.json`（16 层）与 `tour.json`（16 步）→ 主会话回源核 LT 文本 → `community_layers.py` → `finalize_graph.py`（与 DOCS 并行时带 `--keep-intermediate`；清理前归档 `_RV_snap/`、`_E3_snap/`、`_mainfix_snap/`、`_anchors/`）→ `graph_pagerank.py`／`onboard_prep.py` → DOCS（ONBOARDING＋explain 12）→ 归档 `讲透ModelOps/huggingface_hub/`。

LT 骨架（主会话按路径规则机验，16 层合计 227、未归层 0）：根目录 12／包入口与客户端核心 7／认证登录 3／仓库卡片与框架集成 10／下载与缓存 5／上传与提交 4／文件系统与存储桶 2／算力资源 API 7／序列化与热重载 8／推理客户端与 MCP agent 13／推理任务类型 36／推理提供商 22／CLI 33／utils 工具层 36／维护脚本·安装器·hf 壳包 17／发版工具链 12。

## 4. LT → finalize 收口（主会话 11-30 07:10）

- LT 工人 06:28:49 交 `layers.json`／`tour.json`；主会话逐字段回源更正 12 个字段（layers L05／L06／L11，tour t04／t06／t07／t08／t09／t10／t13／t14／t15），快照 `intermediate/_LT_snap/{layers,tour}.pre-mainfix-0647.json`，脚本 `hf_lt_fix.py`（归档 `_raw/accept-scripts-20261129/`）。
- `finalize_graph.py --keep-intermediate` 06:47:03：`knowledge-graph.json` 2,206,919 B＝2226n／3855e／16 层／16 步；`validate-report.json` issues 0／warnings 0；`fingerprints.json` 227 文件 @1092497a；`meta.json` analyzedFiles 227；`onboard-input.json` 282,416 B（layers 16／tour 16／hubs 30）。
- `intermediate/` 保留到 DOCS 落盘（`batch-*.json`、`assembled-graph.json`、`layers.json`、`tour.json`、`phase4-input.json`〔顶层键 fileNodes／importEdges／allEdges／project／stats〕、`_anchors/`、四个快照目录）。
- 待做：DOCS 工人（任务书 `TASKBOOK-D-huggingface_hub-DOCS.md`）→ 验收 → `notes_digest.py` → 清理归档 → 单元 README＋`UNDERSTAND.md` 行。
