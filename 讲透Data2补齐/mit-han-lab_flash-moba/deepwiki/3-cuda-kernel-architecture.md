<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 3 CUDA Kernel Architecture · fetched 2026-11-22 -->

# CUDA Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [csrc/flash_moba/src/namespace_config.h](csrc/flash_moba/src/namespace_config.h)
- [csrc/flash_moba_binding.cpp](csrc/flash_moba_binding.cpp)

</details>



The CUDA kernel architecture of FlashMoBA is divided into two primary subsystems located within the `csrc/` directory: `flash_moba` and `flash_topk`. These subsystems are implemented using high-performance CUDA C++ templates, leveraging **NVIDIA CUTLASS** for efficient Matrix Multiply-Accumulate (MMA) operations and **CUB** for segmented sorting.

The entire C++ backend is exposed to Python through a unified Pybind11 extension named `flash_moba_cuda`.

### Extension Entry Point

The `csrc/flash_moba_binding.cpp` file serves as the top-level entry point for the CUDA extension. It initializes the two main components by calling their respective initialization functions, which bind the C++ APIs to the `flash_moba_cuda` module.

```mermaid
graph TD
    subgraph "Python Space"
        A["flash_moba_cuda (Extension)"]
    end

    subgraph "Code Entity Space (csrc/)"
        B["flash_moba_binding.cpp"]
        C["init_flash_moba(m)"]
        D["init_flash_topk(m)"]
        E["flash_moba subsystem"]
        F["flash_topk subsystem"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
```

**Sources:**
* [csrc/flash_moba_binding.cpp:1-10]()

---

### Flash MoBA Attention Kernels (`csrc/flash_moba`)

The `flash_moba` subsystem implements the sparse Mixture-of-Blocks Attention (MoBA) algorithm. This subsystem is heavily influenced by the FlashAttention-2 architecture but is specialized for block-sparse patterns where only specific blocks of keys and values are attended to by each query block.

Key components include:
* **Parameter Structs**: `Flash_moba_fwd_params` and `Flash_bwd_params` in `flash.h` encapsulate all metadata required for the kernels (pointers, strides, block indices).
* **CUTLASS Integration**: The kernels use CUTLASS MMA atoms and shared memory layouts defined in `kernel_traits.h` to achieve near-peak hardware performance on Ampere (SM80) and newer architectures.
* **Sparse Navigation**: The `IndexGatherScatter` mechanism allows the kernel to navigate non-contiguous blocks in memory based on the indices provided by the Top-K selection phase.
* **Namespace Isolation**: To prevent symbol collisions, the entire subsystem is wrapped in a configurable namespace (defaulting to `flash`) via `namespace_config.h`.

For details on the template hierarchy, online softmax implementation, and causal masking, see [Flash MoBA Attention Kernels (csrc/flash_moba)](#3.1).

**Sources:**
* [csrc/flash_moba/src/namespace_config.h:52-67]()
* [csrc/.gitmodules:1-4]() (CUTLASS Submodule)

---

### Flash TopK Kernels (`csrc/flash_topk`)

The `flash_topk` subsystem is responsible for "Pattern Discovery." It determines which blocks of keys/values are most relevant to each query block by performing a fused selection operation.

Key components include:
* **Fused Top-K**: The `moba_fused_topk` function serves as the entry point for the fused selection kernel, which computes scores and selects the Top-K indices.
* **Variable-Length Sorting**: The `varlen_sort` utility uses `DeviceSegmentedSort` (leveraging CUB) to handle sequences of varying lengths within a single batch, utilizing 64-bit offsets for large-scale sequences.
* **API Entry Point**: The C++ API is defined in `flash_topk_api.cpp`, which bridges the low-level CUDA kernels to the Python-exposed functions.

For details on the `Fused_topk_params` and the specific kernel instantiations for different head dimensions, see [Flash TopK Kernels (csrc/flash_topk)](#3.2).

**Sources:**
* [csrc/flash_moba_binding.cpp:4-9]()

---

### Subsystem Relationship

The following diagram illustrates how the two subsystems interact to form the complete MoBA pipeline. The `flash_topk` subsystem produces the indices that the `flash_moba` attention kernels use to perform sparse memory fetches.

```mermaid
graph LR
    subgraph "flash_topk subsystem"
        TK_API["flash_topk_api.cpp"]
        TK_KERN["flash_topk_kernel"]
        V_SORT["varlen_sort (CUB)"]
    end

    subgraph "flash_moba subsystem"
        MOBA_API["flash_moba_api.cpp"]
        MOBA_KERN["flash_fwd_kernel.h"]
        TRAITS["kernel_traits.h (CUTLASS)"]
    end

    TK_API --> TK_KERN
    TK_API --> V_SORT
    TK_KERN -- "Selected Block Indices" --> MOBA_API
    MOBA_API --> MOBA_KERN
    MOBA_KERN --> TRAITS
```

**Sources:**
* [csrc/flash_moba_binding.cpp:1-10]()
* [csrc/flash_moba/src/namespace_config.h:1-49]()

---

