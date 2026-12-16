<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/modern-gpu-programming-for-mlsys · page 3 Part II: TIRx Programming Model · fetched 2026-11-18 -->

# Part II: TIRx Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)
- [zh/index.md](zh/index.md)

</details>



TIRx (Tensor IR neXt) is a Python-based Domain Specific Language (DSL) designed for authoring high-performance GPU kernels at the IR level. While it exposes low-level hardware entities like threads, shared memory (SMEM), tensor memory (TMEM), and asynchronous barriers, it does so through a structured IR that the compiler can lower, optimize, and schedule.

The central philosophy of TIRx is to lift critical architectural decisions—which were previously hidden in address arithmetic or PTX intrinsics—into explicit first-class citizens of the language.

## The Three Pillars of TIRx

Every tile operation in a TIRx kernel is defined by three design pillars: **Scope**, **Layout**, and **Dispatch**.

| Pillar | Responsibility | Code Entity Example |
| :--- | :--- | :--- |
| **Scope** | Defines which threads participate in an operation (e.g., a single CTA or a Warpgroup). | `Tx.cta`, `Tx.wg` |
| **Layout** | Defines how data is mapped from logical coordinates to physical memory addresses. | `TileLayout`, `SwizzleLayout` |
| **Dispatch** | Selects the hardware execution unit or instruction set for the operation. | `"tcgen05"`, `"tma"` |

### TIRx System Architecture

The following diagram illustrates how the TIRx DSL components interact to define a kernel and how they are processed by the compiler.

**TIRx Programming and Lowering Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Algorithm Specification"]
        B["Hardware Mapping"]
    end

    subgraph "Code Entity Space (TIRx DSL)"
        C["@T.prim_func"] --> D["T.device_entry()"]
        D --> E["Memory Pools (T.SMEMPool, T.TMEMPool)"]
        E --> F["Tile Primitives (Tx.gemm_async, Tx.copy_async)"]
        F --> G["Layout Objects (TileLayout, SwizzleLayout)"]
    end

    subgraph "Compiler Internals (tirx_pipeline)"
        H["LowerTIRx Pass"]
        I["LayoutApplier"]
        J["TilePrimitiveDispatch"]
        K["SplitHostDevice"]
    end

    G -.-> I
    F -.-> J
    C --> H
    H --> I
    I --> J
    J --> K
```
**Sources:** [chapter_intro_tirx/index.md:34-40](), [chapter_intro_tirx/index.md:95-101](), [chapter_intro_tirx/index.md:110-116]()

---

## 3.1 TIRx Primer: Scope, Layout, and Dispatch
The primer introduces the foundational syntax of TIRx using a `hgemm_v1` walkthrough—a minimal single-MMA GEMM kernel. It demonstrates how to use the `@T.prim_func` decorator and `T.device_entry()` to define the kernel entry point [chapter_intro_tirx/index.md:81-101]().

Key concepts covered include:
*   **Execution Scopes**: Using `Tx.cta` for Cooperative Thread Array operations and `Tx.wg` for warpgroup-level operations [chapter_intro_tirx/index.md:138-158]().
*   **Tile Primitives**: High-level operations like `Tx.gemm_async` and `Tx.copy_async` that abstract away the underlying loop nests and hardware-specific instructions [chapter_intro_tirx/index.md:59-68]().
*   **Hardware Synchronization**: Managing asynchronous state with `T.ptx.mbarrier` and `T.ptx.elect_sync` [chapter_intro_tirx/index.md:121-144]().

For details, see [TIRx Primer: Scope, Layout, and Dispatch](#3.1).

**Sources:** [chapter_intro_tirx/index.md:34-51](), [chapter_intro_tirx/index.md:109-170]()

---

## 3.2 TIRx Layout API
Layouts in TIRx decouple the logical view of a tensor from its physical storage. This is critical for avoiding bank conflicts and meeting the strict alignment requirements of Blackwell's `tcgen05` and TMA engines.

*   **TileLayout**: Uses `S[...]` (Shard) and `R[...]` (Replication) notation to map logical axes to hardware axes like `TLane` and `TCol` [chapter_intro_tirx/index.md:130]().
*   **Swizzling**: Implements XOR-based swizzling patterns (e.g., `SwizzleMode.SWIZZLE_128B_ATOM`) to optimize shared memory access [chapter_intro_tirx/index.md:76-93]().
*   **Composition**: `ComposeLayout` allows nesting layouts to represent hierarchical tiling.

For details, see [TIRx Layout API: TileLayout, SwizzleLayout, and ComposeLayout](#3.2).

**Sources:** [chapter_intro_tirx/index.md:76-77](), [chapter_intro_tirx/index.md:92-93](), [chapter_intro_tirx/index.md:130]()

---

## 3.3 TIRx Language Reference
The language reference provides a comprehensive guide to the TIRx DSL's syntax and built-in functions. It serves as the manual for:
*   **Buffer Declarations**: Managing memory across different scopes (`T.alloc_buffer`, `T.decl_buffer`) and pools (`T.SMEMPool`, `T.TMEMPool`) [chapter_intro_tirx/index.md:110-130]().
*   **Hardware Intrinsics**: Direct access to Blackwell-specific PTX instructions via `T.ptx.tcgen05.*` and `T.ptx.mbarrier.*` namespaces [chapter_intro_tirx/index.md:121-168]().
*   **Thread Identification**: APIs like `T.cta_id`, `T.warpgroup_id`, and `T.lane_id` to expose the thread hierarchy [chapter_intro_tirx/index.md:81-82]().

For details, see [TIRx Language Reference](#3.3).

**Sources:** [chapter_intro_tirx/index.md:73-78](), [chapter_intro_tirx/index.md:109-170]()

---

## 3.4 TIRx Compiler Internals
The TIRx compiler transforms the high-level DSL into optimized PTX. This section explores the `tirx_pipeline`, a sequence of passes used during compilation [chapter_intro_tirx/index.md:177-190]().

*   **Lowering Pipeline**: How the compiler initiates the transformation using `tir_pipeline="tirx"`.
*   **Dispatch Logic**: How the `dispatch` attribute in primitives like `Tx.gemm_async(..., dispatch="tcgen05")` guides the hardware instruction selection [chapter_intro_tirx/index.md:145-148]().
*   **Verification**: How kernels are compiled and verified against PyTorch reference implementations [chapter_intro_tirx/index.md:189-204]().

For details, see [TIRx Compiler Internals: Lowering Pipeline](#3.4).

**Sources:** [chapter_intro_tirx/index.md:177-205]()

### Mapping TIRx Primitives to Hardware
The following table shows how high-level TIRx entities map to the physical hardware described in Part I.

| TIRx Entity | Hardware Resource | Role |
| :--- | :--- | :--- |
| `T.SMEMPool` | Shared Memory (SMEM) | Staging area for tiles [chapter_intro_tirx/index.md:110](). |
| `tmem` scope | Tensor Memory (TMEM) | Accumulator storage for `tcgen05` [chapter_intro_tirx/index.md:128-131](). |
| `Tx.gemm_async` | Tensor Cores | High-throughput matrix math [chapter_intro_tirx/index.md:145-148](). |
| `mma_shared_layout` | TMA / SMEM | Optimized memory layouts for TMA hardware [chapter_intro_tirx/index.md:92-93](). |
| `T.ptx.mbarrier` | Asynchronous Barriers | Synchronizing producers and consumers [chapter_intro_tirx/index.md:121](). |

**Sources:** [chapter_intro_tirx/index.md:30-40](), [chapter_intro_tirx/index.md:110-151]()

---

