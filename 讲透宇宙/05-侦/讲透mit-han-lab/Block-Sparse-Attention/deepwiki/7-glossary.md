<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 7 Glossary · fetched 2026-11-24 -->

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