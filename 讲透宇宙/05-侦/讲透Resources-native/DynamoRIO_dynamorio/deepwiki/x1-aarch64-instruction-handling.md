<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · extra page AArch64 Instruction Handling · fetched 2026-11-16 -->

# AArch64 Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/ir/aarch64/codec.c](core/ir/aarch64/codec.c)
- [core/ir/aarch64/codec.h](core/ir/aarch64/codec.h)
- [core/ir/aarch64/codec.py](core/ir/aarch64/codec.py)
- [core/ir/aarch64/codec_sve.txt](core/ir/aarch64/codec_sve.txt)
- [core/ir/aarch64/codec_sve2.txt](core/ir/aarch64/codec_sve2.txt)
- [core/ir/aarch64/codec_v80.txt](core/ir/aarch64/codec_v80.txt)
- [core/ir/aarch64/codec_v81.txt](core/ir/aarch64/codec_v81.txt)
- [core/ir/aarch64/codec_v82.txt](core/ir/aarch64/codec_v82.txt)
- [core/ir/aarch64/codec_v83.txt](core/ir/aarch64/codec_v83.txt)
- [core/ir/aarch64/codecsort.py](core/ir/aarch64/codecsort.py)
- [core/ir/aarch64/instr_create_api.h](core/ir/aarch64/instr_create_api.h)
- [core/ir/aarch64/opnd_defs.txt](core/ir/aarch64/opnd_defs.txt)
- [make/CMake_aarch64_gen_codec.cmake](make/CMake_aarch64_gen_codec.cmake)
- [make/aarch64_check_codec_order.py](make/aarch64_check_codec_order.py)
- [suite/tests/api/dis-a64-sve.txt](suite/tests/api/dis-a64-sve.txt)
- [suite/tests/api/dis-a64-sve2.txt](suite/tests/api/dis-a64-sve2.txt)
- [suite/tests/api/dis-a64-v83.txt](suite/tests/api/dis-a64-v83.txt)
- [suite/tests/api/dis-a64.txt](suite/tests/api/dis-a64.txt)
- [suite/tests/api/ir_aarch64.h](suite/tests/api/ir_aarch64.h)
- [suite/tests/api/ir_aarch64_sve.c](suite/tests/api/ir_aarch64_sve.c)
- [suite/tests/api/ir_aarch64_sve2.c](suite/tests/api/ir_aarch64_sve2.c)
- [suite/tests/api/ir_aarch64_v80.c](suite/tests/api/ir_aarch64_v80.c)
- [suite/tests/api/ir_aarch64_v81.c](suite/tests/api/ir_aarch64_v81.c)
- [suite/tests/api/ir_aarch64_v82.c](suite/tests/api/ir_aarch64_v82.c)
- [suite/tests/api/ir_aarch64_v82.expect](suite/tests/api/ir_aarch64_v82.expect)
- [suite/tests/api/ir_aarch64_v83.c](suite/tests/api/ir_aarch64_v83.c)

</details>



## Purpose and Scope

This page documents the AArch64 instruction encoding and decoding system, including the code generation framework using Python scripts, operand type definitions, instruction pattern formats, and support for multiple architecture versions (ARMv8.0, ARMv8.2, SVE, SVE2). For the common instruction representation layer (`instr_t` and `opnd_t`), see [Instruction Representation (IR)](#3.2.1). For ARM 32-bit (A32/T32) instruction handling, see [ARM and Thumb Instruction Handling](#3.2.2). For instruction mangling and runtime hooks, see [Code Mangling and Clean Calls](#3.2.4).

## Overview of the Codec System

The AArch64 codec uses a code generation approach where Python scripts process human-readable text definition files to generate C encoder and decoder functions. This design separates instruction specifications from implementation details.

**Diagram: AArch64 Codec Architecture**

```mermaid
graph TB
    subgraph "Definition Files"
        OPND_DEFS["opnd_defs.txt<br/>Operand type masks"]
        CODEC_V80["codec_v80.txt<br/>ARMv8.0 patterns"]
        CODEC_V82["codec_v82.txt<br/>ARMv8.2 patterns"]
        CODEC_SVE["codec_sve.txt<br/>SVE patterns"]
        CODEC_SVE2["codec_sve2.txt<br/>SVE2 patterns"]
    end
    
    subgraph "Code Generation"
        CODEC_PY["codec.py<br/>Generator script"]
        CHECK_PY["aarch64_check_codec_order.py<br/>Validation"]
    end
    
    subgraph "Generated Headers"
        OPND_DEC["opnd_decode_funcs.h"]
        OPND_ENC["opnd_encode_funcs.h"]
        DEC_GEN["decode_gen_v80.h<br/>decode_gen_v82.h<br/>decode_gen_sve.h<br/>decode_gen_sve2.h"]
        ENC_GEN["encode_gen_v80.h<br/>encode_gen_v82.h<br/>encode_gen_sve.h<br/>encode_gen_sve2.h"]
        OPCODE_NAMES["opcode_names.h"]
        OPCODE_API["opcode_api.h"]
    end
    
    subgraph "Runtime Implementation"
        CODEC_C["codec.c<br/>decode_common()<br/>encode_common()"]
        INSTR_API["instr_create_api.h<br/>INSTR_CREATE macros"]
    end
    
    OPND_DEFS --> CODEC_PY
    CODEC_V80 --> CODEC_PY
    CODEC_V82 --> CODEC_PY
    CODEC_SVE --> CODEC_PY
    CODEC_SVE2 --> CODEC_PY
    
    CODEC_PY --> OPND_DEC
    CODEC_PY --> OPND_ENC
    CODEC_PY --> DEC_GEN
    CODEC_PY --> ENC_GEN
    CODEC_PY --> OPCODE_NAMES
    CODEC_PY --> OPCODE_API
    
    OPND_DEC --> CODEC_C
    OPND_ENC --> CODEC_C
    DEC_GEN --> CODEC_C
    ENC_GEN --> CODEC_C
    OPCODE_API --> INSTR_API
    
    CHECK_PY -.validates.-> CODEC_C
    CHECK_PY -.validates.-> OPND_DEFS
```

Sources: [core/ir/aarch64/codec.py:1-48](), [core/ir/aarch64/codec.c:1-40](), [make/CMake_aarch64_gen_codec.cmake:20-80]()

## Operand Definition Format

The `opnd_defs.txt` file defines operand types using a mask-based syntax. Each operand type specifies which bits in the 32-bit instruction encoding it handles and how.

### Mask Symbol Semantics

| Symbol | Behavior |
|--------|----------|
| `-` | Bit is not handled by operand encoder or decoder [core/ir/aarch64/opnd_defs.txt:45-45]() |
| `?` | Bit is read by encoder and decoder but not generated by encoder [core/ir/aarch64/opnd_defs.txt:46-46]() |
| `x` | Bit is read by decoder and generated by encoder [core/ir/aarch64/opnd_defs.txt:47-47]() |
| `+` | As 'x', but at least one of the bits marked must be set [core/ir/aarch64/opnd_defs.txt:48-48]() |
| `^` | Bit is allowed to vary by the spec, but by default is set to 1 by the encoder [core/ir/aarch64/opnd_defs.txt:49-49]() |

The mask consists of 32 characters (one per bit) starting from bit 31 on the left to bit 0 on the right.

### Operand Type Examples

```
Pattern                          Type          Description
-------------------------------- impsp        # implicit SP operand
----------------------------xxxx nzcv          # flag bit specifier (bits 0-3)
---------------------------xxxxx w0            # W register at bits 0-4 (or WZR)
---------------------------xxxxx x0            # X register at bits 0-4 (or XZR)
----------------------xxxxx----- w5            # W register at bits 5-9
----------------------xxxxx----- x5            # X register at bits 5-9
-------------------xxxxxxxx----- imm8_5        # 8-bit immediate at bits 5-12
-------------------xxxxxxxx----- simm8_5       # signed 8-bit immediate at bits 5-12
---------------------------xxxxx z0            # SVE Z vector register at bits 0-4
---------------------------xxxxx z_b_0         # Z register with byte elements
---------------------------xxxxx z_h_0         # Z register with halfword elements
---------------------------xxxxx z_s_0         # Z register with single elements
---------------------------xxxxx z_d_0         # Z register with double elements
----------------------------xxxx p0            # SVE predicate register at bits 0-3
------------------xxxx---------- p10_mrg       # Predicate at bits 10-13, merging
------------------xxxx---------- p10_zer       # Predicate at bits 10-13, zeroing
```

The numeric suffix in operand names (e.g., `w0`, `w5`, `imm8_5`) indicates the bit position of the lowest bit of the field [core/ir/aarch64/opnd_defs.txt:59-60]().

Sources: [core/ir/aarch64/opnd_defs.txt:36-203]()

## Instruction Pattern Format

Instruction patterns in `codec_v80.txt`, `codec_v82.txt`, `codec_sve.txt`, and `codec_sve2.txt` define encodings for each instruction variant.

### Pattern Syntax

```
<32-bit pattern> <nzcv> <enum> <feature> <mnemonic> <dst_opnds> : <src_opnds>
```

**Fields:**
- `<32-bit pattern>`: Binary pattern using `0` (must be 0), `1` (must be 1), `x` (variable, handled by operands) [core/ir/aarch64/codec_v80.txt:65-69]()
- `<nzcv>`: Flag behavior: `n` (no flags), `r` (reads NZCV), `w` (writes NZCV), `rw` (both) [core/ir/aarch64/codec_v80.txt:101-108]()
- `<enum>`: Unique integer ID for this encoding group [core/ir/aarch64/codec_v80.txt:79-81]()
- `<feature>`: Required architectural feature (e.g., `SVE`, `FP16`, `BF16`) [core/ir/aarch64/codec_v80.txt:112-119]()
- `<mnemonic>`: Instruction name
- `<dst_opnds>`: Destination operand types
- `<src_opnds>`: Source operand types

### Base AArch64 Examples

```
# ADD with shifted register: ADD <Wd>, <Wn>, <Wm>{, <shift> #<amount>}
# Actual pattern definition:
x0001011xx0xxxxxxxxxxxxxxxxxxxxx  n   9    BASE        add            wx0 : wx5 wx16 shift3 imm6
```

### SVE Instruction Examples

```
# SVE ABS (predicated): ABS <Zd>.<T>, <Pg>/M, <Zn>.<T>
00000100xx010110101xxxxxxxxxxxxx  n   6    SVE      abs  z_size_bhsd_0 : p10_mrg_lo.gov z_size_bhsd_5

# Predicate suffix meanings:
# .gov - Governing predicate (controls which lanes are active)
# p10_mrg_lo - Predicate at bit 10, merging behavior, lower 8 predicates (p0-p7)
```

Sources: [core/ir/aarch64/codec_v80.txt:61-150](), [core/ir/aarch64/codec_sve.txt:41-66]()

## Code Generation Process

The `codec.py` script orchestrates parsing of definition files and generation of C code.

**Diagram: Code Generation Pipeline**

```mermaid
graph TB
    subgraph "Phase 1: Parsing"
        READ_OPND["parse_opnd_defs()<br/>Read opnd_defs.txt"]
        READ_PATTERNS["parse_codec_files()<br/>Read codec_*.txt files"]
        BUILD_OPND_TABLE["build_opnd_table()<br/>Map masks to types"]
        BUILD_PATTERN_TABLE["build_pattern_table()<br/>Group by opcode"]
    end
    
    subgraph "Phase 2: Validation"
        CHECK_OVERLAP["check_pattern_overlap()<br/>Detect conflicts"]
        CHECK_COVERAGE["check_operand_coverage()<br/>Verify all x bits handled"]
        CHECK_DEPENDENCIES["check_encoder_deps()<br/>Detect cycles"]
    end
    
    subgraph "Phase 3: Generation"
        GEN_DECODE_OPND["generate_opnd_decoders()<br/>decode_opnd_*() functions"]
        GEN_ENCODE_OPND["generate_opnd_encoders()<br/>encode_opnd_*() functions"]
        GEN_DECODE_INSTR["generate_opndset_decoders()<br/>decode_opnds*() functions"]
        GEN_ENCODE_INSTR["generate_opndset_encoders()<br/>encode_opnds*() functions"]
        GEN_NAMES["generate_opcode_names()<br/>Disassembly strings"]
    end
    
    subgraph "Output Files"
        OUT_OPND_DEC["opnd_decode_funcs.h"]
        OUT_OPND_ENC["opnd_encode_funcs.h"]
        OUT_INSTR_DEC["decode_gen_*.h"]
        OUT_INSTR_ENC["encode_gen_*.h"]
        OUT_NAMES["opcode_names.h"]
    end
    
    READ_OPND --> BUILD_OPND_TABLE
    READ_PATTERNS --> BUILD_PATTERN_TABLE
    BUILD_OPND_TABLE --> CHECK_COVERAGE
    BUILD_PATTERN_TABLE --> CHECK_OVERLAP
    CHECK_COVERAGE --> CHECK_DEPENDENCIES
    CHECK_OVERLAP --> CHECK_DEPENDENCIES
    
    CHECK_DEPENDENCIES --> GEN_DECODE_OPND
    CHECK_DEPENDENCIES --> GEN_ENCODE_OPND
    CHECK_DEPENDENCIES --> GEN_DECODE_INSTR
    CHECK_DEPENDENCIES --> GEN_ENCODE_INSTR
    CHECK_DEPENDENCIES --> GEN_NAMES
    
    GEN_DECODE_OPND --> OUT_OPND_DEC
    GEN_ENCODE_OPND --> OUT_OPND_ENC
    GEN_DECODE_INSTR --> OUT_INSTR_DEC
    GEN_ENCODE_INSTR --> OUT_INSTR_ENC
    GEN_NAMES --> OUT_NAMES
```

### Generated Function Patterns

**Instruction Decoder Set:**
The script generates `decode_opnds*` functions that call individual operand decoders and set the instruction opcode and operands [core/ir/aarch64/codec.py:139-174]().

Sources: [core/ir/aarch64/codec.py:34-174]()

## Encoding and Decoding in codec.c

The `codec.c` file implements high-level encoding and decoding using generated functions. It contains the per-operand-type decode/encode functions next to each other to facilitate inlining [core/ir/aarch64/codec.c:34-39]().

### Key Functions in codec.c

| Function | Purpose |
|----------|---------|
| `decode_bitmask()` | Decode immediate argument of bitwise operations [core/ir/aarch64/codec.c:77-108]() |
| `encode_bitmask()` | Encode immediate argument of bitwise operations [core/ir/aarch64/codec.c:113-161]() |
| `extract_int()` | Extract signed integer from subfield of word [core/ir/aarch64/codec.c:164-169]() |
| `extract_uint()` | Extract unsigned integer from subfield of word [core/ir/aarch64/codec.c:172-177]() |
| `highest_bit_set()` | Find the highest bit set in subfield [core/ir/aarch64/codec.c:180-190]() |
| `lowest_bit_set()` | Find the lowest bit set in subfield [core/ir/aarch64/codec.c:193-203]() |
| `get_reg_offset()` | Map vector registers to their size offsets (QUAD, DOUBLE, etc.) [core/ir/aarch64/codec.c:206-220]() |

**Diagram: Instruction Decoding Flow**

```mermaid
graph TB
    START["decode_common(dcontext, pc, instr)"]
    READ["Read 32-bit encoding<br/>from pc address"]
    
    TRY_SVE2["decode_sve2(enc, instr)<br/>Try SVE2 patterns"]
    TRY_SVE["decode_sve(enc, instr)<br/>Try SVE patterns"]
    TRY_V82["decode_v82(enc, instr)<br/>Try v8.2 patterns"]
    TRY_V80["decode_v80(enc, instr)<br/>Try v8.0 patterns"]
    
    MATCH["Pattern matched<br/>in lookup table"]
    DECODE_OPNDS["decode_opnds*(enc, dcontext, pc, instr, opcode)<br/>Decode operands"]
    BUILD_INSTR["instr_set_opcode(instr, opcode)<br/>Add decoded operands"]
    
    INVALID["Set opcode to OP_INVALID"]
    SUCCESS["Return decoded instr_t"]
    
    START --> READ
    READ --> TRY_SVE2
    TRY_SVE2 -->|"No match"| TRY_SVE
    TRY_SVE -->|"No match"| TRY_V82
    TRY_V82 -->|"No match"| TRY_V80
    TRY_V80 -->|"No match"| INVALID
    
    TRY_SVE2 -->|"Matched"| MATCH
    TRY_SVE -->|"Matched"| MATCH
    TRY_V82 -->|"Matched"| MATCH
    TRY_V80 -->|"Matched"| MATCH
    
    MATCH --> DECODE_OPNDS
    DECODE_OPNDS -->|"Success"| BUILD_INSTR
    DECODE_OPNDS -->|"Failed"| INVALID
    BUILD_INSTR --> SUCCESS
    INVALID --> SUCCESS
```

Sources: [core/ir/aarch64/codec.c:34-220](), [core/ir/aarch64/codec.py:139-174]()

## Special Encoding Cases

### Bitmask Immediates

AArch64 logical instructions use a special immediate encoding. The `decode_bitmask` function handles the N, immr, and imms fields to reconstruct the bitmask [core/ir/aarch64/codec.c:77-108]().

### Tag Granule Scaling

The codec handles Memory Tagging Extension (MTE) granule scaling using a fixed log2 tag granule value of 4 [core/ir/aarch64/codec.c:65-65]().

### Memory Operation Indexing

Memory operations support different indexing modes:
- `MEM_OP_INDEX_POST` (1) [core/ir/aarch64/codec.c:69-69]()
- `MEM_OP_INDEX_NONE` (2) [core/ir/aarch64/codec.c:70-70]()
- `MEM_OP_INDEX_PRE` (3) [core/ir/aarch64/codec.c:71-71]()

Sources: [core/ir/aarch64/codec.c:65-161]()

## SVE and SVE2 Support

The Scalable Vector Extension introduces new register types and predicated execution.

### SVE Operand Types

```
# SVE Z registers
---------------------------xxxxx  z0         # Z register [core/ir/aarch64/opnd_defs.txt:108-108]()
---------------------------xxxxx  z_b_0      # Z register with byte elements [core/ir/aarch64/opnd_defs.txt:109-109]()

# SVE P registers
----------------------------xxxx  p0         # P register [core/ir/aarch64/opnd_defs.txt:85-85]()
-----------------------xxxx-----  p5         # P register at bit 5 [core/ir/aarch64/opnd_defs.txt:124-124]()
```

The `gov` flag in operand sets indicates governing predication, which triggers `instr_set_has_register_predication(instr)` and marks the operand with `DR_OPND_IS_GOVERNING` [core/ir/aarch64/codec.py:162-166]().

### SVE2 Extensions

SVE2 instructions like `AESD` and `ADCLB` are defined in `codec_sve2.txt`.

Sources: [core/ir/aarch64/codec_sve.txt:43-96](), [core/ir/aarch64/opnd_defs.txt:85-113](), [core/ir/aarch64/codec.py:162-166]()

## INSTR_CREATE Macros

The `instr_create_api.h` header provides convenience macros for programmatic instruction creation.

### Platform-Independent Macros

```c
// Load from memory
#define XINST_CREATE_load(dc, r, m) ... [core/ir/aarch64/instr_create_api.h:152-163]()

// Store to memory
#define XINST_CREATE_store(dc, m, r) ... [core/ir/aarch64/instr_create_api.h:182-193]()
```

### AArch64-Specific Macros

```c
// Create a zero register operand (WZR or XZR)
#define OPND_CREATE_ZR(reg) \
    opnd_create_reg(opnd_get_size(reg) == OPSZ_4 ? DR_REG_WZR : DR_REG_XZR) [core/ir/aarch64/instr_create_api.h:111-112]()

// Create shift operands
#define OPND_CREATE_LSL() opnd_add_flags(OPND_CREATE_INT(DR_SHIFT_LSL), DR_OPND_IS_SHIFT) [core/ir/aarch64/instr_create_api.h:118-118]()
```

Sources: [core/ir/aarch64/instr_create_api.h:38-193]()

## Vector Element Width Operands

Vector instructions use an additional immediate operand to specify element width.

### Element Width Constants

```c
#define VECTOR_ELEM_WIDTH_BYTE 0   [core/ir/aarch64/instr_create_api.h:42-42]()
#define VECTOR_ELEM_WIDTH_HALF 1   [core/ir/aarch64/instr_create_api.h:48-48]()
#define VECTOR_ELEM_WIDTH_SINGLE 2 [core/ir/aarch64/instr_create_api.h:54-54]()
#define VECTOR_ELEM_WIDTH_DOUBLE 3 [core/ir/aarch64/instr_create_api.h:60-60]()
```

Sources: [core/ir/aarch64/instr_create_api.h:42-90]()

## Test Infrastructure

### Test File Format

Test data files like `dis-a64.txt` contain colon-separated fields:
1. Hex encoding [suite/tests/api/dis-a64.txt:38-39]()
2. Disassembly (unused by testing) [suite/tests/api/dis-a64.txt:41-42]()
3. Optional expected re-encoding [suite/tests/api/dis-a64.txt:44-47]()
4. Expected DynamoRIO disassembly [suite/tests/api/dis-a64.txt:49-51]()

### API Test Macros

The `ir_aarch64.h` header defines macros for running instruction tests:
- `TEST_INSTR(instruction_name)`: Defines a test function [suite/tests/api/ir_aarch64.h:50-51]()
- `TEST_LOOP(opcode, create_name, number, expected, args...)`: Iterates through test cases [suite/tests/api/ir_aarch64.h:67-73]()
- `EXPECT_DISASSEMBLY(disass_strings...)`: Validates the disassembly output [suite/tests/api/ir_aarch64.h:124-130]()

Sources: [suite/tests/api/dis-a64.txt:31-52](), [suite/tests/api/ir_aarch64.h:50-130](), [suite/tests/api/ir_aarch64_sve.c:51-93]()

## Build Integration

The `codec.py` script is automatically run by CMake whenever `opnd_defs.txt` or any `codec_*.txt` file changes [core/ir/aarch64/codec.py:44-46]().

Sources: [core/ir/aarch64/codec.py:34-46](), [make/CMake_aarch64_gen_codec.cmake:20-80]()

---

