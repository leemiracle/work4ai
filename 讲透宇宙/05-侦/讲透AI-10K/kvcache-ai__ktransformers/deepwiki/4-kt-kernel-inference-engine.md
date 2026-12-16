<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 4 kt-kernel: Inference Engine · fetched 2026-11-19 -->

# kt-kernel: Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



## Purpose and Scope

`kt-kernel` is the high-performance CPU inference engine for KTransformers, providing optimized MoE (Mixture-of-Experts) operator implementations for heterogeneous CPU-GPU inference. It delivers hardware-accelerated matrix operations using Intel AMX, AVX512, AVX2, and vendor-specific libraries (BLIS for AMD, KML for ARM).

This page provides an overview of kt-kernel's architecture, backend system, and integration points. For detailed information:
- Runtime architecture and dynamic loading: see [Architecture and Design](#4.1)
- MoE operator internals and C++ interfaces: see [MoE Operator System](#4.2)
- Production serving integration: see [SGLang Integration](#4.3)
- Python wrapper APIs: see [Python API Reference](#4.4)
- Command-line tools: see [CLI Tools (kt-cli)](#4.5)

For training-related functionality, see [kt-sft: Fine-Tuning Framework](#5).

**Sources:** [kt-kernel/README.md:1-47]()

---

## System Architecture

kt-kernel employs a three-layer architecture with runtime CPU detection, dynamic backend selection, and hardware-optimized operator implementations.

### Architecture Layers

```mermaid
graph TB
    subgraph "Python_Interface[Python Interface Layer]"
        KTMoE["KTMoEWrapper<br/>kt-kernel/python/experts.py"]
        BaseMoE["BaseMoEWrapper<br/>kt-kernel/python/experts_base.py"]
        Factory["KTMoEWrapper.__new__()<br/>(backend selection)"]
    end
    
    subgraph "Runtime_Detection[Runtime CPU Detection]"
        CPUDetect["_initialize_cpu()<br/>kt-kernel/python/_cpu_detect.py"]
        Loader["load_extension()<br/>kt-kernel/python/_cpu_detect.py"]
        EnvOverride["KT_KERNEL_CPU_VARIANT<br/>(environment override)"]
        Initialize["initialize()<br/>_cpu_detect.py"]
    end
    
    subgraph "Cpp_Variants[C++ Extension Variants (.so files)]"
        AMX_SO["_kt_kernel_ext_amx.cpython-*.so<br/>(Sapphire Rapids+)"]
        BF16_SO["_kt_kernel_ext_avx512_bf16.cpython-*.so<br/>(Ice Lake server, Zen4+)"]
        VBMI_SO["_kt_kernel_ext_avx512_vbmi.cpython-*.so<br/>(Ice Lake client)"]
        VNNI_SO["_kt_kernel_ext_avx512_vnni.cpython-*.so<br/>(Cascade Lake+)"]
        BASE_SO["_kt_kernel_ext_avx512_base.cpython-*.so<br/>(Skylake-X+)"]
        AVX2_SO["_kt_kernel_ext_avx2.cpython-*.so<br/>(Haswell+ 2013)"]
    end
    
    subgraph "Backend_Impls[C++ Backend Template Instantiations]"
        AMX_K2["AMX_K2_MOE_TP<br/>operators/amx/k2-moe.hpp"]
        AMX_AWQ["AMX_AWQ_MOE_TP<br/>operators/amx/awq-moe.hpp"]
        AMX_FP8["AMX_FP8_MOE_TP<br/>operators/amx/fp8-moe.hpp"]
        AMX_INT8["AMX_INT8_MOE_TP<br/>(via AMXInt8_MOE)"]
        LLAMA["LLAMA_MOE_TP<br/>operators/llamafile/moe.hpp"]
        AVX2_BF16["AVX2BF16_MOE<br/>operators/avx2/bf16-moe.hpp"]
    end
    
    KTMoE --> Factory
    BaseMoE --> Factory
    Factory --> Initialize
    Initialize --> CPUDetect
    CPUDetect --> Loader
    EnvOverride -.-> CPUDetect
    
    Loader --> AMX_SO
    Loader -.-> BF16_SO
    Loader -.-> VBMI_SO
    Loader -.-> VNNI_SO
    Loader -.-> BASE_SO
    Loader -.-> AVX2_SO
    
    AMX_SO --> AMX_K2
    AMX_SO --> AMX_AWQ
    AMX_SO --> AMX_FP8
    AMX_SO --> AMX_INT8
    BF16_SO --> AMX_FP8
    AVX2_SO --> LLAMA
    AVX2_SO --> AVX2_BF16
```

**Progressive Variant Fallback Chain:**
The runtime loader attempts variants in order: `amx` → `avx512_bf16` → `avx512_vbmi` → `avx512_vnni` → `avx512_base` → `avx2`. If a variant's `.so` file is missing, it automatically falls back to the next lower variant.

**Sources:** [kt-kernel/python/_cpu_detect.py:26-164](), [kt-kernel/setup.py:258-431](), [kt-kernel/README.md:112-122]()

---

## Core Components

### Python API Layer

The Python layer provides the main entry points for expert execution and memory management:

**`KTMoEWrapper`** (`kt-kernel/python/experts.py`) - Factory-based interface:
- **Constructor**: `KTMoEWrapper(layer_idx, num_experts, num_experts_per_tok, hidden_size, moe_intermediate_size, gpu_experts_mask, cpuinfer_threads, threadpool_count, weight_path, chunked_prefill_size, method, ...)` [kt-kernel/python/experts.py:118-180]()
- **Backend Selection**: Automatically selects between `AMXMoEWrapper`, `NativeMoEWrapper`, `LlamafileMoEWrapper`, or `GeneralMoEWrapper` based on the `method` parameter [kt-kernel/python/experts.py:186-218]().
- **SFT Support**: Includes specific logic for Supervised Fine-Tuning modes and LoRA ranks [kt-kernel/python/experts.py:221-255]().

**`BaseMoEWrapper`** (`kt-kernel/python/experts_base.py`) - Abstract base class:
- **Core Interface**: Defines the contract for weight loading (`load_weights`) and expert execution.
- **Asynchronous API**: Supports `submit_forward()` and `sync_forward()` to enable CPU-GPU pipelining.
- **Buffer Management**: Integrates with `KExpertsCPUBuffer` to manage pinned memory for efficient data transfer.

**Sources:** [kt-kernel/python/experts.py:68-255](), [kt-kernel/python/experts_base.py:25-300]()

---

### Runtime CPU Detection

The package automatically detects hardware capabilities to load the most optimized kernel variant at runtime.

```mermaid
graph LR
    subgraph "Detection Flow"
        Start["import kt_kernel"] --> CheckEnv["Check KT_KERNEL_CPU_VARIANT"]
        CheckEnv -->|set| UseEnv["Use override variant"]
        CheckEnv -->|not set| ReadCPU["Read /proc/cpuinfo"]
        ReadCPU --> ParseFlags["Parse CPU flags"]
        ParseFlags --> MatchVariant["Match requirements<br/>(priority order)"]
        
        MatchVariant --> CheckAMX["AMX?<br/>(amx_tile+amx_int8+amx_bf16<br/>+full AVX512)"]
        CheckAMX -->|yes| RetAMX["variant='amx'"]
        CheckAMX -->|no| CheckBF16["AVX512+BF16?<br/>(f+bw+vnni+vbmi+bf16)"]
        CheckBF16 -->|yes| RetBF16["variant='avx512_bf16'"]
        CheckBF16 -->|no| CheckVBMI["AVX512+VBMI?<br/>(f+bw+vnni+vbmi)"]
        CheckVBMI -->|yes| RetVBMI["variant='avx512_vbmi'"]
        CheckVBMI -->|no| CheckVNNI["AVX512+VNNI?<br/>(f+bw+vnni)"]
        CheckVNNI -->|yes| RetVNNI["variant='avx512_vnni'"]
        CheckVNNI -->|no| CheckBase["AVX512 Base?<br/>(f+bw)"]
        CheckBase -->|yes| RetBase["variant='avx512_base'"]
        CheckBase -->|no| RetAVX2["variant='avx2'"]
        
        UseEnv --> LoadExt["load_extension(variant)"]
        RetAMX --> LoadExt
        RetBF16 --> LoadExt
        RetVBMI --> LoadExt
        RetVNNI --> LoadExt
        RetBase --> LoadExt
        RetAVX2 --> LoadExt
        
        LoadExt --> FindSO["Find .so file<br/>(glob pattern)"]
        FindSO --> Import["importlib.util.spec_from_file_location()"]
        Import --> Return["Return kt_kernel_ext module"]
    end
```

**Detection Algorithm:** [kt-kernel/python/_cpu_detect.py:26-106]()
The `detect_cpu_features()` function parses `/proc/cpuinfo` flags on Linux to identify support for AMX, AVX512 variants (VNNI, BF16, VBMI), and AVX2.

**Loader Implementation:** [kt-kernel/python/_cpu_detect.py:165-264]()
The `load_extension(variant)` function handles the dynamic loading of the C++ shared objects and implements a progressive fallback chain if the optimal variant is unavailable.

**Sources:** [kt-kernel/python/_cpu_detect.py:1-295](), [kt-kernel/python/__init__.py:38-49]()

---

### C++ Extension Build System

The build system produces multiple optimized binaries in a single compilation pass to support the runtime detection system.

**Build Script Implementation:**
The `setup.py` build system implements two modes via `CMakeBuild.build_extension()` [kt-kernel/setup.py:244-256]:
1. **Multi-variant mode** (`CPUINFER_BUILD_ALL_VARIANTS=1`): Builds all 6 configurations (AMX, AVX512 variants, AVX2) [kt-kernel/setup.py:251-256]().
2. **Single-variant mode**: Builds only the NATIVE or specified target variant [kt-kernel/setup.py:254-256]().

**CMake Integration:**
- **AMX detection**: Auto-enables if `amx_tile`, `amx_int8`, `amx_bf16` are detected [kt-kernel/setup.py:182-185]().
- **Architecture flags**: Configured via `ARCH_FLAGS` in [kt-kernel/CMakeLists.txt:154-180]().

**Sources:** [kt-kernel/setup.py:10-48](), [kt-kernel/CMakeLists.txt:1-180](), [kt-kernel/install.sh:149-196]()

---

## Backend Implementations

kt-kernel supports multiple MoE backends implemented as C++ template specializations.

| Backend | Method String | Implementation Class | Hardware | Weight Format |
|---------|--------------|----------------------|----------|---------------|
| **AMX KGroup** | `"RAWINT4"` | `AMXInt4_KGroup_MOE` | Sapphire Rapids+ | RAWINT4 (KGroup) |
| **AMX INT4** | `"AMXINT4"` | `AMXInt4_MOE` | Sapphire Rapids+ | INT4 Quantized |
| **AMX INT8** | `"AMXINT8"` | `AMXInt8_MOE` | Sapphire Rapids+ | INT8 Quantized |
| **AMX FP8** | `"FP8"` | `AMXFP8_MOE` | Ice Lake+ / Zen 4+ | FP8 SafeTensor |
| **AMX BF16** | `"BF16"` | `AMXBF16_MOE` | Ice Lake+ / Zen 4+ | BF16 SafeTensor |
| **llamafile** | `"LLAMAFILE"` | `MOE` (llamafile) | AVX2+ | GGUF (Q4_K, etc.) |
| **General MoE** | `"MOE_INT8"` | `Int8_KERNEL_MOE` | Universal | INT8 |

**Backend Selection**: Selection is handled in `KTMoEWrapper` [kt-kernel/python/experts.py:186-218]() and exposed via pybind11 in `kt-kernel/ext_bindings.cpp`.

**Sources:** [kt-kernel/python/experts.py:34-65](), [kt-kernel/python/utils/amx.py:18-42](), [kt-kernel/ext_bindings.cpp:44-63]()

---

## Weight Loading Pipeline

The engine supports various weight formats and loading mechanisms:

- **SafeTensorLoader**: Primary loader for AMX-quantized weights (INT4/INT8) and native formats (FP8/BF16) [kt-kernel/python/utils/loader.py:102-170]().
- **GGUFLoader**: Specialized loader for llamafile-based GGUF weights [kt-kernel/python/utils/loader.py:16-52]().
- **Online Quantization**: Supported for `GeneralMoEWrapper` via `load_weights_from_tensors()` which quantizes FP16/BF16 tensors to INT4/INT8 at runtime.

**NUMA Sharding**: Weights can be sharded across NUMA nodes for multi-socket systems to maximize memory bandwidth [kt-kernel/python/utils/loader.py:175-189]().

**Sources:** [kt-kernel/python/utils/loader.py:1-200](), [kt-kernel/python/utils/amx.py:145-146]()

---

## SGLang Integration

kt-kernel integrates with SGLang to provide high-performance CPU expert execution for production serving.

**Key Parameters**:
- `--kt-method`: Selects the backend (e.g., `AMXINT8`, `LLAMAFILE`) [kt-kernel/README.md:183]().
- `--kt-cpuinfer`: Sets the number of CPU inference threads [kt-kernel/README.md:185]().
- `--kt-threadpool-count`: Sets the number of NUMA thread pools [kt-kernel/README.md:186]().
- `--kt-num-gpu-experts`: Configures the number of experts to remain on GPU [kt-kernel/README.md:187]().
- `--kt-max-deferred-experts-per-token`: Configures pipelining depth [kt-kernel/README.md:188]().

**Sources:** [kt-kernel/README.md:109-191]()

---

## CI/CD and Distribution

### PyPI Release Pipeline

The project uses GitHub Actions to build and distribute multi-variant wheels.

**Workflow Highlights**:
- **Multi-Variant Build**: Builds for Python 3.11 and 3.12 with all CPU variants included in a single wheel [kt-kernel/.github/workflows/release-pypi.yml:109-122]().
- **Static CUDA**: Statically links the CUDA runtime so users do not need the CUDA toolkit installed [kt-kernel/.github/workflows/release-pypi.yml:113, 151-159]().
- **Verification**: Automates verification of CPU variants and CUDA support before publishing [kt-kernel/.github/workflows/release-pypi.yml:124-150]().

**Sources:** [.github/workflows/release-pypi.yml:76-221]()

---

