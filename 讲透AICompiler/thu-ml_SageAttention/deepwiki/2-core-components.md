<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 2 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [sageattention/__init__.py](sageattention/__init__.py)
- [sageattention/core.py](sageattention/core.py)

</details>



This document describes the fundamental architectural components that comprise the SageAttention system. It covers the main dispatch mechanisms, backend detection systems, implementation variants, and build infrastructure that work together to provide optimized attention computation across different GPU architectures.

For detailed information about the public API functions, see [SageAttention API](#2.1). For specifics on how kernels are selected and dispatched, see [Kernel Dispatch System](#2.2). For quantization implementation details, see [Quantization System](#2.3). For the latest Blackwell-specific optimizations, see [SageAttention3 (Blackwell FP4)](#2.4).

## System Architecture Overview

The SageAttention system is built around a modular architecture that automatically selects optimal implementations based on the target GPU architecture. The core components work together to provide a unified interface while leveraging architecture-specific optimizations.

```mermaid
graph TB
    subgraph "Core Dispatch Layer"
        MAIN_API["sageattn()"]
        ARCH_DETECT["get_cuda_arch_versions()"]
        CAPABILITY_FLAGS["SM80_ENABLED, SM89_ENABLED, SM90_ENABLED"]
    end
    
    subgraph "Implementation Backends"
        TRITON_IMPL["sageattn_qk_int8_pv_fp16_triton()"]
        SM80_IMPL["sageattn_qk_int8_pv_fp16_cuda()"]
        SM89_IMPL["sageattn_qk_int8_pv_fp8_cuda()"]
        SM90_IMPL["sageattn_qk_int8_pv_fp8_cuda_sm90()"]
        VARLEN_IMPL["sageattn_varlen()"]
    end
    
    subgraph "CUDA Extensions"
        SM80_EXT["_qattn_sm80"]
        SM89_EXT["_qattn_sm89"] 
        SM90_EXT["_qattn_sm90"]
        FUSED_EXT["_fused"]
    end
    
    subgraph "Triton Kernels"
        TRITON_QUANT["per_block_int8_triton"]
        TRITON_ATTN["attn_qk_int8_per_block"]
        TRITON_CAUSAL["attn_qk_int8_per_block_causal"]
    end
    
    subgraph "Quantization System"
        QUANT_CUDA["per_block_int8_cuda, per_warp_int8_cuda"]
        QUANT_UTILS["sub_mean, per_channel_fp8"]
    end
    
    MAIN_API --> ARCH_DETECT
    ARCH_DETECT --> CAPABILITY_FLAGS
    MAIN_API --> TRITON_IMPL
    MAIN_API --> SM80_IMPL
    MAIN_API --> SM89_IMPL
    MAIN_API --> SM90_IMPL
    
    SM80_IMPL --> SM80_EXT
    SM89_IMPL --> SM89_EXT
    SM90_IMPL --> SM90_EXT
    
    TRITON_IMPL --> TRITON_QUANT
    TRITON_IMPL --> TRITON_ATTN
    TRITON_IMPL --> TRITON_CAUSAL
    
    SM80_IMPL --> QUANT_CUDA
    SM89_IMPL --> QUANT_CUDA
    SM90_IMPL --> QUANT_CUDA
    
    TRITON_IMPL --> QUANT_UTILS
    SM80_IMPL --> QUANT_UTILS
    SM89_IMPL --> QUANT_UTILS
    SM90_IMPL --> QUANT_UTILS
```

**Sources:** [sageattention/core.py:20-51](), [sageattention/core.py:79-157]()

## Main Dispatch System

The central dispatch system provides a unified entry point that automatically selects the optimal backend implementation based on the detected GPU architecture. The system uses runtime capability detection to route calls to the most appropriate kernel implementation.

| Component | Function | Location |
|-----------|----------|----------|
| Primary API | `sageattn()` | [sageattention/core.py:79-157]() |
| Architecture Detection | `get_cuda_arch_versions()` | [sageattention/core.py:71-76]() |
| CUDA Version Detection | `get_cuda_version()` | [sageattention/core.py:59-68]() |

The main dispatch logic follows this pattern:

```mermaid
graph TD
    ENTRY["sageattn(q, k, v, ...)"] --> GET_ARCH["arch = get_cuda_arch_versions()[q.device.index]"]
    GET_ARCH --> ARCH_SWITCH{"Architecture Switch"}
    
    ARCH_SWITCH -->|"sm80"| SM80_CALL["sageattn_qk_int8_pv_fp16_cuda()"]
    ARCH_SWITCH -->|"sm86"| TRITON_CALL["sageattn_qk_int8_pv_fp16_triton()"]
    ARCH_SWITCH -->|"sm89"| SM89_CALL["sageattn_qk_int8_pv_fp8_cuda()"]
    ARCH_SWITCH -->|"sm90"| SM90_CALL["sageattn_qk_int8_pv_fp8_cuda_sm90()"]
    ARCH_SWITCH -->|"sm120"| SM120_CALL["sageattn_qk_int8_pv_fp8_cuda() with per_warp"]
    ARCH_SWITCH -->|"other"| ERROR["ValueError: Unsupported CUDA architecture"]
    
    SM80_CALL --> RESULT["Return output tensor(s)"]
    TRITON_CALL --> RESULT
    SM89_CALL --> RESULT
    SM90_CALL --> RESULT
    SM120_CALL --> RESULT
```

**Sources:** [sageattention/core.py:143-157]()

## Backend Availability Detection

The system dynamically detects which CUDA extensions are available at runtime through a series of import attempts. This allows the library to gracefully handle missing extensions and fallback to alternative implementations.

```mermaid
graph LR
    subgraph "Extension Import Attempts"
        IMPORT_SM80["try: from . import sm80_compile"]
        IMPORT_SM89["try: from . import sm89_compile"]
        IMPORT_SM90["try: from . import sm90_compile"]
    end
    
    subgraph "Capability Flags"
        FLAG_SM80["SM80_ENABLED = True/False"]
        FLAG_SM89["SM89_ENABLED = True/False"]
        FLAG_SM90["SM90_ENABLED = True/False"]
    end
    
    subgraph "Runtime Usage"
        CALL_SM80["sageattn_qk_int8_pv_fp16_cuda"]
        CALL_SM89["sageattn_qk_int8_pv_fp8_cuda"] 
        CALL_SM90["sageattn_qk_int8_pv_fp8_cuda_sm90"]
    end
    
    IMPORT_SM80 --> FLAG_SM80
    IMPORT_SM89 --> FLAG_SM89
    IMPORT_SM90 --> FLAG_SM90
    
    FLAG_SM80 -.-> CALL_SM80
    FLAG_SM89 -.-> CALL_SM89
    FLAG_SM90 -.-> CALL_SM90
```

**Sources:** [sageattention/core.py:29-45]()

## Implementation Backend Components

The system provides multiple backend implementations tailored for different GPU architectures and use cases. Each backend optimizes for specific hardware capabilities and precision requirements.

| Backend | Target Architecture | Precision | Key Features |
|---------|-------------------|-----------|--------------|
| `sageattn_qk_int8_pv_fp16_triton` | SM86 (Ampere/Ada) | INT8 QK, FP16 PV | Cross-platform Triton implementation |
| `sageattn_qk_int8_pv_fp16_cuda` | SM80 (Ampere) | INT8 QK, FP16 PV | Optimized CUDA with FP32 accumulation |
| `sageattn_qk_int8_pv_fp8_cuda` | SM89 (Ada/Blackwell) | INT8 QK, FP8 PV | FP8 value processing with efficient accumulation |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | SM90 (Hopper) | INT8 QK, FP8 PV | WGMMA instruction optimization |
| `sageattn_varlen` | All | INT8 QK, FP16 PV | Variable-length sequence support |

Each backend implementation follows a consistent pattern:

```mermaid
graph TD
    INPUT["Input Validation"] --> PADDING["Head Dimension Padding"]
    PADDING --> SMOOTH["Optional K/V Smoothing"]
    SMOOTH --> QUANTIZE["Quantization (per_block/per_warp/per_thread)"]
    QUANTIZE --> KERNEL["Architecture-Specific Kernel Call"]
    KERNEL --> OUTPUT["Output Trimming & LSE Calculation"]
```

**Sources:** [sageattention/core.py:160-317](), [sageattention/core.py:320-434](), [sageattention/core.py:437-610](), [sageattention/core.py:613-794](), [sageattention/core.py:797-955]()

## Component Interaction Patterns

The core components interact through well-defined interfaces that maintain modularity while enabling efficient dispatch. The system uses a layered approach where higher-level components delegate to lower-level implementations based on runtime conditions.

### Import and Initialization Flow

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant CORE as "sageattention.core"
    participant EXT as "CUDA Extensions"
    participant TRITON as "Triton Kernels"
    
    USER->>CORE: import sageattention
    CORE->>EXT: try import sm80/89/90_compile
    EXT-->>CORE: Success/Failure -> Set capability flags
    CORE->>TRITON: import triton kernels
    TRITON-->>CORE: Import quantization and attention kernels
    
    USER->>CORE: sageattn(q, k, v, ...)
    CORE->>CORE: get_cuda_arch_versions()
    CORE->>CORE: Select backend based on architecture
    CORE->>EXT: Call architecture-specific implementation
    EXT-->>CORE: Return attention output
    CORE-->>USER: Return result
```

### Fallback Mechanism

When specialized CUDA extensions are not preferred for specific architectures, the system defaults to Triton or broader CUDA kernels:

| Condition | Primary Backend | Fallback/Alternative |
|-----------|----------------|------------------|
| SM80 (A100) | `sageattn_qk_int8_pv_fp16_cuda` | Triton kernels |
| SM86 (RTX 30) | `sageattn_qk_int8_pv_fp16_triton` | Standard Triton flow |
| SM89 (RTX 40) | `sageattn_qk_int8_pv_fp8_cuda` | Triton kernels |
| SM120 (B200) | `sageattn_qk_int8_pv_fp8_cuda` | Uses `per_warp` quantization |

**Sources:** [sageattention/core.py:144-155](), [sageattention/core.py:20-25]()

---

