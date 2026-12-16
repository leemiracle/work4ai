<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · extra page MMX Instructions · fetched 2026-11-16 -->

# MMX Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/MMX.cpp](lib/Arch/X86/Semantics/MMX.cpp)
- [tests/X86/MMX/MISC.S](tests/X86/MMX/MISC.S)
- [tests/X86/MMX/PACKSS.S](tests/X86/MMX/PACKSS.S)
- [tests/X86/MMX/PADD.S](tests/X86/MMX/PADD.S)
- [tests/X86/MMX/PADDU.S](tests/X86/MMX/PADDU.S)
- [tests/X86/MMX/PCMP.S](tests/X86/MMX/PCMP.S)
- [tests/X86/MMX/PMUL.S](tests/X86/MMX/PMUL.S)
- [tests/X86/MMX/PSLL.S](tests/X86/MMX/PSLL.S)
- [tests/X86/MMX/PSRL.S](tests/X86/MMX/PSRL.S)
- [tests/X86/MMX/PSUB.S](tests/X86/MMX/PSUB.S)
- [tests/X86/MMX/PUNPCK.S](tests/X86/MMX/PUNPCK.S)

</details>



## Overview

This document describes the MMX (MultiMedia eXtension) instruction semantic implementations in Remill. MMX instructions perform Single Instruction Multiple Data (SIMD) operations on packed integer data, enabling parallel processing of multiple integer values within a single register. These semantics are defined in [lib/Arch/X86/Semantics/MMX.cpp]() and support MMX registers (64-bit), XMM registers (128-bit), and AVX extensions (256-bit).

For floating-point SIMD operations, see [SSE and AVX Instructions](#4.1.1). For x87 floating-point stack operations, see [X87 FPU Instructions](#4.1.3).

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:1-17]()

## Instruction Categories

MMX instructions are organized into several functional categories based on the operations they perform:

### Arithmetic Instructions

| Category | Instructions | Element Sizes | Description |
|----------|-------------|---------------|-------------|
| **Basic Addition** | `PADDB`, `PADDW`, `PADDD`, `PADDQ` | 8, 16, 32, 64-bit | Packed integer addition without saturation |
| **Saturating Addition** | `PADDSB`, `PADDSW`, `PADDUSB`, `PADDUSW` | 8, 16-bit | Addition with signed/unsigned saturation |
| **Horizontal Addition** | `PHADDW`, `PHADDD`, `PHADDSW` | 16, 32-bit | Add adjacent element pairs |
| **Basic Subtraction** | `PSUBB`, `PSUBW`, `PSUBD`, `PSUBQ` | 8, 16, 32, 64-bit | Packed integer subtraction |
| **Saturating Subtraction** | `PSUBUSB`, `PSUBUSW` | 8, 16-bit | Subtraction with unsigned saturation |
| **Horizontal Subtraction** | `PHSUBW`, `PHSUBD` | 16, 32-bit | Subtract adjacent element pairs |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:188-638]()

### Multiplication and Composite Operations

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PMADDWD` | 16→32-bit | Multiply words, add adjacent products to dwords |
| `PMADDUBSW` | 8×8→16-bit | Multiply unsigned/signed bytes, add with saturation |
| `PMULHRSW` | 16-bit | High multiply with rounding and scaling |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:910-1058]()

### Data Unpacking Instructions

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PUNPCKHBW`, `PUNPCKHWD`, `PUNPCKHDQ`, `PUNPCKHQDQ` | 8, 16, 32, 64-bit | Unpack and interleave high elements |
| `PUNPCKLBW`, `PUNPCKLWD`, `PUNPCKLDQ`, `PUNPCKLQDQ` | 8, 16, 32, 64-bit | Unpack and interleave low elements |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:21-147]()

### Comparison and Selection

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PAVGB`, `PAVGW` | 8, 16-bit | Average of unsigned elements (with rounding) |
| `PMAXSW`, `PMAXUB` | 16-bit signed, 8-bit unsigned | Maximum of elements |
| `PMINSW`, `PMINUB` | 16-bit signed, 8-bit unsigned | Minimum of elements |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:698-906]()

## Implementation Architecture

### Semantic Function Structure

```mermaid
graph TB
    subgraph "Instruction Variants"
        MMX_INST["PADDB mm, mm"]
        XMM_INST["PADDB xmm, xmm"]
        AVX_INST["VPADDB ymm, ymm, ymm"]
        MEM_INST["PADDB xmm, m128"]
    end
    
    subgraph "DEF_ISEL Mappings"
        ISEL_MMX["DEF_ISEL(PADDB_MMXq_MMXq)"]
        ISEL_XMM["DEF_ISEL(PADDB_XMMdq_XMMdq)"]
        ISEL_AVX["DEF_ISEL(VPADDB_YMMqq_YMMqq_YMMqq)"]
        ISEL_MEM["DEF_ISEL(PADDB_XMMdq_MEMdq)"]
    end
    
    subgraph "Template Semantic Function"
        SEM["DEF_SEM(PADDB, D dst, S1 src1, S2 src2)"]
        READ["UReadV8(src1), UReadV8(src2)"]
        COMPUTE["UAddV8(lhs_vec, rhs_vec)"]
        WRITE["UWriteV8(dst, dst_vec)"]
    end
    
    subgraph "Operand Type Templates"
        V64["V64W, V64, V64"]
        V128["V128W, V128, V128"]
        V256["VV256W, V256, V256"]
        MV128["V128W, V128, MV128"]
    end
    
    MMX_INST --> ISEL_MMX
    XMM_INST --> ISEL_XMM
    AVX_INST --> ISEL_AVX
    MEM_INST --> ISEL_MEM
    
    ISEL_MMX --> V64
    ISEL_XMM --> V128
    ISEL_AVX --> V256
    ISEL_MEM --> MV128
    
    V64 --> SEM
    V128 --> SEM
    V256 --> SEM
    MV128 --> SEM
    
    SEM --> READ
    READ --> COMPUTE
    COMPUTE --> WRITE
```

**Diagram: MMX Instruction Lifting Pipeline** - Shows how instruction variants map through `DEF_ISEL` to templated semantic functions with type-specific operands.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:226-264]()

### Operand Type System

MMX semantic functions use a template-based design to support multiple register sizes and memory operands:

| Operand Type | Description | Register Size | Usage |
|-------------|-------------|---------------|-------|
| `V64` / `V64W` | MMX register read/write | 64-bit | `mm0`-`mm7` |
| `V128` / `V128W` | XMM register read/write | 128-bit | `xmm0`-`xmm15` |
| `V256` / `V256W` | YMM register read/write | 256-bit | `ymm0`-`ymm15` (AVX) |
| `VV128W` / `VV256W` | AVX destination operand | 128/256-bit | Three-operand AVX encoding |
| `MV32` / `MV64` / `MV128` / `MV256` | Memory operand | 32-256 bits | Memory load operations |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:151-186]()

## Key Semantic Patterns

### Vector Element Operations

MMX semantics use element-wise processing with loop unrolling. The basic pattern is:

```mermaid
graph LR
    subgraph "Vector Processing Pattern"
        READ["Read Vectors<br/>UReadV8/SReadV8/etc"]
        CLEAR["Clear Destination<br/>UClearV8/SClearV8"]
        LOOP["Loop Over Elements<br/>_Pragma('unroll')"]
        EXTRACT["Extract Elements<br/>UExtractV8/SExtractV8"]
        COMPUTE["Compute Result<br/>UAdd/SSub/etc"]
        INSERT["Insert Result<br/>UInsertV8/SInsertV8"]
        WRITE["Write Vector<br/>UWriteV8/SWriteV8"]
    end
    
    READ --> CLEAR
    CLEAR --> LOOP
    LOOP --> EXTRACT
    EXTRACT --> COMPUTE
    COMPUTE --> INSERT
    INSERT --> LOOP
    LOOP --> WRITE
```

**Diagram: Vector Element Processing Loop** - Standard pattern for element-wise operations in MMX semantics.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:192-204]()

### Saturation Arithmetic

Saturation arithmetic prevents overflow/underflow by clamping results to the representable range:

#### Signed Saturation (PADDSB, PADDSW)

The implementation uses a multi-step process:

```mermaid
graph TB
    INPUT["Input: v1, v2"]
    EXTEND["Sign-extend to larger type"]
    ADD["Compute sum"]
    MAX_LIMIT["Compare with max value<br/>Maximize(v1)"]
    MIN_LIMIT["Compare with min value<br/>Minimize(v1)"]
    CLAMP["Clamp to valid range"]
    TRUNC["Truncate to result size"]
    OUTPUT["Output: saturated result"]
    
    INPUT --> EXTEND
    EXTEND --> ADD
    ADD --> MAX_LIMIT
    MAX_LIMIT --> CLAMP
    ADD --> MIN_LIMIT
    MIN_LIMIT --> CLAMP
    CLAMP --> TRUNC
    TRUNC --> OUTPUT
```

**Diagram: Signed Saturation Process** - Shows the clamping logic for signed saturation arithmetic.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:284-328]()

Example implementation from `PADDSB`:

```cpp
auto max = SExt(Maximize(v1));
auto min = SExt(Minimize(v1));
auto sum = SAdd(SExt(v1), SExt(v2));
auto upper_limit = Select(SCmpLt(sum, max), sum, max);
auto lower_limit = Select(SCmpGte(sum, min), sum, min);
sum = Select(SCmpLt(sum, decltype(sum)(0)), lower_limit, upper_limit);
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:295-300]()

#### Unsigned Saturation (PADDUSB, PADDUSW)

Unsigned saturation is simpler, checking only for overflow:

```cpp
uint8_t v_sum = v1 + v2;
v_sum = Select(v_sum < v1, static_cast<uint8_t>(-1), v_sum);
```

If the sum wraps around (becomes less than the first operand), it saturates to the maximum value (`-1` = all bits set).

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:362-367]()

### Horizontal Operations

Horizontal operations (PHADD*, PHSUB*) process adjacent elements within the same vector:

```mermaid
graph TB
    subgraph "Input Vectors"
        SRC1["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
    end
    
    subgraph "PHADDW Operation"
        OP1["a0+a1"]
        OP2["a2+a3"]
        OP3["a4+a5"]
        OP4["a6+a7"]
        OP5["b0+b1"]
        OP6["b2+b3"]
        OP7["b4+b5"]
        OP8["b6+b7"]
    end
    
    subgraph "Result"
        DST["dst: [a0+a1 a2+a3 a4+a5 a6+a7<br/>     b0+b1 b2+b3 b4+b5 b6+b7]"]
    end
    
    SRC1 --> OP1
    SRC1 --> OP2
    SRC1 --> OP3
    SRC1 --> OP4
    SRC2 --> OP5
    SRC2 --> OP6
    SRC2 --> OP7
    SRC2 --> OP8
    
    OP1 --> DST
    OP2 --> DST
    OP3 --> DST
    OP4 --> DST
    OP5 --> DST
    OP6 --> DST
    OP7 --> DST
    OP8 --> DST
```

**Diagram: Horizontal Addition Layout** - Adjacent elements from both source vectors are added and concatenated.

The implementation processes elements in pairs and handles AVX 256-bit operations by treating them as two independent 128-bit halves:

```cpp
auto vec_count = NumVectorElems(lhs_vec);
auto tmp_vec_count = vec_count;
if (vec_count == 16) {  // AVX 256-bit has 16 words
    tmp_vec_count /= 2;  // Process as two 128-bit halves
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:414-447](), [lib/Arch/X86/Semantics/MMX.cpp:426-429]()

### Data Unpacking

Unpacking instructions interleave elements from two source operands:

```mermaid
graph TB
    subgraph "PUNPCKLBW - Low Unpack"
        SRC1_L["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2_L["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
        DST_L["dst: [a0 b0 a1 b1 a2 b2 a3 b3]"]
    end
    
    subgraph "PUNPCKHBW - High Unpack"
        SRC1_H["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2_H["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
        DST_H["dst: [a4 b4 a5 b5 a6 b6 a7 b7]"]
    end
    
    SRC1_L -.low half.-> DST_L
    SRC2_L -.low half.-> DST_L
    
    SRC1_H -.high half.-> DST_H
    SRC2_H -.high half.-> DST_H
```

**Diagram: Unpacking Operations** - Low unpack interleaves the lower halves, high unpack interleaves the upper halves.

The `PUNPCKL*` variants interleave starting from index 0:

```cpp
for (size_t i = 0, j = 0; i < (num_elems / 2); ++i, j += 2) {
    dst_vec = UInsertV8(dst_vec, j, UExtractV8(src1_vec, i));
    dst_vec = UInsertV8(dst_vec, j + 1, UExtractV8(src2_vec, i));
}
```

The `PUNPCKH*` variants interleave from the high half:

```cpp
for (size_t i = 0, j = num_elems; i < (num_elems / 2); ++i, j -= 2) {
    dst_vec = UInsertV8(dst_vec, j - 1, UExtractV8(src2_vec, (num_elems - 1) - i));
    dst_vec = UInsertV8(dst_vec, j - 2, UExtractV8(src1_vec, (num_elems - 1) - i));
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:90-102](), [lib/Arch/X86/Semantics/MMX.cpp:22-36]()

## AVX Extensions

MMX instructions have AVX variants that use non-destructive three-operand encoding:

| Encoding | Example | Description |
|----------|---------|-------------|
| **Legacy MMX** | `paddb mm0, mm1` | Two-operand, modifies destination |
| **SSE** | `paddb xmm0, xmm1` | Two-operand, modifies destination |
| **AVX** | `vpaddb xmm0, xmm1, xmm2` | Three-operand, preserves both sources |

AVX variants are conditionally compiled with `IF_AVX()` macro:

```cpp
IF_AVX(DEF_ISEL(VPADDB_XMMdq_XMMdq_XMMdq) = PADDB<VV128W, V128, V128>;)
IF_AVX(DEF_ISEL(VPADDB_YMMqq_YMMqq_YMMqq) = PADDB<VV256W, V256, V256>;)
```

The `VV128W` and `VV256W` operand types indicate the AVX three-operand destination encoding.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:231-234]()

## Test Coverage

MMX instruction semantics are extensively tested in the [tests/X86/MMX/]() directory:

| Test File | Instructions Covered |
|-----------|---------------------|
| `PADD.S` | `PADDB`, `PADDW`, `PADDD`, `PADDQ`, `PADDSB`, `PADDSW`, `PHADDW`, `PHADDD`, `PHADDSW` |
| `PSUB.S` | `PSUBB`, `PSUBW`, `PSUBD`, `PSUBQ`, `PSUBUSB`, `PSUBUSW`, `PHSUBW`, `PHSUBD` |
| `PADDU.S` | `PADDUSB`, `PADDUSW` with multiple register combinations |
| `PMUL.S` | `PMADDUBSW`, `PMADDWD`, `PMULUDQ`, `PMULLW`, `PMULHW`, `PMULHUW`, `PMULHRSW` |
| `PUNPCK.S` | All `PUNPCKH*` and `PUNPCKL*` variants |
| `PSLL.S` | `PSLLW`, `PSLLD`, `PSLLQ` (logical left shift) |
| `PSRL.S` | `PSRLW`, `PSRLD`, `PSRLQ` (logical right shift), `PSRAW`, `PSRAD` (arithmetic right shift) |
| `PCMP.S` | `PCMPEQB/W/D/Q`, `PCMPGTB/W/D/Q` (compare equal, greater than) |
| `MISC.S` | `PAVGB/W`, `PABSB/W/D`, `PMAX*/PMIN*`, `PALIGNR`, `MASKMOVQ` |
| `PACKSS.S` | `PACKSSWB`, `PACKSSDW` (pack with signed saturation) |

Tests use the `TEST_BEGIN_64` / `TEST_END_64` macros and `TEST_INPUTS_MMX_2()` for input generation.

**Sources:** [tests/X86/MMX/PADD.S:1-540](), [tests/X86/MMX/PSUB.S:1-282](), [tests/X86/MMX/PADDU.S:1-318]()

---

