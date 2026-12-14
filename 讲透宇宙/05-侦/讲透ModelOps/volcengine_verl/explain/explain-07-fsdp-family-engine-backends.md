# explain-07 · FSDP 系引擎后端（图谱层 10，33 文件）

## 1. 角色定位

`verl/workers/engine/` 的非 Megatron 半区：`base.py` 定义训练引擎接口与注册表，fsdp/veomni/torchtitan/automodel/fsdp_turbo 五个后端的 `transformer_impl.py` 是具体实现，`fsdp/models/` 收 NPU 与 VLM 的 monkey patch。与图谱层 11 的关系是「基座与重装备」——Megatron 系反而有 6 条 import 反向复用本层基建（微批工具、融合 LM 头等）。层内互引 52 条，向下取图谱层 3 工具 32 条、图谱层 5 分布式 16 条。这一层的命题：**把五种训练后端的差异压缩进一个注册表**——按 `(model_type, backend, device, vendor)` 四元组注册分发，trainer 侧零 if-else。

## 2. 内部结构

**接口与注册表**：`BaseEngine`（`verl/workers/engine/base.py:29`，docstring 自述「接口发布前仍会变」）定义初始化、双模切换、优化器三步、批前后向、逐张量参数导出三档（全量/分片/增量差分）、检查点、CPU 快照换入换出；`EngineRegistry`（`verl/workers/engine/base.py:369`）的 `_BACKEND_MODULES`（`verl/workers/engine/base.py:380`）七键懒加载——fsdp 与 fsdp2 同模块、megatron 键是两模块元组且**昇腾侧 mindspeed 必须先于 megatron 导入**（注释钉明 NPU monkey patch 生效顺序）。注册键冲突的断言文案（`verl/workers/engine/base.py:459`）里 `registed` 是上游笔误。

**五后端实现**：`FSDPEngine`（`verl/workers/engine/fsdp/transformer_impl.py:116`，类体 966 行、所在文件 1,501 行）是主力——建模型/优化器/调度器、梯度同步上下文、DTensor 分片导出；它的 `FSDPEngineWithLMHead`（`verl/workers/engine/fsdp/transformer_impl.py:1130`）与 `FSDPEngineWithValueHead`（`verl/workers/engine/fsdp/transformer_impl.py:1471`）是「装饰即子类」变体。`VeOmniEngine`（`verl/workers/engine/veomni/transformer_impl.py:154`）**继承 FSDPEngine 但绕过其构造路径**——fsdp 实现里多处 getattr fallback 注释点名此差异；`TorchTitanEngine`（`verl/workers/engine/torchtitan/transformer_impl.py:106`，FSDP2＋TP＋PP）把 torchtitan 的 Trainer 组装进 verl 接口；`AutomodelEngine`（`verl/workers/engine/automodel/transformer_impl.py:70`）把构建全链委托 NeMo AutoModel（`nemo_automodel`）基座；fsdp_turbo 后端的注册装饰器（`verl/workers/engine/fsdp/fsdp_turbo_impl.py:24`）直接写明 `backend="fsdp_turbo", device=["cuda", "npu"]` 双设备。

**Ulysses 序列并行**：模块级全局进程组 `_ULYSSES_SEQUENCE_PARALLEL_GROUP`（`verl/workers/engine/fsdp/utils/ulysses.py:31`）配存取器；拼写守卫别名 `gather_outpus_and_unpad`（`verl/workers/engine/fsdp/utils/ulysses.py:242`）调用即 raise 指回正名（`verl/workers/engine/fsdp/utils/ulysses.py:249`）；HF transformers 侧的头数校验（`verl/workers/engine/fsdp/models/ulysses.py:32`）与 flash attention 前向替换（`verl/workers/engine/fsdp/models/ulysses.py:67`）。

**monkey patch 编排**：`apply_monkey_patch`（`verl/workers/engine/fsdp/models/monkey_patch.py:76`）依次施加 Ulysses 头数校验、VLM 混合批 patch、Qwen3.5 线性注意力 patch 与 Ulysses 的 flash attention 前向替换（`verl/workers/engine/fsdp/models/monkey_patch.py:105`）；VLM 注册表 `VLM_MODEL_SPECS`（`verl/workers/engine/fsdp/models/vlm.py:73`）以 `VLMModelSpec`（`verl/workers/engine/fsdp/models/vlm.py:61`）登记八族（qwen2_vl／qwen2_5_vl／qwen3_vl／qwen3_vl_moe／qwen3_5／qwen3_5_moe／glm4v／glm4v_moe）；`fsdp_utils.py`（1342 行）提供 wrap policy（`verl/workers/engine/fsdp/utils/fsdp_utils.py:81`）与 FSDP2 包装（`verl/workers/engine/fsdp/utils/fsdp_utils.py:562`）。

**检查点与激活卸载**：SPMD 基类 `BaseCheckpointManager`（`verl/workers/engine/checkpoint_manager.py:37`，存取 model/optimizer/lr_scheduler/extra_states 四类）与 FSDP 实现 `FSDPCheckpointManager`（`verl/workers/engine/fsdp/utils/checkpoint_manager.py:58`，类体 459 行直到文件末尾、per-rank 分片）；激活 CPU 卸载三档——抽象 `OffloadHandler`（`verl/workers/engine/fsdp/utils/activation_offload.py:90`）、同步版（`verl/workers/engine/fsdp/utils/activation_offload.py:137`）、异步双缓冲版（`verl/workers/engine/fsdp/utils/activation_offload.py:221`，继承同步版）。

**共享集成层**：FSDP、VeOmni、Megatron 三系引擎共享的融合 LM 头（三个导入方：`verl/workers/engine/fsdp/models/fused_kernel.py`、`verl/workers/engine/veomni/utils/fused_kernel.py`、`verl/workers/engine/megatron/models/model_forward_fused.py`）——规格 `LMHeadPostprocessSpec`（`verl/workers/engine/fused_lm_head.py:105`，四步语义：乘 pre_logit_scale→软帽→乘 post_logit_scale→除温度）、标量折叠 `resolve_effective_lce_params`（`verl/workers/engine/fused_lm_head.py:320`，代数等价折叠零额外张量分配）、`fused_lm_head_forward`（`verl/workers/engine/fused_lm_head.py:425`，FSDP2 模块生命周期内经 `MethodType` 绑定拟方法）。微批与打包四件套 `pad_packed_inputs`（`verl/workers/engine/utils.py:24`）/`prepare_micro_batches`（`verl/workers/engine/utils.py:50`）被 fsdp 与 megatron 两系共同消费；torchtitan 的 HF→torchtitan 模型名映射在 `derive_torchtitan_name_and_flavor`（`verl/workers/engine/torchtitan/utils.py:80`）；VeOmni 的融合头挂接入口是 `patch_veomni_forward_with_backends`（`verl/workers/engine/veomni/utils/fused_kernel.py:40`，替换 `model.loss_function` 而非重写 forward）。

## 3. 外部连接

- trainer（图谱层 8）经 `engine_workers.py` 按配置的 backend 字符串从 `EngineRegistry` 取引擎类——本层与训练线之间只隔一个注册表查表。
- `spec.py`（284 行）定义与分片 delta 引擎（图谱层 12 权重同步线）的分片导出契约：逐参按全 rank 同序 yield 名/本地分片/规格三元组，规格用 torch 自己的词汇表。
- 图谱层 11 Megatron 系反向取用本层的微批四件套与 `fused_lm_head`；图谱层 15 的 kernel README 以 documents 边指向本层 transformer_impl。
- `fsdp/models/npu_patch.py`（589 行）替换 transformers 各 Qwen 族的 forward/RoPE/RMSNorm——昇腾 FSDP 训练的真入口之一，与 `qwen3_5.py`（457 行 GatedDeltaNet 线性注意力 packed/CP patch）构成华为线专件。

## 4. 数据流

训练侧：trainer 拿到引擎类 → `BaseEngine.__init__` 路径里建模型（HF 工厂＋monkey patch 编排）→ FSDP1/FSDP2 包装 → 优化器与调度器 → `prepare_micro_batches` 切微批 → 前向（可选融合 LM 头路径：logits 不物化、LCE kernel 直接吃 hidden）→ 反向（可选激活 CPU 卸载双缓冲）→ 梯度同步上下文 → 优化器步。权重导出侧：按 `spec.py` 契约逐参 yield 分片三元组交给权重同步引擎（图谱层 13），差分档只导出变化张量。检查点侧：`FSDPCheckpointManager` per-rank 落盘分片模型与优化器状态。

## 5. 设计决策

- **注册表代替继承树分发**：五后端不共享「选谁」的逻辑——`EngineRegistry.register` 装饰器各自登记，`_ensure_backend_loaded` 首次取用时才 import 模块——启动期不背上用不到的后端。
- **导入顺序是正确性约束**：`_BACKEND_MODULES` 的 megatron 键是两模块元组、mindspeed 在前——注释写明装了昇腾适配库的环境若顺序颠倒，迁移补丁会让 Megatron 把 NPU 误判成 GPU。这种约束无法用类型系统表达，只能钉注释。
- **继承但绕路**：`VeOmniEngine` 继承 `FSDPEngine` 却不走其构造——复用方法实现而拒绝其初始化语义，是「继承当 trait 用」的写法；读 VeOmni 路径不能拿 FSDP 构造流程类推。
- **拼写守卫别名**：`gather_outpus_and_unpad`（少了 t）不删掉反而调用即 raise 指回正名——把历史 API 误用变成显式报错，好过静默 404。
- **装饰即子类**：WithLMHead/WithValueHead 变体用多继承装配（如 `VeOmniEngineWithLMHead(VeOmniEngine, FSDPEngineWithLMHead)`），不复制实现——代价是 MRO 复杂、初始化顺序要小心。
- **接口自认不稳定**：`BaseEngine` docstring 明说 subject to change——本层是活跃开发区，下游别锁死接口。

## 6. 新人提示

1. 加新训练后端的入口在注册装饰器（仿 `verl/workers/engine/fsdp/fsdp_turbo_impl.py:24`），四元组里 device 是列表——同一后端可跨 cuda/npu（fsdp_turbo 即先例）。
2. 排查「引擎行为与预期不符」先确认 VeOmni 是否绕过了你正在读的那个 FSDP 构造分支——getattr fallback 注释就是为此留的。
3. 融合 LM 头三件事成套：规格构造、标量折叠、forward 绑定——只改一处会出现「代数等价但数值不等」的诡异回归。
4. Ulysses 组是模块级全局单例（`verl/workers/engine/fsdp/utils/ulysses.py:31`）——单测里反复初始化会串组，注意清理。
5. 激活卸载三档的选择：同步版稳妥、异步双缓冲快但占双倍缓冲——先在 `OffloadHandler` 抽象层理解契约再看实现。
6. NPU 线问题先看两个 patch 文件：`npu_patch.py`（transformers 层）与 `qwen3_5.py`（线性注意力层），多数「昇腾上结果不对」的根因在这两处版本错配。
