# Page: Overview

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

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)

</details>



## Purpose and Scope

This document describes the attention mechanisms supported by the Block-Sparse-Attention library, including their theoretical foundations, implementation characteristics, and usage patterns. The library provides optimized attention mechanisms that leverage sparsity patterns to improve performance of Large Language Models (LLMs), especially for long sequences.

For specific implementation details of each mechanism, see [Block Sparse Attention](#2.1) and [Streaming Attention](#2.2). For information about combining different attention patterns, see [Mixing Attention Patterns](#2.3).

## Attention Types Overview

The Block-Sparse-Attention library supports four primary attention patterns, each optimized for different use cases:

```mermaid
flowchart TD
    A["Attention Mechanisms"] --> B["Dense Attention"]
    A --> C["Sparse Attention"]
    C --> D["Streaming Attention"]
    C --> E["Blocksparse Attention"]
    D --> F["Token Granularity"]
    D --> G["Block Granularity"]
    
    B -->|"head_mask_type = 0"| H["Full Attention Matrix"]
    E -->|"head_mask_type = 1"| I["Uses base_blockmask"]
    F -->|"head_mask_type = -1"| J["Sink Tokens + Local Tokens"]
    G -->|"head_mask_type = -1"| K["Sink Blocks + Local Blocks"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Hierarchy of attention mechanisms and their mask types*

Sources: [README.md:27-46]()

## Dense Attention

Dense attention is the traditional attention mechanism that calculates the full attention matrix without any sparsity optimizations. Every token attends to every other token, resulting in quadratic computational complexity with respect to sequence length.

### Implementation

The dense attention (when `head_mask_type = 0`) computes the standard attention operation. In the codebase, this corresponds to a mask type of 0 [README.md:29-31, 46]().

Sources: [README.md:29-31, 46]()

## Sparse Attention Patterns

Sparse attention patterns reduce computational complexity by having each token attend to only a subset of other tokens, based on various strategies.

### Block Sparse Attention

Block sparse attention divides the attention matrix into blocks (typically 128×128 tokens) and computes attention only for selected blocks based on a block mask. This approach reduces computational complexity by focusing on the most relevant blocks.

```mermaid
flowchart LR
    subgraph "Block Sparse Attention"
        A["Input\nQ, K, V"] --> B["Divide into Blocks\n(block_size=128)"]
        B --> C["Apply Block Mask\n(base_blockmask)"]
        C --> D["Compute Attention\nOnly for Selected Blocks"]
        D --> E["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Block sparse attention workflow*

Block sparse attention uses `head_mask_type = 1` and requires a `base_blockmask` parameter. The library includes utility functions like `convert_blockmask` [block_sparse_attn/block_sparse_attn_interface.py:41-72]() to transform 0-1 tensors into the format required by the CUDA kernels.

For details, see [Block Sparse Attention](#2.1).

Sources: [README.md:38-40, 46](), [block_sparse_attn/block_sparse_attn_interface.py:9-38, 41-72]()

### Streaming Attention

Streaming attention is designed for processing long sequences efficiently by focusing attention on specific tokens or blocks rather than the entire sequence.

#### Token Granularity Streaming

Token granularity streaming (or exact streaming) calculates attention with a fixed number of sink tokens and local tokens. This approach is based on the [StreamingLLM](https://arxiv.org/abs/2309.17453) architecture.

```mermaid
flowchart LR
    subgraph "Token Streaming Attention"
        A["Input Sequence"] --> B["Identify Sink Tokens\n(Global Attention)"]
        A --> C["Identify Local Tokens\n(Window Around Current Position)"]
        B & C --> D["Compute Attention Only\nBetween Selected Tokens"]
        D --> E["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Token granularity streaming attention*

Sources: [README.md:32-34]()

#### Block Granularity Streaming

Block granularity streaming operates at the block level (block_size = 128). It calculates attention with a fixed number of sink blocks and local blocks.

```mermaid
flowchart LR
    subgraph "Block Streaming Attention"
        A["Input Sequence"] --> B["Divide into 128-token Blocks"]
        B --> C["Identify Sink Blocks\n(Global Attention)"]
        B --> D["Identify Local Blocks\n(Window Around Current Position)"]
        C & D --> E["Compute Attention Only\nBetween Selected Blocks"]
        E --> F["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Block granularity streaming attention*

For details, see [Streaming Attention](#2.2).

Sources: [README.md:35-37]()

## Attention Mechanism Selection

The library provides three main Python functions that interface with the underlying CUDA kernels via `block_sparse_attn_cuda` [block_sparse_attn/block_sparse_attn_interface.py:3]().

```mermaid
graph TD
    subgraph "Python Interface Selection"
        A["q_unpad, k_unpad, v_unpad"] --> B{"Select API Function"}
        
        B --> C["block_sparse_attn_func"]
        B --> D["block_streaming_attn_func"]
        B --> E["token_streaming_attn_func"]
        
        C --> F["General Blocksparse API"]
        D --> G["Optimized Block Streaming"]
        E --> H["Exact Token Streaming"]
        
        F & G & H --> I["block_sparse_attn_cuda.fwd_block"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Association between Python API functions and CUDA backend*

### Interface Comparison

| Function | Primary Use Case | Supports Mixed Patterns | Backward Pass |
|----------|------------------|-------------------------|---------------|
| `block_sparse_attn_func` | General block-sparse/dense hybrid | Yes | Yes |
| `block_streaming_attn_func` | Block granularity streaming | Yes | Yes |
| `token_streaming_attn_func` | Token granularity streaming | Yes | Not yet supported |

Sources: [README.md:59-105](), [block_sparse_attn/block_sparse_attn_interface.py:146-187]()

## Mixing Attention Patterns

A core feature is the ability to assign different patterns to different heads within the same model, as utilized in the Duo Attention hybrid approach.

### Head Mask Type Configuration

The `head_mask_type` parameter [README.md:44-46]() controls the pattern per head:

- `mask_type = 0`: Dense attention
- `mask_type = -1`: Streaming attention
- `mask_type = 1`: Block sparse attention (uses `base_blockmask`)

### Example Configuration

For example, with 8 heads:
```python
head_mask_type = [1, 1, 0, 0, 0, -1, 0, -1]
```
- Heads 0, 1: Blocksparse
- Heads 2-4, 6: Dense
- Heads 5, 7: Streaming

For details, see [Mixing Attention Patterns](#2.3).

Sources: [README.md:42-55]()

## Implementation Details

The library implements these mechanisms using optimized CUDA kernels modified from FlashAttention 2.4.2 [README.md:5]().

### Supported Configurations

1. **Data types**: `fp16` and `bf16` (bf16 requires SM80+ GPUs) [README.md:143]().
2. **Head dimensions**: 32, 64, 128 [README.md:144]().
3. **Hardware**: Support for Hopper (H100) and Blackwell (B200) GPUs [README.md:12]().

Sources: [README.md:11-15, 141-144]()

## Performance Characteristics

Block Sparse Attention provides speedups over dense FlashAttention2 baselines, particularly as sequence length increases. These speedups are measured on A100 GPUs and vary based on the sparsity pattern and head configuration [README.md:107-123]().

Sources: [README.md:107-123]()

---

# Page: Block Sparse Attention

# Block Sparse Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_tests/fwd/test_performance/blocksparse.py](block_sparse_tests/fwd/test_performance/blocksparse.py)
- [csrc/block_sparse_attn/src/flash_blockmask.h](csrc/block_sparse_attn/src/flash_blockmask.h)

</details>



This page documents the Block Sparse Attention mechanism, a specialized attention pattern implementation that reduces computational costs in Large Language Models (LLMs) by exploiting sparsity in attention matrices. Block Sparse Attention is one of several attention patterns supported by the library, alongside dense attention and streaming attention (for related mechanisms, see [Streaming Attention](#2.2) and [Mixing Attention Patterns](#2.3)).

## Overview

Block Sparse Attention organizes attention computation into blocks (typically 128×128 tokens) and selectively computes only specific blocks based on a predefined mask. This approach significantly reduces the computational complexity of the attention mechanism from O(n²) to O(n) in many cases, making it more efficient for processing longer sequences.

```mermaid
flowchart TD
    subgraph "Block Sparse Attention"
        A["Input: Q, K, V Tensors"] --> B["Block Mask Definition"]
        B --> C["Block-wise Attention Computation"]
        C --> D["Output Tensor"]
    end
    
    B --> E["head_mask_type = 1"]
    E --> F["base_blockmask Defines\nConnectivity Pattern"]
    
    C --> G["Compute Only on\nNon-masked Blocks"]
    G --> H["Skip Computations\nfor Masked Blocks"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:155-167](), [block_sparse_tests/fwd/test_performance/blocksparse.py:111-118]()

## Architecture and Implementation

Block Sparse Attention divides the attention matrix into fixed-size blocks. While the default block dimension used in performance testing is 128x128 [block_sparse_tests/fwd/test_performance/blocksparse.py:7](), the actual kernel block sizes (`kBlockM`, `kBlockN`) are dynamically determined based on `head_dim`, hardware capability (SM version), and whether dropout or causality is enabled [block_sparse_attn/block_sparse_attn_interface.py:9-37]().

```mermaid
flowchart LR
    subgraph "Block Sparse Computation Flow"
        A["Input Tokens"] --> B["Block Division\n(m_block_dim x n_block_dim)"]
        B --> C["Apply base_blockmask"]
        C --> D["Compute Attention\nOnly on Selected Blocks"]
        D --> E["Output"]
    end
    
    subgraph "Attention Matrix"
        F["Block Structure"] --> G["Active Blocks (Value != -1)"]
        F --> H["Masked Blocks (Value = -1)"]
    end
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-37](), [block_sparse_attn/block_sparse_attn_interface.py:41-53]()

### Blockmask Conversion Logic

The system uses a specialized format for the blockmask to optimize CUDA kernel traversal. The `base_blockmask` provided by the user is a 0-1 tensor of shape `(row, col)`. This is converted into a format where each column contains the row indices of nonzero blocks, padded with -1 [block_sparse_attn/block_sparse_attn_interface.py:41-53]().

Key conversion functions include:
- `convert_blockmask`: Converts 0-1 format to the CUDA-optimized format. It encodes metadata into the indices (smallest bit for "first nonzero in row", 2nd smallest for "last nonzero in row") [block_sparse_attn/block_sparse_attn_interface.py:41-72]().
- `convert_blockmask_row_reverse`: Prepares the mask for row-major traversal [block_sparse_attn/block_sparse_attn_interface.py:75-88]().
- `convert_blockmask_col_reverse`: Prepares the mask for column-major traversal [block_sparse_attn/block_sparse_attn_interface.py:91-103]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:41-103]()

## Usage in Code

To use Block Sparse Attention, you call the `block_sparse_attn_func` function with `head_mask_type` set to `1` for the relevant heads.

```python
# Example from performance profiling
base_blockmask, real_sparsity = generate_base_sparsity_mask(
    seqlen, seqlen, 128, 128, 128, 
    sparsity, causal=causal, device=device
)
head_mask_type = torch.tensor([1] * nheads, device=device, dtype=torch.int32)

block_sparse_attn_func(
    q, k, v, cu_seqlens, cu_seqlens, 
    head_mask_type, None, base_blockmask, seqlen, seqlen, 
    dropout_p, is_causal=causal, exact_streaming=False
)
```

The most critical parameters for Block Sparse Attention are:

| Parameter | Description |
|-----------|-------------|
| `head_mask_type` | Tensor of shape `(nheads)`. Set to `1` for Block Sparse Attention [block_sparse_attn/block_sparse_attn_interface.py:155](). |
| `base_blockmask` | The connectivity pattern tensor [block_sparse_attn/block_sparse_attn_interface.py:157](). |
| `m_block_dim`, `n_block_dim` | Dimensions of the blocks (default 128) [block_sparse_tests/fwd/test_performance/blocksparse.py:7-13](). |

Sources: [block_sparse_attn/block_sparse_attn_interface.py:147-167](), [block_sparse_tests/fwd/test_performance/blocksparse.py:106-118]()

## Key Implementation Details

### 1. Blockmask Iterators

The CUDA kernels utilize iterator classes defined in `flash_blockmask.h` to traverse the sparse structure. For Block Sparse Attention (`mask_type = 1`), the `fwdBlockmask` class is used [csrc/block_sparse_attn/src/flash_blockmask.h:175]().

```mermaid
flowchart LR
    A["fwdBlockmask Iterator"] --> B["mask_val(idx)"]
    B --> C["Returns row index or -1"]
    A --> D["max_no_larger(target)"]
    D --> E["Binary search for\nvalid block index"]
```

The iterator handles the mapping between the logical attention matrix and the compressed `row_blockmask` tensor, allowing the kernel to skip entire blocks of computation [csrc/block_sparse_attn/src/flash_blockmask.h:175-238]().

Sources: [csrc/block_sparse_attn/src/flash_blockmask.h:175-238]()

### 2. Kernel Specialization

The system selects block sizes based on the hardware capability. For example, on SM80 (A100) or SM90 (H100), `m_block_dim` is often 128 while `n_block_dim` may vary between 32, 64, or 128 depending on `head_dim` and dropout status [block_sparse_attn/block_sparse_attn_interface.py:12-37]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-38]()

## Performance Characteristics

Block Sparse Attention provides significant speedups compared to dense attention (FlashAttention-Varlen) as sequence length increases and sparsity grows. The `profile_blocksparse_fwd` utility measures these gains by comparing `block_sparse_attn_func` against `flash_attn_varlen_func` [block_sparse_tests/fwd/test_performance/blocksparse.py:55-95]().

Performance metrics include:
- **TFLOPs**: Calculated based on the number of non-masked blocks [block_sparse_tests/fwd/test_performance/blocksparse.py:120]().
- **Speedup**: The ratio of FlashAttention latency to Block Sparse latency [block_sparse_tests/fwd/test_performance/blocksparse.py:129]().

Sources: [block_sparse_tests/fwd/test_performance/blocksparse.py:55-139]()

## Integration with Other Attention Patterns

The `head_mask_type` tensor allows the kernel to dispatch different attention logic per head within a single call to `_block_sparse_attn_forward` [block_sparse_attn/block_sparse_attn_interface.py:147-169]().

- `mask_type = 0`: Dense Attention.
- `mask_type = 1`: Block Sparse Attention.
- `mask_type < 0`: Streaming Attention (handled by `fwdStreaming` or `fwdExactStreaming`) [csrc/block_sparse_attn/src/flash_blockmask.h:40,122]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:147-169](), [csrc/block_sparse_attn/src/flash_blockmask.h:15-171]()

---

# Page: Streaming Attention

# Streaming Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_tests/fwd/test_performance/token_streaming.py](block_sparse_tests/fwd/test_performance/token_streaming.py)
- [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py](block_sparse_tests/fwd_bwd/test_performance/block_streaming.py)

</details>



Streaming attention is a specialized sparse attention mechanism designed for efficient processing of long sequences in Large Language Models (LLMs). This library implements streaming attention to reduce computational and memory bandwidth demands by leveraging the inherent sparsity in attention patterns.

For information about Block Sparse Attention patterns, which use structured block masks, see [Block Sparse Attention (2.1)](#).

## Overview of Streaming Attention

Streaming attention reduces computational complexity by maintaining a small set of important tokens (**sink tokens**) that are attended to by all subsequent tokens, along with a **local window** of recent tokens. This methodology, popularized by [StreamingLLM](https://arxiv.org/abs/2309.17453), preserves crucial context information (the "attention sink" at the start of the sequence) while significantly reducing the computation required for long-context processing [README.md:32-34]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    Prompt["Long Input Sequence"]
    end

    subgraph "Code Entity Space"
    direction TB
    TSA["token_streaming_attn_func"]
    BSA["block_streaming_attn_func"]
    SI["streaming_info (Tensor)"]
    HMT["head_mask_type (Tensor)"]
    
    Prompt --> TSA
    Prompt --> BSA
    TSA -.-> |"mask_type = -1"| HMT
    BSA -.-> |"mask_type = -1"| HMT
    SI --> |"Defines Sink/Local counts"| TSA
    SI --> |"Defines Sink/Local counts"| BSA
    end
```
Sources: [README.md:32-37](), [README.md:46-54](), [block_sparse_attn/block_sparse_attn_interface.py:146-156]()

The library implements streaming attention at two granularity levels:
1.  **Token Granularity**: Individual tokens are designated as sink or local tokens [README.md:32-34]().
2.  **Block Granularity**: Groups of tokens (blocks of size 128) are treated as sink or local blocks [README.md:35-37]().

## Streaming Attention Variants

### Token Granularity Streaming
Token-level streaming attention (Exact Streaming) follows the StreamingLLM approach. It selects a fixed number of initial tokens (sinks) and a fixed window of the most recent tokens.

*   **Function**: `token_streaming_attn_func` [README.md:93-105]()
*   **Key Flag**: `exact_streaming=True` is passed to the underlying CUDA kernel [block_sparse_attn/block_sparse_attn_interface.py:163]().
*   **Constraint**: Currently, only the forward pass is supported for token-level granularity [README.md:94]().

### Block Granularity Streaming
Block-level streaming operates on blocks of 128 tokens. This is often more efficient on GPUs due to aligned memory access and reduced control flow overhead within the CUDA kernels.

*   **Function**: `block_streaming_attn_func` [README.md:77-90]()
*   **Block Size**: Fixed at 128 [README.md:35]().
*   **Support**: Supports both forward and backward passes [README.md:17]().

```mermaid
flowchart TD
    subgraph "Streaming Granularity Comparison"
    direction LR
    subgraph "Token Level (Exact)"
    T1["Sink Token 0"]
    T2["Sink Token 1"]
    T_Gap["... (Skipped) ..."]
    T3["Local Token N-1"]
    T4["Local Token N"]
    end

    subgraph "Block Level (128 tokens/block)"
    B1["Sink Block 0"]
    B_Gap["... (Skipped) ..."]
    B2["Local Block M"]
    end
    end
```
Sources: [README.md:32-38](), [block_sparse_attn/block_sparse_attn_interface.py:153-156]()

## Implementation Architecture

The streaming logic is integrated into the `BlockSparseAttnFunc` autograd lifecycle. When `head_mask_type` contains `-1`, the system identifies that head as a streaming head [README.md:46-54]().

### Configuration Parameters
Streaming behavior is governed by two primary inputs:
1.  **`head_mask_type`**: An integer tensor where `-1` specifies the streaming pattern for that specific head [README.md:51-54]().
2.  **`streaming_info`**: A tensor containing pairs of integers `[sink_count, local_count]` for every head. Even if a head is not streaming, it requires a placeholder pair in this tensor [README.md:64](), [block_sparse_tests/fwd/test_performance/token_streaming.py:48]().

### Internal Data Flow
The Python interface dispatches these calls to `block_sparse_attn_cuda.fwd_block` (and `bwd_block` for block-level).

```mermaid
sequenceDiagram
    participant User as Python API
    participant Inter as block_sparse_attn_interface
    participant CUDA as flash_api.cpp (CUDA)
    
    User->>Inter: token_streaming_attn_func(q, k, v, streaming_info, ...)
    Inter->>Inter: head_mask_type = [-1] * nheads
    Inter->>CUDA: fwd_block(..., head_mask_type, streaming_info, exact_streaming=True, ...)
    Note over CUDA: Kernel applies mask based on<br/>sink/local indices per head
```
Sources: [block_sparse_attn/block_sparse_attn_interface.py:146-186](), [block_sparse_attn/block_sparse_attn_interface.py:348-360]()

## Using Streaming Attention

### API Examples

#### Token-Level (Exact) Streaming
Used when precise token counts are required for the sink and local windows.

```python
from block_sparse_attn import token_streaming_attn_func

# sink_local_num = [64, 256] -> 64 sink tokens, 256 local tokens
streaming_info = torch.tensor(sink_local_num * nheads, device=device, dtype=torch.int32)
head_mask_type = torch.tensor([-1] * nheads, device=device, dtype=torch.int32)

out = token_streaming_attn_func(
    q, k, v, cu_seqlens, cu_seqlens,
    head_mask_type, streaming_info,
    max_seqlen, max_seqlen
)
```
Sources: [block_sparse_tests/fwd/test_performance/token_streaming.py:47-55](), [README.md:93-105]()

#### Block-Level Streaming
Used for higher performance where sink and local windows can be defined in multiples of 128 tokens.

```python
from block_sparse_attn import block_streaming_attn_func

# sink_local_block_num = [1, 3] -> 1 sink block (128 tokens), 3 local blocks (384 tokens)
streaming_info = torch.tensor(sink_local_block_num * nheads, device=device, dtype=torch.int32)

out = block_streaming_attn_func(
    q, k, v, cu_seqlens, cu_seqlens,
    head_mask_type, streaming_info,
    max_seqlen, max_seqlen,
    is_causal=True
)
```
Sources: [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:48-58](), [README.md:77-90]()

## Performance and Hybrid Patterns

Streaming attention significantly reduces computational complexity from $O(N^2)$ to $O(N \times (\text{sink} + \text{local}))$. The library is optimized for **Duo Attention** scenarios, where some heads are dense and others are streaming [README.md:117-119]().

### Hybrid Configuration Example
In a Duo Attention setup, one might allocate half the heads to dense and half to streaming:
```python
# 32 heads total: 16 streaming (-1), 16 dense (0)
head_mask_type = torch.tensor([-1] * 16 + [0] * 16, device='cuda', dtype=torch.int32)
```
Sources: [README.md:51-54](), [block_sparse_tests/fwd/test_performance/token_streaming.py:47]()

### Performance Metrics
On an A100 GPU with head dimension 128 and 32 heads:
*   **Block Streaming**: 1 sink block, 3 local blocks.
*   **Token Streaming**: 64 sink tokens, 256 local tokens.
*   **Speedup**: Observed significant latency reduction compared to dense FlashAttention2 as sequence length increases beyond 8k tokens [README.md:121-123]().

Sources: [README.md:111-123](), [block_sparse_tests/fwd/test_performance/token_streaming.py:14-15](), [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:14-15]()

---

# Page: Mixing Attention Patterns

# Mixing Attention Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_tests/fwd/test_correctness/utils.py](block_sparse_tests/fwd/test_correctness/utils.py)

</details>



## Purpose and Scope

This page documents how the Block-Sparse-Attention library enables the combination of different attention patterns across individual attention heads within the same model. This hybrid approach, often referred to as "Duo Attention," allows for flexible pattern assignment, potentially optimizing both computational efficiency and model accuracy.

Sources: [README.md:3-5](), [README.md:42-42](), [README.md:119-120]()

## Overview

The Block-Sparse-Attention system supports four primary patterns: dense attention, token-level streaming, block-level streaming, and block-sparse attention. Crucially, the library supports assigning different patterns for different heads using the `head_mask_type` parameter.

### Pattern Types and Head Mapping
The `head_mask_type` is a list of integers, where the length corresponds to the number of query heads. Each value dictates the mechanism for that specific head:

| `mask_type` Value | Attention Pattern | Description |
|:---|:---|:---|
| `0` | **Dense** | Full attention matrix calculation. |
| `-1` | **Streaming** | Token or block granularity streaming (e.g., [StreamingLLM](https://arxiv.org/abs/2309.17453)). |
| `1` | **Block-Sparse** | Uses `base_blockmask[0]` for the head's mask. |
| `n > 1` | **Block-Sparse** | Uses `base_blockmask[n-1]` for the head's mask. |

Sources: [README.md:27-46]()

## Code Entity Mapping: Pattern Dispatching

The following diagram bridges the high-level pattern selection to the internal implementation and function calls.

**Attention Pattern Dispatch Flow**
```mermaid
graph TD
    subgraph "Python API Layer"
        FUNC["block_sparse_attn_func"]
        STR_B["block_streaming_attn_func"]
        STR_T["token_streaming_attn_func"]
    end

    subgraph "Head Pattern Logic"
        HMT["head_mask_type (List[int])"]
        HMT -->|Index i| P0["mask_type = 0: Dense"]
        HMT -->|Index i| P1["mask_type = 1: Block-Sparse"]
        HMT -->|Index i| PN1["mask_type = -1: Streaming"]
    end

    subgraph "CUDA Backend"
        FWD["block_sparse_attn_cuda.fwd_block"]
        BWD["block_sparse_attn_cuda.bwd_block"]
    end

    FUNC -->|Calls| FWD
    STR_B -->|Calls| FWD
    STR_T -->|Calls| FWD
    
    P0 & P1 & PN1 -->|Encoded in| HMT_TENSOR["head_mask_type Tensor"]
    HMT_TENSOR --> FWD
    HMT_TENSOR --> BWD
```
Sources: [README.md:42-105](), [block_sparse_attn/block_sparse_attn_interface.py:146-186]()

## Implementation Details

The mixed pattern logic is implemented within the forward and backward CUDA kernels. The `head_mask_type` is passed as a `torch.Tensor` to the C++ bindings in `flash_api.cpp`.

### Data Flow in `block_sparse_attn_interface.py`
1. **Unpadding**: Input tensors `q`, `k`, and `v` are unpadded to handle variable sequence lengths using `cu_seqlens_q` and `cu_seqlens_k` [block_sparse_attn/block_sparse_attn_interface.py:168-171]().
2. **Mask Conversion**: If block-sparse patterns are used (`mask_type >= 1`), the `base_blockmask` is converted into a format optimized for CUDA traversal using `convert_blockmask`, `convert_blockmask_row_reverse`, or `convert_blockmask_col_reverse` [block_sparse_attn/block_sparse_attn_interface.py:41-103]().
3. **Kernel Dispatch**: The `head_mask_type` tensor is passed to `block_sparse_attn_cuda.fwd_block`, which iterates through heads and applies the corresponding logic based on the mask type [block_sparse_attn/block_sparse_attn_interface.py:169-185]().

### Hybrid Configuration Example
For an 8-head model:
```python
# head0, head1: Block-Sparse
# head2, head3, head4, head6: Dense
# head5, head7: Streaming
head_mask_type = [1, 1, 0, 0, 0, -1, 0, -1]
```
Sources: [README.md:50-54](), [block_sparse_attn/block_sparse_attn_interface.py:146-186]()

## Duo Attention Hybrid Approach

Duo Attention utilizes this mixing capability to optimize LLM inference by splitting heads between dense and streaming masks.

**Duo Attention Architecture**
```mermaid
flowchart LR
    QKV["Input Q, K, V"] --> DISPATCH["Head Dispatcher"]
    
    subgraph "Mixed Pattern Execution"
        DENSE["Dense Heads (mask_type=0)"]
        STREAM["Streaming Heads (mask_type=-1)"]
    end
    
    DISPATCH --> DENSE
    DISPATCH --> STREAM
    
    DENSE -->|"Full Matrix"| SOFTMAX["Softmax & Accumulation"]
    STREAM -->|"Sink + Local Tokens"| SOFTMAX
    
    SOFTMAX --> OUT["Combined Multi-head Output"]
    
    subgraph "Configuration (Duo Attention)"
        HMT_VALS["head_mask_type = [0, ..., -1, ...]"]
        SINFO["streaming_info: sink_size, local_size"]
    end
    
    HMT_VALS -.-> DISPATCH
    SINFO -.-> STREAM
```

### Performance Metrics
In a hybrid scenario (e.g., half dense, half streaming):
- **Token-level Streaming**: Typically configured with 64 sink tokens and 256 local tokens [README.md:123-123]().
- **Block-level Streaming**: Typically configured with 1 sink block and 3 local blocks (block size = 128) [README.md:123-123]().
- **Speedup**: This configuration on an A100 GPU shows significant performance gains compared to the dense FlashAttention baseline for long sequences [README.md:121-123]().

Sources: [README.md:117-124]()

## API Integration

The three main entry points all support the `head_mask_type` parameter for mixed pattern execution:

1.  **`block_sparse_attn_func`**: The most general interface, supporting dense, streaming, and block-sparse masks [README.md:59-73]().
2.  **`block_streaming_attn_func`**: Optimized for block-granularity streaming [README.md:77-89]().
3.  **`token_streaming_attn_func`**: Optimized for token-granularity streaming (forward pass only) [README.md:93-104]().

### Function Signatures
All functions require the `head_mask_type` and `streaming_info` tensors. If `head_mask_type` contains values $>0$, the `base_blockmask` must be provided to `block_sparse_attn_func`.

Sources: [README.md:59-104](), [block_sparse_attn/block_sparse_attn_interface.py:146-167]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_attn/__init__.py](block_sparse_attn/__init__.py)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_attn/utils/__init__.py](block_sparse_attn/utils/__init__.py)

</details>



This document provides comprehensive documentation for the Block-Sparse-Attention library's public API. It covers the three main attention functions, their parameters, and configuration options. For information about the theoretical foundations of different attention mechanisms, see [Attention Mechanisms](#2). For implementation details and internal architecture, see [Implementation Details](#4).

## Overview of the API

The Block-Sparse-Attention library exposes three main attention functions that implement different sparse attention patterns. Each function supports configuring the attention pattern at the head level through the `head_mask_type` parameter [block_sparse_attn/block_sparse_attn_interface.py:33-42]().

```mermaid
flowchart LR
    A["API Entry Points"] --> B["block_sparse_attn_func"]
    A --> C["block_streaming_attn_func"]
    A --> D["token_streaming_attn_func"]
    
    B --> E["Attention Patterns"]
    C --> E
    D --> E
    
    E --> F["Dense\n(head_mask_type=0)"]
    E --> G["Block Sparse\n(head_mask_type=1+)"]
    E --> H["Streaming\n(head_mask_type=-1)"]
    
    H --> I["Token Streaming\n(exact_streaming=True)"]
    H --> J["Block Streaming\n(exact_streaming=False)"]
```

Sources: [block_sparse_attn/__init__.py:3-7](), [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

## Common Parameters

All three attention functions share several common parameters. For a detailed explanation of each, see [Parameters and Configuration](#3.2).

| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | Tensor | Query tensor (unpadded), shape `[total_q, num_heads, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1261]() |
| `k` | Tensor | Key tensor (unpadded), shape `[total_k, num_heads_k, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1262]() |
| `v` | Tensor | Value tensor (unpadded), shape `[total_k, num_heads_k, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1263]() |
| `cu_seqlens_q` | Tensor | Cumulative sum of query sequence lengths, shape `[batch_size + 1]` [block_sparse_attn/block_sparse_attn_interface.py:1264]() |
| `cu_seqlens_k` | Tensor | Cumulative sum of key sequence lengths, shape `[batch_size + 1]` [block_sparse_attn/block_sparse_attn_interface.py:1265]() |
| `head_mask_type` | List[int] | Specifies attention pattern for each head (0=dense, -1=streaming, 1+=blocksparse) [block_sparse_attn/block_sparse_attn_interface.py:1266]() |
| `streaming_info` | Tuple | Contains `(sink_k, sink_v, sink_len, local_len)` for streaming configuration [block_sparse_attn/block_sparse_attn_interface.py:1267]() |
| `max_seqlen_q_` | int | Maximum query sequence length [block_sparse_attn/block_sparse_attn_interface.py:1269]() |
| `max_seqlen_k_` | int | Maximum key sequence length [block_sparse_attn/block_sparse_attn_interface.py:1270]() |
| `return_attn_probs` | bool | Whether to return attention probabilities [block_sparse_attn/block_sparse_attn_interface.py:1276]() |

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

### Head Mask Type Parameter

The `head_mask_type` parameter is a list of integers (converted to a `torch.Tensor` internally) with length equal to the number of query heads. Each integer specifies the attention pattern for the corresponding head:

- `0`: Dense attention (full attention matrix).
- `-1`: Streaming attention (either token-level or block-level).
- `1+`: Block-sparse attention using the provided block mask at index `head_mask_type - 1`.

```mermaid
flowchart TD
    A["head_mask_type = [1, 1, 0, 0, -1, -1]"] --> B["Head 0, 1: Block Sparse"]
    A --> C["Head 2, 3: Dense"]
    A --> D["Head 4, 5: Streaming"]
    
    B --> E["Uses base_blockmask[0]"]
    D --> F["Uses streaming_info config"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1336-1345]()

## Main Functions

For details on signatures and usage patterns, see [Main Functions](#3.1).

### block_sparse_attn_func

This is the primary entry point, supporting dense, streaming, and block-sparse patterns simultaneously via the `BlockSparseAttnFunc` autograd class [block_sparse_attn/block_sparse_attn_interface.py:1260-1384]().

#### Unique Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_blockmask` | List[Tensor] | List of 0-1 block masks for block-sparse heads [block_sparse_attn/block_sparse_attn_interface.py:1268]() |
| `p_dropout` | float | Dropout probability [block_sparse_attn/block_sparse_attn_interface.py:1271]() |
| `softmax_scale` | float | Scale factor for softmax, defaults to `1/sqrt(head_dim)` [block_sparse_attn/block_sparse_attn_interface.py:1272]() |
| `is_causal` | bool | Whether to use causal attention [block_sparse_attn/block_sparse_attn_interface.py:1273]() |
| `exact_streaming` | bool | If True, uses token-level streaming; if False, uses block-level streaming [block_sparse_attn/block_sparse_attn_interface.py:1274]() |

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

### block_streaming_attn_func

A specialized wrapper for block-level streaming attention (fixed 128x128 block size). It sets `exact_streaming=False` and `is_causal=True` by default [block_sparse_attn/block_sparse_attn_interface.py:1416-1443]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1416-1429]()

### token_streaming_attn_func

A specialized wrapper for token-level streaming attention as described in StreamingLLM. It sets `exact_streaming=True` [block_sparse_attn/block_sparse_attn_interface.py:1387-1413]().

**Note**: Backward pass is not supported for token-level streaming [block_sparse_attn/block_sparse_attn_interface.py:1412]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1387-1400]()

## Data Structures

### streaming_info

The `streaming_info` parameter is a tuple that configures streaming attention [block_sparse_attn/block_sparse_attn_interface.py:1267]():

```python
streaming_info = (sink_k, sink_v, sink_len, local_len)
```

- **sink_k / sink_v**: Tensors containing key/value sinks.
- **sink_len / local_len**: Represent token counts for `token_streaming` and block counts for `block_streaming`.

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1309-1324]()

### base_blockmask

A list of 0-1 tensors representing block-level masks. These are internally converted using `convert_blockmask` to a format compatible with the CUDA kernels [block_sparse_attn/block_sparse_attn_interface.py:41-72]().

```mermaid
flowchart TD
    A["base_blockmask = [mask1, mask2]"]
    
    B["Head with head_mask_type=1"] --> C["Uses mask1"]
    D["Head with head_mask_type=2"] --> E["Uses mask2"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1336-1345]()

## Input/Output Tensor Flow

The following diagram illustrates how data flows through the attention functions:

```mermaid
flowchart LR
    A["Input: q, k, v\n(Unpadded)"] --> B["maybe_contiguous\ncheck"]
    
    B --> C["Select attention function"]
    C --> D["block_sparse_attn_func"]
    C --> E["block_streaming_attn_func"]
    C --> F["token_streaming_attn_func"]
    
    D & E & F --> G["BlockSparseAttnFunc.apply"]
    
    G --> H["CUDA kernel execution\n(fwd_block / bwd_block)"]
    
    H --> I["Output: out\n(Unpadded)"]
    H --> J["Optional: softmax_lse / rng_state"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:147-186](), [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

## Supported Configurations

The library supports the following hardware and software configurations:

1. **Data types**: `fp16` and `bf16` [block_sparse_attn/block_sparse_attn_interface.py:1293-1294]().
2. **Head dimensions**: Up to 256, with optimized kernels for 32, 64, 128, 160, 192, 224, 256 [block_sparse_attn/block_sparse_attn_interface.py:9-37]().
3. **GPU Architectures**: SM80 (A100), SM86/89 (Ada/Ampere), and SM90 (Hopper) [block_sparse_attn/block_sparse_attn_interface.py:12-15]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-38]()

---

# Page: Main Functions

# Main Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/__init__.py](block_sparse_attn/__init__.py)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_attn/utils/__init__.py](block_sparse_attn/utils/__init__.py)

</details>



## Introduction

This page documents the three main functions of the Block-Sparse-Attention library that serve as the primary interface for accessing different attention mechanisms. These functions implement various sparse attention patterns to optimize LLM inference performance by reducing computational costs.

The library is built upon FlashAttention 2.4.2 and supports dense, token-level streaming, block-level streaming, and block-sparse attention patterns [README.md:1-5]().

Sources: [README.md:1-5](), [block_sparse_attn/__init__.py:3-7]()

## Function Overview

The library exposes its core functionality through three primary Python functions defined in the interface module.

```mermaid
graph TD
    subgraph "Python API Space"
        A["block_sparse_attn_func"]:::code
        B["block_streaming_attn_func"]:::code
        C["token_streaming_attn_func"]:::code
    end

    subgraph "Internal Autograd Space"
        D["BlockSparseAttnFunc"]:::code
    end

    subgraph "CUDA Backend Space"
        E["block_sparse_attn_cuda.fwd_block"]:::code
        F["block_sparse_attn_cuda.bwd_block"]:::code
    end

    A --> D
    B --> D
    C --> D
    D -- "Forward Pass" --> E
    D -- "Backward Pass" --> F

    classDef code font-family:monospace,stroke-width:1px;
```

The Block-Sparse-Attention library provides three core functions that implement different attention patterns:

1. `block_sparse_attn_func`: The most comprehensive function supporting all attention patterns [README.md:59-73]().
2. `block_streaming_attn_func`: Specialized for block-level streaming attention [README.md:77-89]().
3. `token_streaming_attn_func`: Specialized for token-level streaming attention (forward pass only) [README.md:93-104]().

Each function allows for specifying different attention patterns for different heads within the same model using the `head_mask_type` parameter [README.md:42-44]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:214-368](), [README.md:42-104]()

## The BlockSparseAttnFunc Autograd Class

All three interface functions are wrappers around the `BlockSparseAttnFunc` class, which inherits from `torch.autograd.Function`. This class manages the lifecycle of the attention operation, including tensor preparation and dispatching to CUDA kernels.

### Forward Pass Lifecycle
1. **Input Preparation**: Tensors `q`, `k`, and `v` are checked for contiguity using `maybe_contiguous` [block_sparse_attn/block_sparse_attn_interface.py:115-116]().
2. **Block Size Determination**: The kernel block sizes (M and N) are determined based on GPU capability and head dimension via `_get_block_size` [block_sparse_attn/block_sparse_attn_interface.py:9-37]().
3. **Kernel Dispatch**: The static `forward` method calls `block_sparse_attn_cuda.fwd_block` [block_sparse_attn/block_sparse_attn_interface.py:214-250]().
4. **Context Storage**: Intermediate results like `LSE` (LogSumExp) and `rng_state` are saved for the backward pass [block_sparse_attn/block_sparse_attn_interface.py:251-267]().

### Backward Pass Lifecycle
1. **Input Retrieval**: Retrieves saved tensors and RNG states from the context [block_sparse_attn/block_sparse_attn_interface.py:276-285]().
2. **Gradient Computation**: Calls `block_sparse_attn_cuda.bwd_block` to compute gradients for `dq`, `dk`, and `dv` [block_sparse_attn/block_sparse_attn_interface.py:286-306]().
3. **Deterministic Handling**: If `deterministic=True`, it uses an atomic-add based kernel for `dq` to ensure reproducible results [block_sparse_attn/block_sparse_attn_interface.py:308-326]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-37](), [block_sparse_attn/block_sparse_attn_interface.py:214-326]()

## Detailed Function Descriptions

### 1. `block_sparse_attn_func`
This is the most versatile function, supporting all attention patterns. It converts the provided `base_blockmask` into a format optimized for the CUDA kernels [block_sparse_attn/block_sparse_attn_interface.py:330-368]().

```python
# Signature
block_sparse_attn_func(
    q_unpad, k_unpad, v_unpad, cu_seqlens_q, cu_seqlens_k,
    head_mask_type, streaming_info, base_blockmask,
    max_seqlen_q_, max_seqlen_k_, p_dropout, ...
)
```

It uses `convert_blockmask` to transform the 0-1 mask into a column-major format where indices are bit-packed with metadata (first/last nonzero indicators) [block_sparse_attn/block_sparse_attn_interface.py:41-72]().

### 2. `block_streaming_attn_func`
Optimized for block-level streaming (block size = 128). It automatically sets `exact_streaming=False` and `is_causal=True` [block_sparse_attn/block_sparse_attn_interface.py:371-397]().

### 3. `token_streaming_attn_func`
Specialized for token-level streaming (e.g., StreamingLLM). **Note: The backward pass is not yet supported for this function** [README.md:94-95](). It sets `exact_streaming=True` and `is_causal=True` [block_sparse_attn/block_sparse_attn_interface.py:400-424]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:41-72](), [block_sparse_attn/block_sparse_attn_interface.py:330-424](), [README.md:94-95]()

## Attention Patterns and `head_mask_type`

The `head_mask_type` parameter allows for "Duo Attention" or hybrid patterns where different heads use different masks [README.md:117-119]().

```mermaid
flowchart TD
    A["head_mask_type[head_id]"]:::code --> B{Value?}
    B -->|0| C["Dense Attention"]:::code
    B -->|-1| D["Streaming Attention"]:::code
    B -->|1+| E["Block Sparse Attention"]:::code
    
    D --> D1{"exact_streaming?"}
    D1 -->|True| D2["Token-level (exact)"]
    D1 -->|False| D3["Block-level"]

    E --> E1["Uses base_blockmask[val-1]"]

    classDef code font-family:monospace;
```

| `head_mask_type` Value | Pattern | Source |
|:---|:---|:---|
| `0` | Dense Attention | [README.md:46]() |
| `-1` | Streaming (Block or Token) | [README.md:46]() |
| `1+` | Block-Sparse (using index `val-1`) | [README.md:46]() |

Sources: [README.md:42-55](), [block_sparse_attn/block_sparse_attn_interface.py:41-72]()

## Technical Specifications

The library supports high-performance execution on modern NVIDIA architectures:
- **Data Types**: `fp16` and `bf16` (bf16 requires SM80+ like A100/H100/B200) [README.md:141-143]().
- **Head Dimensions**: 32, 64, 128 [README.md:144-145]().
- **Block Size**: Internally fixed to 128 for most streaming/sparse operations [README.md:35-38]().

The internal `_get_block_size` function dynamically adjusts the tiling size based on the hardware capability (SM80, SM8x, SM90) and whether dropout or causality is enabled to maximize occupancy [block_sparse_attn/block_sparse_attn_interface.py:9-37]().

Sources: [README.md:141-145](), [block_sparse_attn/block_sparse_attn_interface.py:9-37]()

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [csrc/block_sparse_attn/flash_api.cpp](csrc/block_sparse_attn/flash_api.cpp)

</details>



This page provides a comprehensive reference for all parameters and configuration options in the Block-Sparse-Attention library's API. It covers parameters for all three main attention functions: block sparse attention, block streaming attention, and token streaming attention. For information on the functionality of these attention mechanisms, see [Attention Mechanisms](#2).

## Parameter Overview

The Block-Sparse-Attention library provides three main function interfaces, each supporting different attention patterns with various configuration options. These interfaces eventually dispatch to the `Flash_fwd_params` or `Flash_bwd_params` structures in the C++ backend.

```mermaid
flowchart TD
    A["Block-Sparse-Attention API"] --> B["block_sparse_attn_func"]
    A --> C["block_streaming_attn_func"]
    A --> D["token_streaming_attn_func"]
    
    B --> E["Supports All Patterns"]
    E --> E1["Dense Attention (head_mask_type=0)"]
    E --> E2["Streaming Attention (head_mask_type=-1)"]
    E --> E3["Block-Sparse Attention (head_mask_type=1+)"]
    
    C --> F["Specialized for Block Streaming\nFixed block_size=128"]
    D --> G["Specialized for Token Streaming\nToken-level granularity"]
```

Sources: [README.md:42-56](), [README.md:59-74](), [README.md:77-90](), [README.md:93-105]()

## Common Parameters

The following parameters are common across all three main attention functions:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `q_unpad` | Query tensor with padding removed | Tensor | Yes |
| `k_unpad` | Key tensor with padding removed | Tensor | Yes |
| `v_unpad` | Value tensor with padding removed | Tensor | Yes |
| `cu_seqlens_q` | Cumulative sequence lengths for queries | Tensor | Yes |
| `cu_seqlens_k` | Cumulative sequence lengths for keys | Tensor | Yes |
| `head_mask_type` | Specifies attention pattern per head | List[int] | Yes |
| `streaming_info` | Configuration for streaming attention | Dict | Yes |
| `max_seqlen_q` | Maximum sequence length for queries | int | Yes |
| `max_seqlen_k` | Maximum sequence length for keys | int | Yes |
| `deterministic` | Use deterministic algorithms | bool | No (Default: False) |
| `softmax_scale` | Scale factor for softmax | float | No (Default: None) |
| `return_attn_probs` | Return attention probabilities | bool | No (Default: False) |

Sources: [README.md:60-73](), [README.md:79-89](), [README.md:95-104]()

### Input Tensor Formats (Unpadded)

The library uses unpadded (varlen) formats to optimize memory. The tensors are stored as a single contiguous block of tokens.

```mermaid
flowchart LR
    subgraph "q_unpad Tensor [total_q, num_heads, head_dim]"
      Q1["Seq 1 Tokens"]
      Q2["Seq 2 Tokens"]
      Q3["Seq N Tokens"]
    end
    
    subgraph "Supported Hardware Constraints"
      E["head_dim: 32, 64, or 128"]
      F["Datatype: fp16 or bf16"]
    end

    Q1 --> Q2 --> Q3
```

- `total_q`: Total tokens across all sequences in the batch.
- `head_dim`: Dimension per head. The backend supports specific dimensions: 32, 64, 128 [README.md:144-145]().
- `Datatype`: Supports `fp16` and `bf16` (Ampere+ required for `bf16`) [README.md:143-143]().

Sources: [README.md:141-145](), [csrc/block_sparse_attn/flash_api.cpp:61-73]()

### Sequence Length Parameters (`cu_seqlens`)

Because the input tensors are unpadded, `cu_seqlens_q` and `cu_seqlens_k` are required to delineate sequence boundaries within the flat `total_q` or `total_k` dimension.

- **`cu_seqlens_q`**: A tensor of shape `[batch_size + 1]`. `cu_seqlens_q[i]` indicates the start index of sequence `i` in the query tensor.
- **`max_seqlen_q`**: The length of the longest query sequence in the batch.

In the C++ API, these are mapped to `params.cu_seqlens_q` and `params.cu_seqlens_k` [csrc/block_sparse_attn/flash_api.cpp:82-83]().

Sources: [README.md:62-66](), [csrc/block_sparse_attn/flash_api.cpp:97-100]()

### Attention Pattern Configuration (`head_mask_type`)

The `head_mask_type` is a list of integers (one per query head) that determines the sparsity pattern for that specific head.

| Value | Meaning | Implementation Detail |
|-------|---------|-----------------------|
| `0` | **Dense** | Standard FlashAttention path. |
| `-1` | **Streaming** | Uses `streaming_info` (either block or exact). |
| `1+` | **Block-Sparse** | Uses `base_blockmask[value - 1]`. |

Sources: [README.md:44-46](), [README.md:50-54]()

## Block Mask Configuration

For block-sparse heads (`head_mask_type >= 1`), the library requires a `base_blockmask`.

### Block Dimensions
The library generally assumes a block size of **128x128** for the sparsity mask, though internal CUDA kernels may use smaller tiles (e.g., 128x64 or 64x64) depending on the GPU architecture and `head_dim` to optimize register pressure [block_sparse_attn/block_sparse_attn_interface.py:9-37]().

### Mask Conversion Logic
The library provides utilities to convert standard 0-1 PyTorch masks into the format required by the CUDA kernels:
- **`convert_blockmask`**: Converts to a column-major format with metadata bits for row boundaries [block_sparse_attn/block_sparse_attn_interface.py:41-72]().
- **`convert_blockmask_row_reverse`**: Flips the mask for specific traversal requirements [block_sparse_attn/block_sparse_attn_interface.py:75-88]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-37](), [block_sparse_attn/block_sparse_attn_interface.py:41-53]()

## Streaming Configuration (`streaming_info`)

The `streaming_info` dictionary defines the attention window for streaming heads.

| Mode | Parameter | Description |
|------|-----------|-------------|
| **Token-level** | `sink_tokens` | Number of initial tokens to always attend to (e.g., 64). |
| | `local_tokens` | Sliding window of recent tokens (e.g., 256). |
| **Block-level** | `sink_blocks` | Number of initial 128-token blocks to attend to (e.g., 1). |
| | `local_blocks` | Sliding window of recent 128-token blocks (e.g., 3). |

Sources: [README.md:32-37](), [README.md:123-123]()

## Additional API Arguments

- **`softmax_scale`**: The scaling factor applied before softmax (usually $1/\sqrt{d}$). If `None`, it defaults to $1/\sqrt{head\_dim}$ [csrc/block_sparse_attn/flash_api.cpp:105-106]().
- **`is_causal`**: If `True`, applies a causal mask (tokens only attend to previous tokens). For streaming attention, this is typically `True` [README.md:70-70](), [README.md:87-87]().
- **`p_dropout`**: Probability of dropping out an attention weight. Only supported in `block_sparse_attn_func` and `block_streaming_attn_func` (backward pass) [README.md:67-67](), [README.md:84-84]().
- **`exact_streaming`**: Boolean flag in `block_sparse_attn_func`. If `True`, uses token-granularity streaming; if `False`, uses block-granularity [README.md:71-71]().

## Parameter Data Flow (Python to C++)

The following diagram bridges the Python API entities to the underlying C++ `Flash_fwd_params` structure.

```mermaid
flowchart LR
    subgraph Python_API ["Python API (block_sparse_attn_interface.py)"]
        PA1["q_unpad"]
        PA2["cu_seqlens_q"]
        PA3["softmax_scale"]
        PA4["is_causal"]
    end

    subgraph CPP_Struct ["C++ Struct (flash.h / flash_api.cpp)"]
        CP1["params.q_ptr"]
        CP2["params.cu_seqlens_q"]
        CP3["params.scale_softmax"]
        CP4["params.is_causal"]
    end

    PA1 -- "data_ptr()" --> CP1
    PA2 -- "static_cast<int*>" --> CP2
    PA3 -- "float" --> CP3
    PA4 -- "window_size logic" --> CP4
```

Sources: [csrc/block_sparse_attn/flash_api.cpp:29-53](), [csrc/block_sparse_attn/flash_api.cpp:61-125](), [block_sparse_attn/block_sparse_attn_interface.py:169-185]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/block_sparse_attn/flash_api.cpp](csrc/block_sparse_attn/flash_api.cpp)
- [csrc/block_sparse_attn/src/flash_fwd_kernel.h](csrc/block_sparse_attn/src/flash_fwd_kernel.h)

</details>



This document provides a technical deep dive into the internal implementation of the Block-Sparse-Attention library. It covers the CUDA kernel architecture, memory management, and optimization techniques used to implement various attention mechanisms. For information about the API and usage patterns, see [API Reference](#3).

## 1. CUDA Kernel Architecture

The Block-Sparse-Attention library is implemented using optimized CUDA kernels that achieve high performance on NVIDIA GPUs. The kernels are built on top of the FlashAttention 2.4.2 foundation with additional optimizations for sparse attention patterns. For deep technical details on the tiling strategy and kernel specialization, see [CUDA Kernel Architecture](#4.1).

### 1.1 Core Kernel Structure

The CUDA kernels follow a block-based processing approach where each thread block handles a segment of the attention computation. The top-level kernel `compute_block_attn` dispatches to specific implementations based on the `head_mask_type`.

```mermaid
flowchart TD
    A["compute_block_attn (flash_fwd_kernel.h)"] --> B{"head_mask_type filtering"}
    B -->|"mask_type == 0"| C["compute_attn_1rowblock\n(Dense Attention)"]
    B -->|"mask_type > 0"| D["compute_block_attn_1rowblock\n(Block Sparse)"]
    B -->|"mask_type < 0"| E["compute_block_attn_1rowblock\n(Streaming)"]
    
    C & D & E --> F["Memory Loading\n(cp_async Q, K, V)"]
    F --> G["Matrix Multiplication\n(MMA Q * K^T)"]
    G --> H["Apply Pattern-Specific Mask\n(flash_blockmask.h)"]
    H --> I["Online Softmax & Rescale\n(softmax_rescale_o_block)"]
    I --> J["Matrix Multiplication with V"]
    J --> K["Output Storage\n(gmem_tiled_copy_O)"]
```

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1844-1888](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:114-117]()

### 1.2 Kernel Variants

The system implements three main types of attention mechanisms, each with its own kernel implementation logic specialized for its sparsity pattern:

| Attention Type | Internal Function | Description |
|----------------|----------|-------------|
| Dense Attention | `compute_attn_1rowblock` | Standard dense attention where every query attends to every key. |
| Block Sparse Attention | `compute_block_attn_1rowblock` | Attention limited to specific blocks defined by a `base_blockmask`. Uses `fwdIterator` to skip zero-blocks. |
| Streaming Attention | `compute_block_attn_1rowblock` | Attention limited to local context plus global sink tokens/blocks. Uses `Is_streaming=true` specialization. |

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:114-642](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:646-1260]()

## 2. Memory Management

Efficient memory management is crucial for the performance of attention mechanisms on GPUs. The library implements a sophisticated memory handling strategy to minimize global memory access and maximize bandwidth utilization.

### 2.1 Memory Layout and Transfers

The implementation uses CuTe (CUDA Templates) to define sophisticated tiling and swizzling layouts that map global memory to shared memory and registers.

```mermaid
flowchart LR
    subgraph "GPU Global Memory"
        gQ["q_ptr (Q)"]
        gK["k_ptr (K)"]
        gV["v_ptr (V)"]
        gO["o_ptr (O)"]
        gLSE["softmax_lse_ptr"]
    end
    
    subgraph "GPU Shared Memory (smem_)"
        sQ["Shared Memory Q"]
        sK["Shared Memory K"]
        sV["Shared Memory V"]
        sVt["Transposed Smem V"]
        sO["Shared Memory O"]
    end
    
    subgraph "Register Space"
        rQ["rQ (Fragment)"]
        rS["rS (Accumulator)"]
        rO["rO (Output Acc)"]
        rMax["scores_max"]
        rSum["scores_sum"]
    end
    
    gQ --> |"gmem_tiled_copy_QKV"| sQ
    gK --> |"gmem_tiled_copy_QKV"| sK
    gV --> |"gmem_tiled_copy_QKV"| sV
    
    sQ --> |"smem_tiled_copy_Q"| rQ
    sK --> |"MMA"| rS
    
    rS --> |"Softmax/Mask"| rO
    sVt --> |"smem_tiled_copy_V"| rO
    
    rO --> |"smem_tiled_copy_O"| sO
    sO --> |"gmem_tiled_copy_O"| gO
    rMax & rSum --> gLSE
```

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:213-221](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:247-259](), [csrc/block_sparse_attn/flash_api.cpp:61-71]()

### 2.2 Memory Optimization Techniques

Several memory optimization techniques are employed:

1. **Tiled Memory Accesses**: Uses CuTe `TiledCopy` and `TiledMma` to improve memory coalescing and reduce bank conflicts.
2. **Register Usage**: Critical data like attention scores (`rS`) and partial outputs (`rO`) are kept in registers to minimize shared memory pressure.
3. **Asynchronous Memory Transfers**: Uses CUDA's `cp_async` via CuTe to overlap global-to-shared memory transfers with compute.
4. **Shared Memory Reuse**: In certain configurations, Q and K/V shared memory buffers are overlapped to save space.

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:776-783](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:311-328]()

## 3. Performance Considerations

The implementation is optimized for modern GPU architectures (SM80/A100, SM90/H100). For a detailed discussion on tradeoffs and benchmarks, see [Performance Considerations](#4.2).

### 3.1 Tiling and Specialization
The kernel uses a default block size of 128 (e.g., `kBlockM=128`, `kBlockN=128`) which is chosen to balance occupancy and register pressure. Kernels are specialized via template parameters for:
- **Head Dimension**: Optimized paths for `d=64`, `128`, etc.
- **Precision**: Support for `fp16` and `bf16`.
- **Causality**: Special logic for causal masks to skip upper-triangular computation.

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:128-132](), [csrc/block_sparse_attn/flash_api.cpp:58]()

### 3.2 Online Softmax
To avoid multiple passes over the data, the implementation uses "Online Softmax" (rescaling). This allows the kernel to update the running maximum and sum of exponentials as it iterates through key blocks.

```cpp
// From flash_fwd_kernel.h: softmax_rescale_o_block
float scores_scale = exp2f((scores_max_prev(mi) - scores_max_cur) * softmax_scale_log2);
scores_sum(mi) *= scores_scale;
for (int ni = 0; ni < size<1>(acc_o_rowcol); ++ni) { acc_o_rowcol(mi, ni) *= scores_scale; }
```

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:67-95]()

## 4. Implementation Details Navigation

This section provides a high-level entry point to the detailed technical documentation.

*   **[CUDA Kernel Architecture](#4.1)**: Explains the internal structure of `flash_api.cpp` and the CuTe-based kernels in `flash_fwd_kernel.h` and `flash_bwd_kernel.h`.
*   **[Performance Considerations](#4.2)**: Discusses the impact of block sizes, GPU architectures, and the efficiency of sparse vs. dense computation.

---

# Page: CUDA Kernel Architecture

# CUDA Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/block_sparse_attn/flash_api.cpp](csrc/block_sparse_attn/flash_api.cpp)
- [csrc/block_sparse_attn/src/alibi.h](csrc/block_sparse_attn/src/alibi.h)
- [csrc/block_sparse_attn/src/block_info.h](csrc/block_sparse_attn/src/block_info.h)
- [csrc/block_sparse_attn/src/flash.h](csrc/block_sparse_attn/src/flash.h)
- [csrc/block_sparse_attn/src/flash_blockmask.h](csrc/block_sparse_attn/src/flash_blockmask.h)
- [csrc/block_sparse_attn/src/flash_bwd_kernel.h](csrc/block_sparse_attn/src/flash_bwd_kernel.h)
- [csrc/block_sparse_attn/src/flash_bwd_launch_template.h](csrc/block_sparse_attn/src/flash_bwd_launch_template.h)
- [csrc/block_sparse_attn/src/flash_fwd_kernel.h](csrc/block_sparse_attn/src/flash_fwd_kernel.h)
- [csrc/block_sparse_attn/src/flash_fwd_launch_template.h](csrc/block_sparse_attn/src/flash_fwd_launch_template.h)
- [csrc/block_sparse_attn/src/generate_kernels.py](csrc/block_sparse_attn/src/generate_kernels.py)
- [csrc/block_sparse_attn/src/hardware_info.h](csrc/block_sparse_attn/src/hardware_info.h)
- [csrc/block_sparse_attn/src/namespace_config.h](csrc/block_sparse_attn/src/namespace_config.h)
- [csrc/block_sparse_attn/src/philox.cuh](csrc/block_sparse_attn/src/philox.cuh)
- [csrc/block_sparse_attn/src/softmax.h](csrc/block_sparse_attn/src/softmax.h)
- [csrc/block_sparse_attn/src/static_switch.h](csrc/block_sparse_attn/src/static_switch.h)
- [csrc/block_sparse_attn/src/utils.h](csrc/block_sparse_attn/src/utils.h)

</details>



This document explains the design and implementation of the CUDA kernels that power the Block-Sparse-Attention library. These kernels are performance-critical components responsible for efficiently computing attention with various sparsity patterns on NVIDIA GPUs.

## Overview

The CUDA kernels in this library are built on a specialized fork of the FlashAttention-2 architecture, extended to support block-sparse and streaming patterns. The implementation utilizes CUDA C++ with the **CuTe** (CUDA Templates) library and **CUTLASS** for high-performance tensor operations and memory management [csrc/block_sparse_attn/src/flash_fwd_kernel.h:13-17]().

Key architectural features include:
- **Flash API Bindings**: PyTorch C++ extensions in `flash_api.cpp` that manage tensor validation and parameter orchestration [csrc/block_sparse_attn/flash_api.cpp:9-27]().
- **Tiled Execution**: Tiling strategies defined in `flash_fwd_kernel.h` and `flash_bwd_kernel.h` using CuTe layouts for efficient memory throughput [csrc/block_sparse_attn/src/flash_fwd_kernel.h:30-31]().
- **Kernel Specialization**: Extensive use of C++ templates and static switching to generate optimized kernels for specific head dimensions, data types (FP16/BF16), and causality [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:38-65]().
- **Blockmask Traversal**: Specialized iterators for navigating block-sparse, streaming, and dense masks [csrc/block_sparse_attn/src/flash_blockmask.h:10-175]().

Sources: [csrc/block_sparse_attn/flash_api.cpp:1-27](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:8-31](), [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:38-65]()

## Kernel Hierarchy and Dispatch

The library uses a dispatch system that bridges PyTorch tensors to low-level CUDA kernels. The entry points are `mha_varlen_fwd_block` and `mha_varlen_bwd_block` [csrc/block_sparse_attn/flash_api.cpp:189-191]().

### Forward Dispatch Logic
The forward pass dispatches through `run_mha_fwd_block_`, which branches into specialized functions for different head dimensions (32, 64, 128) [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:69-112]().

```mermaid
flowchart TD
    A["mha_varlen_fwd_block (PyTorch Bindings)"] --> B["Flash_fwd_params (Struct Initialization)"]
    B --> C["run_mha_fwd_block_ (Template Dispatch)"]
    C --> D{"Head Dim / DType / Causal"}
    D --> E["run_mha_fwd_block_hdim128"]
    E --> F["flash_fwd_block_kernel"]
    F --> G["compute_block_attn (Main Loop)"]
```

Sources: [csrc/block_sparse_attn/flash_api.cpp:189-191](), [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:18-22](), [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:69-112]()

## Blockmask Traversal & Iterators

A core innovation is the `fwdIterator` system in `flash_blockmask.h`. These classes abstract the complexity of different attention patterns, allowing the main kernel loop to remain agnostic of the specific sparsity type.

| Class | Description | Implementation Details |
| :--- | :--- | :--- |
| `fwdBlockmask` | General block-sparse | Traverses `params.blockmask` based on `m_block_dim` and `n_block_dim` [csrc/block_sparse_attn/src/flash_blockmask.h:175-180](). |
| `fwdStreaming` | StreamingLLM pattern | Calculates `sink_block_num` and `local_block_num` to define valid K-blocks [csrc/block_sparse_attn/src/flash_blockmask.h:15-22](). |
| `fwdExactStreaming` | Token-level streaming | Finer granularity for exact sliding window boundaries [csrc/block_sparse_attn/src/flash_blockmask.h:92-103](). |
| `fwdDense` | Standard attention | Returns a continuous range of blocks, optionally causal [csrc/block_sparse_attn/src/flash_blockmask.h:258-265](). |

Sources: [csrc/block_sparse_attn/src/flash_blockmask.h:15-265]()

## Forward Kernel Architecture (`flash_fwd_kernel.h`)

The forward kernel implements **Online Softmax** to avoid storing the full $QK^T$ matrix.

### Online Softmax Rescaling
The function `softmax_rescale_o_block` handles the iterative update of the output accumulator $O$ and the Log-Sum-Exp (LSE) values. It rescales previous partial results when a new maximum score is found in the current block [csrc/block_sparse_attn/src/flash_fwd_kernel.h:67-95]().

### Tiling and Memory Flow
1.  **Smem Loading**: Q, K, and V blocks are loaded into shared memory (`sQ`, `sK`, `sV`) using `cp.async` for overlapping with computation [csrc/block_sparse_attn/src/flash_fwd_kernel.h:334-350]().
2.  **MMA**: Tiled Matrix-Matrix Addition (MMA) is performed using CuTe fragments [csrc/block_sparse_attn/src/flash_fwd_kernel.h:352-360]().
3.  **Blockmask Check**: The `fwdIterator` determines if the current `n_block` should be skipped or processed [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1150-1170]().

Sources: [csrc/block_sparse_attn/src/flash_fwd_kernel.h:67-95](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:334-360](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1150-1170]()

## Backward Kernel Architecture (`flash_bwd_kernel.h`)

The backward pass is significantly more complex, involving the computation of $dQ$, $dK$, and $dV$.

### Parallelization Strategy
The backward kernel supports parallelization across the `seqlen_k` dimension using an atomic accumulation strategy (`dq_accum_ptr`) [csrc/block_sparse_attn/src/flash.h:156-158]().

### Key Functions
-   **`compute_dot_do_o`**: Computes the dot product of $dO$ and $O$ to get the $dSoftmax$ sum required for the gradient of the softmax function [csrc/block_sparse_attn/src/flash_bwd_kernel.h:114-140]().
-   **`compute_block_dq_dk_dv_seqk_parallel`**: The main backward loop that iterates through the blockmask to compute gradients [csrc/block_sparse_attn/src/flash_bwd_kernel.h:109640]().

Sources: [csrc/block_sparse_attn/src/flash.h:156-158](), [csrc/block_sparse_attn/src/flash_bwd_kernel.h:114-140](), [csrc/block_sparse_attn/src/flash_bwd_launch_template.h:39-42]()

## Supporting Headers

-   **`flash.h`**: Defines the `Flash_fwd_params` and `Flash_bwd_params` structures which act as the single source of truth for kernel configuration [csrc/block_sparse_attn/src/flash.h:53-185]().
-   **`block_info.h`**: Provides `BlockInfo`, a utility for calculating sequence offsets and actual sequence lengths in variable-length batches [csrc/block_sparse_attn/src/block_info.h:12-43]().
-   **`alibi.h`**: Implements ALiBi (Attention with Linear Biases) by injecting slopes into the attention scores before softmax [csrc/block_sparse_attn/src/alibi.h:17-61]().
-   **`static_switch.h`**: Contains macros like `BOOL_SWITCH` and `FP16_SWITCH` to handle compile-time template instantiation [csrc/block_sparse_attn/src/static_switch.h]().
-   **`philox.cuh`**: Provides RNG state management for dropout using the Philox algorithm [csrc/block_sparse_attn/src/philox.cuh]().

Sources: [csrc/block_sparse_attn/src/flash.h:53-185](), [csrc/block_sparse_attn/src/block_info.h:12-43](), [csrc/block_sparse_attn/src/alibi.h:17-61]()

## Code Entity Mapping

The following diagram maps high-level system concepts to specific code entities in the `csrc` directory.

```mermaid
classDiagram
    class Flash_fwd_params {
        +void* q_ptr
        +int* blockmask
        +int* head_mask_type
        +int window_size_left
    }
    class fwdIteratorBase {
        <<interface>>
        +mask_val(block_col_idx)
    }
    class compute_block_attn {
        <<kernel_impl>>
        +softmax_rescale_o_block()
    }
    class mha_varlen_fwd_block {
        <<binding>>
        +set_params_fprop()
    }

    mha_varlen_fwd_block ..> Flash_fwd_params : initializes
    Flash_fwd_params --* compute_block_attn : consumed by
    compute_block_attn ..> fwdIteratorBase : uses for sparsity
    fwdIteratorBase <|-- fwdBlockmask
    fwdIteratorBase <|-- fwdStreaming
```

Sources: [csrc/block_sparse_attn/flash_api.cpp:29-53](), [csrc/block_sparse_attn/src/flash.h:53-143](), [csrc/block_sparse_attn/src/flash_blockmask.h:10-15](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:113-117]()

## Summary Table of Specializations

| Specialization Type | File Reference | Mechanism |
| :--- | :--- | :--- |
| **Head Dimension** | `generate_kernels.py` | Generates `.cu` files for 32, 64, 128 [csrc/block_sparse_attn/src/generate_kernels.py:13-15](). |
| **Precision** | `flash_api.cpp` | `is_bf16` flag in params [csrc/block_sparse_attn/flash_api.cpp:58](). |
| **Causality** | `static_switch.h` | `BOOL_SWITCH` on `is_causal` [csrc/block_sparse_attn/src/flash_fwd_launch_template.h:38-41](). |
| **Hardware SM** | `hardware_info.h` | Queries `cudaDevAttrComputeCapabilityMajor` [csrc/block_sparse_attn/src/hardware_info.h:30-35](). |

Sources: [csrc/block_sparse_attn/flash_api.cpp:58](), [csrc/block_sparse_attn/src/generate_kernels.py:13-15](), [csrc/block_sparse_attn/src/hardware_info.h:30-35]()

---

# Page: Performance Considerations

# Performance Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_tests/fwd/test_performance/blocksparse.py](block_sparse_tests/fwd/test_performance/blocksparse.py)
- [block_sparse_tests/fwd/test_performance/token_streaming.py](block_sparse_tests/fwd/test_performance/token_streaming.py)
- [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py](block_sparse_tests/fwd_bwd/test_performance/block_streaming.py)
- [block_sparse_tests/fwd_bwd/test_performance/blocksparse.py](block_sparse_tests/fwd_bwd/test_performance/blocksparse.py)
- [csrc/block_sparse_attn/src/flash_fwd_kernel.h](csrc/block_sparse_attn/src/flash_fwd_kernel.h)

</details>



This document outlines the key performance aspects of the Block-Sparse-Attention library, focusing on optimization techniques, performance characteristics, and implementation trade-offs.

## 1. Performance Overview

Block-Sparse-Attention achieves significant performance improvements over dense attention by leveraging structured sparsity. These gains are particularly pronounced for long sequences where traditional attention mechanisms scale quadratically.

```mermaid
flowchart LR
    subgraph "Hardware Constraints"
        arch["GPU Arch (A100/H100/B200)"]
        dtype["FP16/BF16"]
    end
    
    subgraph "Implementation Optimizations"
        blk["Fixed Block Size (128)"]
        reg["Register Pressure Control"]
        gqa["GQA/MQA Handling"]
    end
    
    subgraph "Performance Results"
        fwd["Fast Forward Pass"]
        bwd["Deterministic Backward"]
        speed["Sparsity-based Speedup"]
    end
    
    arch --> dtype
    dtype --> blk
    blk --> reg
    reg --> fwd
    gqa --> fwd
    fwd --> bwd
    bwd --> speed
```

Sources: [README.md:11-15](), [README.md:141-145](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:127-130]()

## 2. Block Size and Hardware Specialization

The library is specifically tuned for modern NVIDIA architectures (SM80+) and relies on fixed block dimensions to optimize register usage and tiling.

### 2.1 Fixed Block Size (128)
The implementation utilizes a fixed block size of 128 for both `blocksparse` and `block_streaming` patterns [README.md:35-40](). This alignment is critical for:
* **Tiling Strategy**: Matching the shared memory and register tile sizes used in the FlashAttention-based kernels [csrc/block_sparse_attn/src/flash_fwd_kernel.h:128-132]().
* **Memory Coalescing**: Ensuring that global memory reads from Q, K, and V tensors are efficient and aligned.

### 2.2 Supported Architectures and Data Types
* **Architectures**: Optimized for Ampere (A100), Hopper (H100), and Blackwell (B200) GPUs [README.md:11-12]().
* **Data Types**: Supports `fp16` and `bf16`. Note that `bf16` specifically requires Ampere or newer GPUs to utilize hardware-level acceleration [README.md:141-143]().
* **Head Dimensions**: Specialization is provided for head dimensions of 32, 64, and 128 [README.md:144]().

Sources: [README.md:11-15](), [README.md:35-40](), [README.md:141-145]()

## 3. Computational Optimizations

### 3.1 GQA and MQA Handling
The kernels support Grouped Query Attention (GQA) and Multi-Query Attention (MQA) efficiently. This is handled by indexing query heads and key/value heads separately within the loop, allowing multiple query heads to share the same KV data in shared memory, reducing bandwidth requirements [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1115-1125]().

### 3.2 Register Pressure Management
A major performance consideration in block-sparse kernels is register pressure, especially when handling complex masking logic. The implementation uses a `fwdIterator` for blockmask traversal to avoid loading the entire mask into registers [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1000-1015](). Recent updates also focus on refactoring internal kernel structures to further reduce register pressure [README.md:21-22]().

### 3.3 Deterministic Backward Pass
The backward pass implementation includes a `deterministic` flag [README.md:68-85](). When set to `True`, the kernel ensures that the gradients are reproducible across runs, which is critical for debugging and stable training, though it may incur a slight performance penalty compared to non-deterministic atomic-based accumulation.

Sources: [README.md:21-22](), [README.md:68-85](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:1115-1125]()

## 4. Performance Benchmarks

The library includes a comprehensive benchmarking suite to measure speedups relative to `flash_attn_varlen_func`.

### 4.1 Benchmark Metrics
The test suite calculates performance using several key metrics:
* **Latency**: Average time per forward or forward-backward pass.
* **TFLOPs**: Theoretical floating-point operations based on the attention formula.
* **Efficiency**: Effective throughput relative to hardware peaks.
* **Speedup**: The ratio of FlashAttention latency to Block-Sparse-Attention latency.

Sources: [block_sparse_tests/fwd/test_performance/blocksparse.py:5-15](), [block_sparse_tests/fwd/test_performance/blocksparse.py:120-130]()

### 4.2 Sparsity vs. Speedup Relationship
Benchmarks demonstrate that speedup scales with sparsity. For block-sparse patterns, the kernel skips computations for blocks marked as `False` in the `base_blockmask` [block_sparse_tests/fwd/test_performance/blocksparse.py:106-111]().

```mermaid
graph TD
    subgraph "Benchmarking Logic (profile_blocksparse_fwd)"
        gen["generate_base_sparsity_mask"]
        base["Benchmark FlashAttention Baseline"]
        sparse["Benchmark block_sparse_attn_func"]
        comp["Calculate Speedup (base_latency / avg_latency)"]
    end
    
    gen --> sparse
    base --> comp
    sparse --> comp
```

Sources: [block_sparse_tests/fwd/test_performance/blocksparse.py:55-140](), [block_sparse_tests/fwd_bwd/test_performance/blocksparse.py:63-152]()

### 4.3 Hybrid Pattern Performance
Hybrid scenarios (e.g., Duo Attention) where half the heads are dense and half are streaming show significant gains on A100 GPUs [README.md:117-123]().
* **Token Streaming**: Uses `sink_local_num` (e.g., 64 sink, 256 local) [block_sparse_tests/fwd/test_performance/token_streaming.py:14]().
* **Block Streaming**: Uses `sink_local_block_num` (e.g., 1 sink block, 3 local blocks) [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:14]().

Sources: [README.md:117-123](), [block_sparse_tests/fwd/test_performance/token_streaming.py:6-63](), [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:6-65]()

## 5. Summary of Performance Factors

| Factor | Optimization | Impact |
| :--- | :--- | :--- |
| **Block Size** | Fixed at 128 | Enables efficient tiling and shared memory usage. |
| **GPU Arch** | Specialization for SM80, SM90, SM100 | Leverages latest Tensor Core and memory features. |
| **Register Pressure** | Traversal iterators and kernel refactoring | Increases occupancy and throughput. |
| **Data Types** | FP16/BF16 | BF16 provides stability; FP16 provides broad compatibility. |
| **Sparsity** | Block skipping logic | Direct linear reduction in compute for sparse regions. |

Sources: [README.md:11-15](), [README.md:35-40](), [README.md:141-145](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:127-130]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and building the Block-Sparse-Attention library. It covers system requirements, installation methods, the build system architecture, and Continuous Integration (CI) details.

## 1. Requirements

Before installing Block-Sparse-Attention, ensure your system meets the following requirements. The library is highly specialized for NVIDIA GPUs and specific software stacks.

| Requirement | Supported Versions |
|-------------|-------------------|
| **Operating System** | Linux (Ubuntu 20.04 recommended for compatibility) |
| **Python** | 3.7, 3.8, 3.9, 3.10, 3.11 |
| **PyTorch** | 1.12.1, 1.13.1, 2.0.1, 2.1.1, 2.2.0 |
| **CUDA Toolkit** | 11.7, 11.8, 12.2 |
| **GPU Architecture** | SM80+ (Ampere A100, Hopper H100, Blackwell B200) |
| **Compiler** | C++17 compatible (GCC 7+), NVCC |

For a complete list of version compatibility matrices and hardware constraints, see [Requirements](#5.1).

Sources: [.github/workflows/publish.yml:45-53](), [setup.py:165-170]()

## 2. Build System

The library uses a `setuptools` based build system with a custom `CachedWheelsCommand` to manage pre-built binaries and local compilation.

### 2.1 Build Architecture and Code Entities
The build process bridges Python configuration with low-level CUDA compilation. The following diagram maps the build components to the codebase:

```mermaid
flowchart TD
    A["setup.py"] --> B["CachedWheelsCommand"]
    B --> C{"Check Environment"}
    
    subgraph "Logic Entities"
        C --> D["add_cuda_gencodes()"]
        C --> E["append_nvcc_threads()"]
        C --> F["BuildExtension (Ninja)"]
    end

    subgraph "Code Components"
        F --> G["flash_api.cpp (Bindings)"]
        G --> H["csrc/cutlass (Submodule)"]
        F --> I["CUDAExtension"]
    end

    D --> J["sm_80, sm_90, sm_100, sm_120"]
    E --> K["NVCC_THREADS"]
```

Sources: [setup.py:78-128](), [setup.py:144-146](), [setup.py:154-154](), [setup.py:302-302]()

### 2.2 Key Environment Variables
Users can influence the build process using these variables:
- `BLOCK_SPARSE_ATTN_FORCE_BUILD`: Set to `TRUE` to bypass wheel caching and compile locally [setup.py:45]().
- `BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD`: Set to `TRUE` for source-only distributions (e.g., for CI `sdist`) [setup.py:46]().
- `BLOCK_SPARSE_ATTN_CUDA_ARCHS`: Semicolon-separated list of architectures to target (default: `80;90;100;110;120`) [setup.py:51]().
- `MAX_JOBS`: Limits parallel compilation processes to prevent OOM during build [.github/workflows/publish.yml:149]().

For detailed information on kernel specialization and Ninja integration, see [Build System](#5.2).

## 3. Continuous Integration (CI)

The library employs a robust CI/CD pipeline via GitHub Actions to automate the creation of wheels across a matrix of environments.

### 3.1 CI Build Pipeline
The pipeline is triggered by version tags (e.g., `v1.0.0`) and manages complex dependencies:

```mermaid
flowchart LR
    subgraph "GitHub Actions: publish.yml"
        T["Tag v*"] --> M["Build Matrix"]
        M --> P["Python 3.7-3.11"]
        M --> C["CUDA 11.8/12.2"]
        M --> A["CXX11 ABI (True/False)"]
        
        M --> B["build_wheels Job"]
        B --> S["Set up Swap (10GB)"]
        B --> D["Free Disk Space"]
        D --> W["python setup.py bdist_wheel"]
        W --> R["Release to GitHub/PyPI"]
    end
```

### 3.2 Matrix Constraints
The CI handles specific versioning logic, such as:
- Excluding Python 3.7 for PyTorch >= 2.0 [.github/workflows/publish.yml:58-64]().
- Managing CXX11 ABI differences between standard PyTorch wheels and NVCR images [.github/workflows/publish.yml:49-53]().

For details on wheel naming conventions and runner resource management, see [Continuous Integration](#5.3).

## 4. Installation Steps

### 4.1 From Source
To install locally with full CUDA compilation:
```bash
# Ensure submodules are present
git submodule update --init --recursive

# Install dependencies
pip install packaging ninja torch

# Build and install
BLOCK_SPARSE_ATTN_FORCE_BUILD=TRUE python setup.py install
```

### 4.2 Verifying Installation
After installation, verify the extension is correctly loaded in Python:
```python
import torch
import block_sparse_attn
print(block_sparse_attn.__version__)
```

Sources: [setup.py:154-154](), [setup.py:45-45]()

---

# Page: Requirements

# Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page documents the hardware and software requirements necessary to use the Block-Sparse-Attention library. For information about the build system, see [Build System](#5.2).

## 1. System Requirements Overview

The Block-Sparse-Attention library is designed for high-performance sparse attention computation on NVIDIA GPUs. It requires specific hardware capabilities and software environments to function properly.

Title: System Requirements Mapping
```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        GPU["NVIDIA GPU"]
        Compute["Compute Capability ≥ 8.0"]
        Memory["Sufficient GPU Memory"]
        Archs["SM80, SM90, SM100, SM120"]
    end
    
    subgraph "Software Requirements"
        OS["Operating System: Linux"]
        CUDA["CUDA ≥ 11.7"]
        PyTorch["PyTorch 1.12.1 - 2.2.0"]
        Python["Python 3.7 - 3.11"]
    end
    
    subgraph "Dependencies"
        Packages["Python Packages"]
        Packages --> Torch["torch"]
        Packages --> Packaging["packaging"]
        Packages --> Ninja["ninja"]
        Packages --> Wheel["wheel"]
    end
    
    GPU --> Compute
    CUDA --> PyTorch
    PyTorch --> Block["Block Sparse Attention"]
    Python --> Block
    Packages --> Block
```

Sources: [README.md:127-132](), [setup.py:166-170](), [.github/workflows/publish.yml:46-48]()

## 2. Hardware Requirements

### 2.1 GPU Requirements

The library requires NVIDIA GPUs with compute capability 8.0 or higher. Recent updates have expanded support to the latest architectures:

| GPU Architecture | Example Models | Compute Capability |
|-----------------|----------------|-------------------|
| Ampere | A100, A10, A40, A6000 | 8.0, 8.6 |
| Ada Lovelace | RTX 4090, L40 | 8.9 |
| Hopper | H100 | 9.0 |
| Blackwell | B200 | 10.0 |

The library will not work on older GPU architectures such as Volta (SM70), Turing (SM75), or earlier generations.

### 2.2 GPU Memory

While there are no explicit minimum memory requirements, the library is designed for LLM workloads. The memory requirements depend on the sequence length and sparsity. The block-sparse implementation uses a `block_size` of 128 [README.md:35-38](), which impacts the granularity of memory savings.

Sources: [README.md:12-14](), [README.md:143](), [setup.py:88-120]()

## 3. Software Requirements

Title: Compatibility Matrix to Code Entities
```mermaid
flowchart LR
    subgraph "Software Compatibility"
        CUDA["CUDA Toolkit"] --> CU117["CUDA 11.7+ (Required)"]
        CUDA --> CU118["CUDA 11.8 (Recommended)"]
        CUDA --> CU122["CUDA 12.2 (Supported)"]
        
        PyTorch["torch.__version__"] --> PT112["1.12.1"] 
        PyTorch --> PT220["2.2.0"]
        
        Python["Python Version"] --> PY37["3.7"]
        Python --> PY311["3.11"]
        
        CU117 --- PT112
        CU122 --- PT220
        PT112 & PT220 --- PY37 & PY311
        
        subgraph "CI Build Matrix"
            direction TB
            workflow[".github/workflows/publish.yml"]
            workflow --> py_mat["python-version: 3.7-3.11"]
            workflow --> torch_mat["torch-version: 1.12.1-2.2.0"]
            workflow --> cuda_mat["cuda-version: 11.8.0, 12.2.0"]
        end
    end
```

### 3.1 Operating System

- **Required**: Linux
- **Not Supported**: Windows, macOS (explicitly raised in `setup.py`) [setup.py:58-66]()

### 3.2 CUDA Requirements

- **Minimum CUDA Version**: 11.7 (Required for `nvcc` compilation) [setup.py:166-170]()
- **Recommended**: CUDA 11.8 or 12.2.
- The library supports Hopper (SM90) specifically when compiled with CUDA 11.8+ [setup.py:92-93]().
- Blackwell support (SM100/120) requires CUDA 12.8+ [setup.py:95-109]().

### 3.3 PyTorch Requirements

- **Minimum Version**: PyTorch 1.12.1
- **Maximum Verified Version**: PyTorch 2.2.0
- **Note**: PyTorch <= 1.12 does not support Python 3.11; PyTorch >= 2.0 requires Python >= 3.8 [.github/workflows/publish.yml:54-64]().

### 3.4 Python Requirements

- **Supported Versions**: 3.7, 3.8, 3.9, 3.10, 3.11 [.github/workflows/publish.yml:46]().

Sources: [README.md:129-131](), [setup.py:166-170](), [.github/workflows/publish.yml:46-71]()

## 4. Feature Support

### 4.1 Supported Datatypes

| Datatype | GPU Requirements | Code Reference |
|----------|------------------|----------------|
| FP16 | All supported GPUs (SM80+) | [README.md:143]() |
| BF16 | Requires Ampere, Ada, Hopper, or Blackwell | [README.md:143]() |

### 4.2 Supported Head Dimensions

The CUDA kernels are specialized for specific head dimensions (`d`):
- **32, 64, 128** [README.md:144]()

Sources: [README.md:141-144](), [setup.py:183-192]()

## 5. Installation Dependencies

To install from source, the following are required:

- `packaging`
- `ninja`
- `setuptools >= 68.0.0` (Recommended for CUDA 11.7+ compatibility)
- `wheel`

Installation command:
```sh
pip install packaging ninja
python setup.py install
```

Sources: [README.md:133-136](), [.github/workflows/publish.yml:144-145]()

## 6. GPU Architecture Support (Gencode)

The `setup.py` script automatically configures `-gencode` flags based on the detected `bare_metal_version` of CUDA and the `BLOCK_SPARSE_ATTN_CUDA_ARCHS` environment variable.

- **SM80**: Always included if requested [setup.py:88-89]().
- **SM90 (Hopper)**: Requires CUDA >= 11.8 [setup.py:92-93]().
- **SM100/120 (Blackwell)**: Requires CUDA >= 12.8. Uses `compute_100f` for CUDA 12.9+ [setup.py:95-109]().
- **SM110 (Thor)**: Requires CUDA >= 13.0 (or SM101 for CUDA 12.8/12.9) [setup.py:113-120]().

Sources: [setup.py:49-51](), [setup.py:78-128]()

## 7. Build Environment Variables

Users can control the build process using the following variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `BLOCK_SPARSE_ATTN_FORCE_BUILD` | `FALSE` | Force local compilation instead of using prebuilt wheels [setup.py:45](). |
| `BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD` | `FALSE` | Skip CUDA compilation for `sdist` creation [setup.py:46](). |
| `BLOCK_SPARSE_ATTN_FORCE_CXX11_ABI` | `FALSE` | Force C++11 ABI compatibility (e.g., for NVCR images) [setup.py:48](). |
| `BLOCK_SPARSE_ATTN_CUDA_ARCHS` | `80;90;100;110;120` | Specify target GPU architectures [setup.py:51](). |
| `NVCC_THREADS` | `4` | Number of threads used by `nvcc` for parallel compilation [setup.py:145](). |
| `MAX_JOBS` | N/A | Limits parallel build jobs to prevent OOM on runners [.github/workflows/publish.yml:149](). |

Sources: [setup.py:43-51](), [setup.py:144-146](), [.github/workflows/publish.yml:149]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Block-Sparse-Attention build system handles CUDA extension compilation, manages high-performance kernel specialization, and provides a wheel caching mechanism to avoid unnecessary recompilation. It is designed to support modern NVIDIA architectures (Ampere, Hopper, Blackwell) while managing the complexity of C++ templates and CUTLASS dependencies.

For information about installation requirements, see [Requirements](5.1).
For information about continuous integration, see [Continuous Integration](5.3).

## System Architecture

### Build System Components

```mermaid
flowchart TD
    A["setup.py"] --> B["Package Configuration"]
    A --> C["CUDA Extension Compilation"]
    A --> D["Wheel Caching Mechanism"]
    
    C --> E["CUDAExtension"]
    C --> F["NinjaBuildExtension"]
    
    D --> G["CachedWheelsCommand"]
    G --> H["Pre-built Wheel Download"]
    G --> I["Source Compilation (fallback)"]
    
    B --> J["Package Metadata"]
    B --> K["Dependencies"]
    
    L["Environment Variables"] --> A
    L --> M["BLOCK_SPARSE_ATTN_FORCE_BUILD"]
    L --> N["BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD"]
    L --> O["BLOCK_SPARSE_ATTN_CUDA_ARCHS"]
    L --> P["NVCC_THREADS"]
    L --> Q["MAX_JOBS"]
```

Sources: [setup.py:1-341]()

The build system is based on PyTorch's `CUDAExtension` mechanism with custom enhancements for memory management and pre-built wheel distribution. The core component is `setup.py`, which orchestrates the entire build process.

## CUDA Extension Compilation

The build system compiles specialized CUDA kernels for block sparse attention operations. These kernels are optimized for specific head dimensions and data types to support various GPU architectures.

### CUDA Extension Structure

```mermaid
flowchart TD
    A["CUDAExtension\n(block_sparse_attn_cuda)"] --> B["Source Files"]
    A --> C["Compiler Flags"]
    A --> D["Include Directories"]
    
    B --> E["Flash API Bindings\n(flash_api.cpp)"]
    B --> F["Forward Kernels\n(flash_fwd_*.cu)"]
    B --> G["Backward Kernels\n(flash_bwd_*.cu)"]
    B --> H["Block-specific Kernels\n(flash_*_block_*.cu)"]
    
    C --> I["C++ Flags"]
    C --> J["NVCC Flags"]
    
    I --> K["'-O3', '-std=c++17'"]
    J --> L["Optimization Flags"]
    J --> M["Architecture Flags (Gencode)"]
    
    L --> N["'-O3', '--use_fast_math',\n'--expt-relaxed-constexpr'"]
    M --> O["add_cuda_gencodes()"]
    
    O --> P["SM80 (Ampere)"]
    O --> Q["SM90 (Hopper)"]
    O --> R["SM100/120 (Blackwell)"]
```

Sources: [setup.py:78-128](), [setup.py:183-230]()

### Kernel Specialization and Submodules
The extension compilation process includes several critical steps:

1.  **CUTLASS Dependency**: The build system automatically initializes the CUTLASS submodule, which provides the template primitives for high-performance linear algebra used in the kernels [setup.py:154-154]().
2.  **CUDA Gencode Generation**: The `add_cuda_gencodes` function maps requested architectures to specific `nvcc` flags. It handles forward compatibility by embedding PTX for the newest requested architecture [setup.py:78-128]().
    *   **Ampere**: SM80 is always included if requested [setup.py:88-89]().
    *   **Hopper**: SM90 requires CUDA >= 11.8 [setup.py:92-93]().
    *   **Blackwell**: SM100/120 support requires CUDA >= 12.8, with family-specific `100f` flags for CUDA 12.9+ [setup.py:96-110]().
3.  **Kernel Files**: The build includes specific source files for different head dimensions (hdim 32, 64, 96, 128, 160, 192, 224, 256) to allow the compiler to optimize register usage and tiling for each case [setup.py:204-227]().

Sources: [setup.py:78-128](), [setup.py:154-154](), [setup.py:204-227]()

## Build Resource Management

Due to the heavy use of C++ templates in CUTLASS, compiling the kernels is memory-intensive. The build system manages this through a custom `NinjaBuildExtension`.

*   **Parallelism Control**: The system uses `NVCC_THREADS` (defaulting to 4) to control internal `nvcc` parallelism [setup.py:144-146]().
*   **Memory Management**: The `NinjaBuildExtension` (aliased as `BuildExtension`) is configured to limit the number of concurrent jobs via the `MAX_JOBS` environment variable to prevent OOM errors during compilation on systems with limited RAM [setup.py:23-27](), [setup.py:339-339]().

Sources: [setup.py:144-146](), [setup.py:339-339]()

## Wheel Caching Mechanism

The `CachedWheelsCommand` (overriding `bdist_wheel`) attempts to download pre-built binaries from GitHub Releases before falling back to a local source build.

### Wheel Selection Logic

```mermaid
flowchart TD
    A["CachedWheelsCommand\n(bdist_wheel)"] --> B{"FORCE_BUILD?"}
    B -->|"Yes"| C["Build from Source"]
    B -->|"No"| D["get_wheel_url()"]
    
    D --> E["Environment Detection"]
    E --> F["Python Version"]
    E --> G["CUDA Version (nvcc -V)"]
    E --> H["PyTorch Version"]
    E --> I["CXX11 ABI Setting"]
    
    F & G & H & I --> J["Construct Wheel Filename"]
    J --> K["BASE_WHEEL_URL"]
    
    K --> L["urllib.request.urlopen()"]
    
    L -->|"Success (200)"| M["Install Pre-built Wheel"]
    L -->|"Failed (404)"| C
```

Sources: [setup.py:39-41](), [setup.py:244-299]()

The filename template for cached wheels follows the pattern:
`{PACKAGE_NAME}-{version}+cu{cuda_version}torch{torch_version}cxx11abi{cxx11_abi}-{python_version}-{python_version}-{platform_name}.whl` [setup.py:255-263]().

Sources: [setup.py:244-299]()

## Environment Variables

The build system's behavior is configured via the following variables:

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `BLOCK_SPARSE_ATTN_FORCE_BUILD` | Skip cache check and force local compilation | `FALSE` |
| `BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD` | Skip CUDA compilation (used for creating `sdist`) | `FALSE` |
| `BLOCK_SPARSE_ATTN_CUDA_ARCHS` | Semicolon-separated list of SM architectures (e.g., `80;90`) | `80;90;100;110;120` |
| `NVCC_THREADS` | Number of threads `nvcc` uses per file | `4` |
| `MAX_JOBS` | Maximum number of parallel compilation jobs | System Default |
| `BLOCK_SPARSE_ATTN_FORCE_CXX11_ABI` | Force PyTorch to use C++11 ABI | `FALSE` |

Sources: [setup.py:45-51](), [setup.py:145-145]()

## Package Configuration

The `setup()` function defines the package metadata and ties the custom command classes together.

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Extension** | `CUDAExtension("block_sparse_attn_cuda", ...)` | Defines the C++/CUDA bridge [setup.py:228]() |
| **Command Class** | `cmdclass={'bdist_wheel': CachedWheelsCommand, 'build_ext': BuildExtension}` | Overrides standard build behaviors [setup.py:339]() |
| **Requirements** | `install_requires=['torch', 'einops', 'packaging', 'ninja']` | Core runtime and build dependencies [setup.py:335]() |

Sources: [setup.py:228](), [setup.py:335-341]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



This document outlines the Continuous Integration and Deployment (CI/CD) pipeline for the Block Sparse Attention library. It covers the automated processes for building, testing, and publishing the package across multiple Python, PyTorch, and CUDA versions. For information about the build system itself, see [Build System]().

## Overview

The Block Sparse Attention library uses GitHub Actions to automate the release process, ensuring consistent builds across multiple environment configurations. The CI/CD pipeline is triggered when a new version tag is created and performs three main functions:

1. Creating a GitHub release.
2. Building wheels for multiple configurations (Python/PyTorch/CUDA/ABI).
3. Publishing the source distribution to PyPI.

### Pipeline Architecture

The following diagram maps the high-level CI stages to the specific jobs defined in the GitHub Actions workflow.

```mermaid
graph TD
    subgraph "GitHub Actions Workflow: Build wheels and deploy"
        Trigger["Tag Creation (v*)"] --> setup_release["Job: setup_release"]
        setup_release --> build_wheels["Job: build_wheels (Matrix)"]
        build_wheels --> publish_package["Job: publish_package"]
        
        subgraph "Job: setup_release"
            extract_branch["extract_branch step"]
            create_release["actions/create-release@v1"]
        end
        
        subgraph "Job: build_wheels"
            matrix["Strategy Matrix: python, torch, cuda, cxx11_abi"]
            disk_mgmt["Step: Free up disk space / Swap space"]
            install_cuda["Step: Install CUDA Toolkit"]
            install_torch["Step: Install PyTorch"]
            build_step["Step: Build wheel (setup.py bdist_wheel)"]
        end
        
        subgraph "Job: publish_package"
            sdist["Step: Build sdist"]
            twine["Step: Publish to PyPI (pypa-gh-action)"]
        end
    end
```
Sources: [.github/workflows/publish.yml:8-16](), [.github/workflows/publish.yml:17-34](), [.github/workflows/publish.yml:35-48]()

## Workflow Trigger

The CI/CD pipeline is triggered automatically when a Git tag with the prefix `v` (such as `v1.0.0`) is created in the repository. This ensures that only tagged releases are published to the GitHub release page and PyPI.

Sources: [.github/workflows/publish.yml:10-13]()

## Build Matrix Configuration

The workflow uses a matrix strategy to build wheels for a wide range of environment configurations. This is critical for C++/CUDA extensions where binary compatibility is sensitive to the underlying PyTorch and CUDA versions.

### Supported Combinations

| Component | Supported Versions |
|-----------|-------------------|
| Operating System | `ubuntu-20.04` (for glibc compatibility) |
| Python | `3.7`, `3.8`, `3.9`, `3.10`, `3.11` |
| PyTorch | `1.12.1`, `1.13.1`, `2.0.1`, `2.1.1`, `2.2.0` |
| CUDA | `11.8.0`, `12.2.0` |
| C++11 ABI | `FALSE`, `TRUE` |

The `cxx11_abi` flag is specifically included to handle compatibility between standard PyTorch wheels (non-ABI) and NVIDIA NVCR containers (which use C++11 ABI). Without separate wheels, users encounter `undefined symbol` errors during import.

Sources: [.github/workflows/publish.yml:43-53]()

### Compatibility Constraints (Exclusions)

The matrix includes logic to exclude unsupported environment combinations:
- **Python 3.11**: Not supported by PyTorch <= 1.12.
- **Python 3.7**: Not supported by PyTorch >= 2.0.
- **CUDA 12.2**: Only supported by PyTorch >= 2.1.1 in this pipeline.

Sources: [.github/workflows/publish.yml:54-72]()

## Runner Resource Management

Building large CUDA kernels is resource-intensive. The pipeline implements specific steps to manage disk space and memory on GitHub-hosted runners.

### Disk and Memory Optimization
1. **Maximize Space**: The workflow removes pre-installed software like `.NET`, `GHC`, and `CodeQL` to free up space for the CUDA toolkit and build artifacts.
2. **Swap Space**: 10GB of swap space is allocated via `pierotofy/set-swap-space@v1.0` to handle memory spikes during parallel compilation.
3. **Parallelism Control**: The `MAX_JOBS` environment variable is set to `2` during the `setup.py` execution to prevent Out-of-Memory (OOM) errors on the runner.

Sources: [.github/workflows/publish.yml:87-101](), [.github/workflows/publish.yml:148-149]()

## Build and Naming Convention

The build step uses `setup.py` to generate the wheel. It passes environment variables to the build system to control the compilation behavior.

### Build Command Implementation
The pipeline executes the build with specific flags:
- `BLOCK_SPARSE_ATTN_FORCE_BUILD="TRUE"`: Ensures the extension is compiled even if a cached version is detected.
- `BLOCK_SPARSE_ATTN_FORCE_CXX11_ABI`: Passed from the matrix to set `-D_GLIBCXX_USE_CXX11_ABI`.

Sources: [.github/workflows/publish.yml:149-149]()

### Wheel Naming Convention
To distinguish between the many binary variants, the pipeline renames the resulting `.whl` files to include the CUDA, PyTorch, and ABI configuration.

```bash
tmpname=cu${MATRIX_CUDA_VERSION}torch${MATRIX_TORCH_VERSION}cxx11abi${{ matrix.cxx11_abi }}
wheel_name=$(ls dist/*whl | xargs -n 1 basename | sed "s/-/+$tmpname-/2")
```

**Example Naming Result:**
`block_sparse_attn-0.1.0+cu118torch2.0cxx11abiTRUE-cp310-cp310-linux_x86_64.whl`

Sources: [.github/workflows/publish.yml:150-153]()

## Publication to PyPI

The `publish_package` job handles the release of the source distribution (sdist) to PyPI. 

### Data Flow for Publication
```mermaid
flowchart LR
    checkout["Checkout Code"] --> setup_py["Setup Python"]
    setup_py --> build_sdist["Build sdist"]
    build_sdist --> upload["Upload to PyPI"]
    
    subgraph "Build Environment Variables"
        skip_cuda["BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD=TRUE"]
    end
    
    skip_cuda --> build_sdist
```

To ensure the PyPI source package can be generated on a runner without a GPU, the environment variable `BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD` is set to `TRUE`. This allows `setup.py` to package the source files without attempting to invoke `nvcc`.

Sources: [.github/workflows/publish.yml:182-205]()

## Security and Authentication

The pipeline utilizes GitHub Secrets for secure deployment:
- `GITHUB_TOKEN`: Used by `actions/create-release` and `actions/upload-release-asset` to manage the GitHub release page.
- `PYPI_API_TOKEN`: Used by `pypa/gh-action-pypi-publish` to authenticate with PyPI.

Sources: [.github/workflows/publish.yml:29-30](), [.github/workflows/publish.yml:208-210]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_tests/fwd/test_correctness/utils.py](block_sparse_tests/fwd/test_correctness/utils.py)
- [block_sparse_tests/fwd_bwd/test_correctness/utils.py](block_sparse_tests/fwd_bwd/test_correctness/utils.py)

</details>



The Block-Sparse-Attention library includes a comprehensive test infrastructure designed to ensure numerical correctness against reference implementations and to evaluate performance gains across various GPU architectures. The infrastructure is divided into two primary categories: correctness verification and performance benchmarking.

### Testing Infrastructure Overview

The testing suite validates the library's ability to handle complex attention patterns, including block-sparse, streaming, and mixed-pattern attention. It utilizes specialized utilities to generate synthetic data and masks that mimic real-world Large Language Model (LLM) workloads.

Testing Logic Relationship
```mermaid
graph TD
    subgraph "Testing Infrastructure"
        A["Test Suite Runner"] --> B["Correctness Verification"]
        A --> C["Performance Benchmarking"]
    end

    subgraph "Correctness Verification Entities"
        B --> D["attention_blocksparse_ref"]
        D --> E["modified_check"]
        B --> F["Mask Generation Utilities"]
    end

    subgraph "Performance Benchmarking Entities"
        C --> G["profile_blocksparse_fwd"]
        C --> H["profile_block_streaming_fwd_bwd"]
        G --> I["Efficiency & Speedup Metrics"]
    end

    F --> J["generate_base_sparsity_mask"]
    F --> K["generate_streaming_mask"]
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:1-26](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:1-26]()

---

### 6.1 Correctness Tests

The correctness testing framework ensures that the optimized CUDA kernels produce results mathematically equivalent to standard attention mechanisms when masked. 

Key components include:
*   **Reference Implementation**: The `attention_blocksparse_ref` function serves as the ground truth, implementing the attention logic in high-level PyTorch.
*   **Data Preparation**: The `generate_qkv` utility handles the conversion between padded and unpadded (varlen) tensor formats [block_sparse_tests/fwd/test_correctness/utils.py:91-118]().
*   **Masking Utilities**: Functions like `construct_local_mask` [block_sparse_tests/fwd/test_correctness/utils.py:28-55]() and `construct_exact_streaming_mask` [block_sparse_tests/fwd/test_correctness/utils.py:57-89]() generate the boolean masks used to verify the `base_blockmask` logic.
*   **Numerical Comparison**: The `modified_check` function performs element-wise comparisons with specific tolerances for `fp16` and `bf16` data types.

For details, see [Correctness Tests](#6.1).

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:28-118](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:28-118]()

---

### 6.2 Performance Benchmarks

The performance suite benchmarks the efficiency of the block-sparse kernels against standard baselines, primarily `flash_attn_varlen_func`.

Key features include:
*   **Throughput Profiling**: Functions like `profile_blocksparse_fwd` and `profile_block_streaming_fwd_bwd` measure execution time and calculate TFLOPS.
*   **Sparsity Analysis**: The suite uses `get_sparsity_list` to evaluate performance across different density levels, demonstrating how the library scales as attention becomes sparser.
*   **Metric Reporting**: Results are aggregated into JSON and Excel formats, providing clear "Speedup" metrics that compare the custom block-sparse implementation to dense FlashAttention.

For details, see [Performance Benchmarks](#6.2).

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:8-9](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:8-9]()

---

### Data Flow in Verification

The following diagram illustrates how the test utilities bridge the gap between high-level Python tensors and the internal block-sparse representations.

Verification Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space (Input)"
        QKV["Raw Q, K, V Tensors"]
        PM["Padding Masks"]
    end

    subgraph "Code Entity Space (Processing)"
        G_QKV["generate_qkv"]
        C_LM["construct_local_mask"]
        P_MM["prepare_mixed_mask"]
    end

    subgraph "Verification"
        REF["attention_blocksparse_ref"]
        KERNEL["block_sparse_attn_func"]
        COMP["modified_check"]
    end

    QKV --> G_QKV
    PM --> G_QKV
    G_QKV --> KERNEL
    G_QKV --> REF
    C_LM --> P_MM
    P_MM --> KERNEL
    REF --> COMP
    KERNEL --> COMP
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:28-118](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:28-118]()

---

# Page: Correctness Tests

# Correctness Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_tests/fwd/test_correctness/utils.py](block_sparse_tests/fwd/test_correctness/utils.py)
- [block_sparse_tests/fwd_bwd/test_correctness/utils.py](block_sparse_tests/fwd_bwd/test_correctness/utils.py)

</details>



The Block-Sparse-Attention library includes a comprehensive correctness testing framework designed to verify the numerical accuracy of block-sparse, streaming, and mixed-pattern attention kernels against a high-precision PyTorch reference implementation. The suite covers both forward-only (`fwd`) and forward-backward (`fwd_bwd`) passes, ensuring that gradients are computed correctly for all supported sparsity patterns.

### Testing Architecture

The testing framework follows a structured pipeline: data preparation, mask generation, reference execution, and numerical comparison.

#### Data Preparation and Flow
The `generate_qkv` function serves as the primary data preparation utility, handling the conversion between padded batch tensors and the unpadded (varlen) format required by the CUDA kernels.

**Data Flow in Correctness Tests**
```mermaid
graph TD
    subgraph "Input Preparation"
        A["Raw Q, K, V (Padded)"] --> B["generate_qkv"]
        C["Padding Masks"] --> B
    end

    subgraph "Masking Logic"
        D["prepare_mixed_mask"] --> E["Base Sparsity Mask"]
        D --> F["Streaming Mask"]
        E & F --> G["Final Attention Mask"]
    end

    subgraph "Execution"
        B --> H["block_sparse_attn_func (CUDA)"]
        B --> I["attention_blocksparse_ref (PyTorch)"]
        G --> H
        G --> I
    end

    subgraph "Verification"
        H --> J["modified_check"]
        I --> J
    end
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:91-101](), [block_sparse_tests/fwd/test_correctness/utils.py:228-240]()

### Key Functions and Utilities

#### Reference Implementation: `attention_blocksparse_ref`
The `attention_blocksparse_ref` function implements a standard PyTorch-based attention mechanism that supports explicit masking. It computes:
1.  **Scores:** $S = (Q \cdot K^T) \cdot \text{scale}$ [block_sparse_tests/fwd/test_correctness/utils.py:246-246]().
2.  **Masking:** Applies a boolean mask by setting excluded positions to $-\infty$ [block_sparse_tests/fwd/test_correctness/utils.py:248-249]().
3.  **Softmax:** Computes $P = \text{softmax}(S)$ [block_sparse_tests/fwd/test_correctness/utils.py:250-250]().
4.  **Output:** $O = P \cdot V$ [block_sparse_tests/fwd/test_correctness/utils.py:252-252]().

#### Mask Generation Utilities
The framework provides several utilities to generate masks for different attention patterns:

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `construct_local_mask` | Generates a sliding window mask. | Uses `row_idx` and `col_idx` comparisons [block_sparse_tests/fwd/test_correctness/utils.py:28-55](). |
| `construct_exact_streaming_mask` | Generates a mask for StreamingLLM. | Combines a `sink_size` prefix with a `local_size` sliding window [block_sparse_tests/fwd/test_correctness/utils.py:57-89](). |
| `generate_base_sparsity_mask` | Creates a random block-sparse mask. | Operates at the block level (128x128) based on a `density` parameter [block_sparse_tests/fwd/test_correctness/utils.py:196-210](). |
| `generate_streaming_mask` | Generates streaming info. | Produces the `streaming_info` tensor required by the CUDA kernel [block_sparse_tests/fwd/test_correctness/utils.py:212-226](). |

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:28-89](), [block_sparse_tests/fwd/test_correctness/utils.py:196-226]()

### Mixed Mask Dispatching
The `prepare_mixed_mask` function is responsible for orchestrating complex masks where different heads in a single batch may use different patterns (Dense, Block-Sparse, or Streaming).

**Mixed Mask Logic**
```mermaid
graph TD
    subgraph "Input Params"
        HMT["head_mask_type"]
        BSM["base_blockmask"]
        SI["streaming_info"]
    end

    HMT -- "type == 0" --> DENSE["Dense/Causal Mask"]
    HMT -- "type == 1" --> BS["Apply base_blockmask"]
    HMT -- "type == -1" --> STR["Apply streaming_info"]

    DENSE & BS & STR --> COMBINE["Combine per-head masks"]
    COMBINE --> OUT["Full Mask Tensor"]
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:228-240]()

### Numerical Comparison and Normalization

#### FlashAttention S-matrix Conversion
To compare internal attention scores with FlashAttention's output, the `convert_flash_attn_S_to_softmax` utility is used. It accounts for the LogSumExp (LSE) normalization performed by the CUDA kernels to ensure that the reference and the optimized implementation are compared on equal footing [block_sparse_tests/fwd/test_correctness/utils.py:262-280]().

#### Numerical Validation: `modified_check`
The `modified_check` function performs the final comparison between the CUDA output and the reference output. It uses `torch.allclose` with specific tolerances for `fp16` and `bf16` data types.
*   **Mean Difference:** Checks the average error across the tensor [block_sparse_tests/fwd/test_correctness/utils.py:302-302]().
*   **Max Difference:** Ensures no single element deviates beyond the threshold [block_sparse_tests/fwd/test_correctness/utils.py:303-303]().

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:262-315]()

### Test Suites

The correctness tests are split into two main directories:
1.  **`block_sparse_tests/fwd/test_correctness`**: Focuses on the forward pass accuracy. It iterates through various sequence lengths, head counts, and sparsity densities to ensure the output $O$ and LogSumExp $L$ are correct.
2.  **`block_sparse_tests/fwd_bwd/test_correctness`**: Extends the checks to the backward pass. It verifies that the gradients $dQ$, $dK$, and $dV$ match the reference gradients computed via PyTorch autograd.

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:1-10](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:1-10]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_tests/fwd/test_performance/blocksparse.py](block_sparse_tests/fwd/test_performance/blocksparse.py)
- [block_sparse_tests/fwd/test_performance/token_streaming.py](block_sparse_tests/fwd/test_performance/token_streaming.py)
- [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py](block_sparse_tests/fwd_bwd/test_performance/block_streaming.py)
- [block_sparse_tests/fwd_bwd/test_performance/blocksparse.py](block_sparse_tests/fwd_bwd/test_performance/blocksparse.py)

</details>



The performance benchmarking suite provides a comprehensive set of tools to evaluate the throughput and latency of block-sparse attention mechanisms compared to dense baselines. It measures the efficiency of the custom CUDA kernels across various sequence lengths, sparsity levels, and attention patterns (block-sparse, token streaming, and block streaming).

### Benchmarking Methodology

The suite uses `flash_attn_varlen_func` from the FlashAttention library as the performance baseline [block_sparse_tests/fwd/test_performance/blocksparse.py:4](). Performance is measured in TFLOPs and latency (milliseconds), with a "Speedup" metric calculated as the ratio of baseline latency to block-sparse latency [block_sparse_tests/fwd/test_performance/blocksparse.py:129]().

#### Key Utilities
The benchmarking suite relies on several core utility functions for measurement:
*   `time_fwd`: Measures the forward pass execution time [block_sparse_tests/fwd/test_performance/blocksparse.py:91]().
*   `time_fwd_bwd`: Measures the combined forward and backward pass execution times [block_sparse_tests/fwd_bwd/test_performance/blocksparse.py:99]().
*   `flops`: Calculates the theoretical floating-point operations for a given configuration [block_sparse_tests/fwd/test_performance/blocksparse.py:95]().
*   `efficiency`: Converts TFLOPs and execution time into a throughput metric [block_sparse_tests/fwd/test_performance/blocksparse.py:95]().

### Block-Sparse Forward Benchmark

The `profile_blocksparse_fwd` function evaluates the forward pass of the block-sparse kernel across a range of sequence lengths (e.g., 1024 to 65536) [block_sparse_tests/fwd/test_performance/blocksparse.py:64]().

#### Sparsity Sampling
To generate a performance curve, the suite samples different sparsity levels:
1.  **Sparsity List Generation**: `get_sparsity_list` calculates a range of sparse rates based on the number of possible blocks (defined by `BLOCK_SIZE = 128`) [block_sparse_tests/fwd/test_performance/blocksparse.py:7-53]().
2.  **Mask Generation**: `generate_base_sparsity_mask` creates a random boolean mask where the density is controlled by the target sparsity. It accounts for causality by only populating the lower triangular portion if `causal=True` [block_sparse_tests/fwd/test_performance/blocksparse.py:9-42]().
3.  **Real Sparsity Calculation**: The actual sparsity is recalculated after mask generation to account for rounding effects and causal constraints [block_sparse_tests/fwd/test_performance/blocksparse.py:41]().

#### Execution Flow: Block-Sparse FWD
The following diagram illustrates the data flow within the forward benchmarking script:

**Forward Benchmark Logic**
```mermaid
graph TD
    subgraph Setup ["Initialization"]
        A["profile_blocksparse_fwd()"] --> B["Generate Q, K, V (Unpadded)"]
        B --> C["Define cu_seqlens"]
    end

    subgraph Baseline ["FlashAttention Baseline"]
        C --> D["time_fwd(flash_attn_varlen_func)"]
        D --> E["Calculate base_speed (TFLOPs)"]
    end

    subgraph SparseLoop ["Sparsity Iteration"]
        E --> F["get_sparsity_list()"]
        F --> G["generate_base_sparsity_mask()"]
        G --> H["Set head_mask_type=1"]
        H --> I["time_fwd(block_sparse_attn_func)"]
        I --> J["Calculate speedup vs Baseline"]
    end

    subgraph Output ["Reporting"]
        J --> K["write_to_excel()"]
        K --> L["Save JSON results"]
    end
```
**Sources:** [block_sparse_tests/fwd/test_performance/blocksparse.py:55-154]()

### Streaming Attention Benchmarks

Streaming benchmarks evaluate specialized patterns used in long-context modeling, such as those found in StreamingLLM.

#### Token Streaming
The `profile_exact_streaming_fwd` function benchmarks `token_streaming_attn_func` [block_sparse_tests/fwd/test_performance/token_streaming.py:6](). It typically uses a hybrid configuration where half the heads are streaming (`head_mask_type = -1`) and half are dense (`head_mask_type = 0`) [block_sparse_tests/fwd/test_performance/token_streaming.py:47]().
*   **Streaming Info**: A tensor containing the number of "sink" tokens and "local" tokens per head [block_sparse_tests/fwd/test_performance/token_streaming.py:48]().

#### Block Streaming (FWD+BWD)
The `profile_block_streaming_fwd_bwd` function evaluates the training performance of streaming attention [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:6]().
*   **Granularity**: Unlike token streaming, this operates on blocks of 128 tokens [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:14]().
*   **Metric**: Measures the sum of forward and backward pass latencies to determine the speedup for training workloads [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:59-63]().

### Code Entity Mapping

This diagram maps the benchmarking system names to their specific implementation entities in the codebase.

**Benchmark Entity Mapping**
```mermaid
classDiagram
    class BenchmarkingSuite {
        +profile_blocksparse_fwd()
        +profile_exact_streaming_fwd()
        +profile_block_streaming_fwd_bwd()
    }
    class PerformanceUtils {
        +time_fwd()
        +time_fwd_bwd()
        +flops()
        +efficiency()
    }
    class MaskUtilities {
        +generate_base_sparsity_mask()
        +get_sparsity_list()
    }
    class OutputHandlers {
        +write_to_excel()
        +json.dump()
    }

    BenchmarkingSuite ..> PerformanceUtils : uses for timing
    BenchmarkingSuite ..> MaskUtilities : uses for sparsity config
    BenchmarkingSuite ..> OutputHandlers : uses for reporting
```
**Sources:** [block_sparse_tests/fwd/test_performance/blocksparse.py:1-157](), [block_sparse_tests/fwd/test_performance/token_streaming.py:1-71](), [block_sparse_tests/fwd_bwd/test_performance/block_streaming.py:1-72]()

### Output Formats

The suite generates two types of performance reports:
1.  **JSON**: Contains a nested dictionary structured by sequence length and sparsity, storing raw latency and TFLOPs. This is useful for programmatic analysis and plotting [block_sparse_tests/fwd/test_performance/blocksparse.py:150-151]().
2.  **Excel**: A formatted spreadsheet containing columns for Batch Size, SeqLen, Actual Sparsity, Speed, Latency, and Speedup [block_sparse_tests/fwd/test_performance/blocksparse.py:72-73]().

### Interpreting Metrics

| Metric | Description | Formula / Source |
| :--- | :--- | :--- |
| **Base Latency** | Time taken by `flash_attn_varlen_func`. | `time_fwd(...)` [block_sparse_tests/fwd/test_performance/blocksparse.py:91]() |
| **Avg Latency** | Mean time of `block_sparse_attn_func` over multiple repeats. | `sum_latency / block_sparse_repeats` [block_sparse_tests/fwd/test_performance/blocksparse.py:128]() |
| **Speedup** | Relative performance gain. | `base_f / avg_latency` [block_sparse_tests/fwd/test_performance/blocksparse.py:129]() |
| **Actual Sparsity**| The percentage of blocks skipped by the kernel. | `1.0 - (calculated_blocks / total_blocks)` [block_sparse_tests/fwd/test_performance/blocksparse.py:41]() |

**Sources:** [block_sparse_tests/fwd/test_performance/blocksparse.py:72-136](), [block_sparse_tests/fwd_bwd/test_performance/blocksparse.py:80-151]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [csrc/block_sparse_attn/flash_api.cpp](csrc/block_sparse_attn/flash_api.cpp)
- [csrc/block_sparse_attn/src/flash_fwd_kernel.h](csrc/block_sparse_attn/src/flash_fwd_kernel.h)
- [setup.py](setup.py)

</details>



This page provides definitions and technical implementation details for terms, jargon, and abbreviations used throughout the Block-Sparse-Attention codebase. It serves as a reference for engineers to understand the mapping between high-level attention concepts and their specific implementations in CUDA and Python.

## Core Attention Concepts

### Block-Sparse Attention
A mechanism that optimizes the standard attention operation by partitioning the attention matrix into blocks (typically 128x128) and only computing scores for blocks specified in a mask.
*   **Implementation**: Controlled via `mask_type = 1` in the `head_mask_type` tensor [README.md:46-46]().
*   **Data Flow**: Uses a `base_blockmask` which is converted into a row-major or column-major compressed format for the CUDA kernel [block_sparse_attn/block_sparse_attn_interface.py:41-72]().
*   **Kernel**: The forward pass uses `mha_varlen_fwd_block` to process sparse blocks [csrc/block_sparse_attn/flash_api.cpp:665-665]().

### Streaming Attention
A pattern designed for long-sequence inference where only a fixed number of "sink" tokens (at the beginning of the sequence) and "local" tokens (the most recent ones) are attended to.
*   **Granularity**: Supports both token-level (exact) and block-level (128 tokens) granularity [README.md:32-38]().
*   **Configuration**: Defined by `streaming_info`, which typically contains `[sink_count, local_count]` [README.md:121-123]().
*   **Flag**: `exact_streaming=True` enables token-level precision, while `False` defaults to block-level for higher performance [README.md:71-71]().

### Mixed-Pattern (Hybrid) Attention
The ability to assign different attention patterns (dense, streaming, or block-sparse) to different heads within a single forward/backward pass.
*   **Dispatch**: Managed by the `head_mask_type` integer list [README.md:42-54]().
*   **Values**: `0` for dense, `-1` for streaming, and `1` for block-sparse [README.md:46-46]().

## System Architecture Mapping

The following diagram bridges the Natural Language concepts of attention patterns to the specific Code Entities that implement them.

**Attention Pattern to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Dense["Dense Attention"]
        Stream["Streaming Attention"]
        Sparse["Block-Sparse Attention"]
    end

    subgraph "Python Interface Space"
        BSAF["block_sparse_attn_func"]
        BSTAF["block_streaming_attn_func"]
        TSTAF["token_streaming_attn_func"]
    end

    subgraph "CUDA Backend Space"
        FwdBlock["mha_varlen_fwd_block"]
        BwdBlock["mha_varlen_bwd_block"]
        Params["Flash_fwd_params"]
    end

    Dense --> BSAF
    Stream --> BSTAF
    Stream --> TSTAF
    Sparse --> BSAF

    BSAF --> FwdBlock
    BSTAF --> FwdBlock
    TSTAF --> FwdBlock
    
    FwdBlock -.-> Params
    BwdBlock -.-> Params
```
**Sources:** [README.md:59-105](), [csrc/block_sparse_attn/flash_api.cpp:665-728]()

## Data Structures and Parameters

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `cu_seqlens` | Cumulative sequence lengths for variable-length batching (Varlen). | [csrc/block_sparse_attn/flash_api.cpp:82-83]() |
| `head_mask_type` | A tensor of integers mapping each query head to an attention pattern. | [README.md:44-54]() |
| `streaming_info` | Parameters for streaming patterns (sink/local blocks or tokens). | [README.md:64-64]() |
| `base_blockmask` | The 2D boolean mask defining which 128x128 blocks are active. | [README.md:65-65]() |
| `softmax_lse` | Log-Sum-Exp of attention scores, used for numerical stability and backward pass. | [csrc/block_sparse_attn/flash_api.cpp:90-90]() |
| `p_dropout` | Dropout probability; internally converted to `p_dropout_in_uint8_t`. | [csrc/block_sparse_attn/flash_api.cpp:109-112]() |

## CUDA Kernel Components

### Tiling Strategy
The kernel divides the Q, K, and V matrices into tiles (blocks) of size `kBlockM` and `kBlockN`. For block-sparse operations, these are typically 128.
*   **Logic**: The `compute_attn_1rowblock` function iterates through these tiles [csrc/block_sparse_attn/src/flash_fwd_kernel.h:117-142]().

### Online Softmax Rescaling
A technique to compute softmax incrementally without storing the full attention matrix, maintaining numerical stability by tracking `scores_max` and `scores_sum`.
*   **Function**: `softmax_rescale_o_block` handles the rescaling of the output accumulator when moving between tiles [csrc/block_sparse_attn/src/flash_fwd_kernel.h:66-95]().

**Data Flow: Host to Device Kernel**
```mermaid
graph LR
    subgraph "PyTorch (Python)"
        A["block_sparse_attn_func"]
    end

    subgraph "C++ API (flash_api.cpp)"
        B["mha_varlen_fwd_block"]
        C["set_params_fprop"]
    end

    subgraph "CUDA Kernel (flash_fwd_kernel.h)"
        D["compute_attn_1rowblock"]
        E["softmax_rescale_o_block"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
**Sources:** [block_sparse_attn/block_sparse_attn_interface.py:169-185](), [csrc/block_sparse_attn/flash_api.cpp:29-53](), [csrc/block_sparse_attn/src/flash_fwd_kernel.h:117-142]()

## Build and Infrastructure Terms

### NinjaBuildExtension
A custom build extension used in `setup.py` to manage parallel compilation and memory usage during the build process.
*   **Source**: [setup.py:23-27]()

### CUDA Gencode Generation
The process of generating specific PTX and SASS code for different GPU architectures (SM80 for A100, SM90 for H100, etc.).
*   **Logic**: Implemented in `add_cuda_gencodes` [setup.py:78-128]().

### CachedWheelsCommand
A mechanism in the build system to attempt downloading pre-built binaries from GitHub Releases before falling back to a local compilation.
*   **Source**: [setup.py:39-41]()

**Sources:**
*   [README.md:32-123]()
*   [csrc/block_sparse_attn/flash_api.cpp:29-127, 665-728]()
*   [csrc/block_sparse_attn/src/flash_fwd_kernel.h:66-142]()
*   [block_sparse_attn/block_sparse_attn_interface.py:41-72, 169-185]()
*   [setup.py:23-128]()