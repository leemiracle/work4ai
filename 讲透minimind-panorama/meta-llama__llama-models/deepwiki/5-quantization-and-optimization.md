<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 5 Quantization and Optimization · fetched 2026-11-26 -->

# Quantization and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3/tokenizer.py](models/llama3/tokenizer.py)
- [models/llama4/generation.py](models/llama4/generation.py)
- [models/llama4/quantization/loader.py](models/llama4/quantization/loader.py)
- [models/llama4/scripts/quantize.py](models/llama4/scripts/quantize.py)
- [models/llama4/tokenizer.py](models/llama4/tokenizer.py)
- [models/tokenizer_utils.py](models/tokenizer_utils.py)

</details>



This document covers the quantization and optimization systems in the llama-models repository, focusing on model weight quantization techniques for efficient deployment. The system supports FP8 and INT4 quantization schemes specifically designed for Mixture of Experts (MoE) models in Llama 4, enabling significant memory reduction and improved inference performance.

For information about model loading and checkpoint management, see [Model Loading and Generation](#6). For details about the Transformer architecture and MoE implementation, see [Model Architecture](#3).

## Quantization Modes

The system supports two primary quantization modes defined in the `QuantizationMode` enumeration:

| Mode | Description | Target Layers | Precision |
|------|-------------|---------------|-----------|
| `fp8_mixed` | FP8 quantization with mixed precision | MoE experts (excluding first/last layers) | 8-bit floating point |
| `int4_mixed` | INT4 quantization with BF16 activations | MoE experts + shared experts | 4-bit integer weights |

Both modes apply quantization selectively to MoE (Mixture of Experts) layers while preserving full precision for attention mechanisms and embedding layers. The `fp8_mixed` mode skips the first and last transformer layers to maintain model quality, while `int4_mixed` quantizes all MoE components including shared experts.

**Quantization Mode Selection**
```mermaid
graph TD
    Model["Transformer Model"] --> Check{"MoE Layer?"}
    Check -->|No| Skip["Skip Quantization"]
    Check -->|Yes| Mode{"Quantization Mode"}
    
    Mode --> FP8["fp8_mixed"]
    Mode --> INT4["int4_mixed"]
    
    FP8 --> FirstLast{"First/Last Layer?"}
    FirstLast -->|Yes| Skip
    FirstLast -->|No| FP8Quant["Apply FP8 Quantization"]
    
    INT4 --> INT4Quant["Apply INT4 Quantization"]
    INT4 --> SharedQuant["Quantize Shared Experts"]
    
    FP8Quant --> ExpertWeights["w1, w2, w3 Weights"]
    INT4Quant --> ExpertWeights
    SharedQuant --> SharedWeights["Shared Expert Weights"]
```

Sources: [models/llama4/quantization/loader.py:64-74](), [models/llama4/quantization/loader.py:146-153]()

## Quantization Workflow

The quantization process operates through two distinct pathways: pre-quantization of checkpoints and runtime quantization during model loading.

**Pre-Quantization Pipeline**
```mermaid
graph LR
    BF16["BF16 Checkpoint"] --> Script["ffn_quantize Script"]
    Script --> QWeights["Quantized Weights<br/>consolidated.XX.pth"]
    Script --> Scales["Scale Files<br/>fp8_scales_X.pt<br/>int4_scales_X.pt"]
    
    QWeights --> Loader["convert_to_quantized_model"]
    Scales --> Loader
    Loader --> OptModel["Optimized Model"]
    
    subgraph "Quantization Operations"
        FP8Op["fbgemm.quantize_fp8_per_row"]
        INT4Op["int4_row_quantize + pack_int4"]
    end
    
    Script --> FP8Op
    Script --> INT4Op
```

Sources: [models/llama4/scripts/quantize.py:45-62](), [models/llama4/scripts/quantize.py:143-171]()

### Pre-Quantization Process

The `ffn_quantize` function in [models/llama4/scripts/quantize.py:45-213]() handles offline quantization of model checkpoints. This process:

1. **Loads Model**: Reads BF16 checkpoint and model parameters
2. **Identifies MoE Layers**: Processes only `TransformerBlock` instances with `MoE` feed-forward networks
3. **Applies Quantization**: Uses specialized operators for weight quantization
4. **Saves Artifacts**: Produces quantized weights and separate scale files

The quantization targets three weight matrices in each MoE expert: `w1`, `w2`, and `w3`, corresponding to the SwiGLU feed-forward network components.

### Runtime Quantization

The `convert_to_quantized_model` function in [models/llama4/quantization/loader.py:46-171]() handles quantization during model loading:

```mermaid
graph TD
    LoadModel["Load BF16 Model"] --> CheckScales{"Pre-computed<br/>Scales Exist?"}
    
    CheckScales -->|Yes| LoadScales["Load Scale Files"]
    CheckScales -->|No| RuntimeQuant["Runtime Quantization"]
    
    LoadScales --> ApplyQuant["apply_quantization"]
    RuntimeQuant --> ApplyQuant
    
    ApplyQuant --> ReplaceWeights["Replace Expert Weights"]
    ReplaceWeights --> ReplaceOps["Replace Forward Methods"]
    
    ReplaceOps --> BatchedSwiGLU["experts_batched_swiglu_wrapper"]
    ReplaceOps --> SharedSwiGLU["swiglu_wrapper_no_reduce"]
    
    BatchedSwiGLU --> OptModel["Optimized Model"]
    SharedSwiGLU --> OptModel
```

Sources: [models/llama4/quantization/loader.py:77-117](), [models/llama4/quantization/loader.py:123-155]()

## MoE-Specific Optimizations

The quantization system includes specialized optimizations for Mixture of Experts architectures, replacing standard forward methods with quantized implementations.

### Expert Weight Organization

MoE expert weights undergo specific transformations during quantization:

| Original Key | Quantized Key | Transformation |
|--------------|---------------|----------------|
| `w1` | `moe_w_in_eD_F` | Transpose + Reshape |
| `w2` | `moe_w_out_eF_D` | Transpose + Reshape |
| `w3` | `moe_w_swiglu_eD_F` | Transpose + Reshape |

The weights are transposed from `(experts, dim, ff_dim)` to `(experts, ff_dim, dim)` for efficient batched operations, then reshaped to 2D format for storage compatibility.

### Optimized Forward Methods

**Batched Expert Processing**
```mermaid
graph LR
    Input["x: (e, g, D)"] --> W1["bmm_nt(x, w1)"]
    Input --> W3["bmm_nt(x, w3)"]
    
    W1 --> SiLU["F.silu()"]
    SiLU --> Multiply["* w3_out"]
    W3 --> Multiply
    
    Multiply --> W2["bmm_nt(middle, w2)"]
    W2 --> Output["Output: (e, g, D)"]
    
    subgraph "experts_batched_swiglu_wrapper"
        W1
        W3
        SiLU
        Multiply
        W2
    end
```

Sources: [models/llama4/quantization/loader.py:33-44](), [models/llama4/quantization/loader.py:132]()

The `experts_batched_swiglu_wrapper` function replaces the standard MoE expert forward method, enabling efficient batched processing of multiple experts using the `bmm_nt` (batch matrix multiply, no transpose) operation from the quantization implementations.

### Shared Expert Optimization

For INT4 mixed mode, shared experts receive additional optimization through the `swiglu_wrapper_no_reduce` method:

```python
# Applied to shared experts in int4_mixed mode
moe.shared_expert.forward = swiglu_wrapper_no_reduce.__get__(moe.shared_expert)
```

This wrapper uses the `ffn_swiglu` function to efficiently compute the SwiGLU activation with quantized weights.

Sources: [models/llama4/quantization/loader.py:24-31](), [models/llama4/quantization/loader.py:148]()

## Integration with Model Loading

Quantization integrates seamlessly with the model loading process in the `Llama4.build` method. The system detects quantization modes and automatically applies the appropriate optimizations:

**Model Build Process with Quantization**
```mermaid
graph TD
    Build["Llama4.build()"] --> CheckQuant{"Quantization Mode?"}
    
    CheckQuant -->|None| StandardLoad["Standard Loading"]
    CheckQuant -->|fp8/int4_mixed| QuantLoad["Quantized Loading"]
    
    StandardLoad --> SetDefault1["torch.cuda.BFloat16Tensor"]
    QuantLoad --> SetDefault2["torch.BFloat16Tensor"]
    
    SetDefault1 --> CreateModel1["Transformer(model_args)"]
    SetDefault2 --> CreateModel2["Transformer(model_args)"]
    
    CreateModel1 --> LoadState1["model.load_state_dict()"]
    CreateModel2 --> LoadState2["model.load_state_dict()"]
    
    LoadState2 --> ConvertQuant["convert_to_quantized_model()"]
    ConvertQuant --> FinalModel["Optimized Llama4"]
    LoadState1 --> FinalModel
```

Sources: [models/llama4/generation.py:89-107]()

The quantization path sets the default tensor type to CPU BFloat16 initially, loads the standard model architecture, then applies quantization optimizations before moving the final model to CUDA.

## Performance Considerations

### FBGEMM Integration

The system leverages FBGEMM for efficient quantization operations:

```python
# FP8 quantization using FBGEMM
wq, w_scale = torch.ops.fbgemm.quantize_fp8_per_row(weight)

# Batched matrix multiplication
from ...quantize_impls import bmm_nt
middle_out = bmm_nt(x, w1)  # Efficient batch MM
```

The quantization script validates FBGEMM availability and provides appropriate error messages when the optimized operators are unavailable.

Sources: [models/llama4/scripts/quantize.py:22-28](), [models/llama4/quantization/loader.py:40]()

### Memory and Compute Optimizations

**Quantization Benefits**
```mermaid
graph TB
    BF16["BF16 Weights<br/>16 bits per parameter"] --> Quant{"Quantization"}
    
    Quant --> FP8["FP8 Weights<br/>8 bits per parameter<br/>50% memory reduction"]
    Quant --> INT4["INT4 Weights<br/>4 bits per parameter<br/>75% memory reduction"]
    
    FP8 --> FP8Compute["Specialized FP8 Compute<br/>bmm_nt operations"]
    INT4 --> INT4Compute["Packed INT4 Storage<br/>int4_row_quantize"]
    
    FP8Compute --> Performance["Improved Throughput<br/>Reduced Memory Bandwidth"]
    INT4Compute --> Performance
```

The quantization system provides substantial memory savings while maintaining computational efficiency through specialized operators. The `bmm_nt` operation and packed INT4 storage formats ensure that the quantized models achieve better performance than naive implementations.

Sources: [models/llama4/quantization/loader.py:174-226](), [models/llama4/scripts/quantize.py:149-171]()

---

