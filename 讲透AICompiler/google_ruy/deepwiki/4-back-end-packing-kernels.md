<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 4 Back-End: Packing & Kernels · fetched 2026-11-17 -->

# Back-End: Packing & Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/kernel_common.h](ruy/kernel_common.h)
- [ruy/pack.h](ruy/pack.h)
- [ruy/pack_arm.h](ruy/pack_arm.h)
- [ruy/pack_common.h](ruy/pack_common.h)
- [ruy/pack_x86.h](ruy/pack_x86.h)
- [ruy/trmul_params.h](ruy/trmul_params.h)

</details>



The ruy back-end is responsible for the heavy lifting of matrix multiplication. It follows a two-phase execution model: **Packing**, where source matrices are reordered into cache-friendly and SIMD-optimized layouts, and **Kernel Execution**, where the actual multiply-accumulate operations occur. This architecture allows ruy to abstract away hardware-specific details while maintaining high performance across different CPU architectures.

## Overview of the Back-End Pipeline

The back-end operates on type-erased matrices (`EMat`, `PEMat`) and is dispatched via function pointers stored in `TrMulParams` [ruy/trmul_params.h:61-90]().

### The Two-Phase Execution
1.  **Packing Phase**: Reorders data from the source matrix (`src`) into a packed matrix (`packed_matrix`). This phase also handles quantization-related tasks like computing row/column sums [ruy/pack.h:16-27]().
2.  **Kernel Phase**: Consumes the packed buffers to produce the destination matrix (`dst`). The kernel is the innermost loop of the GEMM, typically implemented in hand-optimized assembly or SIMD intrinsics [ruy/kernel_common.h:38-40]().

### Relationship between Entities
The following diagram illustrates how the core back-end types interact during a `ruy::Mul` execution.

**Back-End Data Flow and Entities**
```mermaid
graph TD
    subgraph "Source Space"
        EMat["EMat (Type-Erased Source)"]
    end

    subgraph "Packing Phase"
        RunPackFn["RunPackFn (Function Pointer)"]
        PackImpl["PackImpl&lt;Path, Layout, ...&gt;"]
        PEMat["PEMat (Type-Erased Packed)"]
        Sums["Sums (Quantization Offsets)"]
    end

    subgraph "Kernel Phase"
        RunKernelFn["RunKernelFn (Function Pointer)"]
        KernelParams["KernelParams (Arch-Specific)"]
        Dst["EMat (Destination)"]
    end

    EMat --> RunPackFn
    RunPackFn --> PackImpl
    PackImpl --> PEMat
    PackImpl --> Sums
    PEMat --> RunKernelFn
    Sums --> RunKernelFn
    RunKernelFn --> KernelParams
    KernelParams --> Dst
```
**Sources:** [ruy/trmul_params.h:29-32](), [ruy/pack.h:105-132](), [ruy/kernel_common.h:95-130]()

---

## Packing: Data Reordering & Sums

Packing is the process of transforming a matrix into a layout that maximizes SIMD efficiency. While it adds $O(N^2)$ overhead, it is amortized by the $O(N^3)$ work of the kernel [ruy/pack.h:29-41]().

### Key Functions and Types
-   **`RunPack`**: The main entry point that dispatches to specific `PackImpl` specializations based on the `Path` and matrix `Order` [ruy/pack.h:135-151]().
-   **`PackImpl`**: A template struct specialized for different hardware paths. It handles both `kColMajor` and `kRowMajor` sources [ruy/pack.h:105-107]().
-   **`Sums`**: During packing, ruy calculates the sum of elements along the depth dimension, which is required for non-symmetric quantization [ruy/pack.h:26-27]().

For detailed information on layout types (`PMatLayout`), shared utilities, and on-the-fly transposition, see **[Packing: Layouts, Common Logic & Pack Headers](#4.1)**.

**Sources:** [ruy/pack.h:16-81](), [ruy/pack_common.h:60-62]()

---

## Kernels: The Inner Loop

The kernel is the performance-critical core of ruy. It reads from the packed buffers (LHS and RHS) and writes to the destination matrix.

### Kernel Abstraction
Ruy uses a unified `KernelParams` structure (e.g., `KernelParams8bit`) to pass all necessary data to the kernel, including base pointers, strides, quantization parameters (zero points, multipliers), and clamping ranges [ruy/kernel_common.h:95-130]().

### Kernel Dispatch Logic
```mermaid
graph LR
    TrMulParams["TrMulParams"] -- "Calls" --> RunKernelFn["RunKernelFn"]
    RunKernelFn -- "Instantiates" --> KernelParams["KernelParams8bit/Float"]
    KernelParams -- "Passed to" --> ArchKernel["Architecture-Specific Kernel"]

    subgraph "Implementations"
        ArchKernel --> Neon["ARM Neon Assembly"]
        ArchKernel --> Avx["x86 AVX/AVX-512"]
        ArchKernel --> Cpp["Standard C++ Fallback"]
    end
```
**Sources:** [ruy/trmul_params.h:67-70](), [ruy/kernel_common.h:42-50](), [ruy/kernel_common.h:132-138]()

### Platform-Specific Implementations

#### ARM (NEON & Dotprod)
Ruy provides highly optimized assembly kernels for ARMv7 and ARMv8. These include specializations for different microarchitectures (like "A55-ish" cores) and support for the `dotprod` instruction which significantly accelerates 8-bit integer multiplication.
For details, see **[ARM Kernels & Packing (NEON / Dotprod)](#4.2)**.

#### x86 (AVX, AVX2, AVX-512)
On x86, ruy leverages SIMD intrinsics and specialized templates to target AVX, AVX2-FMA, and AVX-512 instruction sets. It includes a sophisticated "polyfill" layer for consistent behavior across compiler versions.
For details, see **[x86 Kernels & Packing (AVX / AVX2-FMA / AVX-512)](#4.3)**.

---

## Shared Back-End Utilities

The back-end relies on several shared templates and macros to maintain ODR (One Definition Rule) safety and code reuse:
-   **`RUY_INHERIT_PACK`**: Allows a hardware path to inherit packing logic from a more general path (e.g., `kAvx2Fma` inheriting from `kAvx`) [ruy/pack_x86.h:37-39]().
-   **`RUY_INHERIT_KERNEL`**: Similar to packing, allows kernel inheritance across paths [ruy/kernel_common.h:42-50]().
-   **`SymmetricZeroPoint`**: A utility to determine the zero point for different data types during packing [ruy/pack_common.h:37-45]().

**Sources:** [ruy/pack_common.h:64-69](), [ruy/pack_x86.h:37-39](), [ruy/kernel_common.h:42-50]()

---

