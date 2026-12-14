# explain-08 · Megatron 系引擎后端（图谱层 11，34 文件）

## 1. 角色定位

`verl/workers/engine/megatron/`（34 文件）是最重的训练后端：`transformer_impl.py`（1618 行）实现 `MegatronEngine`；`models/` 以 Megatron-Bridge 双轨入口做 HF 权重与并行布局转换；`patch/` 四件收六组 mcore 补丁；`mindspeed/` 是昇腾 NPU 适配（继承 Megatron 引擎只换实现）；`real_nvfp4/` 走真量化训练三步链。与图谱层 10 的关系是反向的——本层有 6 条 import 复用 FSDP 系的基建（微批四件套、融合 LM 头），另有 5 条指向图谱层 15 的融合交叉熵 kernel 与 QAT。层内互引 47 条。这一层的命题：**把 Megatron-Core 这头重装备驯服进 verl 的统一引擎接口**，多到补丁要按组管理。

## 2. 内部结构

**引擎主体**：`MegatronEngine`（`verl/workers/engine/megatron/transformer_impl.py:169`）管 device mesh、tf config 桥接、DDP/optimizer、动态上下文并行、MTP/路由重放/量化补丁编排；LMHead 变体（`verl/workers/engine/megatron/transformer_impl.py:1220`）与 ValueHead 变体（`verl/workers/engine/megatron/transformer_impl.py:1586`）沿用层 10 的「装饰即子类」模式。两处钉版事实：`delta_pin_snapshots = False`（`verl/workers/engine/megatron/transformer_impl.py:175`，注释实测 30B/235B 下整组 pin 耗尽 cudaHostAlloc 致无关分配 OOM）；引擎属性名拼作 `checkpoint_mananager`（双 n，`verl/workers/engine/megatron/transformer_impl.py:639`）——上游拼写原样保留，读代码/写引用都要用双 n。

**Bridge 双轨**：`bridge.py` 先试 `from megatron.bridge import AutoBridge`（`verl/workers/engine/megatron/models/bridge.py:16` 起 try 块，ImportError 打印安装提示后 raise），再对 ≥0.5.0 从 train_utils 再导出三符号、旧版回退本地实现（`verl/workers/engine/megatron/models/bridge.py:22` 起，本地版如 `make_value_model` 在 `verl/workers/engine/megatron/models/bridge.py:51`）；`bridge_checkpoint.py` 的 `get_dynamic_pipeline_shards`（`verl/workers/engine/megatron/models/bridge_checkpoint.py:26`）三态分片（pp=1 整只/pp=2 对半/一般情形枚举取首中层数差最小者）。模型注册表 `SupportedVLM`（`verl/workers/engine/megatron/models/registry.py:26`）枚举五个 VLM 架构名，子包入口用布尔门 `_REGISTRY_LOADED`（`verl/workers/engine/megatron/models/__init__.py:21`）保证注册只跑一次。

**THD 前向**：`model_forward.py` 是 GPT 模型序列打包默认前向——`_convert_to_nested_tensor`（`verl/workers/engine/megatron/models/model_forward.py:31`）与主入口 `gptmodel_forward_model_engine`（`verl/workers/engine/megatron/models/model_forward.py:114`）；THD 打包引擎的预处理支持 zigzag/contiguous 双 CP 布局（contiguous 给每 rank 连续区间，DeepSeek-V4 类注意力变体硬要求）。

**六组补丁（全在 `mcore_patch.py`，702 行）**：①纯 torch 沃尔什-哈达玛变换（`verl/workers/engine/megatron/patch/mcore_patch.py:20`）＋`fast_hadamard_transform` 垫片注册（`verl/workers/engine/megatron/patch/mcore_patch.py:47`，ROCm 装不上原包时顶名）；②损坏 FA4 子包中和器（哨兵类 `verl/workers/engine/megatron/patch/mcore_patch.py:95`、函数 `verl/workers/engine/megatron/patch/mcore_patch.py:106`，把 `flash_attn.cute` 伪装成 ModuleNotFoundError）；③MLA 的 QKV 推导与 forward 双覆写（在 `verl/workers/engine/megatron/patch/mcore_patch.py:156` 的 `apply_patch` 体内，仅旧版 mcore 挂载；体内注释钉明 mcore 0.12 的 MLA QKV 张量推导在 `packed_seq_params` 非 None 时有 bug）；④mcore 0.12.1＋torch 2.8/2.9 的异步检查点写函数补丁（`verl/workers/engine/megatron/patch/mcore_patch.py:506`）；⑤MTP 推理后处理包装（`verl/workers/engine/megatron/patch/mcore_patch.py:608`）；⑥重计算反向显存泄漏修复（`verl/workers/engine/megatron/patch/mcore_patch.py:628`，MTP 层检查点必须跳过 `resize_(0)`）。`router_replay_patch.py`（468 行，`verl/workers/engine/megatron/patch/router_replay_patch.py:35` 的注释注明改编自 THUDM/slime）另有 `RouterReplayAction` 三值枚举（RECORD/REPLAY_FORWARD/REPLAY_BACKWARD，`verl/workers/engine/megatron/patch/router_replay_patch.py:38`）与 `RouterReplay` 类（`verl/workers/engine/megatron/patch/router_replay_patch.py:44`）；同目录还有 MTP 补丁（568 行）与 ROCm 补丁（49 行，gfx950 上 TE 的 MXFP8 问题）。

**配套件**：检查点管理 `MegatronCheckpointManager`（`verl/workers/engine/megatron/utils/checkpoint_manager.py:113`，v2 三树布局 model/optimizer/extra）；动态上下文并行的 TensorDict 适配 `DynamicCPScheduler`（`verl/workers/engine/megatron/utils/dynamic_cp_scheduler.py:112`）；核心工具集 `megatron_utils.py`（1442 行：146 行模型主工厂、pinned cpu offload 至多分配一次防 2× 峰值 OOMKill、TE fp8 权重工作区清理）；delta 导出（`delta_export.py` 509 行，构建在 Bridge 参数映射之上）。昇腾线在 `mindspeed/`：两个引擎类直接继承 Megatron 同名变体（`verl/workers/engine/mindspeed/transformer_impl.py:57` 与 `verl/workers/engine/mindspeed/transformer_impl.py:91`）。

## 3. 外部连接

- 注册表键是两模块元组（mindspeed 先于 megatron，见图谱层 10 的 `_BACKEND_MODULES`）——昇腾上同一 backend 字符串解析到 mindspeed 实现。
- 蒸馏的词表并行 KL（`verl/trainer/distillation/megatron/losses.py:25` 的 `vocab_parallel_log_softmax`）跨 TP 分片做数值稳定 log_softmax——训练线（图谱层 8）里唯一的 Megatron 专属数学件。
- 5 条 import 下探图谱层 15：融合线性交叉熵三后端分发器与 QAT 低精度工具；`real_nvfp4` 三步链（配置期写 recipe→模块初始化后重刷→运行期逐 TE 模块证精度）的校验层在 `utils/real_nvfp4/config.py`。
- 权重导出走 `delta_export`＋`spec.py` 契约（图谱层 10）交权重同步线（图谱层 13）。
- 检查点薄封装 `dist_checkpointing.py`（75 行）只在 `megatron.core >= 0.14.0` 时传 `content_metadata`，加载侧先 import transformer_engine 再 `add_safe_globals([AdamW])`——未装 TE 时 ImportError 被静默吞、AdamW 也不会进 safe_globals，恢复旧检查点会碰到 pickle 白名单问题。

## 4. 数据流

HF 权重经 Bridge 转 Megatron 布局（并行参数校验：TP×PP 与 ETP×EP×PP 都须整除 WORLD_SIZE）→ `make_megatron_module` 工厂建模型（值头钩子与 MoE 路由冻结按引用登记、PEFT 先于 DDP 包装）→ DDP/optimizer 装配 → THD 打包前向（量化对齐、CP 布局选择）→ 反向 → Megatron 分布式 checkpoint（v2 三树）。MTP 训练分支里 label 与 loss_mask 都带 `need_roll=True`（logits_processor 分支才只对 label 键 roll）。路由重放流：RECORD 期跨序列并行 rank 合并 router top-k 索引、REPLAY 期在 forward/backward 两向重放保确定性训练。

## 5. 设计决策

- **上游 bug 用补丁矩阵管理**：FA4 损坏子包不删模块而是塞哨兵类中和、哈达玛变换注册 shim 顶名、MLA QKV bug 定版本钉注释——每个补丁都写明针对的上游版本，升 mcore 时按注释清单逐个退役。
- **Bridge 版本双轨收窄暴露面**：只再导出三个符号（`LinearForLastLayer`/`freeze_moe_router`/`make_value_model`），其余 Bridge API 不直接进 verl——上游版本漂移的爆炸半径被限制在 bridge.py 一个文件。
- **属性名拼写错误不修**：`checkpoint_mananager` 双 n 已是公开属性名（`verl/workers/engine/megatron/transformer_impl.py:639`），改名的破坏面大于拼写洁癖的收益——文档跟着错拼走。
- **pin 内存默认关**：`delta_pin_snapshots = False` 是实测教训（30B/235B 整组 pin 耗尽 cudaHostAlloc 引发无关分配 OOM）——性能优化默认值要让位给大模型的生存权。
- **VLM 注册表用枚举钉架构名**：五个 `ForConditionalGeneration` 类名字符串进 enum（`verl/workers/engine/megatron/models/registry.py:26`）——拼错在 import 期就爆，不等到加载权重。
- **不可达死路径也修口径**：`megatron_utils.py` 里 `normalize_pp_vpp_params` 按旧签名 7 参调 5 参 `normalize_model_name`（调用即 TypeError），虽两函数全仓零消费方，仍在图谱里标注为上游重构未同步——死代码的坑留给未来解冻的人。

## 6. 新人提示

1. 找「Megatron 上某行为为什么和上游不一样」：先查 `patch/` 四件的头部注释（每组补丁都钉了针对的 mcore 版本），再看 `transformer_impl.py` 的补丁编排顺序。
2. 引擎属性拼写以 `verl/workers/engine/megatron/transformer_impl.py:639` 为准（`checkpoint_mananager`）——自动化脚本用正确拼写会 AttributeError。
3. 昇腾训练问题分两步：先确认走的是 mindspeed 还是 megatron 实现（注册表顺序决定），再进对应 transformer_impl。
4. `get_dynamic_pipeline_shards` 的分片结果影响 checkpoint 布局——改 pp_size 后旧检查点不能直接用，走 v1→v2 迁移脚本。
5. real_nvfp4 三步链任何一步失败都 fail-fast（三连拒 fp8/fp4_param/自带 recipe）——想在 fp8 基础上微调的配置会被拒绝，这是刻意的排他设计。
6. `mindspeed` 引擎零独立代码路径的优势：层 11 的工具（检查点、CP 调度、delta 导出）昇腾全复用，排查问题时不用按硬件分叉读。
