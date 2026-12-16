# 09 · candle-flash-attn-v3/src/lib.rs —— Hopper 手写注意力核的 Rust 封装（938 行）

## ① 角色定位

FlashAttention-3（FA3）的 candle 绑定层：Rust 侧只做形状/stride/dtype 校验与指针装配，真正的注意力计算在 hkernel/flash_api.cu——Dao-AILab FA3 Hopper 版（手写 TMA 张量内存搬运 + WGMMA 异步矩阵乘 + warp specialization）的移植，build.rs:140 `.with_cutlass(CUTLASS_COMMIT)` 自动从 GitHub 拉取 cutlass 3.5/3.6 编译。文件头（:2-5）注明血统：Michael Feil 的 flash-attn-rust，2025 年由 Eric Buehler（candle 维护者）适配进仓。与 sm80 代的 candle-flash-attn（宏模板自动展开 53 个 .cu）构成图谱 L11/L12 两层——**API 断代**是本 crate 最重要的知识点（ONBOARDING 勘误第 7 条）：sm80 版 11 个 pub fn，v3 版只有 8 个，paged 与 softcap 两族在 v3 缺位。

## ② 内部结构

文件四段，严格对称的"普通/varlen"双轨：

1. **FlashAttn 结构（:21-27）**：五个参数字段——softmax_scale、alibi_slopes、window_size_left/right、use_gqa_packing。cuda_fwd_t 泛型函数（:29-241）是装配主体：取 q/k/v 的 CudaSlice、slice 掉 layout 偏移（:52-55）、逐维核对 stride 与 rank、按 head_size 分派 kernel 变体、把所有指针与 stride 打包成 extern "C" 调用（:194-200 起的 run_mha_v3 参数串，注释里保留 tile_count_semaphore 等原始形参名）。
2. **CustomOp3 impl（:243-291）**：name 是 "flash-attn-v3"；cpu_fwd 直接 bail（:257 "no cpu support"）；cuda_fwd 按 dtype 分派 f16/bf16 两泛型（:270-273），其余 dtype 报错——这是 candle CustomOp 的标准形态（对照 quantized/mod.rs 的 QTensor 也是这套三前向）。
3. **四个定长入口（:291-441）**：flash_attn（:291 causal 经 window_size_right=Some(0) 表达 :297）、flash_attn_windowed（:333）、flash_attn_alibi（:367）、flash_attn_alibi_windowed（:411）——全部是"构造 FlashAttn 结构 → q.apply_op3(k, v, op)"两行模式。
4. **FlashAttnVarLen 双轨（:443-938）**：结构、cuda_fwd_t（:584-687 的参数串多出 cu_seqlens_q/k_ptr :646-647）、CustomOp3（:688）、四个 varlen 入口（:744/:802/:852/:912）。

## ③ 外部连接（图谱查证）

出边 11 条：FlashAttn/FlashAttnVarLen 两类、flash_attn/flash_attn_windowed/flash_attn_varlen_alibi 等函数节点、以及 src/ffi.rs。入边 3 条：tests/flash_attn_tests.rs、build.rs、README.md——**没有任何 candle-transformers 模型入边**，即 v3 尚未成为默认注意力路径（模型侧 flash_attn 调用仍指向 sm80 版）；使用者在自己的项目中按 feature 引入。ffi.rs（:14 起 extern "C" run_mha_v3）是 Rust 与 hkernel/flash_api.cu 的唯一接缝；hkernel 目录在图谱里以 candle-flash-attn-v3/hkernel/flash_api.cu 节点存在（tour 步 13 列出）。

## ④ 数据流：一次 FA3 前向的全程

1. **入口选择**：模型注意力层拿到 q/k/v `(b, s, h, d)`，调 flash_attn(q,k,v,scale,causal,gqa_packing)（:291）。causal 不是独立 kernel：`window_size_right=Some(0)` + `left=None`（:296-297）语义化表达下三角掩码——FA 系通用做法。
2. **apply_op3 路由**：Tensor::apply_op3 走 custom_op.rs 的分派——设备是 Cuda → cuda_fwd（:260）；CPU 直接从 cpu_fwd 报错。无反传：CustomOp3 未实现 bwd，此路径不可训练。
3. **装配（cuda_fwd_t）**：F16/BF16 单选泛型实例化；q_l.stride() 逐维拷出（:57-60），Layout 的 start_offset 用 slice 消掉（:52-54）；alibi 缺省时传空指针；round_multiple（:18）把 head_size 对齐到 kernel 支持粒度。
4. **进入 C++**：run_mha_v3（ffi.rs:14）收到 ~40 个裸参数——TMA 需要显式 stride 描述而非张量对象，这是 FA3 与 FA1/2 封装复杂度差异的根源。hkernel 侧完成 softmax(QK^T·scale)V 的在线重算（never materialize attention matrix）。
5. **回装**：输出写进预分配 dst，softmax_lse（log-sum-exp，可用作 KV 递增合并）一并返回；Rust 侧 wrap 成 CudaStorage 返回 `(b, s_q, h_q, d)`。

## ⑤ 设计决策（Rust 惯用法权衡）

**窗口语义取代 causal 布尔**：FA2 Rust 绑定（sm80 版）同样用 window_size 表达，但 v3 干脆不给 causal 参数独立入口（:291 签名里有 causal :296，内部立即翻译成窗口）——掩码族折叠进一个连续统，减少 kernel 变体数，代价是调用方要理解"右侧 0=因果"的编码。

**extern "C" 大平铺 vs 结构体打包**：40+ 参数逐个传（:194-241）不定义 FFI struct——C 结构体布局跨编译器有坑，平铺 u32/pointer 最稳；可读性损失用注释形参名弥补（:200 `/* tile_count_semaphore_ptr */`）。CUDA FFI 的保守正统派。

**GQA packing 做成运行时开关**：use_gqa_packing（:26）而非自动检测——"head sizes are compatible" 时专用打包 kernel 更快（doc :344-346），但兼容性判断交给调用方，库不做惊喜优化。

**varlen 双轨复制而非泛型抽象**：FlashAttn 与 FlashAttnVarLen 两套结构+两套 fwd+两套入口，约 400 行近似重复——cu_seqlens 的存在改变了参数与校验逻辑，抽象成泛型反而引入 Option 地狱；复制是 FFI 边界的合理选择。

**8 个 pub fn 的克制**：对照 sm80 版 11 个（含 flash_attn_alibi_windowed_softcap :428 与 varlen_paged_windowed :991），v3 砍掉 softcap（Gemma-2 系需要）与 paged KV——upstream FA3 未提供或未移植，"断代"是诚实的不完全移植而非刻意裁剪，依赖者升级前必须核对这两个缺口。

## ⑥ 新人提示

- **坑：CPU/其他 dtype 直接 bail**。cpu_fwd（:248，bail 行 :257）与非 f16/bf16（:273）都报错——想在 Mac 或 CPU 上跑同代码请准备 sdpa 回退路径（candle-nn/ops.rs 的 sdpa 或 Metal 的 flash_attn_ext_f16 kernel）。
- **坑：paged/softcap 缺位**。从 sm80 版迁移：paged KV（vLLM 式分页）与 softcap（Gemma-2）在 v3 无对应入口，模型代码要条件编译双实现。
- **坑：head_dim 支持面**。FA3 kernel 只支持特定 head_size 档位（cuda_fwd_t 内按尺寸分派），非 64/128 档会落到不支持错误——先查 hkernel/flash_api.cu 的模板实例化列表。
- 编译期成本注意：build.rs 会下载 cutlass（:140），无网环境/离线 CI 需缓存；sm90 专属（H100/H200），Ada 及以下请用 sm80 版。
- 入口读法：:243-291（CustomOp3 标准形态）→ :291-330（入口两行模式）→ 对照 candle-flash-attn/src/lib.rs 的 11 入口看断代差异。测试参照 tests/flash_attn_tests.rs。
