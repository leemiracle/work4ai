<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · extra page X87 FPU Instructions · fetched 2026-11-16 -->

# X87 FPU Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/SSE.cpp](lib/Arch/X86/Semantics/SSE.cpp)
- [lib/Arch/X86/Semantics/X87.cpp](lib/Arch/X86/Semantics/X87.cpp)
- [tests/X86/CONVERT/CVTSD2SI.S](tests/X86/CONVERT/CVTSD2SI.S)
- [tests/X86/CONVERT/CVTSS2SI.S](tests/X86/CONVERT/CVTSS2SI.S)
- [tests/X86/MMX/POR.S](tests/X86/MMX/POR.S)
- [tests/X86/SSE/ADDSUB.S](tests/X86/SSE/ADDSUB.S)
- [tests/X86/SSE/MOVDDUP.S](tests/X86/SSE/MOVDDUP.S)
- [tests/X86/SSE/MOVSHDUP.S](tests/X86/SSE/MOVSHDUP.S)
- [tests/X86/SSE/MOVSLDUP.S](tests/X86/SSE/MOVSLDUP.S)
- [tests/X86/SSE/PMOVSX.S](tests/X86/SSE/PMOVSX.S)
- [tests/X86/SSE/PMOVZX.S](tests/X86/SSE/PMOVZX.S)
- [tests/X86/X87/FADD.S](tests/X86/X87/FADD.S)
- [tests/X86/X87/FCOM.S](tests/X86/X87/FCOM.S)
- [tests/X86/X87/MISC.S](tests/X86/X87/MISC.S)

</details>



## Purpose and Scope

This document describes the implementation of X87 FPU (Floating-Point Unit) instruction semantics in Remill. The X87 FPU is the legacy floating-point coprocessor architecture for x86 processors, operating on a stack-based register model with eight 80-bit floating-point registers.

This page covers X87-specific instructions and their semantic implementations. For general X86 instruction semantics, see [X86 Instruction Semantics](#4.1). For SSE/AVX floating-point instructions that operate on XMM/YMM registers, see [SSE and AVX Instructions](#4.1.1).

---

## X87 Stack Architecture

The X87 FPU uses a stack-based architecture with eight 80-bit registers (ST0-ST7), where ST0 is the top of stack. The stack operates in a circular fashion, and operations typically work on ST0 and other stack elements.

### Stack Register Model

```mermaid
graph TB
    subgraph "X87 Register Stack"
        ST0["ST(0) - Top of Stack<br/>80-bit float80_t"]
        ST1["ST(1)<br/>80-bit float80_t"]
        ST2["ST(2)<br/>80-bit float80_t"]
        ST3["ST(3)<br/>80-bit float80_t"]
        ST4["ST(4)<br/>80-bit float80_t"]
        ST5["ST(5)<br/>80-bit float80_t"]
        ST6["ST(6)<br/>80-bit float80_t"]
        ST7["ST(7)<br/>80-bit float80_t"]
    end
    
    subgraph "FPU State Structure"
        TOP["state.x87.fxsave.swd.top<br/>(3-bit stack pointer)"]
        STATUS["state.sw<br/>(status word flags)"]
        CONTROL["state.x87.fxsave.cwd<br/>(control word)"]
        TAG["state.x87.fxsave.ftw<br/>(tag word)"]
    end
    
    subgraph "Stack Operations"
        PUSH["PUSH_X87_STACK(x)<br/>Decrements TOP<br/>Shifts registers"]
        POP["POP_X87_STACK()<br/>Increments TOP<br/>Shifts registers"]
    end
    
    ST0 --> PUSH
    ST0 --> POP
    TOP --> PUSH
    TOP --> POP
    PUSH --> ST0
    POP --> ST0
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:20-52]()

---

## Stack Manipulation Macros

The implementation uses two fundamental macros for stack operations:

### PUSH_X87_STACK Macro

The `PUSH_X87_STACK(x)` macro performs the following operations:
1. Rotates all stack registers (ST7 ← ST6 ← ... ← ST1 ← ST0)
2. Writes the new value to ST0
3. Decrements the stack top pointer modulo 8

### POP_X87_STACK Macro

The `POP_X87_STACK()` macro performs:
1. Saves the current ST0 value
2. Rotates all stack registers (ST0 ← ST1 ← ... ← ST6 ← ST7)
3. Increments the stack top pointer modulo 8
4. Returns the saved value

```mermaid
sequenceDiagram
    participant Code as "Instruction"
    participant Macro as "PUSH/POP Macro"
    participant Stack as "state.st.elems[]"
    participant TOP as "state.x87.fxsave.swd.top"
    
    Code->>Macro: PUSH_X87_STACK(value)
    Macro->>Stack: Rotate ST7←ST6←...←ST0
    Macro->>Stack: Write value to ST0
    Macro->>TOP: (top + 7) % 8
    
    Code->>Macro: POP_X87_STACK()
    Macro->>Stack: Save ST0
    Macro->>Stack: Rotate ST0←ST1←...←ST7
    Macro->>TOP: (top + 9) % 8
    Macro-->>Code: Return saved value
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:20-52]()

---

## Instruction Categories

### Load and Store Operations

X87 load operations push values onto the FPU stack, while store operations write values from the stack to memory or registers.

| Instruction | Description | Semantic Function | Source Type |
|------------|-------------|-------------------|-------------|
| `FLD` | Load floating-point | `FLD`, `FLDmem`, `FLDfromstack` | float32, float64, float80, ST(i) |
| `FILD` | Load integer | `FILD` | int16, int32, int64 |
| `FBLD` | Load BCD | `FBLD` | 80-bit BCD |
| `FST` | Store floating-point | `FST`, `FSTmem` | float32, float64, ST(i) |
| `FSTP` | Store and pop | `FSTP`, `FSTPmem` | float32, float64, float80, ST(i) |
| `FIST` | Store integer | `FISTm16`, `FISTm32` | int16, int32 |
| `FISTP` | Store integer and pop | `FISTPm16`, `FISTPm32`, `FISTPm64` | int16, int32, int64 |
| `FISTTP` | Store integer (truncate) and pop | `FISTTPm16`, `FISTTPm32`, `FISTTPm64` | int16, int32, int64 |
| `FBSTP` | Store BCD and pop | `FBSTP` | 80-bit BCD |

#### Load Constant Instructions

The X87 provides instructions to push mathematical constants:

| Instruction | Constant | Value |
|------------|----------|-------|
| `FLD1` | +1.0 | `DoFLD1` |
| `FLDZ` | +0.0 | `DoFLDZ` |
| `FLDPI` | π | `DoFLDPI` |
| `FLDL2E` | log₂(e) | `DoFLDL2E` |
| `FLDL2T` | log₂(10) | `DoFLDL2T` |
| `FLDLG2` | log₁₀(2) | `DoFLDLG2` |
| `FLDLN2` | ln(2) | `DoFLDLN2` |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:76-210](), [lib/Arch/X86/Semantics/X87.cpp:426-444](), [lib/Arch/X86/Semantics/X87.cpp:726-902]()

---

### Arithmetic Operations

X87 arithmetic instructions operate on the FPU stack, typically using ST0 as one operand.

```mermaid
graph TB
    subgraph "Arithmetic Instruction Flow"
        OP["Arithmetic Instruction<br/>(FADD, FSUB, FMUL, FDIV)"]
        SRC1["Source 1<br/>(ST0 or ST(i))"]
        SRC2["Source 2<br/>(ST(i), memory, or integer)"]
        CHECKED["CheckedFloatBinOp()<br/>(Exception handling)"]
        RESULT["Result written to destination"]
        STATE["Update state.sw flags<br/>(exception bits)"]
    end
    
    OP --> SRC1
    OP --> SRC2
    SRC1 --> CHECKED
    SRC2 --> CHECKED
    CHECKED --> STATE
    CHECKED --> RESULT
```

#### Basic Arithmetic

| Operation | Template | Variants | ISEL Mappings |
|-----------|----------|----------|---------------|
| Addition | `FADD`, `FADDmem`, `FADDP`, `FIADD` | ST(0)±mem, ST(i)±ST(0), with/without pop, integer | `FADD_ST0_MEMmem32real`, `FADD_ST0_X87`, `FADDP_X87_ST0`, `FIADD_ST0_MEMmem32int` |
| Subtraction | `FSUB`, `FSUBmem`, `FSUBP`, `FISUB`, `FSUBR`, `FSUBRmem`, `FSUBRP`, `FISUBR` | Forward and reverse | `FSUB_ST0_MEMmem32real`, `FSUBR_ST0_X87`, `FSUBP_X87_ST0` |
| Multiplication | `FMUL`, `FMULmem`, `FMULP`, `FIMUL` | ST(0)×mem, ST(i)×ST(0) | `FMUL_ST0_MEMmem32real`, `FMUL_X87_ST0`, `FMULP_X87_ST0` |
| Division | `FDIV`, `FDIVmem`, `FDIVP`, `FIDIV`, `FDIVR`, `FDIVRmem`, `FDIVRP`, `FIDIVR` | Forward and reverse | `FDIV_ST0_MEMmem32real`, `FDIVR_X87_ST0`, `FDIVP_X87_ST0` |

The "R" variants (reverse) swap the operand order: `FSUBR` computes `src2 - src1` instead of `src1 - src2`.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:461-724]()

---

### Transcendental Functions

X87 provides hardware support for common mathematical functions:

```mermaid
graph LR
    subgraph "Transcendental Function Implementation"
        INPUT["ST(0) input"]
        CHECK["Check for special values<br/>(NaN, Infinity, Denormal)"]
        COMPUTE["Compute function<br/>(FSin80, FCos80, etc.)"]
        FLAGS["Update exception flags<br/>(state.sw.ie, pe, de)"]
        RESULT["Write to ST(0)"]
    end
    
    INPUT --> CHECK
    CHECK --> COMPUTE
    COMPUTE --> FLAGS
    FLAGS --> RESULT
```

#### Trigonometric Functions

| Instruction | Description | Semantic Function | Stack Effect |
|-------------|-------------|-------------------|--------------|
| `FSIN` | Sine | `DoFSIN` | ST(0) ← sin(ST(0)) |
| `FCOS` | Cosine | `DoFCOS` | ST(0) ← cos(ST(0)) |
| `FSINCOS` | Sine and cosine | `DoFSINCOS` | ST(0) ← sin(old ST(0)), push cos(old ST(0)) |
| `FPTAN` | Partial tangent | `DoFPTAN` | ST(0) ← tan(ST(0)), push 1.0 |
| `FPATAN` | Partial arctangent | `DoFPATAN` | ST(1) ← atan(ST(1)/ST(0)), pop |

#### Other Mathematical Functions

| Instruction | Description | Semantic Function | Operation |
|-------------|-------------|-------------------|-----------|
| `FSQRT` | Square root | `DoFSQRT` | ST(0) ← √(ST(0)) |
| `FABS` | Absolute value | `DoFABS` | ST(0) ← \|ST(0)\| |
| `FCHS` | Change sign | `DoFCHS` | ST(0) ← -ST(0) |
| `FRNDINT` | Round to integer | (via test) | ST(0) ← round(ST(0)) |
| `FSCALE` | Scale by power of 2 | `DoFSCALE` | ST(0) ← ST(0) × 2^⌊ST(1)⌋ |
| `F2XM1` | 2^x - 1 | `DoF2XM1` | ST(0) ← 2^ST(0) - 1 |
| `FYL2X` | y × log₂(x) | (via test) | ST(1) ← ST(1) × log₂(ST(0)), pop |
| `FYL2XP1` | y × log₂(x+1) | (via test) | ST(1) ← ST(1) × log₂(ST(0)+1), pop |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:212-364](), [lib/Arch/X86/Semantics/X87.cpp:450-460](), [tests/X86/X87/MISC.S:78-337]()

---

### Remainder Operations

| Instruction | Description | Semantic Function | Operation |
|-------------|-------------|-------------------|-----------|
| `FPREM` | Partial remainder (C-style) | `DoFPREM` | ST(0) ← remainder(ST(0), ST(1)) using fmod |
| `FPREM1` | IEEE partial remainder | `DoFPREM1` | ST(0) ← remainder(ST(0), ST(1)) using IEEE remainder |

Both instructions update condition code bits (C0, C1, C2, C3) with quotient information.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:366-395](), [tests/X86/X87/MISC.S:131-161]()

---

### Comparison Operations

X87 comparison instructions compare ST(0) with another operand and set status flags.

```mermaid
graph TB
    subgraph "Comparison Instruction Types"
        FCOM["FCOM family<br/>Sets FPU status word"]
        FCOMI["FCOMI family<br/>Sets EFLAGS"]
        FTST["FTST<br/>Compare with 0.0"]
        FXAM["FXAM<br/>Examine value type"]
    end
    
    subgraph "Flag Updates"
        FPU_FLAGS["FPU Status Word<br/>(C0, C1, C2, C3)"]
        EFLAGS["EFLAGS<br/>(ZF, PF, CF)"]
    end
    
    FCOM --> FPU_FLAGS
    FCOMI --> EFLAGS
    FTST --> FPU_FLAGS
    FXAM --> FPU_FLAGS
```

#### FCOM Family

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FCOM` | Compare | `FCOM` | Compare ST(0) with ST(i) or memory |
| `FCOMP` | Compare and pop | `FCOMP` | Compare then pop stack |
| `FCOMPP` | Compare and pop twice | `FCOMPP` | Compare ST(0) with ST(1), pop twice |
| `FUCOM` | Unordered compare | Similar to FCOM | Like FCOM but quieter NaN handling |
| `FUCOMP` | Unordered compare and pop | Similar to FCOMP | Like FCOMP with quiet NaN |
| `FUCOMPP` | Unordered compare and pop twice | Similar to FCOMPP | Like FCOMPP with quiet NaN |

#### FCOMI Family (Pentium Pro+)

These instructions write comparison results directly to EFLAGS:

| Instruction | Description | Effect |
|-------------|-------------|--------|
| `FCOMI` | Compare and set EFLAGS | Compare ST(0) with ST(i), set ZF/PF/CF |
| `FCOMIP` | Compare, set EFLAGS, and pop | Like FCOMI then pop |
| `FUCOMI` | Unordered compare and set EFLAGS | Like FCOMI with quiet NaN |
| `FUCOMIP` | Unordered compare, set EFLAGS, and pop | Like FUCOMI then pop |

#### Other Comparison Operations

| Instruction | Description | Semantic Function |
|-------------|-------------|-------------------|
| `FTST` | Test (compare with 0.0) | (via test file) |
| `FXAM` | Examine ST(0) | (via test file) |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:987-1089](), [tests/X86/X87/FCOM.S:1-101](), [tests/X86/X87/MISC.S:233-305]()

---

### Stack Management Operations

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FXCH` | Exchange registers | `FXCH` | Swap ST(0) and ST(i) |
| `FINCSTP` | Increment stack pointer | `DoFINCSTP` | Equivalent to POP without reading |
| `FDECSTP` | Decrement stack pointer | `DoFDECSTP` | Equivalent to PUSH without writing |
| `FFREE` | Free register | (via test) | Mark register as empty |
| `FFREEP` | Free register and pop | (via test) | Mark register empty and pop |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:871-902](), [lib/Arch/X86/Semantics/X87.cpp:969-1004](), [tests/X86/X87/MISC.S:29-38]()

---

### State Management Operations

```mermaid
graph TB
    subgraph "FPU State Management"
        FNOP["FNOP<br/>No operation"]
        FWAIT["FWAIT<br/>Wait for FPU"]
        FNCLEX["FNCLEX<br/>Clear exceptions"]
        FINIT["FINIT<br/>Initialize FPU"]
    end
    
    subgraph "State Effects"
        EXCEPTION["Clear exception flags<br/>(state.sw.ie, de, ze, etc.)"]
        CONDITION["Clear condition codes<br/>(state.sw.c0, c1, c2, c3)"]
        WAIT["Check pending exceptions<br/>(__remill_fpu_exception_test)"]
    end
    
    FWAIT --> WAIT
    FNCLEX --> EXCEPTION
    FNCLEX --> CONDITION
    FNOP --> |"No state change"| FNOP
```

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FNOP` | No operation | `FPU_NOP` | Sets IP/OP only |
| `FWAIT` | Wait for FPU | `DoFWAIT` | Clears any detected exceptions |
| `FNCLEX` | Clear exceptions (no wait) | `DoFNCLEX` | Clears all exception flags and condition codes |
| `FCLEX` | Clear exceptions (with wait) | FWAIT + FNCLEX | Wait then clear exceptions |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:397-423](), [lib/Arch/X86/Semantics/X87.cpp:445-448](), [tests/X86/X87/MISC.S:24-48]()

---

## Implementation Details

### Semantic Definition Macros

The X87 implementation uses specialized macros for defining instruction semantics:

#### DEF_FPU_SEM Macro

```cpp
#define DEF_FPU_SEM(name, ...) DEF_SEM(name, ##__VA_ARGS__, PC pc, I16 fop)
```

This macro extends `DEF_SEM` to automatically include:
- `PC pc` - Program counter for the current instruction
- `I16 fop` - FPU opcode (11-bit value for FPU instruction pointer tracking)

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:73]()

#### FPU State Update Macros

```cpp
#define SetFPUIpOp() \
  do { \
    state.x87.fxsave.fop = Read(fop); \
    IF_32BIT(state.x87.fxsave32.ip = Read(pc);) \
    IF_32BIT(state.x87.fxsave32.cs.flat = state.seg.cs.flat;) \
    IF_64BIT(state.x87.fxsave64.ip = Read(pc);) \
  } while (false)

#define SetFPUDp(mem) \
  do { \
    IF_32BIT(state.x87.fxsave32.dp = AddressOf(mem);) \
    IF_32BIT(state.x87.fxsave32.ds.flat = state.seg.ds.flat;) \
    IF_64BIT(state.x87.fxsave64.dp = AddressOf(mem);) \
  } while (false)
```

These macros maintain FPU state compatibility with the FXSAVE/FXRSTOR instruction format by tracking:
- Last instruction pointer (IP) and opcode (FOP)
- Last data pointer (DP) for memory operands
- Segment selectors (32-bit mode only)

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:56-71]()

---

### Exception Handling

X87 operations update status word exception flags in `state.sw`:

| Flag | Bit | Meaning | Set By |
|------|-----|---------|--------|
| `ie` | Invalid Exception | Invalid operation (NaN, ∞, etc.) | Most operations on special values |
| `de` | Denormal Exception | Denormalized operand | Load operations |
| `ze` | Zero Divide Exception | Division by zero | Division operations |
| `oe` | Overflow Exception | Result too large | Arithmetic operations |
| `ue` | Underflow Exception | Result too small | Arithmetic operations |
| `pe` | Precision Exception | Inexact result | Rounding operations |

```mermaid
graph TB
    subgraph "Exception Detection Flow"
        INPUT["Input operands"]
        CHECK_NAN["IsSignalingNaN()<br/>IsInfinite()<br/>IsDenormal()"]
        CHECK_RESULT["Check result properties<br/>(overflow, precision)"]
        OPERATION["CheckedFloatBinOp() or<br/>CheckedFloatUnaryOp()"]
        FLAGS["Update state.sw flags"]
        RESULT["Return result"]
    end
    
    INPUT --> CHECK_NAN
    CHECK_NAN --> OPERATION
    OPERATION --> CHECK_RESULT
    CHECK_RESULT --> FLAGS
    FLAGS --> RESULT
```

Example from `DoFSQRT`:

```cpp
state.sw.ie |= IsSignalingNaN(st0) | IsNegative(st0);
state.sw.de |= IsDenormal(st0);
auto res = CheckedFloatUnaryOp(state, FSqrt80, st0);
if (!IsNaN(res)) {
  state.sw.pe = IsImprecise(res);
}
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:309-327](), [lib/Arch/X86/Semantics/X87.cpp:240-263]()

---

### Type Conversion Helpers

The implementation provides helper functions for integer conversions:

#### ConvertToInt Helper

Used by `FIST` and `FISTP` instructions to convert from float80 to integer:

```mermaid
sequenceDiagram
    participant INST as "FIST/FISTP"
    participant HELPER as "ConvertToInt()"
    participant ROUND as "FRoundUsingMode80()"
    participant CAST as "Casting function"
    participant CHECK as "CheckedFloatUnaryOp()"
    participant FLAGS as "Exception Flags"
    
    INST->>HELPER: Input float80_t
    HELPER->>ROUND: Round using current mode
    ROUND-->>HELPER: Rounded value
    HELPER->>CAST: Cast to integer type
    HELPER->>CHECK: Validate conversion
    CHECK->>FLAGS: Set ie/pe if needed
    HELPER-->>INST: Integer result
```

The function checks:
1. Whether the conversion is representable in the target integer type
2. Whether precision was lost during rounding
3. Whether the input was infinity or NaN

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:806-830](), [lib/Arch/X86/Semantics/X87.cpp:832-869]()

#### TruncateToInt Helper

Used by `FISTTP` instructions to convert with truncation (round toward zero):

Similar to `ConvertToInt` but uses `FTruncTowardZero80()` instead of `FRoundUsingMode80()`.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:906-931](), [lib/Arch/X86/Semantics/X87.cpp:933-967]()

---

### BCD Operations

The X87 FPU supports packed Binary-Coded Decimal (BCD) format:

#### FBLD - Load BCD

Decodes an 80-bit packed BCD value into a float80_t:

```cpp
native_float80_t val = 0.0;  // Decoded BCD value
native_float80_t mag = 1.0;  // Magnitude of decimal position

// Iterate through pairs of digits, encoded as bytes
for (addr_t i = 0; i < sizeof(src1_bcd.digit_pairs); i++) {
  auto b = src1_bcd.digit_pairs[i].u8;
  auto lo = b & 0xf;
  auto hi = b >> 4;
  
  // Accumulate positional decimal value
  val += static_cast<native_float80_t>(lo) * mag;
  mag *= 10.0;
  val += static_cast<native_float80_t>(hi) * mag;
  mag *= 10.0;
}

if (src1_bcd.is_negative) {
  val = -val;
}
```

#### FBSTP - Store BCD

Encodes a float80_t into an 80-bit packed BCD value:

```cpp
auto rounded = FRoundUsingMode(read);
auto rounded_abs = FAbs(rounded);

// Range check: max BCD value is 999999999999999999
constexpr native_float80_t max_bcd80_float = 1e18 - 65;
auto out_of_range = rounded_abs > max_bcd80_float;

// Encode as packed BCD
for (uint64_t i = 0; i < sizeof(out_bcd.digit_pairs); i++) {
  out_bcd.digit_pairs[i].pair.lsd = static_cast<uint8_t>(casted % 10);
  casted /= 10;
  out_bcd.digit_pairs[i].pair.msd = static_cast<uint8_t>(casted % 10);
  casted /= 10;
}
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:76-108](), [lib/Arch/X86/Semantics/X87.cpp:727-775]()

---

## FPU State Structure Mapping

```mermaid
graph TB
    subgraph "State Structure"
        STATE["State"]
        ST["state.st.elems[8]<br/>(float80_t registers)"]
        X87["state.x87"]
        SW["state.sw<br/>(status word)"]
    end
    
    subgraph "FPU Status Word (state.sw)"
        IE["ie - Invalid Exception"]
        DE["de - Denormal Exception"]
        ZE["ze - Zero Divide"]
        OE["oe - Overflow"]
        UE["ue - Underflow"]
        PE["pe - Precision"]
        C0["c0 - Condition Code 0"]
        C1["c1 - Condition Code 1"]
        C2["c2 - Condition Code 2"]
        C3["c3 - Condition Code 3"]
    end
    
    subgraph "FXSAVE Structure (state.x87.fxsave)"
        CWD["cwd - Control Word"]
        SWD["swd - Status Word<br/>swd.top (stack pointer)"]
        FTW["ftw - Tag Word"]
        FOP["fop - Last Opcode"]
        IP32["fxsave32.ip/cs (32-bit)"]
        DP32["fxsave32.dp/ds (32-bit)"]
        IP64["fxsave64.ip (64-bit)"]
        DP64["fxsave64.dp (64-bit)"]
    end
    
    STATE --> ST
    STATE --> X87
    STATE --> SW
    X87 --> CWD
    X87 --> SWD
    X87 --> FTW
    X87 --> FOP
    X87 --> IP32
    X87 --> DP32
    X87 --> IP64
    X87 --> DP64
    SW --> IE
    SW --> DE
    SW --> C0
    SW --> C1
    SW --> C2
    SW --> C3
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:56-71]()

---

## Testing Framework

X87 instruction tests are organized by functional category:

### Test File Organization

| File | Purpose | Key Instructions Tested |
|------|---------|------------------------|
| `tests/X86/X87/MISC.S` | General operations | FABS, FCHS, FCOS, FSIN, FSQRT, FPREM, FSCALE, F2XM1, FXAM, FTST |
| `tests/X86/X87/FCOM.S` | Comparison operations | FCOM, FCOMP, FCOMPP, FCOMI, FCOMIP |
| `tests/X86/X87/FADD.S` | Addition operations | FADD, FADDP, FIADD |

### Test Input Patterns

Tests use special floating-point values to verify edge case handling:

```cpp
#define SNAN_32 0x7fbfffff  // Signaling NaN (32-bit)
#define SNAN_64 0x7ff0000000000001  // Signaling NaN (64-bit)
#define QNAN_32 0x7fffffff  // Quiet NaN (32-bit)
#define QNAN_64 0x7ff8000000000001  // Quiet NaN (64-bit)

TEST_INPUTS(
    QNAN_64,
    SNAN_64,
    0x7ff0000000000000,  // +inf
    0xfff0000000000000,  // -inf
    0x3fe0000000000000,  // 0.5
    0xbfe0000000000000   // -0.5
)
```

### Test Execution Pattern

Example test structure for FADD:

```asm
TEST_BEGIN_64(FADDst1, 2)
TEST_INPUTS(TEST_INPUTS_MMX_QWORD)
    push ARG1_64           ; Load first operand
    fld QWORD PTR [rsp]    ; Push onto FPU stack (ST0)
    push ARG2_64           ; Load second operand
    fld QWORD PTR [rsp]    ; Push onto FPU stack (now ST0, previous is ST1)
    fadd st(1)             ; Add ST0 and ST1, result in ST0
TEST_END_64
```

**Sources:** [tests/X86/X87/MISC.S:1-338](), [tests/X86/X87/FCOM.S:1-101](), [tests/X86/X87/FADD.S:1-75]()

---

## Instruction Selection (ISEL) Mappings

The semantic functions are connected to specific instruction encodings through `DEF_ISEL` macros:

### Example ISEL Mappings

```cpp
// Load instructions
DEF_ISEL(FILD_ST0_MEMmem16int) = FILD<M16>;
DEF_ISEL(FILD_ST0_MEMmem32int) = FILD<M32>;
DEF_ISEL(FILD_ST0_MEMm64int) = FILD<M64>;

DEF_ISEL(FLD_ST0_MEMmem32real) = FLDmem<MF32>;
DEF_ISEL(FLD_ST0_X87) = FLDfromstack;
DEF_ISEL(FLD_ST0_MEMm64real) = FLDmem<MF64>;
DEF_ISEL(FLD_ST0_MEMmem80real) = FLDmem<MF80>;

// Arithmetic instructions
DEF_ISEL(FADD_ST0_MEMmem32real) = FADDmem<MF32>;
DEF_ISEL(FADD_ST0_X87) = FADD<RF80W>;
DEF_ISEL(FADDP_X87_ST0) = FADDP<RF80W>;
DEF_ISEL(FIADD_ST0_MEMmem32int) = FIADD<M32>;

// Transcendental functions
DEF_ISEL(FABS) = DoFABS;
DEF_ISEL(FCHS) = DoFCHS;
DEF_ISEL(FCOS) = DoFCOS;
DEF_ISEL(FSIN) = DoFSIN;
DEF_ISEL(FSQRT) = DoFSQRT;
```

The ISEL system matches instruction opcodes (decoded by XED) to semantic template instantiations.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:426-967]()

---

