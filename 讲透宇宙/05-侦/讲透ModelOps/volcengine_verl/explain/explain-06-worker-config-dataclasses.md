# explain-06 · workers 配置数据类（图谱层 9，15 文件）

## 1. 角色定位

`verl/workers/config/` 是 YAML 与训练代码之间的 **schema 层**：图谱层 9 共 15 个文件 4,318 行——`verl/workers/config/` 下 12 个 `.py`（10 个模块以 dataclass＋`__post_init__` 校验承载配置、`megatron_peft.py` 是 PEFT 工厂、再加包入口），连同 `verl/workers/__init__.py` 与 `verl/workers/utils/{__init__,losses}.py`。它是图谱层 7 全部 65 条 configures 边的落点——yaml 里的 `_target_: verl.workers.config.*` 经包再导出（`verl/workers/config/__init__.py:15` 起十个子模块通配再导出）指到这里。层内互引 24 条（引擎子类包引擎配置、actor 包优化器与检查点），向上被训练线（11 条）、rollout 线（11 条）、引擎线（9 条）import 取配置类。这层的设计命题是：**多后端差异收进类型系统**——FSDP/Megatron/TorchTitan/VeOmni/Automodel 各有子类，公共字段在基类，独有字段与校验在子类。

## 2. 内部结构

**actor 家族**（392 行）：基类 `ActorConfig`（`verl/workers/config/actor.py:103`）的 `strategy` 是 MISSING 必填（断言在 `verl/workers/config/actor.py:192`）；`FSDPActorConfig`（`verl/workers/config/actor.py:282`）在 `__post_init__`（`verl/workers/config/actor.py:311`）里把 strategy 同步进引擎配置——`object.__setattr__(self.engine, "strategy", self.strategy)`（`verl/workers/config/actor.py:318`），注释钉明不同步则 `engine_workers` 恒回落 FSDP1。同文件还有 MoE 路由重放 `RouterReplayConfig`（`verl/workers/config/actor.py:46`，disabled/R2/R3 三模式）与损失配置 `PolicyLossConfig`（`verl/workers/config/actor.py:75`）。

**critic 家族**（310 行）：`CriticConfig`（`verl/workers/config/critic.py:44`）在 `__post_init__` 调 `_check_mutually_exclusive`（调用点 `verl/workers/config/critic.py:107`）校验微批两式互斥；`McoreCriticConfig`（`verl/workers/config/critic.py:159`）等四引擎子类。

**engine 家族**（783 行）：通用检查点 `CheckpointConfig`（`verl/workers/config/engine.py:46`）、引擎基类 `EngineConfig`（`verl/workers/config/engine.py:105`）、量化感知训练 `QATEngineConfig`（`verl/workers/config/engine.py:155`）、Megatron 引擎 `McoreEngineConfig`（`verl/workers/config/engine.py:172`）——后者 TP=1 时强制 `sequence_parallel=False`（`verl/workers/config/engine.py:262` 起），且把 `sequence_parallel` 加进 `_mutable_fields` 白名单（`verl/workers/config/engine.py:206`）专供这种自动纠偏写入；FSDP 引擎 `FSDPEngineConfig`（`verl/workers/config/engine.py:266`）。

**optimizer 六类**（353 行）：基类 `OptimizerConfig`（`verl/workers/config/optimizer.py:34`）约定 lr 必填、warmup 用比例而总步数运行期注入（`total_training_steps` 必须被覆写）；五后端子类各带调度器风格——FSDP 版（`verl/workers/config/optimizer.py:90`）的 `optimizer_impl` 写模块路径（torch.optim/torchao.optim/bitsandbytes.optim），VeOmni 版（`verl/workers/config/optimizer.py:65`）起始/最小/衰减三段式，TorchTitan 版（`verl/workers/config/optimizer.py:240`）的优化器键名是 `name` 而非 `optimizer`。

**rollout 与 PD 分离**：`RolloutConfig`（`verl/workers/config/rollout.py:268`；所在文件 541 行）的 `mode` 缺省 `async`（`verl/workers/config/rollout.py:284`），`sync` 已被移除——设了直接 ValueError（`verl/workers/config/rollout.py:414` 起）；top-k 对数概率的引擎适配校验在 `verl/workers/config/rollout.py:495` 起（非负＋仅 vLLM/SGLang＋要求 `calculate_log_probs=True` 且 `logprobs_mode='processed_logprobs'`），salt 策略的 KV 连接器四类白名单钉在 `verl/workers/config/rollout.py:192`（`_SALTED_VLLM_KV_CONNECTORS`）；PD 分离拓扑校验在 `DisaggregationConfig`（`verl/workers/config/disaggregation.py:26`），含 `effective_decode_tp`（`verl/workers/config/disaggregation.py:80`）这类推导属性。

**修正与专件**：离线修正 `RolloutCorrectionConfig`（`verl/workers/config/rollout_correction.py:24`；所在文件 671 行、仅此一个类），实有 23 个工厂方法（decoupled 10＋bypass 12＋disabled 1）；蒸馏三件——损失 `DistillationLossConfig`（`verl/workers/config/distillation.py:32`）、教师模型 `DistillationTeacherModelConfig`（`verl/workers/config/distillation.py:151`）、聚合入口 `DistillationConfig`（`verl/workers/config/distillation.py:245`）；奖励源 `RewardManagerConfig`（`verl/workers/config/reward.py:46`，注册表查名或 importlib 动态导入）；融合内核后端解析 `resolve_fused_kernel_backend`（`verl/workers/config/model.py:57`，auto 档探测 TileLang）；Megatron PEFT 工厂 `get_peft_cls`（`verl/workers/config/megatron_peft.py:17`）——模块级零 import、megatron.bridge 全延迟。

**worker 侧损失入口**（随本层入图）：`sft_loss`（`verl/workers/utils/losses.py:28`）、`ppo_loss`（`verl/workers/utils/losses.py:57`，134 行主力）、`value_loss`（`verl/workers/utils/losses.py:193`）——trainer 调 worker 计算时真正执行的三大损失。

## 3. 外部连接

- 全部 YAML `_target_` 经包再导出落到本层各 dataclass；`engine_workers` 按子类名选引擎实现（图谱层 10/11）。
- `ppo_loss`/`value_loss` 消费 `ActorConfig`/`CriticConfig` 实例——配置对象直接进损失函数，不中途转 dict。
- 图谱层 12 rollout 线取 `RolloutConfig`/`DisaggregationConfig` 构建服务器与路由；`RolloutCorrectionConfig` 的 23 工厂被层 8 的 `rollout_corr_helper` 按名调用。
- `resolve_fused_kernel_backend` 的结果决定 kernel 侧（图谱层 15）triton/tilelang 后端选择。

## 4. 数据流

Hydra 展平的 DictConfig 经 `omega_conf_to_dataclass` 按 `_target_` 实例化：先基类字段、再子类覆写、最后 `__post_init__` 链（子类先跑自己的再 `super().__post_init__()`，或反之——顺序影响校验结果）。自动纠偏（TP=1 关 sequence parallel、strategy 同步进引擎配置）都发生在这一步，用 `object.__setattr__` 绕过冻结语义。实例化后的配置对象被 trainer 持有并随 worker 分发；微批大小、引擎 kwargs、PD 拓扑在运行期只读。

## 5. 设计决策

- **校验即文档**：`__post_init__` 里的 ValueError 文案大多写明「该设什么、去哪设」（如 rollout mode 的报错直接给出正确写法）——配置错误在实例化期爆，不带病运行。
- **同名实现两份、只活一份**：`_check_mutually_exclusive` 在 actor（`verl/workers/config/actor.py:240`）与 critic（`verl/workers/config/critic.py:131`）各有一份，只有 critic 侧被调用（`verl/workers/config/critic.py:107`）——actor 那份是全仓零调用方的死副本，改校验逻辑时认准 critic 版。
- **自动纠偏白名单化**：BaseConfig 默认冻结，要自动改字段（如 sequence_parallel）必须先扩 `_mutable_fields`（`verl/workers/config/engine.py:206`）——冻结语义不为便利让步，只按名单开洞。
- **23 工厂 vs 9 预设的口径差**：`RolloutCorrectionConfig` 实有 23 个工厂，而上层 `AlgoConfig` docstring 枚举的 9 个预设里 3 个 K1-RS 名已不存在（实现是 K3-RS 系）——以本层源码为准。
- **sync 模式删除是硬断**：不是弃用警告而是 ValueError——verl 用异常淘汰旧配置形态，迁移期用户立即感知。
- **reward 的 importlib 分支不校验存在性**（注释明说取决于在哪台机器初始化）——动态奖励函数的导入错误推迟到运行期才爆。

## 6. 新人提示

1. 找某 yaml 字段的校验逻辑：从 yaml 的 `_target_` 进本层对应类，搜 `__post_init__`；子类的 post_init 常先调父类再补刀，读时注意顺序。
2. 想让 FSDP2 生效，设 `actor.strategy=fsdp2` 就够——同步逻辑在 `verl/workers/config/actor.py:318`，不必手工改 engine 配置。
3. 微批大小两式（`ppo_micro_batch_size` 与 `*_per_gpu`）二选一必填、同时给会报错——报错文案里的 `[name]` 前缀标明是哪个角色。
4. 加新引擎配置子类时记得三件：继承正确基类、扩 `_mutable_fields`（若有自动纠偏）、在四角色 yaml 里挂 `_target_`。
5. `megatron_peft.py` 的零 import 设计是刻意的——本模块会在无 GPU 环境被导入（配置解析期），重依赖必须延迟到函数体内。
