<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 9 Quantization Mathematics · fetched 2026-11-17 -->

# Quantization Mathematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_arm.h](ruy/kernel_arm.h)
- [ruy/kernel_arm32.cc](ruy/kernel_arm32.cc)
- [ruy/kernel_arm64.cc](ruy/kernel_arm64.cc)
- [ruy/kernel_avx.cc](ruy/kernel_avx.cc)
- [ruy/kernel_avx2_fma.cc](ruy/kernel_avx2_fma.cc)
- [ruy/kernel_avx512.cc](ruy/kernel_avx512.cc)
- [ruy/kernel_x86.h](ruy/kernel_x86.h)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/pack_arm.cc](ruy/pack_arm.cc)

</details>



Ruy implements an integer quantization model designed to map high-precision dot-product results into lower-precision destination types. This model is primarily used for `int8` or `uint8` matrix multiplication, where 32-bit accumulators are rescaled using fixed-point multipliers and exponents before being clamped to the destination range.

## Overview of the Quantization Model

Ruy's quantization arithmetic follows the "asymmetric" model where a real value $r$ is represented by a quantized value $q$ as:
$r = S(q - Z)$
where $S$ is the scale (float) and $Z$ is the zero-point (integer).

In a matrix multiplication $C = A \times B$, the accumulation of $A_{ik} \times B_{kj}$ results in a 32-bit signed integer (`int32`). Ruy then applies a transformation to these accumulators to produce the final `DstScalar` values.

### The Transformation Pipeline
1.  **Dot Product**: Compute raw `int32` sum of products.
2.  **Zero-point Adjustment**: Subtract terms involving $Z_{lhs}$ and $Z_{rhs}$ (handled during packing or in the kernel).
3.  **Bias Addition**: Add a 32-bit bias vector.
4.  **Rescaling**: Multiply by a fixed-point multiplier and shift by an exponent.
5.  **Clamping**: Restrict the result to the range $[clamp\_min, clamp\_max]$.
6.  **Cast**: Convert to the final `DstScalar` type (e.g., `int8`).

### Quantization vs. Natural Language
The following diagram bridges the mathematical concepts to the specific code entities in ruy.

**Diagram: Quantization Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Math"
        M_Scale["Scale (S1 * S2 / S3)"]
        M_ZP["Zero Point (Z)"]
        M_Bias["Bias Vector"]
        M_Clamp["Activation Range"]
    end

    subgraph "Code Entity Space (ruy::MulParams)"
        C_Fixed["multiplier_fixedpoint()"]
        C_Exp["multiplier_exponent()"]
        C_ZP["ruy::Matrix::zero_point"]
        C_Bias["bias()"]
        C_Min["clamp_min()"]
        C_Max["clamp_max()"]
    end

    M_Scale --> C_Fixed
    M_Scale --> C_Exp
    M_ZP --> C_ZP
    M_Bias --> C_Bias
    M_Clamp --> C_Min
    M_Clamp --> C_Max
```
Sources: [ruy/mul_params.h:98-156](), [ruy/mat.h:26-50]()

## Key Components

### MulParams & Quantization Parameters
The `ruy::MulParams` class is the central repository for quantization metadata. It defines how the `int32` accumulators are transformed. It supports two main modes:
*   **Per-tensor**: A single multiplier and exponent for the entire operation.
*   **Per-channel**: Separate multipliers and exponents for each "channel" (either row or column of the destination).

For details, see [MulParams & Quantization Parameters](#9.1).

### Fixed-Point Rescaling
Instead of using floating-point multiplication, ruy uses a fixed-point approach to ensure deterministic behavior across different hardware. This involves a `multiplier_fixedpoint` (representing a mantissa in the range $[ApplyMultiplier & Fixed-Point Rescaling](#9.2).

## Implementation Flow

The quantization logic is distributed between the **Packing** stage and the **Kernel** stage.

**Diagram: Quantization Data Flow**
```mermaid
graph LR
    subgraph "Packing Phase"
        P_LHS["Pack8bitColMajor"]
        P_Sums["Compute sums of rows/cols"]
    end

    subgraph "Kernel Phase (e.g., Kernel8bitAvx512)"
        K_Acc["Accumulate Prod"]
        K_ZP["Apply Zero Points"]
        K_Bias["Add Bias"]
        K_Scale["Apply Multiplier"]
        K_Clamp["Clamp & Cast"]
    end

    P_Sums --> K_ZP
    K_Acc --> K_ZP
    K_ZP --> K_Bias
    K_Bias --> K_Scale
    K_Scale --> K_Clamp
```

### Zero-Point Arithmetic in Kernels
Kernels must account for non-zero `zero_point` values in the source matrices. The expanded form of $(A_i - Z_a)(B_j - Z_b)$ results in four terms:
1.  $\sum A_i B_j$ (The core dot product)
2.  $-Z_b \sum A_i$ (LHS sums)
3.  $-Z_a \sum B_j$ (RHS sums)
4.  $Depth \times Z_a \times Z_b$

Ruy's packing routines compute the "sums" terms (LHS/RHS sums) ahead of time so the kernel only needs to perform a few additions per result.

Sources: [ruy/kernel_avx512.cc:77-140](), [ruy/pack_arm.cc:34-121](), [ruy/create_trmul_params.h:57-72]()

## Normative Status
Ruy's CPU backends (x86 and ARM) conform bit-exactly to the reference fixed-point rescaling. However, the documentation notes that strict bit-exactness can hinder performance on certain architectures (like Cortex-M or specific hardware accelerators) that might prefer different rounding modes or internal precision (e.g., `bfloat16` or `float16`).

Sources: [ruy/mul_params.h:65-97]()

---

