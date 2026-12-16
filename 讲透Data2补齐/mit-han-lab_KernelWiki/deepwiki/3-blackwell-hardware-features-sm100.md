<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 3 Blackwell Hardware Features (SM100) · fetched 2026-11-22 -->

# Blackwell Hardware Features (SM100)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



## Overview

The NVIDIA Blackwell architecture (SM100) represents a significant architectural shift from the previous Hopper (SM90) generation. While Hopper introduced the Tensor Memory Accelerator (TMA) and the `wgmma` instruction, Blackwell refines these asynchronous concepts by introducing **Tensor Memory (TMEM)** and the **Tensor Core Generation 05 (tcgen05)** instruction set.

The most critical change is the decoupling of matrix-multiply-accumulate (MMA) operations from the register file. In Blackwell, accumulators are stored in a dedicated 256KB TMEM per SM, drastically reducing register pressure and enabling higher occupancy and more complex fused kernels. Additionally, **Cluster Launch Control (CLC)** provides hardware-assisted dynamic scheduling for persistent kernels, eliminating the "tail effect" in large-scale GEMM and attention workloads.

## Core Hardware Features

### [tcgen05 MMA Instruction](#3.1)
The `tcgen05.mma` instruction (also referred to as **UMMA** in CUTLASS) is the primary compute engine for Blackwell. Unlike Hopper's `wgmma`, which required coordinated issuance by a 128-thread warpgroup, `tcgen05` is issued by a **single thread** [wiki/hardware/tcgen05-mma.md:73-75](). It supports a wide array of data types, including native **NVFP4** (E2M1) with block scaling [wiki/hardware/tcgen05-mma.md:43](). It can operate in a 1-SM mode (M=128) or a cooperative 2-SM mode (M=256) [wiki/hardware/tcgen05-mma.md:51-69]().

For details, see [tcgen05 MMA Instruction](#3.1).

### [Tensor Memory (TMEM)](#3.2)
TMEM is a new 256KB addressable memory space per SM, organized as 128 rows by 512 columns of 32-bit elements [wiki/hardware/tmem.md:22-32](). It serves as the primary storage for MMA accumulators. TMEM is **explicitly managed** via `tcgen05.alloc` and `tcgen05.dealloc` PTX instructions [wiki/hardware/tmem.md:67-68](). By offloading accumulators to TMEM, Blackwell kernels can operate with as few as 20-30 registers per thread, compared to the 128+ required on Hopper [wiki/migration/register-to-tmem.md:86-96]().

For details, see [Tensor Memory (TMEM)](#3.2).

### [Cluster Launch Control (CLC)](#3.3)
CLC is a hardware mechanism for **dynamic tile scheduling** in persistent kernels [wiki/hardware/clc.md:15-17](). It replaces software-based loops with a hardware queue where CTAs request work via `clusterlaunchcontrol.try_cancel` [wiki/hardware/clc.md:59-60](). This enables perfect load balancing across SMs and allows for dynamic cancellation of work, which is essential for speculative decoding and early termination patterns [wiki/hardware/clc.md:153-157]().

For details, see [Cluster Launch Control (CLC)](#3.3).

### [TMA, mbarrier, PDL/GDC & Other SM100 Features](#3.4)
Blackwell enhances the Tensor Memory Accelerator (TMA) to support **128-byte swizzling**, which is mandatory for `tcgen05` SMEM descriptors [wiki/migration/wgmma-to-tcgen05:33](). Synchronization is handled via `mbarrier` primitives that support asynchronous arrival and phase-based waiting [wiki/languages/cuda-cpp.md:68-90](). Other features include native support for **MXFP4** and **NVFP4** formats with block scaling [wiki/hardware/tcgen05-mma.md:45-47]().

For details, see [TMA, mbarrier, PDL/GDC & Other SM100 Features](#3.4).

## Architectural Comparison: Hopper vs. Blackwell

The following diagram illustrates the transition from the Hopper-style register-centric MMA to the Blackwell TMEM-centric model.

**MMA Execution Flow: SM90 vs. SM100**

```mermaid
graph TD
    subgraph SM90_Hopper ["SM90 (Hopper)"]
        H_SMEM["Shared Memory (SMEM)"] -- "ldmatrix" --> H_REGS["Register File (Accumulators)"]
        H_REGS -- "wgmma (Warpgroup)" --> H_REGS
    end

    subgraph SM100_Blackwell ["SM100 (Blackwell)"]
        B_SMEM["Shared Memory (SMEM)"] -- "tcgen05.mma (Single Thread)" --> B_TMEM["Tensor Memory (TMEM)"]
        B_TMEM -- "tcgen05.ld/st" --> B_REGS["Register File (Minimal)"]
        B_CLC["CLC Hardware Scheduler"] -- "try_cancel" --> B_TILE["Persistent Loop"]
    end

    H_SMEM -.-> B_SMEM
    H_REGS -.-> B_TMEM
```
Sources: [wiki/migration/wgmma-to-tcgen05.md:19-26](), [wiki/migration/register-to-tmem.md:17-22](), [wiki/hardware/clc.md:15-24]()

## Code Entity Mapping

The following table and diagram bridge the hardware concepts to the specific PTX instructions and CUTLASS abstractions used to interact with them.

| Hardware Feature | PTX Instruction | CUTLASS / CuTe Entity |
| :--- | :--- | :--- |
| **MMA Engine** | `tcgen05.mma` | `cutlass::arch::Sm100`, `SM100_MMA` |
| **TMEM Management** | `tcgen05.alloc` / `dealloc` | `alloc_tmem()`, `dealloc_tmem()` |
| **Data Transfer** | `tcgen05.ld` / `st` / `cp` | `make_tmem_ptr()`, `copy(TMEM, ...)` |
| **Scheduling** | `clusterlaunchcontrol.try_cancel` | `PersistentTileSchedulerSm100` |
| **Synchronization** | `tcgen05.fence` | `tcgen05.fence::before_thread_sync` |

**Hardware-to-Code Mapping**

```mermaid
graph LR
    subgraph Hardware_Units ["Hardware Units"]
        TC["Tensor Core Gen 5"]
        TM["Tensor Memory (256KB)"]
        CLC["Cluster Launch Control"]
    end

    subgraph PTX_Instructions ["PTX Instructions"]
        PTX_MMA["tcgen05.mma.cta_group::1"]
        PTX_ALLOC["tcgen05.alloc.cta_group::1"]
        PTX_CLC["clusterlaunchcontrol.try_cancel"]
    end

    subgraph CUTLASS_Entities ["CUTLASS 4.5 Abstractions"]
        C_SCHED["PersistentTileSchedulerSm100"]
        C_MMA["KernelPtrArrayTmaWarpSpecialized1SmNvf4Sm100"]
        C_TMEM["tmem_alloc_cta"]
    end

    TC --> PTX_MMA --> C_MMA
    TM --> PTX_ALLOC --> C_TMEM
    CLC --> PTX_CLC --> C_SCHED
```
Sources: [wiki/languages/ptx-sm100.md:17-43](), [wiki/hardware/clc.md:160-180](), [wiki/kernels/nvfp4-gemm.md:73-98](), [wiki/languages/cuda-cpp.md:19-33]()

## Summary of Key Specifications

| Specification | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **MMA Issuance** | Warpgroup (128 threads) | Single Thread |
| **Accumulator** | Register-based | TMEM-based (256KB) |
| **Max SMEM Swizzle** | 64-byte | 128-byte (Required) |
| **Scheduling** | Software-defined / Static | Hardware-assisted (CLC) |
| **Native Formats** | FP16, BF16, FP8, TF32 | Adds NVFP4, MXFP4, Block Scaling |
| **MMA Shape (1-SM)** | 64x256x16 (BF16) | 128x256x16 (BF16) |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/hardware/tcgen05-mma.md:51-58](), [wiki/hardware/tmem.md:22-32](), [wiki/migration/wgmma-to-tcgen05.md:33]()

---

