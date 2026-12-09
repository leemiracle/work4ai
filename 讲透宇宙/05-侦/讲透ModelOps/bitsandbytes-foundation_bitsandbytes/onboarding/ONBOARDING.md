# bitsandbytes 新人 ONBOARDING

> 依据：本仓 commit a616886 快照源码（`bitsandbytes/__init__.py:78` 版本 0.50.3.dev0）。图谱 487 节点 / 682 边 / 15 层 / 16 步 tour（`$REPO/.understand-anything/knowledge-graph.json`），入图 82 个 file 级节点。所有行号锚以 `nl -ba` 真实行号为准，写作时逐条回源码核实。

## 1. 这是什么项目

一句话：**bitsandbytes 是 PyTorch 的 k-bit 量化库**——用 8-bit 优化器、LLM.int8() 与 QLoRA 4-bit 三件套把大模型的显存占用砍掉一半以上（`README.md:11`）。三大特性（`README.md:13-15`）：

- **8-bit optimizers**：优化器状态分块量化（block-wise quantization），以极小内存代价维持 32-bit 精度性能（`README.md:13`）；
- **LLM.int8()**：向量级量化 + 离群值（outlier）分离到 16-bit 矩阵乘，实现无损 8-bit 推理（`README.md:14`）；
- **QLoRA / 4-bit**：模型量化到 4-bit 再插入可训练 LoRA 低秩权重，实现量化模型上的微调（`README.md:15`）。

用户入口在 `bitsandbytes.nn.Linear8bitLt` / `bitsandbytes.nn.Linear4bit` 与 `bitsandbytes.optim`（`README.md:17`）。系统要求 Python 3.10+（`README.md:22`）、PyTorch 2.4+（`README.md:23`）。包元数据：`pyproject.toml:6` name=bitsandbytes、`:8` 描述、`:14` requires-python >=3.10、`:16` MIT、`:52` homepage 已指向 bitsandbytes-foundation 组织。许可 MIT（`README.md:206-207`）。三篇可引论文：QLoRA（`README.md:212`，arXiv 2305.14314）、LLM.int8()（`README.md:223`，2208.07339）、8-bit Optimizers（`README.md:234`，ICLR 2022）。

成熟度：`tests/` 14 个测试文件与 `.github/workflows/` 9 个 CI workflow **均未入图**（被 `.understandignore` 裁掉），但存在于磁盘——这是有完整测试与 CI 的成熟项目。仓根另有 `CLAUDE.md`（64 行，上游给 AI 协作者的指南，`CLAUDE.md:1` 强制 git worktree、`:15` 先查已有 PR）与 `agents/` 目录 15 个 md（architecture_guide / api_surface / testing_guide 等），它们是**被分析对象**，可能滞后于源码，本文不以之为事实来源。

## 2. 五分钟架构

按一次 `Linear4bit` 前向从 import 到 CUDA 内核走一遍全链：

1. **import 期装配**：`bitsandbytes/__init__.py:12` 先导入 `_ops`（算子 schema）与 `utils`；`:13` 导入 autograd 函数；`:18-21` 无条件导入 cpu/default 两个后端 ops ＋ `nn.modules` ＋ `optim.adam`；`:36/:39/:42/:49` 按设备可用性懒导入 cuda/xpu/mps/hpu 后端；`:58-60` 用 `entry_points(group="bitsandbytes.backends")` 装载第三方后端包，`:70` 执行 `_import_backends()`。
2. **算子 schema 注册**：`bitsandbytes/_ops.py` 顶部 `:6-7` 把 `register_fake`/`register_kernel` 绑定为 `torch.library` 同名函数，随后 19 个 `torch.library.define(`（`:10`…`:452`，含 4 个 `.out` 变体，唯一算子名 15 个）定义 `bitsandbytes::` 命名空间算子，每个配一个 meta 假实现；全文件唯一的默认真内核是 `int8_vectorwise_dequant`（`bitsandbytes/_ops.py:118` 装饰器行，`:121` 实现）。
3. **后端注册内核**：如 CUDA 后端 `bitsandbytes/backends/cuda/ops.py:16` `_setup_ctypes` 起对 27 个 `c*` C 符号批量设置 ctypes 签名（`:24-66` 七组列表推导：9+3+3+1+1+1+9），再以 16 处 `register_kernel` 挂到算子上。
4. **原生库装载**：`bitsandbytes/cextension.py:348` `get_native_library()` 在 `:369` `ct.cdll.LoadLibrary` 加载 `libbitsandbytes_cpu/cuda*/xpu*` 动态库；`:83` `BNBNativeLibrary` 包装句柄，`:91` `__getattr__` 惰性取符号。装载失败时 `:392-405` 用 `ErrorHandlerMockBNBNativeLibrary`（类定义 `:171`）兜底——CPU/XPU 允许无原生库继续跑（`:395-396`），CUDA 不允许（`:358-359` 直接 RuntimeError）。
5. **用户层**：`bitsandbytes/nn/modules.py:504` `Linear4bit` 构造时把权重换成 `Params4bit`（`:560-567`，类定义 `:213`）；调用 `.to(device)` 触发 `:424-428` → `:381` `_quantize` → `bitsandbytes/functional.py:884` `quantize_4bit`（内部 `:929` 调 `torch.ops.bitsandbytes.quantize_4bit.default`）。
6. **前向**：`bitsandbytes/nn/modules.py:609` `forward` → `:637` `bnb.matmul_4bit` → `bitsandbytes/autograd/_functions.py:407` `matmul_4bit` → `:300` `MatMul4Bit.forward` → `:324` `torch.ops.bitsandbytes.gemm_4bit.default`，或小 batch 走 `bitsandbytes/functional.py:1300` `gemv_4bit`。
7. **C ABI**：CUDA 后端 `bitsandbytes/backends/cuda/ops.py:846` `_gemm_4bit_kernel_impl` 在 `:871-876` 按输出 dtype 选 `lib.cgemm_4bit_bf16/fp16/fp32`，`:884-899` 传 `data_ptr()` 直调 `csrc/pythonInterface.cpp` 的 `extern "C"` 块（`:343` 起）。
8. **内核**：`csrc/gemm_4bit.cu:46` 模板函数 `gemm_4bit` 按设备属性分发——fp32 或 M<=3 恒走 SIMT（`:64-70`），否则经 `:78-102` 的六组谓词（hbm_arch / highbw_gddr / undersubscribed / wide_n_simt / tall_k_simt / MMA 对齐）决定 sm80（`:108` m16n8k16）/ sm75（`:120` m16n8k8）/ SIMT（`:131`）。设备属性用 `static GpuProps cache[16]`（`:19`）按设备号缓存。
9. **优化器线**（并行支线）：`bitsandbytes/optim/optimizer.py:117` `Optimizer8bit` → `bitsandbytes/functional.py:1169` `optimizer_update_8bit_blockwise` → CUDA 走 `bitsandbytes/backends/cuda/ops.py:1118`（ctypes 查 `str2optimizer8bit` 表），XPU/CPU 走 `bitsandbytes/backends/triton/kernels_optim.py:1099`（Triton）。
10. **诊断线**：`bitsandbytes/__main__.py:1-4` → `bitsandbytes/diagnostics/main.py:70` `main`（`:27` `sanity_check` 建 `bnb.optim.Adam` 跑一步 `:37`、`:39` 断言参数已变）。

```mermaid
flowchart TD
    A["bitsandbytes/__init__.py<br/>设备探测+后端装配"] --> B["_ops.py<br/>19 个 torch.library schema<br/>+meta 假内核"]
    A --> C["cextension.py<br/>ctypes 装载原生库"]
    B --> D["backends/* 矩阵<br/>default/cpu/cuda/triton/<br/>xpu/mps/hpu 各自 register_kernel"]
    C --> D
    D --> E["nn/modules.py + autograd/_functions.py<br/>Linear4bit/Linear8bitLt/Params4bit"]
    E --> F["functional.py<br/>quantize/dequantize/gemv/igemm 包装"]
    F --> G["pythonInterface.cpp<br/>extern C 63 处显式定义+37 宏生成"]
    G --> H["ops.cu/kernels.cu/gemm_4bit*.cu<br/>CUDA/HIP 内核"]
    G --> I["cpu_ops.cpp AVX512/NEON<br/>xpu_kernels.cpp SYCL"]
    D --> J["triton kernels_*.py<br/>XPU/CPU 的 Triton 路线"]
```

## 3. 目录地图

图谱 15 层归并成四组（层名以 `onboard-input.json` 的 `layers[].name` 为准）：

**根与构建（图谱层 1「项目总览与构建打包」，10 文件）**：README / CLAUDE.md / COMPILE_H100_L40.md / check_bnb_install.py 四个文档脚本，加 pyproject.toml（`pyproject.toml:1-3` build-system）、setup.py（`:20` ExtBuildPy 钩 CMake）、CMakeLists.txt（`:69` COMPUTE_BACKEND 默认 cpu）三个构建件与三个点文件。

**Python 库（层 2-7，29 文件）**：层 2「包入口与算子注册装载」（`__init__.py`/`_ops.py`/`cextension.py`/`cuda_specs.py`/`consts.py` 等 7 件）负责 import 期装配；层 3「量化核心函数库」（`functional.py` 1810 行 + `utils.py` 208 行）；层 4「autograd 自定义梯度」（`autograd/_functions.py` 491 行四个 `torch.autograd.Function`）；层 5「运行环境诊断」（`diagnostics/` 4 件）；层 6「nn 量化模块层」（`nn/` 3 件，`modules.py` 1220 行）；层 7「8-bit 优化器家族」（`optim/` 11 件）。

**后端矩阵（层 8-12，19 文件）**：层 8「后端协议与默认实现」（`backends/utils.py` + `default/`，纯 PyTorch 兜底 13 处注册）；层 9「CPU 后端」（7 处注册）；层 10「CUDA 后端」（16 处注册，`cuda/ops.py` 1212 行）；层 11「Triton 内核库」（`triton/` 5 件，`kernels_optim.py` 1177 行）；层 12「其它加速器后端」（xpu/mps/hpu 6 件）。

**原生层（层 13-15，24 文件）**：层 13「C++/CUDA 公共层与启动器」（`pythonInterface.cpp` 841 行 + `ops.cu/cuh` + `kernels.cu` 1863 行 + compat 四件）；层 14「4-bit GEMM 内核家族」（`gemm_4bit.cu` 分发器 + sm80/sm75/simt/mma 四实现线 9 件）；层 15「CPU/XPU 原生内核」（`cpu_ops.cpp` 962 行 AVX512/NEON + `xpu_kernels.cpp` 282 行 SYCL）。

未入图但存在于磁盘：`tests/` 14 项、`docs/source/`、`examples/`、`benchmarking/`、`agents/`、`.github/workflows/` 9 个、CHANGELOG 等社区文件（详见 `$REPO/.understand-anything/.understandignore`）。

## 4. 核心子系统深读

### 4.1 算子注册协议与后端装载

`bitsandbytes/_ops.py` 是全仓的调度中枢：19 个 `torch.library.define` 定义 schema（如 `:108` `int8_vectorwise_dequant`、`:452-455` `optimizer_update_8bit_blockwise` 带 `(a0!)` 可变参数注记），每个配 `register_fake` meta 假实现做 shape/dtype 断言——这让无 GPU 环境也能走 `torch.compile`/export 的 shape 推断。默认层只有 `bitsandbytes/_ops.py:118-121` 一个真内核（PyTorch 原生乘法反量化），其余全靠后端注册。

原生库装载在 `bitsandbytes/cextension.py`：`:22` `get_cuda_bnb_library_path` 按「精确匹配 → 同 major 最高 ≤ → 同 major 最低 >」三优先级选打包的 `libbitsandbytes_cudaXXX.so`（`:26-30` docstring）；`:139` `_find_cuda_libs` glob 盘点；`:152` `get_available_cuda_binary_versions`；`:334` `get_xpu_bnb_library_path` 按 torch.version.xpu 前 4 位配版本化 XPU 库。`:380` 是**模块级** `ROCM_GPU_ARCH = get_rocm_gpu_arch()`——import 即执行 `rocminfo` 子进程探测（`bitsandbytes/cuda_specs.py:82` 定义，`cuda_specs.py:95` subprocess.run）。`:382-390` 定 `BNB_BACKEND` 四选一（ROCm/CUDA/XPU/CPU），`:392-405` 装载失败时 CPU/XPU 换 mock、其它记 error 日志后同样 mock。`bitsandbytes/cuda_specs.py:13` `CUDASpecs`（frozen dataclass，`:19` `has_imma` 属性判 ≥7.5）、`:55` `get_cuda_specs`。

### 4.2 量化核心函数库

`bitsandbytes/functional.py`（1810 行）四类资产：

- **上下文单例**：`GlobalPageManager :25`（paged optimizer 的统一内存页管理）、`CUBLAS_Context :49`（cuBLAS 句柄，`:65` `get_context` 用 `lib.get_context()`（`:69`）取 C 侧 `Context*`）、`QuantState :420`（量化状态容器：absmax/code/blocksize/nested 等，`:494` `from_dict`/`:545` `as_dict` 支持序列化）。
- **码表**：`create_linear_map :150`（线性）、`create_normal_map :169`（NF4 正态分位）、`create_fp8_map :227`（FP8 指数位可配）、`create_dynamic_map :296`（动态指数，8-bit 优化器用，`bitsandbytes/optim/optimizer.py:158-159` 以 dynamic/udynamic 两份填 `name2qmap`）。
- **分块量化**：`quantize_blockwise :613` / `dequantize_blockwise :689`；4-bit 系列 `get_4bit_type :772`（产码表张量）、`quantize_fp4 :862` / `quantize_nf4 :873`（薄包装）、`quantize_4bit :884`（主入口，`:920-921` 校验 blocksize ∈ {32..4096}）、`dequantize_fp4 :972` / `dequantize_nf4 :982` / `dequantize_4bit :992`。
- **矩阵乘与 int8**：`check_matmul :1216`、`gemv_4bit :1300`（`:1316/:1327` 分别走 `.out` 与 `.default` 两个重载）、`igemm :1338`（已 `@deprecated`，`:1337`；`:1422` ctypes 直调 `lib.cigemm`）、`batched_igemm :1440`（`:1515` 调 `lib.cbatched_igemm`）、`int8_linear_matmul :1536`、`int8_mm_dequant :1562`、`int8_double_quant :1590`（LLM.int8() 的双重量化）、`int8_vectorwise_dequant :1641` / `int8_vectorwise_quant :1655`。`:1798` `has_avx512bf16` 经 `:1804` `lib.has_avx512bf16_cpu()` 探测。另有 CPU 打包辅助 `_convert_weight_packed_for_cpu :1676` 与逆 `:1730`。

`bitsandbytes/utils.py`：`OutlierTracer :44`（LLM.int8() 离群值追踪，`outlier_hook :11` 挂 hook）、`find_outlier_dims :86`（z-score 找离群维度）、`replace_linear :121`（递归替换模型里的 nn.Linear）。`bitsandbytes/backends/utils.py`：`_get_4bit_code :69`（按 (quant_type, device) 缓存码表）、`get_gaudi_sw_version :78`（读 habana-torch-plugin 元数据，`:94` 模块级 `GAUDI_SW_VER` 又是 import 期副作用）、`:15-:63` 内嵌 NF4/FP4 的 16 值 LUT 张量。

### 4.3 autograd 与 nn 层

`bitsandbytes/autograd/_functions.py` 四个 autograd Function：`MatMul8bitLt :101`（forward `:103`/backward `:202`，int8 主力）、`MatMul8bitFp :245`（CPU/XPU 训练态的 fp 替身，`matmul :389` 的 `:401-403` 按设备分流）、`MatMul4Bit :300`（forward `:304` 空 tensor 早退 `:307-316`、`:324` 走 `gemm_4bit` 算子）、`MatmulLtState :58`（阈值/离群值池状态，`GlobalOutlierPooler :25` 跨层共享）。`matmul_4bit :407` 是统一入口（`:422` CPU 打包格式分流）。

`bitsandbytes/nn/modules.py`：`StableEmbedding :28`（非量化，为嵌入层训练稳定性设计）、`Embedding :134`、`Params4bit :213`（量化时机=`.to(device)`：`:424-428` 未量化且目标非 meta 则 `:381` `_quantize`；`:217` 默认 `requires_grad=False`；`:446` `__torch_function__` 保 chunk/split 后仍是 Params4bit；`:271-:310` 六个 `@property` 代理 QuantState 属性供 FSDP 遍历，注释 `:261-265` 说明用 property 而非 `__getattr__` 是为避免 torch.compile graph break）；`fix_4bit_weight_quant_state_from_module :487`（FSDP 转换丢 quant_state 后从 module 恢复，`:496-497` 注释）；`Linear4bit :504`（docstring `:510-511` 讲「先 load fp16 权重再 `.to(cuda)` 量化」用法，`:533` 注释 "Quantization happens here"；forward `:609` `:610` 先修 quant_state，`:613-620` CPU AVX512BF16 推理惰性转打包布局，`:637` 收口到 `bnb.matmul_4bit`）；`LinearFP4 :640` / `LinearNF4 :676`（只是预设 quant_type 的子类）；`Int8Params :719`；`maybe_rearrange_weight :812`（state_dict 加载钩子）；`Embedding8bit :833` / `Embedding4bit :880` / `EmbeddingFP4 :980` / `EmbeddingNF4 :999`；`Linear8bitLt :1018`（LLM.int8() 层）；`OutlierAwareLinear :1197`（按 `OutlierTracer` 冻结离群列）。`nn/__init__.py:5-19` 再导出 13 个名字。`nn/parametrize.py`：`Bnb4bitParametrization :11`（forward `:29` 在访问时反量化）、`replace_parameter_4bit :62`、`_register_parametrization_hooks :143`、`_parametrized_state_dict_post_hook :170`——torch.parametrize 路径，让「存量化权重、用时反量化」对 checkpoint 透明。

### 4.4 优化器

`bitsandbytes/optim/optimizer.py`：`MockArgs :20`、`GlobalOptimManager :26`（单例 `:44`，`register_parameters :50` + `override_config :60` 支持按参数 id 覆盖 lr/weight_decay 等——8-bit 优化器里对 embedding 等敏感层单独放宽的官方通道）；`Optimizer8bit :117`（`:134` name2qmap、`:136` GlobalPageManager、`:154-155` 8-bit 时填码表；`step :306` 的 `:318-321` 首步 check_overrides+to_gpu，`:331` 惰性 init_state、`:334` update_step、`:336-339` paged 末尾同步）；`Optimizer2State :403`（adam/lamb/ademamix 双状态）、`Optimizer1State :593`（momentum/rmsprop/lion/adagrad/sgd 单状态）。九个家族文件同构：`adam.py:9` `Adam(Optimizer2State)` / `:62` `Adam8bit` / `:126` `Adam32bit(Optimizer2State)` / `:179` `PagedAdam`；`ademamix.py:107` `AdEMAMix` / `:270` `AdEMAMix8bit` / `:355` `AdEMAMix32bit`（所有 `*32bit` 类都直接继承 Optimizer1State/Optimizer2State，非特例）。`optim/__init__.py:6-22` 再导出 41 个名字（`:20` `GlobalOptimManager` 混在优化器类之间）。

**内核注册名 ≠ 类名**：`adamw.py` 六个类的 super 首参全是 `"adam"`（`bitsandbytes/optim/adamw.py:49/:113/:166/:216/:277/:327`）——AdamW 与 Adam 共用同一内核注册名，decoupled weight decay 只是构造参数差异；`sgd.py` 三处传 `"momentum"`（`bitsandbytes/optim/sgd.py:47/:95/:143`），全仓没有 `"sgd"` 注册名，且 `bitsandbytes/backends/cuda/ops.py:986` `str2optimizer32bit` / `:1028` 起的 8-bit 表均无 sgd 键（`bitsandbytes/optim/sgd.py:44-45` 无 momentum 直接 NotImplementedError）。Triton 侧同理：`bitsandbytes/backends/triton/kernels_optim.py:25-34` `name2optimizer_id` 把 `lars` 映到 MOMENTUM、`lamb` 映到 ADAM。

### 4.5 后端矩阵

七后端各一个 `ops.py`，职责见下表（register_kernel 计数逐一 grep 核实）：

| 后端 | 注册数 | 实现路线 | 关键锚 |
|---|---|---|---|
| default | 13 | 纯 PyTorch 兜底＋torch.compile 尝试 | `bitsandbytes/backends/default/ops.py:12` `_try_torch_compile`、`:323` `_gemm_4bit_default_impl`、`:552` optimizer_update_32bit |
| cpu | 7 | ctypes 调 cpu_ops.cpp＋`torch._int_mm` | `bitsandbytes/backends/cpu/ops.py:26`（torch>=2.6 且 `_has_avx512` 才注册 int8_linear_matmul）、`:345`、`:469`、`:36`（有原生库才注册量化内核） |
| cuda | 16 | ctypes 调 27 个 C 符号 | `bitsandbytes/backends/cuda/ops.py:16`、`:89`、`:584` `use_custom_cuda`、`:815` `use_custom_rocm`、`:846`、`:1059`、`:1118` |
| triton | 0 | 包装层，供 XPU/MPS 调 | `bitsandbytes/backends/triton/ops.py` 全文零注册；`kernels_4bit.py` / `kernels_8bit_quant.py` / `kernels_optim.py` 三内核库 |
| xpu | 20 | SYCL 原生优先，Triton 次之 | `bitsandbytes/backends/xpu/ops.py:210` 分流、`:214`/`:217-222`（4 个）、`:291`/`:295-303`（9 个） |
| mps | 7 | macOS 26+ hub 内核＋纯 PyTorch | `bitsandbytes/backends/mps/ops.py:33`、`:36` `_get_kernel`、`:45` get_kernel |
| hpu | 1 | 委托 torch.ops.hpu.dequantize_nf4 | `bitsandbytes/backends/hpu/ops.py:39-40`、`:43` |

CUDA 后端细节：`_gpu_dispatch_props`（`bitsandbytes/backends/cuda/ops.py:72`）functools.cache 缓存 SM 数与计算能力；`gemm_4bit` 注册体 `:934-982`：M>256（`:931` `_gemm_4bit_custom_max_m`）或 K 不齐 blocksize 走 `_dequant_linear_fallback :904`（反量化+F.linear），否则按 arch 走自定义内核。

### 4.6 原生层

`csrc/pythonInterface.cpp`（841 行）是 C ABI 门面：`:343` 起唯一 `extern "C"` 块——`:344-615` `#if BUILD_CUDA || BUILD_HIP` 分支（31 处显式定义）、`:617-746` `#if BUILD_XPU` 分支（16 处）、`:748-838` 无条件 CPU/AVX 段（16 处）。合计 **63 处显式定义、52 个不同符号**；另有 **37 处宏生成**：`MAKE_CFUNC32`（宏 `:446`，15 处调用 `:459-473`）、`MAKE_CBLOCKWISE8`（宏 `:475`，18 处 `:487-504`）、`CMAKE_ELEMENTWISE_FUNC`（宏 `:586`，4 处 `:589-592`）。**11 个名字在 CUDA/HIP 与 XPU 两段各定义一次**：`cget_managed_ptr :557/:703`、`cprefetch :565/:717` 与 9 个 `cdequantize_blockwise_*`（如 `:392/:637`、`:440/:669`）。`cigemm :506`、`cbatched_igemm :513`、`cigemmlt_32 :524`、`cigemmlt_8 :531`、`cigemmlt_8_rowscale :538`、`get_context :522`（返回 `new Context()`）；CPU 段 `:748` 起，AVX512 守卫段 `:820-839`（`:821/:828` 两个 GEMV、`:836/:838` 探测函数）。

声明与模板：`csrc/ops.cuh:61` `Context`（`#if BNB_HIP` 分 rocblas/cublas 句柄，`:63-78`）、`:82` `ContextLt`、`:96/:100/:105/:112` 四个量化/优化器模板声明、`:128` `igemmlt`、**:133 `cutlass_igemm` 全仓唯一声明零定义零调用（死声明）**、`:144` `gemm_4bit_inference_naive`。`csrc/ops.cu` 实现模板：`:43` `quantizeBlockwise`、`:84` `dequantizeBlockwise`、`:103` `optimizer32bit`、`:166` `optimizerStatic8bitBlockwise`、`:200` `gemmex`（cuBLAS gemmEx 包装）、`:242` `strided_gemmex`、`:348` `igemmlt`（int8 cuBLASLt）；`:288-345` 是 HIP 专属 hipBLASLt 算法缓存（`:289-295` 注释：MI300X 上启发式查询耗时数百毫秒，按 n 分桶缓存 algo，`:306` `igemmlt_bucket_n`）；`:654` `MAKE_optimizer32bit` 与 `:666` `MAKE_optimizerStatic8bitBlockwise` 显式实例化。`csrc/kernels.cu`（1863 行）是 `__global__` 内核主体：`kQuantizeBlockwise :271`、`kDequantizeBlockwise :466`、`kOptimizer32bit2State :606`、`kOptimizerStatic8bit2StateBlockwise :915`、`kInt8VectorQuant :1332`、`kgemm_4bit_inference_naive :1453`、`kfunc :1569`；尾部七个 MAKE 实例化宏（`:1615/:1634/:1654/:1705/:1780/:1830/:1845`）按 dtype×blocksize×optimizer 展开上百个符号；GEMV 越界哨兵 `0b01110111`（两个 `0b0111` 半字节）在 `:1507/:1512`；NF4 反量化用 `__constant__` LUT（`:108` `nf4_dequantization_lut`），FP4 用解码树 `:59` `dDequantizeFP4Tree`。

4-bit GEMM 家族见 §4.5 与 explain-09；可移植层 `compat.cuh`（`:14-18` BNB_HIP 判定、bnb_* 类型别名）、`common.cuh`（`:9-29` RDNA/CDNA 世代宏）、`compat_device.cuh`（CUB/hipCUB 别名 `:12-25`）、`common.h:3-7`（DataType_t 枚举 General8bit/FP4/NF4）。

### 4.7 诊断

`python -m bitsandbytes`（`bitsandbytes/__main__.py:1-4`）→ `bitsandbytes/diagnostics/main.py:70` `main`：`:71` 打版本头、`:72` `show_environment`（`:50` 定义，`_RELATED_PACKAGES :14-24` 列 accelerate/transformers/peft 等九个生态包版本）、`:75-78` 有 CUDA 时 `print_diagnostics`、`:84-86` 判 lib 是否 mock、`:88-91` 无 GPU 报 CPU 库状态、`:112-116` 冒烟 `sanity_check`（`:27` 定义）成功即 `:116` return；失败 `:110/:134` `sys.exit(1)` 并提示去 GitHub issues。`diagnostics/cuda.py:50` `find_cuda_libraries_in_path_list`（扫环境变量找重复 CUDA 运行库）、`:89` `find_cudart_libraries`、`:113` `_print_cuda_diagnostics`、`:139` `_print_hip_diagnostics`、`:165` `print_diagnostics`（按 `HIP_ENVIRONMENT` 分流）、`:172` `print_runtime_diagnostics`。根目录 `check_bnb_install.py` 是 21 行 CUDA 冒烟脚本：`:10` 建 `bnb.optim.Adam`、`:15` `adam.step()`、`:19` 断言参数和已变。

## 5. 新人第一周路线

按 tour 16 步（t01-t16，覆盖 82 个 file 级节点中的 51 个，其余靠层浏览）排 5 天：

- **第 1 天（t01-t02）**：`README.md` 三大特性与支持矩阵 → `pyproject.toml` / `setup.py` / `CMakeLists.txt`。跑 `python -m bitsandbytes` 看诊断输出（无 GPU 也能跑，CPU/XPU 后端无原生库时用 mock/Triton 兜底，`bitsandbytes/cextension.py:395-396`）。文档入口 `README.md:195-199`（官方文档 + transformers/diffusers/peft 集成页）。
- **第 2 天（t03-t05）**：`bitsandbytes/__init__.py` 装配链 → `_ops.py` 算子 schema → `backends/default/ops.py` 纯 PyTorch 兜底 → `functional.py` 码表（`create_linear_map :150` → `create_normal_map :169` → `create_fp8_map :227` → `create_dynamic_map :296`）与 `quantize_blockwise :613`。在 CPU 上 `import bitsandbytes; bnb.functional.quantize_4bit(torch.rand(8,8))` 即可观察 default 后端行为。
- **第 3 天（t06-t07）**：`autograd/_functions.py` 四个 Function 的 forward/backward → `nn/modules.py` 的 `Params4bit`（量化时机）与 `Linear4bit`（forward）→ `nn/parametrize.py`。重点理解 `fix_4bit_weight_quant_state_from_module :487` 的 FSDP 恢复路径。
- **第 4 天（t08-t11）**：`optim/optimizer.py` 的 `Optimizer8bit.step` → 家族文件（adam.py 为样板）→ `backends/cuda/ops.py` 的 ctypes 桥（`_setup_ctypes :16` 与 `str2optimizer32bit :986`）→ `csrc/pythonInterface.cpp` extern "C" 块 → `ops.cuh` 声明 → `ops.cu` 模板 → `kernels.cu` 内核。
- **第 5 天（t12-t16）**：`gemm_4bit.cu` 三线分发 → sm80/sm75/simt 实现与 `gemm_4bit_mma.cuh` → Triton 三内核文件与 XPU 双路注册 → `cpu_ops.cpp` AVX512/NEON → mps/hpu → 诊断收尾，跑 `check_bnb_install.py`。

源码编译六步（`COMPILE_H100_L40.md:26-73`：清缓存 :28 → `cmake -DCOMPUTE_BACKEND=cuda -DCOMPUTE_CAPABILITY="89;90"` :35 → `make -j` :43 → `pip install -e .` :51 → 版本错配 symlink :59 → 验证 import :73；`:89` Troubleshooting）。注意 `COMPILE_H100_L40.md:8` 写 Python >= 3.9 已过时，以 `pyproject.toml:14` 的 >=3.10 为准。

## 6. 构建与测试

构建链：`pyproject.toml:1-3` build-system 依赖 scikit-build-core + setuptools>=77.0.3 + trove-classifiers>=2025.8.6.13，backend `scikit_build_core.setuptools.build_meta`；`:57-60` extras 三组（benchmark/docs/dev）；`:78-79` packages.find 只收 `bitsandbytes*`；`:81-82` 版本动态取 `bitsandbytes.__version__`；`:84-88` coverage 排除 `def backward(`（从 C++ 调用测不到）；`:90` pytest addopts 排除 slow/benchmark/deprecated；`:171-175` `[tool.scikit-build]`：Release 构建、`wheel.cmake = false`（wheel 产物不含 cmake 层）、`editable.mode = "inplace"`。`setup.py:15` `BinaryDistribution`（`:17` `has_ext_modules` 恒 True）、`:20` `ExtBuildPy`（`:22` `BNB_SKIP_CMAKE` 环境变量跳过 CMake，`:29-33` 缺 scikit-build-core 时降级警告）、`:40` 写死 `"version": "0.50.3.dev0"`。`CMakeLists.txt:6` 注释列出 COMPUTE_BACKEND 四选；`:69` 默认 `"cpu"`；`:81/:87/:93` cuda/hip/xpu 三分支（macOS 上三者皆 FATAL_ERROR）；`:170-185` CUDA 架构清单按 toolkit 版本分档（13.0 起弃 pre-Turing 收 75-121，`:178-181` 12.8 加 Blackwell 100/101/120/121，`:184-185` 12.9 加 103）；`:190` `--use_fast_math`。

测试：`tests/` 14 个文件与 `.github/workflows/` 9 个 workflow（python-package / tests-pr / tests-nightly / test-runner / lint / build_documentation / build_pr_documentation / upload_pr_documentation / stale.yml.disabled）未入图；`CLAUDE.md:35-43` 要求只跑相关测试（`pytest tests/test_relevant_file.py -k ...`），`:25-33` PR 前跑全量 pre-commit（ruff/typos/clang-format 等 10 hooks）。

## 7. 设计哲学与坑

**设计取舍**（标「推断」者为代码推断）：
- **torch.library 自定义算子 schema + 各后端 register_kernel，而非 if-else 分支**：schema 与 meta 假实现让无 GPU 环境也能走 shape 推断与 `torch.compile`（`bitsandbytes/_ops.py:10-13` 一类的 define+register_fake 成对出现）；后端只在自己设备可用时才 import（`bitsandbytes/__init__.py:35-49`），注册即插拔，第三方可经 entry_points 扩展（`:58-60`）。「推断」：这也让 `.out` 变体（`:73/:188/:316/:377`）能享受 torch 的 out= 协议。
- **ctypes 调 C ABI 而非 pybind11**：「推断」——C ABI 符号稳定、跨 Python 版本免重编绑定层，且同一组 `c*` 符号被 CUDA/HIP/XPU/CPU 四种构建复用（`csrc/pythonInterface.cpp` 三段 #if）；代价是手工维护签名（`bitsandbytes/backends/cuda/ops.py:24-66` 七组 argtypes）。
- **CPU/XPU 允许无原生库运行而 CUDA 不允许**：`bitsandbytes/cextension.py:395-396` CPU/XPU 换 mock 继续跑（有 Triton/纯 PyTorch 兜底），`:358-359` CUDA 找不到库直接 RuntimeError——因为 CUDA 路径没有等价兜底，静默 mock 只会把错误推迟到调用点。
- **GlobalOptimManager 按参数覆盖**：`bitsandbytes/optim/optimizer.py:60` `override_config` 让 embedding/敏感层单独放宽 min_8bit_size 等，避免整体降级。
- **StableEmbedding / OutlierAwareLinear 的动机**：嵌入层梯度稀疏、8-bit 状态量化伤精度，故 StableEmbedding 默认 32-bit 优化器 + 高维重排（`bitsandbytes/nn/modules.py:28`）；OutlierAwareLinear 把 `OutlierTracer` 找到的离群列权重冻结（`:1197`）。「推断」：两者都是 LLM.int8() 论文「少数离群值毁掉整体量化」思想在模块层的延伸。
- **4-bit GEMM 按设备属性三级分发**：`csrc/gemm_4bit.cu:41` 注释「SIMT (sm60+) or MMA (sm75 fp16, sm80+ bf16/fp16)」；`:78-102` 的谓词组合（GDDR 带宽、wave 占用、K 对齐）说明分发是带宽/占用率经验的产物——同是 sm8x，GDDR 卡小 M 反而 SIMT 更快（`:82-84` 注释）。16 槽缓存（`:19`）避免每次前向查询 `cudaDeviceGetAttribute`。
- **import 期副作用**：`bitsandbytes/cextension.py:380` 模块级 ROCm 探测、`bitsandbytes/backends/utils.py:94` 模块级 `GAUDI_SW_VER`——「推断」：单例初始化放 import 期可避免每次调用的重复探测，但也意味着 import bitsandbytes 就会 fork `rocminfo`。

**坑与勘误清单**（全部源码核实）：
1. `COMPILE_H100_L40.md:8` 仍写 Python >= 3.9，与 `pyproject.toml:14`（>=3.10）、`README.md:22` 不一致——文档滞后。
2. `setup.py:40` 写死 `"0.50.3.dev0"` 与 `bitsandbytes/__init__.py:78` 重复维护；`pyproject.toml:82` 却动态读 `__version__`——发版漏改 setup.py 会分裂。
3. `bitsandbytes/__init__.py:26` 起的 `supported_torch_devices` 含 `"npu"`（`:31`，注释 Ascend NPU），但 `bitsandbytes/backends/` 下**没有 `npu/` 目录**（仅 cpu/cuda/default/hpu/mps/triton/xpu）——宣称的设备后端缺位。
4. `README.md:35-36` 图例只定义 ✅/❌，支持表却用 `◻️ CPU`（`:55/:102/:121`）——图例漏项。
5. `CMakeLists.txt:69` `COMPUTE_BACKEND` 默认 `"cpu"`（cpu/cuda/hip/xpu 四选）——默认构建无 GPU 内核，装 CUDA 版必须显式传参。
6. `cget_managed_ptr` 与 `cprefetch` 各有两处定义（`csrc/pythonInterface.cpp:557/:565` 与 `:703/:717`）——同一 C ABI 名在 CUDA 与 XPU 构建下语义不同（cudaMallocManaged vs sycl::malloc_shared），排错时先确认链接的是哪个 .so。
7. `csrc/ops.cuh:133` `cutlass_igemm` 全仓唯一声明，零定义零调用（死声明）。
8. `bitsandbytes/backends/xpu/ops.py` 注册分两套：有 SYCL 库时 `if triton_available:`（`:214`，注释 `:213` "TODO: Remove the triton register when quantization sycl kernel is ready"）内注册 4 个（`:217-222`），无原生库时 `elif triton_available:`（`:291`）注册 9 个（`:295-303`）；全文件 20 处注册。
9. `bitsandbytes/backends/triton/ops.py` **0 处 register_kernel**——它是给 XPU/MPS 后端调的包装层；`bitsandbytes/_ops.py:118` 是全库唯一默认真内核。
10. `bitsandbytes/backends/triton/ops.py:176-179` 四行注释掉的备选实现（带耗时 60ms/2.8ms/2.3ms），`:180` 生效；`bitsandbytes/backends/triton/kernels_optim.py:1173-1176` 同型四行注释，`:1177` 生效的是自赋值 `optimizer_update_8bit_blockwise_impl = optimizer_update_8bit_blockwise_impl`（转调 `:180` 处选择，实为占位）。
11. **疑似 bug（推断）**：`bitsandbytes/backends/triton/kernels_optim.py:920-921` 注释写 `# LION`，条件却是 `OPTIMIZER_ID == 2`——按 `:17-23` 常量（ADAGRAD=2、LION=4）这是 ADAGRAD 分支；对比 32-bit 内核 `:277` 用 `OPTIMIZER_ID != 4` 排除 LION（`:273-276` 注释明确说明 decoupled 语义）。效果：8-bit 分块内核里 ADAGRAD 走 `p *= 1.0 - lr * weight_decay`（`:921-922`，LION 式解耦衰减），真 LION 反落进 `elif weight_decay > 0.0: g += p * weight_decay`（`:924-925`，耦合式）。仅按源码陈述，未运行验证。
12. `csrc/cpu_ops.h:236` `dDequantizeFP4` 与 `:278` `dDequantizeNF4` 为 inline 定义，但 cpu_ops.cpp 自身未调用（`csrc/xpu_kernels.cpp:8/:50` 有自己的同名定义并在 `:143-151` 使用）——头文件里这两棵解码树对 CPU 编译单元是死代码。
13. `csrc/pythonInterface.cpp:739-743` `cfill_uint8` 用宿主 `memset` 代替 `sycl::queue::fill`（`:740-742` 注释：后者在部分 Intel GPU 驱动如 Max 1550 上段错误，USM 共享内存宿主可直写）。
14. `bitsandbytes/cextension.py:380` 模块级 `ROCM_GPU_ARCH = get_rocm_gpu_arch()`——import 期即执行 `rocminfo` 子进程探测。
15. `csrc/xpu_kernels.cpp:52-53` 注释把 NF4 解码树来源指向 `tests/test_functional.py` 的 `test_normal_map_tree`（测试未入图；`csrc/cpu_ops.h:280-281` 同注）——码表数值的权威出处在一个测试里。
16. GEMV 越界哨兵 `0b01110111`（两半字节各 `0b0111`）：`csrc/kernels.cu:1507/:1512` 与 `csrc/xpu_kernels.cpp:215/:220`——CUDA 与 SYCL 两处手抄保持一致，改动需同步。
17. `csrc/ops.cu:288-345` 是 HIP 的 hipBLASLt 算法缓存分支（ROCm 专用；`#endif` 在 `:345`）；`csrc/gemm_4bit.cu:19` 用 `static GpuProps cache[16]` 按设备号缓存属性。
18. `bitsandbytes/backends/hpu/ops.py:39-40`：`GAUDI_SW_VER` 主版本 <1 或次版本 <22 时先翻转 4-bit 压缩格式（`_reverse_4bit_compress_format :12`）再调 `torch.ops.hpu.dequantize_nf4`（`:43`）——HPU 只支持 nf4（`:28-29`）。
19. `bitsandbytes/consts.py:11-12` 的 PACKAGE_GITHUB_URL/NONPYTORCH_DOC_URL 仍是 `TimDettmers/bitsandbytes`，而 `pyproject.toml:52` 已是 bitsandbytes-foundation——诊断输出的报错链接（`bitsandbytes/diagnostics/main.py:106/:130` 消费）指向旧仓库。
20. `bitsandbytes/optim/__init__.py:6-22` 再导出 41 个名字，`:20` `GlobalOptimManager` 混在优化器类之间。
21. `int8_linear_matmul` 的 `torch._int_mm` 门槛不一致：XPU 要求 torch>=2.9（`bitsandbytes/backends/xpu/ops.py:20`），CPU 只要 >=2.6 且 `_has_avx512`（`bitsandbytes/backends/cpu/ops.py:26`，`:20-25` 注释解释 VNNI 溢出与标量回退原因）。
22. 优化器内核注册名与类名不对应：AdamW 家族六处首参 `"adam"`（`bitsandbytes/optim/adamw.py:49/:113/:166/:216/:277/:327`）；SGD 家族传 `"momentum"`（`bitsandbytes/optim/sgd.py:47/:95/:143`），全仓无 `"sgd"` 注册名（基类首参 `optimizer_name` 见 `bitsandbytes/optim/optimizer.py:406`）；下游 `str2optimizer32bit`（`bitsandbytes/backends/cuda/ops.py:986`）与 `name2optimizer_id`（`bitsandbytes/backends/triton/kernels_optim.py:25-34`，`lars`→MOMENTUM、`lamb`→ADAM）都按注册名而非类名查表。
23. `bitsandbytes/backends/mps/ops.py:30-33`：`_kernel_load_failed = _macos_major < 26` 预置 True，`_get_kernel`（`:36`）在 `:38-39` 直接 return None——macOS 26 以下永不尝试导入 hub 内核，惰性靠短路实现。
24. `pyproject.toml:2` build-system 第三依赖 `trove-classifiers>=2025.8.6.13`（易被漏记）。

**写作时新发现**（任务书未列）：`bitsandbytes/functional.py:1337` `igemm` 与 `:1215` 已挂 `@deprecated`（FutureWarning）——int8 老入口正在退役；`csrc/kernels.cu:108` NF4 用 `__constant__` LUT 而 FP4 用解码树 `:59`——CUDA 侧两种 4-bit 反量化风格并存；`bitsandbytes/backends/cuda/ops.py:931` `_gemm_4bit_custom_max_m = 256` 上限注释明言「while WMMA/MFMA paths are absent」与 `csrc/gemm_4bit_mma.cuh:8-9`「AMD WMMA 路径将另立 gemm_4bit_wmma.cuh」互证 ROCm 矩阵核路径尚未落地；`bitsandbytes/__init__.py:25` `features = {"multi_backend"}` 是给 transformers/diffusers 集成看的信号（`:23-24` 注释）。

## 8. 深入索引

九篇 explain（`$OUT/explain/`，每篇六节：角色定位/内部结构/外部连接/数据流/设计决策/新人提示）：

| 篇 | 文件 | 覆盖 |
|---|---|---|
| 01 | `explain-01-overview-build-and-packaging.md` | 根 10 件：README/CLAUDE/COMPILE/check/pyproject/setup.py/CMakeLists/三 dotfile |
| 02 | `explain-02-package-entry-native-loading-diagnostics.md` | 层 2 包入口 7 件 + 层 5 诊断 4 件 |
| 03 | `explain-03-functional-and-autograd.md` | 层 3 functional.py+utils.py + 层 4 autograd 2 件 |
| 04 | `explain-04-nn-modules-and-parametrize.md` | 层 6 nn 三件 |
| 05 | `explain-05-optimizers.md` | 层 7 优化器 11 件 |
| 06 | `explain-06-python-backends-default-cpu-cuda.md` | 层 8-10 default/cpu/cuda |
| 07 | `explain-07-triton-and-accelerators.md` | 层 11 Triton 5 件 + 层 12 xpu/mps/hpu 6 件 |
| 08 | `explain-08-cabi-and-cuda-kernels.md` | 层 13 C ABI 与 CUDA 公共层 9 件 |
| 09 | `explain-09-gemm4bit-and-cpu-xpu-native.md` | 层 14 4-bit GEMM 9 件 + 层 15 CPU/XPU 原生 6 件 |

图谱：`$REPO/.understand-anything/knowledge-graph.json`（487 节点/682 边/15 层/16 步 tour）；精简导览 `onboard-input.json`。DeepWiki 快照：`$OUT/deepwiki/` 约 34 页（B 阶段抓取，**可能滞后于本 commit 源码，不作为事实来源**）。测试/CI/examples 未入图，读源码时直接进对应目录。
