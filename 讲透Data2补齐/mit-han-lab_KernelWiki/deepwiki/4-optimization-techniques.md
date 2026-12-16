<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 4 Optimization Techniques · fetched 2026-11-22 -->

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



This page provides an overview of the 15 optimization techniques documented in KernelWiki, specifically tailored for the NVIDIA Blackwell (SM100) and Hopper (SM90) architectures. These techniques are categorized into compute-side optimizations (focusing on Tensor Core throughput and warp coordination) and memory-side optimizations (focusing on HBM bandwidth saturation and cache locality).

On Blackwell, the transition to a single-thread issuance model for Tensor Core operations (`tcgen05`) and the introduction of Tensor Memory (TMEM) fundamentally change how kernels are structured compared to Hopper's warpgroup-based model.

## Compute-Side Optimizations

Compute-side techniques focus on maximizing the utilization of the SM's execution units, particularly the Tensor Cores.

### Warp Specialization & Pipeline Stages
Warp specialization assigns distinct functional roles to warps within a CTA (e.g., TMA Producer, MMA Consumer, Epilogue). On Blackwell, the canonical GEMM kernel uses a 16-warp model where only one warp issues `tcgen05.mma` instructions, significantly reducing register pressure compared to Hopper [wiki/techniques/warp-specialization.md:32-44](). Software pipelining complements this by using circular SMEM buffers and `mbarrier` synchronization to overlap data movement with computation [wiki/techniques/pipeline-stages.md:15-17]().

For details, see [Warp Specialization & Pipeline Stages](#4.1).

### Persistent Kernels & Tile Scheduling
Persistent kernels launch a fixed number of CTAs (usually matching the SM count) that loop to process multiple tiles, reducing launch overhead and tail effects [wiki/techniques/persistent-kernels.md:26-28](). Blackwell introduces **Cluster Launch Control (CLC)**, a hardware unit that dynamically assigns tiles to persistent CTAs and supports policies like Swizzled Raster to maximize L2 cache hit rates [wiki/hardware/clc.md:15-24]().

For details, see [Persistent Kernels & Tile Scheduling](#4.2).

### Epilogue Fusion & Double-Buffering
Epilogue fusion merges post-MMA operations (scaling, bias, activation, quantization) into the main kernel to avoid global memory roundtrips [wiki/techniques/epilogue-fusion.md:30-32](). This is enhanced by **TMEM Double-Buffering**, where the MMA warp accumulates into one half of TMEM while epilogue warps drain the other half, enabling perfect overlap of computation and writeback [wiki/techniques/double-buffering.md:19-22]().

For details, see [Epilogue Fusion, Swizzling & Quantization Techniques](#4.3).

### Compute Optimization Mapping
The following diagram bridges the high-level compute strategies to the specific code entities and instructions used to implement them.

**Diagram: Compute Optimization Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WS["Warp Specialization"]
        SP["Software Pipelining"]
        PK["Persistent Kernel"]
    end

    subgraph "Code Entity Space (SM100)"
        TMA_P["Warp 0: TMA Producer"]
        MMA_C["Warp 1: MMA Consumer"]
        EPI_W["Warps 2-15: Epilogue"]
        
        MBAR["mbarrier_wait_parity"]
        TC_MMA["tcgen05_mma"]
        TC_FENCE["tcgen05_fence_after_thread_sync"]
        
        CLC_Q["clusterlaunchcontrol.query_cancel"]
        CLC_C["clusterlaunchcontrol.try_cancel"]
    end

    WS --> TMA_P
    WS --> MMA_C
    WS --> EPI_W
    
    SP --> MBAR
    SP --> TC_FENCE
    
    PK --> CLC_Q
    PK --> CLC_C
    
    MMA_C --> TC_MMA
```
Sources: [wiki/techniques/warp-specialization.md:38-44](), [wiki/techniques/pipeline-stages.md:149-167](), [wiki/techniques/persistent-kernels.md:72-82]()

---

## Memory-Side Optimizations

Memory-side techniques focus on saturating the 8 TB/s HBM bandwidth of Blackwell and managing the hierarchy of on-chip memory (TMEM, SMEM, L1/L2).

### Vectorized Loads & Cache Policies
For memory-bound kernels like GEMV, wide vectorized loads (128-bit or 256-bit) are used to saturate the memory bus [wiki/techniques/vectorized-loads.md:19-21](). These are paired with PTX cache qualifiers (e.g., `L1::no_allocate` for streaming data and `L1::evict_last` for reused vectors) to prevent L1 cache pollution [wiki/techniques/vectorized-loads.md:100-102]().

### Register Budgeting
Reducing the per-thread register count using `-maxrregcount` or `__launch_bounds__` increases SM occupancy. Higher occupancy allows the hardware to hide global memory latency more effectively by having more resident warps available to schedule [wiki/techniques/vectorized-loads.md:157-159]().

### Linear Attention & Chunk Parallelism
Kernels like Gated Delta Net utilize chunk-based parallelism to convert sequential recurrences into parallelizable matrix operations [wiki/kernels/gated-delta-net.md:101-103](). This involves tiling the sequence dimension and propagating recurrent states across chunks using persistent SMEM or global memory [wiki/kernels/gated-delta-net.md:110-122]().

For details, see [Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)](#4.4).

### Memory Optimization Mapping
This diagram maps memory-side optimization concepts to the specific PTX and CUDA entities used in the codebase.

**Diagram: Memory Optimization Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        VBW["Maximize Bandwidth"]
        CP["Cache Management"]
        OCC["Increase Occupancy"]
    end

    subgraph "Code Entity Space"
        V4_U64["ld.global.v4.u64"]
        L1_NA["L1::no_allocate"]
        L1_EL["L1::evict_last"]
        MAXR["-maxrregcount=32"]
        LB["__launch_bounds__(512)"]
    end

    VBW --> V4_U64
    CP --> L1_NA
    CP --> L1_EL
    OCC --> MAXR
    OCC --> LB
```
Sources: [wiki/techniques/vectorized-loads.md:45-48](), [wiki/techniques/vectorized-loads.md:110-125](), [wiki/techniques/vectorized-loads.md:165-181]()

---

## Summary of Optimization Impact

The following table summarizes the performance gains reported across various KernelWiki case studies for these techniques.

| Technique | Kernel | Baseline | Optimized | Improvement |
| :--- | :--- | :--- | :--- | :--- |
| **CLC Persistence** | GEMM (SM100) | 940 TFLOPS | 1476 TFLOPS | 1.57x [wiki/techniques/persistent-kernels.md:186-188]() |
| **Vectorized Loads** | NVFP4 GEMV | 2000 us | 22.4 us | 89x [wiki/techniques/vectorized-loads.md:17-18]() |
| **Cache Policy** | NVFP4 GEMV | 39 us | 27 us | 1.44x [wiki/techniques/vectorized-loads.md:130-131]() |
| **Pipelining** | GEMM (SM100) | 695 TFLOPS | 940 TFLOPS | 1.35x [wiki/techniques/pipeline-stages.md:24-25]() |
| **Warp Spec.** | FlashMLA | 660 TFLOPS (SM90) | 1460 TFLOPS (SM100) | 2.2x [wiki/kernels/flashmla.md:48-49]() |

---

## Child Pages

- [Warp Specialization & Pipeline Stages](#4.1)
- [Persistent Kernels & Tile Scheduling](#4.2)
- [Epilogue Fusion, Swizzling & Quantization Techniques](#4.3)
- [Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)](#4.4)

Sources: [wiki/techniques/warp-specialization.md:1-28](), [wiki/techniques/persistent-kernels.md:1-24](), [wiki/techniques/pipeline-stages.md:1-13](), [wiki/techniques/double-buffering.md:1-13](), [wiki/techniques/tile-scheduling.md:1-13](), [wiki/techniques/vectorized-loads.md:1-13](), [wiki/techniques/epilogue-fusion.md:1-28](), [wiki/kernels/gated-delta-net.md:1-40](), [wiki/kernels/flashmla.md:1-51]()

---

