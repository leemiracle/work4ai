<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/modern-gpu-programming-for-mlsys · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [appendix/index.md](appendix/index.md)
- [chapter_data_layout/index.md](chapter_data_layout/index.md)
- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [chapter_tensor_cores/index.md](chapter_tensor_cores/index.md)
- [img/async-warpgroup-smem-layout-128B-k.png](img/async-warpgroup-smem-layout-128B-k.png)
- [img/mma_cg1_m64.svg](img/mma_cg1_m64.svg)
- [img/scripts/gen_mma_layouts.py](img/scripts/gen_mma_layouts.py)
- [index.md](index.md)
- [zh/chapter_data_layout/index.md](zh/chapter_data_layout/index.md)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)
- [zh/chapter_tensor_cores/index.md](zh/chapter_tensor_cores/index.md)
- [zh/index.md](zh/index.md)

</details>



This page provides technical definitions for hardware jargon, TIRx DSL terms, and domain-specific concepts used throughout the `modern-gpu-programming-for-mlsys` codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level machine learning concepts and low-level Blackwell GPU implementation.

## Hardware and Execution Terms

| Term | Definition | Code Reference |
|:---|:---|:---|
| **SM (Streaming Multiprocessor)** | The basic unit of GPU compute. On Blackwell, it contains warp schedulers, shared memory, TMEM, and Tensor Cores. | [zh/chapter_tensor_cores/index.md:7-9]() |
| **Warp** | A group of 32 threads executing in SIMT fashion. The unit of execution for instructions like `mma.sync`. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **Warpgroup (WG)** | A group of 128 threads (4 warps). It is the unit for `wgmma` and `tcgen05` MMA coordination. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **CTA (Cooperative Thread Array)** | A thread block that runs on a single SM and shares an SMEM allocation. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **Cluster** | A group of cooperating CTAs that can access each other's SMEM via DSMEM (Distributed Shared Memory). | [zh/index.md:34-34]() |
| **TMA (Tensor Memory Accelerator)** | A hardware engine for asynchronous, multi-dimensional tile copies between GMEM and SMEM. | [chapter_flash_attention/index.md:20-21]() |
| **TMEM (Tensor Memory)** | A Blackwell-specific 2D scratchpad (128 lanes x 512 columns) used as an accumulator for `tcgen05` MMAs. | [zh/chapter_tensor_cores/index.md:100-104]() |
| **tcgen05** | The Blackwell instruction family for Tensor Core operations, including MMA, load, and store from/to TMEM. | [zh/chapter_tensor_cores/index.md:46-50]() |
| **mbarrier** | A hardware synchronization object in SMEM that tracks arrival counts and transaction (tx) byte counts. | [zh/chapter_tensor_cores/index.md:87-90]() |
| **CLC (Cluster Launch Control)** | Hardware mechanism for dynamic work-stealing and persistent kernel scheduling. | [zh/index.md:34-34]() |

Sources: [zh/chapter_tensor_cores/index.md:46-58](), [zh/chapter_tensor_cores/index.md:100-104](), [zh/chapter_intro_tirx/index.md:82-83](), [chapter_flash_attention/index.md:20-21]()

## TIRx Programming Model

TIRx (Tensor IR neXt) is the Python DSL used to author these kernels. It is built on three pillars: **Scope**, **Layout**, and **Dispatch**.

### Design Pillars
*   **Scope**: Defines which group of threads (e.g., `Tx.cta`, `Tx.wg`, or an elected thread via `T.ptx.elect_sync`) executes an operation. [zh/chapter_intro_tirx/index.md:36-36]()
*   **Layout**: Describes the mapping of logical tensor indices to physical locations (SMEM, TMEM, or Registers) using the `S[(shape):(strides)]` notation. [zh/chapter_data_layout/index.md:22-28]()
*   **Dispatch**: Selects the hardware path for an operation, such as `dispatch="tcgen05"` for MMAs. [zh/chapter_intro_tirx/index.md:38-38]()

### TIRx Entity Relationship Diagram
The following diagram illustrates how TIRx abstractions map to hardware entities and memory spaces.

**TIRx Abstraction to Hardware Mapping**
```mermaid
graph TD
    subgraph "TIRx_DSL_Space"
        PrimFunc["@T.prim_func"]
        T_device_entry["T.device_entry()"]
        SMEM_Alloc["pool.alloc()"]
        TMEM_Decl["T.decl_buffer(scope='tmem')"]
        TileLayout["TileLayout S[...]"]
        Tx_gemm_async["Tx.gemm_async"]
        Tx_cta_copy["Tx.cta.copy"]
    end

    subgraph "Hardware_Entity_Space"
        CTA["CTA (Thread Block)"]
        WG["Warpgroup (128 threads)"]
        TMA_Engine["TMA Engine"]
        TC_Engine["tcgen05 (Tensor Core)"]
        SMEM_Space["Shared Memory (SMEM)"]
        TMEM_Space["Tensor Memory (TMEM)"]
    end

    PrimFunc --> CTA
    T_device_entry --> CTA
    SMEM_Alloc --> SMEM_Space
    TMEM_Decl --> TMEM_Space
    TileLayout -.-> SMEM_Space
    TileLayout -.-> TMEM_Space
    Tx_gemm_async --> TC_Engine
    Tx_cta_copy --> TMA_Engine
    TC_Engine --> TMEM_Space
    TMA_Engine --> SMEM_Space
```
Sources: [zh/chapter_intro_tirx/index.md:34-40](), [zh/chapter_intro_tirx/index.md:109-131](), [zh/chapter_intro_tirx/index.md:143-149]()

## Layout Notation and API

The codebase uses a unified notation to describe data placement.

| Notation/API | Description | Code Reference |
|:---|:---|:---|
| `S[...]` (Shape) | Defines the size of each tensor dimension in a layout. | [zh/chapter_data_layout/index.md:30-33]() |
| `strides` | Describes how many physical elements to move when a logical index increases by one. | [zh/chapter_data_layout/index.md:30-33]() |
| `Swizzle` | XOR-based address remapping to prevent SMEM bank conflicts. | [zh/chapter_data_layout/index.md:8-9]() |
| `@TLane` / `@TCol` | Named axes for TMEM hardware rows (128) and columns (512). | [zh/chapter_data_layout/index.md:150-162]() |
| `@laneid` / `@reg` | Named axes for register fragments within a warp. | [zh/chapter_data_layout/index.md:172-183]() |
| `mma_shared_layout` | Helper for standard TMA-compatible SMEM layouts. | [zh/chapter_intro_tirx/index.md:92-93]() |

### Data Flow through Layouts
This diagram shows how data moves between logical space and physical hardware storage using TIRx layouts.

**Logical-to-Physical Data Path**
```mermaid
graph LR
    subgraph "Logical_Space"
        Tensor["Tensor (M, N)"]
    end

    subgraph "Layout_Transformation"
        TL["TileLayout S[...]"]
        SL["SwizzleLayout"]
    end

    subgraph "Physical_Storage"
        GMEM["GMEM (HBM)"]
        SMEM["SMEM (Swizzled)"]
        TMEM["TMEM (TLane, TCol)"]
        Regs["Registers (Fragments)"]
    end

    Tensor --> TL
    TL --> SL
    SL --> SMEM
    TL --> TMEM
    TL --> Regs
    GMEM -- "Tx.cta.copy" --> SMEM
    SMEM -- "Tx.gemm_async" --> TMEM
    TMEM -- "Tx.wg.copy_async" --> Regs
```
Sources: [zh/chapter_data_layout/index.md:150-172](), [zh/chapter_intro_tirx/index.md:52-57](), [zh/chapter_intro_tirx/index.md:138-162]()

## Tensor Core Evolution Terms

*   **Fragment**: The portion of a matrix tile held in the registers of a single thread. [zh/chapter_data_layout/index.md:172-175]()
*   **cta_group**: A parameter for `tcgen05.mma` specifying whether to use one CTA (`cta_group::1`) or a CTA pair (`cta_group::2`). [zh/chapter_tensor_cores/index.md:64-64]()
*   **Block-scaled MMA**: Low-precision MMA (e.g., MXFP8, NVFP4) using shared scale factors (SFA/SFB) stored in TMEM. [zh/chapter_data_layout/index.md:209-223]()
*   **Accumulator**: The running sum of matrix products, stored in TMEM on Blackwell. [zh/chapter_tensor_cores/index.md:100-104]()

Sources: [zh/chapter_data_layout/index.md:209-223](), [zh/chapter_tensor_cores/index.md:62-75](), [zh/chapter_tensor_cores/index.md:100-104]()

## Synchronization and Pipelining

*   **tcgen05.commit**: Instruction to associate a group of MMA operations with an `mbarrier`. [zh/chapter_tensor_cores/index.md:87-90]()
*   **tcgen05.wait.ld**: Synchronization point ensuring that a TMEM-to-register load has completed. [zh/chapter_intro_tirx/index.md:159-159]()
*   **elect_sync**: A PTX intrinsic used to pick a single thread in a warp to perform a task (like issuing an MMA). [zh/chapter_intro_tirx/index.md:144-144]()
*   **mbarrier.try_wait**: A synchronization primitive that blocks until the associated asynchronous operations are complete. [zh/chapter_intro_tirx/index.md:151-151]()

Sources: [zh/chapter_tensor_cores/index.md:84-108](), [zh/chapter_intro_tirx/index.md:142-162]()