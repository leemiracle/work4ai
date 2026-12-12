# explain-10 · 异步 GRPO、Agentic 环境与实验包公共件（图谱层 14，16 文件）

## 1. 角色定位

层 14 是实验区的地基加两根新柱，16 文件 7,046 行四块。**伞件三件 1,483 行**：`trl/experimental/__init__.py`（import 即警的门闸）、`trl/experimental/utils.py`（1,095 行公共工具箱，供货 10 个实验包＋1 个稳定包）与 `trl/experimental/merge_model_callback.py`（352 行 mergekit 合并回调）。**async_grpo 七件 4,303 行**是主体：训练进程与 vLLM 推理服务解耦的完整生产线。**Agentic 环境两族**：harbor（3 文件 479 行）与 openreward（3 文件 781 行）走**稳定 GRPOTrainer** 的 `environment_factory` 通道接工具型任务；`trl/experimental/async_grpo/openenv_harness.py`（414 行）是同一理念在 async 世界的对应物。关键继承事实：`AsyncGRPOConfig(_BaseConfig)`（`trl/experimental/async_grpo/async_grpo_config.py:22`）与 `AsyncGRPOTrainer(_BaseTrainer)`（`trl/experimental/async_grpo/async_grpo_trainer.py:905`）都**不**继承 GRPO 家族——异步线是平行重写。`_paper` 指 DeepSeekMath（`trl/experimental/async_grpo/async_grpo_trainer.py:1028-1040`，id 2402.03300）——「async」指训练与 rollout 解耦，非 API 异步化。

## 2. 内部结构

**伞件**：门闸一段——未设 `TRL_EXPERIMENTAL_SILENCE` 时 import 即发 `TRLExperimentalWarning`（`trl/experimental/__init__.py:30-36`）。`utils.py` 是搬进来还在长的旧工具箱：DPO 时代 collator（`trl/experimental/utils.py:57` `DPODataCollatorWithPadding`）、字节级分词链（`trl/experimental/utils.py:246` `encode_with_byte_offsets`）、PEFT 件（`trl/experimental/utils.py:966` `create_reference_model`）、多后端 `empty_cache`（MLU→MPS→NPU→XPU→CUDA 链，`trl/experimental/utils.py:936-945`）。`MergeModelCallback`（`trl/experimental/merge_model_callback.py:294`）经配置类 `MergeConfig.__init__` 分支 mergekit 四法（linear／ties／dare_ties／slerp，`trl/experimental/merge_model_callback.py:82-112`）：`on_save` 与 `on_train_end` 互补——`merge_at_every_checkpoint=True` 每存档合并、False 只在训练尾合并一次（`trl/experimental/merge_model_callback.py:346-352`）。

**async_grpo trainer 侧**（1,856 行）：两个 Protocol 定义可替换接缝——`RolloutWorkerProtocol`（`trl/experimental/async_grpo/async_grpo_trainer.py:113`）与 `WeightTransferProtocol`（`trl/experimental/async_grpo/async_grpo_trainer.py:153`）。数据侧 `RolloutQueueDataset`（`trl/experimental/async_grpo/async_grpo_trainer.py:297`）消费 worker 回传轨迹流，`_balance_by_squared_length`（`trl/experimental/async_grpo/async_grpo_trainer.py:404`）按平方长度均衡分组，FixedCount／TokenBudget 两个 Batcher 分道（`trl/experimental/async_grpo/async_grpo_trainer.py:421` 与 `trl/experimental/async_grpo/async_grpo_trainer.py:452`）。损失核做 off-policy 修正：`coef_1 = exp(log_ratio)`、`coef_2 = clamp(coef_1, 1-epsilon_low, 1+epsilon_high)`（`trl/experimental/async_grpo/async_grpo_trainer.py:1477-1479`）。权重同步双模式**运行时决定**：`select_adapter_sync`（`trl/experimental/async_grpo/async_grpo_trainer.py:834`）查 server info＋LoRA 形态；LoRA 走 adapter 增量——发布 `{lora_name}-v{N}` 新名绝不原地覆盖：vLLM 的 `load_inplace=True`（每请求重读磁盘 adapter）与按 adapter 名键控的 prefix cache 意味着原地换名会让新策略续用旧策略 KV 块（`trl/experimental/async_grpo/async_grpo_trainer.py:1750-1756`）；`min_loras = max_staleness + 2` 且 server 配额不足在客户端直接 ValueError——vLLM 对超量 adapter 不报错只静默逐出最旧（`trl/experimental/async_grpo/async_grpo_trainer.py:890-900`）。merged 路线 `_streaming_iter` 逐参数 yield、DTensor 过 `full_tensor()` 只 all-gather 单参数——FSDP2 下不物化整模型（`trl/experimental/async_grpo/async_grpo_trainer.py:1670-1677`）。

**worker 侧**（1,244 行）是独立进程：`AsyncRolloutWorker` 是父侧控制器——spawn 子进程跑 `_AsyncRolloutLoop`（`trl/experimental/async_grpo/async_rollout_worker.py:1101-1102`）；接缝是类属性 `_loop_cls`（`trl/experimental/async_grpo/async_rollout_worker.py:1116`），`_child_main` 收它实例化。漂移三态 `DriftKind`（`trl/experimental/async_grpo/async_rollout_worker.py:96-99`）：REALIGN 的条件是漂移起点落在上一轮响应区内且 drift<fork_threshold（`trl/experimental/async_grpo/async_rollout_worker.py:110-119`），否则 FORK 出新会话。工具循环超限**静默截断**标 `loop_exhausted` 仍进训练（`trl/experimental/async_grpo/async_rollout_worker.py:855-920`）；`_score_group` 全 None 行标 NaN 优势置 0、优势按会话盖章到 fork 出的训练行（`trl/experimental/async_grpo/async_rollout_worker.py:987-1085`）。

**支撑两件**：`VLLMClient`（`trl/experimental/async_grpo/vllm_client.py:24`）是「唯一知道 vLLM server HTTP API 的地方」——trainer 与 WeightTransferClient 对同一个 `vllm serve` 实例说话（`trl/experimental/async_grpo/vllm_client.py:26-27`）；`get_dtype`（`trl/experimental/async_grpo/vllm_client.py:73`）正是蒸馏版抄走宿主时丢掉的方法。`WeightTransferClient`（`trl/experimental/async_grpo/weight_transfer.py:43`）把 NCCL 侧放 daemon 线程、HTTP 留主线程——NCCL 无超时不可中断，失败以 HTTP 错误浮现而非挂死（`trl/experimental/async_grpo/weight_transfer.py:46-48`）；版本双路径写在 import 层：`_HAS_STATEFUL_TRAINER_ENGINE`（vLLM>=0.28.0）切换两套符号（`trl/experimental/async_grpo/weight_transfer.py:32-36`）；dtype 不一致**只警告不阻断**（`trl/experimental/async_grpo/weight_transfer.py:82-90`，注释引论文 2510.26788）。

**Agentic 环境**：harbor 三件接 GRPOTrainer——docstring 明说要 `pip install trl[harbor]`（Python>=3.12）且 harbor **惰性 import**（`trl/experimental/harbor/__init__.py:15-19`）。`HarborEnv`（`trl/experimental/harbor/_env.py:37`）每 env 自持 daemon 线程 asyncio loop、经 `run_coroutine_threadsafe` 提交（`trl/experimental/harbor/_env.py:55`）——普通线程与已在跑的 loop 里都成立；`_NO_REWARD` 哨兵区分「未计算」与合法 0.0（`trl/experimental/harbor/_env.py:34`）；`_upload_build_files` 运行时复刻任务 Dockerfile 的 COPY——**E2B 远程 `from_dockerfile` 构建执行 RUN 但静默丢弃 COPY 进上下文的文件**（`trl/experimental/harbor/_env.py:125-153`）；`_verify` 用 `override_env` 带入任务 verifier 的 env 段（`trl/experimental/harbor/_env.py:162-182`），提交物约定 agent 写 `/workdir/answer.txt`（`trl/experimental/harbor/_env.py:88`）。`HarborSpec.environment_factory` 返回 `functools.partial` 而非闭包——**工厂要可 pickle**（`trl/experimental/harbor/_spec.py:205-209`）。openreward 接远程 ORS server：`OpenRewardSpec` 的 target 按目录名或 URL 形态自动判别（`trl/experimental/openreward/_spec.py:83-84`）；每个 spec 用 `type(f"_RolloutEnvironment_{id(self):x}", …)` 造独立子类，两个 env 的动态工具方法不互踩（`trl/experimental/openreward/_spec.py:218`）；工具方法由 `exec` 生成、防注入双保险（名字过标识符正则、描述 `repr()` 后插值，`trl/experimental/openreward/environment.py:305-363`）——工具调用异常也不炸 rollout（`trl/experimental/openreward/environment.py:266-296`）。openenv_harness 是 async 侧对应物：**顶层** import openenv（与 harbor 惰性策略相反，`trl/experimental/async_grpo/openenv_harness.py:28-29`），`HarnessRolloutWorker(AsyncRolloutWorker)`（`trl/experimental/async_grpo/openenv_harness.py:406`）只覆写 `_loop_cls = _HarnessRolloutLoop`（`trl/experimental/async_grpo/openenv_harness.py:414`）——换子进程里的循环类就换掉整个 agentic 行为。

## 3. 外部连接

- **稳定包反吃实验件**（本层最意外的边）：`trl/models/utils.py:34-35` 在 `suppress_experimental_warning()` 下 import 实验区的 `create_reference_model`，老路径垫片发 FutureWarning「TRL 1.0.0 移除」（`trl/models/utils.py:408-415`）——函数已搬进实验区、稳定包还在供货。
- `utils.py` 消费方全清单（git grep `from ..utils import`）：models/utils.py 之外实验区内 10 家——a2po／cpo／orpo／gkd／gold／minillm／online_dpo／sdft／sdpo／ssd（import 行如 `trl/experimental/gold/gold_trainer.py:75`）；gold 取的字节级工具链就是跨分词器 ULD 的底座。
- async_grpo trainer 吃层 5 `_BaseTrainer`（`trl/experimental/async_grpo/async_grpo_trainer.py:44`）；harbor／openreward 走**稳定 GRPOTrainer** 的 `environment_factory`（`trl/experimental/harbor/__init__.py:17`、`trl/experimental/openreward/environment.py:106-108`），收集点在 `trl/trainer/grpo_trainer.py:652-657` 与 `trl/trainer/grpo_trainer.py:2278-2282`——`trl/experimental/openreward/environment.py:246` 的注释把这两处错标到 grpo_trainer 源文件 502-506 行（现为量化模型 bf16 转换段）。
- async_distillation 是 async_grpo 的移植下游：`WeightTransferClient` ported verbatim（`trl/experimental/async_distillation/weight_transfer.py:45` 自述），但抄走宿主没抄 `get_dtype`——dtype 对账防线在蒸馏版缺失（explain-09 已述）。
- merge_model_callback 与 openenv_harness 在 `trl/` 内零消费（git grep 实证）——纯用户侧 API，消费方是 examples〔未入图〕。
- harbor 与 openreward **不同构**（diff 实证，`diff` 行数口径）：`_env.py` 对 `environment.py` 改动 553 行、`_spec.py` 对 `_spec.py` 改动 407 行；共享只有 reset／工具方法／reward 的环境契约，`trl/experimental/harbor/_spec.py:15` 的 "mirror of OpenRewardSpec" 只是模式镜像。

## 4. 数据流

async 主循环：trainer 主进程训练 → `_sync_weight` 把当前策略发布给 vLLM server（LoRA 换名 adapter／merged NCCL 流式逐参数）并 bump 版本 → 子进程 `_AsyncRolloutLoop` 用最新版本生成 on-policy 补全，轨迹带 policy version 戳进 `RolloutQueueDataset` → 超出 `max_staleness`（默认 4，`trl/experimental/async_grpo/async_grpo_config.py:358`）的旧轨迹丢弃 → Batcher 组 microbatch → `compute_loss` 按 log_ratio 裁剪修正。训练与生成天然重叠，代价是「轨迹总有点旧」——整条流水线都在管理这个「旧」。Agentic 流：GRPOTrainer 每 rollout 槽从 `environment_factory` 拿 env 实例 → `reset` 出任务 → 模型出工具调用 → env 执行 → `reward()` 收账。merge 流：存档 → callback 合并 checkpoint 与 target → 可选上传 Hub（`trl/experimental/merge_model_callback.py:342-344`）。

## 5. 设计决策

- **`_loop_cls` 类属性是「换引擎不换底盘」的最小钩子**：一行覆写替换子进程整个生成循环（`trl/experimental/async_grpo/openenv_harness.py:414`）。
- **NCCL 放 daemon 线程是「不可中断」的诚实对策**：不造可取消的假象，让 HTTP 超时当唯一看门狗。
- **LoRA 换名同步是上游行为逼出的设计**：inplace 重读磁盘＋prefix cache 按 adapter 名键控——客户端换名同时绕开两者。
- **跨进程交付物是隐形契约**：harbor 工厂用 `functools.partial`——任何进 spawn 进程的对象都要过 pickle 关。
- **`_NO_REWARD = object()` 哨兵**：比 None 多一层「0.0 是合法奖励」的语义。

## 6. 新人提示

- agentic 训练先分同步异步：稳定 GRPOTrainer＋harbor／openreward 是支持路径。
- `AsyncGRPOConfig.__post_init__` 拒绝 cp／sp 并行并强制 `split_batches`／`dispatch_batches=True`（`trl/experimental/async_grpo/async_grpo_config.py:394-418`）——异步线 batching 语义与 HF 默认不同，报错是特性不是 bug。
- dtype 不一致只警告不阻断（`trl/experimental/async_grpo/weight_transfer.py:82-90`）——起 server 时自己核对 `--dtype`，别指望防线。
- openreward 工具描述经 `repr()` 才进生成代码（`trl/experimental/openreward/environment.py:351-354`）——schema 文本再怪也截不断方法源码；但工具名不过标识符正则会被**整只跳过**（`trl/experimental/openreward/environment.py:316`），工具消失先查名字。
- `MergeModelCallback` 默认只在训练结束合并一次；要中途合并设 `merge_at_every_checkpoint=True`。
