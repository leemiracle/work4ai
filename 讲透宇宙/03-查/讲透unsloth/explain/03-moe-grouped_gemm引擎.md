# 03 · kernels/moe/grouped_gemm/ —— MoE grouped GEMM 引擎与三重拷贝现场

## 角色定位
grouped_gemm 子树（kernels 2408 行 + interface.py 968 行）是 Qwen3-MoE 类模型的算力核心：把 MoE 层"多个专家的 GEMM"合并成一次 grouped 调度，省去 gather/scatter 往返。它在仓库里以"仓内子项目"形态存在——pyproject.toml 的 exclude 列表显式排除 `kernels/moe*`，不随 wheel 发布，自带 README/requirements/tests/benchmark。

## 内部结构
- **interface.py 是唯一对外面**：`:86 grouped_gemm_forward`、`:289 grouped_gemm_dX`、`:449 grouped_gemm_dW` 三个入口 + `:620 class GroupedGemm(torch.autograd.Function)` 统一 autograd。forward 签名 16 个参数（X/W/m_sizes/topk/gather_indices/permute_x/permute_y/topk_weights/fuse_mul_post/三组 kernel_config/autotune/dX_only/dW_only），backward 按 dX_only/dW_only 裁剪计算。
- **kernels/ 三件套**：forward.py（265 行）与 backward.py（502 行）是 Triton kernel 本体；autotuning.py（396 行）+ tuning.py（277 行）管 BLOCK_SIZE/num_warps/num_stages 配置搜索。
- **配套探测**：interface.py:42 supports_tma（Hopper TMA 判定）、:52 get_per_device_per_stream_alloc_fn、:787/819/840 check_valid_config_fwd/bwd_dW/bwd_dX 三道配置校验。

## 外部连接与三重拷贝现场
上层消费者是 qwen3_moe.py:176 `FastQwen3MoeModel`。HF 参考层三份并存，**同一个类名 `Qwen3MoeFusedGroupedGEMMBlock` 在三个文件各有一份**：
1. `reference/layers/qwen3_moe.py:216`——正本，与基类 `:50 Qwen3MoeGroupedGEMMBlock`（原始 HF 风格实现）同文件，fused 版内部改调 grouped_gemm 引擎；
2. `reference/moe_block.py:29`——reference 层拷贝；
3. `tests/moe_utils.py:360`——测试工具拷贝。
三者都继承 qwen3_moe.py:50 基类（图谱三条 inherits 边实证）。另有 reference/layers/llama4_moe.py（437 行）——讽刺的是 models/llama4.py 只剩 16 行注释，MoE 层的 Llama4 参考实现反而完整。

## 数据流
Qwen3Moe 模型 forward → 路由 topk → gather_indices/permute 参数打包 → GroupedGemm.apply（interface.py:620）→ autotune 未命中则 kernels/autotuning.py 搜索配置 → Triton forward.py 一次调度算完所有专家 GEMM → 训练时 backward 按 ctx 保存的 X/W/m_sizes/gather_indices（forward 内 `ctx.save_for_backward`）走 backward.py 分 dX/dW 两路。数值正确性由 moe/tests/（test_grouped_gemm.py、test_qwen3_moe.py、test_llama4_moe.py + run_qwen3_moe_tests.sh）对照参考实现验证。

## 设计决策
1. **不随 wheel 发布**（pyproject exclude）：引擎与上层模型解耦发布，降低主包依赖面；代价是 pip 用户拿不到源码，需自取。
2. **单 autograd.Function 汇聚三入口**：dX_only/dW_only 标志避免无关梯度计算，配合 fuse_mul_post 在 kernel 内融合 topk 权重乘法。
3. **拷贝式 reference**：每份参考层独立可运行，方便对照，但制造三重同名类——改名时必须三处同步（moe_block.py:29 与 moe_utils.py:360 极易漏改）。

## 新人提示
改 kernel 前先跑 moe/tests/ 三套对齐测试；读 interface.py 从 :620 GroupedGemm.forward 的 16 参数签名入手，参数名即数据流图。benchmark/benchmark_fused_moe.py 提供性能基线。锚点均 @4cb7229a。
