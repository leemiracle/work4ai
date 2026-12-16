<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 5 Usage and Integration · fetched 2026-11-17 -->

# Usage and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [example/README.md](example/README.md)
- [example/hunyuan_infer.py](example/hunyuan_infer.py)

</details>



This page provides practical guidance on integrating SageAttention into PyTorch models and workflows. SageAttention offers multiple integration approaches ranging from single-line drop-in replacements to custom attention processor modifications for specific model architectures.

## Overview

SageAttention can be integrated into existing models in three primary ways:

1.  **Direct API usage**: Explicit function calls with full parameter control.
2.  **Plug-and-play replacement**: Global override of PyTorch's attention function.
3.  **Custom integration**: Model-specific attention class modifications for complex architectures.

The choice of integration method depends on model architecture, level of control required, and deployment constraints. All approaches maintain accuracy while providing significant speedups (1.5-2.7x) across GPU architectures from Ampere to Blackwell.

Sources: [README.md:96-142](), [example/README.md:1-32]()

## Available APIs

SageAttention provides multiple API functions for different use cases:

| Function | Backend | Description | Recommended For |
| :--- | :--- | :--- | :--- |
| `sageattn` | Auto-selected | Automatically selects optimal kernel based on GPU | General usage, best performance-accuracy trade-off |
| `sageattn_qk_int8_pv_fp16_triton` | Triton | INT8 QK, FP16 PV | Portability across GPU architectures (SM80+) |
| `sageattn_qk_int8_pv_fp16_cuda` | CUDA | INT8 QK, FP16 PV | Ampere GPUs (A100, RTX 3090) |
| `sageattn_qk_int8_pv_fp8_cuda` | CUDA | INT8 QK, FP8 PV | Ada/Hopper GPUs (RTX 4090, H100) |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | CUDA | INT8 QK, FP8 PV, TMA/WGMMA | Hopper-specific optimization (H100) |
| `sageattn_varlen` | Triton | Variable sequence lengths | Batches with different sequence lengths |

**Note**: Setting `pv_accum_dtype="fp32+fp16"` in `sageattn_qk_int8_pv_fp8_cuda` enables **SageAttention2++** mode for maximum speed on Ada/Hopper/Blackwell.

Sources: [README.md:104-116](), [sageattention/core.py:1-100]()

### Integration Methods Overview

**Integration Method Comparison**

```mermaid
graph TB
    subgraph "Integration Methods"
        METHOD1["Method 1: Direct API"]
        METHOD2["Method 2: Global Override"]
        METHOD3["Method 3: Class Modification"]
    end
    
    subgraph "Method 1 Details"
        M1_CODE["output = sageattn(q, k, v)"]
        M1_USE["Explicit control per call"]
    end
    
    subgraph "Method 2 Details"
        M2_CODE["F.scaled_dot_product_attention = sageattn"]
        M2_USE["Automatic replacement"]
    end
    
    subgraph "Method 3 Details"
        M3_CODE["class.attn.processor = SageAttnProcessor"]
        M3_USE["Custom attention processors"]
    end
    
    METHOD1 --> M1_CODE
    METHOD1 --> M1_USE
    METHOD2 --> M2_CODE
    METHOD2 --> M2_USE
    METHOD3 --> M3_CODE
    METHOD3 --> M3_USE
    
    M1_USE --> APP1["LLMs, Custom Models"]
    M2_USE --> APP2["CogVideoX, Standard Models"]
    M3_USE --> APP3["DiT, Mochi, Flux, Wan"]
```

Sources: [README.md:118-142](), [example/README.md:1-32]()

## Basic Usage

### Direct API Calls

The `sageattn` function provides explicit control over attention computation with automatic kernel selection:

```python
from sageattention import sageattn

# Basic usage with default parameters
attn_output = sageattn(q, k, v, tensor_layout="HND", is_causal=False)

# With causal masking for autoregressive models
attn_output = sageattn(q, k, v, is_causal=True)

# With custom scaling
attn_output = sageattn(q, k, v, sm_scale=0.125)

# Return LogSumExp for Ring Attention patterns
attn_output, lse = sageattn(q, k, v, return_lse=True)
```

Sources: [README.md:96-103]()

### Input Tensor Requirements

**Tensor Shapes and Layouts**

| Layout | Shape | Description |
| :--- | :--- | :--- |
| `tensor_layout="HND"` | `(batch_size, head_num, seq_len, head_dim)` | Default layout, heads-first ordering |
| `tensor_layout="NHD"` | `(batch_size, seq_len, head_num, head_dim)` | Sequence-first ordering |

**Data Types**
*   **Input**: `FP16` or `BF16`.
*   **Output**: Returns `FP16` or `BF16` (matching input).
*   **Internal**: Uses INT8 (QK) and FP16/FP8 (PV) quantization depending on the backend.

Sources: [README.md:101-116]()

## Plug-and-Play Integration

### Global Function Replacement

The simplest integration approach is a single-line global replacement of PyTorch's attention function. This works with models that call `F.scaled_dot_product_attention` internally, such as CogVideoX.

```python
import torch.nn.functional as F
from sageattention import sageattn

# Replace PyTorch's attention globally
F.scaled_dot_product_attention = sageattn
```

Sources: [example/README.md:14-23]()

### Compatibility and Limitations
*   **Supported**: CogVideoX, WAN (via helper), and models using standard `scaled_dot_product_attention`.
*   **Unsupported**: `sageattn` does not currently support `attention_mask`. For models like **HunyuanVideo** that require masks, selective integration is needed to separate mask-free image tokens from masked text tokens.

Sources: [example/README.md:41-42](), [example/hunyuan_infer.py:6-16]()

## Advanced Integration Examples

### Custom Attention Processor (Mochi)

For models like Mochi that use custom attention processors in Diffusers, you must define a custom class that wraps `sageattn`.

```python
# example/mochi.py
from sageattention import sageattn

class MochiAttnProcessor2_0:
    def __call__(self, attn, hidden_states, encoder_hidden_states, ...):
        # ... Projection logic ...
        # Apply SageAttention to combined sequences
        attn_output = sageattn(valid_query, valid_key, valid_value, is_causal=False)
        # ... Post-processing ...
        return hidden_states, encoder_hidden_states
```

Sources: [example/mochi.py:11-147](), [example/README.md:38-42]()

### Parallel Inference with xDiT

SageAttention can be used in distributed environments (Sequence Parallelism) using the xDiT framework.

```python
# example/parallel_sageattn_cogvideo.py
from xfuser import xFuserCogVideoXPipeline
from sageattention import sageattn_qk_int8_pv_fp8_cuda

# Use SageAttention2++ in distributed pipeline
F.scaled_dot_product_attention = partial(
    sageattn_qk_int8_pv_fp8_cuda, 
    pv_accum_dtype="fp32+fp32"
)
```

Sources: [example/parallel_sageattn_cogvideo.py:1-113](), [example/run_parallel.sh:1-61]()

### Variable-Length Sequences

For batches where sequence lengths differ, use the `sageattn_varlen` API. This is common in LLM serving where prompts have different lengths.

```python
from sageattention import sageattn_varlen
# q, k, v are stacked tensors; cu_seqlens define boundaries
output = sageattn_varlen(q, k, v, cu_seqlens_q, cu_seqlens_k, max_seqlen_q, max_seqlen_k)
```

Sources: [README.md:64-65](), [README.md:116-117]()

## torch.compile Integration

SageAttention supports `torch.compile` in `non-cudagraphs` mode.

```python
pipe.transformer = torch.compile(pipe.transformer, mode="max-autotune-no-cudagraphs")
```

**Note**: `torch.compile` is generally incompatible with `enable_sequential_cpu_offload()`.

Sources: [README.md:29](), [example/README.md:34-36]()

---

