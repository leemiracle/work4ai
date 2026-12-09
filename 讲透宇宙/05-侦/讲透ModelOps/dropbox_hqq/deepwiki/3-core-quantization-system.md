<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 3 Core Quantization System · fetched 2026-11-28 -->

# Core Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

The Core Quantization System implements the fundamental quantization algorithms and data structures in HQQ. This system is responsible for converting full-precision weights to low-bit representations and managing the dequantization process during inference.

This page covers the architecture and workflow of the core quantization components. For detailed documentation on specific components:
- For `Quantizer` class and `HQQLinear` module APIs, see [Quantizer and HQQLinear](#3.1)
- For configuration parameters (`nbits`, `group_size`, `axis`, etc.), see [Quantization Configuration](#3.2)
- For bit-packing internals and metadata structures, see [Bit-Packing and Metadata](#3.3)
- For high-level model quantization workflows, see [Quantizing Models](#5.1)
- For backend selection and optimization, see [Backend Selection with prepare_for_inference](#6.1)

## System Overview

The core quantization system consists of three primary components:

1. **`Quantizer`** - Low-level class providing static methods for quantization and dequantization operations
2. **`HQQLinear`** - Neural network module that wraps `torch.nn.Linear` with quantized weights
3. **`BaseQuantizeConfig`** - Configuration dictionary specifying quantization parameters

The system supports 1-8 bit quantization with configurable group sizes and axes, and includes optimization algorithms to minimize quantization error.

Sources: [hqq/core/quantize.py:36-181](), [Readme.md:56-74]()

## Core Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        BaseQuantizeConfig["BaseQuantizeConfig<br/>(hqq_base_quant_config)<br/>nbits, group_size, axis"]
    end
    
    subgraph "Quantizer - Low-Level Operations"
        QuantizeMethod["Quantizer.quantize()<br/>• Calculate scale/zero<br/>• Apply optimization<br/>• Pack bits"]
        DequantizeMethod["Quantizer.dequantize()<br/>• Unpack bits<br/>• Apply scale/zero<br/>• Reshape"]
        UnpackMethod["Quantizer.unpack()<br/>• BitPack operations<br/>• Return raw values"]
        OptimizeWeights["optimize_weights_proximal<br/>• Proximal solver<br/>• Minimize error"]
    end
    
    subgraph "HQQLinear - Neural Network Module"
        HQQLinearClass["HQQLinear(nn.Module)<br/>• W_q: quantized weights<br/>• meta: scale/zero/shape<br/>• bias: optional"]
        QuantizeLayer["HQQLinear.quantize()<br/>Quantize linear layer"]
        DequantizeLayer["HQQLinear.dequantize()<br/>Reconstruct weights"]
        ForwardMethods["Forward Methods<br/>• forward_pytorch<br/>• forward_pytorch_compile<br/>• forward_aten"]
        StateDict["State Management<br/>• state_dict()<br/>• load_state_dict()<br/>• Safetensors compatible"]
    end
    
    subgraph "Backend System"
        BackendEnum["HQQBackend(Enum)<br/>• PYTORCH<br/>• PYTORCH_COMPILE<br/>• ATEN"]
        SetBackend["HQQLinear.set_backend()<br/>Select execution path"]
    end
    
    subgraph "BitPack Module"
        BitPackClass["BitPack<br/>• pack_4bit_u8<br/>• unpack_4bit_u8<br/>• pack_3bit_32<br/>• etc."]
    end
    
    BaseQuantizeConfig --> QuantizeMethod
    QuantizeMethod --> OptimizeWeights
    OptimizeWeights --> QuantizeMethod
    QuantizeMethod --> BitPackClass
    QuantizeMethod -.->|"returns W_q, meta"| HQQLinearClass
    
    HQQLinearClass --> QuantizeLayer
    QuantizeLayer --> QuantizeMethod
    HQQLinearClass --> DequantizeLayer
    DequantizeLayer --> DequantizeMethod
    DequantizeMethod --> UnpackMethod
    UnpackMethod --> BitPackClass
    
    HQQLinearClass --> ForwardMethods
    ForwardMethods --> DequantizeLayer
    HQQLinearClass --> StateDict
    
    BackendEnum --> SetBackend
    SetBackend -.->|"selects"| ForwardMethods
```

**Core Quantization Architecture**

The architecture separates concerns into distinct layers. The `Quantizer` provides stateless operations for converting tensors, while `HQQLinear` manages the quantized state as a neural network module. Configuration flows from `BaseQuantizeConfig` through the quantization process, and the backend system allows runtime selection of execution paths.

Sources: [hqq/core/quantize.py:36-387](), [hqq/core/quantize.py:1076-1155]()

## Quantization Process

The Half-Quadratic Quantization algorithm follows this mathematical process:

```mermaid
flowchart TB
    InputTensor["Input Tensor W<br/>torch.float16/bfloat16<br/>Shape: [out_features, in_features]"]
    
    Reshape["Reshape for Grouping<br/>axis=0: [group_size, -1]<br/>axis=1: [-1, group_size]"]
    
    MinMax["Calculate Min/Max<br/>_min = W.min(axis, keepdim=True)<br/>_max = W.max(axis, keepdim=True)"]
    
    ScaleZero["Compute Scale & Zero<br/>scale = (2^nbits - 1) / (_max - _min)<br/>zero = -_min * scale"]
    
    RoundZero{"round_zero?"}
    RoundZeroOp["zero = round(zero)"]
    
    OptimizeCheck{"optimize?"}
    
    ProximalOpt["optimize_weights_proximal<br/>• Iterative refinement<br/>• Minimize ||W - dequant(quant(W))||<br/>• Update scale/zero"]
    
    Quantize["Quantize<br/>W_q = round(W * scale + zero)<br/>Clamp to [0, 2^nbits - 1]"]
    
    InvertScale["Invert Scale<br/>scale = 1.0 / scale<br/>(for dequantization)"]
    
    PackBits["Pack Bits<br/>BitPack.pack_Xbit_u8(W_q)<br/>Reduce memory footprint"]
    
    ViewAsFloat{"view_as_float?"}
    ViewFloat["W_q = W_q.view(compute_dtype)<br/>Store as float32/float16"]
    
    OutputMeta["Output<br/>W_q: Packed quantized weights<br/>meta: {scale, zero, shape,<br/>nbits, group_size, axis,<br/>packing, view_as_float}"]
    
    InputTensor --> Reshape
    Reshape --> MinMax
    MinMax --> ScaleZero
    ScaleZero --> RoundZero
    RoundZero -->|Yes| RoundZeroOp
    RoundZero -->|No| OptimizeCheck
    RoundZeroOp --> OptimizeCheck
    OptimizeCheck -->|Yes| ProximalOpt
    OptimizeCheck -->|No| Quantize
    ProximalOpt --> Quantize
    Quantize --> InvertScale
    InvertScale --> PackBits
    PackBits --> ViewAsFloat
    ViewAsFloat -->|Yes| ViewFloat
    ViewAsFloat -->|No| OutputMeta
    ViewFloat --> OutputMeta
```

**Quantization Algorithm Flow**

The quantization process converts floating-point weights to low-bit integers using affine quantization: `W_q = round(W * scale + zero)`. The scale and zero parameters are computed per-group to minimize quantization error. Optional optimization via `optimize_weights_proximal` iteratively refines these parameters using a proximal gradient method.

Sources: [hqq/core/quantize.py:76-181](), [hqq/core/optimize.py:199-259]()

## Key Components

### Quantizer Class

The `Quantizer` class is a static utility class that provides low-level quantization operations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `Quantizer.quantize()` | Quantize tensor to low-bit representation | `(W_q: Tensor, meta: dict)` |
| `Quantizer.dequantize()` | Reconstruct tensor from quantized form | `W_r: Tensor` |
| `Quantizer.unpack()` | Unpack bits without dequantization | `W_unpacked: Tensor` |
| `Quantizer.cuda()` | Move quantized data to GPU | `(W_q: Tensor, meta: dict)` |
| `Quantizer.cpu()` | Move quantized data to CPU | `(W_q: Tensor, meta: dict)` |

**Supported Bit-widths**: The `Quantizer.SUPPORTED_BITS` list defines available quantization levels: `[8, 6, 5, 4, 3, 2, 1.58, 1]`. Each bit-width maps to a specific packing scheme defined in `Quantizer.bit_to_packing`.

Sources: [hqq/core/quantize.py:36-249]()

### HQQLinear Module

`HQQLinear` is a `torch.nn.Module` that replaces `torch.nn.Linear` with quantized weights:

```mermaid
graph LR
    subgraph "Initialization"
        LinearLayer["torch.nn.Linear<br/>weight: [out, in]<br/>bias: optional"]
        QuantConfig["quant_config dict<br/>weight_quant_params<br/>scale/zero_quant_params"]
        Init["HQQLinear.__init__()"]
        LinearLayer --> Init
        QuantConfig --> Init
    end
    
    subgraph "Internal State"
        Wq["W_q: nn.Parameter<br/>Packed quantized weights"]
        Meta["meta: dict<br/>scale, zero, shape<br/>nbits, group_size, axis"]
        Bias["bias: Tensor<br/>Optional bias term"]
    end
    
    subgraph "Operations"
        Forward["forward(x)<br/>Backend-specific"]
        Dequant["dequantize()<br/>Returns full-precision"]
        Matmul["matmul(x)<br/>Direct multiplication"]
        Unpack["unpack()<br/>Returns raw values"]
    end
    
    Init --> Wq
    Init --> Meta
    Init --> Bias
    
    Wq --> Forward
    Meta --> Forward
    Bias --> Forward
    
    Wq --> Dequant
    Meta --> Dequant
    
    Dequant --> Matmul
    Wq --> Unpack
```

**HQQLinear Component Structure**

The module stores quantized weights (`W_q`) as `nn.Parameter` and metadata in a dictionary. The `forward()` method dynamically dispatches to backend-specific implementations based on `HQQLinear.backend`.

Sources: [hqq/core/quantize.py:387-610]()

### BaseQuantizeConfig

The `BaseQuantizeConfig` function (aliased as `hqq_base_quant_config`) returns a configuration dictionary:

```python
{
    "weight_quant_params": {
        "nbits": int,           # 1-8 bits
        "channel_wise": bool,   # Always True
        "group_size": int,      # None or divisible by 8
        "optimize": bool,       # Enable proximal optimization
        "round_zero": bool,     # Round zero-point (recommended for 4-bit)
        "axis": int,            # 0 or 1
        "view_as_float": bool   # Store packed as float dtype
    },
    "scale_quant_params": dict or None,  # Deprecated
    "zero_quant_params": dict or None,   # Deprecated
    "offload_meta": bool                  # Deprecated
}
```

**Key Parameters**:
- `nbits`: Determines bit-width (4 recommended for balance)
- `group_size`: Number of elements sharing scale/zero (64 typical)
- `axis`: 0 gives better quality, 1 enables optimized backends
- `optimize`: Uses proximal solver to reduce error (~20 iterations)

Sources: [hqq/core/quantize.py:1076-1155](), [Readme.md:76-80]()

## Dequantization Process

```mermaid
flowchart LR
    subgraph "Input"
        Wq["W_q: Packed weights<br/>uint8/int32/float view"]
        Meta["meta: dict<br/>scale, zero, shape<br/>packing, nbits, axis"]
    end
    
    subgraph "Unpack Stage"
        ViewCheck{"view_as_float?"}
        ViewConvert["W_q = W_q.view(unpack_view_dtype)"]
        UnpackOp["BitPack.unpack_Xbit()<br/>W_r: [flattened, compute_dtype]"]
        Trim3bit["Trim for 3-bit<br/>(padding removal)"]
    end
    
    subgraph "Dequantize Stage"
        ApplyScale["(W_r - zero) * scale"]
        ReshapeOp["Reshape to original shape"]
    end
    
    subgraph "Output"
        Wr["W_r: Dequantized tensor<br/>compute_dtype<br/>Original shape"]
    end
    
    Wq --> ViewCheck
    ViewCheck -->|Yes| ViewConvert
    ViewCheck -->|No| UnpackOp
    ViewConvert --> UnpackOp
    UnpackOp --> Trim3bit
    Trim3bit --> ApplyScale
    Meta --> ApplyScale
    ApplyScale --> ReshapeOp
    ReshapeOp --> Wr
```

**Dequantization Pipeline**

Dequantization reverses the quantization process: unpacking bits, applying the affine transformation `(W_q - zero) * scale`, and reshaping to the original dimensions. The `view_as_float` mode allows packed data to be stored in floating-point format for compatibility with certain operations.

Sources: [hqq/core/quantize.py:183-199]()

## Backend System

`HQQLinear` supports multiple execution backends through the `HQQBackend` enum:

| Backend | Forward Method | Requirements | Use Case |
|---------|---------------|--------------|----------|
| `PYTORCH` | `forward_pytorch` | None | Default, any config |
| `PYTORCH_COMPILE` | `forward_pytorch_compile` | PyTorch 2.0+ | Compiled execution |
| `ATEN` | `forward_aten` | CUDA build, axis=0 | Fast custom kernels |

**Backend Selection**:
```python
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With torch.compile
HQQLinear.set_backend(HQQBackend.ATEN)             # Custom CUDA kernels
```

The backend is set as a class-level attribute and affects all `HQQLinear` instances. Each backend implements the same forward pass but with different execution strategies.

**ATEN Backend**: The ATEN backend uses custom CUDA kernels defined in `hqq_aten` for faster dequantization. It calls `hqq_aten_dequantize()` which is registered as a custom PyTorch operator. This backend only supports `axis=0` quantization.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512](), [hqq/core/quantize.py:904-1073]()

## Forward Pass Variants

```mermaid
graph TB
    subgraph "Training Mode - Backpropagation"
        TrainFwd["forward_pytorch_backprop<br/>HQQMatmulNoCacheMul.apply"]
        TrainFwdCompile["forward_pytorch_backprop_compile<br/>Compiled version"]
        TrainCache["forward_aten_backprop<br/>HQQMatmulNoCacheDeq.apply"]
    end
    
    subgraph "Inference Mode - No Gradients"
        InfPytorch["forward_pytorch<br/>torch.matmul(x, W.t())"]
        InfPytorchCompile["forward_pytorch_compile<br/>@torch.compile()"]
        InfAten["forward_aten<br/>dequantize_aten()"]
    end
    
    subgraph "Custom Autograd Functions"
        NoCache["HQQMatmulNoCacheMul<br/>• forward: matmul(x, matmul)<br/>• backward: grad via matmul"]
        NoCacheDeq["HQQMatmulNoCacheDeq<br/>• forward: matmul(x, dequantize())<br/>• backward: grad via dequantize"]
    end
    
    TrainFwd --> NoCache
    TrainFwdCompile --> NoCache
    TrainCache --> NoCacheDeq
```

**Forward Pass Architecture**

HQQ provides separate forward methods for training (with backpropagation) and inference. The training methods use custom `torch.autograd.Function` classes to avoid storing quantized weights in the computation graph. For inference, simpler implementations directly compute `matmul(x, dequantize().t())`.

Sources: [hqq/core/quantize.py:288-382](), [hqq/core/quantize.py:888-1073]()

## State Dictionary and Serialization

`HQQLinear` implements PyTorch's state dict protocol for serialization:

**State Dict Contents**:
- `W_q`: Quantized weights (as `nn.Parameter`)
- `bias`: Optional bias term
- `nbits`, `group_size`, `shape`, `axis`: Quantization metadata
- `scale`, `zero`: Dequantization parameters
- `packing`, `unpack_view_dtype`, `view_as_float`: Packing information
- `channel_wise`, `optimize`, `round_zero`: Quantization config flags
- `compute_dtype`: Target dtype for operations
- `encoded_state_dict`: Flag for safetensors compatibility

**Encoding for Safetensors**: When `encoded_state_dict=True`, the state dict encodes non-tensor types (e.g., `torch.dtype`, `int`, `bool`) as strings or tensors using `encode_safetensor_type()`. This ensures compatibility with the safetensors format which only supports tensor values.

Sources: [hqq/core/quantize.py:617-681](), [hqq/core/quantize.py:708-787]()

## Quantization Metadata Structure

The `meta` dictionary returned by `Quantizer.quantize()` contains:

| Key | Type | Description |
|-----|------|-------------|
| `scale` | `Tensor` | Dequantization scale (inverted) |
| `zero` | `Tensor` | Zero-point offset |
| `shape` | `torch.Size` | Original tensor shape |
| `nbits` | `int` | Number of bits (1-8) |
| `group_size` | `int` | Elements per quantization group |
| `axis` | `int` | Grouping axis (0 or 1) |
| `packing` | `str` | Packing scheme (e.g., "4bit_u8") |
| `unpack_view_dtype` | `torch.dtype` | Dtype for unpacking (uint8/int32) |
| `view_as_float` | `bool` | Whether packed as float |
| `compute_dtype` | `torch.dtype` | Target compute dtype |
| `quant_zero` | `bool` | Whether zero is quantized (deprecated) |
| `quant_scale` | `bool` | Whether scale is quantized (deprecated) |

The metadata is sufficient to fully reconstruct the original tensor shape and perform dequantization.

Sources: [hqq/core/quantize.py:15-32](), [hqq/core/quantize.py:153-164]()

## Integration with Model Management

The core quantization system integrates with higher-level model management through:

1. **Layer Replacement**: The `BasePatch` system identifies and replaces `torch.nn.Linear` layers with `HQQLinear` instances
2. **State Management**: `HQQLinear.state_dict()` and `load_state_dict()` enable model serialization
3. **Device Management**: `HQQLinear.cuda()` handles GPU transfers with proper metadata handling
4. **Backend Optimization**: `prepare_for_inference()` patches models to use optimized backends

For complete model quantization workflows, see [Quantizing Models](#5.1). For backend optimization, see [Backend Selection with prepare_for_inference](#6.1).

Sources: [hqq/core/quantize.py:387-610](), [hqq/core/quantize.py:515-583]()

---

