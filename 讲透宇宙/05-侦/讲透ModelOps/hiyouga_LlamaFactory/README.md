# hiyouga/LlamaFactory 知识单元（2026-12-10，commit aef9c06，版本 0.9.6.dev0）

LlamaFactory：大模型微调框架，仓内**两代架构并行**——v0（默认路径，`api, webui > chat, eval, train > data, model > hparams > extras` 六层）与 v1（实验代，`USE_V1=1` 切换，`trainers > core > accelerator, plugins, config > utils`），两代零共享（v1 不 import v0 的任何模块）。本地克隆 `/usr-data/data2/aiplus/model-ops/repos/hiyouga/LlamaFactory`（model-ops D 阶段 M 档「微调框架（怎么训）」代表仓，与「模型分发（怎么拿）」huggingface_hub、「知识编辑（怎么改）」EasyEdit 并列）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 复用既有单元（上游快照，本目录不重复放） | `../讲透AI-10K/hiyouga__LlamaFactory/` |
| understand 图谱 | ✅ 1560 节点 / 2978 边 / 16 层 / 16 步 tour（2026-12-07 12:58 finalize），validator 0 issues 0 warnings，fingerprints 448 文件全入图 | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `meta.json`；批产物无 notes 字段，无 NOTES-DIGEST；intermediate 归档后已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 16127 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（7527–9950 不计空格字符，各 6 节） | `explain/explain-NN-*.md`：01 根目录工程配置、数据登记、依赖与 Docker · 02 入口链与 v0 超参、extras 常量 · 03 v0 数据层：模板、数据集与处理器 · 04 v0 模型加载与补丁 · 05 v0 六阶段训练主线 · 06 v0 高级训练后端与 vendored 第三方 · 07 v0 对话、API、评测与 WebUI · 08 v1 核心引擎（accelerator／config／core） · 09 v1 工具箱、训练器与采样器 · 10 v1 模型插件与算子库 · 11 v1 数据、训练器与采样器插件 · 12 示例与脚本工具箱 |

扫描范围 448 文件（`.understandignore` 裁掉 `/tests/` `/tests_v1/` `/docs/`、`data/` 下的 demo 数据文件、`/assets/`、图片音视频、`/.claude/` `/\.agents/`、`.github/workflows/` 与 ISSUE_TEMPLATE、LICENSE 等根级杂项）。节点构成：function 893 / class 219 / file 278 / config 122 / document 48，448 个文件级节点全部入图；按扩展名 .py 266 / .yaml 105 / .txt 27 / .md 21 / .json 10 / 无扩展名 5 / .sh 4 等。边构成：contains 1112 / imports 899 / calls 578 / documents 153 / depends_on 119 / inherits 116 / configures 1；悬空边 0，importMap 推断边 0（merge 后已剔）。16 层里最大的是「示例与脚本」139、「数据登记、依赖清单与 Docker」49、「v1 model_plugins」29、「v1 核心：accelerator 等」28、「v0 训练线（六阶段）」27；tour 16 步覆盖 63 个节点（t01 工程配置 → t02 入口链 → t03 参数体系 → t04–t08 v0 五层 → t09–t12 v1 四层 → t13–t14 示例 → t15–t16 数据登记与脚本）。

验收（2026-12-07 批阶段、2026-12-10 文档阶段，主会话独立复核）：
- **批阶段**：39 批 65 件全部落盘并验收后 merge，E3 回补 1 个最小节点＋1 条边前缀更正，merge 回补的 1 条推断 imports 边是外部库 `hyper_parallel` 的后缀误配已删；imports TRUE 875／24 条命名空间包相对导入＝量具假阳；community 16 社区。**覆盖缺口**：被裁的 `tests/` `tests_v1/` 不在图里。
- **文档锚**：`文件:行` 全锚 **615 个**（ONBOARDING 122 ＋ explain 493）`anchor_verify.py` 全界内 0 坏；另有约 750 个「全路径不带行号＋短锚 `:N`」写法的短锚，主会话用临时脚本按「同行左邻路径」归位后把所引源码行整行打出来逐个对读；收尾用 `model-ops/tools/docs_anchor_check.py`（T8）全量复跑一遍 `DOCS-ANCHOR result=PASS files=12 nofile=0 oob=0 orphan=0`，它又抓出 3 处短锚被行内裸提及劫持的归属错（`cli.py`／`trainer_state.json`／`trainer_log.jsonl` 之后的短锚），已改写为全路径。
- **主会话就地修订约 73 处**（逐条 `count==1` 断言替换），按类型：① 计数与行数——v1 `core/utils/` 是 6 文件非 7、v1 core＋rendering＋utils 共 2,656 行（原写约 3,925）、`trainers/` 4 文件非 5、`utils/` 11 文件 865 行（原写 13 文件 1,038 行）、`kernels/` 2,388 行／四个 ops 子目录（原写 2,791／五个）、训练器插件层 15 个非空文件＋7 个空文件（原写 13＋9）；② 事实错——v1 仍 import `accelerate`（`core/model_engine.py:33` 等 3 处，原写「不再依赖 accelerate」）、`Dim` 枚举是 `MP_REPLICATE/MP_SHARD/DP/CP` 四维（原写 dp/tp/pp/cp）、`lr_scheduler` 零注册实现时配了 `lr_scheduler_config` 会报错而非落默认、fsdpturbo 的模型白名单是 `model_specs.py` 的注册表（其余在 `engine.py:126-129` 抛 `ValueError`）、v0 的 `find_all_linear_modules` 在 `model_utils/misc.py:28` 且按模型类型追加禁改模块（原写「v1 无 mm_projector 特例」）、`loftq_init` 没有收尾回调（原写「同理」）、CLI `astream_chat` 在 `chat_model.py:129`（原锚到类行 `:39`）、rm 的 metric 是 `ComputeAccuracy` 类（原写 `compute_accuracy`）、qwen3 LoRA 范例脚本各 flag 的行号整体偏 1–2 行；③ **短锚归属错 9 处**——短锚左邻的路径不是它所指的文件（如「换 `PackedSupervisedDatasetProcessor`（`:146`）」左邻是 `template.py`，实指 `processor/supervised.py:146`；NPU Dockerfile 第 38–42 行写在四个 requirements 路径之后），已全部改写为全路径；④ 同名异物与措辞——「适配器三函数」实为两个＋合并导出入口、`TrainerCallback` 是无基类普通类不是 ABC、「注册 id 是 YAML 里的键」实为 `name` 字段值、组批策略报错文案（仓内没有「unknown batching strategy」这句）。
- **工人自改**：explain-03 的 7 处数字（`loader.py` 336 行／`data_utils.py` 203／`converter.py` 425／`formatter.py` 159／`tool_utils.py` 1,202／`collator.py` 644／mm 插件 26 个类）、explain-08 的「九个非 `__init__` 文件 9,415 行」、explain-12 的 9 处（层 15＝139 文件而 26 只是代码文件子集、转换七件 617 行、推理评测 674 行等），主会话复核属实。
- 字节：ONBOARDING 23.0KB；explain 10.8–14.2KB，均在任务书目标带内（explain 不计空格 7,000–10,000；ONBOARDING 12,000–18,000）。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径，静态核实未运行）
- **decision 阶段「代码可达、产品面不暴露」**：`src/llamafactory/train/tuner.py:142-145` 有分派与专属 workflow，但常量表 `TRAINING_STAGES`（`src/llamafactory/extras/constants.py:127`）只有 SFT/RM/PPO/DPO/KTO/PT 六项——WebUI 选不到；入口处还是惰性 import（`tuner.py:143`），因为 GS1 线要整套钉版依赖（`requirements/gs1.txt`）。
- **CLI `eval` 子命令已停用**：`src/llamafactory/launcher.py:146-147` 直接 `NotImplementedError`；WebUI 的评测 Tab 走的也是 `train` 子进程（`src/llamafactory/webui/runner.py:389-390` 固定 `"train"`）。
- **模块加载期副作用**：`src/llamafactory/hparams/parser.py:55` import 时就跑 `check_dependencies()`（钉 transformers/datasets/accelerate/peft/trl 五包区间），`src/llamafactory/hparams/training_args.py:26` import 时按 `USE_MCA` 选 `TrainingArguments` 的基类——「只是 import 一下」也可能改变全局行为或直接报错。
- **`extras/logging.py` 是全仓 monkey-patch**：文件尾把 `info_rank0` 等三个方法挂到标准库 `logging.Logger` 上，任何 logger 实例（含第三方库的）都带上这三个方法；v1 改用 `_Logger` 子类（`src/llamafactory/v1/utils/logging.py:31`），不再碰标准库。
- **两份 README 不是逐行镜像**：训练方法表英文版 `README.md:370` 六列（含 OFT/QOFT），中文版 `README_zh.md:371` 只有四列——引用支持面以英文表为准。
- **文档落后于代码**：`formatting` 在 `src/llamafactory/data/parser.py:33` 是四值 Literal（alpaca/sharegpt/openai/gs1），`data/README.md:14` 只写 `{alpaca, sharegpt}`；模板注册数实测 129（`grep -c '^register_template('`，`src/llamafactory/data/template.py:946-2788`）。
- **`.env.local` 不生效**：`:.1` 自陈 "we do not support .env, just for reference"，`src/` 下零引用——它只是给人抄的环境变量清单。
- **两个 0 字节占位**：`.github/instructions-v0.md` 与 `instructions-v1.md` 存在但为空，别引用其「内容」。
- **同一依赖在不同镜像里版本口径不同**：`requirements/deepspeed.txt:1` 上限 `<=0.18.4`，XPU 镜像内另行钉 `deepspeed==0.19.6`（`docker/docker-xpu/README.md` 的 Design notes）。
- **v1 的「占位即现状」**：`v1/accelerator/profiler.py`、`v1/plugins/model_plugins/add_token.py`、`v1/plugins/sampler_plugins/{__init__,vllm}.py`、`v1/core/utils/callback.py` 都是 0 字节（v1 非 `__init__` 的 0 字节文件共 5 个）；`lr_scheduler.py` 只有插件类、零注册实现（`src/llamafactory/v1/core/base_trainer.py:212-219`：不配 `lr_scheduler_config` 就用常数学习率）；v1 仍 import `accelerate`（`core/model_engine.py:33` 的 `init_empty_weights`、DeepSpeed 后端插件）——依赖面是收窄不是清零。
- **v1 按设备自动开核**：`src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:32-35` 的 `_AUTO_KERNELS` 只给 NPU 四件与 SUPA 一件，CUDA 侧无自动核（`cuda_fused_moe` 要在 `kernel_config.name` 里显式写）。
- **fsdpturbo 是窄支持后端**：`src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdpturbo/model_specs.py:71-98` 只登记 `qwen3_moe` 与 `qwen3_5_moe`，其余 model_type 在 `engine.py:126-129` 抛 `ValueError`；v0 侧的 hyper_parallel 同理（`train/hyper_parallel/model_registry.py` 只登记 Qwen3 MoE 两族），MCA 与 Megatron Bridge 各有 `_check_model_support`。
- **两份 Muon、两套线性注意力资产并存**：v0 用 vendored 的 `src/llamafactory/third_party/muon/muon.py`（226 行，无 DTensor 适配，`train/trainer_utils.py:498` 消费）与 `third_party/triton/` 核；v1 用插件版 `v1/plugins/trainer_plugins/optimizers/muon_optimizer.py`（多出 DTensor 适配 `:30-48`）与 fsdp_turbo 的 fla 核——互不引用。
- **PiSSA 与 LoFTQ 不对称**：PiSSA 有「训练前（`scripts/pissa_init.py`）＋训练后（`PissaConvertCallback`，`src/llamafactory/train/callbacks.py:140`）」两半；`scripts/loftq_init.py` 只有前一半——`src/llamafactory/` 里检索不到 loftq 字样。
- **度量脚本的设备峰值表是硬编码**：`scripts/stat_utils/cal_mfu.py:86-98` 只认 H100/H800、A100/A800、V100、4090，其余型号直接 `NotImplementedError`。
- **脚本依赖两极**：`scripts/` 21 个脚本里 14 个零 import 主线（权重手术 4、checkpoint 转换 7、api_example 2、eval_bleu_rouge 1），7 个成建制 import 主线（`stat_utils/` 五件＋`vllm_infer.py`＋`bench_qwen.py`）——要与训练同口径的才复用，一次性操作一律解耦。
- **任务书勘误**（工人按源码纠正，已回写 DOCS 任务书口径）：`create_ui` 在 `src/llamafactory/webui/interface.py:38`（任务书写 `:106`）；launcher 十命令含 `eval`；`webui/manager.py` 70 行非 71；图谱层 15＝139 文件而 26 只是代码文件子集；数据层多个文件行数任务书写多（`loader.py` 352→336 等）。

## 任务书与事实素材
- 批分析 `TASKBOOK-D-LlamaFactory.md`、LT `TASKBOOK-D-LlamaFactory-LT.md`、DOCS `TASKBOOK-D-LlamaFactory-DOCS.md`、合并笔记 `NOTES-D-lf-merge-20261207.md`（均在 `/usr-data/data2/aiplus/model-ops/`）；批产物无 notes 字段，本仓无 NOTES-DIGEST；intermediate 归档件在 `model-ops/_raw/accept-scripts-20261130/lf-understand-intermediate-20261210.tar.gz`（可由 `scan-result.json` 重跑再生）。

## 勘误（2026-12-10）

- 图谱节点摘要里 **30 处文件级行数多计 1**（批分析工人用 `split('\n')` 计数，文件以换行结尾时多算一行；主会话对 12 个终图做行数普查时抓出）——已按 `nl -ba` 末行口径就地改正（`data/parser.py` 150→149、`extras/logging.py` 161→160、`extras/misc.py` 399→398、`model/patcher.py` 545→544、`hparams/finetuning_args.py` 673→672 等）。节点／边数不变（1560／2978），validator 仍 0 issues 0 warnings；intermediate 归档包里的旧数字未回改。精讲文档不受影响（当时验收已按 `wc -l` 核过）。
- **同日晚二次更正 2 处（不是多计 1 的那类）**：量具 `model-ops/tools/linecount_check.py` 落盘后对 13 个终图回溯普查抓出——`v1/config/training_args.py` 的文件级摘要原写「177 行」，那是 dataclass 本体（`src/llamafactory/v1/config/training_args.py:28-204`）的长度，文件是 204 行，已改写明；`model/model_utils/misc.py` 77→86（精讲 explain-04 当时写的就是 86）。节点／边数不变，validator 仍 0 issues 0 warnings。
