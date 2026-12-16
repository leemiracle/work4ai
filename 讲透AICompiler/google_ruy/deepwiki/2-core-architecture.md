<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_common.h](ruy/kernel_common.h)
- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/trmul_params.h](ruy/trmul_params.h)
- [ruy/validate.h](ruy/validate.h)

</details>



Ruy is structured as a three-layer pipeline designed to balance high-performance template dispatch with a non-templated, maintainable "middle-end." The architecture moves from user-facing templated types to internal type-erased structures, and finally back to optimized, type-specific hardware kernels.

### High-Level Pipeline

The execution of a `ruy::Mul` call flows through the following stages:

1.  **Front-End**: Validates inputs, transposes the Left-Hand Side (LHS) matrix to convert the operation from a Matrix Multiplication (`Mul`) to a Transposed Matrix Multiplication (`TrMul`), and performs type-erasure.
2.  **Middle-End**: Manages complex logic that does not depend on specific scalar types, such as multi-threading orchestration, work-stealing, and cache-friendly tiling (Block Maps).
3.  **Back-End**: Executes the actual data-shuffling (Packing) and compute-intensive inner loops (Kernels).

### The Three-Layer Pipeline

The following diagram illustrates the flow from the public API through the architectural layers and the transition between templated and type-erased code.

**Ruy Execution Flow**
```mermaid
graph TD
    subgraph "Front-End (Templated)"
        A["ruy::Mul"] --> B["MulFrontEnd"]
        B --> C["Validate"]
        C --> D["CreateTrMulParams"]
    end

    subgraph "Middle-End (Type-Erased)"
        D --> E["TrMul"]
        E --> F["TrMulTask (Thread Pool)"]
    end

    subgraph "Back-End (Type-Specific)"
        F --> G["RunPack (Packing)"]
        F --> H["RunKernel (Compute)"]
    end

    style D stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [ruy/mat.h:50-73](), [ruy/frontend.h:16-25]()

---

### Type-Erasure Strategy

Ruy uses type-erasure to minimize code bloat in the middle-end. While the entry point `ruy::Mul` is heavily templated to support various scalar types (e.g., `float`, `int8_t`, `uint8_t`), the middle-end (`trmul.cc`) operates on type-erased structures.

| Layer | Matrix Type | Description |
| :--- | :--- | :--- |
| **Public API** | `Matrix<T>` | Simple, user-facing class. Does not own data. [ruy/matrix.h:132-133]() |
| **Front-End** | `Mat<T>` | Internal templated counterpart to `Matrix`. [ruy/mat.h:124-130]() |
| **Middle-End** | `EMat`, `PEMat` | "E" for Erased. Stores `void*` and a runtime `Type` enum. [ruy/mat.h:26-39]() |
| **Back-End** | `PMat<T>` | "P" for Packed. Templated for kernel/packer consumption. [ruy/mat.h:37-38]() |

The transition occurs in `CreateTrMulParams`, which packages the templated information into `TrMulParams` using function pointers (`RunPackFn*`, `RunKernelFn*`) to "un-erase" the types when the back-end is reached.

Sources: [ruy/mat.h:16-88](), [ruy/trmul_params.h:61-90]()

---

### Layer Overview

#### 1. Public API & Data Types
The user interacts with `ruy::Matrix<T>` and `ruy::MulParams`. Ruy matrices are essentially wrappers around raw pointers with layout information. `ruy::MulParams` carries neural-network-specific metadata like bias vectors and quantization multipliers.
*   For details, see [Public API & Data Types](#2.1).

#### 2. Front-End: Parameter Validation & TrMulParams Creation
The front-end performs early validation via `Validate` [ruy/validate.h:80-83](). It then calls `CreateTrMulParams`, which selects the optimal hardware `Path` (e.g., NEON, AVX-512) and populates the `TrMulParams` structure with the correct function pointers for packing and kernels [ruy/create_trmul_params.h:122-144]().
*   For details, see [Front-End: Parameter Validation & TrMulParams Creation](#2.2).

#### 3. Middle-End: TrMul Scheduling & Block Map
The `TrMul` function orchestrates the multi-threaded execution. It divides the output matrix into a grid of blocks. Each block is processed by a `TrMulTask`, which handles the "just-in-time" packing of the LHS and RHS tiles before invoking the compute kernel [ruy/trmul_params.h:64-70]().
*   For details, see [Middle-End: TrMul Scheduling & Block Map](#2.3).

#### 4. Context & Runtime State Management
The `ruy::Context` object (and its internal `Ctx` implementation) holds persistent resources like the thread pool, allocators, and hardware detection results. It is essential for performance as it allows ruy to reuse resources across multiple `Mul` calls.
*   For details, see [Context & Runtime State Management](#2.4).

---

### Data Flow: From Entry Point to Kernel

The following diagram maps specific code entities to the flow of data during a matrix multiplication.

**Entity Mapping and Data Flow**
```mermaid
graph LR
    User["Matrix&lt;T&gt;"] -- "ToInternal()" --> MatT["Mat&lt;Scalar&gt;"]
    MatT -- "CreateTrMulParams" --> TrMulP["TrMulParams"]
    
    subgraph "TrMulParams Entity [ruy/trmul_params.h]"
        TrMulP --> EMat["EMat (src/dst)"]
        TrMulP --> PEMat["PEMat (packed)"]
        TrMulP --> RunK["run_kernel (Fn Pointer)"]
        TrMulP --> RunP["run_pack (Fn Pointer)"]
    end
    
    RunP -- "Un-erases to" --> PackT["RunPack&lt;Path, ...&gt;"]
    RunK -- "Un-erases to" --> KernelT["RunKernel&lt;KernelType&gt;::Run"]
```
Sources: [ruy/ruy.h:36-48](), [ruy/create_trmul_params.h:122-144](), [ruy/kernel.h:59-70]()

### Quantization Logic
For integer operations, Ruy applies multipliers and shifts within the kernel. The reference logic is defined in `ApplyMultiplier` [ruy/apply_multiplier.h:41-43](), which handles fixed-point rescaling for quantized values. This logic is typically baked into the assembly kernels for performance.

Sources: [ruy/kernel_common.h:132-197](), [ruy/apply_multiplier.h:68-79]()

---

