<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · extra page ARM and Thumb Instruction Handling · fetched 2026-11-16 -->

# ARM and Thumb Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/tests/allasm-aarch64-cache.templatex](clients/drcachesim/tests/allasm-aarch64-cache.templatex)
- [clients/drcachesim/tests/allasm-arm.templatex](clients/drcachesim/tests/allasm-arm.templatex)
- [clients/drcachesim/tests/allasm-thumb.templatex](clients/drcachesim/tests/allasm-thumb.templatex)
- [clients/drcachesim/tests/multiproc.c](clients/drcachesim/tests/multiproc.c)
- [clients/drcachesim/tests/multiproc.templatex](clients/drcachesim/tests/multiproc.templatex)
- [suite/tests/api/dis-armA32.expect](suite/tests/api/dis-armA32.expect)
- [suite/tests/api/dis-armT32.expect](suite/tests/api/dis-armT32.expect)
- [suite/tests/common/allasm_aarch64_cache.expect](suite/tests/common/allasm_aarch64_cache.expect)
- [suite/tests/common/allasm_arm.asm](suite/tests/common/allasm_arm.asm)
- [suite/tests/common/allasm_thumb.asm](suite/tests/common/allasm_thumb.asm)
- [tools/arm_macros_gen.pl](tools/arm_macros_gen.pl)

</details>



## Purpose and Scope

This document describes DynamoRIO's support for ARM (A32) and Thumb (T32) instruction sets. It covers the instruction table generation pipeline, the structure of decoding/encoding tables, and the mechanisms for creating instruction representations. For AArch64 (ARMv8 64-bit) instruction handling, see section 3.2.3. For the common instruction representation layer used across all architectures, see section 3.2.1.

## Overview of ARM and Thumb ISA Support

DynamoRIO supports both the 32-bit ARM (A32) and Thumb (T32) instruction sets through a table-driven approach. The instruction tables are semi-automatically generated from ARM Architecture Reference Manual encodings using Perl scripts, then manually refined and chained together for efficient decoding.

### Key Components

Title: ARM/Thumb Instruction Processing Pipeline
```mermaid
graph TB
    subgraph "Generation Phase"
        MANUAL["ARM Manual Text"]
        TABLE_GEN["arm_table_gen.pl"]
        MANUAL -->|text input| TABLE_GEN
    end
    
    subgraph "Table Files"
        A32_TABLES["A32 Tables<br/>table_a32_*.c"]
        T32_TABLES["T32 Tables<br/>table_t32_*.c"]
        TABLE_PRIVATE["table_private.h<br/>Opcode definitions"]
        TABLE_ENCODE["table_encode_common.c<br/>Encoding helpers"]
        
        TABLE_GEN -->|generates entries| A32_TABLES
        TABLE_GEN -->|generates entries| T32_TABLES
    end
    
    subgraph "Chaining Phase"
        CHAIN_SCRIPT["arm_table_chain.pl"]
        A32_TABLES -->|processes| CHAIN_SCRIPT
        T32_TABLES -->|processes| CHAIN_SCRIPT
        CHAIN_SCRIPT -->|updates| A32_TABLES
        CHAIN_SCRIPT -->|updates| T32_TABLES
    end
    
    subgraph "Macro Generation"
        MACRO_GEN["arm_macros_gen.pl"]
        A32_TABLES -->|extracts signatures| MACRO_GEN
        T32_TABLES -->|extracts signatures| MACRO_GEN
        MACRO_GEN -->|produces| INSTR_CREATE["INSTR_CREATE_* macros"]
    end
    
    subgraph "Runtime Components"
        DECODE["decode.c<br/>Instruction decoder"]
        ENCODE["encode.c<br/>Instruction encoder"]
        MANGLE["mangle.c<br/>Instruction mangler"]
        
        A32_TABLES -->|used by| DECODE
        T32_TABLES -->|used by| DECODE
        A32_TABLES -->|used by| ENCODE
        T32_TABLES -->|used by| ENCODE
        INSTR_CREATE -->|used by| MANGLE
    end
```

**Sources:** [tools/arm_macros_gen.pl:1-53](), [tools/arm_macros_gen.pl:56-66](), [tools/arm_macros_gen.pl:72-158]()

### A32 vs T32 Instruction Sets

| Feature | A32 (ARM) | T32 (Thumb) |
|---------|-----------|-------------|
| **Instruction width** | 32-bit fixed | 16-bit or 32-bit (Thumb-2) |
| **Encoding prefix** | Condition code (bits 31-28) | Special prefixes (e.g., `0b1111`) |
| **Table files** | `table_a32_*.c` | `table_t32_*.c`, `table_t32_16.c` |
| **Predication** | Most instructions conditionally executed | Limited (IT blocks) |
| **Register naming** | Rd, Rn, Rm, Rs | Different slot naming (RCw, RU, RV, etc.) |

**Sources:** [tools/arm_macros_gen.pl:75-76](), [tools/arm_macros_gen.pl:226-249](), [suite/tests/common/allasm_thumb.asm:38-40]()

## Instruction Table Generation Pipeline

### Stage 1: Initial Table Generation

The `arm_table_gen.pl` script (not fully provided but referenced by macro gen) processes text extracted from the ARM Architecture Reference Manual to generate initial table entries. It identifies instruction encodings and creates `instr_info_t` structure initializations.

**Key script behavior:**
- Identifies encoding lines starting with `Encoding A` (A32) or `Encoding T` (T32).
- Extracts opcode bits and operand fields.
- Converts operand names to DynamoRIO type identifiers (e.g., `Rd` → `RBw`).

**Sources:** [tools/arm_macros_gen.pl:40-46](), [tools/arm_macros_gen.pl:103-156]()

### Stage 2: Encoding Chain Construction

The `arm_table_chain.pl` script processes the generated table files to construct encoding chains. These chains link alternative encodings of the same opcode for efficient decoding.

**Priority rules for chain ordering:**

| Priority Adjustment | Condition | Rationale |
|---------------------|-----------|-----------|
| +500 | 16-bit Thumb instruction | Prefer shorter T32.16 over T32.32 |
| +100 | P=1, W=0 (pre-index) | Common addressing mode |
| +10 | Quadword SIMD (VBq) | Wider operation preferred |
| -1000 | Has `exop` field | Extended operands must be last |

**Sources:** [tools/arm_macros_gen.pl:87-88](), [tools/arm_macros_gen.pl:109-118]()

### Stage 3: Macro Generation

The `arm_macros_gen.pl` script extracts operand signatures from the table files and generates `INSTR_CREATE_*` macros for each instruction form.

Title: Macro Signature Extraction and Normalization
```mermaid
graph TB
    subgraph "Parse Table Entries"
        READ["Read table files<br/>.h files first"]
        EXTRACT_OPC["Extract opcode<br/>{OP_add, ...}"]
        EXTRACT_OPNDS["Extract operands<br/>RAw, RBw, RDw, i12"]
        GET_FLAGS["Get flags<br/>srcX4, dstX3"]
    end
    
    subgraph "Classify Operands"
        SPLIT_DST_SRC["Split dsts/srcs"]
        COLLAPSE_TYPES["collapse_types function<br/>i8/i12 → i"]
        NORMALIZE_REGS["Normalize regs<br/>Thumb names → ARM names"]
    end
    
    subgraph "Generate Signature"
        CREATE_SIG["Create signature<br/>'Rd; Rn Rm'"]
        CHECK_VAR["Check variants<br/>_shreg, _shimm, _wb"]
        MAP_TO_ASM["Map to asm names<br/>RAw → Rn"]
    end
    
    subgraph "Output Macros"
        GEN_MACRO["Generate macro<br/>INSTR_CREATE_add"]
    end
    
    READ --> EXTRACT_OPC
    EXTRACT_OPC --> EXTRACT_OPNDS
    EXTRACT_OPNDS --> GET_FLAGS
    GET_FLAGS --> SPLIT_DST_SRC
    SPLIT_DST_SRC --> COLLAPSE_TYPES
    COLLAPSE_TYPES --> NORMALIZE_REGS
    NORMALIZE_REGS --> CREATE_SIG
    CREATE_SIG --> CHECK_VAR
    CHECK_VAR --> MAP_TO_ASM
    MAP_TO_ASM --> GEN_MACRO
```

**Sources:** [tools/arm_macros_gen.pl:69-72](), [tools/arm_macros_gen.pl:79-133](), [tools/arm_macros_gen.pl:134-156]()

#### Register Name Normalization

The script normalizes Thumb register slot names to match ARM conventions to create unified macro signatures.

Title: Register Slot Normalization Map
```mermaid
graph LR
    subgraph "Thumb T32 Slot"
        T_RCW["RCw"]
        T_RU["RU"]
        T_RV["RV"]
        T_RW["RW"]
        T_RX["RX"]
    end
    
    subgraph "Normalized ARM A32 Slot"
        A_RBW["RBw"]
        A_RD["RD"]
        A_RB["RB"]
        A_RA["RA"]
        A_RD2["RD"]
    end
    
    T_RCW -->|maps to| A_RBW
    T_RU -->|maps to| A_RD
    T_RV -->|maps to| A_RB
    T_RW -->|maps to| A_RA
    T_RX -->|maps to| A_RD2
    
    A_RBW --> FINAL["Unified Signature"]
    A_RD --> FINAL
    A_RB --> FINAL
    A_RA --> FINAL
```

**Sources:** [tools/arm_macros_gen.pl:190-249](), [tools/arm_macros_gen.pl:703-724]()

## Instruction Table Structure

### instr_info_t Structure

Each instruction encoding is represented by an `instr_info_t` structure. The `arm_macros_gen.pl` script parses these from the table files.

**Common operand type codes used in tables:**

| Code | Meaning | Example Instruction |
|------|---------|---------------------|
| `RAw` | Base register (Rn), writeback | `ldr r0, [r1]!` |
| `RBw` | Destination register (Rd), write | `mov r0, r1` |
| `RDw` | Second source register (Rm), write | `add r0, r1, r2` |
| `i12` | 12-bit immediate | `add r0, r1, #4095` |
| `sh2` | Shift type (2 bits) | `lsl`, `lsr`, `asr`, `ror` |

**Sources:** [tools/arm_macros_gen.pl:103-156](), [tools/arm_macros_gen.pl:686-726]()

### Macro Variants

The script generates different macro variants based on operand patterns detected in the tables:

| Variant Suffix | Condition | Example |
|----------------|-----------|---------|
| `_wbreg` | Writeback with register index | `INSTR_CREATE_ldr_wbreg` |
| `_wbimm` | Writeback with immediate offset | `INSTR_CREATE_ldr_wbimm` |
| `_shreg` | Shift amount in register | `INSTR_CREATE_add_shreg` |
| `_shimm` | Shift amount immediate | `INSTR_CREATE_add_shimm` |
| `_varsrc` | Variable source count (list) | `INSTR_CREATE_vpush_varsrc` |

**Sources:** [tools/arm_macros_gen.pl:405-494](), [tools/arm_macros_gen.pl:541-564]()

## Testing and Verification

DynamoRIO uses extensive assembly tests to verify the correctness of the ARM/Thumb decoder and encoder.

### Assembly Test Suites

- **A32 Testing:** `suite/tests/common/allasm_arm.asm` contains a comprehensive set of ARM instructions including SIMD (NEON) and system calls. [suite/tests/common/allasm_arm.asm:1-165]()
- **T32 Testing:** `suite/tests/common/allasm_thumb.asm` focuses on Thumb-specific features like IT blocks and 16-bit vs 32-bit encodings. [suite/tests/common/allasm_thumb.asm:1-235]()

### Disassembly Expectation Files

The decoder is verified against expectation files that list the expected IR representation for a given hex encoding.

**A32 Example:**
`+0x0000 8184ac71 orr.hi %r4 %r1 ror %r12[1byte] -> %r10`
**Sources:** [suite/tests/api/dis-armA32.expect:1]()

**T32 Example:**
`+0x0000 ac71 add %sp $0x000001c4 -> %r4`
**Sources:** [suite/tests/api/dis-armT32.expect:1]()

### Cache Simulation Integration

Instruction handling is also verified via `drcachesim` templates, ensuring that instruction fetch and data access patterns are correctly modeled for both ARM and Thumb.

**Sources:** [clients/drcachesim/tests/allasm-arm.templatex:1-42](), [clients/drcachesim/tests/allasm-thumb.templatex:1-38]()

## Maintenance and Extension

### Adding New Instructions

To add support for a new ARM or Thumb instruction:

1. **Update Table Files:** Add the new `instr_info_t` entry to the appropriate `table_a32_*.c` or `table_t32_*.c` file.
2. **Run Chain Script:** Execute `arm_table_chain.pl` to link the new encoding into the opcode's chain.
3. **Generate Macros:** Run `arm_macros_gen.pl` to create the corresponding `INSTR_CREATE_*` macros.
   ```bash
   tools/arm_macros_gen.pl core/ir/arm/table_{a32,t32}*.[ch]
   ```
4. **Verify:** Add the instruction to `allasm_arm.asm` or `allasm_thumb.asm` and verify disassembly in the `.expect` files.

**Sources:** [tools/arm_macros_gen.pl:40-46](), [tools/arm_macros_gen.pl:56-66]()

---

