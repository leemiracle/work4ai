<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · extra page Flash Attention Integration · fetched 2026-11-19 -->

# Flash Attention Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [xformers/_cpp_lib.py](xformers/_cpp_lib.py)
- [xformers/flash_attn_3/__init__.py](xformers/flash_attn_3/__init__.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/flash.py](xformers/ops/fmha/flash.py)
- [xformers/ops/fmha/flash3.py](xformers/ops/fmha/flash3.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)
- [xformers/ops/fmha/torch_attention_compat.py](xformers/ops/fmha/torch_attention_compat.py)

</details>



## Purpose and Scope

This document describes how xFormers integrates Flash Attention implementations (versions 2 and 3) as backend operators for memory-efficient attention computation. Flash Attention is a fast and memory-efficient algorithm that computes exact attention without materializing the full attention matrix.

The integration supports three modes:
1. **Flash Attention v2** - External `flash_attn` package (versions 2.7.1-2.8.4) or PyTorch fallback.
2. **Flash Attention v3** - Built directly into xFormers for Hopper (H100) GPUs.
3. **PyTorch Flash Attention** - Fallback using PyTorch's built-in implementation when external libraries are missing.

**Sources:** [xformers/ops/fmha/flash.py:1-25](), [xformers/ops/fmha/flash3.py:1-36]()

---

## Flash Attention Version Support

### Version Detection Flow

The system detects and validates Flash Attention availability at import time through a multi-stage process involving both external package checks and built-in metadata.

```mermaid
graph TB
    START["Module Import"]
    
    CHECK_V3["Check for flash_attn_3 module"]
    CHECK_V2["Check for flash_attn module"]
    CHECK_PT["Check PyTorch Flash SDP backend"]
    
    V3_XFORMERS["Built-in Flash v3<br/>(xformers.flash_attn_3._C)"]
    V3_EXTERNAL["External Flash v3<br/>(flash_attn_3._C)"]
    V2_EXTERNAL["External Flash v2<br/>(flash_attn)"]
    PT_FLASH["PyTorch Flash Attention<br/>(torch.ops.aten._flash_attention_forward)"]
    NONE["No Flash Attention"]
    
    SCHEMA_CHECK_V3{"Schema compatible?"}
    VERSION_CHECK_V2{"Version 2.7.1-2.8.4?"}
    PT_AVAILABLE{"torch.backends.cuda<br/>.is_flash_attention_available()"}
    
    START --> CHECK_V3
    CHECK_V3 -->|"Found xformers.flash_attn_3._C"| V3_XFORMERS
    CHECK_V3 -->|"Found flash_attn_3._C"| SCHEMA_CHECK_V3
    
    SCHEMA_CHECK_V3 -->|"Compatible"| V3_EXTERNAL
    SCHEMA_CHECK_V3 -->|"Incompatible"| CHECK_V2
    
    CHECK_V3 -->|"Not found"| CHECK_V2
    CHECK_V2 -->|"Found"| VERSION_CHECK_V2
    VERSION_CHECK_V2 -->|"Valid version"| V2_EXTERNAL
    VERSION_CHECK_V2 -->|"Invalid version"| CHECK_PT
    
    CHECK_V2 -->|"Not found"| CHECK_PT
    CHECK_PT --> PT_AVAILABLE
    PT_AVAILABLE -->|"Available"| PT_FLASH
    PT_AVAILABLE -->|"Not available"| NONE
```

**Sources:** [xformers/ops/fmha/flash.py:6-25](), [xformers/ops/fmha/flash3.py:5-36](), [xformers/_cpp_lib.py:41-47]()

### Flash Attention v2 Integration

Flash v2 integration typically uses an external `flash_attn` package. The system imports the CUDA extension and wraps it with custom PyTorch operators. If the library is missing or incompatible, it falls back to PyTorch's native Flash implementation.

| Component | Description | Code Location |
|-----------|-------------|---------------|
| `_flash` | Internal alias for `mslk.attention.fmha.flash` | [xformers/ops/fmha/flash.py:6-8]() |
| `xformers_flash::flash_fwd` | Custom forward operator registration | [xformers/ops/fmha/flash.py:11-17]() |
| `xformers_flash::flash_bwd` | Custom backward operator registration | [xformers/ops/fmha/flash.py:18-24]() |
| `is_pt_flash_old` | Compatibility check for older PyTorch versions | [xformers/ops/fmha/torch_attention_compat.py:8-9]() |

**Sources:** [xformers/ops/fmha/flash.py:6-25](), [xformers/ops/fmha/torch_attention_compat.py:6-10]()

### Flash Attention v3 Integration

Flash v3 is integrated into xFormers as a specialized C++ extension for Hopper GPUs. The build system manages the compilation of these kernels via `setup.py`.

```mermaid
graph LR
    SUBMODULE["third_party/flash-attention"]
    SOURCES["hopper/*.cu files"]
    
    BUILD["get_extensions()"]
    COMPILE["BuildExtension (CUDAExtension)"]
    EXTENSION["xformers.flash_attn_3._C"]
    
    OPS["torch.ops.xformers_flash3.flash_fwd"]
    WRAPPER["xformers/ops/fmha/flash3.py"]
    
    SUBMODULE --> SOURCES
    SOURCES --> BUILD
    BUILD --> COMPILE
    COMPILE --> EXTENSION
    EXTENSION --> OPS
    OPS --> WRAPPER
```

**Build Requirements:**
- CUDA version ≥ 11.4 (though 12.x is preferred for Hopper features)
- GPU architecture: SM 9.0 (H100) for full feature support
- NVCC flags include `--use_fast_math` and `-std=c++17`

**Sources:** [setup.py:118-202](), [xformers/ops/fmha/flash3.py:5-13]()

---

## Build System Integration

### Extension Compilation

The `setup.py` file handles the complex task of compiling Flash Attention and other CUDA extensions. It detects the local CUDA/HIP environment and configures `nvcc` flags accordingly.

| Feature | Logic | Source |
|---------|-------|--------|
| CUDA Version Detection | `get_cuda_version(CUDA_HOME)` | [setup.py:83-93]() |
| Build Type | `XFORMERS_BUILD_TYPE` (Debug/Release) | [setup.py:39-54]() |
| Flash v3 Sources | Included via `source_cuda` glob | [setup.py:122-134]() |
| Parallel Compilation | `--threads 4` for NVCC | [setup.py:206-211]() |

**Sources:** [setup.py:39-54](), [setup.py:83-93](), [setup.py:118-211]()

### Architecture Detection

The build system parses target architectures to ensure kernels are compiled for the correct hardware. This is primarily controlled via the `TORCH_CUDA_ARCH_LIST` environment variable or local device detection.

**Sources:** [setup.py:173-182]()

---

## Operator Implementation

### Custom Operator Registration

Both Flash v2 and v3 use PyTorch's `torch.library.custom_op` API to register CUDA operators. This registration allows the operators to be recognized by the PyTorch dispatcher and `torch.compile`.

```mermaid
graph TB
    subgraph "Flash v2 Operators"
        V2_FWD["xformers_flash::flash_fwd"]
        V2_BWD["xformers_flash::flash_bwd"]
    end
    
    subgraph "Flash v3 Operators"
        V3_FWD["xformers_flash3::flash_fwd"]
        V3_BWD["xformers_flash3::flash_bwd"]
        V3_FLOPS["register_flop_formula"]
    end
    
    V2_FWD_INIT["_flash._flash_fwd._init_fn"]
    V3_FWD_INIT["_flash3.mha_fwd._init_fn"]
    
    V2_FWD --> V2_FWD_INIT
    V3_FWD --> V3_FWD_INIT
```

**Sources:** [xformers/ops/fmha/flash.py:10-24](), [xformers/ops/fmha/flash3.py:16-36]()

### Forward and Backward Pass Flow

The operators handle the complex data flow between PyTorch tensors and the underlying C++ kernels.

**Flash v3 Forward:**
- Supports `FwOp_KVSplit` for optimized decoding.
- Uses `mha_fwd_fake` for meta-device support during `torch.compile` tracing.
- Registers FLOP formulas via `mha_fwd_flops` for performance analysis.

**Flash v2/v3 Backward:**
- Requires Log-Sum-Exp (LSE) from the forward pass.
- Implements `register_fake` for gradient shape inference.

**Sources:** [xformers/ops/fmha/flash.py:17-24](), [xformers/ops/fmha/flash3.py:17-36]()

---

## Dispatch and Fallback

### Priority and Availability

The dispatch system determines which Flash version to use based on hardware and software availability. Flash v3 is preferred on Hopper (SM90), while Flash v2 is the standard for Ampere (SM80).

| Condition | Selected Operator | Source |
|-----------|-------------------|--------|
| `fa3_available()` is True | `xformers.ops.fmha.flash3.FwOp` | [xformers/ops/fmha/dispatch.py:9]() |
| FA3 missing, FA2 present | `xformers.ops.fmha.flash.FwOp` | [xformers/ops/fmha/dispatch.py:7]() |
| All missing | PyTorch native fallback | [xformers/ops/fmha/torch_attention_compat.py:8-9]() |

**Sources:** [xformers/ops/fmha/dispatch.py:6-10](), [xformers/ops/fmha/torch_attention_compat.py:6-9]()

### Training and Autograd Integration

For training, xFormers provides specialized autograd wrappers that can merge attention results from different chunks, which is particularly useful for long-sequence training or memory-constrained environments.

- `memory_efficient_attention_partial_autograd`: Handles gradients for partial attention computations.
- `merge_attentions_autograd`: Combines gradients from multiple attention chunks.

**Sources:** [xformers/ops/fmha/merge_training.py:6-10](), [tests/test_fmha_merge_attentions.py:14-18]()

---

