<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 8 Performance Patterns & Diagnostics · fetched 2026-11-22 -->

# Performance Patterns & Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/prs/sglang/PR-5626.md](sources/prs/sglang/PR-5626.md)
- [wiki/patterns/compute-bound.md](wiki/patterns/compute-bound.md)
- [wiki/patterns/low-sm-utilization.md](wiki/patterns/low-sm-utilization.md)
- [wiki/patterns/memory-bound.md](wiki/patterns/memory-bound.md)
- [wiki/patterns/register-pressure.md](wiki/patterns/register-pressure.md)
- [wiki/patterns/tail-effect.md](wiki/patterns/tail-effect.md)

</details>



This section provides a high-level framework for identifying and resolving performance bottlenecks on NVIDIA Blackwell (SM100) and Hopper (SM90) GPUs. Optimization on these architectures requires a transition from general CUDA heuristics to hardware-specific diagnostic patterns, particularly concerning the new Tensor Memory (TMEM) and Cluster Launch Control (CLC) features.

Performance issues are categorized into seven primary diagnostic patterns, grouped by whether they originate from compute-side inefficiencies or memory-side constraints.

## Diagnostic Workflow

The recommended diagnostic workflow emphasizes profiling before optimization to avoid "optimizing the wrong bottleneck." As noted in the NVFP4 GEMV development process, profiling with Nsight Compute is the critical first step [wiki/patterns/memory-bound.md:35-38]().

```mermaid
graph TD
    subgraph "Phase 1: Profiling"
        A["Run Nsight Compute"] --> B{"Is DRAM Throughput > 80%?"}
    end

    subgraph "Phase 2: Pattern Identification"
        B -- "Yes" --> C["Memory-Side Patterns"]
        B -- "No" --> D{"Is Tensor Core Util < 70%?"}
        D -- "Yes" --> E["Compute-Side Patterns"]
        D -- "No" --> F["Check for Tail Effects / Load Imbalance"]
    end

    subgraph "Phase 3: Mitigation"
        C --> G["Vectorized Loads / Cache Policy / TMEM Offload"]
        E --> H["Warp Specialization / Pipeline Stages / 2-SM MMA"]
        F --> I["CLC / Persistent Kernels / Tile Swizzling"]
    end
```
**Sources:** [wiki/patterns/memory-bound.md:32-45](), [wiki/patterns/compute-bound.md:12-32]()

---

## 8.1 Compute-Side Patterns

Compute-side patterns address scenarios where the GPU's arithmetic units (Tensor Cores or CUDA Cores) are under-utilized or stalled.

### Low SM Utilization & Tail Effect
Low SM utilization occurs when SMs remain idle during kernel execution, often due to a "Tail Effect" where the final wave of work does not fill all available SMs [wiki/patterns/low-sm-utilization.md:12-21](). On Blackwell B200 (142 SMs), a problem with 150 tiles would traditionally take two waves, leaving 134 SMs idle in the second wave [wiki/patterns/tail-effect.md:32-39]().
*   **Key Mitigations:** Cluster Launch Control (CLC) for hardware-managed dynamic scheduling and Persistent Kernels to eliminate wave boundaries [wiki/patterns/tail-effect.md:23-29]().
*   **For details, see [Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)](#8.1).**

### Compute-Bound & Pipeline Stalls
A kernel is compute-bound when it cannot reach peak FLOPS despite sufficient work. This is often caused by pipeline bubbles (MMA waiting for TMA data) or non-matmul overhead like Softmax [wiki/patterns/compute-bound.md:12-22]().
*   **Key Mitigations:** Warp Specialization (dedicating warps to TMA/MMA roles), 2-SM Cooperative MMA to double tile size, and software-emulated transcendentals (e.g., Cody-Waite `exp`) to bypass SFU bottlenecks [wiki/patterns/compute-bound.md:24-41]().
*   **For details, see [Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)](#8.1).**

**Sources:** [wiki/patterns/low-sm-utilization.md:1-43](), [wiki/patterns/tail-effect.md:1-45](), [wiki/patterns/compute-bound.md:1-48]()

---

## 8.2 Memory-Side Patterns

Memory-side patterns address bottlenecks related to data movement, register constraints, and workload distribution in Mixture-of-Experts (MoE) models.

### Memory Bandwidth Bound
Common in GEMV or small-batch decode, these kernels are limited by DRAM or L2 throughput. Arithmetic intensity is below the "roofline knee" [wiki/patterns/memory-bound.md:12-21]().
*   **Key Mitigations:** 128/256-bit vectorized loads, L1 cache policy tuning (e.g., `evict_first` for streaming data), and TMA multicast to share data across SM clusters [wiki/patterns/memory-bound.md:23-31]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

### Register Pressure & Low Occupancy
High register usage per thread limits the number of active warps (occupancy), leading to stalls. On Hopper, large MMA accumulators often consume over 128 registers per thread [wiki/patterns/register-pressure.md:12-21]().
*   **Key Mitigations:** Offloading accumulators to Blackwell's Tensor Memory (TMEM), which provides 256KB of dedicated storage per SM and can reduce register pressure from ~254 down to ~20 registers [wiki/patterns/register-pressure.md:23-42]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

### MoE Load Imbalance
Specific to Mixture-of-Experts, this occurs when certain "expert" kernels receive significantly more tokens than others, leading to long-tail execution times [sources/prs/sglang/PR-5626.md:12-23]().
*   **Key Mitigations:** Grouped GEMM for variable-sized experts and dynamic token dispatching [sources/prs/sglang/PR-5626.md:31-36]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

**Sources:** [wiki/patterns/memory-bound.md:1-51](), [wiki/patterns/register-pressure.md:1-48](), [sources/prs/sglang/PR-5626.md:1-63]()

---

## Pattern Summary Table

| Pattern | Primary Symptom | Key Hardware Feature | Key Technique |
| :--- | :--- | :--- | :--- |
| **Tail Effect** | Idle SMs at end of kernel | [CLC](../hardware/clc.md) | [Persistent Kernels](../techniques/persistent-kernels.md) |
| **Compute-Bound** | Low Tensor Core % | [2-SM Cooperative](../hardware/2sm-cooperative.md) | [Warp Specialization](../techniques/warp-specialization.md) |
| **Memory-Bound** | High DRAM Throughput | [TMA](../hardware/tma.md) | [Vectorized Loads](../techniques/vectorized-loads.md) |
| **Register Pressure** | Register Spilling | [TMEM](../hardware/tmem.md) | [Register-to-TMEM Migration](../migration/register-to-tmem.md) |

**Sources:** [wiki/patterns/tail-effect.md:24-28](), [wiki/patterns/compute-bound.md:25-31](), [wiki/patterns/memory-bound.md:24-30](), [wiki/patterns/register-pressure.md:24-28]()

---

