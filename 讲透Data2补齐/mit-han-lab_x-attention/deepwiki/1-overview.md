<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



## Purpose and Scope

This documentation covers the XAttention repository, a research framework implementing block sparse attention mechanisms for accelerating long-context inference in Transformer models. The repository contains three major systems: the core XAttention framework for sparse attention computation, the HunyuanVideo system demonstrating video generation applications, and a comprehensive evaluation suite for benchmarking performance across multiple domains.

For specific implementation details of the XAttention algorithm, see [Core Architecture](#2.1). For HunyuanVideo system details, see [HunyuanVideo System](#3). For evaluation procedures and benchmarks, see [Evaluation and Benchmarking](#4).

## High-Level Architecture

The XAttention repository implements a plug-and-play sparse attention framework that achieves up to 13.5× speedup in attention computation through block sparse attention with antidiagonal scoring. The system operates by using antidiagonal sums in attention matrices as a lightweight proxy for block importance, enabling efficient pruning of non-essential attention blocks.

### Repository Architecture Overview

```mermaid
graph TD
    subgraph "Core XAttention Framework"
        XA_CORE["Xattention_prefill"]
        XA_ESTIMATE["xattn_estimate"]
        XA_UTILS["find_blocks_chunked"]
        XA_MASK["create_causal_mask"]
        XA_KERNELS["Triton/PyTorch Backends"]
    end
    
    subgraph "HunyuanVideo Application"
        HV_PIPELINE["HunyuanVideo Pipeline"]
        HV_ATTN["Attention Integration"]
        HV_TEXT["Text Encoders"]
        HV_DIFFUSION["Diffusion Pipeline"]
    end
    
    subgraph "Evaluation Systems"
        RULER_EVAL["RULER Benchmark"]
        LONGBENCH_EVAL["LongBench Tests"]
        VLLM_EVAL["VLLM Integration"]
        HUNYUAN_EVAL["HunyuanVideo Eval"]
        EFFICIENCY_EVAL["Efficiency Testing"]
    end
    
    XA_CORE --> XA_ESTIMATE
    XA_CORE --> XA_UTILS
    XA_CORE --> XA_MASK
    XA_ESTIMATE --> XA_KERNELS
    
    XA_CORE --> HV_ATTN
    HV_ATTN --> HV_PIPELINE
    HV_PIPELINE --> HV_TEXT
    HV_PIPELINE --> HV_DIFFUSION
    
    XA_CORE --> RULER_EVAL
    XA_CORE --> LONGBENCH_EVAL
    XA_CORE --> VLLM_EVAL
    HV_PIPELINE --> HUNYUAN_EVAL
    XA_CORE --> EFFICIENCY_EVAL
```

**Sources:** [README.md:1-163](), [xattn/src/utils.py:1-193]()

### Core System Components

The repository is organized around three primary systems that work together to provide comprehensive sparse attention capabilities:

| System | Purpose | Key Components | Entry Points |
|--------|---------|----------------|--------------|
| XAttention Framework | Core sparse attention implementation | `Xattention_prefill`, `xattn_estimate`, block selection | `xattn/src/Xattention.py` |
| HunyuanVideo System | Video generation with XAttention integration | Text encoders, diffusion pipeline, attention modules | `hunyuan_video/` |
| Evaluation Framework | Multi-domain benchmarking and testing | RULER, LongBench, VLLM, efficiency tests | `eval/`, `scripts/` |

### XAttention Core Algorithm Flow

```mermaid
graph LR
    INPUT["Query, Key, Value States"]
    PREFILL["Xattention_prefill"]
    ESTIMATE["xattn_estimate"]
    BLOCK_SELECT["find_blocks_chunked"]
    CAUSAL_MASK["create_causal_mask"]
    SPARSE_ATTN["block_sparse_attn_func"]
    OUTPUT["Attention Output"]
    
    INPUT --> PREFILL
    PREFILL --> ESTIMATE
    ESTIMATE --> BLOCK_SELECT
    ESTIMATE --> CAUSAL_MASK
    BLOCK_SELECT --> SPARSE_ATTN
    CAUSAL_MASK --> SPARSE_ATTN
    SPARSE_ATTN --> OUTPUT
    
    subgraph "Configuration Parameters"
        STRIDE["stride: 8/16"]
        BLOCK_SIZE["block_size: 128"]
        THRESHOLD["threshold: 0.9/0.95"]
        CHUNK_SIZE["chunk_size: 2048"]
    end
    
    STRIDE --> PREFILL
    BLOCK_SIZE --> PREFILL
    THRESHOLD --> BLOCK_SELECT
    CHUNK_SIZE --> PREFILL
```

**Sources:** [README.md:77-90](), [xattn/src/utils.py:44-192]()

## Main Systems Overview

### XAttention Framework

The core XAttention framework provides the fundamental sparse attention implementation through the `Xattention_prefill` function. The system uses antidiagonal scoring to efficiently identify important attention blocks, supporting both Triton and PyTorch backends for computation.

Key features include:
- **Block sparse attention** with configurable block sizes and strides
- **Antidiagonal scoring** for lightweight block importance estimation
- **Causal masking** support for autoregressive models
- **Multiple backends** (Triton acceleration and PyTorch fallback)

The primary API entry point accepts query, key, and value states along with configuration parameters like `stride`, `block_size`, and `threshold` to control sparsity levels.

### HunyuanVideo System

HunyuanVideo demonstrates real-world application of XAttention in video generation tasks. The system integrates XAttention into a comprehensive video generation pipeline supporting both text-to-video and image-to-video generation.

The integration showcases XAttention's practical benefits in:
- **Long sequence processing** for video generation
- **Memory efficiency** during diffusion processes  
- **Quality preservation** while reducing computational overhead

### Evaluation Framework

The repository includes extensive evaluation infrastructure covering multiple domains and benchmarks:

| Benchmark | Domain | Configuration | Evaluation Script |
|-----------|--------|---------------|------------------|
| RULER | Long-context language | S=8,16 | `scripts/run_ruler.sh` |
| LongBench | Comprehensive LLM testing | Various tasks | `scripts/run_longbench.sh` |
| VLLM | Inference optimization | τ=0.9, S=16 | `scripts/run_vllms.sh` |
| HunyuanVideo | Video generation quality | τ=0.9/0.95, S=8 | `scripts/run_hunyuan.sh` |
| Efficiency | Speedup measurement | 8k-256k tokens | `eval/efficiecy/attention_speedup.py` |

### Quick Start Usage

The framework provides a simple API for immediate usage:

```python
import torch
from xattn.src.Xattention import Xattention_prefill

# Configure input tensors
q = torch.randn((bsz,heads,seq_len,dim), dtype=torch.bfloat16).to("cuda")
k = torch.randn((bsz,heads,seq_len,dim), dtype=torch.bfloat16).to("cuda") 
v = torch.randn((bsz,heads,seq_len,dim), dtype=torch.bfloat16).to("cuda")

# Execute sparse attention
attention_output = Xattention_prefill(
    query_states=q, key_states=k, value_states=v,
    stride=16, block_size=128, use_triton=True, chunk_size=2048
)
```

This demonstrates the plug-and-play nature of the XAttention framework, requiring minimal code changes to integrate sparse attention capabilities into existing Transformer implementations.

**Sources:** [README.md:76-90](), [README.md:100-148]()

---

