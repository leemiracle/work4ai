<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 7 Migration Guides (Hopper → Blackwell) · fetched 2026-11-22 -->

# Migration Guides (Hopper → Blackwell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This section provides high-level overviews of the primary architectural shifts required when porting high-performance kernels from the NVIDIA Hopper (SM90) architecture to the Blackwell (SM100) architecture. The migration is characterized by a move from warpgroup-coordinated register operations to single-thread-issued operations using dedicated Tensor Memory (TMEM).

### Architectural Shift Overview

The transition from Hopper to Blackwell represents a fundamental change in the GPU's execution model for matrix operations. While Hopper introduced `wgmma` to coordinate 128 threads for a single MMA instruction, Blackwell's `tcgen05` (Tensor Core Generation 05) returns to a single-thread issuance model, offloading the coordination and storage to hardware and TMEM [wiki/hardware/tcgen05-mma.md:21-34]().

Title: Architectural Evolution: Hopper vs. Blackwell
```mermaid
graph LR
    subgraph "Hopper (SM90)"
        H_Iss["Warpgroup Issuance (128 threads)"]
        H_Reg["Register Accumulators (High Pressure)"]
        H_Sync["wgmma.wait_group (Barrier-based)"]
        H_LD["ldmatrix (SMEM to Reg)"]
        
        H_Iss --> H_LD
        H_LD --> H_Reg
        H_Reg --> H_Sync
    end

    subgraph "Blackwell (SM100)"
        B_Iss["Single Thread Issuance"]
        B_TMEM["Tensor Memory (TMEM) Accumulators"]
        B_Fence["tcgen05.fence (Async Fence)"]
        B_Direct["Direct SMEM Access (No ldmatrix)"]
        
        B_Iss --> B_Direct
        B_Direct --> B_TMEM
        B_TMEM --> B_Fence
    end

    H_Iss -. "Migration" .-> B_Iss
    H_Reg -. "Migration" .-> B_TMEM
```
Sources: [wiki/hardware/tcgen05-mma.md:21-34](), [wiki/migration/wgmma-to-tcgen05.md:18-26]()

---

### [7.1] wgmma → tcgen05 Migration

The migration from `wgmma.mma_async` to `tcgen05.mma` is the most significant change for compute-bound kernels [wiki/migration/wgmma-to-tcgen05.md:18-20](). Key changes include:

*   **Issuing Model**: Moving from a 128-thread warpgroup requirement to a single thread (typically `lane 0` of `warp 0`) issuing the instruction [wiki/hardware/tcgen05-mma.md:71-78]().
*   **Direct SMEM Access**: Blackwell eliminates the need for `ldmatrix` instructions; the `tcgen05.mma` instruction reads operands directly from Shared Memory (SMEM) using 64-bit descriptors [wiki/migration/wgmma-to-tcgen05.md:205-210]().
*   **128-Byte Swizzling**: Unlike Hopper's 64-byte swizzling, Blackwell's `tcgen05` requires mandatory 128-byte SMEM swizzling (`CU_TENSOR_MAP_SWIZZLE_128B`) to match the hardware's access patterns [wiki/migration/wgmma-to-tcgen05.md:33-33]().
*   **Synchronization**: Replacing `wgmma.wait_group` with `tcgen05.fence::before_thread_sync` to ensure MMA results are visible in TMEM before the epilogue begins [wiki/hardware/tcgen05-mma.md:166-176]().

For a detailed step-by-step guide and side-by-side code comparisons, see **[wgmma → tcgen05 Migration](#7.1)** (link to child page).

Sources: [wiki/hardware/tcgen05-mma.md:71-78](), [wiki/hardware/tcgen05-mma.md:166-176](), [wiki/migration/wgmma-to-tcgen05.md:18-40]()

---

### [7.2] Register Accumulators → TMEM Migration

On Hopper, the large register footprint required for MMA accumulators (e.g., 128 registers per thread for a 64x256 tile) often limited occupancy to 1 or 2 CTAs per SM [wiki/migration/register-to-tmem.md:27-46](). Blackwell solves this by introducing **Tensor Memory (TMEM)**.

*   **TMEM Capacity**: Each SM provides 256KB of TMEM, organized as 128 rows (mapped to warp lanes) and 512 columns (32-bit elements) [wiki/hardware/tmem.md:22-32]().
*   **Explicit Management**: TMEM must be explicitly allocated using `tcgen05.alloc` and deallocated using `tcgen05.dealloc` [wiki/hardware/tmem.md:67-68](). Failure to deallocate results in memory leaks and kernel hangs [wiki/hardware/tmem.md:114-114]().
*   **Register Relief**: By offloading accumulators to TMEM, the register budget per thread drops from ~174 to ~29, significantly improving occupancy and providing headroom for complex epilogues (bias, activations, quantization) [wiki/migration/register-to-tmem.md:77-96]().

For details on the TMEM lifecycle, column addressing, and occupancy improvements, see **[Register Accumulators → TMEM Migration](#7.2)** (link to child page).

Title: TMEM Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Global Memory"
        GMEM["GMEM (Data)"]
    end

    subgraph "Shared Memory (SMEM)"
        TMA_Desc["CUtensorMap (128B Swizzle)"]
        SMEM_Buf["SMEM Buffers"]
    end

    subgraph "Tensor Memory (TMEM)"
        TMEM_Alloc["tcgen05.alloc"]
        TMEM_Acc["TMEM Accumulator (256KB)"]
        TMEM_Dealloc["tcgen05.dealloc"]
    end

    subgraph "Registers"
        Reg_Epilogue["Epilogue Regs (Low Pressure)"]
    end

    GMEM -- "cp.async.bulk.tensor" --> SMEM_Buf
    SMEM_Buf -- "tcgen05.mma (desc_a, desc_b)" --> TMEM_Acc
    TMEM_Acc -- "tcgen05.ld" --> Reg_Epilogue
    Reg_Epilogue -- "STG" --> GMEM
    
    TMEM_Alloc -. "Lifecycle" .-> TMEM_Acc
    TMEM_Acc -. "Lifecycle" .-> TMEM_Dealloc
```
Sources: [wiki/hardware/tmem.md:22-32](), [wiki/hardware/tmem.md:67-114](), [wiki/migration/register-to-tmem.md:144-161](), [wiki/languages/ptx-sm100.md:20-43]()

---

### Key Instruction Mapping Reference

| Feature | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **MMA Instruction** | `wgmma.mma_async` | `tcgen05.mma` |
| **Accumulator Location** | Registers | TMEM |
| **Issuance Scope** | Warpgroup (128 threads) | Single Thread |
| **Operand Source** | SMEM / Registers | SMEM Only |
| **SMEM Swizzle** | 64-byte | 128-byte (Mandatory) |
| **Sync Primitive** | `wgmma.wait_group` | `tcgen05.fence` |
| **TMEM Management** | N/A | `tcgen05.alloc` / `dealloc` |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/migration/wgmma-to-tcgen05.md:18-25]()

---

