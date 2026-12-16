<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [tests/test_sparsity24.py](tests/test_sparsity24.py)
- [version.txt](version.txt)
- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/csrc/sparse24/sparse24.cpp](xformers/csrc/sparse24/sparse24.cpp)
- [xformers/csrc/sparse24/sparse24_metadata.h](xformers/csrc/sparse24/sparse24_metadata.h)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/sp24.py](xformers/ops/sp24.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



This glossary provides definitions and technical context for terms, abbreviations, and domain-specific concepts used throughout the xFormers codebase. It is intended to bridge the gap between high-level Transformer concepts and their specific implementations in xFormers.

## Core Concepts & Abbreviations

### fMHA (Fused Multi-Head Attention)
The flagship feature of xFormers, referring to a collection of kernels that compute the attention mechanism (Query-Key-Value interaction) without materializing the full $N \times N$ attention matrix in memory. 
*   **Implementation**: Dispatched via `memory_efficient_attention` [xformers/ops/fmha/__init__.py:38-38]().
*   **Mechanism**: Uses tiling and online softmax (recomputation) to reduce memory complexity from $O(N^2)$ to $O(N)$.

### BMHK / BMK
Internal tensor dimension notation used for dispatching and validation.
*   **BMHK**: Batch (B), Query Sequence Length (M), Number of Heads (H), Head Dimension (K).
*   **BMK**: A collapsed representation where $M$ and $H$ are sometimes merged or treated as a single sequence dimension for certain backends.
*   **Utility**: Functions like `bmk2bmhk` are used to reshape tensors between these formats for specific kernel requirements [xformers/ops/fmha/common.py:13-13]().

### GQA (Grouped Query Attention)
A variant of attention where multiple query heads share a single Key/Value head. xFormers backends like CUTLASS and Flash Attention support GQA by handling broadcasted KV heads internally [tests/test_mem_eff_attention.py:172-173]().

### LSE (Log-Sum-Exp)
The log-sum-exp of the attention scores, used during the forward pass to normalize the softmax and required during the backward pass for gradient computation.
*   **Code Pointer**: `VARLEN_LSE_PACKED` indicates if the backend stores LSE in a specific format for variable-length sequences [tests/test_mem_eff_attention.py:134-134]().

### Split-K
An optimization strategy for attention where the "K" dimension (sequence length of Keys/Values) is split across multiple thread blocks to increase parallelism. This is particularly effective when the query sequence length is small but the key sequence length is very large.
*   **Backends**: Implemented in Triton (`triton_splitk`) and Composable Kernel (`MemoryEfficientAttentionSplitKCkOp`) [xformers/ops/fmha/__init__.py:48-69]().

---

## Backend Frameworks

| Term | Description | Code Reference |
| :--- | :--- | :--- |
| **CUTLASS** | NVIDIA's library for high-performance GEMM and attention. xFormers uses it for various GPU architectures, including Blackwell. | [xformers/ops/fmha/cutlass.py:1-1]() |
| **CK** | Composable Kernel. AMD's library for performance-critical kernels on ROCm. | [xformers/ops/fmha/ck.py:6-6]() |
| **Triton** | A language and compiler for custom DNN kernels. Used in xFormers for the Split-K attention implementation. | [xformers/ops/fmha/triton_splitk.py:1-1]() |

---

## Distributed & Parallelism

### seqpar (Sequence Parallelism)
Distributes the sequence dimension across multiple GPUs. xFormers provides fused operations to overlap the communication (All-Gather/Reduce-Scatter) with the computation (Linear layers).
*   **Key Ops**: `fused_allgather_and_linear` and `fused_linear_and_reducescatter` [xformers/ops/sequence_parallel_fused_ops.py:100-100]().

### modpar (Model Parallelism)
Splits model weights across GPUs (Column or Row parallel).
*   **Layers**: `ColumnParallelLinear` and `RowParallelLinear` [xformers/ops/modpar_layers.py:29-29]().

### symm_mem (Symmetric Memory)
A PyTorch abstraction for low-latency communication over NVLink. xFormers uses it to manage IPC (Inter-Process Communication) buffers for fused sequence parallel operations [xformers/ops/sequence_parallel_fused_ops.py:12-12]().

---

## Specialized Terminology

### SP24 (2:4 Structured Sparsity)
NVIDIA Ampere and later architectures support 2:4 sparsity, where 2 out of every 4 elements in a weight matrix are zero.
*   **Entity**: `Sparse24Tensor` manages the metadata and packed values [xformers/ops/sp24.py:43-43]().
*   **Algorithm**: `sparsify24` converts dense tensors to the 2:4 format using algorithms like `largest_abs_values_greedy` [tests/test_sparsity24.py:109-109]().

### SwiGLU
An activation function (Swish-Gated Linear Unit) commonly used in LLMs (e.g., Llama). xFormers provides a fused implementation [xformers/ops/swiglu_op.py:44-44]().

### RoPE (Rotary Positional Embeddings)
A method of injecting positional information into the attention mechanism. xFormers includes a `rope_padded` implementation that handles sequences with varying lengths efficiently [xformers/ops/rope_padded.py:33-33]().

---

## Data Flow & Architecture Diagrams

### fMHA Operator Dispatch Flow
This diagram illustrates how a call to `memory_efficient_attention` is routed through the dispatch system to a specific hardware backend.

```mermaid
graph TD
    UserCall["memory_efficient_attention()"] --> Dispatch["dispatch._dispatch_fw()"]
    Dispatch --> PriorityList["_dispatch_fw_priority_list"]
    
    subgraph Backends ["Backend Selection"]
        FA3["flash3.FwOp (H100+)"]
        FA2["flash.FwOp (Ampere/Lovelace)"]
        CUTLASS["cutlass.FwOp (General CUDA)"]
        CK["ck.FwOp (ROCm)"]
    end

    PriorityList -->|Check hardware/Inputs| FA3
    PriorityList -->|Fallback| FA2
    PriorityList -->|Fallback| CUTLASS
    PriorityList -->|If AMD| CK

    FA3 --> Kernel["CUDA/HIP Kernel"]
    FA2 --> Kernel
    CUTLASS --> Kernel
    CK --> Kernel
```
*Sources: [xformers/ops/fmha/dispatch.py:54-54](), [xformers/ops/fmha/__init__.py:34-35](), [tests/test_mem_eff_attention.py:126-139]()*

### Sequence Parallelism Fused Communication
This diagram shows the interaction between communication and computation in the `_FusedSequenceParallel` class.

```mermaid
graph LR
    subgraph GPU_Rank_0 ["GPU Rank 0"]
        Buf0["symm_mem.get_buffer()"]
        Matmul0["my_matmul()"]
    end

    subgraph GPU_Rank_1 ["GPU Rank 1"]
        Buf1["symm_mem.get_buffer()"]
        Matmul1["my_matmul()"]
    end

    Buf0 -- "IPC / NVLink" --> Buf1
    Matmul0 -.->|Overlap| Comm0["fused_allgather_and_linear"]
    Comm0 -->|Signal| Sync["symm_mem.put_signal()"]
    Sync -->|Wait| Wait["symm_mem.wait_signal()"]
```
*Sources: [xformers/ops/sequence_parallel_fused_ops.py:26-66](), [xformers/ops/sequence_parallel_fused_ops.py:120-146]()*

### 2:4 Sparsity Metadata Structure
The relationship between a dense tensor and its sparse representation in the `sp24` module.

```mermaid
graph TD
    Dense["Dense Tensor (4 elements)"] --> Sparsify["sparsify24()"]
    Sparsify --> S24["Sparse24Tensor"]
    
    subgraph SparseRepresentation ["Sparse24Tensor Internal"]
        Packed["packed: float16 (2 non-zero values)"]
        Meta["meta: uint16 (indices)"]
        ThreadMask["threads_masks: bitmask"]
    end
    
    S24 --> Packed
    S24 --> Meta
    S24 --> ThreadMask
```
*Sources: [xformers/ops/sp24.py:123-137](), [xformers/ops/sp24.py:188-200](), [tests/test_sparsity24.py:214-221]()*