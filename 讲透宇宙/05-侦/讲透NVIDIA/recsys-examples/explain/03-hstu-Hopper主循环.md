# 03 · hstu：Hopper TMA+WGMMA 主循环

## 角色定位

`corelib/hstu/`（图谱 L04，40 文件）把 HSTU（Hierarchical Sequential Transduction Units，Meta 生成式推荐架构）注意力做成 **SM90 手写 CUDA 内核**：TMA 加载 + WGMMA 张量核 + warpspecialization，前向 1476 行/反向 2342 行主循环是全仓最重的设备代码。它对应论文路线的官方高性能实现（CITATION.md 引 HSTU 论文），也是示例线 `fbgemm_gpu_hstu` 之外的仓内自研路径。

## 内部结构

**两个主循环文件是心脏**：前向 `hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:99`（`CollectiveMainloopFwd`，1476 行，含 FP8 64×64 共享转置类）；反向 `hopper/mainloop_bwd_sm90_tma_gmma_ws.hpp:55`（`CollectiveMainloopBwd`，**2342 行 HSTU 库最大文件**）——`:577-588` 可见典型 warpspecialization 协议：`pipeline_do/pipeline_q/pipeline_rab` 多生产者各自 `producer_acquire`→TMA copy（`tma_load_dO/Q/Rab`，带 mcast 掩码与 barrier）→ 消费者 warp 等 barrier 后 WGMMA。**配置中枢** `hopper/kernel_traits.h`（1107 行）：瓦片形状/WGMMA atom/流水线级数的编译期 trait 选择；`static_switch.h`（140 行）按 head_dim/dtype 实例化分派；`seq_len.h:29`（`VarSeqLenTraits` 变长序列 gmem 布局，131 行）；`named_barrier.hpp`（100 行）约定各 warp 组屏障编号；瓦片调度 `tile_scheduler.hpp:33`（`SingleTileScheduler`，207 行）/`tile_scheduler_bwd.hpp:33`（`SingleTileSchedulerBwd`，101 行）；TMA 写回 epilogue 前后向双模板（`epilogue_fwd_sm90_tma.hpp:37` `CollectiveEpilogueFwd` 225 行/`epilogue_bwd_sm90_tma.hpp:37` `CollectiveEpilogueBwd`、`:205` `CollectiveEpilogueBwd_fp8`，370 行）；梯度归约清理核 `hstu_bwd_postprocess_kernel.h`（264 行）；参数结构 `hopper/hstu.h:31`（`Qkv_params`）/`:63`（`Hstu_fwd_params`，192 行）。

**Python 接口** `hopper/hstu_attn_interface.py`（1011 行）：`HSTUAttnVarlenFunc`（`:439` autograd）+`hstu_attn_varlen_func`（`:726`）+`HstuAttnQKVPackedFunc`（`:813`）；FP8 双向量化 `quantize_for_two_directions`（`:32`，e4m3 max 448.0/e5m2 max 57344.0 的 descale）。**平行实现**：`csrc/hstu_attn/src/`（kernel_traits.h 444 行等一套独立文件）与 hopper/ 并存；csrc 接线在 `hstu_attn/hstu_attn_interface.py:185`（`hstu_attn_varlen_func`）。构建 `CMakeLists.txt`（96 行）+ Makefile（51 行，tt/vt/fm/bm/am 测试目标）。

## 外部连接

上游消费方是 `examples/hstu/`：注意力工厂 `modules/hstu_attention.py:317`（`create_hstu_attention`：`:341` CUTLASS 路径/`:361` TRITON 路径）；融合层 `ops/fused_hstu_op.py:1106`（1173 行总装，`:75` `FusedHSTULayerFunction`）在其调用链里；Triton 回退内核 `ops/triton_ops/triton_hstu_attention.py`（3106 行）与本库构成"手写 SM90 vs Triton 通用"双轨。测试出口 `examples/hstu/test/hstu_attn/`（冒烟 324 行 pt/triton 双对照）与 `test_paged_hstu_attn_kernel.py`（541 行分页金标）。

## 数据流

前向：varlen 批（seq_offsets 定界）→ TMA 预取 QKV/Rab 块入 smem 流水线（producer warp 组）→ consumer warp 组 WGMMA 计算 P=QK^T→SiLU 门控注意力（HSTU 特有的激活内联）→ epilogue TMA 写回 O 与归约统计。反向：dO 重放前向块调度（tile_scheduler_bwd），dQ/dK/dV 三路梯度在 smem 流水线交错计算，postprocess 核做跨块梯度最终归约。FP8 路径下双向（激活+权重）量化 descale 在 epilogue 内联（interface.py:32 的缩放约定）。

## 设计决策

1. **warpspecialization 而非单 warp 组**：生产者（TMA）与消费者（WGMMA）分离，smem 多级流水线掩盖 HBM 延迟——SM90 的标准打法，反向比前向多一倍数据流所以 2342 行。
2. **trait 全编译期**：kernel_traits.h 1107 行把形状/atom/级数全部模板化，static_switch 按维度实例化——零运行时分支，代价是编译矩阵庞大（Makefile 五类测试目标即为此）。
3. **hopper/ 与 csrc/ 双实现**：一套面向极致性能（TMA+WGMMA），一套独立参照——正确性对账与不同 PyTorch 版本兼容的保险。
4. **varlen 一等公民**：推荐序列天然变长，VarSeqLenTraits 直接内嵌偏移布局而非 pad——与示例线 jagged 数据形态（JaggedData）严格对齐。

## 新人提示

从 `hstu_attn_interface.py` 的函数签名读数据形状约定（varlen offsets/qkv packed 两形态）；主循环先读前向 1476 行再看反向（生产者/消费者协议同一套）；改动瓦片参数必须过 kernel_traits.h 的静态断言矩阵；对拍用 `examples/hstu/test_utils.py`（595 行）的随机批生成 + `hstu_assert_close.py` 双参照误差比较（实际-fp32 vs 参照-fp32）。
