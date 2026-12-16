<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 5 Math Library · fetched 2026-11-12 -->

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/gtest/fused-src/gtest/gtest.h
- include/ozz/animation/runtime/ik_aim_job.h
- include/ozz/animation/runtime/ik_two_bone_job.h
- include/ozz/base/maths/internal/simd_math_config.h
- include/ozz/base/maths/internal/simd_math_ref-inl.h
- include/ozz/base/maths/internal/simd_math_sse-inl.h
- include/ozz/base/maths/simd_math.h
- include/ozz/base/maths/soa_float4x4.h
- src/animation/runtime/ik_aim_job.cc
- src/animation/runtime/ik_two_bone_job.cc
- src/base/maths/simd_math.cc
- test/animation/runtime/ik_aim_job_tests.cc
- test/animation/runtime/ik_two_bone_job_tests.cc
- test/base/maths/simd_float4x4_tests.cc
- test/base/maths/simd_float_math_tests.cc
- test/base/maths/simd_int_math_tests.cc

</details>



The Math Library is the mathematical foundation of the ozz-animation library, providing optimized vector and matrix operations for animation, inverse kinematics, and other core functionality. It focuses on performance through SIMD (Single Instruction, Multiple Data) instruction usage, while maintaining a clean, consistent, and cross-platform API.

For information about Inverse Kinematics specifically, see [Inverse Kinematics](#4). For animation-related math, see [Runtime Animation System](#3).

## Architecture

The Math Library is designed as a SIMD-optimized foundation with several key characteristics:

- **Platform abstraction**: Automatically detects and utilizes the best available SIMD instruction set
- **Consistent API**: Provides the same interface regardless of implementation details
- **Performance focus**: Offers both precise and estimated versions of computationally expensive operations
- **Flexible implementations**: Includes SSE/AVX optimized paths and reference implementations

```mermaid
graph TD
    subgraph "Math Library Structure"
        SimdMath["SIMD Math Interface"]
        
        subgraph "Data Types"
            SimdFloat4["SimdFloat4"]
            SimdInt4["SimdInt4"]
            Float4x4["Float4x4"]
            SoaTypes["SoA Types"]
        end
        
        subgraph "Implementation Detection"
            ConfigModule["SIMD Configuration Detection"]
            SSEImpl["SSE Implementation"]
            AVXImpl["AVX Implementation"]
            FMAImpl["FMA Implementation"]
            RefImpl["Reference Implementation"]
        end
        
        subgraph "Function Categories"
            Vector["Vector Operations"]
            Matrix["Matrix Operations"]
            Quaternion["Quaternion Operations"]
            Interpolation["Interpolation"]
            Transform["Transform Operations"]
        end
        
        ConfigModule --> SSEImpl
        ConfigModule --> AVXImpl
        ConfigModule --> FMAImpl
        ConfigModule --> RefImpl
        
        SSEImpl --> SimdMath
        AVXImpl --> SimdMath
        FMAImpl --> SimdMath
        RefImpl --> SimdMath
        
        SimdMath --> SimdFloat4
        SimdMath --> SimdInt4
        SimdFloat4 --> Float4x4
        SimdFloat4 --> SoaTypes
        
        SimdFloat4 --> Vector
        SimdFloat4 --> Matrix
        SimdFloat4 --> Quaternion
        SimdFloat4 --> Interpolation
        SimdFloat4 --> Transform
    end
```

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:31-138]()
- [src/base/maths/simd_math.cc:33-62]()
- [include/ozz/base/maths/simd_math.h:28-1077]()

## SIMD Data Types

### Core Types

The Math Library provides two primary SIMD data types:

- **SimdFloat4**: A vector of four floating-point values optimized for SIMD operations
- **SimdInt4**: A vector of four integer values optimized for SIMD operations

These types are implemented differently depending on the available hardware instructions:

```mermaid
graph LR
    subgraph "SIMD Type Implementation"
        CoreTypes["Core SIMD Types"]
        
        subgraph "SimdFloat4 Implementations"
            SSE["SSE: __m128"]
            REF["Reference: struct{float x,y,z,w}"]
        end
        
        subgraph "SimdInt4 Implementations"
            SSEInt["SSE: __m128i"]
            REFInt["Reference: struct{int x,y,z,w}"]
        end
        
        CoreTypes --> SSE
        CoreTypes --> REF
        CoreTypes --> SSEInt
        CoreTypes --> REFInt
    end
```

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:94-138]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:40-55]()

### Usage Example

```cpp
// Create SIMD vectors
SimdFloat4 v1 = simd_float4::Load(1.0f, 2.0f, 3.0f, 4.0f);
SimdFloat4 v2 = simd_float4::Load(5.0f, 6.0f, 7.0f, 8.0f);

// Perform operations
SimdFloat4 sum = v1 + v2;  // Vector addition
SimdFloat4 dot = Dot4(v1, v2);  // Dot product
```

Sources:
- [test/base/maths/simd_float_math_tests.cc:53-60]()
- [test/base/maths/simd_float_math_tests.cc:310-363]()

## SIMD Operations

The library provides a rich set of operations on SIMD vectors:

### Loading and Storing

Methods to create and access SIMD vectors:

| Function | Description |
|----------|-------------|
| `Load(x,y,z,w)` | Creates a SimdFloat4 with specified components |
| `Load1(x)` | Creates a SimdFloat4 with x replicated to all components |
| `LoadX(x)` | Creates a SimdFloat4 with x in the first component, zeros elsewhere |
| `LoadPtr(ptr)` | Loads 4 floats from an aligned memory address |
| `LoadPtrU(ptr)` | Loads 4 floats from an unaligned memory address |
| `GetX(v)`, `GetY(v)`, etc. | Extracts a specific component |
| `StorePtr(v, ptr)` | Stores 4 floats to an aligned memory address |
| `StorePtrU(v, ptr)` | Stores 4 floats to an unaligned memory address |

Sources:
- [include/ozz/base/maths/simd_math.h:66-225]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:133-182]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:156-218]()

### Arithmetic Operations

Basic mathematical operations on SIMD vectors:

| Function | Description |
|----------|-------------|
| `v1 + v2`, `v1 - v2`, etc. | Component-wise arithmetic |
| `Dot2(v1, v2)`, `Dot3(v1, v2)`, `Dot4(v1, v2)` | Dot products using 2, 3 or 4 components |
| `Cross3(v1, v2)` | Cross product using first 3 components |
| `Length2(v)`, `Length3(v)`, `Length4(v)` | Vector length using 2, 3 or 4 components |
| `Normalize2(v)`, `Normalize3(v)`, `Normalize4(v)` | Normalizes vector using 2, 3 or 4 components |
| `NormalizeEst2(v)`, `NormalizeEst3(v)`, `NormalizeEst4(v)` | Fast but less precise normalization |

Sources:
- [include/ozz/base/maths/simd_math.h:274-479]()
- [test/base/maths/simd_float_math_tests.cc:309-410]()
- [test/base/maths/simd_float_math_tests.cc:431-514]()

### Comparison Operations

Functions for comparing SIMD vectors:

| Function | Description |
|----------|-------------|
| `CmpEq(v1, v2)` | Component-wise equality comparison |
| `CmpNe(v1, v2)` | Component-wise inequality comparison |
| `CmpLt(v1, v2)` | Component-wise less-than comparison |
| `CmpLe(v1, v2)` | Component-wise less-than-or-equal comparison |
| `CmpGt(v1, v2)` | Component-wise greater-than comparison |
| `CmpGe(v1, v2)` | Component-wise greater-than-or-equal comparison |
| `Min(v1, v2)` | Component-wise minimum |
| `Max(v1, v2)` | Component-wise maximum |

Sources:
- [include/ozz/base/maths/simd_math.h:410-424]()
- [test/base/maths/simd_float_math_tests.cc:513-558]()

### Special Math Functions

Advanced mathematical operations:

| Function | Description |
|----------|-------------|
| `Cos(v)`, `Sin(v)`, `Tan(v)` | Trigonometric functions |
| `ACos(v)`, `ASin(v)`, `ATan(v)` | Inverse trigonometric functions |
| `Lerp(v1, v2, alpha)` | Linear interpolation |
| `RcpEst(v)` | Fast reciprocal estimation (1/x) |
| `RcpEstNR(v)` | More accurate reciprocal with Newton-Raphson refinement |
| `RSqrtEst(v)` | Fast reciprocal square root estimation (1/√x) |
| `RSqrtEstNR(v)` | More accurate reciprocal square root with refinement |

Sources:
- [include/ozz/base/maths/simd_math.h:362-402]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:885-920]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:884-936]()

## Matrices and Transformations

The Math Library provides 4x4 matrices and transformation operations built on top of the SIMD foundation:

```mermaid
graph TD
    subgraph "Math Transformation Structure"
        SimdFloat4["SimdFloat4"]
        Float4x4["Float4x4 (4x4 Matrix)"]
        SoaFloat4x4["SoaFloat4x4 (Structure of Arrays 4x4 Matrix)"]
        
        subgraph "Transformation Operations"
            Transform["Transform Functions"]
            TranslationOp["Translation"]
            RotationOp["Rotation"]
            ScalingOp["Scaling"]
            InversionOp["Matrix Inversion"]
            MultiplicationOp["Matrix Multiplication"]
        end
        
        SimdFloat4 --> Float4x4
        Float4x4 --> Transform
        SimdFloat4 --> SoaFloat4x4
        
        Transform --> TranslationOp
        Transform --> RotationOp
        Transform --> ScalingOp
        Transform --> InversionOp
        Transform --> MultiplicationOp
    end
```

### Matrix Operations

Key matrix operations include:

| Function | Description |
|----------|-------------|
| `Float4x4::identity()` | Creates an identity matrix |
| `Float4x4::Translation(v)` | Creates a translation matrix |
| `Float4x4::Scaling(v)` | Creates a scaling matrix |
| `Float4x4::FromQuaternion(q)` | Creates a rotation matrix from quaternion |
| `Float4x4::FromEuler(v)` | Creates a rotation matrix from Euler angles |
| `TransformPoint(m, p)` | Transforms a point by matrix m |
| `TransformVector(m, v)` | Transforms a vector by matrix m (no translation) |
| `Invert(m)` | Computes the inverse of matrix m |

Sources:
- [test/base/maths/simd_float4x4_tests.cc:38-85]()
- [include/ozz/base/maths/soa_float4x4.h:51-199]()

### Structure of Arrays (SoA)

The library also provides SoA (Structure of Arrays) variants of mathematical types for SIMD-friendly data processing:

- **SoaFloat4**: Stores four SimdFloat4 vectors in a SoA layout
- **SoaQuaternion**: Quaternion in SoA layout
- **SoaFloat4x4**: 4x4 matrix in SoA layout

These are particularly useful for processing multiple transformations at once, which is common in animation systems.

Sources:
- [include/ozz/base/maths/soa_float4x4.h:40-199]()

## Inverse Kinematics Integration

The Math Library forms the foundation for the Inverse Kinematics (IK) system, providing the mathematical operations needed for joint manipulation:

```mermaid
graph TD
    subgraph "Math Library Support for IK"
        MathLib["Math Library"]
        
        subgraph "Math Components"
            SimdType["SIMD Types"]
            VectorOps["Vector Operations"]
            MatrixOps["Matrix Operations"]
            QuaternionOps["Quaternion Operations"]
        end
        
        subgraph "IK Jobs"
            IKBase["IK Jobs"]
            TwoBoneIK["IKTwoBoneJob"]
            AimIK["IKAimJob"]
        end
        
        MathLib --> SimdType
        MathLib --> VectorOps
        MathLib --> MatrixOps
        MathLib --> QuaternionOps
        
        SimdType --> IKBase
        VectorOps --> IKBase
        MatrixOps --> IKBase
        QuaternionOps --> IKBase
        
        IKBase --> TwoBoneIK
        IKBase --> AimIK
    end
```

For example, the IKAimJob uses vector and quaternion operations to compute rotations that aim a joint at a target:

```cpp
// IKAimJob uses math library for joint orientation
SimdFloat4 joint_to_target_js = TransformPoint(inv_joint, target);
SimdQuaternion joint_to_target_rot_js = SimdQuaternion::FromVectors(forward, joint_to_target_js);
```

Sources:
- [include/ozz/animation/runtime/ik_aim_job.h:42-108]()
- [src/animation/runtime/ik_aim_job.cc:100-154]()
- [include/ozz/animation/runtime/ik_two_bone_job.h:43-122]()

## Implementation Details

### SIMD Detection and Fallbacks

The library automatically detects the available SIMD instruction sets:

```cpp
// Detection of supported SIMD instructions
#if defined(__AVX2__) || defined(OZZ_SIMD_AVX2)
#include <immintrin.h>
#define OZZ_SIMD_AVX2
#define OZZ_SIMD_AVX  // avx is available if avx2 is.
#endif

#if defined(__FMA__) || defined(OZZ_SIMD_FMA)
#include <immintrin.h>
#define OZZ_SIMD_FMA
#endif

// Fallback to reference implementation
#if !defined(OZZ_SIMD_SSEx) && !defined(OZZ_SIMD_ARM_NEON)
#define OZZ_SIMD_REF
#endif
```

This allows the library to use the most efficient implementation available on the target platform, falling back to the reference implementation when no SIMD instructions are available.

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:34-96]()
- [src/base/maths/simd_math.cc:34-62]()

### Optimizations

Many functions have both precise and estimated versions:

| Precise Function | Estimated Version | Purpose |
|------------------|-------------------|---------|
| `Normalize3(v)` | `NormalizeEst3(v)` | Faster but less precise normalization |
| `Rcp(v)` | `RcpEst(v)` | Fast reciprocal (1/x) approximation |
| `RSqrt(v)` | `RSqrtEst(v)` | Fast reciprocal square root approximation |

The estimated versions use approximation techniques like Newton-Raphson iteration to trade a small amount of precision for significant performance gains.

Sources:
- [include/ozz/base/maths/simd_math.h:367-402]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:523-557]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:57-99]()

## Conclusion

The Math Library is a core component of the ozz-animation system, providing the mathematical foundation for animation, inverse kinematics, and other operations. Its SIMD optimization allows for efficient processing of multiple data elements in parallel, which is crucial for performance in animation applications.

While the library is tailored for animation purposes, its design principles and optimization techniques are broadly applicable to any application requiring high-performance vector and matrix operations.

---

