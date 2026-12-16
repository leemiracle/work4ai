<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · extra page SSE and AVX Instructions · fetched 2026-11-16 -->

# SSE and AVX Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/SSE.cpp](lib/Arch/X86/Semantics/SSE.cpp)
- [lib/Arch/X86/Semantics/X87.cpp](lib/Arch/X86/Semantics/X87.cpp)
- [tests/X86/SSE/ADDSUB.S](tests/X86/SSE/ADDSUB.S)
- [tests/X86/SSE/MAXSD.S](tests/X86/SSE/MAXSD.S)
- [tests/X86/SSE/MAXSS.S](tests/X86/SSE/MAXSS.S)
- [tests/X86/SSE/MINSD.S](tests/X86/SSE/MINSD.S)
- [tests/X86/SSE/MINSS.S](tests/X86/SSE/MINSS.S)
- [tests/X86/SSE/MOVDDUP.S](tests/X86/SSE/MOVDDUP.S)
- [tests/X86/SSE/MOVSHDUP.S](tests/X86/SSE/MOVSHDUP.S)
- [tests/X86/SSE/MOVSLDUP.S](tests/X86/SSE/MOVSLDUP.S)
- [tests/X86/SSE/MXCSR.S](tests/X86/SSE/MXCSR.S)
- [tests/X86/SSE/PMOVSX.S](tests/X86/SSE/PMOVSX.S)
- [tests/X86/SSE/PMOVZX.S](tests/X86/SSE/PMOVZX.S)
- [tests/X86/SSE/UNPCKHPD.S](tests/X86/SSE/UNPCKHPD.S)
- [tests/X86/SSE/UNPCKLPD.S](tests/X86/SSE/UNPCKLPD.S)
- [tests/X86/SSE/UNPCKLPS.S](tests/X86/SSE/UNPCKLPS.S)

</details>



This page documents the implementation of SSE (Streaming SIMD Extensions) and AVX (Advanced Vector Extensions) instruction semantics in Remill's X86 architecture support. These instructions provide packed arithmetic, comparisons, data movement, shuffles, and floating-point operations on vector registers (XMM/YMM/ZMM).

For X87 floating-point stack operations, see [X87 FPU Instructions](#4.1.3). For MMX packed integer operations, see [MMX Instructions](#4.1.2). For an overview of all X86 instruction semantics, see [X86 Instruction Semantics](#4.1).

## Implementation Architecture

The SSE/AVX instruction semantics are implemented in [lib/Arch/X86/Semantics/SSE.cpp](), with semantic functions defined using the `DEF_SEM` macro and instruction selection mappings defined using `DEF_ISEL`. The implementation handles both legacy SSE encodings (2-operand, destructive) and AVX encodings (3-operand, non-destructive).

```mermaid
graph TB
    subgraph "Instruction Decoding"
        XED["XED Decoder"]
        INST["Instruction Object"]
    end
    
    subgraph "SSE.cpp Semantics"
        DEF_SEM["DEF_SEM Macros<br/>Define Behavior"]
        DEF_ISEL["DEF_ISEL Macros<br/>Map Opcodes"]
        
        COMPARE["Comparison Instructions<br/>COMISS, CMPPS, PCMPEQ, etc"]
        SHUFFLE["Shuffle Instructions<br/>SHUFPS, PSHUFD, UNPCKLPS, etc"]
        ARITHMETIC["Arithmetic Instructions<br/>ADDPS, MULPS, MAXPS, etc"]
        MOVE["Data Movement<br/>MOVDDUP, MOVSHDUP, etc"]
        CONVERT["Conversion Instructions<br/>PMOVSX, PMOVZX, CVTPS, etc"]
        STRING["String Instructions<br/>PCMPISTRI, etc"]
    end
    
    subgraph "Operand Types"
        V128["V128 (XMM register)"]
        V256["V256 (YMM register)"]
        MV128["MV128 (128-bit memory)"]
        I8["I8 (immediate byte)"]
    end
    
    subgraph "Helper Functions"
        COMPARE_FLOATS["CompareFloats()<br/>Handles NaN, ordering"]
        VECTOR_OPS["Vector Read/Write<br/>FReadV32, UWriteV64, etc"]
        EXTRACT_INSERT["Extract/Insert<br/>UExtractV32, UInsertV64, etc"]
    end
    
    XED --> INST
    INST --> DEF_ISEL
    DEF_ISEL --> DEF_SEM
    
    DEF_SEM --> COMPARE
    DEF_SEM --> SHUFFLE
    DEF_SEM --> ARITHMETIC
    DEF_SEM --> MOVE
    DEF_SEM --> CONVERT
    DEF_SEM --> STRING
    
    COMPARE --> COMPARE_FLOATS
    SHUFFLE --> VECTOR_OPS
    ARITHMETIC --> VECTOR_OPS
    MOVE --> EXTRACT_INSERT
    CONVERT --> EXTRACT_INSERT
    
    DEF_SEM --> V128
    DEF_SEM --> V256
    DEF_SEM --> MV128
    DEF_SEM --> I8
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-100]()

## Instruction Categories

SSE and AVX instructions implemented in [lib/Arch/X86/Semantics/SSE.cpp]() are organized into several functional categories:

| Category | Representative Instructions | Purpose |
|----------|----------------------------|---------|
| **Floating-Point Comparisons** | `COMISS`, `COMISD`, `CMPSS`, `CMPSD`, `CMPPS`, `CMPPD` | Compare scalar/packed floating-point values, set flags or vector masks |
| **Integer Comparisons** | `PCMPGTB`, `PCMPGTW`, `PCMPGTD`, `PCMPGTQ`, `PCMPEQB`, `PCMPEQW`, `PCMPEQD`, `PCMPEQQ` | Compare packed integers, generate all-ones or all-zeros masks |
| **Shuffle/Permute** | `SHUFPS`, `SHUFPD`, `PSHUFD`, `PSHUFLW`, `PSHUFHW`, `UNPCKLPS`, `UNPCKLPD` | Rearrange vector elements according to patterns |
| **Data Movement** | `MOVDDUP`, `MOVSHDUP`, `MOVSLDUP` | Duplicate elements within vectors |
| **Conversions** | `PMOVSX*`, `PMOVZX*` | Sign-extend or zero-extend packed integers to wider types |
| **Shifts** | `PSRLDQ`, `VPSRLDQ`, `PSRLW`, `PSRLD`, `PSRLQ` | Shift vector elements or entire vectors |
| **String Operations** | `PCMPISTRI` | Compare strings with implicit length, used for string searching |
| **Control Registers** | `LDMXCSR`, `STMXCSR`, `VLDMXCSR`, `VSTMXCSR` | Load/store MXCSR control register |

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-5000]()

## Semantic Function Structure

SSE/AVX instruction semantics follow a consistent pattern:

```mermaid
graph LR
    subgraph "Semantic Function Template"
        TEMPLATE["template&lt;typename D, typename S1, typename S2&gt;<br/>DEF_SEM(INSTRUCTION_NAME, ...)"]
    end
    
    subgraph "Function Body Pattern"
        READ["Read operands<br/>FReadV32(src1)<br/>UReadV64(src2)"]
        CLEAR["Clear destination<br/>UClearV32(dst)"]
        COMPUTE["Compute operation<br/>Loop over elements<br/>Apply operation"]
        WRITE["Write result<br/>FWriteV32(dst, result)"]
        RETURN["return memory;"]
    end
    
    subgraph "Instruction Selection"
        ISEL_SSE["DEF_ISEL(INST_XMMpd_XMMpd) = FUNC&lt;V128W, V128, V128&gt;"]
        ISEL_SSE_MEM["DEF_ISEL(INST_XMMpd_MEMpd) = FUNC&lt;V128W, V128, MV128&gt;"]
        ISEL_AVX["DEF_ISEL(VINST_XMMdq_XMMdq_XMMdq) = FUNC&lt;VV128W, V128, V128&gt;"]
        ISEL_AVX_MEM["DEF_ISEL(VINST_XMMdq_XMMdq_MEMdq) = FUNC&lt;VV128W, V128, MV128&gt;"]
    end
    
    TEMPLATE --> READ
    READ --> CLEAR
    CLEAR --> COMPUTE
    COMPUTE --> WRITE
    WRITE --> RETURN
    
    TEMPLATE --> ISEL_SSE
    TEMPLATE --> ISEL_SSE_MEM
    TEMPLATE --> ISEL_AVX
    TEMPLATE --> ISEL_AVX_MEM
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:100-300]()

## Floating-Point Comparison Implementation

Floating-point comparisons are complex due to NaN handling, ordered vs unordered comparisons, and signaling behavior. The implementation uses a `FloatCompareOperator` enum and `CompareFloats` helper function.

### Float Compare Operator Enumeration

[lib/Arch/X86/Semantics/SSE.cpp:24-57]() defines 32 comparison predicates:

```mermaid
graph TB
    subgraph "FloatCompareOperator Enum"
        ORDERED["Ordered Comparisons<br/>kEqOrderedQuiet = 0<br/>kLtOrderedSignal = 1<br/>kLeOrderedSignal = 2<br/>..."]
        UNORDERED["Unordered Comparisons<br/>kUnorderedQuiet = 3<br/>kNeUnorderedQuiet = 4<br/>..."]
        SPECIAL["Special Cases<br/>kFalseOrderedQuiet = 11<br/>kTrueUnorderedQuiet = 15<br/>..."]
    end
    
    COMPARE_FUNC["CompareFloats&lt;T&gt;()<br/>line 60-98"]
    
    ORDERED --> COMPARE_FUNC
    UNORDERED --> COMPARE_FUNC
    SPECIAL --> COMPARE_FUNC
    
    COMPARE_FUNC --> CMPSS["CMPSS (scalar single)<br/>line 497-514"]
    COMPARE_FUNC --> CMPSD["CMPSD (scalar double)<br/>line 517-534"]
    COMPARE_FUNC --> CMPPS["CMPPS (packed single)<br/>line 557-579"]
    COMPARE_FUNC --> CMPPD["CMPPD (packed double)<br/>line 582-604"]
```

The `CompareFloats` function [lib/Arch/X86/Semantics/SSE.cpp:60-98]() implements the comparison logic:

```
CompareFloats(FloatCompareOperator op, T v1, T v2):
  - Check if unordered using __builtin_isunordered(v1, v2)
  - Switch on operator type
  - Return boolean result
  - Handle quiet vs signaling (affects exception behavior)
```

### Scalar Comparison Example: COMISS

The `COMISS` instruction [lib/Arch/X86/Semantics/SSE.cpp:101-133]() compares the low 32-bit floats and sets EFLAGS:

- **Unordered (NaN)**: ZF=1, PF=1, CF=1
- **Greater than**: ZF=0, PF=0, CF=0
- **Less than**: ZF=0, PF=0, CF=1
- **Equal**: ZF=1, PF=0, CF=0

The instruction also checks for signaling NaNs and calls `StopFailure()` if detected.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:101-193](), [tests/X86/SSE/MAXSD.S](), [tests/X86/SSE/MINSD.S]()

## Shuffle and Permute Instructions

Shuffle instructions rearrange vector elements according to immediate control bytes or patterns. These are essential for data layout transformations.

### SHUFPS Implementation

The `SHUFPS` instruction [lib/Arch/X86/Semantics/SSE.cpp:216-232]() shuffles packed single-precision values:

```mermaid
graph LR
    subgraph "SHUFPS Operation"
        SRC1["src1 (4x float32)<br/>[3][2][1][0]"]
        SRC2["src2 (4x float32)<br/>[3][2][1][0]"]
        IMM["imm8 control byte<br/>bits[1:0] select from src1<br/>bits[3:2] select from src1<br/>bits[5:4] select from src2<br/>bits[7:6] select from src2"]
        DST["dst (4x float32)<br/>[src2[sel3]][src2[sel2]]<br/>[src1[sel1]][src1[sel0]]"]
    end
    
    SRC1 --> DST
    SRC2 --> DST
    IMM --> DST
```

Implementation details from [lib/Arch/X86/Semantics/SSE.cpp:216-232]():
- Reads source vectors using `UReadV32`
- Extracts 2-bit selectors from immediate byte
- For first 2 elements: select from `src1` using bits [1:0] and [3:2]
- For last 2 elements: select from `src2` using bits [5:4] and [7:6]
- Uses `Select(i < 2, src1_vec, src2_vec)` to choose source vector
- Writes result using `UWriteV32`

### PSHUFD Implementation

The `PSHUFD` instruction [lib/Arch/X86/Semantics/SSE.cpp:271-290]() shuffles 32-bit doublewords within 128-bit lanes:

- Operates on 128-bit groups within vectors (for AVX, processes 2 lanes independently)
- Immediate byte contains 4 2-bit selectors (one per output dword)
- Each selector chooses which input dword to place in output position
- Supports both XMM (V128) and YMM (V256) variants

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:216-300](), [tests/X86/SSE/UNPCKLPS.S](), [tests/X86/SSE/UNPCKLPD.S]()

## Packed Integer Comparisons

Packed integer comparisons generate element-wise all-ones (-1) or all-zeros (0) masks based on comparison results. This enables conditional selection and masking operations.

### PCMP Macro Pattern

The implementation uses a macro [lib/Arch/X86/Semantics/SSE.cpp:395-411]() to generate comparison functions:

```
MAKE_PCMP(suffix, size, op):
  - Read signed vectors: SReadVsize(src1), SReadVsize(src2)
  - Clear destination: SClearVsize(dst)
  - Loop over elements:
    - Extract elements: SExtractVsize(src_vec, i)
    - Compare using op: SCmpGt, SCmpEq, etc.
    - Select result: -1 if true, 0 if false
    - Insert into result: SInsertVsize(dst_vec, i, res)
  - Write result: SWriteVsize(dst, dst_vec)
```

Generated comparisons include:
- `PCMPGTQ`, `PCMPGTW`, `PCMPGTB`, `PCMPGTD` (greater than, signed)
- `PCMPEQQ`, `PCMPEQW`, `PCMPEQB`, `PCMPEQD` (equality)

```mermaid
graph TB
    subgraph "Packed Comparison Example: PCMPGTB"
        SRC1["src1: [0x80, 0x10, 0x7F, 0x00]<br/>(signed bytes)"]
        SRC2["src2: [0x00, 0x20, 0x7F, 0xFF]<br/>(signed bytes)"]
        RESULT["result: [0x00, 0x00, 0x00, 0xFF]<br/>(0x80 > 0x00? No → 0x00)<br/>(0x10 > 0x20? No → 0x00)<br/>(0x7F > 0x7F? No → 0x00)<br/>(0x00 > 0xFF? Yes → 0xFF)"]
    end
    
    SRC1 --> COMPARE["Element-wise<br/>Signed Comparison"]
    SRC2 --> COMPARE
    COMPARE --> RESULT
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:395-492]()

## String Comparison: PCMPISTRI

The `PCMPISTRI` instruction [lib/Arch/X86/Semantics/SSE.cpp:787-910]() provides hardware-accelerated string searching with implicit null termination. This is one of the most complex SSE instructions.

### Control Byte Structure

The instruction uses a control byte to specify operation parameters:

| Bits | Field | Values |
|------|-------|--------|
| [1:0] | Input Format | 0=uint8, 1=uint16, 2=int8, 3=int16 |
| [3:2] | Aggregation Operation | 0=EqualAny, 1=Ranges, 2=EqualEach, 3=EqualOrdered |
| [5:4] | Polarity | 0=Positive, 1=Negative, 2=MaskedPositive, 3=MaskedNegative |
| [6] | Output Selection | 0=LeastSignificantIndex, 1=MostSignificantIndex |
| [7] | Reserved | Must be 0 |

### Implementation Flow

```mermaid
graph TB
    INPUT["src1 (pattern), src2 (string)<br/>control byte"]
    
    DETERMINE_LEN["Determine Lengths<br/>Scan for null terminators"]
    
    BOOL_RES["Build Boolean Result Matrix<br/>BitMatrix&lt;num_elems, num_elems&gt;<br/>Compare each element"]
    
    AGGREGATE["Aggregate Based on Operation<br/>AggregateEqualAny<br/>AggregateRanges<br/>AggregateEqualEach<br/>AggregateEqualOrdered"]
    
    INT_RES_1["Compute int_res_1<br/>16-bit intermediate result"]
    
    POLARITY["Apply Polarity<br/>Positive/Negative/Masked"]
    
    INT_RES_2["Compute int_res_2<br/>Final comparison result"]
    
    OUTPUT_SEL["Compute Output Index<br/>Find LSB or MSB of result"]
    
    SET_FLAGS["Set Flags<br/>CF = int_res_2 != 0<br/>ZF = src2_len < num_elems<br/>SF = src1_len < num_elems<br/>OF = bit 0 of int_res_2<br/>Write index to RCX"]
    
    INPUT --> DETERMINE_LEN
    DETERMINE_LEN --> BOOL_RES
    BOOL_RES --> AGGREGATE
    AGGREGATE --> INT_RES_1
    INT_RES_1 --> POLARITY
    POLARITY --> INT_RES_2
    INT_RES_2 --> OUTPUT_SEL
    OUTPUT_SEL --> SET_FLAGS
```

The implementation uses helper functions:
- `AggregateEqualAny` [lib/Arch/X86/Semantics/SSE.cpp:690-706](): Character set membership test
- `AggregateRanges` [lib/Arch/X86/Semantics/SSE.cpp:711-730](): Range checks (e.g., [a-z][A-Z])
- `AggregateEqualEach` [lib/Arch/X86/Semantics/SSE.cpp:733-752](): Element-wise equality
- `AggregateEqualOrdered` [lib/Arch/X86/Semantics/SSE.cpp:756-784](): Substring search (`strstr`)

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:630-918]()

## Data Movement and Duplication

### MOVDDUP

The `MOVDDUP` instruction duplicates the low 64 bits of the source across the entire destination:

- For XMM registers (128-bit): `dst[127:64] = src[63:0]`, `dst[63:0] = src[63:0]`
- For YMM registers (256-bit): Each 128-bit lane operates independently

Implementation in semantic form:
```
MOVDDUP(dst, src):
  - Read source as 64-bit vector
  - Duplicate low element to high element
  - Write result
```

### MOVSHDUP and MOVSLDUP

These instructions duplicate odd (high) or even (low) 32-bit elements:

- `MOVSHDUP`: Duplicates elements [1,1,3,3] from source [0,1,2,3]
- `MOVSLDUP`: Duplicates elements [0,0,2,2] from source [0,1,2,3]

Used for complex number processing and data layout conversions.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp](), [tests/X86/SSE/MOVDDUP.S](), [tests/X86/SSE/MOVSHDUP.S](), [tests/X86/SSE/MOVSLDUP.S]()

## Type Conversions: PMOVSX and PMOVZX

Sign-extension (`PMOVSX*`) and zero-extension (`PMOVZX*`) instructions widen packed integers:

| Instruction | Source | Destination | Operation |
|-------------|--------|-------------|-----------|
| `PMOVSXBW` | 8 × int8 | 8 × int16 | Sign-extend bytes to words |
| `PMOVSXBD` | 4 × int8 | 4 × int32 | Sign-extend bytes to dwords |
| `PMOVSXBQ` | 2 × int8 | 2 × int64 | Sign-extend bytes to qwords |
| `PMOVSXWD` | 4 × int16 | 4 × int32 | Sign-extend words to dwords |
| `PMOVSXWQ` | 2 × int16 | 2 × int64 | Sign-extend words to qwords |
| `PMOVSXDQ` | 2 × int32 | 2 × int64 | Sign-extend dwords to qwords |
| `PMOVZX*` | (same sources) | (same destinations) | Zero-extend instead of sign-extend |

These instructions are critical for efficiently promoting narrower integer types to wider ones in SIMD code.

**Sources:** [tests/X86/SSE/PMOVSX.S](), [tests/X86/SSE/PMOVZX.S]()

## SSE vs AVX Encoding Differences

```mermaid
graph TB
    subgraph "SSE Encoding (2-operand, destructive)"
        SSE_INST["ADDPS xmm0, xmm1"]
        SSE_SEM["ADDPS(dst, src)<br/>dst = dst + src<br/>Modifies dst"]
    end
    
    subgraph "AVX Encoding (3-operand, non-destructive)"
        AVX_INST["VADDPS xmm0, xmm1, xmm2"]
        AVX_SEM["VADDPS(dst, src1, src2)<br/>dst = src1 + src2<br/>Preserves src1 and src2"]
    end
    
    subgraph "Implementation"
        SHARED["template&lt;D, S1, S2&gt;<br/>DEF_SEM(ADDPS, D dst, S1 src1, S2 src2)<br/>Same semantic function"]
        
        ISEL_SSE["DEF_ISEL(ADDPS_XMMps_XMMps)<br/>= ADDPS&lt;V128W, V128, V128&gt;"]
        ISEL_AVX["IF_AVX(<br/>DEF_ISEL(VADDPS_XMMdq_XMMdq_XMMdq)<br/>= ADDPS&lt;VV128W, V128, V128&gt;<br/>)"]
    end
    
    SSE_INST --> SSE_SEM
    AVX_INST --> AVX_SEM
    
    SSE_SEM --> SHARED
    AVX_SEM --> SHARED
    
    SHARED --> ISEL_SSE
    SHARED --> ISEL_AVX
```

Key differences:
- SSE uses 2 operands; first operand is both source and destination
- AVX uses 3 operands (VEX prefix); destination is separate from sources
- AVX enables better register allocation by preserving source operands
- Semantic functions are shared; operand types distinguish encoding
- `IF_AVX` macros conditionally compile AVX variants based on `HAS_FEATURE_AVX`

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-5000]()

## Vector Type System

SSE/AVX operations use typed vector operands to ensure type safety and correct code generation:

| Type | Meaning | Size | Usage |
|------|---------|------|-------|
| `V128` | XMM register read | 128 bits | Source operand |
| `V128W` | XMM register write | 128 bits | Destination operand (SSE) |
| `VV128W` | XMM register write (VEX) | 128 bits | Destination operand (AVX) |
| `V256` | YMM register read | 256 bits | Source operand |
| `V256W` | YMM register write | 256 bits | Destination operand (SSE) |
| `VV256W` | YMM register write (VEX) | 256 bits | Destination operand (AVX) |
| `MV128` | 128-bit memory read | 128 bits | Memory source operand |
| `MV256` | 256-bit memory read | 256 bits | Memory source operand |
| `MV32`, `MV64` | Scalar memory read | 32/64 bits | Scalar memory operand |

Vector element access functions:
- `FReadV32`, `FReadV64`: Read as floating-point vectors
- `UReadV8`, `UReadV16`, `UReadV32`, `UReadV64`: Read as unsigned integer vectors
- `SReadV8`, `SReadV16`, `SReadV32`, `SReadV64`: Read as signed integer vectors
- `FExtractV32`, `UExtractV64`: Extract individual elements
- `FInsertV32`, `UInsertV64`: Insert individual elements
- `FWriteV32`, `UWriteV64`: Write entire vectors

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:100-1000]()

## Testing Framework

SSE/AVX instruction tests are located in [tests/X86/SSE/]() and follow consistent patterns:

### Test Structure

Each test file defines:
1. **Input macros**: Define test input values including edge cases
2. **Test cases**: Use `TEST_BEGIN_64` / `TEST_END_64` macros
3. **Instruction variants**: Test both register-register and register-memory forms
4. **AVX variants**: Conditionally test AVX encodings with `#if HAS_FEATURE_AVX`

### Example: MAXSD Tests

From [tests/X86/SSE/MAXSD.S:17-49]():

```
#define MAXSD_INPUTS_64
  - Normal values: 0.0, 1.2, 3.4, 2.3, 5.5
  - NaN values: QNaN, -QNaN, SNaN, -SNaN
  - Special values: inf, -inf, +0.0, -0.0
  - Mixed cases: 1.0 with QNaN, 1.0 with SNaN, 1.0 with inf
```

Test variants:
- `MAXSDv128v128`: Register-to-register form
- `MAXSDv128m64`: Register-to-memory form
- `VMAXSDv128v128v128`: AVX 3-operand register form
- `VMAXSDv128v128m64`: AVX 3-operand with memory

The test framework executes both native and lifted versions, then compares register state to validate semantic correctness. See [Test Execution and State Comparison](#5.3) for details on the comparison process.

**Sources:** [tests/X86/SSE/MAXSD.S](), [tests/X86/SSE/MINSD.S](), [tests/X86/SSE/MAXSS.S](), [tests/X86/SSE/MINSS.S](), [tests/X86/SSE/ADDSUB.S]()

## MXCSR Control Register

The MXCSR register controls SSE/AVX floating-point behavior:

- **Exception masks**: Control which floating-point exceptions are masked
- **Rounding mode**: Round to nearest, toward zero, toward +∞, toward -∞
- **Denormal control**: DAZ (Denormals Are Zero) and FTZ (Flush To Zero) flags
- **Exception flags**: Track which exceptions have occurred

Instructions:
- `LDMXCSR [mem]`: Load MXCSR from 32-bit memory location
- `STMXCSR [mem]`: Store MXCSR to 32-bit memory location
- `VLDMXCSR [mem]`: AVX version of LDMXCSR
- `VSTMXCSR [mem]`: AVX version of STMXCSR

These instructions are tested in [tests/X86/SSE/MXCSR.S]() and allow precise control over floating-point exception handling and rounding behavior.

**Sources:** [tests/X86/SSE/MXCSR.S]()

## Common Implementation Patterns

### Loop Unrolling with Pragmas

Most vector operations use `_Pragma("unroll")` to ensure loops are unrolled at compile time, enabling constant propagation and optimization:

```
_Pragma("unroll") for (std::size_t i = 0; i < num_elems; ++i) {
  // Process element i
}
```

### Element-wise Operations Template

```
template <typename D, typename S1, typename S2>
DEF_SEM(PACKED_OP, D dst, S1 src1, S2 src2) {
  auto src1_vec = ReadVector(src1);      // Read source 1
  auto src2_vec = ReadVector(src2);      // Read source 2
  auto dst_vec = ClearVector(dst);       // Clear destination
  auto num_elems = NumVectorElems(src1_vec);
  
  _Pragma("unroll")
  for (std::size_t i = 0; i < num_elems; ++i) {
    auto elem1 = ExtractElement(src1_vec, i);
    auto elem2 = ExtractElement(src2_vec, i);
    auto result = Operation(elem1, elem2);
    dst_vec = InsertElement(dst_vec, i, result);
  }
  
  WriteVector(dst, dst_vec);
  return memory;
}
```

### Immediate Operand Handling

Instructions with immediate operands check for valid ranges:

```
auto op = Read(src3);
if (op >= 32) {
  StopFailure();  // Invalid immediate value
}
```

This ensures undefined behavior is caught and reported during lifting.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:200-1000]()

---

