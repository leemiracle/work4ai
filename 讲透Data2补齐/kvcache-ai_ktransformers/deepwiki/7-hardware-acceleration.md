<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 7 Hardware Acceleration · fetched 2026-11-22 -->

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/amx.png](doc/assets/amx.png)
- [doc/assets/amx_avx.png](doc/assets/amx_avx.png)
- [doc/assets/amx_intro.png](doc/assets/amx_intro.png)
- [doc/assets/onednn_1.png](doc/assets/onednn_1.png)
- [doc/en/AMX.md](doc/en/AMX.md)
- [kt-kernel/operators/amx/awq-moe.hpp](kt-kernel/operators/amx/awq-moe.hpp)
- [kt-kernel/operators/amx/fp8-moe.hpp](kt-kernel/operators/amx/fp8-moe.hpp)
- [kt-kernel/operators/amx/moe.hpp](kt-kernel/operators/amx/moe.hpp)
- [kt-kernel/operators/amx/moe_base.hpp](kt-kernel/operators/amx/moe_base.hpp)

</details>



## Purpose and Scope

This page documents CPU hardware acceleration technologies used in KTransformers for efficient inference of large MoE models. It covers the Intel AMX instruction set, custom kernel implementations, AVX/AVX512 support, and the llamafile backend integration. For GPU acceleration and attention mechanisms, see [SGLang Integration](#4.3). For overall CPU-GPU heterogeneous computing architecture, see [CPU-GPU Heterogeneous Computing](#3.2).

## CPU Acceleration Technologies Overview

KTransformers leverages specialized CPU instruction sets to accelerate matrix multiplication operations required for MoE expert computation. The framework uses a multi-variant build system that includes progressive CPU variants, with automatic runtime selection based on detected hardware features.

### Multi-Variant Architecture

```mermaid
graph TB
    subgraph "Build System"
        BuildAll["CPUINFER_BUILD_ALL_VARIANTS=1"]
        BuildSingle["CPUINFER_CPU_INSTRUCT=NATIVE"]
        
        BuildAll --> Variant1["_kt_kernel_ext_amx.so<br/>Sapphire Rapids+ (2023)"]
        BuildAll --> Variant2["_kt_kernel_ext_avx512_bf16.so<br/>Ice Lake/Zen 4+ (2021)"]
        BuildAll --> Variant3["_kt_kernel_ext_avx512_vbmi.so<br/>Ice Lake (2019)"]
        BuildAll --> Variant4["_kt_kernel_ext_avx512_vnni.so<br/>Cascade Lake+ (2019)"]
        BuildAll --> Variant5["_kt_kernel_ext_avx512_base.so<br/>Skylake-X+ (2017)"]
        BuildAll --> Variant6["_kt_kernel_ext_avx2.so<br/>Haswell+ (2013)"]
        
        BuildSingle --> SingleSO["kt_kernel_ext.so<br/>Optimized for host CPU only"]
    end
    
    subgraph "Runtime Detection"
        Import["import kt_kernel"]
        CPUDetect["_cpu_detect.py::detect_cpu_features()"]
        LoadExt["_cpu_detect.py::load_extension()"]
        
        Import --> CPUDetect
        CPUDetect --> LoadExt
        LoadExt --> SelectedVariant["Selected .so variant"]
    end
    
    subgraph "Fallback Chain"
        Variant1 -.->|Not available| Variant2
        Variant2 -.->|Not available| Variant3
        Variant3 -.->|Not available| Variant4
        Variant4 -.->|Not available| Variant5
        Variant5 -.->|Not available| Variant6
        Variant6 -.->|Not available| SingleSO
    end
```

**CPU Variant Capabilities:**

| Variant | CPU Requirements | Data Types | Performance Tier | Example CPUs |
|---------|-----------------|------------|------------------|--------------|
| **AMX** | AMX + AVX512 (F/BW/VNNI/VBMI/BF16) | INT4, INT8, BF16, FP8 | ⚡⚡⚡ Best | Intel Sapphire Rapids (2023+) |
| **AVX512_BF16** | AVX512F/BW/VNNI/VBMI/BF16 | BF16, RAWINT4 | ⚡⚡⚡ Excellent | Ice Lake server, Zen 4+ (2021+) |
| **AVX512_VBMI** | AVX512F/BW/VNNI/VBMI | INT4, INT8 | ⚡⚡ Great | Ice Lake client (2019+) |
| **AVX512_VNNI** | AVX512F/BW/VNNI | INT8, FP32 | ⚡⚡ Great | Cascade Lake+ (2019+) |
| **AVX512_BASE** | AVX512F/BW | INT4, INT8, FP32 | ⚡⚡ Good | Skylake-X+ (2017+) |
| **AVX2** | AVX2 | BF16, FP8, GPTQ_INT4 | ⚡ Good | Haswell+ (2013+), AMD Zen+ |

Sources: [doc/en/AMX.md:34-66](), [kt-kernel/operators/amx/moe_base.hpp:35-37]()

## Intel AMX Optimization

Intel Advanced Matrix Extensions (AMX) provide hardware acceleration for matrix operations through specialized tile registers and compute instructions. AMX can theoretically provide 8 times the performance of AVX-512 by performing matrix multiply-accumulate operations at the register level [doc/en/AMX.md:64-66]().

### Tile Register Architecture

```mermaid
graph LR
    subgraph "AMX_Register_File"
        TILECFG["TILECFG<br/>64-byte config register"]
        TMM0["tmm0<br/>16x64 bytes"]
        TMM1["tmm1<br/>16x64 bytes"]
        TMM2["tmm2<br/>16x64 bytes"]
        TMM3["tmm3<br/>16x64 bytes"]
        TMM4["tmm4<br/>16x64 bytes"]
        TMM5["tmm5<br/>16x64 bytes"]
        TMM6["tmm6<br/>16x64 bytes"]
        TMM7["tmm7<br/>16x64 bytes"]
    end
    
    subgraph "AMX_Instructions"
        LoadInst["TILELOADD<br/>Load from memory"]
        StoreInst["TILESTORED<br/>Store to memory"]
        ComputeInst["TDPBF16PS/TDPBSSD<br/>Matrix multiply-accumulate"]
        ConfigInst["LDTILECFG<br/>Configure tiles"]
    end
    
    Memory["Memory<br/>64-byte aligned"] --> LoadInst
    LoadInst --> TMM0
    LoadInst --> TMM1
    TMM0 --> ComputeInst
    TMM1 --> ComputeInst
    ComputeInst --> TMM2
    TMM2 --> StoreInst
    StoreInst --> Memory
    ConfigInst --> TILECFG
```

**Key AMX Instructions:**

| Instruction Category | Instructions | Description |
|---------------------|--------------|-------------|
| Configuration | `LDTILECFG`, `STTILECFG`, `TILERELEASE`, `TILEZERO` | Configure/reset tile registers and metadata |
| Load/Store | `TILELOADD`, `TILELOADDT1`, `TILESTORED` | Transfer data between memory and tiles |
| INT8 Compute | `TDPBSSD`, `TDPBUSD`, `TDPBUUD`, `TDPBSUD` | INT8 matrix multiply-accumulate |
| BF16 Compute | `TDPBF16PS` | BF16 matrix multiply-accumulate |

For implementation details, see [Intel AMX Optimization](#7.1).

Sources: [doc/en/AMX.md:34-66](), [kt-kernel/operators/amx/moe_base.hpp:15-17]()

## AMX Kernel Implementation

KTransformers implements custom AMX kernels optimized for MoE inference with cache-aware memory layouts and multi-level tiling strategies.

### AMX_MOE_BASE and CRTP Pattern
The AMX backend uses the Curiously Recurring Template Pattern (CRTP) to implement specialized MoE operators. The `AMX_MOE_BASE` class provides the common infrastructure for memory allocation and forward pass logic [kt-kernel/operators/amx/moe_base.hpp:39-85]().

```mermaid
classDiagram
    class AMX_MOE_BASE {
        +GeneralMOEConfig config_
        +forward(qlen, k, expert_ids, weights, input, output)
        +init()
        +warm_up()
    }
    class AMX_MOE_TP {
        +derived_init()
        +do_gate_up_gemm()
        +do_down_gemm()
    }
    class AMX_AWQ_MOE_TP {
        +load_weights()
        +read_weights()
    }
    class AMX_FP8_MOE_TP {
        +load_weights()
        +do_gate_up_gemm()
    }
    AMX_MOE_BASE <|-- AMX_MOE_TP
    AMX_MOE_BASE <|-- AMX_AWQ_MOE_TP
    AMX_MOE_BASE <|-- AMX_FP8_MOE_TP
```

**Key Implementation Features:**
- **Tiling-aware Memory Layout**: Expert weight matrices are pre-rearranged into Tile-friendly sub-matrices whose shapes precisely match AMX Tile register dimensions [doc/en/AMX.md:78-85]().
- **Expert Mapping**: Uses a `physical_to_logical_map` to handle expert distribution across NUMA nodes and CPU cores [kt-kernel/operators/amx/fp8-moe.hpp:175-177]().
- **Quantization Support**: Specialized implementations for AWQ INT4 [kt-kernel/operators/amx/awq-moe.hpp:29-30]() and Native FP8 [kt-kernel/operators/amx/fp8-moe.hpp:28-29]().

For details, see [AMX Kernel Implementation](#7.2).

## AVX/AVX512 Support

KTransformers provides support for CPUs without AMX, including older Intel and AMD processors, through AVX2 and AVX512 fallback paths.

**Key Features:**
- **Runtime Kernel Selection**: The system detects CPU flags like `AVX512_BF16` or `AVX512_VNNI` to select the most efficient available kernel [doc/en/AMX.md:74-77]().
- **BF16 Support**: Native BF16 computation is supported on CPUs with `AVX512_BF16` instructions [doc/en/AMX.md:47-48]().
- **INT8/INT4 fallback**: Provides optimized kernels for quantized weights even on consumer-grade hardware [doc/en/AMX.md:17-19]().

For details, see [AVX/AVX512 Support](#7.3).

## llamafile Backend

The llamafile backend serves as a high-compatibility layer, particularly useful for GGUF formatted models. It integrates `iqk_mul_mat` operations and `sgemm` implementations.

**Integration Details:**
- **GGUF Support**: Allows loading and executing models in GGUF format [doc/en/AMX.md:24-25]().
- **AMX Synergy**: While the llamafile backend was the initial CPU path, KTransformers v0.3 introduced native AMX kernels to overcome performance bottlenecks in the llamafile implementation [doc/en/AMX.md:74-77]().

For details, see [llamafile Backend](#7.4).

## AMD, Intel GPU, and Alternative Hardware Support

KTransformers is expanding its hardware support beyond Intel CPUs to include AMD processors and alternative accelerators.

- **AMD Support**: Leverages AVX2 and AVX512 (on Zen 4+) for CPU acceleration. Performance is sensitive to memory frequency and channel configuration [doc/en/AMX.md:8-10]().
- **Intel GPU (XPU)**: Support for Intel Arc and Data Center GPUs.
- **Heterogeneous Scaling**: The framework is designed to hit "performance sweet spots" for both server-grade Xeon workstations and consumer-grade PCs with RTX 4090 GPUs [doc/en/AMX.md:4-10]().

For details, see [AMD, Intel GPU, and Alternative Hardware Support](#7.5).

Sources: [doc/en/AMX.md:1-19](), [kt-kernel/operators/amx/moe_base.hpp:39-85](), [kt-kernel/operators/amx/awq-moe.hpp:29-30](), [kt-kernel/operators/amx/fp8-moe.hpp:28-29]()

---

