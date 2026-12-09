# explain-02 · 入口链与 v0 超参、extras 常量（图谱层 2＋层 5）

> 覆盖 6＋16＝22 个文件级节点：三个薄入口＋包门面＋双 launcher；`hparams/` 九文件与 `extras/` 七文件。这一层回答两个问题：**命令怎么进来**、**配置怎么变成强类型对象**。

## 1. 角色定位

入口链是仓库的「总机」：`llamafactory-cli` 装好后就一个命令，靠子命令与环境变量分流到训练、推理、服务、界面。`hparams/` 是「配置的宪法」：所有 YAML 键在此声明为 dataclass 字段并互斥校验；`extras/` 是被全仓 import 的常量与工具底座（PageRank 前五里有三个在这层：`extras/constants.py`、`extras/logging.py`、`extras/__init__.py`）。

## 2. 内部结构

**入口六文件**（图谱层 2）：

- `src/llamafactory/cli.py`（31 行）：`main()` 在 `src/llamafactory/cli.py:16`，核心就 9 行——`src/llamafactory/cli.py:19` `is_env_enabled("USE_V1")` 为真导入 v1 launcher，否则导入 v0，然后统一 `launcher.launch()`（`src/llamafactory/cli.py:24`）。`__main__` 块（`:27-30`）做 `multiprocessing.freeze_support()`。
- `src/llamafactory/launcher.py`（185 行）：`launch()` 在 `src/llamafactory/launcher.py:38`。两个细节值得背下来：①`src/llamafactory/launcher.py:57-58`——`USE_MCA` 或 `USE_MEGATRON_BRIDGE` 时强制 `FORCE_TORCHRUN=1`；②`:60-61` train 命令在 `FORCE_TORCHRUN` 或（多卡且非 ray 且非 kt）时走 torchrun 子进程。torchrun 参数全从环境变量取（`:64-68`：NNODES/NODE_RANK/NPROC_PER_NODE/MASTER_ADDR/MASTER_PORT），弹性分支认 `RDZV_ID/MIN_NNODES/MAX_NNODES/MAX_RESTARTS`（`:74-77`），`OPTIM_TORCH`（默认开，`:80-83`）注入 `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` 与 `TORCH_NCCL_AVOID_RECORD_STREAMS=1` 两项 DDP 优化。子命令分派见 explain-07/OB 第 2 节（十命令，`eval` 在 `:146-147` 直接 `NotImplementedError`）。
- `src/llamafactory/v1/launcher.py`（188 行）：v1 镜像，命令集换血为 train/sft/dpo/rm/chat/merge/env/version/help，分布式判定在 `src/llamafactory/v1/launcher.py:48`。
- `src/train.py`：`src/train.py:15` 导入 `run_exp`，`main()`（`:18-19`）直接调用；`_mp_fn`（`:22-24`）是 TPU xla_spawn 入口。
- `src/webui.py`：`main()` 读 `GRADIO_IPV6/GRADIO_SHARE/GRADIO_SERVER_NAME` 三个环境变量后 `fix_proxy`，`src/webui.py:27` `create_ui().queue().launch(...)`。
- `src/api.py`：`src/api.py:24-25` 构造 `ChatModel` 与 `create_app`，`:26-27` 读 `API_HOST/API_PORT`，`:29` `uvicorn.run`。
- `src/llamafactory/__init__.py`（31 行）：包门面 docstring 即架构说明——`src/llamafactory/__init__.py:18` 写明 v0 分层 `api, webui > chat, eval, train > data, model > hparams > extras`，`:20-25` 列六个常用环境变量（DISABLE_VERSION_CHECK/RECORD_VRAM/FORCE_TORCHRUN/LLAMAFACTORY_VERBOSITY/USE_MODELSCOPE_HUB/USE_OPENMIND_HUB）；`:28` 只 re-export `VERSION`。

**hparams 九文件**（图谱层 5）：

- `src/llamafactory/hparams/parser.py`（767 行）参数总闸：`read_args`（`:118`）支持 YAML/JSON＋CLI 覆写；`_parse_args`（`:170`）统一 HfArgumentParser 出入口；`get_train_args`（`:433`）按环境变量三选一——`USE_MCA`（`:435`）→`_parse_train_mca_args`、`USE_MEGATRON_BRIDGE`（`:437-445`，不可用直接 ImportError）→`_parse_train_mbridge_args`、默认 `_parse_train_args`（`:447`）。**模块加载期第 55 行就执行 `check_dependencies()`**（版本区间检查）。`_verify_model_args`（`:262`）与 `_check_extra_dependencies`（`:287`）是互斥校验主场。
- `src/llamafactory/hparams/finetuning_args.py`（672 行）：八个 mixin dataclass——`FreezeArguments`（`:20`）、`LoraArguments`（`:56`）、`OFTArguments`（`:126`）、`RLHFArguments`（`:168`）、`GaloreArguments`（`:263`）、`ApolloArguments`（`:302`）、`BAdamArgument`（`:353`）、`SwanLabArguments`（`:404`）——菱形组装成 `FinetuningArguments`（`:444-452`，八重继承，MRO：SwanLab→BAdam→Apollo→Galore→RLHF→Lora→OFT→Freeze）。
- `src/llamafactory/hparams/model_args.py`（790 行）：同样 mixin 风——`BaseModelArguments`（`:35`）、`QuantizationArguments`（`:276`）、`ProcessorArguments`（`:302`）、`ExportArguments`（`:355`）、`VllmArguments`（`:401`）、`SGLangArguments`（`:431`）、`KTransformersArguments`（`:463`）——组装成 `ModelArguments`（`:728-736`，七重继承）。
- `src/llamafactory/hparams/training_args.py`（153 行）：`src/llamafactory/hparams/training_args.py:26` 模块加载期按 `USE_MCA` 选基类（mcore_adapter 的 `McaSeq2SeqTrainingArguments` 或 transformers 原版，`:29` 不可用即报错）；`RayArguments`（`:40`）、`ProfilerArguments`（`:68`）、`Fp8Arguments`（`:120`）三 mixin＋`TrainingArguments`（`:143`，四重继承）。
- `src/llamafactory/hparams/data_args.py`（204 行）单类 `DataArguments`（`src/llamafactory/hparams/data_args.py:23`）；`evaluation_args.py`（60 行）、`generating_args.py`（83 行）、`megatron_bridge_args.py`（193 行）同理各一个小 dataclass 族。
- `src/llamafactory/hparams/__init__.py`（39 行）：`src/llamafactory/hparams/__init__.py:15-22` re-export 八类＋parser 五函数，`:25-38` `__all__` 十三项——全仓 `from ..hparams import` 都落这里（图谱 54 条入边，全仓依赖汇聚点之一）。

**extras 七文件**：

- `src/llamafactory/extras/constants.py`（3,742 行）全局常量与模型注册表：占位符 `IMAGE_PLACEHOLDER`（`:52`）/`VIDEO_PLACEHOLDER`（`:142`）/`AUDIO_PLACEHOLDER`（`:24`）均可环境变量覆写；`DATA_CONFIG = "dataset_info.json"`（`:37`）；`IGNORE_INDEX = -100`（`:50`）；`METHODS = ["full", "freeze", "lora", "oft"]`（`:95`）与 `PEFT_METHODS = {"lora", "oft"}`（`:115`）；`TRAINING_STAGES`（`:127`，六项 SFT/RM/PPO/DPO/KTO/PT）与 `STAGES_USE_PAIR_DATA = {"rm", "dpo"}`（`:136`）；五个 StrEnum——`AttentionFunction`（`:149`）、`EngineName`（`:157`）、`DownloadSource`（`:163`）、`QuantizationMethod`（`:170`）、`RopeScaling`（`:184`）；`SUPPORTED_MODELS = OrderedDict()`（`:121`）注册表本体，`register_model_group`（`:191`）在文件内被调用填充。
- `src/llamafactory/extras/env.py`：`VERSION = "0.9.6.dev0"`（`src/llamafactory/extras/env.py:22`，pyproject 动态版本的正源）；`print_env`（`:25`）打印全栈版本（`llamafactory-cli env` 的实现）。
- `src/llamafactory/extras/logging.py`（160 行）：`_Logger`（`:68`）加 `info_rank0/warning_rank0/warning_rank0_once` 三方法（`:71-77`），文件尾把这三个方法 monkey-patch 挂到标准库 `logging.Logger` 上；`LoggerHandler`（`:34`）是 LlamaBoard 网页日志重定向器。
- `src/llamafactory/extras/misc.py`（398 行）：设备五后端探测（`get_current_device` `:161`、`get_device_name` `:179`、`get_device_count` `:208`）、`check_dependencies`（`:112`）钉 transformers/datasets/accelerate/peft/trl 五包区间、`is_env_enabled`（`:289`）、`calculate_tps`（`:121`）、`fix_proxy`（`:389`）、`find_available_port`（`:380`）。
- `src/llamafactory/extras/packages.py`：21 个可选依赖探测函数（`is_pyav_available` `src/llamafactory/extras/packages.py:42` 起）＋版本比较（`is_transformers_version_greater_than` 带 lru_cache）；transformers>=5.3.0 时猴补丁 `import_utils._is_package_available`。
- `src/llamafactory/extras/ploting.py`：`plot_loss` 读训练状态文件的 `log_history` 画双曲线；`src/llamafactory/extras/__init__.py` 是 0 字节包身。

## 3. 外部连接

- 入口链向下：train→`src/llamafactory/train/tuner.py:167` `run_exp`；chat→`src/llamafactory/chat/chat_model.py` 的 `run_chat`；api→`src/llamafactory/api/app.py` 的 `run_api`；export→`src/llamafactory/train/tuner.py:180`；webui/webchat→`src/llamafactory/webui/interface.py`（`run_web_ui` `:91`/`run_web_demo` `:100`）。
- `hparams` 被谁消费：四个 dataclass 是 `train/` 各 workflow、`model/loader.py`、`data/loader.py`、`chat/` 三引擎的公共参数语言；`src/llamafactory/hparams/__init__.py:15-22` 是唯一进口。
- `constants.py` 被全仓 55 处 import（图谱入边数）：`TRAINING_STAGES` 驱动 `tuner.py` 分派与 WebUI 阶段下拉、`DATA_CONFIG` 驱动数据注册表文件名、`SUPPORTED_MODELS` 驱动模型合法性检查。
- torchrun 重入闭环：`src/llamafactory/launcher.py` 拉起 torchrun 时 `file_name=__file__`（`:106`）——即重新执行本文件的 `__main__` 块，在分布式语境下直接跑 `run_exp`。

## 4. 数据流

一条 `llamafactory-cli train cfg.yaml` 的参数之旅：`cli.py:main()` 分流 → `launcher.launch()` 判 torchrun 条件（多卡/FORCE_TORCHRUN/ray/kt）→ 单卡直入 `run_exp`（`src/llamafactory/train/tuner.py:167`）→ `read_args`（`src/llamafactory/hparams/parser.py:118`）读 YAML（CLI 键值对覆写）→ `get_train_args`（`src/llamafactory/hparams/parser.py:433`）按 MCA/mbridge/默认三路 `_parse_*_args` 实例化 dataclass → 互斥校验（`predict_with_generate` 只许 SFT 等，`src/llamafactory/hparams/parser.py:456-458`）→ 四/五个强类型对象注入 workflow。环境变量在两处早读：launcher 层的 `FORCE_TORCHRUN/NNODES/...`（进程拓扑），parser 层的 `USE_MCA/USE_MEGATRON_BRIDGE`（参数体系选型）。

## 5. 设计决策

- **mixin dataclass 菱形继承**而不是一个大平面类：LoRA/OFT/RLHF/GaLore 等方法各自成块，`FinetuningArguments`（`src/llamafactory/hparams/finetuning_args.py:444-452`）与 `ModelArguments`（`src/llamafactory/hparams/model_args.py:728-736`）只在末端组装——加一种微调方法＝加一个 mixin，不动组装处。
- **模块加载期副作用**是这层的暗礁：`src/llamafactory/hparams/parser.py:55` 的 `check_dependencies()`、`src/llamafactory/hparams/training_args.py:26` 的 `USE_MCA` 基类选择都发生在 import 时——「只是 import 了一下」也可能改变全局行为。
- **环境变量即路由**：`USE_V1`（代际）、`USE_MCA`/`USE_MEGATRON_BRIDGE`（训练后端）、`FORCE_TORCHRUN`（进程拓扑）都是 env 而非 YAML 键——配置文件管「训什么」，环境变量管「用哪套代码怎么跑」。
- `extras/logging.py` 把 rank0 方法挂到标准库 Logger 是全仓 monkey-patch——任何 `logging.getLogger(...)` 实例（含第三方库的）都会带上这三个方法，便利与污染并存。
- `TRAINING_STAGES`（`src/llamafactory/extras/constants.py:127`）六项里**没有 decision**：decision 阶段在 `src/llamafactory/train/tuner.py:142-145` 有分派、有专属 workflow，但常量表不登记它——WebUI 因此选不到（勘误钉版）。

## 6. 新人提示

- 查一个 YAML 键的定义与默认值，路径是 `hparams/` 对应文件 grep 键名——四个 dataclass 的字段注释就是配置文档本体；「默认值」以字段签名行为准，不要信 docstring 转述。
- 多卡没起来先看 `src/llamafactory/launcher.py:60-61` 的条件：ray 与 kt 都会**抑制** torchrun；`USE_MCA`/`USE_MEGATRON_BRIDGE` 则强制 torchrun（`:57-58`）。
- 版本冲突报错来自 `src/llamafactory/extras/misc.py:112` `check_dependencies`（transformers/datasets/accelerate/peft/trl 五包区间），且它在 parser 模块加载时就跑（`src/llamafactory/hparams/parser.py:55`）——报错栈可能看不到你自己的代码。
- `llamafactory-cli env`（`src/llamafactory/extras/env.py:25` `print_env`）一键打印全栈版本，报 issue 前先贴它。
- 读 `constants.py` 别整读：3,742 行里自 `src/llamafactory/extras/constants.py:207` 起基本是 `register_model_group` 的重复调用（模型注册表数据），看常量看 `src/llamafactory/extras/constants.py:24-191` 这一段就够。
