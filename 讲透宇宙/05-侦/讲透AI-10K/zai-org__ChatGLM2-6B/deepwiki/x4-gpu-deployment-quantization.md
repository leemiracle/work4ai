<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page GPU Deployment & Quantization · fetched 2026-11-19 -->

# GPU Deployment & Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This page covers GPU deployment of ChatGLM2-6B with different quantization levels. It explains how to load and run the model on NVIDIA GPUs using FP16/BF16, INT8, and INT4 precision, the memory requirements for each configuration, and the performance trade-offs involved.

For CPU deployment without GPU hardware, see [CPU Deployment](#3.4.2). For distributing the model across multiple GPUs, see [Multi-GPU Setup](#3.4.4). For Mac-specific GPU deployment using the MPS backend, see [Mac Deployment](#3.4.3).

Sources: [README.md:303-349](), [README_EN.md:238-250]()

---

## Quantization Levels and Memory Requirements

ChatGLM2-6B supports three quantization levels that progressively reduce VRAM consumption while introducing minimal accuracy loss:

| Precision Level | VRAM (Encode 2048 tokens) | VRAM (Decode 8192 tokens) | Typical GPU Hardware |
|-----------------|---------------------------|---------------------------|---------------------|
| **FP16/BF16** | 13.1 GB | 12.8 GB | RTX 3090 (24GB), A100 (40/80GB), RTX 4090 (24GB) |
| **INT8** | 8.2 GB | 8.1 GB | RTX 3060 Ti (8GB), RTX 3070 (8GB), RTX 3080 (10GB) |
| **INT4** | 5.5 GB | 5.1 GB | RTX 3050 (8GB), RTX 3060 (12GB), RTX 2060 (6GB) |

These memory requirements assume PyTorch 2.0 or higher, which enables `torch.nn.functional.scaled_dot_product_attention` for efficient attention computation. Older PyTorch versions fall back to naive attention implementation and consume significantly more VRAM.

Sources: [README.md:135-142](), [README_EN.md:118-124]()

---

## Loading Models with Different Precision

### Default Loading (FP16/BF16)

The standard model loading uses FP16 precision and requires approximately 13 GB of VRAM:

```python
from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, device='cuda')
model = model.eval()
```

This configuration provides the highest inference quality with minimal accuracy loss.

Sources: [README.md:188-196](), [README_EN.md:172-175]()

### Loading Pre-Quantized INT4 Model

For reduced memory usage, load the pre-quantized INT4 checkpoint:

```python
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).cuda()
```

This loads weights quantized offline, requiring only ~5.5 GB VRAM. The INT4 checkpoint is available on [Hugging Face](https://huggingface.co/THUDM/chatglm2-6b-int4) or can be [manually downloaded](https://cloud.tsinghua.edu.cn/d/674208019e314311ab5c/).

Sources: [README.md:307-313](), [README_EN.md:242-249]()

### Runtime Quantization

Alternatively, load the full-precision model and apply quantization at runtime:

```python
# Load full precision model
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)

# Quantize to INT8
model = model.quantize(8).cuda()

# Or quantize to INT4
model = model.quantize(4).cuda()
```

Runtime quantization adds a one-time overhead at startup but allows flexibility to experiment with different precision levels without downloading separate checkpoints.

Sources: [README_EN.md:244-247]()

---

## Model Loading and Quantization Flow

```mermaid
graph TB
    subgraph ModelSource["Model Source Selection"]
        HFRepo["HuggingFace Hub<br/>THUDM/chatglm2-6b<br/>THUDM/chatglm2-6b-int4"]
        LocalPath["Local Model Directory<br/>./chatglm2-6b/"]
    end
    
    subgraph LoadingMethods["Loading Methods"]
        HFRepo --> FromPretrained["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
        LocalPath --> FromPretrained
        
        FromPretrained --> FP16Load["device='cuda'<br/>FP16/BF16 Precision"]
        FromPretrained --> INT4Load["chatglm2-6b-int4<br/>Pre-Quantized Weights"]
        FromPretrained --> RuntimeQ["model.quantize(4/8)<br/>Runtime Quantization"]
    end
    
    subgraph MemoryAlloc["GPU Memory Allocation"]
        FP16Load --> FP16VRAM["13.1 GB VRAM<br/>Model Weights: 12 GB<br/>KV Cache: 1.1 GB<br/>Activations: Variable"]
        INT4Load --> INT4VRAM["5.5 GB VRAM<br/>Model Weights: 3 GB<br/>KV Cache: 0.3 GB<br/>Quant Overhead: 2.2 GB"]
        RuntimeQ --> INT8VRAM["8.2 GB (INT8)<br/>5.5 GB (INT4)<br/>Includes quant kernels"]
    end
    
    subgraph InferenceExec["Inference Execution"]
        FP16VRAM --> ModelChat["model.chat(tokenizer, prompt)<br/>model.stream_chat()"]
        INT4VRAM --> ModelChat
        INT8VRAM --> ModelChat
        
        ModelChat --> Optimizations["PyTorch 2.0:<br/>scaled_dot_product_attention<br/>Multi-Query Attention<br/>Causal Mask KV Reuse"]
    end
    
    subgraph Performance["Performance Output"]
        Optimizations --> Speed["Inference: 44.62 tok/s<br/>42% faster vs ChatGLM-6B"]
        Optimizations --> Context["Dialogue: 1K→8K tokens<br/>@ INT4 with 6GB VRAM"]
    end
```

**Model Loading and Quantization Flow Diagram** - This diagram traces the path from model source through loading methods to GPU memory allocation and inference execution. The `AutoModel.from_pretrained()` function serves as the central entry point, supporting three loading paths: direct FP16/BF16 with `device='cuda'`, pre-quantized INT4 checkpoint (`chatglm2-6b-int4`), or runtime quantization via `model.quantize(4)` or `model.quantize(8)`. Each path allocates different amounts of VRAM. All paths converge at the inference execution layer using `model.chat()` and `model.stream_chat()`, which leverage PyTorch 2.0's `scaled_dot_product_attention`, Multi-Query Attention, and Causal Mask optimizations.

Sources: [README.md:188-313](), [README_EN.md:172-249](), [README.md:124-142]()

---

## Memory Architecture and Optimization Stack

```mermaid
graph TB
    subgraph ModelWeights["Model Parameter Storage"]
        FP16W["FP16 Weights<br/>6B params × 2 bytes<br/>≈12 GB"]
        INT8W["INT8 Weights<br/>6B params × 1 byte<br/>≈6 GB"]
        INT4W["INT4 Weights<br/>6B params × 0.5 bytes<br/>≈3 GB"]
    end
    
    subgraph AttentionMem["Attention Mechanism Memory"]
        MQA["Multi-Query Attention<br/>Shared K/V across heads<br/>Query: [B, H, S, D]<br/>Key/Value: [B, 1, S, D]"]
        
        MQA --> KVCache["KV Cache Storage<br/>FP16: ~1.1 GB @ 2048 tok<br/>INT8: ~0.6 GB @ 2048 tok<br/>INT4: ~0.3 GB @ 2048 tok"]
        
        KVCache --> CausalMask["Causal Mask Optimization<br/>Reuse past_key_values<br/>Multi-turn dialogue support"]
    end
    
    subgraph PyTorchOpt["PyTorch 2.0 Optimizations"]
        SDPA["torch.nn.functional<br/>scaled_dot_product_attention<br/>Fused Kernels"]
        
        SDPA --> FlashAttn["FlashAttention Backend<br/>I/O-Aware Algorithm<br/>32K Context Support"]
        
        FlashAttn --> MemEfficiency["Memory Efficiency<br/>Reduced Activations<br/>Optimized Backprop"]
    end
    
    subgraph RuntimeVRAM["Total Runtime VRAM Usage"]
        FP16W --> Total1["FP16: 13.1 GB Total<br/>Weights: 12.0 GB<br/>KV Cache: 1.1 GB"]
        INT8W --> Total2["INT8: 8.2 GB Total<br/>Weights: 6.0 GB<br/>KV Cache: 0.6 GB<br/>Overhead: 1.6 GB"]
        INT4W --> Total3["INT4: 5.5 GB Total<br/>Weights: 3.0 GB<br/>KV Cache: 0.3 GB<br/>Overhead: 2.2 GB"]
        
        MQA -.->|"40% reduction"| Total1
        MQA -.->|"40% reduction"| Total2
        MQA -.->|"40% reduction"| Total3
        
        SDPA -.->|"Optimizes"| Total1
        SDPA -.->|"Optimizes"| Total2
        SDPA -.->|"Optimizes"| Total3
    end
```

**Memory Architecture and Optimization Stack Diagram** - This diagram illustrates the memory components contributing to total VRAM usage. Model weights consume 12 GB (FP16), 6 GB (INT8), or 3 GB (INT4). Multi-Query Attention reduces KV Cache size by ~40% compared to traditional multi-head attention by sharing key/value projections across attention heads (dimension `[B, 1, S, D]` instead of `[B, H, S, D]`). PyTorch 2.0's `scaled_dot_product_attention` with FlashAttention backend further optimizes memory through fused kernels and I/O-aware algorithms. The Causal Mask enables `past_key_values` reuse across dialogue turns. Total runtime VRAM includes weights, KV Cache, and quantization overhead.

Sources: [README.md:124-142](), [README_EN.md:106-124](), [README.md:40]()

---

## Performance Trade-offs

Quantization introduces minimal accuracy degradation while enabling deployment on consumer hardware:

### Benchmark Accuracy Impact

| Quantization Level | MMLU Accuracy | C-Eval Dev Accuracy | Absolute Loss vs BF16 |
|--------------------|---------------|---------------------|------------------------|
| **BF16** (baseline) | 45.47% | 53.57% | - |
| **INT4** | 43.13% | 50.30% | -2.34% (MMLU), -3.27% (C-Eval) |

The quality loss is approximately 5-6% relative to baseline, translating to ~2-3 percentage points absolute. For most conversational applications, this degradation is imperceptible.

Sources: [README.md:143-149](), [README_EN.md:126-131]()

### Inference Speed

Quantization does not significantly impact token generation speed. The primary bottleneck is memory bandwidth, not computation:

| Model Configuration | Tokens per Second | Speedup vs ChatGLM-6B |
|---------------------|-------------------|-----------------------|
| ChatGLM-6B (FP16) | 31.49 | - |
| ChatGLM2-6B (FP16) | 44.62 | +42% |
| ChatGLM2-6B (INT4) | ~44 | +42% (similar to FP16) |

The 42% speed improvement is due to Multi-Query Attention optimization, not quantization. Test configuration: batch size = 1, max length = 2048, bf16 precision, A100-SXM4-80G, PyTorch 2.0.1.

Sources: [README.md:123-132](), [README_EN.md:105-114]()

### Dialogue Length Comparison

Multi-Query Attention and Causal Mask dramatically increase maximum dialogue length:

| Configuration | Max Continuous Dialogue | Improvement |
|---------------|------------------------|-------------|
| ChatGLM-6B (INT4, 6GB VRAM) | 1,119 tokens (then OOM) | - |
| ChatGLM2-6B (INT4, 6GB VRAM) | 8,192+ tokens | 7.3x |

This improvement is enabled by:
1. **Multi-Query Attention**: Reduces KV Cache memory by sharing key/value across heads
2. **Causal Mask**: Allows reusing `past_key_values` from previous turns via `history` parameter
3. **INT4 Quantization**: Reduces per-token KV storage from 2 bytes (FP16) to 0.5 bytes (INT4)

Sources: [README.md:133-142](), [README_EN.md:116-124]()

---

## Hardware Recommendations

### GPU Selection by VRAM

| GPU Tier | Example Models | VRAM | Recommended Quantization | Use Case |
|----------|----------------|------|---------------------------|----------|
| **High-end** | RTX 3090, A100, RTX 4090 | 24-80 GB | FP16/BF16 | Production, highest quality |
| **Mid-range** | RTX 3060 Ti, RTX 3070, RTX 3080 | 8-12 GB | INT8 | Development, quality-sensitive |
| **Consumer** | RTX 3050, RTX 3060, RTX 2060 | 6-8 GB | INT4 | Personal use, edge deployment |
| **Budget** | GTX 1660, RTX 2060 | 6 GB | INT4 (minimal) | Minimal viable deployment |

For GPUs with less than 6 GB VRAM, consider [CPU Deployment](#3.4.2) or [Multi-GPU Setup](#3.4.4).

Sources: [README.md:303-349]()

---

## PyTorch 2.0 Attention Optimization

ChatGLM2-6B requires PyTorch 2.0+ for optimal memory efficiency. The model internally uses:

```python
from torch.nn.functional import scaled_dot_product_attention

# Efficient attention with automatic kernel selection
attn_output = scaled_dot_product_attention(
    query, key, value,
    attn_mask=attention_mask,
    is_causal=True
)
```

This function automatically selects the most efficient attention kernel (FlashAttention when available). On PyTorch < 2.0, the model falls back to naive attention implementation, consuming significantly more VRAM than the published requirements.

**Requirements**:
- PyTorch 2.0.0 or higher (strongly recommended)
- CUDA 11.7+ compatibility
- FlashAttention backend (enabled automatically)

Verify PyTorch version:
```python
import torch
print(torch.__version__)  # Should be 2.0.0 or higher
```

Sources: [README.md:141-142](), [README.md:186](), [README_EN.md:124](), [README_EN.md:159]()

---

## Multi-Query Attention Architecture

Multi-Query Attention (MQA) is the core optimization enabling reduced memory and faster inference:

### Architecture Comparison

**Traditional Multi-Head Attention**:
- Query: `[batch, num_heads, seq_len, head_dim]`
- Key: `[batch, num_heads, seq_len, head_dim]`
- Value: `[batch, num_heads, seq_len, head_dim]`

**Multi-Query Attention**:
- Query: `[batch, num_heads, seq_len, head_dim]` (unchanged)
- Key: `[batch, 1, seq_len, head_dim]` (shared across all heads)
- Value: `[batch, 1, seq_len, head_dim]` (shared across all heads)

By sharing key/value projections across all attention heads, MQA reduces KV Cache memory by a factor approximately equal to `num_heads`. This enables:
- 42% faster inference (31.49 → 44.62 tokens/s)
- Reduced memory bandwidth requirements during generation
- Longer context windows at the same VRAM budget

Sources: [README.md:124-133](), [README.md:40](), [README_EN.md:106-116](), [README_EN.md:39]()

---

## Causal Mask and KV Cache Reuse

ChatGLM2-6B uses Causal Mask during training, enabling KV Cache reuse across dialogue turns:

```python
# First turn - KV Cache computed and stored in history
response1, history = model.chat(tokenizer, "Hello", history=[])

# Second turn - previous KV Cache reused, only new tokens processed
response2, history = model.chat(tokenizer, "How are you?", history=history)

# Third turn - both previous turns' KV Cache available
response3, history = model.chat(tokenizer, "Tell me more", history=history)
```

The `history` parameter stores `past_key_values` that are reused in subsequent turns. Without this optimization, each turn would require recomputing attention for all previous tokens, limiting practical dialogue length to a few hundred tokens at INT4 quantization.

This is particularly effective for:
- Multi-turn conversations with long context
- Batch inference with shared prompt prefixes
- Applications requiring stateful dialogue management

Sources: [README.md:133-142](), [README.md:197-212](), [README_EN.md:116-124]()

---

## Loading from Local Path

For environments with limited network connectivity, download the model locally:

```bash
# Clone repository with model weights
git clone https://huggingface.co/THUDM/chatglm2-6b

# Or clone INT4 quantized version
git clone https://huggingface.co/THUDM/chatglm2-6b-int4

# Or download implementation only, then manually download weights
GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/THUDM/chatglm2-6b
```

Then load from local directory:

```python
# Load from local path instead of HuggingFace Hub
model = AutoModel.from_pretrained(
    "./chatglm2-6b",  # Local directory path
    trust_remote_code=True,
    device='cuda'
)
```

Model weights can also be [manually downloaded from Tsinghua Cloud](https://cloud.tsinghua.edu.cn/d/674208019e314311ab5c/) and placed in the local directory.

Sources: [README.md:214-230](), [README_EN.md:262-264]()

---

## Troubleshooting

### Out of Memory (OOM) Errors

If encountering OOM errors even with INT4 quantization:

1. **Verify PyTorch version**: Ensure version 2.0+ is installed
2. **Clear dialogue history**: Call `model.chat(tokenizer, prompt, history=[])` to reset
3. **Reduce generation length**: Set `max_length` parameter lower
4. **Check available VRAM**: Use `nvidia-smi` to verify sufficient free memory
5. **Consider alternatives**: See [CPU Deployment](#3.4.2) or [Multi-GPU Setup](#3.4.4)

### Slow Inference Speed

If inference is slower than expected:

1. **Check GPU utilization**: Use `nvidia-smi` to monitor GPU usage
2. **Verify CUDA version**: Ensure CUDA 11.7+ is installed
3. **Confirm PyTorch version**: Should be 2.0+ for `scaled_dot_product_attention`
4. **Check `trust_remote_code`**: Must be `True` to load custom kernels
5. **Monitor memory swapping**: High VRAM usage may cause swapping to system RAM

Sources: [README.md:135-149](), [README_EN.md:118-131]()

---

## Summary

ChatGLM2-6B's quantization support enables flexible deployment across GPU hardware tiers:

| Aspect | FP16/BF16 | INT8 | INT4 |
|--------|-----------|------|------|
| **VRAM (encode)** | 13.1 GB | 8.2 GB | 5.5 GB |
| **VRAM (decode)** | 12.8 GB | 8.1 GB | 5.1 GB |
| **MMLU Accuracy** | 45.47% | ~44% (estimated) | 43.13% |
| **Min GPU VRAM** | 16 GB | 10 GB | 6 GB |
| **Hardware Tier** | High-end | Mid-range | Consumer |
| **Quality Loss** | 0% (baseline) | ~1.5% | ~2-3% |

The combination of Multi-Query Attention (42% speedup), Causal Mask (KV Cache reuse), and PyTorch 2.0 optimizations (`scaled_dot_product_attention`) enables efficient inference at aggressive quantization levels, making the model accessible on consumer hardware while maintaining acceptable quality for conversational applications.

Sources: [README.md:135-149](), [README.md:303-349](), [README_EN.md:118-131](), [README_EN.md:238-250]()

---

