<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/__init__.py](block_sparse_attn/__init__.py)
- [block_sparse_attn/utils/__init__.py](block_sparse_attn/utils/__init__.py)

</details>



This document provides an introduction to the Block-Sparse-Attention library, an optimized CUDA-accelerated system for implementing sparse attention mechanisms in Large Language Models (LLMs). The library enables significant performance improvements by leveraging inherent sparsity in attention patterns, reducing computational and memory requirements while maintaining model quality. It is built upon the foundation of FlashAttention 2.4.2 and has been updated to support modern GPU architectures including Hopper (H100) and Blackwell (B200) [README.md:5-15]().

## Architecture Overview

The system bridges high-level Python interfaces with highly optimized CUDA kernels. The library exports three primary functional interfaces from the root package [block_sparse_attn/__init__.py:3-7]().

```mermaid
graph TD
    subgraph "Block Sparse Attention Library"
        A["block_sparse_attn_interface.py<br>Interface Layer"] --> B["Attention Pattern Controllers"]
        B --> C1["block_sparse_attn_func()"]
        B --> C2["block_streaming_attn_func()"]
        B --> C3["token_streaming_attn_func()"]
        
        C1 & C2 & C3 --> D["CUDA Kernel Implementations"]
        D --> E["FlashAttention 2.4.2 Base"]
        D --> H["Hopper/Blackwell Support"]
    end
    
    F["LLM Model"] --"import block_sparse_attn"--> A
```

Sources: [block_sparse_attn/__init__.py:3-7](), [README.md:5-15](), [README.md:139-140]()

## Purpose and Motivation

As LLMs process increasingly longer prompts, computational and memory requirements grow quadratically with sequence length due to the attention mechanism's $O(n^2)$ complexity. Block-Sparse-Attention addresses this challenge by implementing optimized sparse attention patterns that:

- Reduce computational and memory requirements for long sequence processing [README.md:1-3]().
- Enable more efficient inference with minimal impact on model quality [README.md:3]().
- Provide flexibility to mix different attention patterns within the same model [README.md:42]().

The library is particularly valuable for deployment scenarios where throughput and latency are critical, allowing LLMs to handle longer contexts with significantly reduced resource consumption.

```mermaid
flowchart LR
    A["Input Sequence<br>(n tokens)"] --> B["Traditional Dense Attention<br>O(n²) complexity"]
    A --> C["Block Sparse Attention<br>Reduced complexity"]
    
    B -->|"All tokens attend to all tokens"| D["n² memory footprint"]
    C -->|"Selective attention patterns"| E["Significantly reduced memory"]
    
    D --> F["Higher inference cost"]
    E --> G["Lower inference cost"]
```

Sources: [README.md:1-4]()

## Supported Attention Patterns

The library implements four main attention patterns that can be mixed and matched within a model [README.md:27-40]():

```mermaid
graph TD
    A["Attention Patterns"] --> B["Dense Attention<br>(mask_type = 0)"]
    A --> C["Streaming Attention<br>(mask_type = -1)"]
    A --> D["Blocksparse Attention<br>(mask_type = 1+)"]
    
    C --> E["Token Granularity<br>(token_streaming_attn_func)"]
    C --> F["Block Granularity<br>(block_streaming_attn_func)"]
    
    B -->|"Full attention matrix"| G["All tokens attend to all tokens"]
    E -->|"StreamingLLM approach"| H["Sink tokens + local window"]
    F -->|"Block-level streaming"| I["Sink blocks + local blocks<br>block_size = 128"]
    D -->|"Uses base_blockmask"| J["Custom block-sparse pattern<br>block_size = 128"]
```

Sources: [README.md:27-40]()

### Attention Pattern Types

| Pattern Type | Description | `mask_type` Value | Function |
|--------------|-------------|------------------|----------|
| Dense Attention | Standard full attention matrix | 0 | All functions |
| Token Streaming | Token-level streaming with sink tokens and local tokens (StreamingLLM) | -1 | `token_streaming_attn_func` |
| Block Streaming | Block-level streaming with sink blocks and local blocks (block_size=128) | -1 | `block_streaming_attn_func` |
| Blocksparse | Block-sparse pattern using custom block mask (block_size=128) | 1+ | `block_sparse_attn_func` |

Sources: [README.md:27-47]()

## Mixed Attention Patterns

A key feature is the ability to assign different attention patterns to different heads within the same model through the `head_mask_type` parameter [README.md:42-44]().

```mermaid
graph TD
    A["Example Configuration<br>head_mask_type = [1, 1, 0, 0, 0, -1, 0, -1]"] 
    
    A --> B["Head 0-1:<br>Blocksparse Pattern (mask_type=1)"]
    A --> C["Head 2-4, 6:<br>Dense Pattern (mask_type=0)"]
    A --> D["Head 5, 7:<br>Streaming Pattern (mask_type=-1)"]
    
    B --> E["Uses basemask[mask_type - 1]"]
    C --> F["Full attention matrix"]
    D --> G["Uses streaming_info"]
```

This mixed pattern approach is used in research like [Duo Attention](https://github.com/mit-han-lab/duo-attention), where hybrid configurations with dense and streaming attention heads maintained accuracy while improving performance [README.md:117-121]().

Sources: [README.md:42-55](), [README.md:117-121]()

## Core API Functions

The library provides three main functions that implement different attention patterns. Note that the backward pass is currently not supported for `token_streaming_attn_func` [README.md:94]().

```mermaid
classDiagram
    class "block_sparse_attn_interface.py" {
        block_sparse_attn_func()
        block_streaming_attn_func()
        token_streaming_attn_func()
    }
    
    class "block_sparse_attn_func()" {
        +q_unpad: Tensor
        +k_unpad: Tensor
        +v_unpad: Tensor
        +cu_seqlens_q: Tensor
        +cu_seqlens_k: Tensor
        +head_mask_type: List[int]
        +streaming_info: Dict
        +base_blockmask: Optional[Tensor]
        +max_seqlen_q_: int
        +max_seqlen_k_: int
        +p_dropout: float
        +deterministic: bool
        +softmax_scale: Optional[float]
        +is_causal: bool
        +exact_streaming: bool
        +return_attn_probs: bool
    }
    
    class "block_streaming_attn_func()" {
        +q_unpad: Tensor
        +k_unpad: Tensor
        +v_unpad: Tensor
        +cu_seqlens_q: Tensor
        +cu_seqlens_k: Tensor
        +head_mask_type: List[int]
        +streaming_info: Dict
        +max_seqlen_q: int
        +max_seqlen_k: int
        +p_dropout: float
        +deterministic: bool
        +softmax_scale: Optional[float]
        +is_causal: bool
        +return_attn_probs: bool
    }
    
    class "token_streaming_attn_func()" {
        +q_unpad: Tensor
        +k_unpad: Tensor
        +v_unpad: Tensor
        +cu_seqlens_q: Tensor
        +cu_seqlens_k: Tensor
        +head_mask_type: List[int]
        +streaming_info: Dict
        +max_seqlen_q: int
        +max_seqlen_k: int
        +deterministic: bool
        +softmax_scale: Optional[float]
        +return_attn_probs: bool
    }
    
    "block_sparse_attn_interface.py" --> "block_sparse_attn_func()"
    "block_sparse_attn_interface.py" --> "block_streaming_attn_func()"
    "block_sparse_attn_interface.py" --> "token_streaming_attn_func()"
```

Sources: [README.md:59-105](), [README.md:139-140]()

## Performance Benefits

The Block-Sparse-Attention library provides significant performance improvements compared to traditional dense attention implementations. Benchmark images in `assets/` illustrate these gains.

### Block Sparse Speedup
For block sparse attention patterns, the library achieves:
- Significant speedup for forward pass compared to dense FlashAttention 2.4.2 [README.md:111-115]().
- Significant speedup for combined forward and backward passes [README.md:113-115]().
- Benchmarks measured on A100 GPU with head dimension 128 and 32 heads [README.md:115]().

### Hybrid Dense & Streaming Speedup
For hybrid patterns (e.g., Duo Attention):
- Effective for both token-level streaming (64 sink tokens + 256 local tokens) and block-level streaming (1 sink block + 3 local blocks) [README.md:123]().
- Performance results are measured on A100 GPUs with batch size 1 [README.md:123]().

Sources: [README.md:107-123]()

## Technical Specifications

The library supports the following technical environment [README.md:127-144]():

| Feature | Supported Options |
|---------|------------------|
| Data Types | fp16, bf16 (bf16 requires Ampere+) |
| Head Dimensions | 32, 64, 128 |
| GPU Architectures | Ampere (A100), Ada, Hopper (H100), Blackwell (B200) |
| CUDA Version | 11.6 and above |
| PyTorch Version | 1.12 and above |
| OS | Linux |

Sources: [README.md:11-15](), [README.md:127-144]()

## Data Flow

```mermaid
flowchart TD
    A["Input Tensors<br>q, k, v"] --> B["Remove Padding<br>q_unpad, k_unpad, v_unpad"]
    B --> C["Select Attention Function"]
    
    C --> D["block_sparse_attn_func()"]
    C --> E["block_streaming_attn_func()"]
    C --> F["token_streaming_attn_func()"]
    
    D & E & F --> G{"Apply Attention Pattern<br>Based on head_mask_type"}
    G -->|"mask_type = 0"| H["Dense Attention"]
    G -->|"mask_type = -1"| I["Streaming Attention"]
    G -->|"mask_type = 1+"| J["Block Sparse Attention"]
    
    H & I & J --> K["CUDA Kernel Execution<br>(FlashAttention 2.4.2 Based)"]
    K --> L["Output Tensor"]
```

Sources: [README.md:5](), [README.md:42-105]()

---

