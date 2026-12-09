# explain-07 · Triton 内核库与其它加速器后端（XPU/MPS/HPU）

> 覆盖清单：图谱层 11「Triton 内核库」5 件——`bitsandbytes/backends/triton/__init__.py`（0 字节）、`triton/ops.py`（304 行）、`triton/kernels_4bit.py`（583 行）、`triton/kernels_8bit_quant.py`（195 行）、`triton/kernels_optim.py`（1177 行）；图谱层 12「其它加速器后端」6 件——`bitsandbytes/backends/xpu/__init__.py`、`xpu/ops.py`（305 行）、`mps/__init__.py`、`mps/ops.py`（277 行）、`hpu/__init__.py`、`hpu/ops.py`（53 行）。全部行号锚经 `nl -ba` 逐行核实（commit a616886）。

## 1 角色定位

本篇覆盖的三个子系统在仓库里扮演三种截然不同的角色：

**Triton 内核库是"第二个 CUDA"**。`backends/triton/` 用 Triton 语言重写了 bitsandbytes 的核心算力面——4-bit 量化/反量化、8-bit blockwise 量化、32-bit 与 8-bit 优化器 step。注意一个结构性事实：`triton/__init__.py` 是 0 字节空文件，且 `triton/ops.py` 内部**一个 `@register_kernel` 都没有**（结构 grep 全文只有九个裸 `def`：`quantize_blockwise`:17、`dequantize_blockwise`:24、`dequantize_blockwise_inplace`:41、`quantize_4bit`:69、`dequantize_4bit`:103、`dequantize_4bit_inplace`:129、`gemv_4bit`:146、`optimizer_update_8bit_blockwise`:183、`optimizer_update_32bit`:262）。它是被 `xpu/ops.py` 当作库 import 进来再注册的（见第 3 节），自身不持有分发权。

**XPU/MPS/HPU 三后端是"非 CUDA 硬件的三个填坑策略样本"**。XPU（Intel）走"SYCL 原生库优先、Triton 补缝、纯 PyTorch 兜底"三级；MPS（Apple）走"HF Hub 外挂 kernel＋纯 PyTorch 兜底"；HPU（Habana/Gaudi）只做了一件事——把 NF4 反量化转交给 `torch.ops.hpu.dequantize_nf4`。三者共同点是 `__init__.py` 全部 0 字节（与 default/cpu/cuda 一致，模块存在性靠目录结构保证）。

从工程视角看，这三个目录回答的问题是：**当 CUDA 不可用时，一个数值库的算力面如何逐算子降级**。它不是抽象设计出来的，而是每种硬件生态的现实约束（Intel 有 SYCL 编译器与 libdevice bug、Apple 有 macOS 版本门槛、Habana 有自己的算子库与旧版 nibble 序）直接塑形的。

## 2 内部结构

### 2.1 triton/ops.py——薄包装层（304 行）

文件头两行是最值得看的设备探测代码（`triton/ops.py:13-14`）：先 `torch.accelerator.current_accelerator()` 拿当前加速器模块，失败则回退 `torch.cuda`。这使同一个包装层可被 XPU 侧复用（`with torch_accelerator_module.device(A.device)` 在 `quantize_4bit` 的内核调用处 `triton/ops.py:91-94`）。

`quantize_4bit`（`triton/ops.py:69-100`）展示了一层薄包装该做的事：

- dtype 门（`triton/ops.py:73-74`）只放行 bf16/fp16/fp32；
- 尾部补零对齐 blocksize（`triton/ops.py:78-83`），保证内核只处理满块；
- `blocks = -(n // -(blocksize * 2))`（`triton/ops.py:85`）是向上取整的惯用负除技巧，absmax 按**块对**分配两个槽位（`triton/ops.py:87`）；
- 压缩输出尺寸用 `n - n // 2` 而非 `(n+1)//2`，行内注释明说是避免大 n 整数溢出（`triton/ops.py:88-89`）；
- `quant_storage != torch.uint8` 时用 `squeeze().view(quant_storage).unsqueeze(1)` 重解释（`triton/ops.py:97-98`），与 functional 层的存储约定对齐。

`gemv_4bit`（`triton/ops.py:146`）在 Triton 后端就是"反量化 + `F.linear`"的组合拳——Triton 在这里不提供融合 GEMV。

### 2.2 kernels_4bit.py——位级手艺（583 行）

反量化的核心是两棵**位分支树**：`dequantize_fp4_tree`（`kernels_4bit.py:211`）与 `dequantize_nf4_tree`（`kernels_4bit.py:251`）。后者把 NF4 的 16 个码值硬编码成 `tl.static_assert` 风格的常量表；前者逐位判断符号/指数/尾码。两处都有镜像注释：`kernels_4bit.py:209` 明说 FP4 树是 `csrc/kernels.cu::dDequantizeFP4Tree` 的 Triton 复刻（避免从 CUDA 源加载），`kernels_4bit.py:249` 对 NF4 说同样的话（对应 `dDequantizeNF4`）。**这是 Python Triton 与 C++/CUDA 内核一一对应的罕见样本——同一数值语义在两套语言里成对维护**。

nibble 拆装在 `dequant_fp4_body_util`（`kernels_4bit.py:235`）：`higher = a & 0xF`、`lower = a >> 4`，再 `tl.interleave` 交织回顺序。实际执行体是 `dequantize_4bit_impl`（`kernels_4bit.py:456`），内含 `SPLIT_SIZE = 256`（`kernels_4bit.py:472`）；`_passing_code`（`kernels_4bit.py:481`）负责把 code 表传进内核。量化方向入口 `quantize_4bit_blockwise_kernel`（`kernels_4bit.py:525`）。

文件中还有一段被注释掉的 `grf_mode` autotune（`kernels_4bit.py:505-523`）——GRF 是 Intel GPU 的寄存器文件模式，这是 Triton 后端 Intel 血统的化石证据。

### 2.3 kernels_8bit_quant.py 与 kernels_optim.py

8-bit 侧（195 行）：`dequant_8bit_kernel`:28、`dequant_8bit_blockwise`:45、`quantize_blockwise_triton`:107；文件头 `kernels_8bit_quant.py:7-26` 同样是一排被注释的 autotune 配置（含 grf_mode）。

优化器侧（1177 行）是 Triton 后端最大的一块：

- 四个 Triton 内核：1-state 前置条件计算（`kernels_optim.py:93`）、2-state 前置条件（`kernels_optim.py:38`）、32-bit 更新内核两个（`kernels_optim.py:152` 与 `:236`）、8-bit 更新内核两个（`kernels_optim.py:877` 与 `:960`）；
- 纯 PyTorch 参照实现族：`_dequantize_blockwise_pytorch`:509、`_quantize_blockwise_pytorch`:544、`optimizer_update_8bit_blockwise_pytorch`:583；
- 两个分发函数：`optimizer_update_32bit_impl`（`kernels_optim.py:360` 起，签名带全套超参到 :379）与 `optimizer_update_8bit_blockwise_impl`（`kernels_optim.py:1099`）；
- 优化器名到内核的映射表 `name2optimizer_fn`（`kernels_optim.py:1087-1096`）：momentum/lars/rmsprop/adagrad/lion 走 1-state，adam/lamb/ademamix 走 2-state——与 default/cuda 两张平行表同构（三表并存见 explain-06）。

## 3 外部连接

**Triton 库与 XPU 后端的共生**是本篇最关键的依赖边。`xpu/ops.py:209-222` 的注册逻辑分三个阶梯：

1. `if not isinstance(lib, ErrorHandlerMockBNBNativeLibrary)`（`xpu/ops.py:210`）——SYCL 原生库加载成功时，先注册一批 SYCL ctypes 调用（如 `_dequantize_4bit_impl` 里按 dtype×quant_type 六路分发到 `lib.cdequantize_blockwise_bf16_fp4/nf4`、`fp16_fp4/nf4`、`fp32_*`，`xpu/ops.py:49-58` 起；行内注释要求 contiguous，`xpu/ops.py:38-39`）；
2. 同一分支内 `if triton_available:` 用 Triton **补量化缺口**（`xpu/ops.py:213` 的 TODO 明说"等 SYCL 量化内核就绪后移除"）：`quantize_blockwise`/`quantize_4bit`/`optimizer_update_8bit_blockwise`/`optimizer_update_32bit` 四个注册直接指向 `triton_ops`（`xpu/ops.py:217-222`）；
3. `elif triton_available:`（`xpu/ops.py:291`）——无原生库时全量注册 Triton 九件（`xpu/ops.py:295-303`）；`else:` 只剩纯 PyTorch（`xpu/ops.py:304-305` 打 warning 日志）。

**MPS 后端的外挂依赖**：`mps/ops.py` 模块 docstring（`mps/ops.py:1-9`）写明策略——macOS 26+ 惰性尝试 HF Hub 上的 `kernels-community/bitsandbytes-mps` version=1（`mps/ops.py:43-45`），老系统直接跳过。门槛变量在 import 期就算好：`_macos_major`（`mps/ops.py:30`）与预置失败标志 `_kernel_load_failed = _macos_major < 26`（`mps/ops.py:32-33`），`_get_kernel()`（`mps/ops.py:36-49`）保证只尝试一次 import、失败永久降级。

**HPU 后端**只注册一个算子：`dequantize_4bit`（`hpu/ops.py:19`），转交 `torch.ops.hpu.dequantize_nf4`（`hpu/ops.py:43-49`）。

**跨后端复用**：mps/ops.py 从 default 后端 import 三个工具（`mps/ops.py:19-23`：`_dequantize_4bit_compute`、`_get_4bit_quantize_bounds`、`_try_torch_compile`）；xpu 的 `gemm_4bit`（`xpu/ops.py:156`）与 mps 的 `gemm_4bit`（`mps/ops.py:241`）在慢路径都回落 `_gemm_4bit_default_impl`/纯 PyTorch。

## 4 数据流

以一条 **XPU 上 QLoRA 推理前向**为例：

1. `Linear4bit.forward` → `matmul_4bit`（CPU/XPU 特判走 dequant+F.linear 的是 autograd 层；XPU 注册路径）→ `torch.ops.bitsandbytes.gemm_4bit` 命中 `xpu/ops.py:156`；
2. `M = A.numel() // K == 1`（decode 场景）且 `K % blocksize == 0`（`xpu/ops.py:172-173`）：若权重带 `compress_statistics` 的嵌套 absmax（QLoRA 默认开），先 `dequantize_blockwise.default(absmax_8bit, absmax, absmax_code, 256, float32) + absmax_offset` 还原真 absmax（`xpu/ops.py:174-180`），再调 `gemv_4bit.default`（`xpu/ops.py:183`）——而 gemv_4bit 的 XPU 注册正是 Triton 的"反量化+`F.linear`"实现；
3. `K % blocksize != 0` 时 `UserWarning` 后落 `_gemm_4bit_default_impl`（`xpu/ops.py:189-195`），即 default 后端的整权重反量化路径。

**XPU 上的 8-bit 优化器 step**：`optimizer_update_8bit_blockwise_impl`（`kernels_optim.py:1099`）先拒绝 `skip_zeros`（`kernels_optim.py:1120-1121`，`NotImplementedError("skip_zeros is not supported on XPU yet")`）；ademamix 则校验堆叠态形状 `(2, ...)`（`kernels_optim.py:1123-1132`——state1 与 absmax1 都必须两行堆叠）；`BLOCK_SIZE = 256`、每线程一块（`kernels_optim.py:1134-1135`），经 `name2optimizer_fn`/`name2optimizer_id` 双表取内核与整数 id（`kernels_optim.py:1137-1138`）。内核内部完成"反量化 state → fp32 数学 → 再量化回 8-bit"的闭环，并当场重写 absmax（如 `kernels_optim.py:1071-1084` 对 m1/m2/nu 三段 state 的重编码落盘）。

**MPS 上的 4-bit 反量化**：`dequantize_4bit`（`mps/ops.py:167`）→ `_dequantize_4bit_impl`：blocksize ∈ (64,128,256,512) 且 Hub kernel 可用则走 `k.dequantize_4bit`（`mps/ops.py:157-160`），否则回落 default 后端的 `_dequantize_4bit_compute`（`mps/ops.py:162-164`）。`gemm_4bit` 的 M==1 快路门是 (64,128,256) 三档（`mps/ops.py:267-273`），嵌套 absmax 未融合、先反量化（`mps/ops.py:258-264`）。

**HPU 上**：非 NF4 直接 `ValueError`（`hpu/ops.py:28-29`）；storage 只认 uint8/bfloat16（`hpu/ops.py:30-31`）；若 Gaudi 软件栈版本 < 1.22，先做 nibble 换序 `_reverse_4bit_compress_format`（`hpu/ops.py:12-16` 实现，`:39-40` 门控）——旧版 IPEX 的 4-bit 压缩格式高低半字节相反，这是为向后兼容保留的格式适配层。

## 5 设计决策

**决策一：Triton 库不持有注册权**。`triton/ops.py` 无任何 `register_kernel`，注册全部发生在消费方（xpu）。好处是 Triton 实现可以被多个后端以不同组合方式引用，坏处是"哪些算子实际走 Triton"必须去 xpu/ops.py 里数——本篇第 3 节的三级阶梯就是答案。

**决策二：注释里留实验阶梯**。两处"性能进化史"以注释形式钉在源码里：`triton/ops.py:176-180` 记录了从 pytorch 60ms → torch.compile → triton_quant 2.8ms → compile 2.3ms → 自写 impl ~0.95ms 的全过程，生效行在 `:180`；`kernels_optim.py:1173-1176` 四行被注释的赋值（pytorch / compile(pytorch) / triton_quant / compile(triton_quant)）之后，`:1177` 是一行**自赋值** `optimizer_update_8bit_blockwise_impl = optimizer_update_8bit_blockwise_impl`——它是实验切换开关的"当前档位"占位，让切换只需增删注释。这类代码是理解作者性能取舍的第一手材料。

**决策三：绕开 libdevice.pow**。`kernels_optim.py:1053-1058`（ademamix 2-state 内核内）与 `:1140-1143`（impl 层）记录了 torch=2.7 XPU 上 `libdevice.pow` 出错的兼容方案：偏差校正在宿主端预计算 `beta1**step`/`beta2**step` 再作为标量传进内核（`:1142-1143` 与 `:1156-1157`），内核里直接用（`:1057-1058`）。**数值库的"无聊兼容代码"往往就是平台 bug 的档案馆**。

**决策四：MPS 的版本门槛用 import 期常量固化**。`_kernel_load_failed = _macos_major < 26`（`mps/ops.py:32-33`）意味着老 macOS 上连一次失败的 import 都不会发生；配合 `_try_torch_compile(dynamic=True)`（`mps/ops.py:52`）和"用二分搜索替代 bucketize（torch ≤ 2.12 上 bucketize 性能差）"的注释（`mps/ops.py:56-58`），MPS 后端整体是"能用什么就用什么"的务实主义。`_QUANT_MAP = {"fp4": 1, "nf4": 2}`（`mps/ops.py:26`）把字符串枚举压成整数给 Hub kernel。

**决策五：HPU 的最小主义**。53 行文件只做 NF4 反量化一个算子，其余算子自然回落 default 后端纯 PyTorch——Habana 生态自有 `torch.ops.hpu` 算子库时才值得接，否则不硬写。

## 6 新人提示

1. **别在 triton/ops.py 里找注册表**——它是库不是后端；想知道 XPU 上哪个算子走 Triton，看 `xpu/ops.py:217-222` 与 `:295-303` 两段。
2. **改 Triton 内核前先跑双实现对照**：`kernels_optim.py` 里 pytorch 参照实现（:509/:544/:583）就是现成的正确性基线；`kernels_4bit.py:209`/`:249` 指明的 csrc 镜像（`dDequantizeFP4Tree`/`dDequantizeNF4`）是另一条对照线。
3. **XPU 三级注册是有优先级的运行时决策**，不是构建期开关：装了原生库的机器与只装 Triton 的机器，走的 `gemv_4bit` 实现不同；调试时先看日志行（"Register sycl..."`xpu/ops.py:211` / "Register triton..."`:292` / pytorch warning `:305`）确认自己在哪一级。
4. **`skip_zeros=True` 在 XPU 上是硬错误**（`kernels_optim.py:1120-1121`），训练脚本若依赖该语义（稀疏梯度跳零）在 Intel 卡上会直接抛异常，不是静默降级。
5. **ademamix 的堆叠态是 XPU 特有约定**：`kernels_optim.py:1123-1132` 要求 `(2, ...)` 形状，与 GPU 侧双 tensor 布局不同——跨平台搬训练 checkpoint 时这是隐性坑。
6. **MPS 上 blocksize 白名单比别处严**：dequantize 认 (64,128,256,512)（`mps/ops.py:157`），gemv 只认 (64,128,256)（`mps/ops.py:267`）；blocksize=512 的权重在 Mac 上能反量化但走不了 GEMV 快路。
7. **grf_mode 注释块**（`kernels_4bit.py:505-523`、`kernels_8bit_quant.py:7-26`）说明作者试过 Intel 寄存器文件调优但未启用；想在 Intel 上压榨性能可从复活这些 autotune 配置入手。
8. **`xpu/ops.py:19-20` 的 torch>=2.9 门**：`torch._int_mm` 的 XPU 支持从 2.9 才有，此前 int8 线性代数回落 ctypes/其它路径——排障时先核 torch 版本再看这段条件注册是否生效。
