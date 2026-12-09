# explain-08 · v1 核心：accelerator、config 与 core 引擎（图谱层 11：28 文件）

> 覆盖 28 个文件级节点：`src/llamafactory/v1/` 的包门面与 launcher＋`accelerator/` 四文件（含 `__init__.py`，实质三个模块）＋`config/` 七文件＋`core/` 五文件＋`core/rendering/` 四文件＋`core/utils/` 六文件。这一层回答：**实验代 v1 用什么底盘替换 transformers Trainer 体系**。

## 1. 角色定位

v1 是与 v0 并行的重写（`USE_V1=1` 切入，见 explain-02）。它的核心主张：不再把训练循环托付给 transformers Trainer，而是自建三引擎——`DataEngine`（数据）、`ModelEngine`（模型）、`BaseTrainer`（循环），底下垫一层自己的分布式抽象 `DistributedInterface`（不再依赖 accelerate 的进程模型）。config 侧也换了范式：从「大而全 dataclass＋mixin 菱形继承」换成四个平铺的参数类＋插件字典。rendering 子包接管 v0 `template.py` 的职责（消息→token 串），且直接优先用 tokenizer 自带 chat_template。

## 2. 内部结构

**入口**：`src/llamafactory/v1/launcher.py`（188 行）——`launch()`（`src/llamafactory/v1/launcher.py:34`）是 `src/llamafactory/cli.py:19` 在 USE_V1 下的落点；命令集 train/sft/dpo/rm/chat/merge/env/version/help（`src/llamafactory/v1/launcher.py:31` 的 `_DIST_TRAIN_COMMANDS` 只含 train/sft/dpo/rm 四个分布式命令——**chat/api 类命令永不上 torchrun**）；chat 走 `samplers.cli_sampler.run_chat`（`:123-126`）；单卡 train/sft 直接 import `trainers.sft_trainer.run_sft`（`:143-145`，层 12/14 展开）；多卡重入 torchrun 的注释在 `:43-58`（多节点 NNODES/NODE_RANK 日志 `:58`）。与 v0 launcher 的十命令相比，v1 命令集收窄（无 webui/webchat/export/api，评测职能并入 train）——「实验代先做好训练与 CLI 推理」的取舍。`src/llamafactory/v1/__init__.py` 0 字节。

**accelerator 三个模块（自建分布式底盘）**：

- `v1/accelerator/interface.py`（276 行）：三件套——`Dim` StrEnum（`src/llamafactory/v1/accelerator/interface.py:49`，四个维度 mp_replicate／mp_shard／dp／cp）、`DistributedStrategy`（`:59`，进程组编排策略）、`DistributedInterface`（`:122`，对外的统一门面，管理 mesh 与通信原语）。
- `v1/accelerator/helper.py`：进程级工具函数群——rank 四查询（`get_rank`/`get_world_size`/`get_local_rank`/`get_local_world_size` `src/llamafactory/v1/accelerator/helper.py:81-96`）、设备探测四后端（cuda/mps/npu/xpu 四个 `is_torch_*_available`，`:138-156`）、集合通信 `all_gather`/`all_reduce`/`broadcast`（`:196-225`）、`main_process_first`（`:226`）、`DeviceType`/`ReduceOp` 枚举（`:42`/`:53`）。
- `v1/accelerator/profiler.py` **0 字节**（wc -c 实证）——预留位，功能未落地。

**config 七文件（参数体系）**：`v1/config/arg_parser.py` 的 `get_args`（`src/llamafactory/v1/config/arg_parser.py:34`）返回四元组 `(ModelArguments, DataArguments, TrainingArguments, SampleArguments)`；四个参数类分别在各文件（`src/llamafactory/v1/config/model_args.py:23`/`src/llamafactory/v1/config/data_args.py:20`/`src/llamafactory/v1/config/training_args.py:28`/`src/llamafactory/v1/config/sample_args.py:22`，均为平铺 dataclass 无 mixin）；`v1/config/arg_utils.py` 提供枚举三件（`ModelClass` `:39`、`SampleBackend` `:48`、`BatchingStrategy` `:54`）＋`PluginConfig` 字典类（`:23`）＋`get_plugin_config`（`:84`，把 YAML 里的插件段翻译成配置）——**v1 的扩展点从「继承」改成「插件字典」**。

**core 五文件（三引擎＋采样）**：

- `v1/core/data_engine.py`：`DataEngine(Dataset)`（`src/llamafactory/v1/core/data_engine.py:47`）——v1 数据总线，`_get_dataset_info`（`:70`）解析 YAML 数据描述（`data/v1_sft_demo.yaml` 的 path/source/converter/size/weight 键，对照 explain-01），converter 注册表按名取实现。
- `v1/core/model_engine.py`：`ModelEngine`（`src/llamafactory/v1/core/model_engine.py:49`）——模型装配（配合层 13 的 model_plugins 产出可训模型）。
- `v1/core/base_trainer.py`（385 行）：`BaseTrainer`（`src/llamafactory/v1/core/base_trainer.py:56`）——自建训练循环：优化器/调度器构造、前后向、梯度累计、checkpoint 协调都在类内（`:250`/`:369` 两段大方法分别是训练主循环与保存逻辑）。
- `v1/core/base_sampler.py`：`BaseSampler`（`src/llamafactory/v1/core/base_sampler.py:23`）——推理侧采样基类（SyncSampler 与 sampler_plugins 继承它，见 explain-09）。

**目录规模对照**：core/ 五文件＋rendering/ 四文件＋utils/ 六文件不含 `__init__.py` 共 2,656 行（`wc -l` 现数），约相当于 v0 数据层（explain-03，九个非 `__init__` 文件 9,415 行）的三成——v1 是实验代，内核还不厚。

**rendering 四文件（模板→渲染）**：`v1/core/rendering/rendering.py` 的 `Renderer`（`src/llamafactory/v1/core/rendering/rendering.py:177`）＋`_render_messages`（`:46`）——把消息列表渲染成 token 序列，优先走 HF chat_template；`v1/core/rendering/format.py` 是消息格式化（`_to_hf_messages` `src/llamafactory/v1/core/rendering/format.py:38`、媒体提取 `:101`、媒体计数与占位符校验 `:115`/`:149`）；`v1/core/rendering/escape.py` 特殊 token 转义（`:27`/`:39`/`:62`，防用户输入伪造成 special token——v0 没有的安全层）。

**core/utils 六文件（五个模块＋`__init__.py`）**：

- `v1/core/utils/checkpoint.py`：`TrainingCheckpointCoordinator`（`src/llamafactory/v1/core/utils/checkpoint.py:228`）＋全套 checkpoint 工具——最新 ckpt 发现（`:46`）、轮换保留（`:57`）、元数据读写（`:77`/`:83`）、RNG 状态（`:115`/`:128`）、续训路径解析（`:148`）、完成标记（`:143`）。
- `v1/core/utils/collation.py`：`pad_and_truncate`（`src/llamafactory/v1/core/utils/collation.py:250`）＋多模态对位三函数（`_align_grid_media` `:58`/`_align_audio` `:142`/`_align_multimodal_on_truncation` `:214`——截断时保证 mm 特征与 token 对齐）。
- `v1/core/utils/batching.py`：`BatchGenerator(Iterator)`（`src/llamafactory/v1/core/utils/batching.py:157`）＋`default_collate_fn`（`:124`）＋微批拼装（`:62`）与 dummy 注入（`:74`，不等长片段凑齐）。
- `v1/core/utils/inference_engine.py`：`BaseEngine` ABC（`src/llamafactory/v1/core/utils/inference_engine.py:31`）＋`HuggingFaceEngine`（`:76`）——v1 自己的推理引擎（与 v0 chat/ 的同名概念平行，命名差异 Huggingface/HuggingFace 可作两代分野的指纹）。
- `v1/core/utils/callback.py`：训练回调挂点（进度/日志经 utils/callbacks 的 TrainerCallback 注入，见 explain-09）。

## 3. 外部连接

- **上游**：`src/llamafactory/cli.py:19`（USE_V1）→ `src/llamafactory/v1/launcher.py:34` launch。数据描述来自 `data/*.yaml`（explain-01）；配置来自 YAML 经 `get_args`（`src/llamafactory/v1/config/arg_parser.py:34`）。
- **下游**：trainers（层 12 的 sft/dpo/rm trainer 继承 BaseTrainer、消费 DataEngine/ModelEngine）；model_plugins（层 13）被 ModelEngine 调用组装模型；sampler_plugins（层 12）继承 BaseSampler 做 CLI/API 推理。
- **与 v0 的关系**：零共享——v1 不 import v0 的任何模块（hparams／data／model／extras 一个都不 import，`src/llamafactory/v1/utils/` 是自带的迷你标准库）。两代并行是「重写不替换」策略，v0 仍是默认路径。
- 外部依赖：transformers（模型类与 tokenizer）、torch.distributed（进程组）；**核心循环不再依赖 transformers Trainer 与 trl（全 v1 无 `import trl`），但 accelerate 仍有三处使用**——`src/llamafactory/v1/core/model_engine.py:33` 的 `init_empty_weights`、`src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py:26-27` 的 `Accelerator`／`DeepSpeedPlugin`（DeepSpeed 后端插件）：依赖面是收窄，不是清零。

## 4. 数据流

v1 一次 SFT：`llamafactory-cli sft cfg.yaml`（USE_V1=1）→ `launch()`（`src/llamafactory/v1/launcher.py:34`）判分布式（`:31` 四命令才 torchrun）→ `get_args`（`src/llamafactory/v1/config/arg_parser.py:34`）四元组 → `DataEngine`（`src/llamafactory/v1/core/data_engine.py:47`）按 YAML 描述加载原始数据＋converter 对齐 → `Renderer`（`src/llamafactory/v1/core/rendering/rendering.py:177`）渲染消息（chat_template 优先，`escape.py` 先转义）→ `ModelEngine`（`src/llamafactory/v1/core/model_engine.py:49`）＋model_plugins 装配（PEFT/量化/并行插件按 `PluginConfig` 启用）→ `BaseTrainer`（`src/llamafactory/v1/core/base_trainer.py:56`）训练循环：`BatchGenerator`（`src/llamafactory/v1/core/utils/batching.py:157`）产微批 → `pad_and_truncate`（`src/llamafactory/v1/core/utils/collation.py:250`）→ 前后向 → `TrainingCheckpointCoordinator`（`src/llamafactory/v1/core/utils/checkpoint.py:228`）按步存档（元数据＋RNG＋完成标记三件套）。

## 5. 设计决策

- **自建分布式抽象**（`src/llamafactory/v1/accelerator/interface.py:122`）而不是直接用 accelerate：v0 的训练循环被 accelerate/Trainer 双重抽象夹住，调试要穿两层；v1 把进程组、mesh、通信原语收进一个文件族，换可控性。代价是要自己维护 NPU/XPU 等后端探测（`src/llamafactory/v1/accelerator/helper.py:138-157`）。
- **插件字典替代继承**（`src/llamafactory/v1/config/arg_utils.py:23` PluginConfig）：v0 加功能＝加 mixin 改 MRO；v1 加功能＝注册一个插件条目——与层 13 的 BasePlugin 家族配套。
- **chat_template 优先**（`src/llamafactory/v1/core/rendering/rendering.py:46`）：v0 的 129 个注册模板（explain-03）是对 tokenizer 缺 chat_template 时代的补课；v1 直接信任 HF 标准化产物，仓库模板只做 fallback——模板维护成本大幅下降。
- **特殊 token 转义独立成文件**（`escape.py`）：用户数据里混入 `<|im_end|>` 类 token 在 v0 会直接改变序列结构，v1 先转义——把「数据即代码」类注入风险关掉。
- **checkpoint 协调器**（`src/llamafactory/v1/core/utils/checkpoint.py:228`）：v0 依赖 Trainer 的存档语义；v1 显式管理轮换（`rotate_checkpoints` `:57`）/元数据（`:77`）/RNG（`:115`）/完成标记（`:143`）——断点续跑的正确性从「信框架」变成「自己管」，`resolve_resume_checkpoint_path`（`:148`）对断档 checkpoint 的解析也比 v0 健壮。
- `profiler.py` 0 字节是「先占坑后填肉」的演进痕迹——v1 仍在快速生长，文件存在≠功能存在（与 `.github/instructions-v0.md` 同类现象，见 explain-01）。

## 6. 新人提示

- 读 v1 的顺序：`src/llamafactory/v1/launcher.py:34` → `src/llamafactory/v1/config/arg_parser.py:34`（看四元组字段，v1 的「配置文档」就在这四个 dataclass）→ `src/llamafactory/v1/core/base_trainer.py:56`（训练主循环）——跳过 accelerator 先看业务，分布式问题再回头。
- v1 与 v0 的参数名不完全同名（如 v1 没有 `finetuning_type` 的四选一，微调方式进 PluginConfig）——拿 v0 YAML 直接喂 v1 会静默忽略不认识的键，跑前先 `get_args` 的解析日志核对。
- 调数据渲染问题（多模态对不齐、模板不对）：先看 `src/llamafactory/v1/core/rendering/format.py:149` 的 `_check_placeholder_counts` 有没有报——它就是为这类错误设计的显式断言。
- 分布式 rank 类 bug（各进程数据不一致）：`src/llamafactory/v1/accelerator/helper.py:81-96` 的四个 rank 查询是最小复现工具，配合 `all_gather`（`:196`）就能写探针脚本。
- `BaseTrainer` 385 行不短但结构线性（构造→循环→保存），从 `src/llamafactory/v1/core/base_trainer.py:250` 的主循环段切入最快。
- 想「试 v1 但怕翻车」：v0/v1 双入口同一套 CLI 外壳（`src/llamafactory/cli.py:19` 一个环境变量切换），先用小模型＋`data/v1_sft_demo.yaml`（explain-01）跑通最短闭环再上真实配置；两代可以同机共存互不影响（进程级隔离）。迁移成本集中在两点——数据描述从 JSON 注册表换 YAML 条目、微调方式从 `finetuning_type` 换 PluginConfig 键。
