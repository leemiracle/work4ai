<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/modern-gpu-programming-for-mlsys · page 4 Part III: GEMM — Tiled to SOTA · fetched 2026-11-18 -->

# Part III: GEMM — Tiled to SOTA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/gemm_perf.png](img/gemm_perf.png)
- [zh/index.md](zh/index.md)

</details>



This section documents the nine-step evolution of a General Matrix Multiply (GEMM) kernel on Blackwell GPUs using the TIRx programming model. The journey begins with a basic single-tile implementation and incrementally incorporates hardware-specific optimizations—including TMA asynchronous copies, software pipelining, warp specialization, and CTA clusters—to reach state-of-the-art (SOTA) performance.

## Optimization Journey Overview

The optimization path is structured to isolate specific hardware features and programming patterns. Each version builds upon the previous one, maintaining the same data layout contracts while changing the **Scope** (who does the work), the **Dispatch** (which engine does the work), or the **Scheduling** (when the work happens).

### The Blackwell GEMM Data Path
The fundamental data path remains constant across all versions, moving tiles through the memory hierarchy to leverage specialized compute engines. The Blackwell architecture specifically utilizes `TMEM` (Tensor Memory) as the primary accumulator space for `tcgen05` instructions.

```mermaid
graph LR
    subgraph "Global Memory (GMEM)"
        A_gmem["A Tile"]
        B_gmem["B Tile"]
        D_gmem["D Result"]
    end

    subgraph "Shared Memory (SMEM)"
        A_smem["A_smem"]
        B_smem["B_smem"]
    end

    subgraph "Tensor Memory (TMEM)"
        Acc["TMEM Accumulator"]
    end

    subgraph "Registers (RF)"
        Regs["Fragment"]
    end

    A_gmem -- "TMA / Tx.copy" --> A_smem
    B_gmem -- "TMA / Tx.copy" --> B_smem
    A_smem -- "tcgen05.mma" --> Acc
    B_smem -- "tcgen05.mma" --> Acc
    Acc -- "tcgen05.st" --> Regs
    Regs -- "STG" --> D_gmem

    style Acc stroke-width:4px
```
**Sources:** [chapter_gemm_basics/index.md:39-47](), [chapter_gemm_basics/index.md:74-81]()

### The Optimization Ladder
The performance of these kernels is evaluated against the **Roofline Model**, which defines the hardware limits based on memory bandwidth and peak compute throughput [chapter_performance/index.md:21-34](). The optimization ladder tracks the transition from memory-bound baselines to compute-bound SOTA kernels [chapter_performance/index.md:186-200]().

```mermaid
graph TD
    V1["hgemm_v1-v3: Tiled Baseline"] --> V4["hgemm_v4: TMA Async"]
    V4 --> V5["hgemm_v5: Pipelining"]
    V5 --> V6["hgemm_v6: Persistent Kernel"]
    V6 --> V7["hgemm_v7: Warp Specialization"]
    V7 --> V8["hgemm_v8: CTA Clusters"]
    V8 --> V9["hgemm_v9: Multi-Consumer"]

    subgraph "Memory-Bound"
        V1
    end

    subgraph "Compute-Bound Transition"
        V4
        V5
        V6
    end

    subgraph "SOTA Throughput"
        V7
        V8
        V9
    end
```
**Sources:** [chapter_performance/index.md:190-200](), [chapter_gemm_advanced/index.md:8-18](), [zh/index.md:18-18]()

---

## [GEMM Basics: hgemm_v1, v2, v3](#4.1)

The first stage focuses on correctness and the basic mechanics of the `tcgen05` (Blackwell Tensor Core) engine.

*   **hgemm_v1 (Single Tile):** Establishes the baseline by computing a single $128 \times 128$ output tile. It introduces `T.SMEMPool` for shared memory management and `tcgen05.alloc` for TMEM residency [chapter_gemm_basics/index.md:63-80]().
*   **hgemm_v2 (K-Loop):** Adds accumulation across the K-dimension. It utilizes `mbarrier` phase tracking to synchronize the sequential load-then-compute steps within a loop [chapter_gemm_basics/index.md:8-9]().
*   **hgemm_v3 (Spatial Tiling):** Scales the kernel to full matrices by distributing tiles across a 2D grid of CTAs (Thread Block Clusters) [chapter_gemm_basics/index.md:16-18]().

For implementation details on memory allocation and the epilogue data path, see [GEMM Basics: hgemm_v1, v2, v3](#4.1).

**Sources:** [chapter_gemm_basics/index.md:1-20](), [chapter_gemm_basics/index.md:63-81]()

---

## [Async GEMM: hgemm_v4, v5, v6](#4.2)

This stage focuses on overlapping data movement with computation to hide latency.

*   **hgemm_v4 (TMA Async):** Replaces synchronous `Tx.copy` with the Tensor Memory Accelerator (TMA). One thread issues a descriptor-based command, and hardware handles the transfer, signaled by `mbarrier.arrive.expect_tx` [chapter_gemm_async/index.md:17-45]().
*   **hgemm_v5 (Software Pipelining):** Introduces a multi-stage SMEM ring buffer (defined by `PIPE_DEPTH`). This allows the TMA to load the "next" K-tile while the Tensor Cores compute on the "current" tile [chapter_gemm_async/index.md:8-14]().
*   **hgemm_v6 (Persistent Kernels):** Moves away from the 1-CTA-per-tile model. It uses `ClusterPersistentScheduler2D` to keep CTAs alive, fetching new tile IDs from a global counter to improve L2 cache locality and reduce launch overhead [chapter_gemm_async/index.md:8-14]().

For details on TMA descriptors and pipelining logic, see [Async GEMM: hgemm_v4, v5, v6](#4.2).

**Sources:** [chapter_gemm_async/index.md:1-15](), [chapter_gemm_async/index.md:17-47]()

---

## [Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer](#4.3)

The final stage maximizes hardware utilization through specialized roles and cross-CTA cooperation.

*   **hgemm_v7 (Warp Specialization):** Splits a single warpgroup into dedicated roles: **TMA Producer** (loading data), **MMA Consumer** (Tensor Core math), and **Writeback** (epilogue). These roles communicate via four named barriers: `tma2mma`, `mma2tma`, `mma2ld`, and `ld2mma` [chapter_gemm_advanced/index.md:24-32](), [chapter_gemm_advanced/index.md:68-77]().
*   **hgemm_v8 (CTA Clusters):** Joins two CTAs into a cluster to compute a larger $256 \times 256$ tile. This enables Distributed Shared Memory (DSMEM) access, where one CTA can read operands directly from the other's SMEM [chapter_gemm_advanced/index.md:16-20]().
*   **hgemm_v9 (Multi-Consumer):** Scales compute density by adding a second MMA consumer warpgroup, allowing a single staged tile to feed multiple math engines simultaneously [chapter_gemm_advanced/index.md:16-18]().

### Warp Specialization Entity Map
The following diagram maps the high-level roles to the specific code entities and synchronization primitives used in the warp-specialized pipeline of `hgemm_v7`.

```mermaid
graph TD
    subgraph "Warpgroup 1 (Compute)"
        W3["Warp 3: TMA Producer Role"]
        W0["Warp 0: MMA Consumer Role"]
    end

    subgraph "Warpgroup 0 (Epilogue)"
        WB["Warps 0-3: Writeback Role"]
    end

    W3 -- "tma2mma (TMABarrier)" --> W0
    W0 -- "mma2tma (TCGen05Barrier)" --> W3
    W0 -- "mma2ld (TCGen05Barrier)" --> WB
    WB -- "ld2mma (MBarrier)" --> W0

    style W3 stroke-dasharray: 5 5
    style W0 stroke-width:2px
    style WB stroke-width:2px
```

For details on cluster-wide layouts and multi-consumer scaling, see [Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer](#4.3).

**Sources:** [chapter_gemm_advanced/index.md:24-32](), [chapter_gemm_advanced/index.md:49-77](), [zh/index.md:18-18]()

---

