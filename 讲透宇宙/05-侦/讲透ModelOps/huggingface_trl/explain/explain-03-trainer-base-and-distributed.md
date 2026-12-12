# explain-03 · 分布式后端、训练器基座与模型卡（图谱层 4＋层 5，19 文件）

## 1. 角色定位

全部训练器的公共基座。层 4 十件＝7 个 accelerate 启动预设（`trl/accelerate_configs/`）＋`trl/distributed.py`（分片后端差异的统一门面）＋`trl/extras/`（性能剖析）；层 5 九件＝`trl/trainer/` 的地基六件（`__init__` 惰性门面、`base_config.py`、`base_trainer.py`、`callbacks.py`、`model_config.py`、`utils.py`）＋3 个模型卡模板。`class _BaseTrainer(Trainer)`（`trl/trainer/base_trainer.py:64`）被 grep 现数 18 个类直接继承（SFT／DPO／GRPO 等主线与多数实验线），另有 5 个实验 trainer 二代继承（如 `GMPOTrainer(GRPOTrainer)`、`GKDTrainer(SFTTrainer)`）——遥测名单 23 个正好是两者之和。改这层的任何默认值都会同时改变全部训练线的行为。

## 2. 内部结构

**7 个 accelerate 预设**（`trl/accelerate_configs/`，行数 16–28）：`single_gpu.yaml`／`multi_gpu.yaml`（16 行，`distributed_type` 分别为 `"NO"` 与 `MULTI_GPU`）；`zero1/2/3.yaml`（20／21／22 行，DEEPSPEED，`zero_stage` 1/2/3——zero3 是唯一开 `zero3_init_flag: true` 与 `zero3_save_16bit_model: true` 的档（`trl/accelerate_configs/zero3.yaml:7-9`），zero2／zero3 显式写 `offload_optimizer_device`／`offload_param_device` 为 `none`、zero1 不写这两键；`fsdp1.yaml`（28 行）`TRANSFORMER_BASED_WRAP`＋`FULL_SHARD`＋`fsdp_use_orig_params: true`（`trl/accelerate_configs/fsdp1.yaml:8-16`）；`fsdp2.yaml`（25 行）首行注明「Requires accelerate 1.7.0 or higher」（`trl/accelerate_configs/fsdp2.yaml:1`）。

**`trl/distributed.py`（91 行）**只有 `DistributedBackend` 一个类：构造时一次性探测 `zero_stage`（无 DeepSpeed 插件记 0）与 `fsdp_version`（`trl/distributed.py:41-45`），之后两个上下文管理器按需短路——`gather_params` 仅 ZeRO-3 下懒 `import deepspeed` 走 `GatheredParameters`（`trl/distributed.py:65-69`）；`summon_full_params` 仅 `fsdp_version == 1` 生效，v2 参数恒可访问直接 `yield`（`trl/distributed.py:85-91`）。

**`trl/extras/profiling.py`（226 行）**：`ProfilingContext.__enter__` 无条件起表、守门在 `_log_metrics` 非主进程直接 `return`（`trl/extras/profiling.py:95-116`）；三个日志后端条件不一致——wandb 要求 `wandb.run` 非 None、mlflow 要求 `active_run()` 非 None、trackio 只要可用即记（`trl/extras/profiling.py:122-131`）。`profiling_decorator` 三路探测 `self`：有 `state`＋`args` 走 trainer 路径，只有 `accelerator` 就直接构造 `ProfilingContext`（`report_to=[]`），都没有则裸跑（`trl/extras/profiling.py:206-224`）。

**`trl/trainer/base_config.py`（107 行）**：`class _BaseConfig(TrainingArguments)`（`trl/trainer/base_config.py:21`）。两件事：`__post_init__` 里 `bf16` 未设时取 `not fp16`（`trl/trainer/base_config.py:104-105`）——这就是各 trainer 默认 bf16 的来源；复写 `use_liger_kernel`／`torch_empty_cache_steps` 两个字段以规避 argparse 把 help 文案里未转义 `%` 当格式符（注释写明上游 transformers v5.3.0 已修、这里为兼容旧版而覆写，`trl/trainer/base_config.py:86-88`）。

**`trl/trainer/base_trainer.py`（200 行）**：`__init__` 末尾发遥测（`trl/trainer/base_trainer.py:70-72`）。遥测的隐私设计有三层白名单：trainer 名单 `_TELEMETRY_TRAINERS` 23 个（Stable 7＋Experimental 16，`trl/trainer/base_trainer.py:35-61`），名单外或 `__module__` 不以 `trl.` 开头一律报 `other`（`trl/trainer/base_trainer.py:104-107`）；模型架构只认 transformers `CONFIG_MAPPING` 内的（`trl/trainer/base_trainer.py:119-120`）；world_size 分桶 1／2-8／9-64／65+ 防指纹（`trl/trainer/base_trainer.py:98-100`）。非主进程与 CI 环境直接跳过（`trl/trainer/base_trainer.py:75-78`）；`dataset_source` 按 `cache_files` 路径含不含 `___` 分 hub／files／memory／other 四类（`trl/trainer/base_trainer.py:108-118`）。`create_model_card` 补 unsloth／`JOB_ID`／`_tag_names` 标签并重写 `trackio:` 标签（`trl/trainer/base_trainer.py:169-181`），最终交给 `generate_model_card` 渲染落盘 `output_dir/README.md`（`trl/trainer/base_trainer.py:185-200`）。

**`trl/trainer/model_config.py`（178 行）**：`ModelConfig` dataclass 管模型侧参数——LoRA 三件套 `lora_r=16`／`lora_alpha=32`／`lora_dropout=0.05`（`trl/trainer/model_config.py:107-118`）、`use_dora`（`trl/trainer/model_config.py:142`）、`load_in_8bit`／`load_in_4bit`＋`bnb_4bit_quant_type="nf4"`（`trl/trainer/model_config.py:152-161`）；`__post_init__` 拒绝 8bit 与 4bit 同开（`trl/trainer/model_config.py:173-175`）。

**`trl/trainer/callbacks.py`（769 行）** 5 个回调：`SyncRefModelCallback` 用 EMA 式 `mul_(1-alpha).add_(alpha)` 混参（`trl/trainer/callbacks.py:125-127`），`on_step_end` 按 `ref_model_sync_steps` 步频触发（`trl/trainer/callbacks.py:143-149`）；`RichProgressCallback` 缺 `rich` 时抛 `ImportError`（`trl/trainer/callbacks.py:159`）；`LogCompletionsCallback` 做同步去重＋按 `freq`（缺省 `eval_steps`）采样（`trl/trainer/callbacks.py:308-313`）；`BEMACallback` 的 βₜ＝(ρ+γt)^(-κ)、αₜ＝(ρ+γt)^(-η)（`trl/trainer/callbacks.py:720-727`，βₜ 另有 `min_ema_multiplier` 下限，`trl/trainer/callbacks.py:723`），`update_after` 之前跳过（`trl/trainer/callbacks.py:748-749`）。

**`trl/trainer/utils.py`（1723 行）** 是训练器工具箱（AST 顶层现数 41 个函数／2 个类：`RepeatSampler`、`FusedCausalLMOutput`）：端口与多进程（`_find_free_port` 四候选口 29500／23456／12355／12345 全占则让内核分配，`trl/trainer/utils.py:89-96`；`ensure_master_addr_port` 尊重既有 env、`"0"`／`"auto"`／解析失败重选，`trl/trainer/utils.py:99-117`）；量化与 PEFT（`get_quantization_config` 把 `bnb_4bit_compute_dtype` 对齐 `dtype`，`trl/trainer/utils.py:253-269`）；模型卡渲染（`generate_model_card` 的模板缺省 `lm_model_card.md`、经 `pkg_resources.files("trl")` 定位（`trl/trainer/utils.py:361-364`）；数值路径（`selective_log_softmax` 在 fp32/fp64 走 gather＋逐行 logsumexp、bf16 下 logsumexp 不稳回落逐行 `F.log_softmax`，`trl/trainer/utils.py:582-594`）；MFU 口径（`compute_mfu` 默认峰值 989.5e12＝H100 SXM5 bf16，`trl/trainer/utils.py:1670-1696`）。

## 3. 外部连接

- `DistributedBackend` 消费方五个（grep 全仓实证）：`trl/trainer/grpo_trainer.py:69`、`trl/trainer/rloo_trainer.py:54`、`trl/trainer/distillation_trainer.py:59`、`trl/generation/vllm_generation.py:35` 与 `trl/models/utils.py:136-138`（merge_adapter 前判 ZeRO-3）。
- profiling 消费方集中在生成重的训练线：`trl/experimental/gold/gold_trainer.py` 四处 `@profiling_decorator`、`trl/experimental/online_dpo/online_dpo_trainer.py:1021` 包 `transformers.generate`、`trl/experimental/server_distillation/server_distillation_trainer.py:282`、`trl/trainer/rloo_trainer.py:933` 等。
- `ModelConfig` 的消费方是 `trl/scripts/` 各训练脚本——作为 `TrlParser` 的 `dataclass_types` 一员（如 `trl/scripts/grpo.py:169-171`）。
- `SyncRefModelCallback` 由 DPO／RLOO／KTO／GRPO 四个主线 trainer 经 `add_callback` 挂接，sdft／sdpo 的 `teacher_sync.py` 则各以子类 `SyncTeacherModelCallback` 继承它（`trl/trainer/rloo_trainer.py:784`、`trl/trainer/kto_trainer.py:995`）；`BEMACallback` 包内只有 `trl/experimental/bema_for_ref_model/` 以子类方式在用（它同时是 `trl` 包的公共导出，`trl/__init__.py:52`）。`RichProgressCallback`／`LogCompletionsCallback`／`WeaveCallback` 包内零调用方（全仓 grep：仅 `examples/`〔未入图〕与 `tests/`〔未入图〕引用前两者，`WeaveCallback` 连 examples 都没有）——留给用户在自己脚本里 `trainer.add_callback(...)`。
- 7 个 accelerate 预设由 `trl/cli/accelerate_config.py`／`accelerate_launcher.py`（层 11）按 `--accelerate_config` 名字取用，随 sdist 分发（`MANIFEST.in:4`）。

## 4. 数据流

这层没有训练数据流，三条控制流：①**启动流**——用户带 `--accelerate_config zero3` 启动 → launcher 读 yaml → accelerate 起 DeepSpeed/FSDP 进程组 → trainer `__init__` 里 `DistributedBackend(accelerator)` 一次性探测 → 后续 `gather_params`／`summon_full_params` 按 stage／version 短路。②**遥测流**——每次 trainer 构造 → rank 0 且非 CI → 组装七元组（model_arch／peft／dataset_source／distributed／world_size／device／gpu）→ `send_telemetry(topic="trl/{trainer}")`（`trl/trainer/base_trainer.py:121-134`），尊重 `HF_HUB_DISABLE_TELEMETRY=1`。③**收尾流**——训练结束 `create_model_card` 汇聚三实验平台 URL＋`_paper` 引用 → 模板渲染 → 写 `output_dir/README.md`。

## 5. 设计决策

- **把后端差异压进一个 91 行的类**而非散落各 trainer：ZeRO-3 gather／FSDP v1 summon 是「同一件事」（临时拿全参数）在两后端的两种写法，统一后 trainer 侧只见 `with dist.gather_params(...)`。v2 语义不同（参数恒可访问）被显式建模为 no-op 而非报错。
- **遥测做了克制的隐私设计**：三层白名单把未发布类名／私有架构／精确集群规模都拦成 `other`，注释明说动机（`trl/trainer/base_trainer.py:32-34`）——这是少数「注释与代码一致」的正面样例。
- **`bf16 = not fp16` 放在 `_BaseConfig` 而非各 trainer**：一处默认、全线生效；要 fp16 的用户必须显式传参，与现代硬件 bf16 优先的取向一致。
- **`selective_log_softmax` 的 dtype 分叉按显存峰值而非速度取舍**：两条路径都用 Python 循环逐行处理，注释明写「loop to reduce peak mem consumption」；bf16 分支牺牲一点效率换数值稳定（`trl/trainer/utils.py:588`）。
- **模型卡模板两份几乎相同**：`lm_model_card.md` 与 `rm_model_card.md` 各 55 行，`diff` 实证只差 quickstart 四行与第 23 行一处行尾空格——又是「复制优于抽象」的落地；只有 `RewardTrainer` 显式设 `_template_file = "rm_model_card.md"`（`trl/trainer/reward_trainer.py:332`），其余缺省走 `lm_model_card.md`。
- **MoE 的 `num_experts` 取数带版本补丁**：`_fused_forward` 在 transformers<5.0.0 从 `self` 取、>=5 从 `text_config` 取，但 gpt_oss 在 [5.0.0, 5.6.0) 区间有上游 `AttributeError`（#5754）要回 `self`（`trl/trainer/utils.py:1587-1598`）——读这段代码别按注释走、按区间判据走。

## 6. 新人提示

- 想知道「我的训练到底以什么分布式形态在跑」，直接实例化后看 `dist.zero_stage`／`dist.fsdp_version` 两个属性；`is_zero3`／`is_fsdp` 是糖。
- 改 LoRA 默认值（`lora_r=16` 等）影响所有脚本用户，先搜 `trl/scripts/` 里有没有 example yaml 显式覆盖再动。
- 写新 trainer 时：继承 `_BaseTrainer` 就自动获得遥测与模型卡，但遥测名单要手工加（`trl/trainer/base_trainer.py:35` 起按 Stable／Experimental 分组插行），否则上报 `other`。
- 排查「生成阶段 OOM」优先看 `summon_full_params` 是否在 FSDP v2 下被误当成必须（它 no-op）；ZeRO-3 下 merge LoRA 必须包在 `gather_params` 里（`trl/models/utils.py:136-138` 就是干这个的）。
- `LogCompletionsCallback` 要求 eval dataset（`trl/trainer/callbacks.py:301` 抛 ValueError），纯训练任务别挂。
- 写性能对比时 MFU 分母要么用默认 989.5e12（写明 H100 SXM5 bf16 口径）要么显式传 `peak_flops_per_device`，跨硬件比较别混。
