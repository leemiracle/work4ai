<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)

</details>



This document provides an overview of LlamaFactory's advanced features, specialized configurations, and optimization techniques. These topics extend beyond standard fine-tuning workflows and enable cutting-edge research, hardware-specific optimizations, and production-grade deployments.

**Scope**: This page covers the architecture and integration points for advanced features. For detailed configuration and usage:
- Hardware-specific setup and optimizations: see [Hardware Support](#9.1)
- Complete environment variable reference: see [Environment Variables and Configuration](#9.2)
- Performance tuning and acceleration techniques: see [Performance Optimization](#9.3)
- MoE model training and deployment: see [Mixture-of-Experts (MoE) Models](#9.4)
- V1 Experimental Architecture: see [V1 Architecture (Experimental)](#9.5)

For basic training configuration and standard workflows, see [Configuration System](#3) and [Training System](#6).

---

## System Architecture for Advanced Features

LlamaFactory implements a modular architecture where advanced features are conditionally activated based on configuration, environment variables, and runtime checks. The system performs early validation during argument parsing to ensure compatibility and prevent expensive failures during training.

### Hardware Abstraction Layer

The system implements a unified interface for different hardware accelerators, automatically detecting available devices and configuring appropriate memory management and computation strategies.

```mermaid
flowchart LR
    subgraph "Device Detection [src/llamafactory/extras/misc.py]"
        GetDevice["get_current_device()"]
        GetCount["get_device_count()"]
        GetTorch["get_torch_device()"]
    end
    
    subgraph "Hardware Backends"
        CUDA["CUDA<br/>is_torch_cuda_available"]
        NPU["NPU (Ascend)<br/>is_torch_npu_available"]
        XPU["XPU (Intel)<br/>is_torch_xpu_available"]
        MPS["MPS (Apple)<br/>is_torch_mps_available"]
        CPU["CPU<br/>fallback"]
    end
    
    subgraph "Hardware-Specific Logic"
        CUDAOpt["FlashAttention<br/>SDPA"]
        NPUOpt["CANN version<br/>npu.is_bf16_supported"]
        XPUOpt["XPU Device<br/>Namespace"]
        MPSOpt["MPS Device<br/>Namespace"]
    end
    
    GetDevice --> CUDA
    GetDevice --> NPU
    GetDevice --> XPU
    GetDevice --> MPS
    GetDevice --> CPU
    
    CUDA --> CUDAOpt
    NPU --> NPUOpt
    XPU --> XPUOpt
    MPS --> MPSOpt
    
    GetTorch --> TorchNS["torch.cuda / torch.npu / torch.mps"]
```

**Sources**: [src/llamafactory/extras/misc.py:144-199](), [src/llamafactory/extras/env.py:49-59]()

---

## Environment Variable Configuration System

LlamaFactory uses environment variables to control system behavior without modifying code or configuration files. This enables runtime feature toggling, debugging, and platform-specific optimizations.

### Core Environment Variables

| Variable | Usage in Code | Purpose |
|----------|---------------|---------|
| `USE_MODELSCOPE_HUB` | [src/llamafactory/__init__.py:24]() | Use ModelScope as the model/dataset hub. |
| `USE_OPENMIND_HUB` | [src/llamafactory/__init__.py:25]() | Use OpenMind as the model/dataset hub. |
| `FORCE_TORCHRUN` | [src/llamafactory/__init__.py:22]() | Force the use of `torchrun` for distributed training. |
| `DISABLE_VERSION_CHECK` | [src/llamafactory/extras/misc.py:78]() | Skips dependency version validation in `check_dependencies`. |
| `RECORD_VRAM` | [src/llamafactory/__init__.py:21]() | Enables detailed VRAM recording during execution. |

**Sources**: [src/llamafactory/__init__.py:20-26](), [src/llamafactory/extras/misc.py:76-80]()

---

## Performance Optimization Framework

LlamaFactory integrates multiple performance optimization techniques that can be combined based on hardware capabilities and model characteristics.

### Sequence Packing and Attention

Sequence packing concatenates multiple training sequences into a single batch to maximize GPU utilization. The system uses specialized utilities to manage these packed sequences for attention mechanisms like FlashAttention.

```mermaid
flowchart TD
    subgraph "Packing Logic [src/llamafactory/model/model_utils/packing.py]"
        GetSeqLen["get_seqlens_in_batch()"]
        GetUnpad["get_unpad_data()"]
    end

    subgraph "Attention Forward [src/llamafactory/model/model_utils/longlora.py]"
        LlamaFA2["llama_flash_attention_2_forward"]
        LlamaSDPA["llama_sdpa_attention_forward"]
        Shift["shift() - S2-Attn"]
    end

    Mask["attention_mask"] --> GetSeqLen
    GetSeqLen --> GetUnpad
    GetUnpad -->|"cu_seqlens / max_seqlen"| LlamaFA2
    Shift -->|"group_size_ratio"| LlamaSDPA
```

**Sources**: [src/llamafactory/model/model_utils/packing.py:50-102](), [src/llamafactory/model/model_utils/longlora.py:91-104](), [src/llamafactory/model/model_utils/longlora.py:141-151]()

### Optimization Features
- **FlashAttention-2**: Integrated via custom forward patches for models like Llama to support long-context training [src/llamafactory/model/model_utils/longlora.py:141-151]().
- **S²-Attn (LongLoRA)**: Implements shifted sparse attention by rolling hidden states across groups to handle extended contexts [src/llamafactory/model/model_utils/longlora.py:96-104]().
- **NPU Kernels**: Specialized support for Ascend NPU, including CANN version detection and BF16 support checks [src/llamafactory/extras/env.py:55-59](), [src/llamafactory/extras/misc.py:41-45]().

---

## Mixture-of-Experts (MoE) Support

LlamaFactory provides specialized handling for MoE architectures. A key challenge with MoE models is the calculation of total parameters, especially when using distributed strategies like DeepSpeed ZeRO-3 where weights might be sharded or initialized empty.

The `count_parameters` utility handles these cases by checking for `ds_numel` attributes and accounting for bitsandbytes 4-bit linear layers [src/llamafactory/extras/misc.py:117-141]().

**Sources**: [src/llamafactory/extras/misc.py:122-135]()

---

## Next Steps

- **Hardware-specific optimizations**: [Hardware Support](#9.1) covers CUDA, NPU (Ascend), ROCm, and MPS.
- **Complete environment variable reference**: [Environment Variables and Configuration](#9.2) lists all system toggles.
- **Performance tuning guide**: [Performance Optimization](#9.3) provides acceleration recipes.
- **MoE model training**: [Mixture-of-Experts (MoE) Models](#9.4) covers MoE-specific configurations.
- **V1 Experimental Architecture**: [V1 Architecture (Experimental)](#9.5) details the new plugin-based engine.

---

