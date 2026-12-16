<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page AArch64 Architecture · fetched 2026-11-16 -->

# AArch64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp](src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp](src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp)
- [src/libtriton/arch/arm/armOperandProperties.cpp](src/libtriton/arch/arm/armOperandProperties.cpp)
- [src/libtriton/bindings/python/namespaces/initVASNamespace.cpp](src/libtriton/bindings/python/namespaces/initVASNamespace.cpp)
- [src/libtriton/includes/triton/aarch64Semantics.hpp](src/libtriton/includes/triton/aarch64Semantics.hpp)
- [src/libtriton/includes/triton/armOperandProperties.hpp](src/libtriton/includes/triton/armOperandProperties.hpp)
- [src/testers/aarch64/unicorn_test_aarch64.py](src/testers/aarch64/unicorn_test_aarch64.py)
- [src/testers/unittests/test_github_issues.py](src/testers/unittests/test_github_issues.py)

</details>



## Overview

This document covers Triton's support for the AArch64 (ARM 64-bit) architecture. AArch64 is a clean 64-bit RISC architecture with 64 general-purpose registers, 32 SIMD/floating-point registers, and comprehensive SIMD capabilities. Triton implements semantics for 150+ AArch64 instructions, supporting arithmetic, logical, memory, control flow, and vector operations.

AArch64 features a simple condition code system (N, Z, C, V flags) and supports flexible operand modifiers including shifts and extends. The architecture is commonly found in ARM Cortex-A series processors and Apple Silicon.

For information about other supported architectures, see [x86/x86_64 Architecture](#2.2.2) or [ARM32 Architecture](#2.2.4).

## Register Architecture

AArch64 provides a rich register set organized into general-purpose and vector/SIMD registers.

### General-Purpose Registers

AArch64 has 31 general-purpose registers accessible in 64-bit (X registers) or 32-bit (W registers) forms:

| Register Type | Count | Names | Size |
|---------------|-------|-------|------|
| 64-bit GPRs | 31 | X0-X30 | 64 bits |
| 32-bit GPRs | 31 | W0-W30 | 32 bits (lower half of X) |
| Stack Pointer | 1 | SP | 64 bits |
| Program Counter | 1 | PC | 64 bits |
| Zero Register | 1 | XZR/WZR | 64/32 bits (always reads 0) |
| Link Register | 1 | X30 (LR) | 64 bits |

### Vector and SIMD Registers

| Register Type | Count | Names | Size | Purpose |
|---------------|-------|-------|------|---------|
| SIMD/FP registers | 32 | V0-V31 | 128 bits | Vector operations |
| Scalar FP/SIMD | 32 | Q0-Q31 | 128 bits | Quad-word access |
| Scalar FP/SIMD | 32 | D0-D31 | 64 bits | Double-word access |
| Scalar FP/SIMD | 32 | S0-S31 | 32 bits | Single-word access |
| Scalar FP/SIMD | 32 | H0-H31 | 16 bits | Half-word access |
| Scalar FP/SIMD | 32 | B0-B31 | 8 bits | Byte access |

### System Registers

AArch64 includes various system registers for processor state and control:
- **NZCV**: Condition flags (Negative, Zero, Carry, oVerflow)
- **FPCR**: Floating-Point Control Register
- **FPSR**: Floating-Point Status Register
- **TPIDR_EL0**: Thread Pointer Register

AArch64 Architecture Components Diagram:
```mermaid
graph TB
    subgraph "AArch64 CPU State"
        GPR["General Purpose Registers<br/>X0-X30 (64-bit)<br/>W0-W30 (32-bit)<br/>SP, PC, LR"]
        SIMD["SIMD/FP Registers<br/>V0-V31 (128-bit)<br/>Q/D/S/H/B views"]
        FLAGS["Condition Flags<br/>N, Z, C, V"]
        SYSREG["System Registers<br/>FPCR, FPSR, TPIDR_EL0"]
    end
    
    subgraph "Processing Pipeline"
        INST["Instruction Bytes"]
        CAPSTONE["Capstone Disassembler"]
        SPECS["AArch64Specifications<br/>ID mappings"]
        SEM["AArch64Semantics<br/>150+ instruction handlers"]
    end
    
    INST --> CAPSTONE
    CAPSTONE --> SPECS
    SPECS --> SEM
    SEM --> GPR
    SEM --> SIMD
    SEM --> FLAGS
    SEM --> SYSREG
```

Sources: [src/libtriton/includes/triton/aarch64Specifications.hpp](), [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp:21-40]()

## Condition Codes and Flags

AArch64 uses a simple four-flag condition code system stored in the NZCV register. These flags are updated by arithmetic and comparison instructions, and checked by conditional instructions.

### Flag Register (NZCV)

| Flag | Bit | Name | Description | Set When |
|------|-----|------|-------------|----------|
| N | 31 | Negative | Result is negative | MSB of result is 1 |
| Z | 30 | Zero | Result is zero | Result equals 0 |
| C | 29 | Carry | Carry occurred | Unsigned overflow in addition, or no borrow in subtraction |
| V | 28 | Overflow | Signed overflow | Signed overflow in addition/subtraction |

### Condition Codes

AArch64 instructions can be conditionally executed based on flag states:

| Code | Meaning | Flags Checked | Description |
|------|---------|---------------|-------------|
| EQ | Equal | Z == 1 | Zero flag set |
| NE | Not Equal | Z == 0 | Zero flag clear |
| CS/HS | Carry Set / Unsigned Higher or Same | C == 1 | Carry flag set |
| CC/LO | Carry Clear / Unsigned Lower | C == 0 | Carry flag clear |
| MI | Minus/Negative | N == 1 | Negative flag set |
| PL | Plus/Positive or Zero | N == 0 | Negative flag clear |
| VS | Overflow Set | V == 1 | Overflow flag set |
| VC | Overflow Clear | V == 0 | Overflow flag clear |
| HI | Unsigned Higher | C == 1 && Z == 0 | Unsigned greater than |
| LS | Unsigned Lower or Same | C == 0 \|\| Z == 1 | Unsigned less than or equal |
| GE | Signed Greater or Equal | N == V | Signed >= |
| LT | Signed Less Than | N != V | Signed < |
| GT | Signed Greater Than | Z == 0 && N == V | Signed > |
| LE | Signed Less or Equal | Z == 1 \|\| N != V | Signed <= |
| AL | Always | - | Unconditional (default) |

Condition Code Evaluation Flow:
```mermaid
flowchart TD
    INST["Conditional Instruction<br/>(e.g., B.EQ, CSEL)"]
    COND["Extract Condition Code"]
    INST --> COND
    
    COND --> EQ["EQ: Z == 1?"]
    COND --> NE["NE: Z == 0?"]
    COND --> GT["GT: Z==0 && N==V?"]
    COND --> LT["LT: N != V?"]
    COND --> GE["GE: N == V?"]
    COND --> LE["LE: Z==1 || N!=V?"]
    COND --> HI["HI: C==1 && Z==0?"]
    COND --> LS["LS: C==0 || Z==1?"]
    COND --> AL["AL: Always true"]
    
    EQ --> EVAL["Evaluate<br/>thenNode or elseNode"]
    NE --> EVAL
    GT --> EVAL
    LT --> EVAL
    GE --> EVAL
    LE --> EVAL
    HI --> EVAL
    LS --> EVAL
    AL --> EVAL
    
    EVAL --> RESULT["Execute Conditional Path"]
```

Sources: [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp:395-569](), [src/libtriton/includes/triton/aarch64Semantics.hpp:85-91]()


## Instruction Semantics

Triton implements semantics for over 150 AArch64 instructions. The `AArch64Semantics` class provides handlers for each supported instruction, translating them into symbolic expressions.

Instruction Semantic Processing:
```mermaid
flowchart LR
    BYTES["Instruction Bytes"]
    DIS["Capstone<br/>Disassembly"]
    DISPATCH["buildSemantics()<br/>Instruction Dispatch"]
    
    BYTES --> DIS
    DIS --> DISPATCH
    
    DISPATCH --> ARITH["Arithmetic Handlers<br/>add_s, sub_s, mul_s, div_s"]
    DISPATCH --> LOGIC["Logical Handlers<br/>and_s, orr_s, eor_s, bic_s"]
    DISPATCH --> MEM["Memory Handlers<br/>ldr_s, str_s, ldp_s, stp_s"]
    DISPATCH --> CTRL["Control Flow Handlers<br/>b_s, bl_s, br_s, ret_s"]
    DISPATCH --> COND["Conditional Handlers<br/>csel_s, cset_s, cinc_s"]
    
    ARITH --> EXPR["Symbolic Expression"]
    LOGIC --> EXPR
    MEM --> EXPR
    CTRL --> EXPR
    COND --> EXPR
    
    EXPR --> FLAGS["Update NZCV Flags<br/>(if applicable)"]
    EXPR --> TAINT["Propagate Taint"]
```

### Supported Instruction Categories

| Category | Instruction Count | Examples |
|----------|-------------------|----------|
| **Data Processing - Immediate** | 20+ | ADD (imm), SUB (imm), MOVZ, MOVK, ADR, ADRP |
| **Data Processing - Register** | 30+ | ADD (reg), SUB (reg), MUL, DIV, MADD, MSUB, SDIV, UDIV |
| **Logical Operations** | 15+ | AND, ORR, EOR, BIC, ORN, EON, TST, ANDS |
| **Shift and Bitfield** | 15+ | LSL, LSR, ASR, ROR, UBFIZ, UBFX, SBFX, BFI, BFXIL, EXTR |
| **Load/Store - Single** | 25+ | LDR, LDRB, LDRH, LDRSB, LDRSH, LDRSW, STR, STRB, STRH |
| **Load/Store - Pair** | 10+ | LDP, LDPSW, STP, LDNP, STNP |
| **Load/Store - Exclusive** | 8+ | LDXR, LDXRB, LDXRH, LDXP, STXR, STXRB, STXRH, STXP |
| **Load/Store - Acquire/Release** | 8+ | LDAR, LDARB, LDARH, LDAXR, STLR, STLRB, STLRH, STLXR |
| **Load/Store - Unprivileged** | 6+ | LDTR, LDTRB, LDTRH, LDTRSB, LDTRSH, LDTRSW, STTR, STTRB, STTRH |
| **Load/Store - Unscaled** | 6+ | LDUR, LDURB, LDURH, LDURSB, LDURSH, LDURSW, STUR, STURB, STURH |
| **Conditional Branches** | 5+ | B.cond, CBZ, CBNZ, TBZ, TBNZ |
| **Unconditional Branches** | 5+ | B, BL, BR, BLR, RET |
| **Conditional Select** | 8+ | CSEL, CSINC, CSINV, CSNEG, CSET, CSETM, CINC, CNEG |
| **Conditional Compare** | 2 | CCMP, CCMN |
| **Bit Operations** | 5+ | RBIT, REV, REV16, REV32, CLZ |
| **Multiply/Divide** | 10+ | MADD, MSUB, MNEG, MUL, SMADDL, SMSUBL, SMULH, SMULL, UMADDL, UMSUBL, UMULH, UMULL |
| **Extend/Sign Extend** | 6+ | SXTB, SXTH, SXTW, UXTB, UXTH |
| **Vector/SIMD** | 10+ | LD3, LD3R, LD4, LD4R, MOVI, FMOV, UMOV |
| **System/Other** | 5+ | NOP, BRK, SVC, MRS, MSR |

### Example: Arithmetic Instructions

Common arithmetic instructions with flag updates:

| Instruction | Description | Flags Updated | Handler Method |
|-------------|-------------|---------------|----------------|
| ADD | Add (register/immediate) | Optional (ADDS) | `add_s()` |
| SUB | Subtract (register/immediate) | Optional (SUBS) | `sub_s()` |
| ADC | Add with Carry | Optional (ADCS) | `adc_s()` |
| SBC | Subtract with Carry | Optional (SBCS) | `sbc_s()` |
| MUL | Multiply | No | `mul_s()` |
| MADD | Multiply-Add | No | `madd_s()` |
| MSUB | Multiply-Subtract | No | `msub_s()` |
| SDIV | Signed Divide | No | `sdiv_s()` |
| UDIV | Unsigned Divide | No | `udiv_s()` |
| NEG | Negate | Optional (NEGS) | `neg_s()` |
| CMP | Compare (alias of SUBS) | Yes | `cmp_s()` |
| CMN | Compare Negative (alias of ADDS) | Yes | `cmn_s()` |

### Example: Memory Instructions

Load and store operations with various addressing modes:

| Instruction | Description | Addressing Modes | Handler Method |
|-------------|-------------|------------------|----------------|
| LDR | Load Register | Base + offset, pre/post-indexed, literal | `ldr_s()` |
| LDRB | Load Register Byte | Base + offset, pre/post-indexed | `ldrb_s()` |
| LDRH | Load Register Halfword | Base + offset, pre/post-indexed | `ldrh_s()` |
| LDRSB | Load Register Signed Byte | Base + offset, pre/post-indexed | `ldrsb_s()` |
| LDRSH | Load Register Signed Halfword | Base + offset, pre/post-indexed | `ldrsh_s()` |
| LDRSW | Load Register Signed Word | Base + offset, pre/post-indexed | `ldrsw_s()` |
| STR | Store Register | Base + offset, pre/post-indexed | `str_s()` |
| STRB | Store Register Byte | Base + offset, pre/post-indexed | `strb_s()` |
| STRH | Store Register Halfword | Base + offset, pre/post-indexed | `strh_s()` |
| LDP | Load Pair of Registers | Base + offset, pre/post-indexed | `ldp_s()` |
| STP | Store Pair of Registers | Base + offset, pre/post-indexed | `stp_s()` |

The complete list of supported instructions is documented in the semantic handler definitions.

Sources: [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp:16-202](), [src/libtriton/includes/triton/aarch64Semantics.hpp:169-584]()

## Operand Modifiers

AArch64 supports flexible operand modifiers that extend the capabilities of instructions. These are represented by the `ArmOperandProperties` class.

### Shift Operations

Many data processing instructions can apply a shift to their source operand:

| Shift Type | Mnemonic | Description | Example |
|------------|----------|-------------|---------|
| Logical Shift Left | LSL | Shift left, filling with zeros | `ADD X0, X1, X2, LSL #3` |
| Logical Shift Right | LSR | Shift right, filling with zeros | `ADD X0, X1, X2, LSR #3` |
| Arithmetic Shift Right | ASR | Shift right, sign-extending | `ADD X0, X1, X2, ASR #3` |
| Rotate Right | ROR | Rotate bits right | `ADD X0, X1, X2, ROR #3` |

Shifts can be specified as immediate values (0-63 for 64-bit, 0-31 for 32-bit) or register-specified amounts.

### Extend Operations

Extend operations sign-extend or zero-extend a smaller value when used as an operand:

| Extend Type | Description | Source Size | Example |
|-------------|-------------|-------------|---------|
| UXTB | Unsigned extend byte | 8 bits | `ADD X0, X1, W2, UXTB` |
| UXTH | Unsigned extend halfword | 16 bits | `ADD X0, X1, W2, UXTH` |
| UXTW | Unsigned extend word | 32 bits | `ADD X0, X1, W2, UXTW` |
| UXTX | Unsigned extend doubleword | 64 bits | `ADD X0, X1, X2, UXTX` |
| SXTB | Signed extend byte | 8 bits | `ADD X0, X1, W2, SXTB` |
| SXTH | Signed extend halfword | 16 bits | `ADD X0, X1, W2, SXTH` |
| SXTW | Signed extend word | 32 bits | `ADD X0, X1, W2, SXTW` |
| SXTX | Signed extend doubleword | 64 bits | `ADD X0, X1, X2, SXTX` |

Extends are commonly used in memory addressing and data processing with mixed register sizes.

### Vector Arrangement Specifiers (VAS)

Vector instructions operate on data arranged in lanes within SIMD registers. The VAS specifies the lane configuration:

| VAS | Description | Element Size | Elements | Total Size |
|-----|-------------|--------------|----------|------------|
| 16B | 16 bytes | 8 bits | 16 | 128 bits |
| 8B | 8 bytes | 8 bits | 8 | 64 bits |
| 4B | 4 bytes | 8 bits | 4 | 32 bits |
| 1B | 1 byte | 8 bits | 1 | 8 bits |
| 8H | 8 halfwords | 16 bits | 8 | 128 bits |
| 4H | 4 halfwords | 16 bits | 4 | 64 bits |
| 2H | 2 halfwords | 16 bits | 2 | 32 bits |
| 1H | 1 halfword | 16 bits | 1 | 16 bits |
| 4S | 4 single-precision | 32 bits | 4 | 128 bits |
| 2S | 2 single-precision | 32 bits | 2 | 64 bits |
| 1S | 1 single-precision | 32 bits | 1 | 32 bits |
| 2D | 2 double-precision | 64 bits | 2 | 128 bits |
| 1D | 1 double-precision | 64 bits | 1 | 64 bits |
| 1Q | 1 quad-word | 128 bits | 1 | 128 bits |

Example vector instruction: `LD3 {V0.8B, V1.8B, V2.8B}, [X0]` loads three 64-bit vectors, each containing 8 bytes.

ArmOperandProperties Structure:
```mermaid
classDiagram
    class ArmOperandProperties {
        -shift_e shiftType
        -uint32 shiftValueImmediate
        -register_e shiftValueRegister
        -extend_e extendType
        -vas_e vasType
        -sint32 vectorIndex
        -uint32 extendSize
        -bool subtracted
        +getShiftType() shift_e
        +getShiftImmediate() uint32
        +getShiftRegister() register_e
        +getExtendType() extend_e
        +getExtendSize() uint32
        +getVASType() vas_e
        +getVASSize() uint32
        +getVASName() string
        +getVectorIndex() sint32
        +isSubtracted() bool
        +setShiftType()
        +setShiftValue()
        +setExtendType()
        +setExtendedSize()
        +setVASType()
        +setVectorIndex()
        +setSubtracted()
    }
```

Sources: [src/libtriton/includes/triton/armOperandProperties.hpp:42-134](), [src/libtriton/arch/arm/armOperandProperties.cpp:18-212](), [src/libtriton/bindings/python/namespaces/initVASNamespace.cpp:63-80]()

## Architecture Specifications

The `AArch64Specifications` class handles the mapping between Capstone's representation of AArch64 and Triton's internal representation.

### Register Mapping

Capstone disassembler identifies AArch64 registers using its own enumeration (e.g., `ARM64_REG_X0`). These are mapped to Triton's register IDs (e.g., `ID_REG_AARCH64_X0`) through the `capstoneRegisterToTritonRegister()` method.

The mapping is defined in the specification file `aarch64.spec`, which uses macros to generate both the Triton register definitions and the Capstone-to-Triton conversion logic.

### Instruction Mapping

Similarly, Capstone instruction IDs (e.g., `ARM64_INS_ADD`) are mapped to Triton instruction IDs (e.g., `ID_INS_ADD`) via the `capstoneInstructionToTritonInstruction()` method. This ensures consistent instruction identification throughout the analysis pipeline.

### Operand Property Mapping

The specifications also handle conversion of operand properties:

| Property Type | Capstone Type | Triton Type | Conversion Method |
|---------------|---------------|-------------|-------------------|
| Shift | `ARM64_SFT_*` | `shift_e` | `capstoneShiftToTritonShift()` |
| Extend | `ARM64_EXT_*` | `extend_e` | `capstoneExtendToTritonExtend()` |
| VAS | `ARM64_VAS_*` | `vas_e` | `capstoneVASToTritonVAS()` |
| Condition | `ARM64_CC_*` | `condition_e` | `capstoneConditionToTritonCondition()` |

Architecture Specification Mapping:
```mermaid
flowchart LR
    subgraph "Capstone Representation"
        CREG["ARM64_REG_X0<br/>ARM64_REG_W0<br/>ARM64_REG_V0"]
        CINS["ARM64_INS_ADD<br/>ARM64_INS_LDR<br/>ARM64_INS_B"]
        CSHIFT["ARM64_SFT_LSL<br/>ARM64_SFT_ASR"]
        CEXT["ARM64_EXT_UXTB<br/>ARM64_EXT_SXTW"]
        CVAS["ARM64_VAS_8B<br/>ARM64_VAS_4S"]
        CCC["ARM64_CC_EQ<br/>ARM64_CC_GT"]
    end
    
    subgraph "AArch64Specifications Mappings"
        SPECS["AArch64Specifications"]
        REG_MAP["capstoneRegisterToTritonRegister()"]
        INS_MAP["capstoneInstructionToTritonInstruction()"]
        SHIFT_MAP["capstoneShiftToTritonShift()"]
        EXT_MAP["capstoneExtendToTritonExtend()"]
        VAS_MAP["capstoneVASToTritonVAS()"]
        CC_MAP["capstoneConditionToTritonCondition()"]
    end
    
    subgraph "Triton Representation"
        TREG["ID_REG_AARCH64_X0<br/>ID_REG_AARCH64_W0<br/>ID_REG_AARCH64_V0"]
        TINS["ID_INS_ADD<br/>ID_INS_LDR<br/>ID_INS_B"]
        TSHIFT["ID_SHIFT_LSL<br/>ID_SHIFT_ASR"]
        TEXT["ID_EXTEND_UXTB<br/>ID_EXTEND_SXTW"]
        TVAS["ID_VAS_8B<br/>ID_VAS_4S"]
        TCC["ID_CONDITION_EQ<br/>ID_CONDITION_GT"]
    end
    
    CREG --> REG_MAP
    CINS --> INS_MAP
    CSHIFT --> SHIFT_MAP
    CEXT --> EXT_MAP
    CVAS --> VAS_MAP
    CCC --> CC_MAP
    
    REG_MAP --> TREG
    INS_MAP --> TINS
    SHIFT_MAP --> TSHIFT
    EXT_MAP --> TEXT
    VAS_MAP --> TVAS
    CC_MAP --> TCC
```

Sources: [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp:21-310](), [src/libtriton/includes/triton/aarch64Specifications.hpp]()

## Usage Example

```python
# Create a Triton context with AArch64 architecture
ctx = TritonContext(ARCH.AARCH64)

# Define an AArch64 instruction (ADD x0, x1, x2)
instruction = Instruction(b"\x20\x00\x02\x8b")

# Process the instruction
ctx.processing(instruction)

# Get the symbolic expression for the result
expr = ctx.getSymbolicRegister(ctx.registers.x0)
print(expr)
```

This example demonstrates how Triton uses AArch64Semantics internally to process an ADD instruction and create a symbolic expression for the result.

Sources: [src/testers/aarch64/unicorn_test_aarch64.py:60-93]()

---

