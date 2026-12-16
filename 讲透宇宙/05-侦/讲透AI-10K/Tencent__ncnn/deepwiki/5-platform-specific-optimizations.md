<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 5 Platform-Specific Optimizations · fetched 2026-11-19 -->

# Platform-Specific Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



ncnn achieves high-performance inference across diverse CPU architectures through a multi-layered optimization strategy. This involves build-time Instruction Set Architecture (ISA) selection, runtime CPU feature detection, SIMD vectorization via element packing, and architecture-specific kernel implementations. The framework supports ARM (NEON, FP16, DotProd, SVE), x86 (SSE2, AVX, AVX2, AVX-512), RISC-V (RVV), LoongArch (LSX, LASX), and MIPS (MSA) with precision modes ranging from INT8 to FP32.

**Architecture Coverage**

| Architecture | ISA Extensions | Build Flags | Runtime Detection |
|--------------|----------------|-------------|-------------------|
| ARM (32-bit) | NEON, VFPv4 | `NCNN_VFPV4` | `cpu_support_arm_neon()` |
| ARM (64-bit) | NEON, FP16, DotProd, I8MM, SVE | `NCNN_ARM82`, `NCNN_ARM86SVE` | `cpu_support_arm_asimdhp()` |
| x86/x86_64 | SSE2, AVX, AVX2, AVX-512, VNNI | `NCNN_AVX2`, `NCNN_AVX512` | `cpu_support_x86_avx512()` |
| RISC-V | RVV, ZFH, ZVFH | `NCNN_RVV`, `NCNN_ZVFH` | `cpu_support_riscv_zvfh()` |
| LoongArch | LSX, LASX | `NCNN_LSX`, `NCNN_LASX` | `cpu_support_loongarch_lasx()` |

For detailed information about specific topics:
- Runtime CPU feature detection and layer registry dispatch: see page [Runtime CPU Detection and Dispatch](#5.1)
- ARM NEON-specific optimizations and kernels: see page [ARM NEON Optimizations](#5.2)
- x86 SIMD-specific optimizations (SSE/AVX): see page [x86 SIMD Optimizations](#5.3)
- INT8 quantization and precision modes: see page [INT8 Quantization and Precision Modes](#5.4)
- RISC-V and other architecture backends: see page [RISC-V and Other Architecture Backends](#5.5)

Sources: [src/cpu.cpp:190-257](), [src/cpu.h:43-120](), [src/platform.h.in:27-60]()

## Runtime CPU Detection System

ncnn performs runtime CPU feature detection during initialization to enable optimal architecture-specific code paths even when a single binary is distributed across different hardware generations. The detection system queries hardware capabilities through platform-specific APIs and sets global flags that control layer dispatch.

Title: CPU Feature Detection and Export
```mermaid
graph TB
    ["ncnn::Net"] -- "initialization" --> DetectArch{"Detect Architecture<br/>NCNN_TARGET_ARCH"}
    
    DetectArch -- "ARM" --> ARMDetect["ARM CPU Detection<br/>getauxval() / sysctl"]
    DetectArch -- "x86" --> x86Detect["x86 CPU Detection<br/>__cpuid()"]
    DetectArch -- "RISC-V" --> RISCVDetect["RISC-V Detection<br/>ruapu library"]
    
    ARMDetect --> ARMCaps["g_hwcaps, g_hwcaps2<br/>HWCAP_ASIMD<br/>HWCAP_ASIMDHP<br/>HWCAP_SVE"]
    
    x86Detect --> x86Caps["g_cpu_support_x86_*<br/>g_cpu_support_x86_avx<br/>g_cpu_support_x86_avx2<br/>g_cpu_support_x86_avx512"]
    
    RISCVDetect --> RISCVCaps["g_cpu_support_riscv_*<br/>g_cpu_support_riscv_zfh<br/>g_cpu_support_riscv_zvfh"]
    
    ARMCaps --> Export["Exported API Functions<br/>cpu_support_arm_neon()<br/>cpu_support_arm_asimdhp()"]
    
    x86Caps --> Export
    RISCVCaps --> Export
    
    Export --> LayerCreate["Layer::create_pipeline(opt)<br/>Select ISA variant"]
```

**CPU Feature Detection Implementation**

The detection system uses platform-specific mechanisms to query hardware capabilities:

| Platform | Detection Method | Files | Key Functions |
|----------|------------------|-------|---------------|
| Linux/Android ARM | `/proc/self/auxv` parsing, `getauxval()` | [src/cpu.cpp:44-61]() | `getauxval()` |
| Apple ARM | `sysctlbyname()` queries | [src/cpu.cpp:63-134]() | `sysctlbyname()` |
| Windows ARM/RISC-V | `ruapu` library | [src/cpu.cpp:140-143]() | `ruapu` implementation |
| x86/x86_64 | `cpuid` instruction | [src/cpu.cpp:25-33]() | `__cpuid()`, `__get_cpuid()` |

Sources: [src/cpu.cpp:1-250](), [src/cpu.h:1-154]()

## Multi-ISA Layer Architecture

ncnn implements a hierarchy for layers: generic base classes, architecture-specific subclasses (e.g., `_arm`, `_x86`), and ISA-variant specializations. The layer registry performs runtime dispatch to select the most optimized implementation available for the detected CPU features.

Title: Layer Class Hierarchy and Registry Dispatch
```mermaid
graph TB
    subgraph "Layer Registry System"
        ["layer_registry.h.in"] --> CreateLayer["create_layer_cpu()"]
    end
    
    subgraph "Generic Base Classes"
        Convolution["class Convolution<br/>src/layer/convolution.cpp"]
        InnerProduct["class InnerProduct<br/>src/layer/innerproduct.cpp"]
    end
    
    subgraph "Architecture-Specific Subclasses"
        ConvARM["class Convolution_arm<br/>layer/arm/convolution_arm.cpp"]
        Convx86["class Convolution_x86<br/>layer/x86/convolution_x86.cpp"]
        
        ConvARM -- "inherits" --> Convolution
        Convx86 -- "inherits" --> Convolution
    end
    
    subgraph "ISA Variant Kernels"
        NEON["ARM NEON<br/>__ARM_NEON"]
        AVX512["x86 AVX-512<br/>__AVX512F__"]
    end
    
    CreateLayer -- "NCNN_TARGET_ARCH==arm" --> ConvARM
    CreateLayer -- "NCNN_TARGET_ARCH==x86" --> Convx86
    CreateLayer -- "Fallback" --> Convolution
```

Sources: [src/layer.cpp:199-315](), [src/layer_registry.h.in:1-10](), [cmake/ncnn_add_layer.cmake:82-130](), [src/CMakeLists.txt:53-57]()

## SIMD Vectorization and Element Packing

ncnn uses element packing (`elempack`) to process multiple channels simultaneously using SIMD instructions. This significantly improves memory bandwidth utilization and computational throughput by aligning data with vector register widths.

Title: Element Packing Strategy
```mermaid
graph LR
    subgraph "Packing Logic"
        Input["Input Channels<br/>C channels"]
        
        Pack1["elempack=1<br/>Scalar"]
        Pack4["elempack=4<br/>ARM NEON / SSE"]
        Pack8["elempack=8<br/>AVX"]
        Pack16["elempack=16<br/>AVX-512"]
        
        Decision{"Platform &<br/>Alignment"}
        
        Input --> Decision
        Decision --> Pack4
        Decision --> Pack8
        Decision --> Pack16
        Decision --> Pack1
    end
    
    subgraph "Memory Layout"
        CHW["CHW Layout<br/>elempack=1"]
        C4HW4["C4HW4 Layout<br/>elempack=4"]
    end
    
    Pack1 -.-> CHW
    Pack4 -.-> C4HW4
```

The packing strategy is determined during runtime based on the `Option` flags:
- **ARM**: Uses `elempack=4` for float32 or `elempack=8` for float16 when channels are aligned.
- **x86**: Selects between `elempack=4` (SSE), `8` (AVX), or `16` (AVX-512) depending on the available ISA.

Sources: [src/c_api.cpp:197-200](), [src/c_api.h:115](), [src/layer.cpp:19-27]()

## Precision Mode Support

ncnn supports various precision modes to balance performance and accuracy. Selection occurs via the `Option` class.

| Mode | Storage | Computation | Platform Support |
|------|---------|-------------|------------------|
| FP32 | 4-byte | float | All |
| FP16 Storage | 2-byte | float | ARM82, x86 F16C |
| FP16 Arithmetic | 2-byte | half | ARM82 native |
| BF16 | 2-byte | bfloat16 | ARM84, x86 AVX512BF16 |
| INT8 | 1-byte | int8 | ARM DotProd/I8MM, x86 VNNI |

**Precision Selection in Code**:
- `opt.use_int8_inference`: Enables the INT8 quantization pipeline [src/c_api.cpp:217-230]().
- `opt.use_fp16_storage`: Enables FP16 storage for weights and blobs [src/c_api.cpp:207-211]().
- `opt.use_bf16_storage`: Enables BF16 storage [src/c_api.cpp:237-240]().

Sources: [src/platform.h.in:58-59](), [src/c_api.h:52-77](), [src/CMakeLists.txt:91-92](), [src/option.cpp:20-50]()

## Kernel Selection Heuristics

ncnn employs heuristics to select the optimal algorithm (Direct, Winograd, or GEMM) based on layer parameters and hardware features.

Title: Algorithm Selection Flow
```mermaid
graph TD
    Start["Convolution Parameters"]
    
    Check3x3{"kernel=3x3<br/>stride=1?"}
    
    Check3x3 -- "Yes" --> CheckWinograd{"opt.use_winograd_convolution?"}
    CheckWinograd -- "Yes" --> Winograd["Winograd Algorithm"]
    
    Check3x3 -- "No" --> CheckSGEMM{"opt.use_sgemm_convolution?"}
    CheckWinograd -- "No" --> CheckSGEMM
    
    CheckSGEMM -- "Yes" --> SGEMM["Im2Col + GEMM"]
    
    CheckSGEMM -- "No" --> Direct["Direct Convolution"]
```

**Selection Logic**:
- **Winograd**: Optimized for 3x3s1 convolutions when `use_winograd_convolution` is enabled [src/c_api.cpp:187-190]().
- **SGEMM**: Preferred for large channel counts or when `use_sgemm_convolution` is explicitly set [src/c_api.cpp:192-195]().
- **Direct**: Standard sliding window approach, used as a fallback [src/layer.cpp:64-90]().

Sources: [src/c_api.cpp:187-195](), [src/c_api.h:49-50](), [src/layer.cpp:64-100]()

---

