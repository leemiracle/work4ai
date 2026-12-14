# verl（volcengine/verl）ONBOARDING

> 基于源码 HEAD `24385f9dea3c6a746e6e71cff1751fe0352348a7`（2026-12-09）与知识图谱（3,106 节点／5,949 边／16 层／16 步导览，413 文件入图）。行号锚均为该提交下的实际行。

## 1. 这是什么项目

verl 名号展开为 **Volcano Engine Reinforcement Learning for LLMs**（`README.md:9`），是 ByteDance Seed 团队初创、社区维护的 LLM 强化学习训练库（`README.md:13`），也是 HybridFlow 论文的开源实现。当前版本 `0.11.0.dev`，写在单行文件 `verl/version/version:1`，由 `verl/__init__.py:39`、`verl/single_controller/__init__.py` 与 `setup.py:23` 三处独立读取——改版本号只需改这一个文件。

它的形态是「**多训练后端 × 多推理后端 × 多硬件**」的 RLHF/GRPO 训练框架：

- 训练后端六套：FSDP、Megatron、VeOmni、TorchTitan、Automodel（NeMo）、MindSpeed（昇腾 Megatron），全部落在 `verl/workers/engine/` 下的同名目录，经 `EngineRegistry` 按 `(model_type, backend, device, vendor)` 注册分发（`verl/workers/engine/base.py:459`）；
- 推理（rollout）后端三套：vLLM、SGLang、TensorRT-LLM，落在 `verl/workers/rollout/`，按 `(engine, mode)` 字符串路由（`verl/workers/rollout/base.py:140`）；
- 硬件三族：NVIDIA／昇腾／ROCm，由 `verl/plugin/platform/` 以 `PlatformBase`（`verl/plugin/platform/platform_base.py:20`）的 34 方法契约拉平，三内置平台以厂商名 `nvidia`／`huawei`／`amd` 注册。

工程上一切行为由 Hydra 配置驱动：`verl/trainer/config/ppo_trainer.yaml`（540 行）是单一入口配置。

知识图谱入图 **413 文件**＝340 `.py`＋50 `.yaml`＋10 `.md`＋4 `.txt`＋3 `.sh`＋其余 6；未入图的大头是 `tests/`（375 文件）、`examples/`（183）、`docs/`（181）、`docker/`（86）（均未入图，本文不给行号锚）。判断代码新旧的第一手线索在 `README.md:57`：2026/11 起主线 PPO 只走 V1，V0 的 `RayPPOTrainer` 已移除，fully-async 与 one-step-off 训练器迁去了独立仓 verl-recipe（钉在 verl v0.9.1）。

## 2. 五分钟架构

三条主线把 413 个文件串起来：

**主线一：训练入口与 Worker。** `verl/trainer/main_ppo.py:119` 的 `TaskRunnerV1.run`（`verl/trainer/main_ppo.py:166`）读 Hydra 配置后调 `get_trainer_cls(config.trainer.v1.trainer_mode)`（`verl/trainer/main_ppo.py:174`）取 trainer 类——注册表实现在 `verl/trainer/ppo/v1/trainer_base.py:1998`，返回 `PPOTrainer`（`verl/trainer/ppo/v1/trainer_base.py:112`）三个子类之一：`PPOTrainerSync`（`verl/trainer/ppo/v1/trainer_sync.py:25`）、`PPOTrainerColocateAsync`（`verl/trainer/ppo/v1/trainer_colocate_async.py:20`）、`PPOTrainerSeparateAsync`（`verl/trainer/ppo/v1/trainer_separate_async.py:46`）。注意 `verl/trainer/main_ppo.py:176` 无条件 `config.transfer_queue.enable = True`——v1 线恒走 transfer queue。trainer 不直接碰 GPU：worker 骨架在 `verl/workers/engine_workers.py`（其 `verl/workers/engine_workers.py:59` 在模块顶层就 import QAT 低精度工具），由单控制器 `verl/single_controller/` 分发——`@register` 装饰器（`verl/single_controller/base/decorator.py:473`）把 Worker 方法升级为 WorkerGroup 级 dispatch/collect RPC，Ray 编排骨架是 `RayResourcePool`（`verl/single_controller/ray/base.py:108`）与 `RayWorkerGroup`（`verl/single_controller/ray/base.py:425`；所在文件 1148 行）。

**主线二：rollout 与权重同步。** 生成侧由 `verl/workers/rollout/` 承担：注册表在 `verl/workers/rollout/base.py:140`（如 `("vllm", "async")` 映射到 `verl/workers/rollout/base.py:141` 的模块路径字符串），路由器 `GlobalRequestLoadBalancer` 做 LRU 粘性会话＋最小在飞路由（`verl/workers/rollout/router.py:133`），副本生命周期与防旧权重命中外部 KV 缓存的 `prefix_cache_salt`（`verl/workers/rollout/replica.py:39`）在 replica。训练→推理的权重通道是 `verl/checkpoint_engine/`（NCCL/HCCL/NIXL/Mooncake/Kimi/分片 NIXL/delta 等 9 个可选引擎类），训练分片合并回 HF 格式靠 `verl/model_merger/` 三后端。

**主线三：配置体系。** `verl/trainer/config/ppo_trainer.yaml:8` 的 defaults 列表共 14 条（13 个组件＋`_self_`），以 `model_engine: dp`（`verl/trainer/config/ppo_trainer.yaml:10`）为轴经 `${model_engine}_actor` 类插值切换引擎变体；yaml 的 `_target_` 落到 `verl/workers/config/` 的 dataclass（入口 `verl/workers/config/__init__.py:15` 再导出十个子模块）。四个 `_generated_ppo_*_trainer.yaml` 是展平快照、头部钉明 never used，仅供查阅。

## 3. 目录地图

图谱 16 层（层号下文以「图谱层 N」引用）归并成七组，跨层导入方向＝被依赖最重的组在最底：

| 组 | 图谱层（文件数） | 一句话 |
|---|---|---|
| 工程与入口 | 图谱层 1 仓根工程配置（15）＋图谱层 2 包入口、协议与单控制器（12） | pyproject/setup/manage_envs 与 `DataProto`、single_controller 骨架；图谱层 1 是全图唯一不 import 代码层的层 |
| 通用工具 | 图谱层 3 张量与杂项（15）＋图谱层 4 数据集分词（15）＋图谱层 5 分布式平台日志（20）＋图谱层 6 采集器（11） | 全仓被依赖最重：图谱层 3 被其余 11 层 153 条 imports、图谱层 5 被 140 条指向 |
| 配置双雄 | 图谱层 7 Hydra 训练配置（51）＋图谱层 9 workers 配置数据类（15） | yaml 树与 dataclass schema，65 条 configures 边从图谱层 7 落到图谱层 9 |
| 训练线 | 图谱层 8 训练主入口、PPO 与指标（46） | `main_ppo.py`、`core_algos.py`（2595 行）、v1 三 trainer、checkpoint/skip/distillation 子包，层内互引 72 条全仓最密 |
| 引擎与 rollout | 图谱层 10 FSDP 系引擎（33）＋图谱层 11 Megatron 系引擎（34）＋图谱层 12 rollout 引擎与路由（44） | 训练引擎六后端＋推理三后端；图谱层 11 反向复用图谱层 10 基建 6 条 |
| 权重与合并 | 图谱层 13 权重同步与模型合并（22） | checkpoint_engine 九引擎＋model_merger 三后端 |
| 实验线与外围 | 图谱层 14 agent 与奖励循环（34）＋图谱层 15 融合 kernel 与量化（26）＋图谱层 16 engine worker 与运维脚本（20） | agent_loop／reward_loop／teacher_loop、LCE kernel、QAT、`engine_workers.py` 与 `scripts/` |

## 4. 核心子系统深读

**①单控制器与 Worker 骨架。** 批数据协议 `DataProto`（`verl/protocol.py:295`，TensorDict＋non_tensor_batch＋meta_info 三层）配 driver 侧零取数的 `DataProtoFuture`（`verl/protocol.py:1135`）与分发型入口 `BatchData`（`verl/protocol.py:1192`）。分发装饰器把 dispatch_mode 等元数据经 `MAGIC_ATTR`（`verl/single_controller/base/decorator.py:24`）挂上函数对象，`Dispatch` 枚举（`verl/single_controller/base/decorator.py:27`）注册 8 种分发模式。

**②训练后端与融合 LM 头。** FSDP 系四引擎共用 `verl/workers/engine/base.py` 的注册分发与 `verl/workers/engine/fused_lm_head.py`（规格折叠成标量对、零额外张量分配）；Megatron 系主实现 `verl/workers/engine/megatron/transformer_impl.py`（1618 行）内钉 `delta_pin_snapshots = False`（`verl/workers/engine/megatron/transformer_impl.py:175`）——注释记录了 30B/235B 规模下整组 pin 耗尽 cudaHostAlloc 池、致无关分配 OOM 的实测教训。

**③rollout 引擎与路由。** 三后端异步服务器是重灾区（`vllm_async_server.py` 1943 行）；`vllm/__init__.py` 包初始化即执行 `apply_npu_vllm_patches()`（import 副作用）；三后端 `wake_up` 对 HYBRID 部署均抛 ValueError（唤醒在 `update_weights` 内做，睡/醒不对称）。

**④权重同步与模型合并。** 9 个可选引擎类经 `verl/checkpoint_engine/__init__.py:82` 的 try/except 导入聚齐；**最大的坑**：`verl/checkpoint_engine/delta_checkpoint_engine.py:710` 无平台守卫的顶层注册把同文件 `verl/checkpoint_engine/delta_checkpoint_engine.py:240` 注册的 `DeltaShardedCheckpointEngine` 覆盖成昇腾 HCCL 版——CUDA 环境导入即被覆盖，读注册名会被骗。

**⑤平台抽象、profiler 与指标。** `verl/utils/distributed/device.py:11` 的模块 docstring 自述为 `verl.plugin.platform` 的向后兼容门面（全仓 80+ 导入点）；profiler 门面 `DistProfiler` 延迟装载五种工具后端，`annotate`（`verl/utils/profiler/profile.py:358`）的降级契约是只在建立后端采集失败时回退原函数、绝不把函数调用本身包进 try。

**⑥实验线与 kernel/量化。** agent loop（1415 行四态状态机＋九方言 tool parser）、五类 reward manager、教师池；`RateLimitedRewardManager`（`verl/experimental/reward_loop/reward_manager/limited.py:172`）的并发信号量/RPM/TPM 三层限流全是类级全局资源——先建锁定，后到的真限流配置只告警被忽略（`verl/experimental/reward_loop/reward_manager/limited.py:269` 的注释直言这可能危险；`verl/experimental/reward_loop/reward_manager/limited.py:286` 起的 warning 写明后到的 max_rpm/max_tpm 设置将被忽略）。融合交叉熵是三后端（triton/tilelang/liger）×双设备（cuda/asc）矩阵；量化方案表在 `verl/workers/qat/quant_config.py:45`——verl 的 MXFP4 特指「MXFP4 权重＋动态 MXFP8 输入」私有组合，非上游 W4A4 预设。

**⑦配置体系与运维脚本。** 图谱层 7 的 51 个文件＝48 个 `.yaml`（47 个在 `verl/trainer/config/` 下，另 1 个是 `verl/trainer/runtime_env.yaml`）＋`verl/trainer/config/config.py`／`algorithm.py`／`__init__.py` 三个 Python 件；全图另 2 个 `.yaml` 是仓根 `.pre-commit-config.yaml` 与 `.readthedocs.yaml`；运维件在 `scripts/`（配置展平 `print_cfg.py`、环境诊断 `diagnose.py`、rollout 检视 TUI `rollout_viewer.py` 等 18 个）。

## 5. 新人第一周路线

按图谱 16 步导览排 5 天（动手前先装环境，见第 6 节）：

- **Day 1（导览 step-01~03）**：读 `README.md` 与 `pyproject.toml` 建立多后端心智；精读 `verl/protocol.py:295` 起 `DataProto` 与 `verl/single_controller/base/decorator.py:473` 的 `@register`；扫 `verl/utils/tensor/torch_functional.py` 的 `logprobs_from_logits` 四路分派与 `verl/utils/tensor/seqlen_balancing.py` 的负载均衡。
- **Day 2（step-04~06）**：数据管线 `verl/utils/dataset/rl_dataset.py` 与分词器 `verl/utils/tokenizer/tokenizer.py`；平台抽象 `verl/plugin/platform/platform_base.py:20` 与注册管理器；profiler 家族 `verl/utils/profiler/profile.py`。
- **Day 3（step-07~09）**：Hydra 配置树从 `verl/trainer/config/ppo_trainer.yaml:8` 走一遍 defaults 合并；训练入口 `verl/trainer/main_ppo.py:166`→`verl/trainer/ppo/v1/trainer_base.py`；对照 `verl/workers/config/__init__.py:15` 看 yaml `_target_` 落点。
- **Day 4（step-10~12）**：引擎注册机制 `verl/workers/engine/base.py`；FSDP／Megatron 两个 transformer_impl 对读；rollout 注册表 `verl/workers/rollout/base.py:140` 与路由器 `verl/workers/rollout/router.py:133`。
- **Day 5（step-13~16）**：权重同步 `verl/checkpoint_engine/base.py` 与 model_merger；实验线 `verl/experimental/`；kernel/QAT；最后把 `verl/workers/engine_workers.py` 与 trainer 对读，全链路（trainer→worker→引擎→rollout→权重回传）闭合成环。

动手命令参考 `README.md` 的 Quick Start 与 `examples/`（未入图）；`tests/`（未入图）按 `cpu_unit_tests`／`gpu_unit_tests`／`npu_unit_tests` 三类 CI workflow 组织。

## 6. 构建、测试与发布

`pyproject.toml`（544 行）把后端组合做成 **13 个 PEP 621 extras**（`pyproject.toml:28` 起，tomllib 现数：test/math/verl-core/flash-attn-cu130torch214/cupy-cu130/vllm/sglang/fsdp/megatron/veomni/ci/torchtitan/cpu）；trtllm 整组 DEFERRED（`pyproject.toml:25` 注明其 RC sdist 会让 `uv lock` 爆炸）。互斥集 **4 组**登记在 `pyproject.toml:378` 的 `[tool.uv].conflicts`（vllm+sglang+cpu／fsdp+cpu／megatron+cpu／veomni+cpu）。`manage_envs.py`（938 行，模块 docstring `manage_envs.py:15`「Universal-lock uv environment driver」）用单一 `uv.lock` 通用锁按任务把无冲突 extras 物化进命名 venv。`setup.py` 是 pyproject 失效时的兜底安装入口（18 项 install_requires，`transformers` 排除 5.6.0——该版本 flash-attention 在无 sink 模型上崩溃，见 `requirements.txt:18` 起两行注释，窗口即 `requirements.txt:20` 的 `>=5.5.3,!=5.6.0,<5.19`）。requirements 三件＝`requirements.txt`（28 行）／`requirements-npu.txt`（25 行）／`requirements-test.txt`（5 行）。昇腾环境用 `scripts/install_vllm_mcore_npu.sh`（83 行，硬件档 a2/a3/a5 校验）与 `scripts/install_sglang_mcore_npu.sh`（60 行）。配置零漂移由 `.pre-commit-config.yaml:19` 的 `autogen-trainer-cfg` 钩子（`.pre-commit-config.yaml:21` 调 `scripts/generate_trainer_config.sh`，53 行）守护：展平四份 `_generated_*` 快照并 `git diff` 校验。

## 7. 设计哲学与坑

**注释与实现打架（引用时带双锚对读）**：①`verl/plugin/platform/platform_cuda.py:51` 注释称缺 `nvidia-smi` 时视 torch.cuda 构建为充分证据，但 `verl/plugin/platform/platform_cuda.py:66-67` 实际 `return False`（ROCm 版 `verl/plugin/platform/platform_rocm.py:56` 才返回 True）；②`verl/plugin/platform/platform_manager.py:32` docstring 举例注册名 `cuda`/`npu`，实作以厂商名注册；③`verl/utils/misc/fs.py:74` 注释写 base64 编码、`verl/utils/misc/fs.py:75` 实际调 `md5_encode`；④`verl/experimental/reward_loop/reward_score/math_dapo.py:257` 返回注解 `float`、`verl/experimental/reward_loop/reward_score/math_dapo.py:278` 实返三键字典；⑤`verl/workers/kernel/linear_cross_entropy/liger/lce_kernel.py:38` 报错钉 `liger-kernel==0.8.4` 而 `verl/workers/kernel/linear_cross_entropy/liger/lce_kernel.py:53` 写 `>=0.8.4`；⑥`verl/utils/tensor/torch_functional.py:38` 常量名 `FLAH_ATTN_CROSS_ENTROPY_LOSS_AVAILABLE` 拼写少 S。

**上游真 bug（静态核实）**：`verl/checkpoint_engine/delta_checkpoint_engine.py:710` 注册覆盖（见第 4 节④）；`verl/workers/engine/megatron/utils/sequence_parallel.py:50` 对 int 属性 `ndim` 加括号调用、构造报错串时先抛 TypeError；`scripts/megatron_merge_lora.py:58` 的 `device` 实参是字面量字符串 `"device"`，param offload 开启时断言必失败；`verl/protocol.py:1001` 的 `unfold_column_chunks` non_tensor_batch 分支漏判 `split_keys is None`；`verl/utils/tensor/torch_dtypes.py:41` 的 `supported_type` 仍按枚举迭代已去枚举化的普通类（调用即 TypeError，两方法全仓零调用方）。

**行为陷阱**：限流器类级全局先建锁定（第 4 节⑥）；`EngineRegistry` docstring 漂移（`verl/workers/engine/base.py:507` 仍写旧版单键参数）而 `verl/workers/engine/base.py:459` 断言文案含上游笔误 `registed`；MoE 负载均衡指标每序列最后一个有效响应 token 必剔除（该 token 只被采样从未回喂，不剔会给专家 0 记入幻影分配）；`verl/utils/profiler/memory_utils.py:272` 构造保存的 `out_dir`/`tag` 从不被 `verl/utils/profiler/memory_utils.py:276` 起的转储方法读取。

## 8. 深入索引

- explain 12 篇（`explain/` 目录）：01 仓根与单控制器／02 分词数据集分布式平台／03 采集器／04 Hydra 配置／05 训练入口与 PPO／06 workers 配置数据类／07 FSDP 系引擎／08 Megatron 系引擎／09 rollout 引擎与路由／10 权重同步与模型合并／11 实验线／12 kernel 量化与运维脚本。
- 知识图谱：`verl/.understand-anything/knowledge-graph.json`（3,106 节点／5,949 边，16 层 16 步导览）。
- 既有 DeepWiki 快照页（背景参考，可能滞后）：`讲透宇宙/05-侦/讲透AI-10K/verl-project__verl/`。
- 论文线：HybridFlow 与 GRPO 原始论文的解读见 `verl/trainer/README.md` 与 `docs/`（未入图）。
