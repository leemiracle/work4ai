# NOTES-D-lf-merge · LlamaFactory merge 链（主会话 2026-12-07 12:27–12:40）

> 对象：`/usr-data/data2/aiplus/model-ops/repos/hiyouga/LlamaFactory`（HEAD `aef9c06`）。执行者＝TUI session `0f874413`＝PID 31123 pts/5。数字全部工具现算；快照与脚本在 `/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/`（下称 `$A`）。

## 1. 步骤与读数

| 步 | 钟点 | 读数 | 快照／脚本 |
|---|---|---|---|
| 批 37 落盘（LF-I，general／fable，12:01–12:16） | 12:16 | 五片 `batch-37-part-{1..5}.json`：53n／127e（function 26／file 17／config 6／document 2／class 2；documents 74／contains 28／calls 14／imports 6／depends_on 5）；工人自检 verify b37 FAIL 0、coverage 应建 28 缺 0、GATE 全 PASS（p3 WARN 5／p5 WARN 1＝跨文件引用）、anchor_table_check 186 锚 0 坏 | 进度 `_LF-LF-I_progress.txt` |
| 主会话验收批 37 | 12:32–12:34 | 复跑四闸一致：`verify --final` 由 6 FAIL 降到 2、coverage 28／0、锚 186／0 坏、`calls_check` `{'direct': 3, 'UNVERIFIED': 5, 'same-file': 6}`（5 条 UNVERIFIED＝实例化形态真边：`DummyDataset(…)`、`MultiModalDataCollatorForSeq2Seq(…)`、`CustomSeq2SeqTrainer(…)`、`LogCallback()`、`ChatModel(…)`）；语义抽验约 40 条数字与报错文案（`--seed` 默认 41、`openai>=1.5.0`、`API_PORT` 8000、`vocab_size` 32768、`1176`、`4.34.0`、`intermediate_size // 2`、`kv_channels`、`num_proc=8`、`"5GB"`、`pissa_niter_`、`spk_dict.pt`、三份 yaml 的 lr／max_steps／freeze_trainable_layers／lora_alpha 等）逐条对上，更正 0 | — |
| **剩余 E3 pending 的归因更正** | 12:33 | 10:27 我把 6 个 FAIL 全记成「指向批 37」——其中 b1 的 2 处（符号级）与 b3 的 1 处是存量问题：b1＝`batch-1-part-3` 的两条 calls 边指向 `class:…distributed/interface.py:DistributedPlugin`，批 2 没给这个 3 行类建节点；b3＝`batch-3-part-2` 的 depends_on 边把 `data/dataset_info.json` 写成 `file:` 前缀（盘上真节点是 `config:`）。工人（LF-I）定位并如实上报 | — |
| E3 回补（主会话内联） | 12:34 | b2p3：加最小节点 `class:src/llamafactory/v1/plugins/trainer_plugins/distributed/interface.py:DistributedPlugin` [72,74]＋contains 边＋inherits 边（→`v1/utils/plugin.py:BasePlugin`）＋2 锚；b3p2：边目标前缀 `file:`→`config:`。改后 `verify --final` **39 批 1560n／2978e FAIL 0**（WARN 7＝N3 tags<3 与 1 个 N4）、GATE b2p3 `PASS FAIL=0`、anchor_table_check 155 锚 0 坏 | `$A/lf-e3-snap-1207/`（4 件改前） |
| 认领 L2 | 12:38 | `/usr-data/data2/kylin/.understand-queue-PROGRESS.md` 末行（首次写入时反引号被 bash 当命令替换吃掉两处，12:39 改写） | — |
| 批文件快照 | 12:38 | 65 件 453,454 B（60 批件＋5 片 b37＋`_anchors/`＋`_GATE_ALLOW.json`） | `$A/lf-batch-files-pre-merge-1207.tar.gz` |
| unify（`unify_nodes.py --repo … --write`） | 12:38 | `__init__.py` file 节点 name 改成目录名；verify WARN 由 7 升到 53＝N4「name≠basename」（这些改名，预期项）＋N3 tags<3（unify 不动 tags） | 同上快照（改前） |
| merge（`merge-batch-graphs.py <仓根>`） | 12:38 | Input 1560n／2978e → Output 1560n／2978e；`Recovered 1 imports edges from importMap (448 entries scanned)` → assembled 2979 边 | `$A/lf-assembled-graph.pre-prune-1207.json` |
| 剔回补的推断边（主会话内联） | 12:39 | 唯一一条：`train/hyper_parallel/loader.py → train/hyper_parallel/__init__.py`——源文件写的是 `from hyper_parallel import init_empty_weights`（**外部库**），扫描器后缀匹配到仓内同名包的 `__init__.py`；假阳性，删除。删后 assembled 边集合与批产物边并集**逐对相等**（2978） | 同上 |
| 悬空边（`dangling_edges.py`） | 12:39 | `id set equal: True`；`batch edges not in assembled: 0 | assembled not in batch: 0`；悬空 0 | — |
| imports 边对源（`imports_truth_rootfix.py`） | 12:39 | imports 边（两端均为扫描集 py）900：TRUE 875／FALSE 25——FALSE＝三个无 `__init__.py` 命名空间包目录下的相对导入（`parallelization` 13、`samplers/cli_sampler.py` 6、`kernels/ops/linear_attention/fla.py` 5，量具对命名空间包的包根判错，12-02 LF-C 验收已逐条回源为真）＋已删的那条回补边；REV 0／DYN 0／MISSING 待补 0 | `/tmp/mo-1207/lf_truth_batch.txt`（会清空，结论以本表为准） |
| 压缩输入（`phase4_prep.py <仓根>`，位置参数） | 12:39 | `phase4-input.json` 718,997 B：file 级节点 **448**、边 1172（of 1560n／2978e） | — |

`assembled-graph.json`（≈1.99MB）：1560 节点／2978 边（contains 1112／imports 900／calls 578／documents 153／depends_on 119／inherits 116／configures 1）。

## 2. 边口径备注

- **imports 的账**：任务书口径 imports 真值 899（批内 415／跨批 484）；批产物 imports 边 899，merge 回补 1 条时为 900。真值工具是在删回补边**之前**跑的：900 条里 TRUE 875／FALSE 25；FALSE 25＝24 条命名空间包相对导入（量具假阳，边真）＋1 条回补边（假阳性，已删）。删后终图 imports 899＝875 TRUE＋24 条量具假阳。
- **merge 不丢边**：本仓入图文件不含 tests/，没有 in-file `tested_by` 边，无需回补。
- **E3 pending 的教训**：`verify --final` 的「E3 pending(他批未落盘，预期)」在目标批落盘后仍不消的，就是存量缺口（缺节点或边前缀笔误），要逐处定位而不是按批号归因——10:27 的归因错了 3 处。

## 3. 下一步

LT 工人按 `TASKBOOK-D-LlamaFactory-LT.md`（16 层骨架＝`$A/lf-layers-skeleton-1202.json`，448 节点全归层机验）写 `layers.json`／`tour.json` → 主会话回源核 LT 文本（整行打印，层名 ≤20 字机验）→ `community_layers.py` → `finalize_graph.py --keep-intermediate` → `graph_pagerank.py`／`onboard_prep.py` → DOCS（ONBOARDING＋explain 12；config/document 为主的单元）→ 归档 `讲透ModelOps/hiyouga_LlamaFactory/`＋单元 README＋`UNDERSTAND.md` 行 → 清 intermediate（先归档）。

已知待写进单元 README 的源码级观察：`scripts/convert_ckpt/tiny_qwen3.py:20-27` 给 `Qwen3Config` 传了 `image_size`／`vision_output_dim`（视觉参数进了纯文本配置类）；`examples/v1/train_freeze` 等示例的 `TRAINING_STAGES` 未登记 decision 阶段（LF-G 工人勘误，见 `_LF-G_MAIN-ACCEPT.md`）。

## 4. LT → finalize（12:47–12:58）

| 步 | 钟点 | 读数 |
|---|---|---|
| LT 工人（general／fable，12:47–12:54） | 12:54 | `layers.json` 16 层／448 节点、`tour.json` 16 步；自检 `layers 16 tour 16 assigned 448 unique 448 total 448`、tour 各步 3–5 个节点、坏 id 0；与骨架逐层 nodeIds 全等（6 个层名因骨架超 20 字被缩名：v0 训练线（六阶段）／v0 高级训练后端／v0 vendored 第三方／v1 核心：accelerator 等／v1 工具、训练器与采样器／v1 训练器与数据插件） |
| 主会话回源核 LT 文本（12:55–12:56） | 12:56 | 16 层摘要＋16 步描述通读，更正 0；抽核 14 处数字与结构全部现算对上——Makefile 六目标（build／commit／license／quality／style／test）、`CLAUDE.md → .ai/CLAUDE.md` 软链、`data/processor` 7、`model/model_utils` 16、`hparams` 9、`chat` 6、`webui` 10＋`components` 9、`v1/config` 7、`v1/accelerator/profiler.py` 0 字节、`sampler_plugins/vllm.py` 0 字节、`data/dataset_info.json` 顶层 105 键、`TRAINING_STAGES` 在 `extras/constants.py:127-134` |
| 工人对任务书 §3 的勘误（成立） | 12:54 | ①`setup.py` 在 HEAD aef9c06 不存在（打包只走 pyproject.toml）；②`chat/kt_engine.py` 不存在（chat 六文件＝`__init__`＋base_engine＋chat_model＋hf_engine＋sglang_engine＋vllm_engine，KTransformers 只在 examples/）；③`TRAINING_STAGES` 起始行 127 非 128；④`webui/runner.py` 是 Popen 子进程管理器（非线程驱动） |
| `finalize_graph.py --keep-intermediate` | 12:57:59 | `validate: totalNodes 1560 totalEdges 2978 totalLayers 16 tourSteps 16 issues=0 warnings=0`；`knowledge-graph.json` 1,788,576 B；fingerprints 448 文件 @aef9c06f；`meta.json` analyzedFiles 448 |
| `community_layers.py`（审计） | 12:58 | 连通节点 449、16 个自然社区（最大两个 144／126 节点都在 `src/llamafactory` 下；三个 2 节点小社区是 `examples/extras` 与 `scripts/llama_pro.py`／`pissa_init.py`、`src/train.py` 的 documents 边）；工具的路径标签只到二级目录，与 16 人工层的方向不冲突（人工层按 v0／v1 与职责切，更细） |
| `graph_pagerank.py` | 12:58 | 前五：`extras/constants.py` 0.0608、`v1/utils/types.py` 0.0361、`extras/logging.py` 0.0361、`hparams/__init__.py` 0.0346、`extras/__init__.py` 0.0300 |
| `onboard_prep.py` | 12:58 | `onboard-input.json` 398,740 B（layers 16／tour 16／hubs 30） |
