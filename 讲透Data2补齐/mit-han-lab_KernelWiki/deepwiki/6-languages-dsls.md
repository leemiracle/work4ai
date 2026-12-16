<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 6 Languages & DSLs · fetched 2026-11-22 -->

# Languages & DSLs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml](artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [data/tool-versions.yaml](data/tool-versions.yaml)
- [data/triton-3.6-evidence.md](data/triton-3.6-evidence.md)
- [data/version-claims.yaml](data/version-claims.yaml)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/cute-dsl.md](wiki/languages/cute-dsl.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/languages/triton-blackwell.md](wiki/languages/triton-blackwell.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This section provides an overview of the primary programming interfaces used for developing and optimizing kernels on the NVIDIA Blackwell (SM100) architecture. Blackwell introduces significant architectural shifts—most notably the transition from register-based accumulation to **Tensor Memory (TMEM)** and the introduction of **Tensor Core Generation 05 (tcgen05)** instructions.

The development ecosystem for Blackwell is tiered by abstraction level, ranging from high-level Python-native DSLs to low-level inline PTX assembly.

### Language Landscape Overview

The following diagram maps the relationship between high-level user code and the hardware-specific entities they control on Blackwell.

**Bridge: Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Python-Native Tiling"]
        B["Kernel Pipelining"]
        C["Hardware Acceleration"]
        D["Memory Management"]
    end

    subgraph "Code Entity Space"
        A --> E["@cute_kernel"]
        A --> F["make_tma_copy"]
        B --> G["mbarrier.arrive.expect_tx"]
        C --> H["tcgen05.mma.cta_group::1"]
        D --> I["tcgen05.alloc.cta_group::1"]
        D --> J["make_tmem_ptr"]
    end

    subgraph "Implementation Layer"
        E -.-> K["CuTe DSL"]
        F -.-> K
        G -.-> L["CUDA C++ / PTX"]
        H -.-> L
        I -.-> L
        J -.-> K
    end
```
Sources: [wiki/languages/cute-dsl.md:13-87](), [wiki/languages/cuda-cpp.md:18-90](), [wiki/languages/ptx-sm100.md:17-43]()

---

## 6.1 CuTe DSL
CuTe (CUDA Templates) DSL is the primary abstraction layer in **CUTLASS 4.5.0** for Blackwell. It allows developers to write kernels in a Python-native environment while maintaining C++-level performance.

*   **Key Features**: Includes `SM100_MMA` atoms for BF16/FP16 and `SM100_TMA_LOAD_2D` for bulk data movement.
*   **TMEM Management**: Uses `make_tmem_ptr` and `alloc_tmem` to manage the 256KB per-SM Tensor Memory.
*   **Performance**: Achieved 1605 TFLOPS in FlashAttention-4 with 20-30× faster compilation times compared to traditional C++ templates.

For details, see [CuTe DSL](#6.1).

Sources: [wiki/languages/cute-dsl.md:13-29](), [wiki/languages/cute-dsl.md:89-96]()

---

## 6.2 CUDA C++ & PTX (SM100)
For maximum control, developers use CUDA C++ with inline PTX. This is required for manual management of the new Blackwell instruction set.

*   **tcgen05 Instructions**: Direct access to `tcgen05.mma`, `tcgen05.alloc`, and `tcgen05.cp` for SMEM-to-TMEM copies.
*   **Synchronization**: Mandatory use of `tcgen05.fence` and `mbarrier` primitives to coordinate between asynchronous TMA loads and MMA compute.
*   **Cluster Control**: Direct use of `clusterlaunchcontrol.try_cancel` for persistent kernel scheduling.

For details, see [CUDA C++ & PTX (SM100)](#6.2).

Sources: [wiki/languages/cuda-cpp.md:18-63](), [wiki/languages/ptx-sm100.md:17-43](), [wiki/languages/ptx-sm100.md:68-74]()

---

## 6.3 Triton on Blackwell (3.6+)
Triton 3.6+ introduces native support for Blackwell, moving away from the Hopper-era `wgmma` lowering.

*   **Native Lowering**: `tl.dot` now lowers to `tcgen05` + TMEM when `warp_specialize=True` is used.
*   **New Dialects**: Introduction of `ttng.tc_gen5_mma` and `tl.dot_scaled` for hardware-accelerated NVFP4/MXFP formats.
*   **Routing**: While Triton is ideal for rapid prototyping and memory-bound kernels (e.g., GatedDeltaNet), CuTe/CUTLASS remains the preferred path for peak-performance compute-bound matmuls.

For details, see [Triton on Blackwell (3.6+)](#6.3).

Sources: [wiki/languages/triton-blackwell.md:21-35](), [data/triton-3.6-evidence.md:8-32]()

---

### Language Selection Matrix

The following table summarizes the trade-offs between the primary Blackwell development paths.

| Feature | CuTe DSL (Python) | CUDA C++ / PTX | Triton 3.6+ |
| :--- | :--- | :--- | :--- |
| **Primary Use Case** | Production Matmul/Attention | Low-level optimization | Prototyping/Memory-bound |
| **MMA Interface** | `SM100_MMA` Atoms | `tcgen05.mma` (Inline) | `tl.dot` / `tl.dot_scaled` |
| **Accumulator** | TMEM (via Layouts) | TMEM (via Address) | TMEM (Implicit/Token) |
| **Complexity** | Medium | High | Low |
| **Compilation** | Very Fast | Slow | Fast |

**Lowering Path and Hardware Association**
```mermaid
graph LR
    subgraph "High-Level Frontend"
        Triton["Triton 3.6+"]
        CuTe["CuTe DSL"]
    end

    subgraph "Instruction / IR Layer"
        Triton -- "tl.dot_scaled" --> MMA_Scaled["ttng.tc_gen5_mma_scaled"]
        CuTe -- "make_tma_copy" --> TMA_Desc["cp.async.bulk.tensor"]
        C_CPP["CUDA C++"] -- "asm volatile" --> PTX_MMA["tcgen05.mma.cta_group::1"]
    end

    subgraph "SM100 Hardware"
        MMA_Scaled --> TMEM["Tensor Memory (256KB)"]
        PTX_MMA --> TMEM
        TMA_Desc --> SMEM["Shared Memory"]
    end
```
Sources: [wiki/languages/triton-blackwell.md:36-52](), [wiki/languages/cute-dsl.md:31-58](), [wiki/hardware/tmem.md:20-32]()

---

### Key Code Entities Summary

| Symbol | Definition Path | Role |
| :--- | :--- | :--- |
| `tcgen05.mma` | [wiki/hardware/tcgen05-mma.md:18-22]() | Blackwell's core Tensor Core Generation 05 instruction. |
| `tcgen05.alloc` | [wiki/hardware/tmem.md:69-90]() | PTX instruction to allocate columns in TMEM. |
| `SM100_MMA_F16BF16_SS` | [wiki/languages/cute-dsl.md:19-29]() | CuTe-DSL atom for single-SM half-precision MMA. |
| `tl.dot_scaled` | [wiki/languages/triton-blackwell.md:29-30]() | Triton frontend op for Blackwell block-scaled formats (NVFP4). |
| `tcgen05.fence` | [wiki/hardware/tcgen05-mma.md:162-186]() | Mandatory synchronization between MMA and TMEM access. |

Sources: [wiki/hardware/tcgen05-mma.md:18-22](), [wiki/hardware/tmem.md:69-90](), [wiki/languages/cute-dsl.md:19-29](), [wiki/languages/triton-blackwell.md:29-30](), [wiki/hardware/tcgen05-mma.md:162-186]()

---

