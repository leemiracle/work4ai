# 03 · candle-core/src/quantized/mod.rs —— GGUF 量化的宿主与三后端分发

## ① 角色定位

quantized/mod.rs（1310 行）是 candle 量化体系的"客厅"：`QTensor`（:65-70）持有量化块数据，`QStorage`（:91-96）按 Cpu/Metal/Cuda 三后端分派，`QuantizedType` trait（:429-445）定义"可 dyn 装箱的量化类型"契约。它把 llama.cpp 的 GGML/GGUF 量化格式（Q4_0..Q8K 共 12 种块布局，定义在兄弟文件 k_quants.rs 的 `GgmlType` trait）接进 candle 的 Tensor 世界，并实现 `CustomOp1`（:1171）让量化矩阵乘走统一的算子路由。图谱 L04 层，tour 步 5 的枢纽节点：37 条出边辐射到 k_quants/repack/gguf_file/fast_mmq 等全部 15 个子模块，23 条入边来自 quantized_llama/quantized_glm4 等整个量化模型家族。

## ② 内部结构

文件五段：

1. **模块开关切面（:1-51）**：一支 cfg 军械库——avx（x86）、neon（aarch64）、simd128、repack_x86 按 target_arch 条件编译；cuda/metal 关 feature 时用 dummy 模块顶替（:26-38，`pub use super::dummy_cuda::*`）——与 device 层同款"API 面恒定"策略。
2. **QTensor/QStorage 双结构（:65-96）**：QTensor = QStorage + Shape + `repacked_qs: repack::PackedCache`（:69，惰性重排缓存）；QStorage 三变体中 **Cpu 臂是 `Box<dyn QuantizedType>`**（:92）——CPU 侧用动态分发容纳 12 种块类型，Metal/Cuda 臂则是各自后端的强类型 Storage。
3. **QuantizedType 契约（:429-445）**：注释点破设计——"A version of GgmlType without vec_dot so that it can be dyn boxed"。GgmlType 带 SIMD 泛型方法无法装箱，于是剥离出这个对象安全版；随后 `impl<T: GgmlType> QuantizedType for Vec<T>`（:447）一网打尽所有块类型（CPU 存储就是 `Vec<BlockQ4_0>` 等）。
4. **量化/反量化 API（:536-707）**：`quantize`（:547）要求 shape 整除 block_size 且 flatten 后处理；`dequantize`（:693）回 Tensor。imatrix 变体（:568/:605）支持带重要性矩阵的量化（llama.cpp `--imatrix` 血统）。
5. **执行路径（:903-1310）**：`gemv_fused_shared_lhs`（:903-904 注释明说 qkv/gate+up 解码期融合：一次 lhs 量化+一个并行区）、`indexed_gemv`（:1049 起 MoE 按专家 id 的 gemv）、`CustomOp1 for QTensor`（:1171 qmatmul 的 cpu_fwd）。

## ③ 外部连接（图谱查证）

出边 37 条：类 5 个（QTensor/QStorage/GgmlDType/QuantizedType/QMatMul）+ 函数 8 个（indexed_moe_forward/gemv_fused_shared_lhs/indexed_gemv/widen_bf16/narrow_bf16/cpu_fwd/forward/check_shape）+ 文件 15 个（avx/neon/simd128/repack/repack_x86/k_quants/gguf_file/ggml_file/imatrix_file/tokenizer/utils + cuda/metal/fast_mmq/fast_mmvq/dummy 双件）。入边 23 条，几乎全是 candle-transformers 的 quantized_* 模型——这文件是量化模型的唯一地基。注意 QTensor 所在 mod.rs 也被 backend.rs 入边反向指向（backend 是契约层），quantized 是消费者。

## ④ 数据流：GGUF 权重到 logits 的全程

1. **加载**：gguf_file.rs 解析容器（KV 元数据+张量目录）→ 每张量字节流交给 `QStorage::from_data`（:98）——Cpu 臂 `dtype.from_data` 直接 reinterpreted（`as_t_slice` :53-63 断言对齐后 `from_raw_parts`，零拷贝）；Metal 臂按 GgmlDType match 逐类型 `load_quantized`（:105-113）。
2. **建层**：candle-transformers 的 quantized_var_builder 把 QTensor 包进 QMatMul（:1288 的 forward 分派 QTensor/Tensor/TensorF16 三臂），替代普通 Linear。
3. **前向**：`xs.apply_op1_no_bwd(t.as_ref())`（:1290）→ CustomOp1 路由 → cpu_fwd（:1174）：校验 contiguous 与尾维=k，按输入 dtype 走 F32/F16/BF16 三路。F32 路先试 `repack::try_matmul_f32`（:1210，AVX-512/NEON 重排快路径），失败回落标量 `matmul_t`（:1221）；BF16 路"widen 一次到 f32 走重排，输出再 narrow 回 bf16"（widen_bf16/narrow_bf16 :1150-1177，分块 32K 并行转换）。
4. **GPU 路线**：cuda_fwd（:1274）/metal_fwd（:1262）转给 QCudaStorage/QMetalStorage——CUDA 落到 candle-kernels 的 mmq_gguf PTX，Metal 落到 quantized.metal。
5. **MoE 特化**：`indexed_moe_forward`（:762/:881）与 indexed_gemv——专家 id 张量驱动 `[n_experts, n_out, k]` 堆叠权重的按行 gemv（:1071 越界即 bail "expert index out of range"）。

## ⑤ 设计决策（Rust 惯用法权衡）

**对象安全 trait 的裁缝术**：GgmlType 的 `vec_dot` 带 SIMD 泛型/内联属性没法进 vtable，于是拆出无 vec_dot 的 QuantizedType 再 blanket impl——"泛型给编译期，dyn 给存储"的两层结构，是 Rust 生态处理"一族数值类型既要单态化又要装箱"的标准手法。

**repacked_qs 的惰性缓存**：PackedCache 挂在 QTensor 字段（:69，`#[allow(dead_code)]` 说明某些编译目标下确实没人读），首次 gemv 才把块重排成 SIMD 友好布局——量化权重加载快，首 token 稍慢换后续 token 快。

**Option 作为能力探测**：gemv_fused_shared_lhs/indexed_gemv 全返回 `Result<Option<Tensor>>`——None 表示"布局/dtype/设备不支持，请调用方回落通用路径"（:1057-1064 连续五六个 return Ok(None)）。比 panic 优雅，比 error 语义准：不支持不是错误。

**cfg(target_arch) 双实现并存**：:903-1010 的 gemv_fused 在 aarch64 与 x86_64 各写一个完整块，x86 侧还有 512-bit 门槛检查（:965-968 注释"downlevel tiers fall through"）——宁可重复代码也不做运行时抽象，性能路径不给泛型留余地。

## ⑥ 新人提示

- **坑：shape 校验在 new 就做**（check_shape :536-542），block_size 整除是硬约束——Q6K 的 QK_K=256，hidden=1000 的模型直接量化失败，不是静默截断。
- **坑：Cpu 臂 `Box<dyn QuantizedType>` 意味着 CPU 量化 matmul 全是动态分发**；性能敏感场景看 repack 路径是否命中（AVX-512 VNNI / NEON），x86 老 CPU 只有标量回退。
- **勘误**：图谱/旧文档若说"quantized.rs"单文件已过时——它是 quantized/ 目录（mod.rs+15 子模块）；"12 种块布局"以 k_quants.rs 的 GgmlDType 为准（F32/F16/BF16 未计）。
- 入口读法：:1-51（模块图）→ :65-96（双结构）→ :429-460（契约与 blanket impl）→ :1171-1290（CustomOp1 三前向）。
- 关联阅读：k_quants.rs（块布局）、repack.rs（SIMD 重排）、candle-transformers/src/quantized_var_builder.rs（GGUF→层的装配线）。
