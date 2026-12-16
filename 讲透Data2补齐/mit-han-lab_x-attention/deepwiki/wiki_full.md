# Page: Overview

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

# Page: XAttention Framework

# XAttention Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/demo.py](demo/demo.py)
- [xattn/src/Xattention.py](xattn/src/Xattention.py)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document covers the core XAttention framework, a plug-and-play sparse attention system that accelerates long-context inference in Transformer models. XAttention introduces block sparse attention with antidiagonal scoring to achieve up to 13.5× speedup while maintaining accuracy comparable to full attention.

For information about HunyuanVideo integration with XAttention, see [HunyuanVideo System](#3). For evaluation benchmarks and performance metrics, see [Evaluation and Benchmarking](#4). For installation and setup instructions, see [Installation and Setup](#5).

## Overview

XAttention operates by estimating attention block importance using a lightweight metric based on antidiagonal sums, then performing sparse computation only on the selected important blocks. The framework consists of two main phases: estimation and computation.

### High-Level Architecture

```mermaid
graph TD
    INPUT[Query, Key, Value States] --> ESTIMATE["xattn_estimate()"]
    ESTIMATE --> BLOCK_SELECT["find_blocks_chunked()"]
    ESTIMATE --> MASK_CREATE["create_causal_mask()"]
    
    subgraph "Estimation Phase"
        ESTIMATE
        BLOCK_SELECT
        MASK_CREATE
    end
    
    subgraph "Computation Backends"
        TRITON["Triton Kernels"]
        PYTORCH["PyTorch Fallback"]
    end
    
    ESTIMATE --> TRITON
    ESTIMATE --> PYTORCH
    
    INPUT --> PREFILL["Xattention_prefill()"]
    BLOCK_SELECT --> PREFILL
    MASK_CREATE --> PREFILL
    
    PREFILL --> SPARSE_ATTN["block_sparse_attn_func()"]
    SPARSE_ATTN --> OUTPUT["Sparse Attention Output"]
    
    subgraph "Block Sparse Library"
        SPARSE_ATTN
    end
```

**Sources:** [xattn/src/Xattention.py:1-401](), [xattn/src/utils.py:1-193]()

## Core Algorithm: Antidiagonal Scoring

XAttention's key innovation is using the sum of antidiagonal values in attention matrices as a proxy for block importance. This approach provides an efficient way to identify critical attention patterns without computing full attention weights.

### Estimation Pipeline

```mermaid
graph LR
    QKV[Query, Key, Value] --> RESHAPE["Reshape with Stride"]
    RESHAPE --> MATMUL["Matrix Multiplication"]
    MATMUL --> SOFTMAX["Softmax/Exponential"]
    SOFTMAX --> BLOCK_SUM["Block-wise Summation"]
    BLOCK_SUM --> ANTIDIAG["Antidiagonal Pattern Detection"]
    ANTIDIAG --> THRESHOLD["Threshold-based Selection"]
    THRESHOLD --> MASK["Block Selection Mask"]
```

**Sources:** [xattn/src/Xattention.py:13-298]()

The estimation process involves several key steps:

1. **Stride-based Reshaping**: Query and key states are reshaped using configurable stride patterns to create lightweight representations
2. **Attention Weight Approximation**: Compute approximate attention weights using reduced dimensionality
3. **Block Aggregation**: Sum attention weights within each block to create block-level importance scores
4. **Threshold Selection**: Apply threshold-based filtering to select the most important blocks

### Core Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `xattn_estimate` | Estimates block importance using antidiagonal scoring | `stride`, `threshold`, `block_size`, `chunk_size` |
| `Xattention_prefill` | Main interface for sparse attention computation | `query_states`, `key_states`, `value_states`, `stride` |
| `find_blocks_chunked` | Selects blocks based on importance scores and thresholds | `threshold`, `num_to_choose`, `causal` |
| `create_causal_mask` | Creates causal attention masks for transformer models | `block_size`, `block_num`, `divide_block_num` |

**Sources:** [xattn/src/Xattention.py:13-401](), [xattn/src/utils.py:3-193]()

## Implementation Details

### Block Sparse Attention Flow

```mermaid
graph TD
    CHUNKED["Chunked Processing"] --> ESTIMATE_LOOP["For each chunk"]
    ESTIMATE_LOOP --> BACKEND_SELECT{"Backend Selection"}
    
    BACKEND_SELECT -->|use_triton=True| TRITON_PATH["flat_group_gemm_fuse_reshape()"]
    BACKEND_SELECT -->|use_triton=False| PYTORCH_PATH["torch.matmul()"]
    
    TRITON_PATH --> TRITON_SOFTMAX["softmax_fuse_block_sum()"]
    PYTORCH_PATH --> PYTORCH_SOFTMAX["F.softmax()"]
    
    TRITON_SOFTMAX --> BLOCK_SELECTION["find_blocks_chunked()"]
    PYTORCH_SOFTMAX --> BLOCK_SELECTION
    
    BLOCK_SELECTION --> MASK_ACCUMULATE["Accumulate Block Masks"]
    MASK_ACCUMULATE --> SPARSE_COMPUTE["block_sparse_attn_func()"]
    SPARSE_COMPUTE --> RESULT["Sparse Attention Result"]
```

**Sources:** [xattn/src/Xattention.py:136-298](), [xattn/src/kernels.py]()

### Key Implementation Features

#### Stride Patterns
The framework supports multiple stride selection modes for attention estimation:
- **Inverse Mode** (`select_mode="inverse"`): Uses antidiagonal patterns for optimal block importance detection
- **Random Mode** (`select_mode="random"`): Random stride patterns for comparison
- **Slash Mode** (`select_mode="slash"`): Diagonal stride patterns

#### Backend Support
XAttention provides two computational backends:
- **Triton Backend**: Optimized GPU kernels for maximum performance [xattn/src/Xattention.py:137-170]()
- **PyTorch Backend**: Fallback implementation using standard PyTorch operations [xattn/src/Xattention.py:171-251]()

#### Causal Masking
The framework maintains causal constraints through specialized masking:
```
causal_mask[:, :, :, chunk_start:chunk_end] = torch.triu(...)
causal_mask[:, :, :, chunk_end:] = float("-inf")
```

**Sources:** [xattn/src/Xattention.py:189-223](), [xattn/src/utils.py:98-190]()

## Configuration Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stride` | int | 16 | Stride for antidiagonal pattern detection |
| `threshold` | float | 0.8-0.9 | Block selection threshold (higher = more sparse) |
| `block_size` | int | 128 | Size of attention blocks |
| `chunk_size` | int | auto | Processing chunk size for memory efficiency |
| `use_triton` | bool | True | Enable Triton kernel acceleration |
| `causal` | bool | True | Apply causal masking for autoregressive models |

### Advanced Options

| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `norm` | Attention weight normalization factor | Fine-tuning attention scaling |
| `kdb` | Key dimension broadcast factor | Multi-head attention optimization |
| `keep_sink` | Preserve first block attention | Maintain model stability |
| `keep_recent` | Preserve recent token attention | Local attention preservation |

**Sources:** [xattn/src/Xattention.py:300-344](), [demo/demo.py:14-17]()

## Integration Interface

### Basic Usage Pattern

The primary integration point is the `Xattention_prefill` function, which serves as a drop-in replacement for standard attention computation:

```python
# Standard interface
attention_output = Xattention_prefill(
    query_states=q,
    key_states=k, 
    value_states=v,
    stride=16,
    block_size=128,
    use_triton=True,
    chunk_size=2048
)
```

### Transformer Integration Points

```mermaid
graph LR
    TRANSFORMER["Transformer Layer"] --> ATTENTION_CALL["Attention Forward"]
    ATTENTION_CALL --> XATTN_CHECK{"XAttention Enabled?"}
    XATTN_CHECK -->|Yes| XATTN_PREFILL["Xattention_prefill()"]
    XATTN_CHECK -->|No| STANDARD_ATTN["Standard Attention"]
    XATTN_PREFILL --> OUTPUT["Attention Output"]
    STANDARD_ATTN --> OUTPUT
```

**Sources:** [README.md:76-90](), [demo/demo.py:1-72]()

### Memory and Device Management

XAttention handles device placement and memory optimization automatically:
- Automatic device synchronization between query, key, and value tensors
- Memory-efficient chunked processing for long sequences  
- GPU memory cleanup and cache management

**Sources:** [xattn/src/Xattention.py:346-352](), [demo/demo.py:48-72]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document provides a comprehensive technical overview of the XAttention framework's core architecture, focusing on the block sparse attention mechanism, antidiagonal scoring algorithm, and internal implementation details. This covers the foundational components that enable XAttention's efficient long-context inference capabilities.

For practical usage examples and API details, see [Demo and Usage Examples](#2.2) and [API Reference](#2.3).

## Block Sparse Attention Framework

XAttention implements a block sparse attention mechanism that dramatically reduces computational complexity for long-context inference by selectively computing attention only for the most important blocks. The framework operates on the principle that not all attention blocks are equally important for maintaining model accuracy.

### Core Algorithm Flow

```mermaid
graph TD
    subgraph "Input Processing"
        Q["query_states (Q)"]
        K["key_states (K)"] 
        V["value_states (V)"]
    end
    
    subgraph "XAttention Core Pipeline"
        ESTIMATE["xattn_estimate()"]
        BLOCK_SELECT["find_blocks_chunked()"]
        MASK_GEN["create_causal_mask()"]
        SPARSE_ATTN["block_sparse_attn_func()"]
    end
    
    subgraph "Configuration"
        STRIDE["stride parameter"]
        BLOCK_SIZE["block_size parameter"]
        THRESHOLD["threshold parameter"]
        CHUNK_SIZE["chunk_size parameter"]
    end
    
    subgraph "Output"
        ATTN_OUT["attention_output"]
    end
    
    Q --> ESTIMATE
    K --> ESTIMATE
    V --> ESTIMATE
    
    STRIDE --> ESTIMATE
    BLOCK_SIZE --> ESTIMATE
    THRESHOLD --> BLOCK_SELECT
    CHUNK_SIZE --> ESTIMATE
    
    ESTIMATE --> BLOCK_SELECT
    BLOCK_SELECT --> MASK_GEN
    MASK_GEN --> SPARSE_ATTN
    SPARSE_ATTN --> ATTN_OUT
    
    V --> SPARSE_ATTN
```

**Algorithm Flow Diagram: XAttention Core Pipeline**

The XAttention framework processes input tensors through a multi-stage pipeline where `xattn_estimate` performs lightweight attention weight estimation, `find_blocks_chunked` selects important blocks based on antidiagonal scoring, and `create_causal_mask` ensures causal dependencies are preserved.

Sources: [README.md:77-89](), [xattn/src/utils.py:44-192]()

## Antidiagonal Scoring Mechanism

The core innovation of XAttention lies in its antidiagonal scoring approach. Instead of computing full attention matrices, XAttention uses the insight that the sum of antidiagonal values (from lower-left to upper-right) in attention matrices provides a powerful proxy for block importance.

### Antidiagonal Sum Calculation

```mermaid
graph LR
    subgraph "Attention Matrix Block"
        A11["a₁₁"] --> A12["a₁₂"]
        A12 --> A13["a₁₃"]
        A21["a₂₁"] --> A22["a₂₂"]
        A22 --> A23["a₂₃"]
        A31["a₃₁"] --> A32["a₃₂"]
        A32 --> A33["a₃₃"]
    end
    
    subgraph "Antidiagonal Sums"
        AD1["Sum₁: a₃₁"]
        AD2["Sum₂: a₂₁ + a₃₂"]  
        AD3["Sum₃: a₁₁ + a₂₂ + a₃₃"]
        AD4["Sum₄: a₁₂ + a₂₃"]
        AD5["Sum₅: a₁₃"]
    end
    
    subgraph "Block Importance Score"
        SCORE["Block Score = Σ(antidiagonal_sums)"]
    end
    
    A11 -.-> AD3
    A22 -.-> AD3
    A33 -.-> AD3
    A21 -.-> AD2
    A32 -.-> AD2
    A31 -.-> AD1
    A12 -.-> AD4
    A23 -.-> AD4
    A13 -.-> AD5
    
    AD1 --> SCORE
    AD2 --> SCORE
    AD3 --> SCORE
    AD4 --> SCORE
    AD5 --> SCORE
```

**Antidiagonal Scoring: Block Importance Calculation**

This scoring mechanism allows XAttention to efficiently identify which attention blocks contribute most to the final output without computing the full attention matrix.

Sources: [README.md:29-31]()

## Core Implementation Components

### Block Selection Algorithm

The `find_blocks_chunked` function implements the core block selection logic using threshold-based or count-based selection strategies.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_tensor` | `torch.Tensor` | Shape `(batch_size, head_num, chunk_num, block_num)` containing block importance scores |
| `threshold` | `float` | Minimum attention weight sum for block selection |
| `num_to_choose` | `int` | Fixed number of blocks to select |
| `decoding` | `bool` | Operating mode flag (prefill vs decode) |
| `causal` | `bool` | Enable causal masking to prevent future information leakage |

The function operates in two primary modes:

1. **Threshold-based selection**: Selects blocks whose cumulative importance exceeds a specified threshold
2. **Count-based selection**: Selects a fixed number of top-scoring blocks

Sources: [xattn/src/utils.py:44-63]()

### Causal Mask Generation

The `create_causal_mask` function ensures that causal dependencies are preserved in the sparse attention computation, preventing information leakage from future tokens.

```mermaid
graph TD
    subgraph "Causal Mask Parameters"
        BS["batch_size"]
        HN["head_num"] 
        BLKS["block_size"]
        BLKN["block_num"]
        DBN["divide_block_num"]
    end
    
    subgraph "Mask Construction"
        INIT["Initialize zeros tensor"]
        FUTURE["Set future positions to -inf"]
        UPPER["Apply upper triangular mask"]
        EXPAND["Expand to batch/head dimensions"]
    end
    
    subgraph "Output"
        MASK["Causal mask tensor (batch_size, head_num, block_size, total_size)"]
    end
    
    BS --> INIT
    HN --> EXPAND
    BLKS --> INIT
    BLKN --> FUTURE
    DBN --> FUTURE
    
    INIT --> FUTURE
    FUTURE --> UPPER
    UPPER --> EXPAND
    EXPAND --> MASK
```

**Causal Mask Generation: Preserving Temporal Dependencies**

The causal mask ensures that tokens can only attend to previous tokens, maintaining the autoregressive property essential for language modeling tasks.

Sources: [xattn/src/utils.py:3-42]()

## Sparse Attention Computation Flow

### Processing Modes

XAttention supports different processing modes optimized for various inference scenarios:

| Mode | Description | Use Case |
|------|-------------|----------|
| `prefill` | Full context processing during initial forward pass | Initial sequence processing |
| `decode` | Incremental processing for autoregressive generation | Token-by-token generation |
| `both` | Hybrid mode supporting both prefill and decode | Dynamic inference scenarios |

### Memory Layout Optimization

The framework implements chunked processing to manage memory efficiently for long sequences:

```mermaid
graph LR
    subgraph "Input Sequence"
        S1["Chunk 1 (0 to chunk_size-1)"]
        S2["Chunk 2 (chunk_size to 2*chunk_size-1)"]
        S3["..."]
        SN["Chunk N (N*chunk_size to seq_len)"]
    end
    
    subgraph "Block Processing"
        B1["Block Selection for Chunk 1"]
        B2["Block Selection for Chunk 2"]
        B3["..."]
        BN["Block Selection for Chunk N"]
    end
    
    subgraph "Attention Computation"
        A1["Sparse Attention Chunk 1"]
        A2["Sparse Attention Chunk 2"]
        A3["..."]
        AN["Sparse Attention Chunk N"]
    end
    
    S1 --> B1 --> A1
    S2 --> B2 --> A2
    S3 --> B3 --> A3
    SN --> BN --> AN
```

**Chunked Processing: Memory-Efficient Long Sequence Handling**

This chunked approach allows XAttention to process sequences of arbitrary length while maintaining constant memory overhead per chunk.

Sources: [xattn/src/utils.py:64-191]()

## Key Configuration Parameters

### Core Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `stride` | 16 | Step size for block selection sliding window |
| `block_size` | 128 | Size of each attention block |
| `threshold` | 0.9 | Minimum cumulative attention weight for block selection |
| `chunk_size` | 2048 | Processing chunk size for memory management |
| `use_triton` | `True` | Enable Triton kernel acceleration |

### Performance Tuning

The framework provides several knobs for performance optimization:

- **Stride**: Controls the granularity of block selection. Smaller values increase accuracy but reduce speedup.
- **Block Size**: Determines the computational unit size. Larger blocks reduce overhead but may decrease sparsity.
- **Threshold**: Controls sparsity level. Higher thresholds increase sparsity but may impact accuracy.

Sources: [README.md:88](), [README.md:101](), [README.md:118](), [README.md:126]()

---

# Page: Demo and Usage Examples

# Demo and Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo.py](demo/demo.py)
- [xattn/src/Xattention.py](xattn/src/Xattention.py)

</details>



This document provides practical examples and usage patterns for the XAttention framework, focusing on the demo script and common integration patterns. It covers the two-phase operation model (prefill and decode), configuration options, and performance considerations for long-context inference.

For detailed API documentation, see [API Reference](#2.3). For architectural details, see [Core Architecture](#2.1). For installation instructions, see [Installation and Setup](#5).

## Demo Script Overview

The XAttention framework includes a comprehensive demo script that illustrates the typical usage pattern for sparse attention on long sequences. The demo demonstrates processing sequences up to 450k tokens using chunked prefill and autoregressive decode operations.

### Demo Workflow

```mermaid
graph TD
    START["Demo Start"] --> CONFIG["FastPrefillConfig Setup"]
    CONFIG --> MODEL["load_model()"]
    MODEL --> PROMPT["generate_prompt()"]
    PROMPT --> CACHE["StaticCache Initialization"]
    
    CACHE --> PREFILL_START["Prefill Phase Start"]
    PREFILL_START --> CHUNK_LOOP["Chunked Processing Loop"]
    CHUNK_LOOP --> MODEL_CALL["model() with chunk"]
    MODEL_CALL --> UPDATE_CACHE["Update past_key_values"]
    UPDATE_CACHE --> NEXT_CHUNK{"More chunks?"}
    NEXT_CHUNK -->|Yes| CHUNK_LOOP
    NEXT_CHUNK -->|No| PREFILL_END["Prefill Phase End"]
    
    PREFILL_END --> DECODE_START["Decode Phase Start"]
    DECODE_START --> DECODE_LOOP["Token Generation Loop"]
    DECODE_LOOP --> SINGLE_TOKEN["model() with single token"]
    SINGLE_TOKEN --> CHECK_EOS{"EOS token?"}
    CHECK_EOS -->|No| DECODE_LOOP
    CHECK_EOS -->|Yes| OUTPUT["Generated Text Output"]
    
    OUTPUT --> RESULTS["Performance Results"]
```

Sources: [demo/demo.py:1-72]()

### Key Configuration Parameters

The demo script accepts several command-line arguments that control XAttention behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--len` | 450560 | Input sequence length in tokens |
| `--chunk_size` | 32768 | Chunk size for prefill processing |
| `--stride` | 16 | Stride parameter for block selection |
| `--threshold` | 0.1 | Threshold for block sparsity |
| `--metric` | 'xattn' | Attention metric type |

Sources: [demo/demo.py:10-16]()

## Configuration and Model Loading

### FastPrefillConfig Setup

```mermaid
graph LR
    ARGS["Command Line Args"] --> CONFIG["FastPrefillConfig"]
    CONFIG --> METRIC["metric: 'xattn'"]
    CONFIG --> STRIDE["stride: 16"]
    CONFIG --> THRESH["threshold: 0.1"]
    
    CONFIG --> LOAD["load_model()"]
    LOAD --> MODEL["Llama-3-8B-Instruct-Gradient-1048k"]
    LOAD --> TOKENIZER["HuggingFace Tokenizer"]
```

The configuration object `FastPrefillConfig` encapsulates the XAttention parameters and is passed to the model loading function. The demo uses a specific Llama model optimized for long contexts.

Sources: [demo/demo.py:17-19]()

## Prefill Phase Implementation

### Chunked Processing Pattern

The prefill phase processes long sequences in manageable chunks to avoid memory limitations while maintaining attention quality:

```mermaid
graph TD
    INPUT["input_ids: [1, seq_len]"] --> CACHE_INIT["StaticCache(max_cache_len=450710)"]
    CACHE_INIT --> CHUNK_START["Chunk Processing Start"]
    
    CHUNK_START --> CHUNK_EXTRACT["chunk = input_ids[:, i:i+chunk_size]"]
    CHUNK_EXTRACT --> MODEL_FORWARD["model(input_ids=chunk, past_key_values=cache)"]
    MODEL_FORWARD --> XATTN_PREFILL["Xattention_prefill()"]
    XATTN_PREFILL --> ESTIMATE["xattn_estimate()"]
    XATTN_PREFILL --> SPARSE_ATTN["block_sparse_attn_func()"]
    
    MODEL_FORWARD --> UPDATE["past_key_values = output.past_key_values"]
    UPDATE --> CHECK["i += chunk_size"]
    CHECK --> DONE{"All chunks processed?"}
    DONE -->|No| CHUNK_EXTRACT
    DONE -->|Yes| PREFILL_COMPLETE["Prefill Complete"]
```

The chunked approach enables processing of very long sequences (up to 450k tokens) by breaking them into smaller, manageable pieces while preserving the global attention context through the `StaticCache`.

Sources: [demo/demo.py:24-39]()

### Memory Management

The demo implements explicit memory management during prefill:

- Uses `torch.no_grad()` context to disable gradient computation
- Implements `torch.cuda.synchronize()` for accurate timing
- Utilizes `StaticCache` for efficient KV cache management
- Processes sequences in chunks to control memory usage

Sources: [demo/demo.py:26-38]()

## Decode Phase Implementation

### Autoregressive Generation

```mermaid
graph TD
    PREFILL_OUT["Prefill Output"] --> LOGITS["output.logits[:, -1, :]"]
    LOGITS --> FIRST_TOKEN["pred_token_idx = argmax(logits)"]
    FIRST_TOKEN --> DECODE_LOOP["Decode Loop (50 tokens)"]
    
    DECODE_LOOP --> MODEL_CALL["model(input_ids=pred_token_idx)"]
    MODEL_CALL --> NEW_LOGITS["outputs.logits[:, -1, :]"]
    NEW_LOGITS --> NEXT_TOKEN["pred_token_idx = argmax(logits)"]
    NEXT_TOKEN --> EOS_CHECK{"token == eos_token_id?"}
    
    EOS_CHECK -->|No| CONTINUE["Add to generated_content"]
    CONTINUE --> DECODE_LOOP
    EOS_CHECK -->|Yes| DECODE_END["Early Termination"]
    
    DECODE_LOOP --> MAX_TOKENS{"50 tokens generated?"}
    MAX_TOKENS -->|No| MODEL_CALL
    MAX_TOKENS -->|Yes| DECODE_END
    
    DECODE_END --> TEXT_DECODE["tokenizer.decode()"]
    TEXT_DECODE --> OUTPUT["Generated Text"]
```

The decode phase demonstrates standard autoregressive generation with early stopping on EOS tokens. Each generation step reuses the cached key-value states from prefill and previous decode steps.

Sources: [demo/demo.py:44-71]()

## XAttention Integration Points

### Core Function Usage

```mermaid
graph TD
    DEMO["demo.py"] --> LOAD["load_model()"]
    LOAD --> CONFIG["FastPrefillConfig"]
    CONFIG --> XATTN_PARAMS["stride, threshold, metric"]
    
    MODEL_FORWARD["model()"] --> XATTN_PREFILL["Xattention_prefill()"]
    XATTN_PREFILL --> ESTIMATE["xattn_estimate()"]
    XATTN_PREFILL --> BLOCK_SPARSE["block_sparse_attn_func()"]
    
    ESTIMATE --> TRITON_KERNELS["flat_group_gemm, softmax_fuse_block_sum"]
    ESTIMATE --> PYTORCH_FALLBACK["Standard PyTorch Operations"]
    ESTIMATE --> BLOCK_SELECTION["find_blocks_chunked()"]
    
    BLOCK_SELECTION --> SPARSE_MASK["approx_simple_mask"]
    SPARSE_MASK --> BLOCK_SPARSE
    BLOCK_SPARSE --> ATTENTION_OUTPUT["Sparse Attention Result"]
```

The demo showcases the complete integration chain from configuration to sparse attention computation, highlighting the key functions and their relationships.

Sources: [demo/demo.py:19](), [xattn/src/Xattention.py:300-401]()

## Performance Monitoring

### Timing and Metrics

The demo script provides comprehensive performance monitoring:

```mermaid
graph LR
    TIMING_START["start_prefill = time.time()"] --> PREFILL_EXEC["Prefill Execution"]
    PREFILL_EXEC --> TIMING_END["end_prefill = time.time()"]
    TIMING_END --> PREFILL_TIME["prefill_time calculation"]
    
    DECODE_START["start_decode = time.time()"] --> DECODE_EXEC["Decode Execution"]
    DECODE_EXEC --> DECODE_TIME_END["end_decode = time.time()"]
    DECODE_TIME_END --> DECODE_TIME["decode_time calculation"]
    
    PREFILL_TIME --> RESULTS["Performance Results Output"]
    DECODE_TIME --> RESULTS
```

The timing measurements provide insights into the performance benefits of sparse attention for long-context scenarios. The demo outputs both prefill and decode times separately for analysis.

Sources: [demo/demo.py:25](), [demo/demo.py:37-39](), [demo/demo.py:44](), [demo/demo.py:65-69]()

## Usage Patterns

### Basic Integration Example

To integrate XAttention into existing models, the key pattern involves:

1. **Configuration**: Create `FastPrefillConfig` with appropriate parameters
2. **Model Loading**: Use `load_model()` with the configuration
3. **Cache Setup**: Initialize `StaticCache` for KV storage
4. **Chunked Processing**: Process long sequences in chunks during prefill
5. **Standard Decode**: Use normal autoregressive generation for decode

### Parameter Tuning Guidelines

| Parameter | Impact | Tuning Advice |
|-----------|--------|---------------|
| `stride` | Block selection pattern | Higher values = more sparsity, lower accuracy |
| `threshold` | Sparsity level | Lower values = more sparsity, faster inference |
| `chunk_size` | Memory usage | Balance between memory efficiency and processing speed |
| `block_size` | Granularity | Fixed at 128 for optimal kernel performance |

Sources: [xattn/src/Xattention.py:13-28](), [xattn/src/Xattention.py:300-314]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/demo.py](demo/demo.py)
- [xattn/src/Xattention.py](xattn/src/Xattention.py)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document provides comprehensive documentation of the XAttention framework's public API, including core functions, utility functions, and configuration parameters. The API enables efficient block sparse attention computation for long-context transformer inference.

For installation and setup instructions, see [Installation and Setup](#5). For practical usage examples and demo scripts, see [Demo and Usage Examples](#2.2). For architectural details of the attention mechanism, see [Core Architecture](#2.1).

## Core Functions

### Xattention_prefill

The primary function for computing block sparse attention during the prefill phase of transformer inference.

```python
def Xattention_prefill(
    query_states: torch.Tensor,
    key_states: torch.Tensor, 
    value_states: torch.Tensor,
    stride: int,
    norm: int = 1,
    threshold: float = 0.8,
    block_size: int = 128,
    use_triton: bool = True,
    causal: bool = True,
    kdb: int = 1,
    chunk_size: int = None,
    keep_sink: bool = False,
    keep_recent: bool = False
) -> torch.Tensor
```

**Parameters:**
- `query_states`: Query tensor of shape `(batch_size, num_heads, seq_len, head_dim)`
- `key_states`: Key tensor of shape `(batch_size, num_heads, seq_len, head_dim)`
- `value_states`: Value tensor of shape `(batch_size, num_heads, seq_len, head_dim)`
- `stride`: Sampling stride for antidiagonal estimation (typically 8 or 16)
- `norm`: Normalization factor for attention weights
- `threshold`: Sparsity threshold for block selection (0.0-1.0)
- `block_size`: Size of attention blocks (must be 128)
- `use_triton`: Whether to use Triton kernels for acceleration
- `causal`: Whether to apply causal masking
- `kdb`: Key dimension reduction factor
- `chunk_size`: Processing chunk size (auto-computed if None)
- `keep_sink`: Whether to preserve sink tokens
- `keep_recent`: Whether to preserve recent tokens

**Returns:** Attention output tensor of shape `(batch_size, num_heads, seq_len, head_dim)`

```mermaid
graph TD
    INPUT_QKV["query_states, key_states, value_states"] --> XATTN_PREFILL["Xattention_prefill"]
    PARAMS["stride, threshold, block_size"] --> XATTN_PREFILL
    
    XATTN_PREFILL --> XATTN_ESTIMATE["xattn_estimate"]
    XATTN_PREFILL --> BLOCK_SPARSE["block_sparse_attn_func"]
    
    XATTN_ESTIMATE --> FIND_BLOCKS["find_blocks_chunked"]
    XATTN_ESTIMATE --> TRITON_KERNELS["flat_group_gemm_fuse_reshape"]
    XATTN_ESTIMATE --> PYTORCH_FALLBACK["torch.matmul + softmax"]
    
    FIND_BLOCKS --> SIMPLE_MASK["approx_simple_mask"]
    TRITON_KERNELS --> ATTN_SUMS["attn_sums"]
    PYTORCH_FALLBACK --> ATTN_SUMS
    
    SIMPLE_MASK --> BLOCK_SPARSE
    ATTN_SUMS --> BLOCK_SPARSE
    BLOCK_SPARSE --> OUTPUT["attn_output"]
```

Sources: [xattn/src/Xattention.py:300-401](), [README.md:76-90]()

### xattn_estimate

Performs lightweight attention weight estimation using antidiagonal scoring to identify important attention blocks.

```python
def xattn_estimate(
    query_states: torch.Tensor,
    key_states: torch.Tensor,
    block_size: int,
    stride: int,
    norm: int = 1,
    softmax: bool = True,
    threshold: float = 0.9,
    chunk_size: int = 16384,
    select_mode: str = "inverse",
    use_triton: bool = True,
    causal: bool = True,
    kdb: int = 1,
    keep_sink: bool = False,
    keep_recent: bool = False
) -> tuple[torch.Tensor, torch.Tensor]
```

**Parameters:**
- `select_mode`: Sampling pattern ("inverse", "random", "slash", "double", "triple")
- Other parameters similar to `Xattention_prefill`

**Returns:** Tuple of `(attn_sums, simple_masks)` where:
- `attn_sums`: Attention weight sums per block
- `simple_masks`: Boolean mask indicating selected blocks

```mermaid
graph LR
    QK_INPUT["query_states, key_states"] --> RESHAPE["Reshape with stride"]
    RESHAPE --> GEMM_COMPUTE["Attention computation"]
    
    subgraph "Compute Backends"
        TRITON["flat_group_gemm_fuse_reshape"]
        PYTORCH["torch.matmul"]
    end
    
    GEMM_COMPUTE --> TRITON
    GEMM_COMPUTE --> PYTORCH
    
    TRITON --> SOFTMAX_FUSE["softmax_fuse_block_sum"]
    PYTORCH --> SOFTMAX_MANUAL["F.softmax + reshape"]
    
    SOFTMAX_FUSE --> BLOCK_SELECTION["find_blocks_chunked"]
    SOFTMAX_MANUAL --> BLOCK_SELECTION
    
    BLOCK_SELECTION --> MASKS["simple_masks"]
    BLOCK_SELECTION --> SUMS["attn_sums"]
```

Sources: [xattn/src/Xattention.py:13-298]()

## Utility Functions

### create_causal_mask

Creates causal attention masks for transformer models to prevent information leakage from future tokens.

```python
def create_causal_mask(
    batch_size: int,
    head_num: int, 
    block_size: int,
    block_num: int,
    divide_block_num: int
) -> torch.Tensor
```

**Parameters:**
- `batch_size`: Number of sequences in batch
- `head_num`: Number of attention heads
- `block_size`: Size of each attention block
- `block_num`: Total number of blocks
- `divide_block_num`: Block index where causality is applied

**Returns:** Mask tensor of shape `(batch_size, head_num, block_size, total_size)`

Sources: [xattn/src/utils.py:3-42]()

### find_blocks_chunked

Selects relevant attention blocks based on threshold or fixed number criteria.

```python
def find_blocks_chunked(
    input_tensor: torch.Tensor,
    current_index: int,
    threshold: float,
    num_to_choose: int,
    decoding: bool,
    mode: str = "both",
    causal: bool = True
) -> torch.Tensor
```

**Parameters:**
- `input_tensor`: Attention weights of shape `(batch_size, head_num, chunk_num, block_num)`
- `current_index`: Current sequence position
- `threshold`: Minimum attention weight threshold
- `num_to_choose`: Fixed number of blocks to select (mutually exclusive with threshold)
- `decoding`: Whether in decoding mode
- `mode`: Processing mode ("both", "prefill", "decode")
- `causal`: Whether to apply causal constraints

**Returns:** Boolean mask indicating selected blocks

Sources: [xattn/src/utils.py:44-192]()

## Configuration Parameters

### Block and Stride Settings

| Parameter | Typical Values | Purpose |
|-----------|---------------|---------|
| `block_size` | 128 | Fixed block size for attention computation |
| `stride` | 8, 16 | Antidiagonal sampling stride |
| `chunk_size` | 2048-32768 | Processing chunk size for memory efficiency |

### Sparsity Control

| Parameter | Range | Description |
|-----------|-------|-------------|
| `threshold` | 0.0-1.0 | Fraction of attention weights to preserve |
| `keep_sink` | bool | Preserve first token (sink token) |
| `keep_recent` | bool | Preserve recent tokens in causal attention |

### Performance Optimization

| Parameter | Options | Usage |
|-----------|---------|-------|
| `use_triton` | True/False | Enable Triton kernel acceleration |
| `causal` | True/False | Apply causal masking |
| `norm` | 1+ | Attention normalization factor |

Sources: [xattn/src/Xattention.py:300-344](), [demo/demo.py:10-18]()

## API Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant XAttention as "Xattention_prefill"
    participant Estimator as "xattn_estimate" 
    participant BlockSelector as "find_blocks_chunked"
    participant SparseFn as "block_sparse_attn_func"
    
    User->>XAttention: "query_states, key_states, value_states"
    XAttention->>Estimator: "Estimate block importance"
    Estimator->>BlockSelector: "Select important blocks"
    BlockSelector-->>Estimator: "Boolean mask"
    Estimator-->>XAttention: "attn_sums, simple_masks"
    XAttention->>SparseFn: "Compute sparse attention"
    SparseFn-->>XAttention: "Attention output"
    XAttention-->>User: "Final attention result"
```

Sources: [xattn/src/Xattention.py:330-400]()

## Parameter Validation

The API enforces several constraints:

- `block_size` must be 128 for compatibility with block sparse kernels
- `batch_size` must be 1 in current implementation
- `threshold` and `num_to_choose` are mutually exclusive in `find_blocks_chunked`
- Triton kernels are disabled on unsupported GPU architectures
- Input tensors must have compatible shapes and devices

Sources: [xattn/src/Xattention.py:354-374](), [xattn/src/utils.py:64](), [xattn/src/Xattention.py:55-61]()

## Error Handling

Key validation checks include:

- Device compatibility verification between query, key, and value tensors
- GPU architecture detection for Triton kernel support  
- Shape consistency validation for attention computations
- Causal mask bounds checking in block selection

Sources: [xattn/src/Xattention.py:346-374](), [xattn/src/utils.py:20-23]()

---

# Page: HunyuanVideo System

# HunyuanVideo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/constants.py](eval/HunyuanVideo/hyvideo/constants.py)
- [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py](eval/HunyuanVideo/hyvideo/text_encoder/__init__.py)
- [eval/HunyuanVideo/hyvideo/utils/data_utils.py](eval/HunyuanVideo/hyvideo/utils/data_utils.py)

</details>



This document provides comprehensive documentation of the HunyuanVideo video generation system, which integrates XAttention for efficient long-context video processing. The system implements a complete video generation pipeline including text encoding, diffusion modeling, and attention optimization.

For details about the core XAttention framework that powers the attention mechanisms, see [XAttention Framework](#2). For specific evaluation procedures and benchmarks, see [HunyuanVideo Evaluation](#4.2).

## System Overview

HunyuanVideo is a transformer-based video generation system that leverages multiple text encoders and a diffusion pipeline to generate videos from text prompts or images. The system is designed to handle long sequences efficiently by integrating XAttention's block sparse attention mechanism.

```mermaid
graph TD
    subgraph "Input Processing"
        TEXT_INPUT["Text Prompts"]
        IMG_INPUT["Image Input"] 
        TEMPLATES["Prompt Templates"]
    end
    
    subgraph "Text Encoding Pipeline"
        CLIP_ENC["CLIPTextModel"]
        LLM_ENC["LlavaForConditionalGeneration"]
        TOKENIZERS["Tokenizers"]
        TEXT_PROJECTION["Text Projection"]
    end
    
    subgraph "Core Generation"
        DIFFUSION["Diffusion Pipeline"]
        VAE["3D VAE (884-16c-hy)"]
        TRANSFORMER["Transformer Model"]
    end
    
    subgraph "Attention Layer"
        XATTN["XAttention Integration"]
        FLASH_ATTN["Flash Attention"]
        VANILLA_ATTN["Vanilla Attention"]
    end
    
    subgraph "Output"
        VIDEO_OUTPUT["Generated Video"]
        GRADIO_UI["Gradio Interface"]
    end
    
    TEXT_INPUT --> TEMPLATES
    IMG_INPUT --> TEMPLATES
    TEMPLATES --> CLIP_ENC
    TEMPLATES --> LLM_ENC
    CLIP_ENC --> TOKENIZERS
    LLM_ENC --> TOKENIZERS
    TOKENIZERS --> TEXT_PROJECTION
    
    TEXT_PROJECTION --> DIFFUSION
    DIFFUSION --> VAE
    DIFFUSION --> TRANSFORMER
    
    TRANSFORMER --> XATTN
    TRANSFORMER --> FLASH_ATTN
    TRANSFORMER --> VANILLA_ATTN
    
    VAE --> VIDEO_OUTPUT
    VIDEO_OUTPUT --> GRADIO_UI
```

Sources: [eval/HunyuanVideo/hyvideo/constants.py:1-91](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:1-360]()

## Core Components

### Text Encoding System

The system employs a dual text encoder architecture supporting both CLIP and LLM-based text encoding:

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| CLIP Encoder | `CLIPTextModel` | Short text understanding |
| LLM Encoder | `LlavaForConditionalGeneration` | Long-form text comprehension |
| Tokenizers | `CLIPTokenizer`, `AutoTokenizer` | Text tokenization |
| Text Encoder Wrapper | `TextEncoder` | Unified interface |

The `TextEncoder` class provides a unified interface for both encoder types:

```mermaid
graph LR
    subgraph "TextEncoder Class"
        INIT["__init__()"]
        TEXT2TOKENS["text2tokens()"]
        ENCODE["encode()"]
        FORWARD["forward()"]
    end
    
    subgraph "Encoder Backends"
        CLIP["CLIPTextModel"]
        LLM["LlavaForConditionalGeneration.language_model.model"]
    end
    
    subgraph "Tokenizer Backends"
        CLIP_TOK["CLIPTokenizer"]
        LLM_TOK["AutoTokenizer"]
    end
    
    INIT --> CLIP
    INIT --> LLM
    INIT --> CLIP_TOK
    INIT --> LLM_TOK
    
    TEXT2TOKENS --> CLIP_TOK
    TEXT2TOKENS --> LLM_TOK
    
    ENCODE --> CLIP
    ENCODE --> LLM
    
    FORWARD --> TEXT2TOKENS
    FORWARD --> ENCODE
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:104-360]()

### Configuration System

The system uses a centralized configuration approach with constants defined in `constants.py`:

| Constant Group | Key Constants | Purpose |
|----------------|---------------|---------|
| Model Paths | `MODEL_BASE`, `VAE_PATH`, `TEXT_ENCODER_PATH` | Model loading |
| Precision | `PRECISIONS`, `PRECISION_TO_TYPE` | Data type configuration |
| Templates | `PROMPT_TEMPLATE`, `PROMPT_TEMPLATE_ENCODE` | Text formatting |
| Data Types | `DATA_TYPE`, `NORMALIZATION_TYPE` | Processing configuration |

Sources: [eval/HunyuanVideo/hyvideo/constants.py:19-91]()

### Model Architecture Constants

```mermaid
graph TD
    subgraph "Precision Configuration"
        PRECISION_TYPES["PRECISIONS: fp32, fp16, bf16"]
        PRECISION_MAP["PRECISION_TO_TYPE mapping"]
    end
    
    subgraph "Model Paths"
        MODEL_BASE["MODEL_BASE environment variable"]
        VAE_PATH["VAE_PATH: 884-16c-hy"]
        TEXT_ENC_PATH["TEXT_ENCODER_PATH: clipL, llm"]
        TOK_PATH["TOKENIZER_PATH: clipL, llm"]
    end
    
    subgraph "Processing Constants"
        DATA_TYPES["DATA_TYPE: image, video, image_video"]
        NORM_TYPES["NORMALIZATION_TYPE: layer, rms"]
        ACTIVATION_TYPES["ACTIVATION_TYPE: relu, silu, gelu, gelu_tanh"]
    end
    
    PRECISION_TYPES --> PRECISION_MAP
    MODEL_BASE --> VAE_PATH
    MODEL_BASE --> TEXT_ENC_PATH
    MODEL_BASE --> TOK_PATH
```

Sources: [eval/HunyuanVideo/hyvideo/constants.py:19-91]()

## Text Processing Pipeline

### Prompt Template System

The system uses structured prompt templates for different data types:

```mermaid
graph LR
    subgraph "Prompt Templates"
        IMG_TEMPLATE["PROMPT_TEMPLATE_ENCODE"]
        VID_TEMPLATE["PROMPT_TEMPLATE_ENCODE_VIDEO"]
    end
    
    subgraph "Template Structure"
        SYSTEM_HEADER["system header"]
        INSTRUCTION["instruction text"]
        USER_HEADER["user header"]
        PLACEHOLDER["text placeholder {}"]
    end
    
    subgraph "Template Application"
        APPLY_FUNC["apply_text_to_template()"]
        TEXT2TOKENS["text2tokens()"]
    end
    
    IMG_TEMPLATE --> SYSTEM_HEADER
    VID_TEMPLATE --> SYSTEM_HEADER
    SYSTEM_HEADER --> INSTRUCTION
    INSTRUCTION --> USER_HEADER
    USER_HEADER --> PLACEHOLDER
    
    PLACEHOLDER --> APPLY_FUNC
    APPLY_FUNC --> TEXT2TOKENS
```

The templates include specific instructions for image and video description:
- Image template: Focus on "color, shape, size, texture, quantity, text, spatial relationships"
- Video template: Additional focus on "actions, events, behaviors temporal relationships, physical movement changes"

Sources: [eval/HunyuanVideo/hyvideo/constants.py:33-59](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:219-271]()

### Text Encoder Loading and Configuration

The `load_text_encoder()` and `load_tokenizer()` functions provide standardized loading:

```mermaid
graph TD
    subgraph "Loading Functions"
        LOAD_ENC["load_text_encoder()"]
        LOAD_TOK["load_tokenizer()"]
    end
    
    subgraph "Encoder Selection"
        CLIP_BRANCH["text_encoder_type == 'clipL'"]
        LLM_BRANCH["text_encoder_type == 'llm'"]
    end
    
    subgraph "Model Initialization"
        CLIP_MODEL["CLIPTextModel.from_pretrained()"]
        LLM_MODEL["LlavaForConditionalGeneration.from_pretrained()"]
        FINAL_NORM["final_layer_norm assignment"]
    end
    
    subgraph "Configuration"
        PRECISION["dtype conversion"]
        REQUIRES_GRAD["requires_grad_(False)"]
        DEVICE["device placement"]
    end
    
    LOAD_ENC --> CLIP_BRANCH
    LOAD_ENC --> LLM_BRANCH
    CLIP_BRANCH --> CLIP_MODEL
    LLM_BRANCH --> LLM_MODEL
    
    CLIP_MODEL --> FINAL_NORM
    LLM_MODEL --> FINAL_NORM
    FINAL_NORM --> PRECISION
    PRECISION --> REQUIRES_GRAD
    REQUIRES_GRAD --> DEVICE
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:20-77]()

## Data Processing Utilities

The system includes utility functions for data alignment and processing:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `align_to()` | Align dimensions to specified boundaries | `math.ceil(value / alignment) * alignment` |

Sources: [eval/HunyuanVideo/hyvideo/utils/data_utils.py:5-16]()

## Integration Points

### XAttention Integration

HunyuanVideo integrates with the XAttention framework through its transformer attention layers, enabling efficient processing of long video sequences. The integration allows switching between different attention mechanisms:

- XAttention for memory-efficient sparse attention
- Flash Attention for optimized dense attention  
- Vanilla PyTorch attention as fallback

### Model Output Format

The `TextEncoderModelOutput` dataclass standardizes text encoder outputs:

```mermaid
graph LR
    subgraph "TextEncoderModelOutput"
        HIDDEN_STATE["hidden_state: FloatTensor"]
        ATTENTION_MASK["attention_mask: LongTensor"]
        HIDDEN_STATES_LIST["hidden_states_list: Tuple"]
        TEXT_OUTPUTS["text_outputs: list"]
    end
    
    subgraph "Usage Context"
        ENCODE_FUNC["TextEncoder.encode()"]
        FORWARD_FUNC["TextEncoder.forward()"]
    end
    
    ENCODE_FUNC --> HIDDEN_STATE
    ENCODE_FUNC --> ATTENTION_MASK
    FORWARD_FUNC --> HIDDEN_STATE
    FORWARD_FUNC --> ATTENTION_MASK
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:80-102](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:336-340]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/constants.py](eval/HunyuanVideo/hyvideo/constants.py)
- [eval/HunyuanVideo/hyvideo/utils/data_utils.py](eval/HunyuanVideo/hyvideo/utils/data_utils.py)

</details>



This document provides a high-level overview of the HunyuanVideo system architecture, focusing on system constants, configuration management, data flow patterns, and integration points with the XAttention framework. It covers the foundational components that enable video generation capabilities through diffusion models.

For detailed information about specific text processing components, see [Text Processing Pipeline](#3.2). For attention mechanism implementations, see [Attention Mechanisms](#3.3). For configuration setup procedures, see [Configuration and Setup](#3.4).

## System Constants and Configuration

The HunyuanVideo system defines its core architecture through a centralized constants system that manages model paths, data types, precision settings, and prompt templates.

### Core System Constants

```mermaid
graph TD
    subgraph "Constants Module"
        CONSTANTS["constants.py"]
        CONSTANTS --> C_SCALE["C_SCALE: 1_000_000_000_000_000"]
        CONSTANTS --> PRECISIONS["PRECISIONS: {'fp32', 'fp16', 'bf16'}"]
        CONSTANTS --> NORMALIZATION_TYPE["NORMALIZATION_TYPE: {'layer', 'rms'}"]
        CONSTANTS --> ACTIVATION_TYPE["ACTIVATION_TYPE: {'relu', 'silu', 'gelu', 'gelu_tanh'}"]
        CONSTANTS --> DATA_TYPE["DATA_TYPE: {'image', 'video', 'image_video'}"]
    end
    
    subgraph "Precision Mapping"
        PRECISION_TO_TYPE["PRECISION_TO_TYPE"]
        PRECISION_TO_TYPE --> FP32["torch.float32"]
        PRECISION_TO_TYPE --> FP16["torch.float16"] 
        PRECISION_TO_TYPE --> BF16["torch.bfloat16"]
    end
    
    PRECISIONS --> PRECISION_TO_TYPE
```

**System Constants Architecture**

The system uses standardized constants for computational scaling, precision management, and data type validation. The `C_SCALE` constant provides PetaFLOPS scaling for tensorboard logging, while precision types map directly to PyTorch tensor types.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:19-28]()

### Model Path Configuration

```mermaid
graph TD
    subgraph "Path Configuration"
        MODEL_BASE["MODEL_BASE: './ckpts'"]
        
        MODEL_BASE --> VAE_PATH["VAE_PATH"]
        MODEL_BASE --> TEXT_ENCODER_PATH["TEXT_ENCODER_PATH"] 
        MODEL_BASE --> TOKENIZER_PATH["TOKENIZER_PATH"]
        
        VAE_PATH --> VAE_884["'884-16c-hy': vae"]
        
        TEXT_ENCODER_PATH --> CLIPL_ENC["'clipL': text_encoder_2"]
        TEXT_ENCODER_PATH --> LLM_ENC["'llm': llava_text_encoder"]
        
        TOKENIZER_PATH --> CLIPL_TOK["'clipL': text_encoder_2"]
        TOKENIZER_PATH --> LLM_TOK["'llm': llava_text_encoder"]
    end
    
    subgraph "Text Projection Types"
        TEXT_PROJECTION["TEXT_PROJECTION"]
        TEXT_PROJECTION --> LINEAR["'linear'"]
        TEXT_PROJECTION --> SINGLE_REFINER["'single_refiner'"]
    end
```

**Model Path Management**

The system maintains structured paths for different model components, with separate configurations for VAE models, text encoders, and tokenizers. The `MODEL_BASE` environment variable serves as the root directory for all model artifacts.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:67-91]()

## Prompt Template System

The HunyuanVideo system implements a sophisticated prompt template mechanism for different encoding scenarios.

### Template Configuration Structure

| Template Type | Purpose | Crop Start | Template Key |
|---------------|---------|------------|--------------|
| `dit-llm-encode` | Image description | 36 | Single image encoding |
| `dit-llm-encode-video` | Video description | 95 | Video sequence encoding |

```mermaid
graph LR
    subgraph "Prompt Templates"
        PROMPT_TEMPLATE["PROMPT_TEMPLATE"]
        
        PROMPT_TEMPLATE --> DIT_LLM["dit-llm-encode"]
        PROMPT_TEMPLATE --> DIT_LLM_VIDEO["dit-llm-encode-video"]
        
        DIT_LLM --> IMG_TEMPLATE["PROMPT_TEMPLATE_ENCODE"]
        DIT_LLM --> IMG_CROP["crop_start: 36"]
        
        DIT_LLM_VIDEO --> VID_TEMPLATE["PROMPT_TEMPLATE_ENCODE_VIDEO"]
        DIT_LLM_VIDEO --> VID_CROP["crop_start: 95"]
    end
    
    subgraph "Template Content"
        IMG_TEMPLATE --> IMG_SYSTEM["system: Describe image details"]
        VID_TEMPLATE --> VID_SYSTEM["system: Describe video aspects"]
        
        IMG_SYSTEM --> IMG_USER["user: {input}"]
        VID_SYSTEM --> VID_USER["user: {input}"]
    end
```

**Prompt Template Architecture**

The template system uses structured prompts with system and user sections, incorporating specific crop start positions for different encoding scenarios. Video templates include additional temporal and motion description requirements.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:33-59]()

## Data Processing Architecture

The HunyuanVideo system processes different data types through standardized alignment and validation mechanisms.

### Data Flow and Alignment

```mermaid
graph TD
    subgraph "Input Processing"
        INPUT_DATA["Input Data"]
        INPUT_DATA --> IMAGE_INPUT["Image Input"]
        INPUT_DATA --> VIDEO_INPUT["Video Input"]
        INPUT_DATA --> MIXED_INPUT["Image+Video Input"]
    end
    
    subgraph "Data Validation"
        DATA_TYPE_CHECK["DATA_TYPE validation"]
        IMAGE_INPUT --> DATA_TYPE_CHECK
        VIDEO_INPUT --> DATA_TYPE_CHECK
        MIXED_INPUT --> DATA_TYPE_CHECK
    end
    
    subgraph "Alignment Processing"
        ALIGN_FUNCTION["align_to(value, alignment)"]
        DATA_TYPE_CHECK --> ALIGN_FUNCTION
        ALIGN_FUNCTION --> HEIGHT_ALIGN["Height Alignment"]
        ALIGN_FUNCTION --> WIDTH_ALIGN["Width Alignment"]
    end
    
    subgraph "Output Processing"
        HEIGHT_ALIGN --> ALIGNED_DIMS["Aligned Dimensions"]
        WIDTH_ALIGN --> ALIGNED_DIMS
        ALIGNED_DIMS --> PROCESSED_DATA["Processed Data"]
    end
```

**Data Processing Flow**

The system validates input data types against the defined `DATA_TYPE` set and applies alignment processing through the `align_to` function to ensure dimensional compatibility with model requirements.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:70-71](), [eval/HunyuanVideo/hyvideo/utils/data_utils.py:5-15]()

## System Integration Points

The HunyuanVideo architecture provides multiple integration points for external systems, particularly the XAttention framework.

### Component Integration Architecture

```mermaid
graph TD
    subgraph "HunyuanVideo Core"
        CONSTANTS_SYS["constants.py system"]
        DATA_UTILS["data_utils processing"]
        
        CONSTANTS_SYS --> MODEL_PATHS["Model path resolution"]
        CONSTANTS_SYS --> PRECISION_MGMT["Precision management"]
        DATA_UTILS --> ALIGNMENT_PROC["Alignment processing"]
    end
    
    subgraph "External Integration Points"
        XATTENTION_INTEGRATION["XAttention Framework"]
        VAE_MODELS["3D VAE Models"]
        TEXT_ENCODERS["CLIP/LLM Encoders"]
        DIFFUSION_PIPELINE["Diffusion Pipeline"]
    end
    
    subgraph "Configuration Interface"
        ENV_VARS["Environment Variables"]
        CONFIG_PARAMS["Configuration Parameters"]
        
        ENV_VARS --> MODEL_BASE_PATH["MODEL_BASE path"]
        CONFIG_PARAMS --> PRECISION_SELECTION["Precision selection"]
        CONFIG_PARAMS --> TEMPLATE_SELECTION["Template selection"]
    end
    
    MODEL_PATHS --> VAE_MODELS
    MODEL_PATHS --> TEXT_ENCODERS
    PRECISION_MGMT --> XATTENTION_INTEGRATION
    ALIGNMENT_PROC --> DIFFUSION_PIPELINE
    
    MODEL_BASE_PATH --> MODEL_PATHS
    PRECISION_SELECTION --> PRECISION_MGMT
    TEMPLATE_SELECTION --> CONSTANTS_SYS
```

**Integration Architecture**

The system exposes well-defined integration points through standardized constants, configurable model paths, and precision management. The XAttention framework integrates through the precision management system, while other components connect through the model path resolution mechanism.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:1-91](), [eval/HunyuanVideo/hyvideo/utils/data_utils.py:1-16]()

## Negative Prompt Configuration

The system includes predefined negative prompt templates to improve generation quality by explicitly excluding undesirable characteristics.

```python
NEGATIVE_PROMPT = "Aerial view, aerial view, overexposed, low quality, deformation, a poor composition, bad hands, bad teeth, bad eyes, bad limbs, distortion"
```

This negative prompt configuration is used system-wide to maintain consistent quality standards across different generation scenarios.

Sources: [eval/HunyuanVideo/hyvideo/constants.py:48]()

The HunyuanVideo architecture establishes a foundation for video generation through structured constants, flexible model path management, sophisticated prompt templating, and standardized data processing. The system's modular design enables seamless integration with external frameworks like XAttention while maintaining clear separation of concerns across different functional areas.

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py](eval/HunyuanVideo/hyvideo/text_encoder/__init__.py)

</details>



## Purpose and Scope

This document covers the text processing pipeline used in the HunyuanVideo system for converting natural language prompts into encoded representations suitable for video generation. The pipeline handles two main text encoder types (CLIP and LLM), applies prompt templates, and manages tokenization and encoding processes.

For information about the overall HunyuanVideo architecture, see [Architecture Overview](#3.1). For details about attention mechanisms used during encoding, see [Attention Mechanisms](#3.3).

## Architecture Overview

The text processing pipeline transforms user prompts through multiple stages to produce encoded representations for the video generation model.

### Pipeline Flow

```mermaid
graph TD
    INPUT["User Text Input"]
    TEMPLATE["Template Application"]
    TOKENIZE["Tokenization Process"]
    ENCODE["Text Encoding"]
    OUTPUT["TextEncoderModelOutput"]
    
    subgraph "Template System"
        IMG_TEMPLATE["prompt_template (image)"]
        VID_TEMPLATE["prompt_template_video (video)"]
    end
    
    subgraph "Tokenizer Selection"
        CLIP_TOK["CLIPTokenizer"]
        LLM_TOK["AutoTokenizer"]
    end
    
    subgraph "Encoder Selection"
        CLIP_ENC["CLIPTextModel"]
        LLM_ENC["LlavaForConditionalGeneration"]
    end
    
    INPUT --> TEMPLATE
    TEMPLATE --> IMG_TEMPLATE
    TEMPLATE --> VID_TEMPLATE
    
    TEMPLATE --> TOKENIZE
    TOKENIZE --> CLIP_TOK
    TOKENIZE --> LLM_TOK
    
    TOKENIZE --> ENCODE
    ENCODE --> CLIP_ENC
    ENCODE --> LLM_ENC
    
    ENCODE --> OUTPUT
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:1-360]()

### Core Components Mapping

```mermaid
graph TB
    subgraph "TextEncoder Class"
        TE_INIT["__init__()"]
        TE_TEXT2TOK["text2tokens()"]
        TE_ENCODE["encode()"]
        TE_FORWARD["forward()"]
    end
    
    subgraph "Utility Functions"
        LOAD_ENC["load_text_encoder()"]
        LOAD_TOK["load_tokenizer()"]
        APPLY_TEMPLATE["apply_text_to_template()"]
    end
    
    subgraph "Output Structure"
        TEO["TextEncoderModelOutput"]
        TEO_HIDDEN["hidden_state"]
        TEO_MASK["attention_mask"]
        TEO_STATES["hidden_states_list"]
    end
    
    TE_INIT --> LOAD_ENC
    TE_INIT --> LOAD_TOK
    TE_TEXT2TOK --> APPLY_TEMPLATE
    TE_ENCODE --> TEO
    TEO --> TEO_HIDDEN
    TEO --> TEO_MASK
    TEO --> TEO_STATES
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:104-360]()

## Text Encoder Types

The system supports two primary text encoder architectures, each optimized for different use cases in video generation.

### CLIP Text Encoder

The CLIP encoder (`clipL`) uses the CLIP text model for processing visual-semantic prompts.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| Model Class | `CLIPTextModel` | From HuggingFace Transformers |
| Tokenizer | `CLIPTokenizer` | Max length: 77 tokens |
| Output Key | `pooler_output` | Pooled representation |
| Precision | Configurable | Via `text_encoder_precision` |

**Key Implementation Details:**
- Model loading: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:34-36]()
- Tokenizer setup: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:68-69]()
- Final layer norm assignment: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:36]()

### LLM Text Encoder  

The LLM encoder uses a language model extracted from LLaVa for processing complex textual instructions.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| Model Class | `LlavaForConditionalGeneration.language_model.model` | Language model component only |
| Tokenizer | `AutoTokenizer` | Configurable padding side |
| Output Key | `last_hidden_state` | Full sequence representation |
| Memory Usage | `low_cpu_mem_usage=True` | Optimized loading |

**Key Implementation Details:**
- Model extraction: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:38-41]()
- Tokenizer configuration: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:71-73]()
- Norm layer assignment: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:41]()

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:20-77]()

## Tokenization Process

The `text2tokens()` method handles the conversion from text to token representations, with support for prompt templates and different input formats.

### Tokenization Flow

```mermaid
graph TD
    TEXT_INPUT["Text Input (str/list)"]
    CHECK_TEMPLATE["Check use_template"]
    APPLY_TMPL["apply_text_to_template()"]
    DETERMINE_TYPE["Determine tokenize_input_type"]
    
    subgraph "Tokenization Strategies"
        STR_TOK["Standard Tokenization"]
        CHAT_TOK["Chat Template Application"]
    end
    
    TOKEN_OUTPUT["Tokenized Output"]
    
    TEXT_INPUT --> CHECK_TEMPLATE
    CHECK_TEMPLATE -->|"use_template=True"| APPLY_TMPL
    CHECK_TEMPLATE -->|"use_template=False"| DETERMINE_TYPE
    APPLY_TMPL --> DETERMINE_TYPE
    
    DETERMINE_TYPE -->|"tokenize_input_type='str'"| STR_TOK
    DETERMINE_TYPE -->|"tokenize_input_type='list'"| CHAT_TOK
    
    STR_TOK --> TOKEN_OUTPUT
    CHAT_TOK --> TOKEN_OUTPUT
```

### Template Application Logic

The system supports data-type specific templates:

| Data Type | Template Source | Usage |
|-----------|----------------|-------|
| `"image"` | `prompt_template["template"]` | Standard image generation prompts |
| `"video"` | `prompt_template_video["template"]` | Video-specific prompt formatting |

**Template Processing:**
- Template validation: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:152-159]()
- Template application: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:227-233]()
- Text formatting: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:213-217]()

### Tokenization Parameters

Standard tokenization uses these parameters:

```python
kwargs = {
    "truncation": True,
    "max_length": self.max_length,
    "padding": "max_length", 
    "return_tensors": "pt"
}
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:219-271]()

## Encoding Process

The `encode()` method transforms tokenized inputs into contextual embeddings using the loaded text encoder model.

### Encoding Configuration

| Parameter | Purpose | Default Behavior |
|-----------|---------|-----------------|
| `use_attention_mask` | Controls attention masking | Uses `self.use_attention_mask` |
| `output_hidden_states` | Returns intermediate layers | False (final layer only) |
| `hidden_state_skip_layer` | Skips N final layers | None (use final layer) |
| `do_sample` | Sampling for decoder models | `not self.reproduce` |

### Hidden State Processing

The system supports flexible hidden state extraction:

```mermaid
graph TD
    MODEL_FORWARD["Model Forward Pass"]
    CHECK_SKIP["Check hidden_state_skip_layer"]
    
    subgraph "Output Selection"
        FINAL_LAYER["outputs[output_key]"]
        SKIP_LAYER["outputs.hidden_states[-(skip+1)]"]
        APPLY_NORM["Apply final_layer_norm"]
    end
    
    TEMPLATE_CROP["Template Cropping"]
    BUILD_OUTPUT["Build TextEncoderModelOutput"]
    
    MODEL_FORWARD --> CHECK_SKIP
    CHECK_SKIP -->|"skip_layer is None"| FINAL_LAYER
    CHECK_SKIP -->|"skip_layer is not None"| SKIP_LAYER
    SKIP_LAYER -->|"skip > 0 and apply_final_norm"| APPLY_NORM
    
    FINAL_LAYER --> TEMPLATE_CROP
    APPLY_NORM --> TEMPLATE_CROP
    SKIP_LAYER --> TEMPLATE_CROP
    
    TEMPLATE_CROP --> BUILD_OUTPUT
```

### Template Cropping

When templates are used, the system can crop instruction tokens from the beginning of sequences:

- Crop start configuration: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:325-327]()
- Hidden state cropping: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:330-334]()

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:273-340]()

## Output Structure

The pipeline returns structured output via the `TextEncoderModelOutput` dataclass.

### Output Fields

| Field | Type | Description |
|-------|------|-------------|
| `hidden_state` | `torch.FloatTensor` | Primary encoded representation |
| `attention_mask` | `torch.LongTensor` | Attention mask for valid tokens |
| `hidden_states_list` | `Tuple[torch.FloatTensor, ...]` | All layer outputs (optional) |
| `text_outputs` | `list` | Decoded text outputs (optional) |

### Shape Information

- `hidden_state`: `(batch_size, sequence_length, hidden_size)`
- `attention_mask`: `(batch_size, sequence_length)`
- Individual hidden states: `(batch_size, sequence_length, hidden_size)`

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:80-102]()

## Configuration Management

The `TextEncoder` class supports extensive configuration for different deployment scenarios.

### Initialization Parameters

| Category | Parameters | Purpose |
|----------|------------|---------|
| Model Config | `text_encoder_type`, `text_encoder_path`, `text_encoder_precision` | Model selection and loading |
| Tokenizer Config | `tokenizer_type`, `tokenizer_path`, `max_length` | Tokenization setup |
| Template Config | `prompt_template`, `prompt_template_video` | Prompt formatting |
| Processing Config | `use_attention_mask`, `apply_final_norm`, `reproduce` | Encoding behavior |
| Advanced Config | `hidden_state_skip_layer`, `input_max_length` | Fine-tuning options |

### Precision Support

The system supports multiple precision types through the `PRECISION_TO_TYPE` mapping:

- Precision application: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:46-47]()
- Device placement: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:54-55]()
- Gradient disabling: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:49]()

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:105-198]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/modules/attenion.py](eval/HunyuanVideo/hyvideo/modules/attenion.py)

</details>



This document covers the attention mechanism implementations within the HunyuanVideo system, including the integration of multiple attention backends and the specialized XAttention framework. The system provides a unified interface for different attention implementations while optimizing memory layout and supporting variable-length sequences for video generation tasks.

For information about the core XAttention algorithm and implementation details, see [Core Architecture](#2.1). For HunyuanVideo's overall architecture, see [Architecture Overview](#3.1).

## Attention Backend Architecture

The HunyuanVideo system implements a unified attention interface that supports multiple computational backends through a dispatch mechanism. Each backend is optimized for different use cases and hardware configurations.

```mermaid
graph TD
    attention_func["attention()"] --> mode_check{"mode parameter"}
    
    mode_check -->|"flash"| flash_path["flash_attn_varlen_func"]
    mode_check -->|"torch"| torch_path["F.scaled_dot_product_attention"]
    mode_check -->|"vanilla"| vanilla_path["Manual QKV computation"]
    mode_check -->|"xattn"| xattn_path["XAttention + Flash hybrid"]
    
    flash_path --> memory_layout["MEMORY_LAYOUT reshaping"]
    torch_path --> memory_layout
    vanilla_path --> memory_layout
    xattn_path --> xattn_logic{"threshold < 1"}
    
    xattn_logic -->|"Yes"| xattn_compute["Xattention_prefill()"]
    xattn_logic -->|"No"| flash_fallback["flash_attn_func()"]
    
    xattn_compute --> seq_concat["torch.cat([x1, x2])"]
    flash_fallback --> seq_concat
    seq_concat --> memory_layout
    
    memory_layout --> output["Attention Output"]
```

**Attention Backend Dispatch Architecture**

The system uses a mode-based dispatch where the `attention()` function routes to different implementations based on the `mode` parameter. XAttention integration includes intelligent fallback to Flash Attention when appropriate.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:67-201]()

## Memory Layout Management

Different attention backends require specific tensor memory layouts for optimal performance. The system handles these transformations transparently through the `MEMORY_LAYOUT` configuration.

| Backend | Pre-Attention Transform | Post-Attention Transform | Purpose |
|---------|------------------------|-------------------------|---------|
| `flash` | Flatten batch+sequence dims | Identity | Flash Attention packed format |
| `torch` | Transpose dims 1,2 | Transpose dims 1,2 | PyTorch SDPA format |
| `vanilla` | Transpose dims 1,2 | Transpose dims 1,2 | Manual attention format |
| `xattn` | Transpose dims 1,2 | Transpose dims 1,2 | XAttention format |

```mermaid
graph LR
    input_tensor["Input: [b, s, a, d]"] --> pre_transform["pre_attn_layout()"]
    pre_transform --> backend_compute["Backend Computation"]
    backend_compute --> post_transform["post_attn_layout()"]
    post_transform --> output_tensor["Output: [b, s, ad]"]
    
    subgraph "Memory Layout Transforms"
        flash_layout["flash: flatten(b*s, a, d)"]
        torch_layout["torch: transpose(1,2) -> [b, a, s, d]"]
        vanilla_layout["vanilla: transpose(1,2) -> [b, a, s, d]"]
        xattn_layout["xattn: transpose(1,2) -> [b, a, s, d]"]
    end
```

**Memory Layout Transformation Pipeline**

The layout transformations ensure each backend receives tensors in its expected format while maintaining a consistent input/output interface.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:21-38]()

## Main Attention Function Interface

The `attention()` function provides a unified interface for all attention backends with comprehensive parameter support for different attention patterns and optimizations.

```mermaid
graph TD
    function_call["attention(q, k, v, mode, ...)"] --> parameter_processing["Parameter Processing"]
    
    parameter_processing --> layout_transform["Apply pre_attn_layout"]
    layout_transform --> backend_dispatch{"Backend Selection"}
    
    backend_dispatch -->|"mode='torch'"| torch_impl["F.scaled_dot_product_attention"]
    backend_dispatch -->|"mode='flash'"| flash_impl["flash_attn_varlen_func"]
    backend_dispatch -->|"mode='vanilla'"| vanilla_impl["Manual Attention Computation"]
    backend_dispatch -->|"mode='xattn'"| xattn_impl["XAttention Hybrid Logic"]
    
    torch_impl --> result_processing["Apply post_attn_layout"]
    flash_impl --> reshape_flash["Reshape to [b, s, a, d]"]
    vanilla_impl --> result_processing
    xattn_impl --> concat_results["Concatenate x1, x2"]
    
    reshape_flash --> result_processing
    concat_results --> result_processing
    result_processing --> final_reshape["Reshape to [b, s, -1]"]
    final_reshape --> output["Return attention output"]
    
    subgraph "Key Parameters"
        threshold_param["threshold: XAttention sparsity"]
        stride_param["stride: Block size"]
        causal_param["causal: Causal masking"]
        cu_seqlens["cu_seqlens_q/kv: Variable lengths"]
    end
```

**Main Attention Function Flow**

The function handles tensor layout transformations, backend-specific computation, and result post-processing while supporting advanced features like variable sequence lengths and causal masking.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:67-201]()

## XAttention Integration

The `xattn` mode implements a sophisticated hybrid approach that combines XAttention for efficiency with Flash Attention for reliability, using sequence splitting and conditional computation.

```mermaid
graph TD
    xattn_mode["mode='xattn'"] --> sequence_split["Split sequences using cu_seqlens"]
    
    sequence_split --> q1_split["q1 = q[:,:,:cu_seqlens_q[1]]"]
    sequence_split --> k1_split["k1 = k[:,:,:cu_seqlens_kv[1]]"] 
    sequence_split --> v1_split["v1 = v[:,:,:cu_seqlens_kv[1]]"]
    sequence_split --> q2_split["q2 = q[:,:,cu_seqlens_q[1]:cu_seqlens_q[2]]"]
    sequence_split --> k2_split["k2 = k[:,:,cu_seqlens_kv[1]:cu_seqlens_kv[2]]"]
    sequence_split --> v2_split["v2 = v[:,:,cu_seqlens_kv[1]:cu_seqlens_kv[2]]"]
    
    q1_split --> threshold_check{"threshold < 1"}
    k1_split --> threshold_check
    v1_split --> threshold_check
    
    threshold_check -->|"Yes"| xattn_compute["Xattention_prefill(q1,k1,v1)"]
    threshold_check -->|"No"| flash_compute1["flash_attn_func(q1,k1,v1)"]
    
    q2_split --> flash_compute2["flash_attn_func(q2,k2,v2)"]
    k2_split --> flash_compute2
    v2_split --> flash_compute2
    
    xattn_compute --> x1_result["x1"]
    flash_compute1 --> x1_result
    flash_compute2 --> x2_result["x2"]
    
    x1_result --> concatenate["torch.cat([x1, x2], dim=2)"]
    x2_result --> concatenate
    concatenate --> xattn_output["XAttention output"]
    
    subgraph "XAttention Parameters"
        stride_16["stride=stride (default 16)"]
        norm_1["norm=1"]
        threshold_param["threshold=threshold"]
        causal_false["causal=False"]
        kdb_1["kdb=1"]
    end
```

**XAttention Hybrid Computation Flow**

The hybrid approach splits input sequences and applies XAttention to the first segment while using Flash Attention for the second segment, with conditional fallback based on the threshold parameter.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:132-166]()

## Sequence Length Management

The system handles variable-length sequences through cumulative sequence length calculations, essential for batched processing in video generation where text and image components have different lengths.

```mermaid
graph TD
    text_mask["text_mask: [batch_size, text_len]"] --> get_cu_seqlens["get_cu_seqlens(text_mask, img_len)"]
    img_len["img_len: int"] --> get_cu_seqlens
    
    get_cu_seqlens --> batch_processing["Process each batch item"]
    batch_processing --> text_len_calc["text_len = text_mask.sum(dim=1)"]
    batch_processing --> max_len_calc["max_len = text_mask.shape[1] + img_len"]
    
    text_len_calc --> cu_seqlens_calc["Calculate cu_seqlens positions"]
    max_len_calc --> cu_seqlens_calc
    img_len --> cu_seqlens_calc
    
    cu_seqlens_calc --> seqlen_formula["s1 = i * max_len + (text_len[i] + img_len)"]
    cu_seqlens_calc --> seqlen_formula2["s2 = (i + 1) * max_len"]
    
    seqlen_formula --> cu_seqlens_assignment["cu_seqlens[2*i+1] = s1"]
    seqlen_formula2 --> cu_seqlens_assignment2["cu_seqlens[2*i+2] = s2"]
    
    cu_seqlens_assignment --> output_tensor["cu_seqlens: [2*batch_size+1]"]
    cu_seqlens_assignment2 --> output_tensor
    
    output_tensor --> flash_attention["Used in flash_attn_varlen_func"]
    output_tensor --> xattn_splitting["Used for sequence splitting in xattn"]
```

**Cumulative Sequence Length Calculation**

The `get_cu_seqlens()` function calculates variable sequence boundaries for efficient batched attention computation, supporting both text and image components in video generation.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:41-64]()

## Parallel Attention Implementation

The system includes specialized parallel attention support through `parallel_attention()` for hybrid sequence parallel processing, optimizing computation across multiple sequence segments.

```mermaid
graph TD
    parallel_call["parallel_attention()"] --> img_attention["Process image sequences"]
    parallel_call --> text_attention["Process text sequences"]
    
    img_attention --> hybrid_attn["hybrid_seq_parallel_attn()"]
    hybrid_attn --> joint_strategy["joint_strategy='rear'"]
    joint_strategy --> attn1_result["attn1"]
    
    text_attention --> flash_version_check{"flash_attn.__version__ >= '2.7.0'"}
    flash_version_check -->|"Yes"| flash_forward_new["_flash_attn_forward() v2.7.0+"]
    flash_version_check -->|"No"| flash_forward_old["_flash_attn_forward() legacy"]
    
    flash_forward_new --> window_params["window_size_left/right=-1"]
    flash_forward_old --> window_params_old["window_size=(-1, -1)"]
    
    window_params --> attn2_result["attn2"]
    window_params_old --> attn2_result
    
    attn1_result --> concatenate_results["torch.cat([attn1, attn2], dim=1)"]
    attn2_result --> concatenate_results
    concatenate_results --> reshape_final["Reshape to [b, s, -1]"]
    reshape_final --> parallel_output["Parallel attention output"]
    
    subgraph "Parameters"
        img_q_len["img_q_len"]
        img_kv_len["img_kv_len"] 
        cu_seqlens_q_param["cu_seqlens_q"]
        cu_seqlens_kv_param["cu_seqlens_kv"]
    end
```

**Parallel Attention Processing Flow**

The parallel attention mechanism handles hybrid sequence processing with version-aware Flash Attention integration and concatenated result assembly.

Sources: [eval/HunyuanVideo/hyvideo/modules/attenion.py:204-257]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/README.md](eval/HunyuanVideo/README.md)
- [eval/HunyuanVideo/README_zh.md](eval/HunyuanVideo/README_zh.md)
- [eval/HunyuanVideo/hyvideo/config.py](eval/HunyuanVideo/hyvideo/config.py)

</details>



This document covers the configuration system and installation requirements for the HunyuanVideo video generation system. It details dependency management, configuration parameter structures, and environment setup procedures.

For information about the overall HunyuanVideo architecture, see [Architecture Overview](#3.1). For details about evaluation configuration, see [HunyuanVideo Evaluation](#4.2).

## Installation Dependencies

HunyuanVideo requires specific CUDA versions and PyTorch configurations for optimal performance. The system supports both CUDA 11.8 and 12.4 environments with corresponding dependency chains.

### CUDA and PyTorch Requirements

```mermaid
graph TD
    subgraph "CUDA Environment"
        CUDA11["CUDA 11.8"]
        CUDA12["CUDA 12.4"]
    end
    
    subgraph "PyTorch Installation"
        TORCH["PyTorch 2.4.0"]
        TORCHVISION["TorchVision 0.19.0"]
        TORCHAUDIO["TorchAudio 2.4.0"]
    end
    
    subgraph "Acceleration Libraries"
        FLASH["Flash Attention v2.6.3"]
        NINJA["Ninja Build"]
        XDIT["xDiT 0.4.0"]
    end
    
    subgraph "Package Management"
        REQUIREMENTS["requirements.txt"]
        CUBLAS["nvidia-cublas-cu12"]
    end
    
    CUDA11 --> TORCH
    CUDA12 --> TORCH
    TORCH --> TORCHVISION
    TORCH --> TORCHAUDIO
    NINJA --> FLASH
    FLASH --> XDIT
    REQUIREMENTS --> FLASH
    CUDA12 --> CUBLAS
```

**CUDA 11.8 Installation**
The system supports CUDA 11.8 with specific PyTorch compilation requirements:

```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=11.8 -c pytorch -c nvidia
```

**CUDA 12.4 Installation**  
For CUDA 12.4 environments, additional CUBLAS configuration may be required:

```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=12.4 -c pytorch -c nvidia
pip install nvidia-cublas-cu12==12.4.5.8
```

Sources: [eval/HunyuanVideo/README.md:10-25](), [eval/HunyuanVideo/README_zh.md:254-268]()

### Docker Environment Setup

HunyuanVideo provides pre-built Docker images for both CUDA versions:

| CUDA Version | Docker Image | Purpose |
|--------------|--------------|---------|
| 12.4 | `hunyuanvideo/hunyuanvideo:cuda_12` | Recommended, avoids float point exceptions |
| 11.8 | `hunyuanvideo/hunyuanvideo:cuda_11` | Legacy support |

**Docker Configuration Parameters**
- `--gpus all`: Enable all GPU access
- `--security-opt=seccomp=unconfined`: Required for GPU operations
- `--ulimit=stack=67108864`: Stack size configuration
- `--ulimit=memlock=-1`: Memory lock configuration

Sources: [eval/HunyuanVideo/README.md:44-54](), [eval/HunyuanVideo/README_zh.md:288-297]()

## Configuration System Architecture

The HunyuanVideo configuration system is implemented through `hyvideo/config.py` with hierarchical argument groups and validation.

### Configuration Architecture Diagram

```mermaid
graph TD
    subgraph "parse_args Function"
        PARSE_ARGS["parse_args()"]
        SANITY_CHECK["sanity_check_args()"]
    end
    
    subgraph "Argument Groups"
        NETWORK_ARGS["add_network_args()"]
        EXTRA_MODELS["add_extra_models_args()"]
        DENOISE_SCHEDULE["add_denoise_schedule_args()"]
        INFERENCE_ARGS["add_inference_args()"]
        PARALLEL_ARGS["add_parallel_args()"]
    end
    
    subgraph "Configuration Categories"
        MODEL_CONFIG["Model Configuration"]
        VAE_CONFIG["VAE Configuration"]
        TEXT_ENCODER_CONFIG["Text Encoder Configuration"]
        INFERENCE_CONFIG["Inference Configuration"]
        PARALLEL_CONFIG["Parallel Configuration"]
    end
    
    PARSE_ARGS --> NETWORK_ARGS
    PARSE_ARGS --> EXTRA_MODELS
    PARSE_ARGS --> DENOISE_SCHEDULE
    PARSE_ARGS --> INFERENCE_ARGS
    PARSE_ARGS --> PARALLEL_ARGS
    
    NETWORK_ARGS --> MODEL_CONFIG
    EXTRA_MODELS --> VAE_CONFIG
    EXTRA_MODELS --> TEXT_ENCODER_CONFIG
    INFERENCE_ARGS --> INFERENCE_CONFIG
    PARALLEL_ARGS --> PARALLEL_CONFIG
    
    PARSE_ARGS --> SANITY_CHECK
```

Sources: [eval/HunyuanVideo/hyvideo/config.py:7-19]()

### Network Configuration Parameters

The `add_network_args()` function defines core model parameters:

| Parameter | Default | Choices | Description |
|-----------|---------|---------|-------------|
| `--model` | `"HYVideo-T/2-cfgdistill"` | `HUNYUAN_VIDEO_CONFIG.keys()` | Model variant selection |
| `--latent-channels` | `16` | Integer | VAE latent channel count |
| `--precision` | `"bf16"` | `["fp32", "fp16", "bf16"]` | Model precision mode |
| `--rope-theta` | `256` | Integer | RoPE theta parameter |

Sources: [eval/HunyuanVideo/hyvideo/config.py:22-51]()

## Model and VAE Configuration

### VAE Configuration System

```mermaid
graph LR
    subgraph "VAE Selection"
        VAE_ARG["--vae"]
        VAE_PATTERN["vae_pattern: \d{2,3}-\d{1,2}c-\w+"]
        VAE_DEFAULT["884-16c-hy"]
    end
    
    subgraph "VAE Parameters"
        VAE_PRECISION["--vae-precision"]
        VAE_TILING["--vae-tiling"]
        LATENT_CHANNELS["--latent-channels"]
    end
    
    subgraph "Validation"
        SANITY_CHECK_VAE["sanity_check_args()"]
        CHANNEL_MATCH["vae_channels == latent_channels"]
    end
    
    VAE_ARG --> VAE_PATTERN
    VAE_DEFAULT --> VAE_ARG
    VAE_ARG --> VAE_PRECISION
    VAE_ARG --> VAE_TILING
    VAE_ARG --> SANITY_CHECK_VAE
    SANITY_CHECK_VAE --> CHANNEL_MATCH
    CHANNEL_MATCH --> LATENT_CHANNELS
```

**VAE Model Selection**
The VAE configuration follows a specific naming pattern: `{resolution}-{channels}c-{variant}`. The system validates this pattern using regex:

```python
vae_pattern = r"\d{2,3}-\d{1,2}c-\w+"
```

**VAE Configuration Options**
- `--vae-precision`: Precision mode (`fp16`, `bf16`, `fp32`)
- `--vae-tiling`: Enable memory-efficient tiling (default: `True`)
- Channel validation ensures VAE and latent channels match

Sources: [eval/HunyuanVideo/hyvideo/config.py:59-79](), [eval/HunyuanVideo/hyvideo/config.py:412-426]()

### Text Encoder Configuration

The system supports dual text encoder architecture with LLM and CLIP encoders:

| Configuration | Primary (LLM) | Secondary (CLIP) |
|---------------|---------------|------------------|
| Encoder | `--text-encoder` | `--text-encoder-2` |
| Precision | `--text-encoder-precision` | `--text-encoder-precision-2` |
| Hidden Dim | `--text-states-dim` (4096) | `--text-states-dim-2` (768) |
| Tokenizer | `--tokenizer` | `--tokenizer-2` |
| Max Length | `--text-len` (256) | `--text-len-2` (77) |

**Prompt Template Configuration**
- `--prompt-template`: Template for decoder-only text encoder
- `--prompt-template-video`: Video-specific prompt template
- `--hidden-state-skip-layer`: Skip layer configuration (default: 2)

Sources: [eval/HunyuanVideo/hyvideo/config.py:82-171]()

## Inference Configuration

### Inference Parameter Structure

```mermaid
graph TD
    subgraph "Model Loading"
        MODEL_BASE["--model-base"]
        DIT_WEIGHT["--dit-weight"]
        MODEL_RESOLUTION["--model-resolution"]
        LOAD_KEY["--load-key"]
        CPU_OFFLOAD["--use-cpu-offload"]
    end
    
    subgraph "Generation Parameters"
        BATCH_SIZE["--batch-size"]
        INFER_STEPS["--infer-steps"]
        VIDEO_SIZE["--video-size"]
        VIDEO_LENGTH["--video-length"]
        NUM_VIDEOS["--num-videos"]
    end
    
    subgraph "Flow Matching"
        FLOW_SHIFT["--flow-shift"]
        FLOW_REVERSE["--flow-reverse"]
        FLOW_SOLVER["--flow-solver"]
        LINEAR_SCHEDULE["--use-linear-quadratic-schedule"]
    end
    
    subgraph "Guidance Configuration"
        CFG_SCALE["--cfg-scale"]
        EMBEDDED_CFG["--embedded-cfg-scale"]
        NEG_PROMPT["--neg-prompt"]
    end
    
    MODEL_BASE --> DIT_WEIGHT
    DIT_WEIGHT --> LOAD_KEY
    BATCH_SIZE --> INFER_STEPS
    VIDEO_SIZE --> VIDEO_LENGTH
    FLOW_SHIFT --> FLOW_REVERSE
    CFG_SCALE --> EMBEDDED_CFG
```

**Key Inference Parameters**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--infer-steps` | `50` | Denoising steps |
| `--video-size` | `(720, 1280)` | Height and width |
| `--video-length` | `129` | Frame count (4n+1 for 3D VAE) |
| `--flow-shift` | `7.0` | Flow matching shift factor |
| `--embedded-cfg-scale` | `6.0` | Embedded CFG strength |

Sources: [eval/HunyuanVideo/hyvideo/config.py:219-389]()

### Attention Configuration

The system supports multiple attention implementations with configurable parameters:

```mermaid
graph LR
    subgraph "Attention Implementation"
        ATTN_TYPE["--attn"]
        FLASH_DEFAULT["flash (default)"]
        XATTN_OPTION["xattn option"]
    end
    
    subgraph "XAttention Parameters"
        THRESHOLD["--threshold: 0.9"]
        STRIDE["--stride: 16"]
        WARMUP_STEPS["--attn-warmup-steps: 0"]
    end
    
    subgraph "Performance Options"
        USE_FP8["--use-fp8"]
        REPRODUCE["--reproduce"]
        DISABLE_AUTOCAST["--disable-autocast"]
    end
    
    ATTN_TYPE --> FLASH_DEFAULT
    ATTN_TYPE --> XATTN_OPTION
    XATTN_OPTION --> THRESHOLD
    XATTN_OPTION --> STRIDE
    XATTN_OPTION --> WARMUP_STEPS
```

**Attention Configuration Options**
- `--attn`: Implementation choice (`flash`, `xattn`, etc.)
- `--threshold`: XAttention sparsity threshold (default: 0.9)
- `--stride`: XAttention block stride (default: 16)
- `--use-fp8`: Enable FP8 quantization for memory efficiency

Sources: [eval/HunyuanVideo/hyvideo/config.py:361-387]()

## Parallel Processing Configuration

### Parallel Configuration Architecture

```mermaid
graph TD
    subgraph "Parallel Degrees"
        ULYSSES_DEGREE["--ulysses-degree"]
        RING_DEGREE["--ring-degree"]
        NPROC_PER_NODE["--nproc_per_node"]
    end
    
    subgraph "Supported Configurations"
        CONFIG_8GPU["8 GPU: 8x1, 4x2, 2x4, 1x8"]
        CONFIG_4GPU["4 GPU: 4x1, 2x2, 1x4"]
        CONFIG_2GPU["2 GPU: 2x1, 1x2"]
    end
    
    subgraph "Resolution Dependencies"
        RES_720P["720p: 1280x720"]
        RES_540P["540p: 960x544"]
        RES_SQUARE["Square: 960x960"]
    end
    
    ULYSSES_DEGREE --> CONFIG_8GPU
    RING_DEGREE --> CONFIG_8GPU
    NPROC_PER_NODE --> CONFIG_8GPU
    RES_720P --> CONFIG_8GPU
    RES_540P --> CONFIG_4GPU
    RES_SQUARE --> CONFIG_2GPU
```

**Parallel Processing Parameters**
- `--ulysses-degree`: Sequence parallelism degree
- `--ring-degree`: Ring attention parallelism degree  
- Configuration constraints depend on video resolution and frame count

**Performance Scaling**
For 1280x720 resolution (129 frames, 50 steps):
- 1 GPU: 1904.08s
- 2 GPUs: 934.09s (2.04x speedup)
- 4 GPUs: 514.08s (3.70x speedup)  
- 8 GPUs: 337.58s (5.64x speedup)

Sources: [eval/HunyuanVideo/hyvideo/config.py:392-409](), [eval/HunyuanVideo/README_zh.md:357-435]()

## Environment Setup and Validation

### Configuration Validation System

The `sanity_check_args()` function ensures configuration consistency:

```python
def sanity_check_args(args):
    # VAE channels validation
    vae_pattern = r"\d{2,3}-\d{1,2}c-\w+"
    vae_channels = int(args.vae.split("-")[1][:-1])
    
    if vae_channels != args.latent_channels:
        raise ValueError(f"Latent channels must match VAE channels")
```

**Critical Validation Checks**
1. VAE naming pattern compliance
2. Latent channel consistency with VAE configuration
3. Model resolution compatibility
4. Parallel configuration feasibility

**Memory Requirements**
| Resolution | Frame Count | Peak Memory |
|------------|-------------|-------------|
| 720x1280 | 129 | 60GB |
| 544x960 | 129 | 45GB |

Sources: [eval/HunyuanVideo/hyvideo/config.py:412-426](), [eval/HunyuanVideo/README_zh.md:220-229]()

---

# Page: Diffusion Pipeline

# Diffusion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/diffusion/__init__.py](eval/HunyuanVideo/hyvideo/diffusion/__init__.py)
- [eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py](eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py)

</details>



This document covers the diffusion pipeline system within HunyuanVideo, which is responsible for the core video generation process. The diffusion pipeline orchestrates the iterative denoising process that transforms noise into coherent video content using trained models.

For information about the broader HunyuanVideo architecture, see [Architecture Overview](#3.1). For details about text processing that feeds into the diffusion pipeline, see [Text Processing Pipeline](#3.2). For attention mechanism implementations used within the pipeline, see [Attention Mechanisms](#3.3).

## Pipeline Architecture Overview

The HunyuanVideo diffusion pipeline implements a flow-matching based approach for video generation. The pipeline takes processed text embeddings and iteratively refines random noise into structured video latents through a series of denoising steps.

```mermaid
graph TD
    subgraph "Input Processing"
        TEXT_EMBED["Text Embeddings"]
        NOISE["Random Noise"]
        CONFIG["Pipeline Config"]
    end
    
    subgraph "Core Pipeline Components"
        PIPELINE["HunyuanVideoPipeline"]
        SCHEDULER["FlowMatchDiscreteScheduler"]
        TRANSFORMER["Transformer Model"]
        VAE["3D VAE Decoder"]
    end
    
    subgraph "Processing Flow"
        INIT["Initialize Latents"]
        DENOISE["Denoising Steps"]
        DECODE["VAE Decode"]
    end
    
    subgraph "Output"
        VIDEO_LATENTS["Video Latents"]
        VIDEO_OUTPUT["Final Video"]
    end
    
    TEXT_EMBED --> PIPELINE
    NOISE --> PIPELINE
    CONFIG --> PIPELINE
    
    PIPELINE --> SCHEDULER
    PIPELINE --> TRANSFORMER
    PIPELINE --> VAE
    
    PIPELINE --> INIT
    INIT --> DENOISE
    DENOISE --> DECODE
    
    SCHEDULER --> DENOISE
    TRANSFORMER --> DENOISE
    DENOISE --> VIDEO_LATENTS
    VAE --> VIDEO_OUTPUT
    
    DECODE --> VIDEO_OUTPUT
```

**Diffusion Pipeline Architecture Overview**

Sources: [eval/HunyuanVideo/hyvideo/diffusion/__init__.py:1-3](), [eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py:1-2]()

## Core Components

### HunyuanVideoPipeline

The `HunyuanVideoPipeline` class serves as the main orchestrator for the video generation process. It coordinates between the text encoders, diffusion models, and VAE decoder to produce final video outputs.

```mermaid
graph LR
    subgraph "Pipeline Inputs"
        PROMPT["Text Prompt"]
        IMG_INPUT["Image Input (optional)"]
        PARAMS["Generation Parameters"]
    end
    
    subgraph "HunyuanVideoPipeline"
        VALIDATE["Input Validation"]
        ENCODE["Text Encoding"]
        SAMPLE["Diffusion Sampling"]
        DECODE["VAE Decoding"]
    end
    
    subgraph "Pipeline Outputs"
        VIDEO["Generated Video"]
        METADATA["Generation Metadata"]
    end
    
    PROMPT --> VALIDATE
    IMG_INPUT --> VALIDATE
    PARAMS --> VALIDATE
    
    VALIDATE --> ENCODE
    ENCODE --> SAMPLE
    SAMPLE --> DECODE
    
    DECODE --> VIDEO
    DECODE --> METADATA
```

**HunyuanVideoPipeline Component Flow**

Sources: [eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py:1-2]()

### FlowMatchDiscreteScheduler

The `FlowMatchDiscreteScheduler` implements the scheduling strategy for the diffusion process, managing the noise levels and timestep progression during video generation.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `HunyuanVideoPipeline` | Main pipeline orchestrator | Coordinates all generation steps |
| `FlowMatchDiscreteScheduler` | Diffusion scheduling | Manages timesteps and noise schedules |

Sources: [eval/HunyuanVideo/hyvideo/diffusion/__init__.py:1-3]()

## Integration with HunyuanVideo System

The diffusion pipeline integrates with several other components in the HunyuanVideo system:

```mermaid
graph TD
    subgraph "Text Processing (3.2)"
        CLIP_ENC["CLIP Encoder"]
        LLM_ENC["LLM Encoder"]
        TEXT_PROJ["Text Projection"]
    end
    
    subgraph "Diffusion Pipeline (3.5)"
        PIPELINE_CORE["HunyuanVideoPipeline"]
        SCHEDULER_CORE["FlowMatchDiscreteScheduler"]
    end
    
    subgraph "Attention Layer (3.3)"
        XATTN["XAttention"]
        FLASH_ATTN["Flash Attention"]
        TRANSFORMER_ATTN["Transformer Attention"]
    end
    
    subgraph "Model Components"
        DIFFUSION_MODEL["Diffusion Transformer"]
        VAE_MODEL["3D VAE"]
    end
    
    CLIP_ENC --> TEXT_PROJ
    LLM_ENC --> TEXT_PROJ
    TEXT_PROJ --> PIPELINE_CORE
    
    PIPELINE_CORE --> SCHEDULER_CORE
    PIPELINE_CORE --> DIFFUSION_MODEL
    PIPELINE_CORE --> VAE_MODEL
    
    DIFFUSION_MODEL --> XATTN
    DIFFUSION_MODEL --> FLASH_ATTN
    DIFFUSION_MODEL --> TRANSFORMER_ATTN
```

**HunyuanVideo System Integration**

Sources: [eval/HunyuanVideo/hyvideo/diffusion/__init__.py:1-3](), [eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py:1-2]()

## Pipeline Execution Flow

The diffusion pipeline follows a structured execution pattern that transforms text prompts into video content:

1. **Input Processing**: Text prompts are encoded using the text processing pipeline
2. **Latent Initialization**: Random noise is generated in the appropriate latent space dimensions
3. **Iterative Denoising**: The scheduler coordinates multiple denoising steps using the transformer model
4. **VAE Decoding**: Final latents are decoded into pixel space video frames
5. **Post-processing**: Generated video is formatted and returned with metadata

```mermaid
sequenceDiagram
    participant USER as "User Input"
    participant PIPELINE as "HunyuanVideoPipeline"
    participant SCHEDULER as "FlowMatchDiscreteScheduler"
    participant TRANSFORMER as "Diffusion Transformer"
    participant VAE as "3D VAE"
    
    USER->>PIPELINE: "Text prompt + config"
    PIPELINE->>PIPELINE: "Validate inputs"
    PIPELINE->>PIPELINE: "Encode text"
    PIPELINE->>SCHEDULER: "Initialize timesteps"
    
    loop "Denoising Steps"
        SCHEDULER->>PIPELINE: "Current timestep"
        PIPELINE->>TRANSFORMER: "Latents + text + timestep"
        TRANSFORMER->>PIPELINE: "Predicted noise"
        PIPELINE->>SCHEDULER: "Update latents"
    end
    
    PIPELINE->>VAE: "Final latents"
    VAE->>PIPELINE: "Decoded video"
    PIPELINE->>USER: "Generated video"
```

**Pipeline Execution Sequence**

Sources: [eval/HunyuanVideo/hyvideo/diffusion/__init__.py:1-3](), [eval/HunyuanVideo/hyvideo/diffusion/pipelines/__init__.py:1-2]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_hunyuan.sh](scripts/run_hunyuan.sh)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This page documents the comprehensive evaluation framework used to validate XAttention's performance across multiple domains including language modeling, video understanding, video generation, and computational efficiency. The evaluation system supports both standalone XAttention testing and integrated HunyuanVideo assessment.

For specific HunyuanVideo evaluation procedures, see [HunyuanVideo Evaluation](#4.2). For detailed evaluation data and metrics, see [Evaluation Data and Metrics](#4.3). For benchmark overview, see [Benchmark Overview](#4.1).

## Evaluation Architecture

The XAttention evaluation framework consists of multiple benchmark systems, each with specific configurations and parameters designed to test different aspects of the attention mechanism.

```mermaid
graph TD
    subgraph "XAttention Core"
        XattnCore["Xattention_prefill()"]
        XattnParams["stride, threshold, block_size"]
    end
    
    subgraph "Language Model Benchmarks"
        RULER["RULER Benchmark"]
        LongBench["LongBench"]
        RulerScript["run_ruler.sh"]
        LongBenchScript["run_longbench.sh"]
    end
    
    subgraph "Video & Multimodal Benchmarks"
        VLLM["VLLM QwenVL-2-7B"]
        HunyuanVideo["HunyuanVideo VBench"]
        VLLMScript["run_vllms.sh"]
        HunyuanScript["run_hunyuan.sh"]
    end
    
    subgraph "Performance Benchmarks"
        EfficiencyTest["attention_speedup.py"]
        DemoScript["run_demo.sh"]
    end
    
    XattnCore --> RULER
    XattnCore --> LongBench
    XattnCore --> VLLM
    XattnCore --> HunyuanVideo
    XattnCore --> EfficiencyTest
    
    RULER --> RulerScript
    LongBench --> LongBenchScript
    VLLM --> VLLMScript
    HunyuanVideo --> HunyuanScript
    
    XattnParams -.-> RulerScript
    XattnParams -.-> VLLMScript
    XattnParams -.-> HunyuanScript
```

**Sources:** [README.md:98-149](), [scripts/run_hunyuan.sh:1-6]()

## Benchmark Configuration Matrix

Each benchmark uses specific parameter configurations optimized for different evaluation scenarios:

| Benchmark | Model/Domain | Stride (S) | Threshold (τ) | Block Size | Context Length | Key Parameters |
|-----------|--------------|------------|---------------|------------|----------------|----------------|
| RULER | Language Models | 8, 16 | - | 128 | Variable | Long-context evaluation |
| LongBench | Language Models | - | - | 128 | Variable | Comprehensive LLM testing |
| VLLM | QwenVL-2-7B | 16 | 0.9 | 128 | Up to 1 hour video | 1 fps frame rate |
| HunyuanVideo | Video Generation | 8 | 0.9, 0.95 | 128 | Video sequences | VBench integration |
| Efficiency | Attention Speedup | Variable | Variable | 128 | 8k-256k tokens | Performance measurement |
| Demo | Llama-3-8B-Instruct | 16 | - | 128 | Up to 4.3M tokens | Single A100 GPU |

**Sources:** [README.md:100-129](), [scripts/run_hunyuan.sh:3]()

## Evaluation Workflow

The evaluation process follows a structured workflow that ensures consistent testing across all benchmarks:

```mermaid
graph LR
    subgraph "Setup Phase"
        EnvSetup["Environment Setup"]
        ModelPrep["Model Preparation"]
        ConfigValidation["Configuration Validation"]
    end
    
    subgraph "Execution Phase"
        RulerExec["bash scripts/run_ruler.sh"]
        LongBenchExec["bash scripts/run_longbench.sh"]
        VLLMExec["bash scripts/run_vllms.sh"]
        HunyuanExec["bash scripts/run_hunyuan.sh"]
        EfficiencyExec["python eval/efficiecy/attention_speedup.py"]
    end
    
    subgraph "Core Functions"
        XattnPrefill["Xattention_prefill()"]
        UtilFunctions["create_causal_mask(), find_blocks_chunked()"]
        BlockSparseattn["block_sparse_attn_func()"]
    end
    
    subgraph "Results Collection"
        RulerResults["RULER Scores"]
        LongBenchResults["LongBench Metrics"]
        VLLMResults["Video Understanding Scores"]
        HunyuanResults["VBench Evaluation"]
        SpeedupResults["Acceleration Measurements"]
    end
    
    EnvSetup --> ModelPrep
    ModelPrep --> ConfigValidation
    ConfigValidation --> RulerExec
    ConfigValidation --> LongBenchExec
    ConfigValidation --> VLLMExec
    ConfigValidation --> HunyuanExec
    ConfigValidation --> EfficiencyExec
    
    RulerExec --> XattnPrefill
    LongBenchExec --> XattnPrefill
    VLLMExec --> XattnPrefill
    HunyuanExec --> XattnPrefill
    EfficiencyExec --> XattnPrefill
    
    XattnPrefill --> UtilFunctions
    UtilFunctions --> BlockSparseattn
    
    RulerExec --> RulerResults
    LongBenchExec --> LongBenchResults
    VLLMExec --> VLLMResults
    HunyuanExec --> HunyuanResults
    EfficiencyExec --> SpeedupResults
```

**Sources:** [README.md:98-149](), [xattn/src/utils.py:3-43](), [xattn/src/utils.py:44-192]()

## Key Evaluation Components

### Core Attention Functions

The evaluation framework relies on several core functions from the XAttention system:

- **`Xattention_prefill()`**: Main attention function used across all benchmarks
- **`create_causal_mask()`**: Generates causal attention masks for transformer models [xattn/src/utils.py:3-43]()
- **`find_blocks_chunked()`**: Selects relevant attention blocks based on threshold or count [xattn/src/utils.py:44-192]()

### Benchmark Execution Scripts

Each benchmark category has dedicated execution scripts:

- **`scripts/run_ruler.sh`**: Executes RULER benchmark with S=8,16 configurations
- **`scripts/run_longbench.sh`**: Runs comprehensive LongBench evaluation
- **`scripts/run_vllms.sh`**: Tests video understanding on QwenVL-2-7B
- **`scripts/run_hunyuan.sh`**: Evaluates HunyuanVideo with VBench integration [scripts/run_hunyuan.sh:1-6]()
- **`eval/efficiecy/attention_speedup.py`**: Measures computational performance

### Parameter Configuration

The evaluation system supports flexible parameter configuration:

| Parameter | Type | Purpose | Range |
|-----------|------|---------|--------|
| `stride` | int | Block selection stride | 8, 16 |
| `threshold` | float | Attention weight threshold | 0.9, 0.95 |
| `block_size` | int | Attention block size | 128 (default) |
| `chunk_size` | int | Processing chunk size | 2048 (default) |
| `use_triton` | bool | Enable Triton kernels | true/false |

**Sources:** [README.md:77-90](), [README.md:100-129]()

## Performance Measurement

The evaluation framework includes comprehensive performance measurement capabilities:

```mermaid
graph TD
    subgraph "Efficiency Testing"
        SpeedupTest["attention_speedup.py"]
        TokenRange["8k-256k tokens"]
        AccelMeasurement["Up to 13.5x speedup"]
    end
    
    subgraph "Attention Breakdown"
        PatternSelection["Pattern Selection Time"]
        ComputeTime["Attention Computation Time"]
        MemoryUsage["Memory Usage Analysis"]
    end
    
    subgraph "Comparative Analysis"
        XattnPerf["XAttention Performance"]
        FlashAttnPerf["FlashAttention Baseline"]
        VanillaAttnPerf["Vanilla Attention Baseline"]
    end
    
    SpeedupTest --> TokenRange
    TokenRange --> AccelMeasurement
    
    SpeedupTest --> PatternSelection
    SpeedupTest --> ComputeTime
    SpeedupTest --> MemoryUsage
    
    AccelMeasurement --> XattnPerf
    AccelMeasurement --> FlashAttnPerf
    AccelMeasurement --> VanillaAttnPerf
```

**Sources:** [README.md:131-149]()

The evaluation system demonstrates XAttention's effectiveness across multiple domains while maintaining compatibility with existing transformer architectures and providing detailed performance analytics for optimization and comparison purposes.

---

# Page: Benchmark Overview

# Benchmark Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document provides a comprehensive overview of the evaluation and benchmarking framework used to validate the XAttention system. The benchmarking suite encompasses multiple domains including long-context language modeling, video understanding, video generation, and computational efficiency measurement. For detailed evaluation data and metrics interpretation, see [Evaluation Data and Metrics](#4.3). For HunyuanVideo-specific evaluation procedures, see [HunyuanVideo Evaluation](#4.2).

## Evaluation Framework Architecture

The XAttention repository implements a multi-tier evaluation system that tests both core attention mechanisms and integrated applications across diverse use cases.

### Benchmark System Overview

```mermaid
graph TD
    subgraph "Core_XAttention_System"
        Xattention_prefill["Xattention_prefill()"]
        xattn_estimate["xattn_estimate()"]
        find_blocks_chunked["find_blocks_chunked()"]
        create_causal_mask["create_causal_mask()"]
    end
    
    subgraph "Benchmark_Categories"
        LLM_Benchmarks["LLM Benchmarks"]
        Video_Benchmarks["Video Benchmarks"] 
        Efficiency_Benchmarks["Efficiency Benchmarks"]
    end
    
    subgraph "LLM_Evaluation_Suite"
        RULER["RULER"]
        LongBench["LongBench"]
        VLLM_Tests["VLLM Tests"]
    end
    
    subgraph "Video_Evaluation_Suite"
        HunyuanVideo_Eval["HunyuanVideo Evaluation"]
        VideoMME["VideoMME"]
        VBench["VBench"]
    end
    
    subgraph "Efficiency_Evaluation_Suite"
        attention_speedup_py["attention_speedup.py"]
        Prefill_Speedup["Prefill Speedup Tests"]
        Memory_Usage["Memory Usage Analysis"]
    end
    
    Xattention_prefill --> LLM_Benchmarks
    Xattention_prefill --> Video_Benchmarks
    Xattention_prefill --> Efficiency_Benchmarks
    
    LLM_Benchmarks --> RULER
    LLM_Benchmarks --> LongBench  
    LLM_Benchmarks --> VLLM_Tests
    
    Video_Benchmarks --> HunyuanVideo_Eval
    Video_Benchmarks --> VideoMME
    Video_Benchmarks --> VBench
    
    Efficiency_Benchmarks --> attention_speedup_py
    Efficiency_Benchmarks --> Prefill_Speedup
    Efficiency_Benchmarks --> Memory_Usage
```

**Sources:** [README.md:98-148](), [xattn/src/utils.py:44-192]()

### Evaluation Script Mapping

```mermaid
graph LR
    subgraph "Script_Execution_Layer"
        run_ruler_sh["run_ruler.sh"]
        run_longbench_sh["run_longbench.sh"]
        run_vllms_sh["run_vllms.sh"]
        run_hunyuan_sh["run_hunyuan.sh"]
        run_demo_sh["run_demo.sh"]
        attention_speedup_py["attention_speedup.py"]
    end
    
    subgraph "Configuration_Parameters"
        RULER_Config["S=8,16"]
        VLLM_Config["S=16, τ=0.9"]
        Hunyuan_Config["S=8, τ=0.9/0.95"]
        Demo_Config["4.3M tokens, A100"]
        Speedup_Config["8k-256k tokens"]
    end
    
    subgraph "Target_Models"
        Llama_3_8B["gradientai/Llama-3-8B-Instruct-Gradient-1048k"]
        QwenVL_2_7B["QwenVL-2-7B"]
        HunyuanVideo_Model["HunyuanVideo"]
    end
    
    run_ruler_sh --> RULER_Config
    run_vllms_sh --> VLLM_Config
    run_hunyuan_sh --> Hunyuan_Config
    run_demo_sh --> Demo_Config
    attention_speedup_py --> Speedup_Config
    
    RULER_Config --> Llama_3_8B
    VLLM_Config --> QwenVL_2_7B
    Hunyuan_Config --> HunyuanVideo_Model
    Demo_Config --> Llama_3_8B
```

**Sources:** [README.md:92-96](), [README.md:101-129](), [README.md:144-148]()

## Benchmark Categories

### Language Model Benchmarks

#### RULER Benchmark
RULER evaluates long-context capabilities using configurable stride parameters. The evaluation supports two primary configurations:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Stride (S) | 8, 16 | Block selection granularity |
| Model | `gradientai/Llama-3-8B-Instruct-Gradient-1048k` | Long-context model |
| Script | `scripts/run_ruler.sh` | Execution wrapper |

The RULER benchmark requires model directory configuration in `eval/RULER/scripts/run.sh` before execution.

**Sources:** [README.md:100-109]()

#### LongBench Evaluation  
LongBench provides comprehensive language model testing across multiple tasks. The evaluation requires additional dependencies:

```bash
pip install fuzzywuzzy rouge
```

Execution is handled through `scripts/run_longbench.sh` which orchestrates the complete evaluation pipeline.

**Sources:** [README.md:111-116]()

#### VLLM Integration Tests
VLLM benchmarks focus on inference optimization with the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Stride (S) | 16 | Block selection interval |
| Threshold (τ) | 0.9 | Attention weight threshold |
| Target Model | QwenVL-2-7B | Video-language model |
| Frame Rate | 1 FPS | Video processing rate |
| Max Duration | 1 hour | Video length limit |

The VLLM evaluation demonstrates XAttention's superiority over existing sparse attention methods and competitive performance against FlashAttention on long video sequences.

**Sources:** [README.md:117-123]()

### Video Generation Benchmarks

#### HunyuanVideo Evaluation
HunyuanVideo benchmarks test video generation quality with XAttention integration:

| Parameter | Values | Usage Context |
|-----------|--------|---------------|
| Threshold (τ) | 0.9, 0.95 | Attention sparsity control |
| Stride (S) | 8 | Block selection granularity |
| Script | `scripts/run_hunyuan.sh` | Execution framework |

The evaluation supports parameter adjustment for different quality-performance trade-offs.

**Sources:** [README.md:125-129]()

### Efficiency Benchmarks

#### Speedup Analysis
The efficiency evaluation framework measures XAttention performance across varying sequence lengths:

```mermaid
graph TD
    subgraph "Sequence_Length_Range"
        seq_8k["8k tokens"]
        seq_16k["16k tokens"] 
        seq_32k["32k tokens"]
        seq_64k["64k tokens"]
        seq_128k["128k tokens"]
        seq_256k["256k tokens"]
    end
    
    subgraph "Measurement_Metrics"
        Prefill_Speedup["Prefill Speedup"]
        Attention_Breakdown["Attention Time Breakdown"]
        Pattern_Selection["Pattern Selection Acceleration"]
    end
    
    subgraph "Execution_Framework"
        attention_speedup_py["eval/efficiecy/attention_speedup.py"]
        CUDA_VISIBLE_DEVICES["CUDA_VISIBLE_DEVICES=<device_idx>"]
    end
    
    seq_8k --> Prefill_Speedup
    seq_16k --> Prefill_Speedup
    seq_32k --> Prefill_Speedup
    seq_64k --> Prefill_Speedup
    seq_128k --> Prefill_Speedup
    seq_256k --> Prefill_Speedup
    
    Prefill_Speedup --> attention_speedup_py
    Attention_Breakdown --> attention_speedup_py
    Pattern_Selection --> attention_speedup_py
    
    CUDA_VISIBLE_DEVICES --> attention_speedup_py
```

The efficiency evaluation demonstrates up to 13.5× acceleration in attention computation, with detailed timing breakdowns showing the effectiveness of the pattern selection process.

**Sources:** [README.md:131-148]()

## Configuration Parameters

### Core XAttention Parameters
The benchmarking framework utilizes key parameters from the `Xattention_prefill` function and utility functions:

| Parameter | Function | Default/Tested Values | Purpose |
|-----------|----------|----------------------|---------|
| `stride` | `Xattention_prefill` | 8, 16 | Block selection interval |
| `block_size` | `Xattention_prefill` | 128 | Individual block size |
| `threshold` | `find_blocks_chunked` | 0.9, 0.95 | Attention weight threshold |
| `num_to_choose` | `find_blocks_chunked` | Variable | Fixed block count selection |
| `use_triton` | `Xattention_prefill` | True | Triton kernel acceleration |
| `chunk_size` | `Xattention_prefill` | 2048 | Processing chunk size |

**Sources:** [README.md:88](), [xattn/src/utils.py:44-63]()

### Causal Masking Configuration
The `create_causal_mask` function supports causal attention requirements across benchmarks:

| Parameter | Type | Description |
|-----------|------|-------------|
| `batch_size` | int | Sequence batch size |
| `head_num` | int | Number of attention heads |
| `block_size` | int | Block size for masking |
| `block_num` | int | Total number of blocks |
| `divide_block_num` | int | Causality application point |

**Sources:** [xattn/src/utils.py:3-42]()

## Evaluation Workflow

### Benchmark Execution Pipeline

```mermaid
graph TD
    subgraph "Environment_Setup"
        conda_env["conda create -yn xattn python=3.10"]
        install_deps["pip install dependencies"]
        install_xattn["pip install -e ."]
        setup_bssa["Block-Sparse-Attention setup"]
    end
    
    subgraph "Model_Preparation" 
        model_config["Configure MODEL_DIR"]
        download_models["Download target models"]
        setup_paths["Export PYTHONPATH"]
    end
    
    subgraph "Benchmark_Execution"
        run_ruler["bash scripts/run_ruler.sh"]
        run_longbench["bash scripts/run_longbench.sh"] 
        run_vllms["bash scripts/run_vllms.sh"]
        run_hunyuan["bash scripts/run_hunyuan.sh"]
        run_speedup["python eval/efficiecy/attention_speedup.py"]
    end
    
    subgraph "Result_Collection"
        accuracy_metrics["Accuracy Metrics"]
        speedup_metrics["Speedup Measurements"]
        memory_metrics["Memory Usage"]
        quality_metrics["Generation Quality"]
    end
    
    conda_env --> install_deps
    install_deps --> install_xattn
    install_xattn --> setup_bssa
    
    setup_bssa --> model_config
    model_config --> download_models
    download_models --> setup_paths
    
    setup_paths --> run_ruler
    setup_paths --> run_longbench
    setup_paths --> run_vllms
    setup_paths --> run_hunyuan
    setup_paths --> run_speedup
    
    run_ruler --> accuracy_metrics
    run_longbench --> accuracy_metrics
    run_vllms --> accuracy_metrics
    run_hunyuan --> quality_metrics
    run_speedup --> speedup_metrics
    run_speedup --> memory_metrics
```

**Sources:** [README.md:40-73](), [README.md:98-148]()

The evaluation framework provides comprehensive validation of XAttention across multiple domains, demonstrating both accuracy preservation and significant computational improvements. Each benchmark category serves a specific purpose in validating different aspects of the sparse attention mechanism, from long-context language understanding to video generation efficiency.

---

# Page: HunyuanVideo Evaluation

# HunyuanVideo Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_hunyuan.sh](scripts/run_hunyuan.sh)

</details>



This page documents the evaluation procedures and methodology used to assess the HunyuanVideo video generation system with XAttention integration. The evaluation focuses on comparing video generation quality between XAttention-enabled models and baseline implementations using the VBench evaluation framework.

For general evaluation framework overview, see [Benchmark Overview](#4.1). For evaluation datasets and metrics interpretation, see [Evaluation Data and Metrics](#4.3).

## Purpose and Scope

The HunyuanVideo evaluation system validates the effectiveness of XAttention integration in video generation tasks by comparing quality metrics between sparse attention and full attention implementations. The evaluation uses VBench as the primary assessment framework to measure video generation quality across multiple dimensions.

## Evaluation Framework Architecture

The HunyuanVideo evaluation system is structured around VBench integration with configurable attention mechanisms:

```mermaid
graph TD
    SCRIPT["run_hunyuan.sh"]
    EVAL_DIR["eval/HunyuanVideo/"]
    VBENCH_RUNNER["run_vbench.py"]
    
    subgraph "Attention Configurations"
        XATTN_CONFIG["XAttention Configuration"]
        FLASH_CONFIG["Flash Attention Configuration"]
    end
    
    subgraph "VBench Framework"
        VBENCH_CORE["VBench Core"]
        QUALITY_METRICS["Quality Metrics"]
        PROMPT_SAMPLING["Prompt Sampling"]
    end
    
    subgraph "Evaluation Parameters"
        NUM_PROMPTS["num_sampled_prompts"]
        THRESHOLD["threshold: 0.95"]
        STRIDE["stride: 8"]
        ATTN_TYPE["attn: xattn/flash"]
    end
    
    SCRIPT --> EVAL_DIR
    EVAL_DIR --> VBENCH_RUNNER
    
    VBENCH_RUNNER --> XATTN_CONFIG
    VBENCH_RUNNER --> FLASH_CONFIG
    
    XATTN_CONFIG --> VBENCH_CORE
    FLASH_CONFIG --> VBENCH_CORE
    
    VBENCH_CORE --> QUALITY_METRICS
    VBENCH_CORE --> PROMPT_SAMPLING
    
    NUM_PROMPTS --> VBENCH_RUNNER
    THRESHOLD --> XATTN_CONFIG
    STRIDE --> XATTN_CONFIG
    ATTN_TYPE --> VBENCH_RUNNER
```

Sources: [scripts/run_hunyuan.sh:1-6]()

## Evaluation Methodology

### VBench Integration

The evaluation system leverages VBench for comprehensive video quality assessment. The `run_vbench.py` script serves as the primary evaluation interface, accepting different attention mechanism configurations for comparative analysis.

### Configuration Parameters

The evaluation supports the following key parameters:

| Parameter | Purpose | XAttention Value | Flash Attention Value |
|-----------|---------|------------------|---------------------|
| `num_sampled_prompts` | Number of prompts to evaluate | 1 | 1 |
| `attn` | Attention mechanism type | `xattn` | `flash` |
| `threshold` | XAttention sparsity threshold | 0.95 | N/A |
| `stride` | XAttention block stride | 8 | N/A |

### Attention Mechanism Comparison

The evaluation framework compares two attention implementations:

```mermaid
graph LR
    subgraph "XAttention Configuration"
        XATTN_PARAMS["--attn xattn<br/>--threshold 0.95<br/>--stride 8"]
        XATTN_EVAL["XAttention Evaluation"]
    end
    
    subgraph "Flash Attention Configuration"
        FLASH_PARAMS["--attn flash"]
        FLASH_EVAL["Flash Attention Evaluation"]
    end
    
    subgraph "VBench Assessment"
        QUALITY_COMPARISON["Quality Metrics Comparison"]
        PERFORMANCE_ANALYSIS["Performance Analysis"]
    end
    
    XATTN_PARAMS --> XATTN_EVAL
    FLASH_PARAMS --> FLASH_EVAL
    
    XATTN_EVAL --> QUALITY_COMPARISON
    FLASH_EVAL --> QUALITY_COMPARISON
    
    QUALITY_COMPARISON --> PERFORMANCE_ANALYSIS
```

Sources: [scripts/run_hunyuan.sh:3,5]()

## Evaluation Workflow

### Execution Process

The evaluation follows a standardized workflow defined in the run script:

1. **Environment Setup**: Navigate to the evaluation directory at `eval/HunyuanVideo`
2. **XAttention Evaluation**: Execute VBench with XAttention parameters (threshold=0.95, stride=8)
3. **Baseline Evaluation**: Execute VBench with Flash attention for comparison
4. **Results Collection**: VBench generates comparative quality metrics

### Script Structure

The evaluation script implements a sequential comparison approach:

```mermaid
graph TD
    START["Script Execution"]
    CD_CMD["cd eval/HunyuanVideo"]
    
    subgraph "XAttention Evaluation"
        XATTN_CMD["python run_vbench.py --num_sampled_prompts 1 --attn xattn --threshold 0.95 --stride 8"]
        XATTN_RESULTS["XAttention Results"]
    end
    
    subgraph "Flash Attention Evaluation"
        FLASH_CMD["python run_vbench.py --num_sampled_prompts 1 --attn flash"]
        FLASH_RESULTS["Flash Attention Results"]
    end
    
    COMPARISON["Results Comparison"]
    
    START --> CD_CMD
    CD_CMD --> XATTN_CMD
    XATTN_CMD --> XATTN_RESULTS
    XATTN_RESULTS --> FLASH_CMD
    FLASH_CMD --> FLASH_RESULTS
    FLASH_RESULTS --> COMPARISON
```

Sources: [scripts/run_hunyuan.sh:1-5]()

## Configuration Details

### XAttention Parameters

The XAttention evaluation uses specific optimization parameters:
- **Threshold**: 0.95 for high sparsity while maintaining quality
- **Stride**: 8 for efficient block-sparse computation
- **Attention Type**: `xattn` to enable XAttention mechanisms

### Evaluation Scope

The current evaluation configuration focuses on:
- Single prompt sampling (`num_sampled_prompts=1`) for controlled comparison
- Direct quality assessment between attention mechanisms
- VBench-based quality metrics for standardized evaluation

This evaluation framework provides a systematic approach to validating XAttention integration in video generation workflows, enabling quantitative comparison of quality and performance characteristics.

Sources: [scripts/run_hunyuan.sh:1-6]()

---

# Page: Evaluation Data and Metrics

# Evaluation Data and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/all_dimension_longer.txt](eval/HunyuanVideo/all_dimension_longer.txt)

</details>



This document describes the evaluation datasets, metrics, and measurement approaches used to assess XAttention performance across different domains. The evaluation framework encompasses language model benchmarks, video generation quality assessment, and efficiency measurements.

For general benchmark execution procedures, see [Benchmark Overview](#4.1). For HunyuanVideo-specific evaluation workflows, see [HunyuanVideo Evaluation](#4.2).

## Purpose and Scope

The XAttention repository implements a comprehensive evaluation system that validates sparse attention mechanisms across multiple use cases:

- **Language Model Evaluation**: RULER and LongBench benchmarks for long-context performance
- **Video Generation Assessment**: HunyuanVideo quality metrics and VBench integration  
- **Inference Optimization**: VLLM performance testing
- **Efficiency Benchmarking**: Speedup measurements and memory usage analysis

## Evaluation Dataset Overview

```mermaid
graph TD
    subgraph "Language Model Datasets"
        RULER_DATA["RULER Dataset<br/>Long-context tasks"]
        LONGBENCH_DATA["LongBench Dataset<br/>Comprehensive LLM eval"]
    end
    
    subgraph "Video Generation Datasets"
        HUNYUAN_PROMPTS["all_dimension_longer.txt<br/>335 video prompts"]
        VBENCH_DATA["VBench Dataset<br/>Video quality metrics"]
    end
    
    subgraph "Efficiency Datasets"
        SPEEDUP_DATA["attention_speedup.py<br/>Performance benchmarks"]
        MEMORY_DATA["Memory usage metrics"]
    end
    
    subgraph "Configuration Files"
        RULER_CONFIG["RULER configs<br/>S=8,16"]
        VLLM_CONFIG["VLLM configs<br/>τ=0.9, S=16"] 
        HUNYUAN_CONFIG["HunyuanVideo configs<br/>τ=0.9/0.95, S=8"]
    end
    
    RULER_CONFIG --> RULER_DATA
    VLLM_CONFIG --> RULER_DATA
    HUNYUAN_CONFIG --> HUNYUAN_PROMPTS
    
    HUNYUAN_PROMPTS --> VBENCH_DATA
```

**Sources**: `eval/HunyuanVideo/all_dimension_longer.txt`, repository structure from system diagrams

## Metrics and Measurement Frameworks

### Language Model Metrics

The evaluation system measures XAttention performance on language tasks using established benchmarks:

| Benchmark | Metric Categories | Configuration Parameters |
|-----------|------------------|-------------------------|
| RULER | Needle-in-haystack, summarization, QA | S=8,16 (sparsity levels) |
| LongBench | Reading comprehension, code completion | Standard configurations |
| VLLM | Inference throughput, latency | τ=0.9, S=16 |

### Video Generation Metrics  

HunyuanVideo evaluation uses VBench framework integration:

```mermaid
graph LR
    subgraph "Input Data"
        TEXT_PROMPTS["all_dimension_longer.txt<br/>Text prompts"]
        CONFIG_PARAMS["τ=0.9/0.95, S=8<br/>XAttention params"]
    end
    
    subgraph "Generation Pipeline"
        HUNYUAN_MODEL["HunyuanVideo Model<br/>with XAttention"]
        VIDEO_OUTPUT["Generated Videos"]
    end
    
    subgraph "Evaluation Metrics"
        VBENCH["VBench Framework"]
        QUALITY_SCORES["Quality Scores"]
        EFFICIENCY_METRICS["Efficiency Metrics"]
    end
    
    TEXT_PROMPTS --> HUNYUAN_MODEL
    CONFIG_PARAMS --> HUNYUAN_MODEL
    HUNYUAN_MODEL --> VIDEO_OUTPUT
    VIDEO_OUTPUT --> VBENCH
    VBENCH --> QUALITY_SCORES
    VBENCH --> EFFICIENCY_METRICS
```

**Sources**: `eval/HunyuanVideo/all_dimension_longer.txt:1-335`, system architecture diagrams

### Efficiency Benchmarking

Performance measurements span multiple dimensions:

- **Speedup Analysis**: Token range 8k-256k, comparative baseline measurements
- **Memory Usage**: Peak memory consumption, allocation patterns  
- **Attention Pattern Quality**: Sparsity effectiveness, accuracy preservation

## HunyuanVideo Evaluation Dataset

The primary video generation evaluation dataset contains 335 carefully crafted prompts covering diverse scenarios:

```mermaid
graph TD
    subgraph "Prompt Categories in all_dimension_longer.txt"
        OBJECTS["Object-focused prompts<br/>Lines 1-100"]
        SCENES["Scene descriptions<br/>Lines 101-200"] 
        ACTIONS["Action sequences<br/>Lines 201-300"]
        COMPLEX["Complex scenarios<br/>Lines 301-335"]
    end
    
    subgraph "Evaluation Dimensions"
        VISUAL_QUALITY["Visual Quality<br/>Resolution, clarity"]
        TEMPORAL_COHERENCE["Temporal Coherence<br/>Frame consistency"]
        TEXT_ALIGNMENT["Text Alignment<br/>Prompt fidelity"]
        EFFICIENCY["Generation Efficiency<br/>Speed, memory"]
    end
    
    OBJECTS --> VISUAL_QUALITY
    SCENES --> TEMPORAL_COHERENCE  
    ACTIONS --> TEXT_ALIGNMENT
    COMPLEX --> EFFICIENCY
```

### Dataset Structure and Content

The `all_dimension_longer.txt` file contains structured prompts with specific characteristics:

- **Line Format**: Sequential numbering with detailed scene descriptions
- **Content Diversity**: Static scenes, dynamic actions, object interactions
- **Complexity Gradation**: Simple object focus to complex multi-element scenarios
- **Evaluation Coverage**: All major video generation quality dimensions

Example prompt categories from the dataset:
- **Static Object Scenes** (lines 1-50): Focus on object detail and clarity
- **Environmental Scenes** (lines 51-150): Spatial composition and atmosphere  
- **Character Actions** (lines 151-250): Motion coherence and realism
- **Complex Interactions** (lines 251-335): Multi-element coordination

**Sources**: `eval/HunyuanVideo/all_dimension_longer.txt:1-335`

## Data Processing and Metric Collection

### Evaluation Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Input Layer"
        PROMPT_FILE["all_dimension_longer.txt"]
        CONFIG_FILES["Configuration Files"]
    end
    
    subgraph "Processing Layer"  
        HUNYUAN_PIPELINE["HunyuanVideo Pipeline"]
        XATTENTION_LAYER["XAttention Integration"]
        VBENCH_PROCESSOR["VBench Processor"]
    end
    
    subgraph "Metric Collection"
        QUALITY_COLLECTOR["Quality Metrics"]
        PERF_COLLECTOR["Performance Metrics"] 
        EFFICIENCY_COLLECTOR["Efficiency Metrics"]
    end
    
    subgraph "Output Layer"
        RESULTS_DB["Results Database"]
        REPORT_GEN["Report Generation"]
    end
    
    PROMPT_FILE --> HUNYUAN_PIPELINE
    CONFIG_FILES --> XATTENTION_LAYER
    HUNYUAN_PIPELINE --> XATTENTION_LAYER
    XATTENTION_LAYER --> VBENCH_PROCESSOR
    
    VBENCH_PROCESSOR --> QUALITY_COLLECTOR
    VBENCH_PROCESSOR --> PERF_COLLECTOR
    XATTENTION_LAYER --> EFFICIENCY_COLLECTOR
    
    QUALITY_COLLECTOR --> RESULTS_DB
    PERF_COLLECTOR --> RESULTS_DB  
    EFFICIENCY_COLLECTOR --> RESULTS_DB
    RESULTS_DB --> REPORT_GEN
```

**Sources**: Repository structure analysis, `eval/HunyuanVideo/` directory

## Configuration Parameters and Data Formats

### XAttention Configuration for Evaluation

The evaluation system uses specific parameter configurations optimized for different benchmark types:

| Parameter | RULER/LongBench | VLLM | HunyuanVideo |
|-----------|----------------|------|--------------|
| Sparsity (S) | 8, 16 | 16 | 8 |
| Threshold (τ) | Default | 0.9 | 0.9, 0.95 |
| Token Range | Variable | 8k-256k | Video-dependent |

### Data Format Specifications

- **Prompt Files**: UTF-8 text, line-delimited entries with numeric prefixes
- **Configuration Files**: JSON/YAML parameter specifications
- **Metric Output**: Structured JSON with nested performance categories
- **Video Output**: Standard video formats compatible with VBench framework

**Sources**: Configuration patterns from system architecture, `eval/HunyuanVideo/all_dimension_longer.txt:1-10`

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/HunyuanVideo/README.md](eval/HunyuanVideo/README.md)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document provides comprehensive installation instructions for the XAttention framework and HunyuanVideo system. It covers environment setup, dependency installation, and initial configuration required to run XAttention's block sparse attention algorithms and HunyuanVideo's video generation capabilities.

For information about using XAttention after installation, see [Demo and Usage Examples](#2.2). For HunyuanVideo-specific configuration details, see [Configuration and Setup](#3.4).

## Prerequisites

The XAttention framework requires specific hardware and software configurations:

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| GPU | NVIDIA A100 or equivalent | Required for CUDA acceleration |
| CUDA | 11.8 or 12.4 | Recommended versions for stability |
| Memory | 16GB+ GPU memory | For long-context sequences |
| Python | 3.10 | Tested version |

### System Dependencies

The installation process requires several system-level packages and CUDA toolkit components that must be configured before installing Python dependencies.

Sources: [README.md:42-73]()

## XAttention Environment Setup

### Core Installation Flow

The XAttention installation follows a multi-stage process that sets up the conda environment, installs CUDA dependencies, and configures the sparse attention kernels.

```mermaid
flowchart TD
    START["Installation Start"] --> CONDA["conda create -yn xattn python=3.10"]
    CONDA --> ACTIVATE["conda activate xattn"]
    ACTIVATE --> GIT["conda install -y git"]
    GIT --> CUDA_TOOLKIT["nvidia/label/cuda-12.4.0::cuda-toolkit"]
    CUDA_TOOLKIT --> CUDA_DEV["nvidia::cuda-cudart-dev"]
    CUDA_DEV --> PYTORCH["pytorch torchvision torchaudio pytorch-cuda=12.4"]
    PYTORCH --> PIP_DEPS["pip install transformers accelerate vllm"]
    PIP_DEPS --> FLASH_ATTN["pip install flash-attn==2.6.3"]
    FLASH_ATTN --> XATTN_INSTALL["pip install -e ."]
    XATTN_INSTALL --> BLOCK_SPARSE["Block-Sparse-Attention setup"]
    BLOCK_SPARSE --> PYTHONPATH["export PYTHONPATH"]
    PYTHONPATH --> COMPLETE["Installation Complete"]
```

**Installation Flow for XAttention Environment**

Sources: [README.md:42-73]()

### Step-by-Step Installation

1. **Create Conda Environment**
```bash
conda create -yn xattn python=3.10
conda activate xattn
```

2. **Install CUDA Components**
```bash
conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev
conda install -y pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia
```

3. **Install Python Dependencies**
```bash
pip install transformers==4.46 accelerate sentencepiece minference datasets wandb zstandard matplotlib huggingface_hub==0.23.2 torch torchaudio torchvision xformers vllm==0.6.3.post1 vllm-flash-attn==2.6.1
pip install tensor_parallel==2.0.0
```

4. **Install Performance Libraries**
```bash
pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation
pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.4/
```

5. **Install Evaluation Dependencies**
```bash
pip install seaborn rouge_score einops pandas
pip install fuzzywuzzy rouge
```

6. **Install XAttention Package**
```bash
pip install -e .
```

7. **Install Block Sparse Attention**
```bash
git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git
cd Block-Sparse-Attention
python setup.py install
cd ..
export PYTHONPATH="$PYTHONPATH:$(pwd)"
```

Sources: [README.md:42-73]()

## HunyuanVideo Environment Setup

### Installation Options

HunyuanVideo provides multiple installation paths depending on your CUDA version and deployment requirements:

```mermaid
graph TD
    HUNYUAN_START["HunyuanVideo Installation"] --> CUDA_CHOICE{"CUDA Version?"}
    CUDA_CHOICE -->|"11.8"| CUDA11["CUDA 11.8 Path"]
    CUDA_CHOICE -->|"12.4"| CUDA12["CUDA 12.4 Path"]
    CUDA_CHOICE -->|"Docker"| DOCKER["Docker Installation"]
    
    CUDA11 --> PYTORCH11["pytorch==2.4.0 pytorch-cuda=11.8"]
    CUDA12 --> PYTORCH12["pytorch==2.4.0 pytorch-cuda=12.4"]
    
    PYTORCH11 --> REQ11["pip install -r requirements.txt"]
    PYTORCH12 --> REQ12["pip install -r requirements.txt"]
    
    REQ11 --> FLASH11["flash-attention v2.6.3"]
    REQ12 --> FLASH12["flash-attention v2.6.3"]
    
    FLASH11 --> XDIT11["xfuser==0.4.0"]
    FLASH12 --> XDIT12["xfuser==0.4.0"]
    
    DOCKER --> DOCKER_PULL["docker pull hunyuanvideo/hunyuanvideo"]
    DOCKER_PULL --> DOCKER_RUN["docker run with GPU access"]
    
    XDIT11 --> COMPLETE1["Manual Installation Complete"]
    XDIT12 --> COMPLETE2["Manual Installation Complete"]
    DOCKER_RUN --> COMPLETE3["Docker Installation Complete"]
```

**HunyuanVideo Installation Paths**

Sources: [eval/HunyuanVideo/README.md:9-54]()

### Manual Installation for CUDA 12.4

```bash
# Install PyTorch
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=12.4 -c pytorch -c nvidia

# Install dependencies
python -m pip install -r requirements.txt

# Install flash attention
python -m pip install ninja
python -m pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3

# Install xDiT for parallel inference
python -m pip install xfuser==0.4.0
```

### Docker Installation

```bash
# For CUDA 12.4
docker pull hunyuanvideo/hunyuanvideo:cuda_12
docker run -itd --gpus all --init --net=host --uts=host --ipc=host --name hunyuanvideo --security-opt=seccomp=unconfined --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged hunyuanvideo/hunyuanvideo:cuda_12

# For CUDA 11.8
docker pull hunyuanvideo/hunyuanvideo:cuda_11
docker run -itd --gpus all --init --net=host --uts=host --ipc=host --name hunyuanvideo --security-opt=seccomp=unconfined --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged hunyuanvideo/hunyuanvideo:cuda_11
```

### Troubleshooting Float Point Exceptions

If encountering float point exceptions on specific GPU types:

**Option 1: Update CUBLAS**
```bash
pip install nvidia-cublas-cu12==12.4.5.8
export LD_LIBRARY_PATH=/opt/conda/lib/python3.8/site-packages/nvidia/cublas/lib/
```

**Option 2: Force CUDA 11.8 Versions**
```bash
pip uninstall -r requirements.txt
pip uninstall -y xfuser
pip install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pip install ninja
pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
pip install xfuser==0.4.0
```

Sources: [eval/HunyuanVideo/README.md:27-42]()

## Installation Verification

### XAttention Quick Test

After installation, verify XAttention functionality with this minimal test:

```python
import torch
from xattn.src.Xattention import Xattention_prefill

bsz = 1
heads = 32
seq_len = 1024
dim = 128
q = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")
k = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")
v = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")

attention_output = Xattention_prefill(query_states=q,key_states=k,value_states=v,stride=16,block_size=128,use_triton=True,chunk_size=2048)
```

This test verifies:
- CUDA device access
- `Xattention_prefill` function availability
- Triton kernel compilation
- Basic sparse attention computation

Sources: [README.md:76-90]()

### Environment Dependencies Map

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON["python=3.10"]
        PYTORCH["pytorch pytorch-cuda=12.4"]
        CUDA["cuda-toolkit cuda-cudart-dev"]
    end
    
    subgraph "XAttention Components"
        XATTN_PKG["xattn package"]
        BLOCK_SPARSE["Block-Sparse-Attention"]
        TRITON["triton kernels"]
    end
    
    subgraph "Performance Libraries"
        FLASH_ATTN["flash-attn==2.6.3"]
        FLASHINFER["flashinfer"]
        XFORMERS["xformers"]
        VLLM["vllm==0.6.3.post1"]
    end
    
    subgraph "Evaluation Tools"
        TRANSFORMERS["transformers==4.46"]
        DATASETS["datasets"]
        SEABORN["seaborn"]
        ROUGE["rouge_score"]
    end
    
    subgraph "HunyuanVideo Specific"
        XFUSER["xfuser==0.4.0"]
        HV_REQUIREMENTS["requirements.txt"]
    end
    
    PYTHON --> PYTORCH
    CUDA --> PYTORCH
    PYTORCH --> XATTN_PKG
    PYTORCH --> FLASH_ATTN
    XATTN_PKG --> BLOCK_SPARSE
    XATTN_PKG --> TRITON
    PYTORCH --> PERFORMANCE_LIBS
    PYTORCH --> EVAL_TOOLS
    PYTORCH --> XFUSER
```

**Dependency Structure for XAttention Installation**

Sources: [README.md:42-73](), [eval/HunyuanVideo/README.md:9-25]()

## Getting Started Commands

### Demo Execution

Run the XAttention demo after installation:

```bash
bash scripts/run_demo.sh
```

This executes a demonstration on the `gradientai/Llama-3-8B-Instruct-Gradient-1048k` model with support for up to 4.3 million tokens on a single A100 GPU.

### Evaluation Scripts

Test different benchmarks:

```bash
# RULER benchmark with strides S=8,16
bash scripts/run_ruler.sh

# LongBench evaluation
bash scripts/run_longbench.sh

# VLLM with τ=0.9, S=16
bash scripts/run_vllms.sh

# HunyuanVideo with τ=0.9/0.95, S=8
bash scripts/run_hunyuan.sh

# Efficiency testing
CUDA_VISIBLE_DEVICES=<device_idx> python eval/efficiecy/attention_speedup.py
```

### Key Configuration Files

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `scripts/run_demo.sh` | Basic demonstration | Model: Llama-3-8B, Context: 4.3M tokens |
| `scripts/run_ruler.sh` | RULER benchmark | Strides: S=8,16 |
| `scripts/run_vllms.sh` | VLLM evaluation | τ=0.9, S=16 |
| `scripts/run_hunyuan.sh` | HunyuanVideo testing | τ=0.9/0.95, S=8 |

Before running evaluations, update the `$MODEL_DIR` variable in the respective scripts to point to your model directory.

Sources: [README.md:92-148]()

---

# Page: Development and Configuration

# Development and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eval/HunyuanVideo/.gitignore](eval/HunyuanVideo/.gitignore)

</details>



This document provides comprehensive guidance for developers working with the X-Attention codebase, covering development environment setup, project structure, configuration management, and workflow considerations. It serves as a reference for contributors who need to understand the codebase organization and development practices.

For installation instructions and getting started with the framework, see [Installation and Setup](#5). For detailed project structure overview, see [Project Structure](#6.1).

## Development Environment Setup

The X-Attention repository requires a carefully configured development environment to support both the core XAttention framework and the integrated HunyuanVideo system. The development setup accommodates multiple evaluation frameworks and supports both CPU and GPU acceleration.

### Development Dependencies

The development environment must support several key components as evidenced by the project structure:

```mermaid
graph TD
    subgraph "Development Environment"
        Python["Python Environment"]
        CUDA["CUDA/GPU Support"]
        Triton["Triton Kernels"]
        PyTorch["PyTorch Framework"]
    end
    
    subgraph "Core Components"
        XAttn["xattn Package"]
        HunyuanVideo["HunyuanVideo System"]
        Evaluation["Evaluation Frameworks"]
    end
    
    subgraph "Build Artifacts"
        BuildDir["build/"]
        DistDir["dist/"]
        EggInfo["*.egg-info/"]
        Pycache["__pycache__/"]
    end
    
    Python --> XAttn
    CUDA --> Triton
    PyTorch --> XAttn
    Triton --> XAttn
    
    XAttn --> HunyuanVideo
    XAttn --> Evaluation
    
    XAttn --> BuildDir
    XAttn --> DistDir
    XAttn --> EggInfo
    Python --> Pycache
```

**Development Environment Components**

Sources: [.gitignore:1-205]()

### Environment Isolation

The project uses standard Python environment isolation practices. Multiple environment types are supported:

| Environment Type | Directory Pattern | Purpose |
|------------------|-------------------|---------|
| Virtual Environment | `.venv/`, `venv/`, `env/` | Standard Python virtual environments |
| Conda Environment | `ENV/`, `env.bak/`, `venv.bak/` | Anaconda/Miniconda environments |
| Package Environments | `__pypackages__/` | PEP 582 local package environments |

The development workflow excludes these environment directories from version control to maintain clean repository state.

Sources: [.gitignore:157-165](), [.gitignore:322-339]()

## Project Structure and Organization

The codebase follows a structured organization that separates core functionality, evaluation components, and build artifacts. Understanding this structure is essential for effective development.

### Core Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        Root["/"]
        GitIgnore[".gitignore"]
        
        subgraph "Core Systems"
            XAttnPkg["xattn/"]
            XAttnScripts["xattn/scripts/"]
            Models["models/"]
        end
        
        subgraph "Evaluation Systems"
            EvalDir["eval/"]
            RULER["eval/RULER/"]
            HunyuanEval["eval/HunyuanVideo/"]
            VLMEval["eval/VLMEvalKit/"]
        end
        
        subgraph "Development Artifacts"
            SlurmLog["slurm_log/"]
            SlurmScripts["slurm_scripts/"]
            Output["output/"]
            Config["config/"]
            TestCode["test_code/"]
        end
        
        subgraph "Build Artifacts"
            BuildArtifacts["build/, dist/, *.egg-info/"]
            Pycache["__pycache__/, *.pyc"]
            Logs["*.log, *.out"]
        end
    end
    
    Root --> GitIgnore
    Root --> XAttnPkg
    Root --> EvalDir
    Root --> SlurmLog
    Root --> BuildArtifacts
    
    XAttnPkg --> XAttnScripts
    EvalDir --> RULER
    EvalDir --> HunyuanEval
    EvalDir --> VLMEval
```

**Project Directory Organization**

Sources: [.gitignore:1-25](), [.gitignore:207-238]()

### Ignored Development Files

The project maintains clean version control by excluding various development and runtime artifacts:

| Category | File Patterns | Purpose |
|----------|---------------|---------|
| Python Artifacts | `__pycache__/`, `*.pyc`, `*.pyo` | Compiled Python bytecode |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | Package build outputs |
| IDE Files | `.vscode/`, `.idea/`, `.ipynb_checkpoints/` | Editor-specific configurations |
| Log Files | `*.log`, `*.out`, `*.jsonl` | Runtime and execution logs |
| Model Files | `models/`, `ckpts/**/` | Large model checkpoints |
| Evaluation Outputs | `outputs/`, `results/` | Benchmark and test results |

Sources: [.gitignore:8-25](), [.gitignore:66-78](), [eval/HunyuanVideo/.gitignore:1-3]()

## Configuration Management

The X-Attention framework employs a multi-layered configuration system to support different execution contexts and evaluation scenarios.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFiles[".env files"]
        ConfigDir["config/ directory"]
        SlurmConfigs["slurm_scripts/"]
    end
    
    subgraph "Runtime Configuration"
        XAttnConfig["XAttention Parameters"]
        HunyuanConfig["HunyuanVideo Settings"]
        EvalConfig["Evaluation Configurations"]
    end
    
    subgraph "Execution Contexts"
        LocalExec["Local Development"]
        SlurmExec["SLURM Cluster"]
        EvalExec["Evaluation Pipelines"]
    end
    
    EnvFiles --> XAttnConfig
    ConfigDir --> XAttnConfig
    ConfigDir --> HunyuanConfig
    SlurmConfigs --> EvalConfig
    
    XAttnConfig --> LocalExec
    XAttnConfig --> SlurmExec
    HunyuanConfig --> EvalExec
    EvalConfig --> SlurmExec
    EvalConfig --> EvalExec
```

**Configuration Management Flow**

Sources: [.gitignore:19-20](), [.gitignore:3](), [.gitignore:332-333]()

### Environment Configuration

The development environment supports multiple configuration approaches:

- **Environment Files**: `.env` files for local development settings
- **Configuration Directory**: `config/` directory for structured configuration files  
- **SLURM Integration**: `slurm_scripts/` directory for cluster execution configurations
- **Evaluation Configs**: Evaluation-specific configurations within `eval/` subdirectories

These configuration files are excluded from version control to prevent exposure of sensitive information and allow developer-specific customizations.

Sources: [.gitignore:19-20](), [.gitignore:157-165]()

## Development Workflow

The development workflow accommodates both local development and distributed evaluation across multiple computing environments.

### Build and Development Cycle

```mermaid
graph TD
    subgraph "Development Phase"
        CodeEdit["Code Editing"]
        LocalTest["Local Testing"]
        ConfigTest["Configuration Testing"]
    end
    
    subgraph "Build Phase"
        PythonBuild["Python Package Build"]
        ArtifactGen["Artifact Generation"]
        DependencyCheck["Dependency Validation"]
    end
    
    subgraph "Evaluation Phase"
        LocalEval["Local Evaluation"]
        SlurmEval["SLURM Evaluation"]
        ResultCollection["Result Collection"]
    end
    
    subgraph "Artifacts Management"
        BuildClean["Build Cleanup"]
        LogManagement["Log Management"]
        OutputHandling["Output Processing"]
    end
    
    CodeEdit --> LocalTest
    LocalTest --> ConfigTest
    ConfigTest --> PythonBuild
    
    PythonBuild --> ArtifactGen
    ArtifactGen --> DependencyCheck
    DependencyCheck --> LocalEval
    
    LocalEval --> SlurmEval
    SlurmEval --> ResultCollection
    ResultCollection --> BuildClean
    
    BuildClean --> LogManagement
    LogManagement --> OutputHandling
```

**Development Workflow Cycle**

Sources: [.gitignore:35-53](), [.gitignore:1-3]()

### Artifact Management

The development process generates several types of artifacts that require careful management:

1. **Build Artifacts**: Package builds, distributions, and installation files are automatically generated and excluded from version control
2. **Runtime Artifacts**: Cache files, compiled Python modules, and temporary files are created during execution
3. **Evaluation Artifacts**: Benchmark results, logs, and output files are generated during testing phases
4. **Development Artifacts**: IDE configurations, notebook checkpoints, and temporary scripts are maintained locally

Sources: [.gitignore:24-53](), [.gitignore:105-107]()

## Evaluation Integration

The development environment is designed to support comprehensive evaluation across multiple frameworks and computing environments.

### Evaluation Framework Integration

```mermaid
graph TD
    subgraph "Evaluation Frameworks"
        RULER_Eval["RULER Evaluation"]
        LongBench["LongBench Testing"]
        VLMEval["VLMEvalKit"]
        HunyuanEval["HunyuanVideo Evaluation"]
    end
    
    subgraph "Computing Resources"
        LocalCompute["Local Development"]
        SlurmCluster["SLURM Cluster"]
        GPUResources["GPU Computing"]
    end
    
    subgraph "Output Management"
        EvalOutputs["Evaluation Results"]
        LogFiles["Execution Logs"]
        Metrics["Performance Metrics"]
        Artifacts["Generated Artifacts"]
    end
    
    RULER_Eval --> LocalCompute
    RULER_Eval --> SlurmCluster
    LongBench --> SlurmCluster
    VLMEval --> GPUResources
    HunyuanEval --> GPUResources
    
    LocalCompute --> EvalOutputs
    SlurmCluster --> LogFiles
    GPUResources --> Metrics
    
    EvalOutputs --> Artifacts
    LogFiles --> Artifacts
    Metrics --> Artifacts
```

**Evaluation Framework Integration Architecture**

The development environment accommodates distributed evaluation through SLURM job scheduling and supports both CPU and GPU-based evaluations. Output management ensures proper isolation and cleanup of evaluation artifacts.

Sources: [.gitignore:1-7](), [.gitignore:365-403](), [eval/HunyuanVideo/.gitignore:2-3]()

### Development Best Practices

For effective development within this framework:

1. **Environment Isolation**: Always use virtual environments to prevent dependency conflicts
2. **Artifact Cleanup**: Regularly clean build artifacts and temporary files during development
3. **Configuration Management**: Keep sensitive configurations in excluded environment files
4. **Evaluation Staging**: Test locally before submitting to SLURM clusters
5. **Resource Management**: Monitor GPU memory usage during HunyuanVideo development

The `.gitignore` configuration ensures that temporary files, build artifacts, and sensitive configurations remain excluded from version control while supporting the complex multi-framework development workflow.

Sources: [.gitignore:157-205](), [.gitignore:27-82]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This page documents the overall structure and organization of the XAttention repository, including the major directories, components, and development workflow. It provides a comprehensive overview of how the codebase is organized to support the three main systems: XAttention Framework, HunyuanVideo integration, and evaluation infrastructure.

For specific implementation details of the XAttention algorithm, see [Core Architecture](#2.1). For evaluation procedures and benchmarks, see [Benchmark Overview](#4.1). For installation and setup instructions, see [Installation and Setup](#5).

## Repository Overview

The XAttention repository is structured as a research codebase with three primary focus areas organized into distinct directory hierarchies. The project supports both local development and distributed computing environments through SLURM integration.

```mermaid
graph TD
    subgraph "Root Directory Structure"
        ROOT["/"]
        XATTN["xattn/"]
        EVAL["eval/"]
        HUNYUAN["hyvideo/"]
        SCRIPTS["scripts/"]
        CONFIG["config/"]
        MODELS["models/"]
        OUTPUT["output/"]
    end
    
    subgraph "XAttention Core"
        XATTN_CORE["xattn/xattn.py"]
        XATTN_DEMO["xattn/demo.py"]
        XATTN_UTILS["xattn/utils/"]
        XATTN_SCRIPTS["xattn/scripts/"]
    end
    
    subgraph "Evaluation Systems"
        RULER["eval/RULER/"]
        LONGBENCH["eval/LongBench/"]
        VLLM["eval/vllm/"]
        VLMEVAL["eval/VLMEvalKit/"]
        EFFICIENCY["eval/efficiency/"]
    end
    
    subgraph "HunyuanVideo"
        HY_MODULES["hyvideo/modules/"]
        HY_TEXT["hyvideo/text_encoder/"]
        HY_ATTN["hyvideo/attn/"]
        HY_CONFIG["hyvideo/config/"]
        HY_SCRIPTS["hyvideo/scripts/"]
    end
    
    ROOT --> XATTN
    ROOT --> EVAL
    ROOT --> HUNYUAN
    ROOT --> SCRIPTS
    ROOT --> CONFIG
    ROOT --> MODELS
    ROOT --> OUTPUT
    
    XATTN --> XATTN_CORE
    XATTN --> XATTN_DEMO
    XATTN --> XATTN_UTILS
    XATTN --> XATTN_SCRIPTS
    
    EVAL --> RULER
    EVAL --> LONGBENCH
    EVAL --> VLLM
    EVAL --> VLMEVAL
    EVAL --> EFFICIENCY
    
    HUNYUAN --> HY_MODULES
    HUNYUAN --> HY_TEXT
    HUNYUAN --> HY_ATTN
    HUNYUAN --> HY_CONFIG
    HUNYUAN --> HY_SCRIPTS
```

**Sources:** [.gitignore:1-25]()

## Core Directory Structure

The repository follows a modular organization with clear separation between the three main systems. Each major component has its own directory hierarchy with dedicated scripts, configurations, and utilities.

### XAttention Framework Structure

The `xattn/` directory contains the core block sparse attention implementation and supporting utilities:

| Directory/File | Purpose | Key Components |
|----------------|---------|----------------|
| `xattn/xattn.py` | Main XAttention implementation | `Xattention_prefill`, `xattn_estimate` |
| `xattn/demo.py` | Usage demonstration script | Configuration examples, benchmarking |
| `xattn/utils/` | Utility functions and kernels | Triton kernels, PyTorch fallbacks |
| `xattn/scripts/` | Execution and evaluation scripts | Benchmark runners, configuration scripts |

### HunyuanVideo Integration Structure

The `hyvideo/` directory implements the video generation system with XAttention integration:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `hyvideo/modules/` | Core video processing modules | Transformer blocks, attention layers |
| `hyvideo/text_encoder/` | Text processing pipeline | CLIP encoder, LLM encoder, tokenizers |
| `hyvideo/attn/` | Attention mechanism implementations | Flash attention, XAttention integration |
| `hyvideo/config/` | Configuration and constants | Model parameters, training settings |
| `hyvideo/scripts/` | Video generation scripts | Inference pipelines, evaluation runners |

### Evaluation Infrastructure Structure

The `eval/` directory contains comprehensive benchmarking and testing frameworks:

| Directory | Purpose | Coverage |
|-----------|---------|----------|
| `eval/RULER/` | RULER benchmark for long-context evaluation | 8K-128K sequence lengths |
| `eval/LongBench/` | Comprehensive language model testing | Multiple task categories |
| `eval/vllm/` | VLLM inference optimization testing | τ=0.9, S=16 configurations |
| `eval/VLMEvalKit/` | Vision-language model evaluation | Video generation quality assessment |
| `eval/efficiency/` | Performance and speedup measurements | 8K-256K token range testing |

**Sources:** [.gitignore:5-25]()

## Development and Execution Workflow

The project supports both local development and distributed computing through a structured workflow that accommodates different execution environments.

```mermaid
graph LR
    subgraph "Development Environment"
        LOCAL_DEV["Local Development"]
        CONFIG_FILES["config/"]
        SCRIPTS_DIR["scripts/"]
    end
    
    subgraph "Execution Infrastructure"
        SLURM_SCRIPTS["slurm_scripts/"]
        SLURM_LOGS["slurm_log/"]
        OUTPUT_DIR["output/"]
        MODELS_DIR["models/"]
    end
    
    subgraph "Evaluation Pipeline"
        RULER_SCRIPTS["eval/RULER/scripts/"]
        BENCHMARK_ROOT["eval/RULER/scripts/benchmark_root"]
        SYNTHETIC_DATA["eval/RULER/scripts/data/synthetic/json/"]
        EVAL_OUTPUTS["eval/VLMEvalKit/outputs/"]
    end
    
    subgraph "Generated Artifacts"
        LOG_FILES["*.log"]
        JSON_OUTPUTS["*.jsonl"]
        RESULT_FILES["*.out"]
        EGG_INFO["*.egg-info/"]
    end
    
    LOCAL_DEV --> CONFIG_FILES
    LOCAL_DEV --> SCRIPTS_DIR
    
    CONFIG_FILES --> SLURM_SCRIPTS
    SCRIPTS_DIR --> SLURM_SCRIPTS
    
    SLURM_SCRIPTS --> SLURM_LOGS
    SLURM_SCRIPTS --> OUTPUT_DIR
    SLURM_SCRIPTS --> MODELS_DIR
    
    SLURM_SCRIPTS --> RULER_SCRIPTS
    RULER_SCRIPTS --> BENCHMARK_ROOT
    RULER_SCRIPTS --> SYNTHETIC_DATA
    RULER_SCRIPTS --> EVAL_OUTPUTS
    
    EVAL_OUTPUTS --> LOG_FILES
    EVAL_OUTPUTS --> JSON_OUTPUTS
    EVAL_OUTPUTS --> RESULT_FILES
    OUTPUT_DIR --> EGG_INFO
```

**Sources:** [.gitignore:1-25](), [.gitignore:205-403]()

## Configuration and Data Management

The repository uses a layered configuration system that supports different execution contexts and evaluation scenarios. Configuration files are organized to support both local development and cluster deployment.

### Configuration Hierarchy

| Configuration Type | Location | Purpose |
|-------------------|----------|---------|
| Global Settings | `config/` | Project-wide parameters and defaults |
| XAttention Parameters | `xattn/scripts/` | Sparse attention configuration (τ, S values) |
| HunyuanVideo Settings | `hyvideo/config/` | Video generation and model parameters |
| Evaluation Configs | `eval/*/scripts/` | Benchmark-specific settings and data paths |

### Data Flow and Artifacts

The project generates several types of artifacts during execution:

- **Model Artifacts**: Stored in `models/` directory (excluded from version control)
- **Evaluation Results**: JSON/JSONL files containing benchmark results
- **Execution Logs**: Comprehensive logging in `*.log` files and `slurm_log/`
- **Temporary Outputs**: Generated in `output/` directory during processing

### Ignored Files and Directories

The `.gitignore` configuration excludes several categories of files to maintain repository cleanliness:

```mermaid
graph TD
    subgraph "Execution Artifacts"
        SLURM_LOG["slurm_log/"]
        OUTPUT["output/*"]
        LOGS["*.log"]
        OUT_FILES["*.out"]
        JSON_DATA["*.jsonl"]
    end
    
    subgraph "Build and Cache"
        PYCACHE["__pycache__/"]
        EGG_INFO["*.egg-info/"]
        BUILD["build/"]
        DIST["dist/"]
        CACHE[".cache"]
    end
    
    subgraph "Development Environment"
        VENV[".venv/"]
        ENV["env/"]
        IPYNB[".ipynb_checkpoints/"]
        VSCODE[".vscode/"]
        IDE_FILES[".idea/"]
    end
    
    subgraph "Large Data"
        MODELS["models/"]
        EVAL_DATA["eval/RULER/scripts/data/synthetic/json/*json"]
        BENCHMARK_ROOT["eval/RULER/scripts/benchmark_root"]
        VLM_OUTPUTS["eval/VLMEvalKit/outputs/*"]
    end
```

**Sources:** [.gitignore:1-403]()

## Integration Points

The three major systems integrate through shared utilities and common interfaces. Key integration patterns include:

### Cross-System Dependencies

- **XAttention Core**: Provides `Xattention_prefill` function used across evaluation frameworks
- **Configuration Sharing**: Common parameter formats for τ (threshold) and S (sparse block size)
- **Evaluation Integration**: All systems use consistent benchmarking interfaces
- **Utility Sharing**: Common kernels and mathematical operations across modules

### Development Workflow Integration

- **Script Organization**: Centralized execution scripts in each module's `scripts/` directory
- **Configuration Management**: Hierarchical configuration system supporting local and cluster deployment
- **Artifact Management**: Consistent output and logging patterns across all components
- **Environment Management**: Shared dependency management and virtual environment setup

This structure supports efficient development, testing, and deployment of the XAttention framework across multiple research applications while maintaining clear separation of concerns between the core algorithm, its applications, and evaluation infrastructure.

**Sources:** [.gitignore:1-403]()

---

# Page: Licensing and Legal

# Licensing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/LICENSE.txt](eval/HunyuanVideo/LICENSE.txt)
- [eval/HunyuanVideo/Notice](eval/HunyuanVideo/Notice)

</details>



This document provides comprehensive information about the licensing terms, legal obligations, and third-party dependencies for the X-Attention repository. The codebase contains multiple components with different licensing terms that users must understand and comply with when using, modifying, or distributing the software.

For information about installation and setup procedures, see [Installation and Setup](#5). For contribution guidelines and development practices, see [Community and Support](#7).

## Overview

The X-Attention repository contains a multi-component system with different licensing requirements for each major subsystem. The licensing structure is designed to accommodate both open-source research use and commercial applications while maintaining compliance with third-party dependencies.

### Licensing Architecture

```mermaid
graph TD
    subgraph "Repository Structure"
        XATTN["XAttention Framework"]
        HUNYUAN["HunyuanVideo System"]
        EVAL["Evaluation Framework"]
    end
    
    subgraph "License Types"
        CUSTOM["Tencent Hunyuan Community License"]
        APACHE["Apache License 2.0"]
        BSD3["BSD 3-Clause License"]
        BSD2["BSD 2-Clause License"]
        MIT["MIT License"]
    end
    
    subgraph "Third Party Dependencies"
        DIFFUSERS["diffusers"]
        TRANSFORMERS["transformers"]
        TORCH["torch"]
        FLASH_ATTN["flash-attn"]
        CLIP["clip-large"]
        NUMPY["numpy"]
        PANDAS["pandas"]
    end
    
    HUNYUAN --> CUSTOM
    DIFFUSERS --> APACHE
    TRANSFORMERS --> APACHE
    TORCH --> BSD3
    FLASH_ATTN --> BSD3
    CLIP --> MIT
    NUMPY --> BSD3
    PANDAS --> BSD3
    
    HUNYUAN --> DIFFUSERS
    HUNYUAN --> TRANSFORMERS
    HUNYUAN --> TORCH
    HUNYUAN --> FLASH_ATTN
    HUNYUAN --> CLIP
    
    EVAL --> NUMPY
    EVAL --> PANDAS
```

Sources: [eval/HunyuanVideo/LICENSE.txt:1-78](), [eval/HunyuanVideo/Notice:1-233]()

## HunyuanVideo Licensing

The HunyuanVideo system operates under the **Tencent Hunyuan Community License Agreement**, a custom license with specific terms and geographic restrictions.

### Key License Terms

| Aspect | Requirement |
|--------|-------------|
| **License Type** | Non-exclusive, non-transferable, royalty-free |
| **Geographic Scope** | Worldwide excluding EU, UK, and South Korea |
| **Commercial Threshold** | >100M monthly active users requires separate license |
| **Distribution** | Must include license copy and notice file |
| **Modifications** | Must mark modified files prominently |

### License Components

```mermaid
graph LR
    subgraph "Tencent Hunyuan Works"
        MATERIALS["Materials"]
        MODEL_DERIVATIVES["Model Derivatives"]
        DERIVATIVE_WORKS["Derivative Works"]
    end
    
    subgraph "License Grants"
        USE["Use Rights"]
        REPRODUCE["Reproduction Rights"]
        DISTRIBUTE["Distribution Rights"]
        MODIFY["Modification Rights"]
    end
    
    subgraph "Restrictions"
        TERRITORY["Territory Limitations"]
        COMMERCIAL["Commercial Thresholds"]
        USE_POLICY["Acceptable Use Policy"]
        AI_IMPROVEMENT["AI Model Improvement Ban"]
    end
    
    MATERIALS --> USE
    MODEL_DERIVATIVES --> REPRODUCE
    DERIVATIVE_WORKS --> DISTRIBUTE
    
    USE --> TERRITORY
    REPRODUCE --> COMMERCIAL
    DISTRIBUTE --> USE_POLICY
    MODIFY --> AI_IMPROVEMENT
```

Sources: [eval/HunyuanVideo/LICENSE.txt:20-34]()

### Geographic Restrictions

The license explicitly excludes certain territories from its scope:

- **European Union** - License does not apply
- **United Kingdom** - License does not apply  
- **South Korea** - License does not apply

Any use in these territories is unauthorized under this agreement.

Sources: [eval/HunyuanVideo/LICENSE.txt:3](), [eval/HunyuanVideo/LICENSE.txt:17]()

### Commercial Use Limitations

Users with monthly active user counts exceeding 100 million must obtain a separate commercial license from Tencent. This threshold is evaluated based on the preceding calendar month from the version release date.

Sources: [eval/HunyuanVideo/LICENSE.txt:29-30]()

## Third-Party Dependencies

The codebase incorporates numerous third-party components under various open-source licenses. Each component maintains its original licensing terms.

### Apache License 2.0 Components

| Component | Copyright Holder | Modifications |
|-----------|------------------|---------------|
| `diffusers` | Original authors | Modified by Tencent |
| `transformers` | Original authors | Not modified |
| `safetensors` | Original authors | Not modified |
| `flux` | Original authors | Not modified |

Sources: [eval/HunyuanVideo/Notice:15-31]()

### BSD Licensed Components

```mermaid
graph TD
    subgraph "BSD 3-Clause Components"
        TORCHVISION["torchvision<br/>Soumith Chintala 2016"]
        FLASH_ATTN_BSD["flash-attn<br/>Authors file contributors"]
        TORCH_BSD["torch<br/>Multiple copyright holders"]
        PANDAS_BSD["pandas<br/>Multiple copyright holders"]
        NUMPY_BSD["numpy<br/>NumPy Developers"]
    end
    
    subgraph "BSD 2-Clause Components"  
        IMAGEIO["imageio<br/>imageio developers"]
    end
    
    subgraph "License Requirements"
        COPYRIGHT_NOTICE["Retain copyright notice"]
        LICENSE_COPY["Include license copy"]
        DISCLAIMER["Include disclaimer"]
        NO_ENDORSEMENT["No endorsement rights"]
    end
    
    TORCHVISION --> COPYRIGHT_NOTICE
    FLASH_ATTN_BSD --> LICENSE_COPY
    TORCH_BSD --> DISCLAIMER
    IMAGEIO --> NO_ENDORSEMENT
```

Sources: [eval/HunyuanVideo/Notice:112-183](), [eval/HunyuanVideo/Notice:93-109]()

### MIT Licensed Components

| Component | Copyright | Usage Context |
|-----------|-----------|---------------|
| `einops` | Alex Rogozhnikov 2018 | Tensor operations |
| `loguru` | 2017 contributors | Logging functionality |
| `tqdm` | noamraph 2013 | Progress bars |
| `clip-large` | OpenAI 2021 | Vision-language model |

Sources: [eval/HunyuanVideo/Notice:185-224]()

## Compliance Requirements

### Distribution Requirements

When distributing any portion of the codebase, users must:

1. **Include License Copies** - Provide copies of all applicable licenses
2. **Mark Modifications** - Prominently indicate any changes made to files
3. **Include Notice File** - Distribute the required notice file with attribution
4. **Territory Compliance** - Ensure distribution occurs only in permitted territories

### Attribution Requirements

```mermaid
graph LR
    subgraph "Required Notices"
        TENCENT_NOTICE["Tencent Hunyuan Notice"]
        THIRD_PARTY_NOTICES["Third-Party Notices"]
        MODIFICATION_NOTICES["Modification Notices"]
    end
    
    subgraph "Distribution Contexts"
        SOURCE_DIST["Source Distribution"]
        BINARY_DIST["Binary Distribution"]
        HOSTED_SERVICE["Hosted Service"]
        DERIVATIVE_WORKS_DIST["Derivative Works"]
    end
    
    TENCENT_NOTICE --> SOURCE_DIST
    THIRD_PARTY_NOTICES --> BINARY_DIST
    MODIFICATION_NOTICES --> DERIVATIVE_WORKS_DIST
    
    SOURCE_DIST --> HOSTED_SERVICE
    BINARY_DIST --> HOSTED_SERVICE
```

Sources: [eval/HunyuanVideo/LICENSE.txt:23-27](), [eval/HunyuanVideo/Notice:1-11]()

### Acceptable Use Policy

The HunyuanVideo component includes an Acceptable Use Policy with specific prohibitions:

- **Geographic Restrictions** - No use outside permitted territory
- **Safety Violations** - No harmful or dangerous applications
- **Misinformation** - No generation of false information for harmful purposes
- **Military Applications** - Military use is prohibited
- **Professional Practice** - No unauthorized professional service provision

Sources: [eval/HunyuanVideo/LICENSE.txt:51-78]()

## Legal Considerations

### Intellectual Property

- **Tencent Ownership** - Tencent retains ownership of original HunyuanVideo works
- **User Derivatives** - Users own modifications and derivative works they create
- **Patent Grants** - Standard patent licensing provisions apply
- **Trademark Restrictions** - Limited trademark usage rights

### Liability and Warranties

The software is provided "AS IS" without warranties. Users assume all risks associated with usage, and Tencent disclaims liability for damages arising from use of the software.

### Termination Conditions

Licenses terminate automatically upon:
- Breach of license terms
- Patent litigation against Tencent
- Violation of acceptable use policy

Sources: [eval/HunyuanVideo/LICENSE.txt:35-49]()

## Compliance Recommendations

### For Developers

1. **Review All Licenses** - Understand terms for each component used
2. **Maintain Attribution** - Preserve all copyright and license notices
3. **Document Modifications** - Clearly mark any changes made
4. **Geographic Compliance** - Verify permitted usage territories
5. **Commercial Assessment** - Evaluate user thresholds for commercial licensing

### For Organizations

1. **Legal Review** - Have legal counsel review licensing terms
2. **Compliance Monitoring** - Track usage metrics and geographic distribution
3. **License Management** - Maintain records of all third-party components
4. **Distribution Controls** - Implement processes for compliant distribution

Sources: [eval/HunyuanVideo/LICENSE.txt:1-78](), [eval/HunyuanVideo/Notice:1-233]()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/assets/WECHAT.md](eval/HunyuanVideo/assets/WECHAT.md)

</details>



This document provides information about community resources, support channels, and contribution guidelines for the X-Attention framework and HunyuanVideo system. This covers how to get help, report issues, contribute to the project, and participate in the development community.

For installation and setup instructions, see [Installation and Setup](#5). For development environment configuration, see [Development and Configuration](#6).

## Support Channels

The X-Attention project provides several channels for obtaining support and engaging with the community.

### GitHub Issues and Discussions

The primary support channel is through the GitHub repository's issue tracking system. Users can report bugs, request features, and seek technical assistance through GitHub Issues.

```mermaid
graph TD
    USER["User Need"]
    BUG_REPORT["Bug Report"]
    FEATURE_REQUEST["Feature Request"]
    QUESTION["Technical Question"]
    
    GITHUB_ISSUES["GitHub Issues"]
    GITHUB_DISCUSSIONS["GitHub Discussions"]
    
    MAINTAINERS["Project Maintainers"]
    COMMUNITY["Community Contributors"]
    
    USER --> BUG_REPORT
    USER --> FEATURE_REQUEST
    USER --> QUESTION
    
    BUG_REPORT --> GITHUB_ISSUES
    FEATURE_REQUEST --> GITHUB_ISSUES
    QUESTION --> GITHUB_DISCUSSIONS
    
    GITHUB_ISSUES --> MAINTAINERS
    GITHUB_DISCUSSIONS --> COMMUNITY
    GITHUB_DISCUSSIONS --> MAINTAINERS
    
    MAINTAINERS --> USER
    COMMUNITY --> USER
```

**Support Workflow for X-Attention Framework**

Sources: Repository structure and standard GitHub practices

### Issue Categories

| Issue Type | Description | Target Audience |
|------------|-------------|-----------------|
| Bug Reports | Problems with `Xattention_prefill`, `xattn_estimate`, or kernel functions | Users experiencing runtime errors |
| Performance Issues | Inefficiencies in `block_sparse_attn_func` or Triton kernels | Performance-sensitive applications |
| Integration Problems | Issues with HunyuanVideo attention mechanisms | Video generation pipeline users |
| Documentation | Clarifications needed for API reference or usage examples | New users and integrators |

## Community Resources

### HunyuanVideo Discussion Group

The HunyuanVideo system has a dedicated WeChat discussion group for Chinese-speaking users.

[eval/HunyuanVideo/assets/WECHAT.md:1-8]()

This group focuses on:
- HunyuanVideo usage and troubleshooting
- Video generation pipeline discussions
- XAttention integration in video processing contexts

### Research Community

The project serves both academic researchers and industry practitioners working on:
- Long-context attention mechanisms
- Sparse attention algorithms
- Video generation with transformer models
- Efficient inference optimization

## Contributing Guidelines

### Code Contributions

Contributors should follow the established codebase structure when submitting changes.

```mermaid
graph LR
    CONTRIBUTOR["Contributor"]
    
    subgraph "Contribution Areas"
        XATTN_CORE["xattention/ Core Functions"]
        HUNYUAN_MODULES["hunyuan_video/ Modules"]
        EVAL_SCRIPTS["eval/ Benchmarks"]
        KERNELS["xattention/kernels/"]
    end
    
    subgraph "Development Process"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        IMPLEMENT["Implement Changes"]
        TEST["Run Tests"]
        PR["Submit Pull Request"]
    end
    
    CONTRIBUTOR --> FORK
    FORK --> BRANCH
    BRANCH --> IMPLEMENT
    
    IMPLEMENT --> XATTN_CORE
    IMPLEMENT --> HUNYUAN_MODULES
    IMPLEMENT --> EVAL_SCRIPTS
    IMPLEMENT --> KERNELS
    
    IMPLEMENT --> TEST
    TEST --> PR
```

**Contribution Workflow for X-Attention Codebase**

Sources: Repository structure analysis

### Testing Requirements

All contributions should maintain compatibility with existing evaluation frameworks:

| Component | Test Requirements |
|-----------|------------------|
| `xattention/` functions | Must pass `eval/run_demo.sh` validation |
| Kernel modifications | Verify Triton and PyTorch fallback compatibility |
| HunyuanVideo changes | Run `eval/HunyuanVideo/` evaluation scripts |
| Performance changes | Execute `eval/attention_speedup.py` benchmarks |

### Code Style and Standards

- Follow existing patterns in `xattention/xattn.py` for core functions
- Maintain consistency with HunyuanVideo module structure in `hunyuan_video/`
- Document new functions with appropriate docstrings
- Include type hints where applicable

## Issue Reporting

### Bug Report Template

When reporting bugs, include the following information:

1. **Environment Details**
   - Python version
   - PyTorch version
   - CUDA version (for GPU issues)
   - Triton version (for kernel issues)

2. **Reproduction Steps**
   - Minimal code example
   - Input data characteristics (sequence length, batch size)
   - Configuration parameters used

3. **Expected vs Actual Behavior**
   - Expected output from `Xattention_prefill`
   - Actual error messages or incorrect results

4. **Context Information**
   - Whether using standalone XAttention or HunyuanVideo integration
   - Specific attention configuration (τ values, S parameters)

### Performance Issues

For performance-related reports, include:
- Benchmark comparison with baseline attention mechanisms
- Memory usage profiles
- Timing measurements for different sequence lengths
- Hardware specifications

Sources: [eval/HunyuanVideo/assets/WECHAT.md:1-8]()

## Development Community

### Maintainer Response

The project maintainers monitor GitHub Issues and aim to provide timely responses to:
- Critical bugs affecting core functionality
- Security issues
- Documentation clarifications
- Feature requests aligned with project goals

### Community Contributions

The development community welcomes contributions in several areas:

| Area | Contribution Type | Skills Required |
|------|------------------|-----------------|
| Core Algorithm | `xattn_estimate` improvements | Attention mechanism expertise |
| Kernel Optimization | Triton kernel enhancements | GPU programming, CUDA |
| Integration | New model support | Transformer architecture knowledge |
| Evaluation | Additional benchmarks | ML evaluation methodology |
| Documentation | Usage examples | Technical writing |

### Research Collaboration

Researchers using X-Attention in academic work are encouraged to:
- Share evaluation results and comparisons
- Propose algorithmic improvements
- Contribute new benchmark datasets
- Collaborate on publications

The project aims to maintain compatibility with ongoing research while providing stable interfaces for production use.

---

# Page: Reference Materials

# Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/assets/hunyuanvideo.pdf](eval/HunyuanVideo/assets/hunyuanvideo.pdf)

</details>



This page provides comprehensive reference materials for understanding the theoretical foundations, implementation details, and evaluation methodologies used in the XAttention framework and HunyuanVideo system. The materials are organized by topic to help developers and researchers navigate the extensive literature and resources relevant to this codebase.

For practical usage examples and API documentation, see [Demo and Usage Examples](#2.2) and [API Reference](#2.3). For installation and setup information, see [Installation and Setup](#5).

## Core Research Papers

### Attention Mechanisms and Transformers

The XAttention framework builds upon fundamental research in attention mechanisms and transformer architectures. Key foundational papers include:

**Transformer Architecture:**
- "Attention Is All You Need" (Vaswani et al., 2017) - Introduces the original transformer architecture
- "RoFormer: Enhanced Transformer with Rotary Position Embedding" (Su et al., 2021) - Rotary position embeddings used in modern LLMs

**Sparse Attention Methods:**
- "Generating Long Sequences with Sparse Transformers" (Child et al., 2019) - Early work on sparse attention patterns
- "Longformer: The Long-Document Transformer" (Beltagy et al., 2020) - Sliding window attention mechanisms
- "BigBird: Transformers for Longer Sequences" (Zaheer et al., 2020) - Random + global + local attention patterns

### Block Sparse Attention

The core XAttention algorithm implements block sparse attention with antidiagonal scoring:

```mermaid
graph TD
    subgraph "Research_Foundation"
        TransformerPaper["Attention Is All You Need<br/>(Vaswani et al.)"]
        SparsePaper["Sparse Transformers<br/>(Child et al.)"]
        LongformerPaper["Longformer<br/>(Beltagy et al.)"]
    end
    
    subgraph "XAttention_Implementation"
        XattnPrefill["Xattention_prefill"]
        XattnEstimate["xattn_estimate"]
        BlockSelect["find_blocks_chunked"]
        SparseAttn["block_sparse_attn_func"]
    end
    
    subgraph "Code_Entities"
        TritonKernels["triton kernels"]
        PytorchFallback["pytorch fallback"]
        CausalMask["create_causal_mask"]
    end
    
    TransformerPaper --> XattnPrefill
    SparsePaper --> XattnEstimate
    LongformerPaper --> BlockSelect
    
    XattnPrefill --> TritonKernels
    XattnEstimate --> SparseAttn
    BlockSelect --> CausalMask
    
    XattnPrefill --> PytorchFallback
```

Sources: System architecture diagrams, XAttention core implementation patterns

### Memory-Efficient Attention

**Flash Attention Series:**
- "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness" (Dao et al., 2022)
- "FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning" (Dao, 2023)

**Memory Optimization:**
- "Self-attention Does Not Need O(n²) Memory" (Rabe & Staats, 2021)
- "Memory-Efficient Attention" (Yang et al., 2021)

## Video Generation and Diffusion Models

### Diffusion Model Foundations

The HunyuanVideo system integrates XAttention into a video diffusion pipeline:

**Core Diffusion Papers:**
- "Denoising Diffusion Probabilistic Models" (Ho et al., 2020)
- "Improved Denoising Diffusion Probabilistic Models" (Nichol & Dhariwal, 2021)
- "Classifier-Free Diffusion Guidance" (Ho & Salimans, 2022)

**Video Generation:**
- "Video Diffusion Models" (Ho et al., 2022)
- "Imagen Video: High Definition Video Generation with Diffusion Models" (Ho et al., 2022)
- "Make-A-Video: Text-to-Video Generation without Text-Video Data" (Singer et al., 2022)

### Text-to-Video Architecture

```mermaid
graph LR
    subgraph "Research_Papers"
        CLIPPaper["Learning Transferable Visual Models<br/>(Radford et al.)"]
        DiffusionPaper["Video Diffusion Models<br/>(Ho et al.)"]
        VAEPaper["Auto-Encoding Variational Bayes<br/>(Kingma & Welling)"]
    end
    
    subgraph "HunyuanVideo_Components"
        CLIPEncoder["CLIP_text_encoder"]
        LLMEncoder["LLM_text_encoder"]
        DiffusionPipeline["diffusion_pipeline"]
        VAE3D["3d_vae"]
        TransformerModel["transformer_model"]
    end
    
    subgraph "Attention_Integration"
        FlashAttn["flash_attention"]
        XAttnIntegration["xattention_integration"]
        VanillaAttn["vanilla_attention"]
    end
    
    CLIPPaper --> CLIPEncoder
    CLIPPaper --> LLMEncoder
    DiffusionPaper --> DiffusionPipeline
    VAEPaper --> VAE3D
    DiffusionPaper --> TransformerModel
    
    TransformerModel --> FlashAttn
    TransformerModel --> XAttnIntegration
    TransformerModel --> VanillaAttn
```

Sources: HunyuanVideo system architecture, text processing pipeline components

## Implementation References

### GPU Computing Frameworks

**Triton:**
- Triton Language Documentation - GPU kernel programming framework used for XAttention acceleration
- "Triton: An Intermediate Language and Compiler for Tiled Neural Network Computations" (Tillet et al., 2019)

**CUDA and GPU Programming:**
- CUDA Programming Guide - Fundamental GPU computing concepts
- "Programming Massively Parallel Processors" (Kirk & Hwu) - GPU programming patterns

### Deep Learning Frameworks

**PyTorch:**
- PyTorch Documentation - Primary framework for implementation
- "PyTorch: An Imperative Style, High-Performance Deep Learning Library" (Paszke et al., 2019)

**Hugging Face Ecosystem:**
- Transformers Library Documentation - Model implementations and interfaces
- Tokenizers Library - Text processing utilities

## Evaluation Benchmarks and Datasets

### Long-Context Evaluation

The evaluation framework tests XAttention across multiple benchmark suites:

| Benchmark | Purpose | Key Metrics | XAttention Config |
|-----------|---------|-------------|-------------------|
| RULER | Long-context evaluation | Accuracy across sequence lengths | S=8, S=16 |
| LongBench | Comprehensive LLM testing | Task-specific performance | Standard settings |
| VLLM | Inference optimization | Throughput, latency | τ=0.9, S=16 |
| HunyuanVideo | Video generation quality | VBench scores | τ=0.9/0.95, S=8 |

**RULER Benchmark:**
- "RULER: What's the Real Context Size of Your Long-Context Language Models?" - Comprehensive long-context evaluation

**LongBench:**
- "LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding" - Multi-domain evaluation suite

### Video Quality Assessment

**VBench:**
- "VBench: Comprehensive Benchmark Suite for Video Generative Models" - Video quality evaluation framework

## Development Tools and Utilities

### Performance Profiling

**Memory and Compute Analysis:**
- NVIDIA Nsight Systems - GPU profiling and analysis
- PyTorch Profiler - Framework-level performance analysis
- Memory profiling tools for attention mechanism optimization

### Code Quality and Testing

**Testing Frameworks:**
- pytest - Python testing framework used in evaluation scripts
- Gradio - UI framework for demo interfaces

### Efficiency Measurement

```mermaid
graph TD
    subgraph "Evaluation_Scripts"
        RunRuler["run_ruler.sh"]
        RunLongbench["run_longbench.sh"] 
        RunVLLM["run_vllms.sh"]
        RunHunyuan["run_hunyuan.sh"]
        AttentionSpeedup["attention_speedup.py"]
    end
    
    subgraph "Measurement_Tools"
        TokenRange["8k-256k tokens"]
        ConfigParams["τ, S parameters"]
        SpeedupMetrics["speedup measurements"]
        MemoryMetrics["memory usage"]
    end
    
    subgraph "Output_Analysis"
        PerformanceData["performance data"]
        QualityMetrics["quality metrics"]
        EfficiencyReports["efficiency reports"]
    end
    
    RunRuler --> TokenRange
    RunVLLM --> ConfigParams
    AttentionSpeedup --> SpeedupMetrics
    AttentionSpeedup --> MemoryMetrics
    
    TokenRange --> PerformanceData
    ConfigParams --> QualityMetrics
    SpeedupMetrics --> EfficiencyReports
    MemoryMetrics --> EfficiencyReports
```

Sources: Evaluation script organization, efficiency testing methodology

## Related Projects and Implementations

### Open Source Attention Implementations

**FlashAttention:**
- FlashAttention GitHub repository - Reference implementation for memory-efficient attention
- Integration patterns and optimization techniques

**xFormers:**
- xFormers library - Facebook's attention optimization toolkit
- Memory-efficient attention variants and CUDA kernels

### Video Generation Projects

**Open Source Video Models:**
- Stable Video Diffusion - Stability AI's video generation model
- AnimateDiff - Animation generation using diffusion models
- Text2Video-Zero - Zero-shot text-to-video generation

### Benchmarking Infrastructure

**Language Model Evaluation:**
- lm-evaluation-harness - Comprehensive LLM evaluation framework
- OpenCompass - Multi-modal model evaluation platform

**Video Evaluation:**
- VBench framework - Video generation quality assessment
- FVD (Fréchet Video Distance) implementations

Sources: Related project ecosystem, evaluation infrastructure components

## Community Resources

### Academic Venues

**Key Conferences:**
- ICLR (International Conference on Learning Representations)
- NeurIPS (Conference on Neural Information Processing Systems)  
- ICML (International Conference on Machine Learning)
- ICCV/CVPR (Computer Vision conferences)

**Journals:**
- Journal of Machine Learning Research (JMLR)
- Transactions on Pattern Analysis and Machine Intelligence (TPAMI)

### Online Communities

**Research Communities:**
- Papers With Code - Implementation tracking and benchmarks
- Hugging Face Hub - Model sharing and collaboration
- Reddit r/MachineLearning - Community discussions

**Developer Resources:**
- GitHub Discussions - Project-specific community
- Discord/Slack channels for real-time collaboration
- Stack Overflow - Technical problem solving

Sources: Academic publication patterns, community engagement platforms