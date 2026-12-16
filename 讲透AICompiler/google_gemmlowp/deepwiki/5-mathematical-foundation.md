<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 5 Mathematical Foundation · fetched 2026-11-17 -->

# Mathematical Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixedpoint/fixedpoint.h](fixedpoint/fixedpoint.h)
- [fixedpoint/fixedpoint_msa.h](fixedpoint/fixedpoint_msa.h)
- [fixedpoint/fixedpoint_neon.h](fixedpoint/fixedpoint_neon.h)
- [fixedpoint/fixedpoint_sse.h](fixedpoint/fixedpoint_sse.h)
- [internal/simd_wrappers.h](internal/simd_wrappers.h)
- [internal/simd_wrappers_common_neon_sse.h](internal/simd_wrappers_common_neon_sse.h)
- [internal/simd_wrappers_neon.h](internal/simd_wrappers_neon.h)
- [internal/simd_wrappers_sse.h](internal/simd_wrappers_sse.h)
- [test/test_fixedpoint.cc](test/test_fixedpoint.cc)

</details>



## Purpose and Scope

The mathematical foundation of gemmlowp provides the core arithmetic primitives and abstractions necessary for efficient low-precision matrix multiplication. This system enables precise fixed-point computations with SIMD optimizations across multiple architectures while maintaining mathematical accuracy and performance.

This document covers the `FixedPoint` arithmetic system and cross-platform SIMD abstractions. For information about how these mathematical primitives integrate into the GEMM execution pipeline, see [Data Processing Pipeline](#4). For details on platform-specific kernel implementations that utilize these foundations, see [Kernel System](#6).

## Core Mathematical Architecture

The mathematical foundation consists of two primary layers: a generic fixed-point arithmetic system and platform-specific SIMD optimizations that accelerate these operations across different processor architectures.

```mermaid
graph TB
    subgraph "Mathematical Foundation"
        subgraph "Generic Layer"
            FP["FixedPoint&lt;tRawType, tIntegerBits&gt;<br/>Template Class"]
            PRIM["Low-level Primitives<br/>Add, Mul, ShiftLeft, etc."]
            MATH["Mathematical Functions<br/>exp, tanh, logistic"]
        end
        
        subgraph "SIMD Abstraction Layer"
            TRAITS["FixedPointRawTypeTraits<br/>Type System"]
            REGBLOCK["RegisterBlock<br/>SIMD Operations"]
            BROADCAST["Broadcasting Operations<br/>BroadcastAdd, BroadcastMul"]
        end
        
        subgraph "Platform Specializations"
            NEON["ARM NEON<br/>int32x4_t, int16x8_t"]
            SSE["Intel SSE4<br/>__m128i, int16x8_m128i"]
            MSA["MIPS MSA<br/>v4i32, v8i16"]
            AVX["Intel AVX2<br/>__m256i, int16x16_m256i"]
        end
    end
    
    FP --> TRAITS
    PRIM --> NEON
    PRIM --> SSE
    PRIM --> MSA
    PRIM --> AVX
    MATH --> FP
    REGBLOCK --> BROADCAST
    TRAITS --> REGBLOCK
```

Sources: [fixedpoint/fixedpoint.h:431-540](), [internal/simd_wrappers.h:27-73](), [fixedpoint/fixedpoint_neon.h:25-35]()

## Fixed-Point Number Representation

The `FixedPoint` class implements a Q-format fixed-point representation where numbers are stored as integers but interpreted as fractional values. The format is parameterized by the total bit width and the number of integer bits.

```mermaid
graph LR
    subgraph "Q Format: Qm.n"
        SIGN["Sign Bit"]
        INT["Integer Bits (m)"]
        FRAC["Fractional Bits (n)"]
    end
    
    subgraph "FixedPoint Template Parameters"
        RAWTYPE["tRawType<br/>(std::int32_t, int32x4_t, etc.)"]
        INTBITS["tIntegerBits<br/>(Range: [-2^m, 2^m))"]
    end
    
    subgraph "Bit Layout Example"
        B31["31"]
        B30["30-24"]
        B23["23-0"]
        B31 --> SIGN
        B30 --> INT
        B23 --> FRAC
    end
    
    RAWTYPE --> SIGN
    INTBITS --> INT
```

The relationship between real values and integer representation follows:
- `real_value = integer_value / 2^kFractionalBits`
- `kFractionalBits = kTotalBits - 1 - kIntegerBits`

Sources: [fixedpoint/fixedpoint.h:444-456](), [fixedpoint/fixedpoint.h:468-470]()

## Core Mathematical Primitives

The system provides a comprehensive set of mathematical primitives that operate on both scalar and SIMD types through template specialization.

| Operation | Function | Purpose |
|-----------|----------|---------|
| Basic Arithmetic | `Add`, `Sub`, `Mul`, `Neg` | Standard arithmetic operations |
| Bit Operations | `BitAnd`, `BitOr`, `BitXor`, `BitNot` | Bitwise logical operations |
| Shifts | `ShiftLeft`, `ShiftRight` | Bit shifting with overflow handling |
| Comparison | `MaskIfEqual`, `MaskIfGreaterThan`, etc. | Comparison operations returning masks |
| Rounding | `RoundingDivideByPOT`, `RoundingHalfSum` | Precision-preserving rounding operations |
| Saturation | `SaturatingRoundingDoublingHighMul` | Multiply with saturation and rounding |

```mermaid
graph TB
    subgraph "Mathematical Primitive Categories"
        ARITH["Arithmetic Primitives<br/>Add, Sub, Mul, Neg"]
        BIT["Bitwise Operations<br/>BitAnd, BitOr, BitXor, BitNot"]
        SHIFT["Shift Operations<br/>ShiftLeft, ShiftRight"]
        CMP["Comparison Operations<br/>MaskIfEqual, MaskIfGreaterThan"]
        ROUND["Rounding Operations<br/>RoundingDivideByPOT"]
        SAT["Saturating Operations<br/>SaturatingRoundingDoublingHighMul"]
    end
    
    subgraph "Implementation Strategy"
        SCALAR["Scalar Implementation<br/>Generic Templates"]
        SIMD["SIMD Specializations<br/>Platform-Specific"]
    end
    
    ARITH --> SCALAR
    BIT --> SCALAR
    SHIFT --> SCALAR
    CMP --> SCALAR
    ROUND --> SCALAR
    SAT --> SCALAR
    
    SCALAR --> SIMD
```

Sources: [fixedpoint/fixedpoint.h:92-253](), [fixedpoint/fixedpoint.h:302-363]()

## Advanced Mathematical Functions

Beyond basic primitives, the system implements complex mathematical functions using fixed-point arithmetic. These functions are essential for neural network activation functions and other machine learning operations.

```mermaid
graph TB
    subgraph "Mathematical Functions"
        EXP["exp_on_negative_values<br/>Exponential Function"]
        TANH["tanh<br/>Hyperbolic Tangent"]
        LOGISTIC["logistic<br/>Sigmoid Function"]
        
        subgraph "Helper Functions"
            EXP_INT["exp_on_interval_between_negative_one_quarter_and_0_excl"]
            ONE_MINUS["one_minus_x_over_one_plus_x_for_x_in_0_1"]
            ONE_OVER["one_over_one_plus_x_for_x_in_0_1"]
        end
    end
    
    subgraph "Implementation Techniques"
        TAYLOR["Taylor Series Expansion<br/>Around -1/8 for exp"]
        NEWTON["Newton-Raphson Division<br/>For 1/(1+x) computation"]
        BARREL["Barrel Shifter Technique<br/>For range reduction"]
    end
    
    EXP --> EXP_INT
    EXP --> BARREL
    TANH --> ONE_MINUS
    TANH --> EXP
    LOGISTIC --> ONE_OVER
    LOGISTIC --> EXP
    
    EXP_INT --> TAYLOR
    ONE_OVER --> NEWTON
    ONE_MINUS --> NEWTON
```

Sources: [fixedpoint/fixedpoint.h:730-801](), [fixedpoint/fixedpoint.h:830-848](), [fixedpoint/fixedpoint.h:876-898]()

## SIMD Abstraction Architecture

The SIMD abstraction layer provides a unified interface for operating on register blocks across different architectures while maintaining type safety and performance.

```mermaid
graph TB
    subgraph "SIMD Type System"
        REGTYPE["RegisterType&lt;ScalarType, ScalarCount&gt;<br/>Architecture Selection"]
        TRAITS["FixedPointRawTypeTraits&lt;T&gt;<br/>Type Metadata"]
        REGBUF["RegisterBuffer&lt;tScalarType, tScalarCount&gt;<br/>Storage Management"]
    end
    
    subgraph "Register Block Operations"
        REGBLOCK["RegisterBlock&lt;tScalarType, tRows, tCols&gt;<br/>Matrix Block Abstraction"]
        BROADCAST["Broadcasting Operations<br/>BroadcastAdd, BroadcastMul, etc."]
        LOAD["Load/Store Operations<br/>LoadContiguous, LoadForBroadcasting"]
    end
    
    subgraph "Platform Mappings"
        NEON_MAP["NEON: int32x4_t → 4 lanes<br/>int16x8_t → 8 lanes"]
        SSE_MAP["SSE: __m128i → 4/8 lanes<br/>int16x8_m128i wrapper"]
        MSA_MAP["MSA: v4i32 → 4 lanes<br/>v8i16 → 8 lanes"]
    end
    
    REGTYPE --> TRAITS
    TRAITS --> REGBUF
    REGBUF --> REGBLOCK
    REGBLOCK --> BROADCAST
    REGBLOCK --> LOAD
    
    TRAITS --> NEON_MAP
    TRAITS --> SSE_MAP
    TRAITS --> MSA_MAP
```

Sources: [internal/simd_wrappers.h:27-73](), [fixedpoint/fixedpoint_neon.h:25-35](), [fixedpoint/fixedpoint_sse.h:46-56]()

## Platform-Specific Optimizations

Each supported architecture provides optimized implementations of the mathematical primitives using native SIMD instructions.

### ARM NEON Optimizations

```mermaid
graph LR
    subgraph "NEON Primitive Mapping"
        ADD["Add → vaddq_s32/vaddq_s16"]
        MUL["SaturatingRoundingDoublingHighMul → vqrdmulhq_s32/vqrdmulhq_s16"]
        SHIFT["ShiftLeft → vshlq_s32/vshlq_s16"]
        CMP["MaskIfEqual → vceqq_s32/vceqq_s16"]
        ROUND["RoundingDivideByPOT → vrshlq_s32/vrshlq_s16"]
    end
    
    subgraph "NEON Types"
        INT32X4["int32x4_t<br/>4 × 32-bit integers"]
        INT16X8["int16x8_t<br/>8 × 16-bit integers"]
    end
    
    INT32X4 --> ADD
    INT16X8 --> ADD
    INT32X4 --> MUL
    INT16X8 --> MUL
```

Sources: [fixedpoint/fixedpoint_neon.h:78-85](), [fixedpoint/fixedpoint_neon.h:270-277](), [fixedpoint/fixedpoint_neon.h:280-293]()

### Intel SSE4 Optimizations

The SSE implementation includes a wrapper type `int16x8_m128i` to distinguish 16-bit operations from 32-bit operations on the same underlying `__m128i` type.

```mermaid
graph LR
    subgraph "SSE Primitive Mapping"
        ADD_SSE["Add → _mm_add_epi32/_mm_add_epi16"]
        MUL_SSE["SaturatingRoundingDoublingHighMul → _mm_mulhrs_epi16"]
        SHIFT_SSE["ShiftLeft → _mm_slli_epi32/_mm_slli_epi16"]
        CMP_SSE["MaskIfEqual → _mm_cmpeq_epi32/_mm_cmpeq_epi16"]
    end
    
    subgraph "SSE Types"
        M128I["__m128i<br/>Generic 128-bit register"]
        INT16X8_WRAP["int16x8_m128i<br/>Wrapper for 16-bit operations"]
    end
    
    M128I --> ADD_SSE
    INT16X8_WRAP --> ADD_SSE
```

Sources: [fixedpoint/fixedpoint_sse.h:34-44](), [fixedpoint/fixedpoint_sse.h:99-106](), [fixedpoint/fixedpoint_sse.h:358-367]()

## Integration with GEMM Pipeline

The mathematical foundation integrates seamlessly with the GEMM execution pipeline through standardized interfaces that abstract away platform differences.

```mermaid
graph TB
    subgraph "GEMM Pipeline Integration"
        KERNEL["Kernel Implementations"]
        PACK["Data Packing"]
        COMPUTE["Compute Stage"]
        UNPACK["Data Unpacking"]
        OUTPUT["Output Pipeline"]
    end
    
    subgraph "Mathematical Foundation Usage"
        FP_OPS["FixedPoint Operations<br/>Multiplication, Addition"]
        SIMD_OPS["SIMD Register Operations<br/>Broadcasting, Loading"]
        MATH_FUNCS["Mathematical Functions<br/>Activation Functions"]
    end
    
    KERNEL --> FP_OPS
    PACK --> SIMD_OPS
    COMPUTE --> FP_OPS
    COMPUTE --> SIMD_OPS
    UNPACK --> FP_OPS
    OUTPUT --> MATH_FUNCS
    OUTPUT --> FP_OPS
```

Sources: [internal/simd_wrappers.h:436-502](), [fixedpoint/fixedpoint.h:545-556]()

## Testing and Validation Framework

The mathematical foundation includes comprehensive testing that validates both correctness and consistency across platforms.

```mermaid
graph TB
    subgraph "Testing Architecture"
        TEST_FP["TestFixedPoint&lt;tSimdType&gt;<br/>Parameterized Test Suite"]
        UNARY_OP["UnaryOpBase<br/>Operation Test Framework"]
        REF_OPS["Reference Operations<br/>Double-precision validation"]
    end
    
    subgraph "Test Categories"
        ARITH_TEST["Arithmetic Tests<br/>Add, Mul, Div operations"]
        MATH_TEST["Mathematical Function Tests<br/>exp, tanh, logistic"]
        SIMD_TEST["SIMD Consistency Tests<br/>Scalar vs SIMD results"]
        CONVERT_TEST["Conversion Tests<br/>ToDouble, FromDouble"]
    end
    
    TEST_FP --> UNARY_OP
    UNARY_OP --> REF_OPS
    TEST_FP --> ARITH_TEST
    TEST_FP --> MATH_TEST
    TEST_FP --> SIMD_TEST
    TEST_FP --> CONVERT_TEST
```

The testing framework ensures that SIMD implementations produce identical results to scalar implementations, guaranteeing correctness across all supported platforms.

Sources: [test/test_fixedpoint.cc:121-166](), [test/test_fixedpoint.cc:323-367](), [test/test_fixedpoint.cc:478-575]()

---

