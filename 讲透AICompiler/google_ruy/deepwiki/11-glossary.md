<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/BUILD](ruy/BUILD)
- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_arm.h](ruy/kernel_arm.h)
- [ruy/kernel_arm32.cc](ruy/kernel_arm32.cc)
- [ruy/kernel_arm64.cc](ruy/kernel_arm64.cc)
- [ruy/kernel_avx.cc](ruy/kernel_avx.cc)
- [ruy/kernel_avx2_fma.cc](ruy/kernel_avx2_fma.cc)
- [ruy/kernel_avx512.cc](ruy/kernel_avx512.cc)
- [ruy/kernel_x86.h](ruy/kernel_x86.h)
- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/pack_arm.cc](ruy/pack_arm.cc)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/test.h](ruy/test.h)
- [ruy/trmul.cc](ruy/trmul.cc)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the ruy library. It serves as a technical reference for engineers to map natural language concepts to specific code entities and implementation details.

## Core Architectural Terms

### Matrix Types (Mat, EMat, PMat, PEMat)
Ruy uses a specific naming convention for its internal matrix representations to distinguish between templated, type-erased, and packed states.

| Prefix | Meaning | Description |
| :--- | :--- | :--- |
| **Matrix** | User-facing | The public `ruy::Matrix<T>` type [ruy/matrix.h:30-35](). |
| **Mat** | Internal Templated | Internal counterpart to `Matrix<T>`, used in the front-end and back-end [ruy/mat.h:124-130](). |
| **EMat** | Type-Erased | "E" for Erased. Stores `void*` and a runtime type enum. Used in the middle-end [ruy/mat.h:26-29](). |
| **PMat** | Packed Templated | "P" for Packed. Represents a matrix reordered for SIMD efficiency [ruy/mat.h:30-31](). |
| **PEMat** | Packed Type-Erased | A type-erased version of a packed matrix [ruy/mat.h:38-38](). |

**Sources:** [ruy/mat.h:16-89]()

### Path
A `ruy::Path` is a bitfield enum representing a specific hardware instruction set or implementation strategy (e.g., `kNeon`, `kAvx512`, `kStandardCpp`). Ruy selects the "most significant" path at runtime based on both compiled-in support and CPU detection [ruy/ctx.cc:175-178]().

**Sources:** [ruy/path.h:21-45](), [ruy/ctx.cc:94-146]()

### Tuning
A `ruy::Tuning` enum (e.g., `kGeneric`, `kA55ish`) provides micro-architectural hints to kernels. Unlike `Path`, which dictates the instruction set, `Tuning` dictates how those instructions are scheduled or which specific kernel variant is executed for optimal performance on a specific CPU core [ruy/trmul.cc:90-91]().

**Sources:** [ruy/tune.h:24-35](), [ruy/trmul.cc:58-75]()

---

## System Mapping: Concept to Code

The following diagram bridges the natural language concepts of ruy's execution pipeline to the specific classes and functions defined in the codebase.

### Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Front-End (Templated Space)"
        API["ruy::Mul"] -- "1. Validate & Type-Erase" --> FE["CreateTrMulParams"]
        FE -- "2. Select Path" --> Select["Ctx::SelectPath"]
    end

    subgraph "Middle-End (Type-Erased Space)"
        Select -- "3. Dispatch" --> TM["TrMul"]
        TM -- "4. Schedule" --> BM["BlockMap"]
        BM -- "5. Execute Task" --> TMT["TrMulTask::Run"]
    end

    subgraph "Back-End (SIMD Space)"
        TMT -- "6. Reorder Data" --> RP["RunPack"]
        TMT -- "7. Compute" --> RK["RunKernel"]
        RK -- "8. ISA Specific" --> K8["Kernel8bitNeon / Kernel8bitAvx512"]
    end

    API_Type["Matrix&lt;T&gt;"] -.-> API
    Params_Type["TrMulParams"] -.-> TM
    Task_Entity["Task"] -.-> TMT
```
**Sources:** [ruy/ruy.h:24-50](), [ruy/trmul.cc:58-119](), [ruy/create_trmul_params.h:120-144](), [ruy/mat.h:48-73]()

---

## Technical Glossary

### BlockMap
The `BlockMap` manages the tiling strategy for matrix multiplication. It divides the destination matrix into blocks (tiles) and determines the order in which these blocks are processed to maximize cache locality [ruy/trmul.cc:29-30](). It supports different traversal orders like linear or fractal.

**Sources:** [ruy/block_map.h:20-40](), [ruy/trmul.cc:91-104]()

### KernelLayout / FixedKernelLayout
Describes the small-scale block structure (tiling) required by a specific SIMD kernel. For example, an AVX-512 kernel might require data to be packed in $16 \times 16$ tiles to match its register width and unrolling factor [ruy/mat.h:152-170]().

**Sources:** [ruy/mat.h:152-170](), [ruy/kernel_x86.h:45-46]()

### Packing
The process of reordering source matrix data into a layout that matches the `KernelLayout`. This usually involves transposing small blocks and potentially converting data types (e.g., `uint8` to `int8`). Packing is performed by `RunPack` function pointers [ruy/create_trmul_params.h:137-140]().

**Sources:** [ruy/pack.h:25-40](), [ruy/trmul.cc:126-160]()

### SidePair
A utility container `SidePair<T>` that holds two instances of type `T`, one for the Left-Hand Side (LHS) and one for the Right-Hand Side (RHS) of the multiplication [ruy/side_pair.h:23-28]().

**Sources:** [ruy/side_pair.h:23-35]()

### TrMulParams
The central type-erased structure that carries all information needed by the middle-end (`TrMul`) to execute the operation. It includes pointers to the source matrices, destination matrix, packing functions, and the kernel function [ruy/trmul_params.h:30-60]().

**Sources:** [ruy/trmul_params.h:30-60](), [ruy/create_trmul_params.h:122-144]()

### Zero-Point
In quantized arithmetic, the `zero_point` is the value in the quantized domain that represents the real-world value $0$. Ruy handles `zero_point` offsets during packing and kernel execution to implement the affine quantization model [ruy/mul_params.h:60-75]().

**Sources:** [ruy/mul_params.h:60-80](), [ruy/kernel_avx512.cc:77-87]()

---

## Hardware Abstraction Mapping

This diagram illustrates how Ruy maps abstract hardware capabilities to concrete implementation files and macros.

```mermaid
graph LR
    subgraph "Logic"
        PD["Path Detection"]
        HB["HaveBuiltPathFor..."]
    end

    subgraph "ARM Support"
        NEON["Path::kNeon"] --> ARM_K["kernel_arm64.cc"]
        DOT["Path::kNeonDotprod"] --> ARM_K
        ARM_M["RUY_PLATFORM_NEON"]
    end

    subgraph "x86 Support"
        AVX2["Path::kAvx2Fma"] --> X86_K2["kernel_avx2_fma.cc"]
        AVX512["Path::kAvx512"] --> X86_K5["kernel_avx512.cc"]
        X86_M["RUY_PLATFORM_AVX512"]
    end

    PD --> NEON
    PD --> AVX2
    HB --> AVX512
```
**Sources:** [ruy/platform.h:87-153](), [ruy/ctx.cc:109-135](), [ruy/kernel_x86.h:32-40](), [ruy/kernel_arm.h:25-35]()