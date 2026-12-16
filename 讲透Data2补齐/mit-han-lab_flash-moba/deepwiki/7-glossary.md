<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba/src/flash.h](csrc/flash_moba/src/flash.h)
- [csrc/flash_moba/src/flash_moba_static_switch.h](csrc/flash_moba/src/flash_moba_static_switch.h)
- [csrc/flash_moba/src/generate_kernels.py](csrc/flash_moba/src/generate_kernels.py)
- [csrc/flash_moba/src/index_gather_scatter.h](csrc/flash_moba/src/index_gather_scatter.h)
- [csrc/flash_moba/src/kernel_traits.h](csrc/flash_moba/src/kernel_traits.h)
- [csrc/flash_topk/src/flash_topk.h](csrc/flash_topk/src/flash_topk.h)

</details>



This page provides definitions for technical terms, architectural concepts, and domain-specific abbreviations used throughout the FlashMoBA codebase.

## Core Concepts

### Mixture-of-Blocks Attention (MoBA)
MoBA is a sparse attention mechanism that reduces the quadratic complexity of standard attention by partitioning the sequence into blocks and selecting only a subset of key blocks to attend to for each query block. In this implementation, the attention pattern is determined by selecting the Top-K key blocks based on the similarity between query vectors and mean-pooled key block representatives.
*   **Implementation Entry Point**: `flash_moba_varlen_func` in [flash_moba/flash_moba_interface.py:42-76]().

### Variable-Length (Varlen) Packing
FlashMoBA operates on sequences of different lengths packed into a single continuous tensor to avoid computational waste on padding tokens.
*   **`cu_seqlens_q` / `cu_seqlens_k`**: Cumulative sequence lengths (prefix sums) used to index into the packed tensors.
*   **`total_q` / `total_k`**: The sum of all sequence lengths in a batch, representing the first dimension of the packed Q, K, and V tensors [flash_moba/flash_moba_interface.py:60-66]().

### Sparse Pattern Representation
The sparse attention pattern is stored in a Compressed Sparse Row (CSR)-like format optimized for CUDA kernels:
*   **`col_offsets`**: Starting index in the `indices` array for each query block [csrc/flash_moba/src/flash.h:132]().
*   **`col_nnz`**: Number of non-zero (selected) blocks for each query block [csrc/flash_moba/src/flash.h:134]().
*   **`indices`**: A flattened array containing the physical row indices of the selected key blocks [csrc/flash_moba/src/flash.h:133]().

## Hardware & Kernel Terms

### SM80
Refers to the NVIDIA Ampere architecture (e.g., A100). The kernels use SM80-specific instructions like `cp.async` for asynchronous data movement from global to shared memory [csrc/flash_moba/src/kernel_traits.h:20-26]().

### MMA (Matrix Multiply-Accumulate)
The core hardware unit for performing matrix operations. The codebase uses CUTLASS `MMA_Atom` to define these operations at the PTX level, such as `SM80_16x8x16_F32F16F16F32_TN` [csrc/flash_moba/src/kernel_traits.h:32-36]().

### Static Switch
A C++ macro pattern used to dispatch runtime variables (like head dimension or causal flags) to compile-time template constants to maximize performance.
*   **`BOOL_SWITCH`**: Dispatches a boolean flag [csrc/flash_moba/src/flash_moba_static_switch.h:20-29]().
*   **`HEADDIM_SWITCH`**: Dispatches between supported head dimensions (32, 64, 96, 128, 192, 256) [csrc/flash_moba/src/flash_moba_static_switch.h:92-113]().

## Data Flow & Entities

The following diagram bridges the high-level MoBA algorithm stages to the specific C++ structs and Python functions that manage the data.

### System Mapping: Pattern Discovery to Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Sequences"]
        B["Pattern Discovery (Top-K)"]
        C["Sparse Execution"]
    end

    subgraph "Code Entity Space"
        direction LR
        QKV["q, k, v (Tensors)"]
        FTP["Fused_topk_params"]
        FMFP["Flash_moba_fwd_params"]
        
        subgraph "csrc/flash_topk"
            TK_API["moba_fused_topk"]
            TK_KERN["run_fused_topk_"]
        end
        
        subgraph "csrc/flash_moba"
            MOBA_API["set_params_moba_fprop"]
            MOBA_KERN["run_moba_fwd_"]
        end
    end

    A --> QKV
    QKV --> FTP
    FTP --> TK_API
    TK_API --> TK_KERN
    
    TK_KERN -- "Produces indices/offsets" --> FMFP
    QKV --> FMFP
    
    FMFP --> MOBA_API
    MOBA_API --> MOBA_KERN
```
**Sources:** [csrc/flash_topk/src/flash_topk.h:22-68](), [csrc/flash_moba/flash_moba_api.cpp:28-62](), [csrc/flash_moba/src/flash.h:50-143]()

## Key Code Structures

### Flash_moba_fwd_params
The primary structure for passing host-side configuration and device pointers to the forward attention CUDA kernels.
*   **Location**: [csrc/flash_moba/src/flash.h:50-143]()
*   **Key Fields**:
    *   `q_ptr`, `k_ptr`, `v_ptr`: Pointers to input tensors.
    *   `col_offsets_ptr`, `indices_ptr`: Pointers to the sparse pattern.
    *   `m_lg_block_dim`, `n_lg_block_dim`: Logical block sizes for the MoBA algorithm.

### IndexGatherScatter
A C++ utility class used inside the CUDA kernels to navigate the sparse block pattern. It performs binary searches on the `indices` array to find which blocks to load into shared memory.
*   **Location**: [csrc/flash_moba/src/index_gather_scatter.h:26-115]()
*   **Key Function**: `get_lg_block_indices` [csrc/flash_moba/src/index_gather_scatter.h:50-87]() performs a binary search to find the range of row indices for a specific logical block.

### Flash_moba_fwd_kernel_traits
A template struct that defines hardware-specific constants like shared memory layouts and thread counts for the attention kernels.
*   **Location**: [csrc/flash_moba/src/kernel_traits.h:64-145]()
*   **Key Fields**:
    *   `kBlockM`, `kBlockN`: Tiling dimensions for the kernel.
    *   `SmemLayoutQ`, `SmemLayoutKV`: Shared memory layouts using CuTe swizzling to avoid bank conflicts.

### Kernel Execution Logic
The diagram below illustrates how the sparse indexing logic interacts with the matrix multiplication pipeline within the CUDA kernels.

```mermaid
graph LR
    subgraph "CUDA Kernel (flash_fwd_kernel.h)"
        IGS["IndexGatherScatter"]
        MMA["TiledMMA (CUTLASS)"]
        SmemQ["SmemLayoutQ"]
        SmemKV["SmemLayoutKV"]
        
        IGS -- "1. Fetch Row Indices" --> SmemIdx["SmemLayoutMobaIdx"]
        SmemIdx -- "2. Indirect Load" --> SmemKV
        SmemQ -- "3. Compute QK^T" --> MMA
        SmemKV -- "3. Compute QK^T" --> MMA
    end
    
    Params["Flash_moba_fwd_params"] -- "Data Pointers" --> IGS
```
**Sources:** [csrc/flash_moba/src/index_gather_scatter.h:36-47](), [csrc/flash_moba/src/kernel_traits.h:100-112]()

## Technical Abbreviations

| Abbreviation | Meaning | Code Reference |
| :--- | :--- | :--- |
| **LSE** | Log-Sum-Exp (Softmax normalizer) | `softmax_lse_ptr` in [csrc/flash_moba/src/flash.h:64]() |
| **NNZ** | Non-Zero (count of sparse blocks) | `col_nnz_ptr` in [csrc/flash_moba/src/flash.h:134]() |
| **LG Block** | Logical Block (MoBA algorithmic block) | `m_lg_block_dim` in [csrc/flash_moba/src/flash.h:137]() |
| **HDIM** | Head Dimension | `kHeadDim` in [csrc/flash_moba/src/kernel_traits.h:84]() |
| **DGRAD** | Deterministic Gradient (Backward pass) | `Flash_moba_bwd_params` in [csrc/flash_moba/src/flash.h:146]() |

**Sources:** [csrc/flash_moba/src/flash.h:1-186](), [csrc/flash_moba/src/kernel_traits.h:1-145](), [csrc/flash_topk/src/flash_topk.h:1-75]()