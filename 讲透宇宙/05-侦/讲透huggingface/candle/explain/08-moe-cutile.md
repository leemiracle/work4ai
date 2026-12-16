# 08 · candle-nn/src/moe/cutile.rs —— 用 cuTile DSL 写的路由感知 MoE GEMM（778 行）

## ① 角色定位

candle-nn/src/moe/ 目录的独子文件，实现 vLLM/SGLang 一脉的 **moe_align_block_size + 分组 GEMM** 两段式 MoE 计算，但武器不是 CUDA C++ 而是 cuTile——一个用 Rust 宏直接在 .rs 里写 GPU tile kernel 的 DSL（`#[cutile::module]` :15、`#[cutile::entry]` :20）。它把"token 按专家排序对齐→专家内分块 GEMM→路由权重缩放→scatter 回 [tokens×top_k, n]"整条链路做成一次 kernel launch（外加一次对齐 kernel）。硬约束：**BF16 专用 + CUDA 专用**（:493-495 首个校验就是 dtype），专家数上限 1023（:13）。这是全仓最"前沿"的文件——cutile、sm_120（Blackwell）优化提示都指向 2025+ 的新硬件世代。

## ② 内部结构

1. **kernel 模块（:15-308）**：`routed_grouped_matmul<const BM/BN/BK/GROUP_M/TOP_K/MUL_ROUTED_WEIGHT>`（:26-33 六个编译期泛型）。body 是 cuTile Tile DSL：`get_tile_block_id` 取 pid 后先做 grouped-GEMM 经典 swizzle（:46-61，GROUP_M 分组提高 L2 局部性）；读 num_tokens_post_padded 判定有效行（:63-76）；构造 sorted_token_ids 的指针瓦片与掩码（:77-98）；读当前 tile 的 expert id（:100-113）；expert==-1 直接写零（:147-157，padding 段）；否则三重循环外的 k-tiling：input [BM,BK]×weight [BK,BN] 用 `mmaf` 累加 f32（:216-267），可选 fused 路由权重乘法（:271-293 MUL_ROUTED_WEIGHT 分支），最后 convert bf16 + store（:295-302）。
2. **MoeInputMode 枚举（:310-318）**：TokenRows（每 token 一行，top-k 复用）/RoutedRows（每路由一行）——影响 TOP_K 泛型取值。
3. **MoeRouting（:327-449）**：路由计划宿主。`new(topk_ids, num_experts)`（:345）做全量校验（u32/i32、非空、≤1023），按 vLLM 语义算 padded 上界 em（:367-377：`num_routes + num_experts*(bm-1)` 再夹紧），分配 sorted_token_ids/expert_ids/num_tokens_post_padded/cumsum 四块显存，然后 `launch_alignment::<T>`（:393-421 按 dtype 双发）调 candle-kernels 的 ffi 对齐 kernel 完成 GPU 侧排序。
4. **宿主入口三件**：`routed_grouped_matmul`（:454 公开）/`warmup_routed_grouped_matmul`（:472 预编译用）/`routed_grouped_matmul_inner`（:491 实体）。
5. **辅助与测试（:647-778）**：launch_alignment 封装、default_config（:705 按 token/expert 数选瓦片）、require_contiguous/cuda_storage/same_device/checked_i32 校验族、:766 起的 tile_config_thresholds 单测。

## ③ 外部连接（图谱查证）

出边 3 条：candle-core/src/cuda_backend/mod.rs（CudaDevice/CudaStorage/cudarc 类型）、candle-core/src/lib.rs、candle-kernels/src/ffi.rs（alignment kernel 的 extern 符号）。入边 2 条：candle-nn/tests/cutile_moe.rs（专属集成测试）与 ffi.rs（互指）。**图谱入边里没有任何 candle-transformers 模型**——grep 全模型目录确认零消费：这是已建成待接线的基础设施（经 `pub mod moe` :32 于 candle-nn 暴露），模型侧仍是 quantized/mod.rs 的 indexed_moe_forward 与 CUDA moe_*.cu 路线在服役。

## ④ 数据流：一次 MoE 前向的完整生命周期

1. **路由计划（一次性）**：gate 网络给出 `topk_ids [tokens, top_k]` → `MoeRouting::new`（:345）→ GPU 对齐 kernel 输出三件套：sorted_token_ids（按专家分组、块内 padding 的展平路由 id）、expert_ids（每 BM 块属哪个专家，空块为 -1）、num_tokens_post_padded（有效行数）——正是 mmq_gguf 侧 ids_dst/expert_bounds 的同构物。
2. **GEMM 调用**：`routed_grouped_matmul(input, w3, &routing, mode, route_weights)`（:454）→ inner 先过 20 行校验（dtype/bf16、dims3 专家权重 [E,N,K]、K 匹配、行数按 input_mode 断言 :522-527、route_weights 形状 [tokens,top_k] f32 :534-540）。
3. **指针装配（:566-587）**：`CutileContext::new(&device)` 建立 cuTile 上下文，read/write 把各 CudaSlice 包成 DevicePtr——注意 route_weights 缺省时用 `route_weight_dummy`（1 元素占位）保住签名统一。
4. **泛型实例化（:593-607）**：瓦片参数与 TOP_K/MUL_ROUTED_WEIGHT 以**字符串 vec** 传入 `.generics(...)`——cuTile 按配置 JIT 编译对应特化（warmup 接口 compile_only=true 只编不跑 :627-630）。
5. **执行与回装**：`launcher.async_on(context.stream())`（:633）异步发射；输出 `wrap_cuda_slice`（:643）零拷贝包回 Tensor，形状 `[tokens*top_k, n]`——上层再做 top-k 加权求和得到最终 hidden。

## ⑤ 设计决策（Rust 惯用法权衡）

**Rust 写 GPU kernel**：cuTile 让 tile kernel 与宿主代码同语言同文件——掩码/偏移逻辑（:77-145 大量 broadcast+offset_tile）全程类型检查在编译期（const_shape! 编码形状进类型），对比 mmq_gguf.cuh 的宏+模板手工地狱是代际差。代价是引入 cutile 工具链依赖且仅 CUDA 后端。

**防御式校验密度全仓罕见**：inner 里 checked_mul/checked_i32 层层设防（:504-533 连 overflow 都不放过）——GPU kernel 越界写是灾难级 bug（不改崩溃改数据），宿主侧宁可啰嗦。对比 tensor.rs 只查 shape，这里把"整数溢出→launch 网格爆炸"整条事故链都堵了。

**MoeRouting 与 GEMM 分离**：路由计划可跨多个专家矩阵复用（w1/w2/w3 三次 GEMM 共享一次排序）——vLLM 实测这是 MoE 关键优化；API 用 &MoeRouting 借用而非每次内联计算，强迫调用方显式管理计划生命周期。

**compile_on/async_on 双模式 + warmup 接口**：JIT 编译耗时被显式建模，首帧前可 warmup（:472）——工程上把"首次卡顿"从运行时问题变成部署问题。

**dummy 指针统一签名**：route_weight_dummy（:332/:584）让 kernel 无权重路径与有权重路径同一份代码（MUL_ROUTED_WEIGHT 泛型分流），避免两套 launch 参数。

## ⑥ 新人提示

- **坑：BF16 only**。F16/F32 输入第一步就 bail（:493）；上游模型用 F32 的要先 to_dtype——且 route_weights 必须保持 F32（:535），混合精度是刻意的（缩放在 f32 域保精度）。
- **坑：topk_ids 必须 contiguous 且 [tokens, top_k] 二维**（:349/:375-377）——gate 输出 argmax 后若带 stride 会被拒。
- **无消费者≠废弃**。模型侧尚未接线，接线模板看 candle-nn/tests/cutile_moe.rs（图谱唯一测试入边）；对比老路线：quantized/mod.rs 的 indexed_gemv（CPU）与 candle-kernels/src/moe/（CUDA C++ 版）。
- 读懂 :46-61 的 grouped swizzle 是理解一切 Triton 风格 GEMM 的钥匙（pid 分组换 L2 命中），这段与 vLLM 的 fused_moe Triton kernel 逐行同构。
- MAX_EXPERTS=1023（:13）是 sorted 段的 i32 索引安全余量——千级专家（DeepSeek V3 的 256+1 之外再往上）需评估。
