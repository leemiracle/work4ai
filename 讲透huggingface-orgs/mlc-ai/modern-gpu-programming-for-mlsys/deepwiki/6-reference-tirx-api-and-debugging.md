<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/modern-gpu-programming-for-mlsys · page 6 Reference: TIRx API and Debugging · fetched 2026-11-18 -->

# Reference: TIRx API and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/index.md](appendix/index.md)
- [index.md](index.md)
- [zh/appendix/index.md](zh/appendix/index.md)

</details>



This section provides technical reference material for the TIRx language, compiler architecture, and debugging methodologies for advanced Blackwell kernels. While Parts I–IV of this book focus on the conceptual and progressive implementation of kernels, this reference section serves as a deep-dive resource for language syntax, lowering passes, and troubleshooting asynchronous execution.

## Reference Overview

The reference material is organized into the following areas:

*   **TIRx Language Reference**: A complete guide to the Python DSL for kernel authoring, including buffer declarations (`T.alloc_buffer`), memory scopes (SMEM, TMEM), and hardware-specific intrinsics. For details, see the [TIRx Language Reference](#3.3).
*   **Compiler Internals**: An exploration of the `tirx_pipeline` and how high-level tile primitives are lowered into optimized CUDA/PTX via passes like `LowerTIRx` and `LayoutApplier`. For details, see [TIRx Compiler Internals: Lowering Pipeline](#3.4).
*   **Debugging Warp-Specialized Kernels**: A guide to diagnosing common failure modes in `sm_100a` kernels, such as deadlocks, race conditions, and TMEM management errors. For details, see [Debugging Warp-Specialized Kernels](#6.1).
*   **Diagram Generation**: Documentation on the internal utility suite in `img/scripts/` used to visualize memory layouts, MMA patterns, and synchronization flows. For details, see [Diagram Generation Scripts](#6.2).

### System Mapping: From TIRx to Hardware

The following diagram maps high-level TIRx entities to their corresponding hardware targets and generated CUDA code patterns.

**TIRx Entity Mapping**
```mermaid
graph TD
    subgraph "TIRx DSL Space"
        A["T.alloc_buffer(..., scope='tmem')"]
        B["Tx.gemm_async(..., dispatch='tcgen05')"]
        C["Tx.copy_async(..., dispatch='tma')"]
        D["Tx.wg.wait()"]
    end

    subgraph "Generated CUDA / PTX"
        A1["tcgen05_alloc / tcgen05_dealloc"]
        B1["tcgen05.mma.cta_group::1"]
        C1["cp.async.bulk.tensor"]
        D1["mbarrier.wait_bit"]
    end

    subgraph "Hardware Entity"
        A2["TMEM (Tensor Memory)"]
        B2["Tensor Core (sm_100a)"]
        C2["TMA (Tensor Memory Accelerator)"]
        D2["Async Barrier Unit"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
```
Sources: [appendix/index.md:8-10](), [zh/appendix/index.md:8-10]()

---

## [6.1] Debugging Warp-Specialized Kernels {#6.1}

Debugging asynchronous kernels on Blackwell (`sm_100a`) requires a shift from traditional thread-local debugging to role-based verification. Failures in these kernels—ranging from GEMM Step 7-9 to Flash Attention—usually reduce to broken handoffs between roles (Producer, Consumer, Writeback).

### Common Failure Modes
*   **Deadlocks**: Often caused by uninitialized barriers, incorrect arrival counts, or a collective operation (like `cta_sync()`) being hidden inside a role-specific branch.
*   **Illegal Memory Access**: Typically results from TMA descriptors pointing to invalid GMEM addresses or TMEM deallocation occurring before a consumer has finished its read.
*   **Race Conditions**: Usually a result of stale barrier phases or reusing SMEM/TMEM storage before the producer has made writes visible via a fence or drain.

### The Worksheet Method
To diagnose a failing kernel, developers should construct a worksheet mapping **Roles** (which threads issue what), **Storage** (live location of tiles), **Handoff** (signals and phases), and **Lifetime** (when storage is safe to reuse).

**Warp-Specialization Control Flow**
```mermaid
graph TD
    subgraph "Initialization"
        Init["threadIdx.x < 1: mbarrier_init"]
        Alloc["warp_id == 0: tcgen05_alloc"]
    end

    subgraph "Execution Roles (Parallel)"
        P["TMA Producer (WG1, Warp 3)"]
        C["MMA Consumer (WG1, Warp 0)"]
        W["Writeback (WG0)"]
    end

    subgraph "Cleanup"
        Sync["cta_sync()"]
        Dealloc["tcgen05_dealloc"]
    end

    Init --> Alloc
    Alloc --> P
    Alloc --> C
    Alloc --> W
    P --> Sync
    C --> Sync
    W --> Sync
    Sync --> Dealloc
```
Sources: [appendix/index.md:10](), [zh/appendix/index.md:10]()

For a detailed guide on troubleshooting these stages and using `inspect_source("cuda")` to verify generated role guards, see the full [Debugging Warp-Specialized Kernels](#6.1) child page.

---

## [6.2] Diagram Generation Scripts {#6.2}

The codebase includes a utility suite in `img/scripts/` used to generate the visual documentation for this book. These scripts bridge the gap between abstract layouts and hardware reality.

### Utility Capabilities
*   **Memory Layouts**: Visualizing swizzle atoms (128B/64B/32B) and identifying bank conflicts in SMEM.
*   **MMA Patterns**: Mapping how TMEM accumulators are partitioned across warps and warpgroups for `tcgen05` instructions.
*   **Synchronization Timelines**: Generating Gantt-style charts for warp-specialized pipelines, showing TMA load, MMA execution, and Writeback overlap.
*   **TMA Descriptors**: Visualizing the mapping from N-dimensional tensors to the 1D GMEM address space using the shape-stride model.

For instructions on running these scripts and interpreting their outputs for kernel optimization, see the [Diagram Generation Scripts](#6.2) child page.

Sources: [appendix/index.md:4-10](), [zh/appendix/index.md:4-10]()

---

