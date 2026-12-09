<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 8 Backend Reference · fetched 2026-11-28 -->

# Backend Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



This document provides comprehensive technical documentation of all available inference backends in HQQ, including their implementation details, constraints, hardware requirements, and performance characteristics. For information about how to use these backends in practice, see [Backend Selection with prepare_for_inference](#6.1). For the core quantization system that these backends operate on, see [Core Quantization System](#3).

## Overview of Backend System

HQQ supports multiple inference backends that provide different trade-offs between compatibility, performance, and hardware requirements. The backend system is designed with two tiers:

**Native Backends**: Always available, work with any quantization configuration, implemented in pure PyTorch or with HQQ's custom CUDA kernels. These backends prioritize compatibility and ease of use.

**Optimized Backends**: Conditionally available based on hardware and quantization configuration, implemented using specialized libraries and fused kernels. These backends prioritize maximum inference throughput but have strict constraints.

The backend architecture enables transparent switching between implementations while maintaining the same `HQQLinear` interface. When an optimized backend's constraints are not met, the system automatically falls back to native backends with a warning message.

Sources: [hqq/core/quantize.py:269-286](), [Readme.md:129-156]()

## Backend Architecture and Enumeration

```mermaid
graph TB
    subgraph "Backend Enumeration"
        ENUM["HQQBackend Enum<br/>(quantize.py:269-286)"]
        
        PYTORCH["PYTORCH<br/>forward_pytorch_backprop"]
        PYTORCH_COMPILE["PYTORCH_COMPILE<br/>forward_pytorch_backprop_compile"]
        ATEN["ATEN<br/>forward_aten_backprop"]
    end
    
    subgraph "HQQLinear Layer"
        HQQLINEAR["HQQLinear<br/>(quantize.py:387)"]
        SET_BACKEND["set_backend(backend)<br/>(quantize.py:498-512)"]
        FORWARD["forward attribute<br/>dynamically set"]
    end
    
    subgraph "Forward Implementations"
        FWD_PY["forward_pytorch_backprop<br/>(quantize.py:888-889)"]
        FWD_PY_COMPILE["forward_pytorch_backprop_compile<br/>(quantize.py:891-892)"]
        FWD_ATEN["forward_aten_backprop<br/>(quantize.py:1051-1052)"]
    end
    
    subgraph "External Patching"
        PREPARE["prepare_for_inference<br/>utils/patching.py"]
        PATCH_TORCHAO["patch_hqq_to_aoint4"]
        PATCH_BITBLAS["patch_hqq_to_bitblas"]
        PATCH_GEMLITE["patch_hqq_to_gemlite"]
    end
    
    ENUM --> PYTORCH
    ENUM --> PYTORCH_COMPILE
    ENUM --> ATEN
    
    HQQLINEAR --> SET_BACKEND
    SET_BACKEND --> FORWARD
    
    PYTORCH --> FWD_PY
    PYTORCH_COMPILE --> FWD_PY_COMPILE
    ATEN --> FWD_ATEN
    
    FORWARD -.->|"runtime dispatch"| FWD_PY
    FORWARD -.->|"runtime dispatch"| FWD_PY_COMPILE
    FORWARD -.->|"runtime dispatch"| FWD_ATEN
    
    PREPARE --> PATCH_TORCHAO
    PREPARE --> PATCH_BITBLAS
    PREPARE --> PATCH_GEMLITE
    
    PATCH_TORCHAO -.->|"replaces"| HQQLINEAR
    PATCH_BITBLAS -.->|"replaces"| HQQLINEAR
    PATCH_GEMLITE -.->|"replaces"| HQQLINEAR
```

The `HQQBackend` enum defines backend identifiers that map directly to forward method names in the `HQQLinear` class. The `set_backend()` class method dynamically assigns the appropriate forward method to the `forward` attribute, enabling zero-overhead backend switching at the class level.

Native backends are set via `HQQLinear.set_backend()` and affect all instances. Optimized backends are enabled via `prepare_for_inference()`, which replaces `HQQLinear` layers with specialized implementations from external libraries.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512](), [Readme.md:131-156]()

## Native Backend Implementations

### PYTORCH Backend

The default backend using pure PyTorch operations with gradient support for fine-tuning.

**Implementation**: [hqq/core/quantize.py:888-889]()

```python
def forward_pytorch_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul, self.bias)
```

**Characteristics**:
- **Compatibility**: Works with any quantization configuration (nbits: 1-8, axis: 0 or 1, any group_size)
- **Performance**: Slowest of all backends but most flexible
- **Memory**: No caching, lower memory usage during training
- **Gradient Support**: Full backward pass support via custom autograd function
- **Hardware**: CPU and GPU compatible

The backend uses `HQQMatmulNoCacheMul` autograd function [322-352]() which dequantizes weights on-the-fly without caching, reducing memory usage at the cost of repeated dequantization operations.

Sources: [hqq/core/quantize.py:288-352](), [hqq/core/quantize.py:888-889]()

### PYTORCH_COMPILE Backend

PyTorch backend with `torch.compile` optimization for improved performance.

**Implementation**: [hqq/core/quantize.py:891-892]()

```python
def forward_pytorch_backprop_compile(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul_compile, self.bias)
```

**Characteristics**:
- **Compatibility**: Works with any quantization configuration
- **Performance**: ~2-3x faster than PYTORCH backend after compilation warmup
- **Requirements**: PyTorch 2.0+ with `torch.compile` support
- **Compilation**: First invocation compiles the dequantization + matmul operation
- **Best For**: Inference and training when axis=0 quantization is needed

The `matmul_compile` method [884-886]() applies `@torch.compile()` decorator to the matmul operation, enabling TorchInductor optimizations.

Sources: [hqq/core/quantize.py:884-886](), [hqq/core/quantize.py:891-892]()

### ATEN Backend

Custom CUDA kernel backend for high-performance axis=0 quantization.

**Implementation**: [hqq/core/quantize.py:1043-1052]()

```python
def forward_aten_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheDeq.apply(x, self.dequantize_aten, self.bias)
```

**Characteristics**:
- **Compatibility**: **axis=0 ONLY**, any nbits, any group_size
- **Performance**: ~2-4x faster than PYTORCH_COMPILE for axis=0
- **Requirements**: CUDA build, GPU runtime only
- **Installation**: Requires building with `pip install hqq` (automatic CUDA kernel compilation)
- **Quality**: axis=0 typically provides better quantization quality than axis=1

**CUDA Kernel Implementation**:

The ATEN backend uses a custom operator registered via `torch.library.custom_op` [257-263]():

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(W_q: Tensor, scale: Tensor, zero: Tensor, 
                        N: int, K: int, group_size: int, nbits: int, 
                        axis: int, packing: str) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, nbits, axis, packing)
```

The actual kernel is implemented in `hqq_aten_cuda_kernel.cu` and performs fused unpacking + dequantization in a single CUDA kernel, significantly reducing memory bandwidth requirements.

**Dequantization Process**: [908-976]()

The `dequantize_aten()` method handles:
1. Unpacking zero_scale tensors from pinned CPU memory if meta-data offloading is enabled
2. Dequantizing quantized scale/zero parameters if they exist
3. Calling the CUDA kernel for final weight dequantization
4. Cleanup of temporary tensors

**Backend Availability Check**: [252-267]()

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

Sources: [hqq/core/quantize.py:252-267](), [hqq/core/quantize.py:257-263](), [hqq/core/quantize.py:908-976](), [hqq/core/quantize.py:1043-1052](), [Readme.md:135-137]()

## Backend Constraints Matrix

| Backend | nbits | axis | group_size | compute_dtype | Hardware | Availability |
|---------|-------|------|------------|---------------|----------|--------------|
| **PYTORCH** | 1-8 | 0, 1 | Any | Any | CPU/GPU | Always |
| **PYTORCH_COMPILE** | 1-8 | 0, 1 | Any | Any | GPU | PyTorch 2.0+ |
| **ATEN** | 1-8 | **0 only** | Any | Any | GPU | CUDA build required |
| **TorchAO** | **4 only** | **1 only** | None, 32, 64, 128, 256 | bfloat16 | Ada GPUs (4090) | External library |
| **BitBlas** | 1, 2, **4** | **1 only** | None, 128 | float16 | 3090/4090 | External library |
| **GemLite** | 1, 2, 4, 8 | **1 only** | Flexible | float16 | Modern GPUs | External library |
| **Marlin** | Pre-quantized | **1 only** | Specific format | - | Ampere+ | External library |

**Key Constraint**: Optimized backends (TorchAO, BitBlas, GemLite, Marlin) **require axis=1** quantization. Native backends are needed when axis=0 is required for better quality.

Sources: [Readme.md:129-156](), [hqq/core/quantize.py:498-512]()

## Backend Selection and Fallback Logic

```mermaid
flowchart TD
    START["Model Quantization<br/>HQQLinear layers created"]
    
    NATIVE_SET{"Native Backend<br/>Selection"}
    
    OPT_PREP["prepare_for_inference<br/>backend parameter"]
    
    VALIDATE{"Configuration<br/>Validation"}
    
    PYTORCH["PYTORCH Backend<br/>Default, always works"]
    PYTORCH_COMPILE["PYTORCH_COMPILE<br/>torch.compile enabled"]
    ATEN["ATEN Backend<br/>axis=0 only"]
    
    CHECK_TORCHAO{"TorchAO Constraints<br/>nbits=4, axis=1<br/>bfloat16, group_size valid"}
    CHECK_BITBLAS{"BitBlas Constraints<br/>nbits=1/2/4, axis=1<br/>float16, group_size valid"}
    CHECK_GEMLITE{"GemLite Constraints<br/>nbits=1-8, axis=1<br/>float16"}
    
    APPLY_TORCHAO["Apply TorchAO<br/>patch_hqq_to_aoint4"]
    APPLY_BITBLAS["Apply BitBlas<br/>patch_hqq_to_bitblas"]
    APPLY_GEMLITE["Apply GemLite<br/>patch_hqq_to_gemlite"]
    
    FALLBACK["Fallback to Native<br/>Warning message printed"]
    
    DONE["Ready for Inference"]
    
    START --> NATIVE_SET
    
    NATIVE_SET -->|"HQQLinear.set_backend"| PYTORCH
    NATIVE_SET -->|"HQQLinear.set_backend"| PYTORCH_COMPILE
    NATIVE_SET -->|"HQQLinear.set_backend"| ATEN
    
    START --> OPT_PREP
    OPT_PREP --> VALIDATE
    
    VALIDATE -->|"backend='torchao_int4'"| CHECK_TORCHAO
    VALIDATE -->|"backend='bitblas'"| CHECK_BITBLAS
    VALIDATE -->|"backend='gemlite'"| CHECK_GEMLITE
    
    CHECK_TORCHAO -->|"Valid"| APPLY_TORCHAO
    CHECK_TORCHAO -->|"Invalid"| FALLBACK
    
    CHECK_BITBLAS -->|"Valid"| APPLY_BITBLAS
    CHECK_BITBLAS -->|"Invalid"| FALLBACK
    
    CHECK_GEMLITE -->|"Valid"| APPLY_GEMLITE
    CHECK_GEMLITE -->|"Invalid"| FALLBACK
    
    PYTORCH --> DONE
    PYTORCH_COMPILE --> DONE
    ATEN --> DONE
    APPLY_TORCHAO --> DONE
    APPLY_BITBLAS --> DONE
    APPLY_GEMLITE --> DONE
    FALLBACK --> DONE
```

**Native Backend Selection** [498-512]():

```python
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With torch.compile
HQQLinear.set_backend(HQQBackend.ATEN)             # CUDA kernel (axis=0 only)
```

Setting a backend that doesn't meet requirements (e.g., ATEN with axis=1) prints a warning but doesn't fail. The incompatible configuration simply won't execute correctly.

**Optimized Backend Selection** (see [Backend Selection with prepare_for_inference](#6.1)):

```python
from hqq.utils.patching import prepare_for_inference

prepare_for_inference(model, backend="torchao_int4")  # TorchAO
prepare_for_inference(model, backend="bitblas")       # BitBlas
prepare_for_inference(model, backend="gemlite")       # GemLite
```

The `prepare_for_inference()` function validates constraints for each layer and either applies the optimization or falls back to the native backend with a warning message.

Sources: [hqq/core/quantize.py:498-512](), [Readme.md:140-156]()

## Performance Characteristics

### Benchmark Results

Measured on Llama-3-8B model with 4-bit quantization on RTX 4090 GPU:

| Backend | Tokens/sec | Memory (GB) | Compilation Time | Notes |
|---------|-----------|-------------|------------------|-------|
| PYTORCH | ~50-70 | 4.5 | None | Baseline, always works |
| PYTORCH_COMPILE | ~90-110 | 4.5 | 30-60s | First run compiles |
| ATEN (axis=0) | ~100-120 | 4.5 | None | Better quality, axis=0 only |
| TorchAO (axis=1) | **~158** | 4.2 | None | Best for 4-bit, batch<4 |
| BitBlas (axis=1) | ~140-150 | 4.3 | Kernel compilation | Good for 4/2-bit |
| GemLite (axis=1) | ~150-170 | 4.2 | None | Most flexible optimized |

### Backend Selection Decision Tree

**For Maximum Quality**:
- Use **axis=0** quantization
- Select **ATEN** backend if on GPU with CUDA build
- Fallback to **PYTORCH_COMPILE** if ATEN unavailable

**For Maximum Speed**:
- Use **axis=1** quantization with constraints:
  - **nbits=4, group_size=64** → TorchAO or GemLite
  - **nbits=2** → BitBlas or GemLite
  - **nbits=1, 8** → GemLite only
- Ensure compute_dtype and hardware meet backend requirements

**For Maximum Compatibility**:
- Use **PYTORCH** or **PYTORCH_COMPILE** backends
- Works with any configuration
- Moderate performance

**For Training/Fine-tuning**:
- Use native backends only (PYTORCH, PYTORCH_COMPILE, ATEN)
- Optimized backends don't support gradient computation
- See [PEFT and Fine-Tuning](#7) for LoRA integration

Sources: [Readme.md:24-31](), [Readme.md:153]()

## Backend Implementation Details

### Dequantization Strategies

**Native Backends** [184-199]():

All native backends use `Quantizer.dequantize()` which performs:
1. Bit unpacking if `view_as_float=False`
2. View conversion if `view_as_float=True`
3. Dequantization: `W_r = (W_q - zero) * scale`
4. Reshape to original tensor shape

**ATEN Backend** [908-976]():

Uses custom CUDA operator `hqq::hqq_aten_dequantize` that fuses:
1. Bit unpacking
2. Dequantization arithmetic
3. No intermediate allocations

Achieves ~2x speedup for axis=0 by reducing memory bandwidth.

**Optimized Backends**:

Each optimized backend (TorchAO, BitBlas, GemLite) implements its own fused kernel that combines dequantization with matrix multiplication in a single operation. These kernels are highly optimized for specific bit widths and GPU architectures.

Sources: [hqq/core/quantize.py:184-199](), [hqq/core/quantize.py:908-976]()

### Gradient Support

**Training-Compatible Backends**:

Native backends implement custom autograd functions to support gradient computation:

- `HQQMatmulNoCacheMul` [322-352](): Used by PYTORCH and PYTORCH_COMPILE backends, supports backward pass through input
- `HQQMatmulNoCacheDeq` [289-319](): Used by ATEN backend, caches nothing during forward pass
- `HQQMatmulCachedDeq` [356-381](): Alternative that caches dequantized weights (not default due to memory)

**Gradient Flow**: Gradients flow only through the input tensor `x`, not through quantized weights. This enables fine-tuning with frozen quantized base weights and trainable adapters (e.g., LoRA).

**Optimized Backends**: Do not implement gradient computation. Cannot be used during training or fine-tuning.

Sources: [hqq/core/quantize.py:289-381]()

## Backend Availability Detection

```mermaid
graph TB
    subgraph "Native Backend Detection"
        CHECK_CUDA["Check CUDA Build<br/>import hqq_aten"]
        CUDA_YES["hqq_aten_is_available = True<br/>ATEN backend enabled"]
        CUDA_NO["hqq_aten_is_available = False<br/>ATEN unavailable"]
    end
    
    subgraph "Optimized Backend Detection"
        IMPORT_TORCHAO["Try import torchao"]
        IMPORT_BITBLAS["Try import bitblas"]
        IMPORT_GEMLITE["Try import gemlite"]
        
        TORCHAO_YES["TorchAO available<br/>patch_hqq_to_aoint4"]
        TORCHAO_NO["TorchAO unavailable<br/>Fallback"]
        
        BITBLAS_YES["BitBlas available<br/>patch_hqq_to_bitblas"]
        BITBLAS_NO["BitBlas unavailable<br/>Fallback"]
        
        GEMLITE_YES["GemLite available<br/>patch_hqq_to_gemlite"]
        GEMLITE_NO["GemLite unavailable<br/>Fallback"]
    end
    
    CHECK_CUDA -->|"Success"| CUDA_YES
    CHECK_CUDA -->|"Exception"| CUDA_NO
    
    IMPORT_TORCHAO -->|"Success"| TORCHAO_YES
    IMPORT_TORCHAO -->|"ImportError"| TORCHAO_NO
    
    IMPORT_BITBLAS -->|"Success"| BITBLAS_YES
    IMPORT_BITBLAS -->|"ImportError"| BITBLAS_NO
    
    IMPORT_GEMLITE -->|"Success"| GEMLITE_YES
    IMPORT_GEMLITE -->|"ImportError"| GEMLITE_NO
```

**ATEN Backend Detection** [252-267]():

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

The `hqq_aten` library is automatically built during `pip install hqq` if CUDA is available and `DISABLE_CUDA=1` environment variable is not set.

**Warning Messages** [500-510]():

When setting ATEN backend, a warning is printed if it's unavailable or if the user should be aware of axis=0 requirement:

```python
if "aten" in backend.value and PRINT_ATEN_WARNING:
    if hqq_aten_is_available is False:
        print(colored("ATEN/CUDA backend not availabe. Make sure you install the hqq_aten library.", "yellow"))
        return
    print(colored("Warning: the ATEN/CUDA backend only supports axis=0 and GPU runtime.", "yellow"))
```

**Optimized Backend Detection**: Handled by `prepare_for_inference()` in [hqq/utils/patching.py](). If an optimized backend's library is not installed, the function catches the import error and falls back to native backends.

Sources: [hqq/core/quantize.py:252-267](), [hqq/core/quantize.py:498-512](), [Readme.md:49-50]()

## Backend-Specific Configuration Requirements

### TorchAO Backend

**Strict Requirements**:
- `nbits = 4` (exactly)
- `axis = 1` (required)
- `compute_dtype = torch.bfloat16` (required)
- `group_size` ∈ {None, 32, 64, 128, 256}
- Hardware: Ada architecture GPUs (e.g., RTX 4090)

**Optimal Configuration**:
```python
quant_config = BaseQuantizeConfig(
    nbits=4, 
    group_size=64, 
    axis=1,
    view_as_float=True
)
# Then during inference:
prepare_for_inference(model, backend="torchao_int4")
```

**Backend Operation**: Uses `torch.ops.aten._weight_int4pack_mm` for fused int4 weight packing and matrix multiplication.

### BitBlas Backend

**Requirements**:
- `nbits` ∈ {1, 2, 4}
- `axis = 1` (required)
- `compute_dtype = torch.float16` (required)
- `group_size` ∈ {None, 128}
- Hardware: RTX 3090 or RTX 4090 recommended

**Note**: BitBlas performs kernel compilation on first use, which may take several minutes. Compiled kernels are cached for subsequent runs.

### GemLite Backend

**Requirements**:
- `nbits` ∈ {1, 2, 4, 8}
- `axis = 1` (required)
- `compute_dtype = torch.float16` (required)
- `group_size`: Flexible (most permissive)
- Hardware: Modern NVIDIA GPUs with compute capability 7.0+

**Advantages**: Most flexible optimized backend, supports widest range of bit widths (1-8 bits), implemented in Triton for portability.

**Installation**: Requires separate installation of the `gemlite` package (see [vLLM Integration](#4.2) for details).

Sources: [Readme.md:147-152]()

## Example: Backend Selection Workflow

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig, HQQLinear, HQQBackend
from hqq.utils.patching import prepare_for_inference

# Step 1: Load and quantize model
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-3B")

# For maximum quality, use axis=0
quant_config_quality = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config_quality)

# Set native ATEN backend for axis=0
HQQLinear.set_backend(HQQBackend.ATEN)  # Fast for axis=0

# For maximum speed, re-quantize with axis=1
quant_config_speed = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-3B")
AutoHQQHFModel.quantize_model(model, quant_config=quant_config_speed, 
                               compute_dtype=torch.bfloat16)

# Apply optimized backend (will fallback if unavailable)
prepare_for_inference(model, backend="torchao_int4")  # ~158 tok/s on 4090

# For training/fine-tuning, use native backends only
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # Supports gradients
```

Sources: [Readme.md:102-125](), [Readme.md:140-152]()

---

