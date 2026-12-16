<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · extra page Instruction Representation (IR) · fetched 2026-11-16 -->

# Instruction Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/drlibc/drlibc.c](core/drlibc/drlibc.c)
- [core/drlibc/drlibc.h](core/drlibc/drlibc.h)
- [core/drlibc/drlibc_aarch64.asm](core/drlibc/drlibc_aarch64.asm)
- [core/drlibc/drlibc_arm.asm](core/drlibc/drlibc_arm.asm)
- [core/drlibc/drlibc_notdr_error.c](core/drlibc/drlibc_notdr_error.c)
- [core/drlibc/drlibc_notdr_ignoreassert.c](core/drlibc/drlibc_notdr_ignoreassert.c)
- [core/drlibc/drlibc_riscv64.asm](core/drlibc/drlibc_riscv64.asm)
- [core/drlibc/drlibc_x86.asm](core/drlibc/drlibc_x86.asm)
- [core/ir/aarch64/encode.c](core/ir/aarch64/encode.c)
- [core/ir/arm/encode.c](core/ir/arm/encode.c)
- [core/ir/arm/instr_create_api.h](core/ir/arm/instr_create_api.h)
- [core/ir/arm/opcode_api.h](core/ir/arm/opcode_api.h)
- [core/ir/decode.h](core/ir/decode.h)
- [core/ir/decode_api.h](core/ir/decode_api.h)
- [core/ir/decode_shared.c](core/ir/decode_shared.c)
- [core/ir/encode_api.h](core/ir/encode_api.h)
- [core/ir/instr_create_shared_api.h](core/ir/instr_create_shared_api.h)
- [core/ir/instr_inline_api.h](core/ir/instr_inline_api.h)
- [core/ir/isa_regdeps/encoding_common.c](core/ir/isa_regdeps/encoding_common.c)
- [core/ir/opnd.h](core/ir/opnd.h)
- [core/ir/opnd_api.h](core/ir/opnd_api.h)
- [core/ir/opnd_shared.c](core/ir/opnd_shared.c)
- [core/ir/riscv64/encode.c](core/ir/riscv64/encode.c)
- [core/ir/x86/decode.c](core/ir/x86/decode.c)
- [core/ir/x86/decode_private.h](core/ir/x86/decode_private.h)
- [core/ir/x86/encode.c](core/ir/x86/encode.c)
- [core/lib/globals_api.h](core/lib/globals_api.h)
- [suite/tests/api/drdecode_arm.c](suite/tests/api/drdecode_arm.c)
- [suite/tests/api/drdecode_x86.c](suite/tests/api/drdecode_x86.c)
- [suite/tests/linux/clone.template](suite/tests/linux/clone.template)

</details>



## Purpose and Scope

This page describes DynamoRIO's **Instruction Representation (IR)**, the architecture-independent intermediate representation used to manipulate machine instructions. The IR provides a unified abstraction layer that allows DynamoRIO and its clients to analyze and transform code without dealing with raw instruction bytes or architecture-specific encoding details.

The IR consists of two primary abstractions: `instr_t` (instruction) and `opnd_t` (operand), along with a comprehensive API for creating, examining, and modifying instructions.

---

## Core Data Structures

### The instr_t Structure

The `instr_t` structure represents a single machine instruction. It is the central entity in the IR, containing all information necessary to decode, encode, and analyze an instruction.

Key components of `instr_t`:
- **Opcode**: An integer identifying the instruction operation (e.g., `OP_add`, `OP_mov`). Opcode constants are defined per architecture (e.g., [core/ir/arm/opcode_api.h:43-100]()).
- **Operands**: Arrays of `opnd_t` structures representing source and destination operands.
- **Flags**: Properties such as `INSTR_OPERANDS_VALID` or `INSTR_RAW_BITS_VALID` [core/ir/instr_inline_api.h:51-54]().
- **ISA Mode**: The processor mode used for the instruction (e.g., `DR_ISA_AMD64`, `DR_ISA_ARM_THUMB`) [core/ir/encode_api.h:46-128]().

The structure is designed to be architecture-agnostic at the top level, though the specific opcodes and operand interpretations vary by ISA.

**Sources**: [core/ir/instr.h:1-100](), [core/ir/instr_inline_api.h:51-54](), [core/ir/encode_api.h:46-128]()

### The opnd_t Structure

The `opnd_t` structure represents an instruction operand. It is a tagged union (compacted into `black_box` fields in some headers to maintain opaque access [core/ir/opnd.h:120-129]()) that represents various operand types.

#### Common Operand Types
- **Register**: Created via `opnd_create_reg()`. Uses `reg_id_t` constants like `DR_REG_XAX` or `DR_REG_R0` [core/ir/opnd_shared.c:105-107]().
- **Immediate**: Integer (`opnd_create_immed_int`), float, or double constants [core/ir/opnd_shared.c:79-89]().
- **Base-Disp**: Memory references using `base + (index * scale) + displacement` [core/ir/opnd_shared.c:109-112]().
- **PC/Instr**: Targets for control flow, either as absolute PCs or pointers to other `instr_t` objects [core/ir/opnd_shared.c:94-102]().

#### Operand Sizes
Operand sizes are defined by the `opnd_size_t` enum (e.g., `OPSZ_1`, `OPSZ_4`, `OPSZ_8`). Some sizes are variable based on the processor mode, such as `OPSZ_4x8` which represents 4 bytes in 32-bit mode and 8 bytes in 64-bit mode [core/ir/opnd_api.h:78-130]().

**Sources**: [core/ir/opnd.h:120-129](), [core/ir/opnd_shared.c:73-132](), [core/ir/opnd_api.h:69-137]()

---

## Instruction Creation API

### INSTR_CREATE_* Macros

DynamoRIO provides architecture-specific macros to simplify instruction creation. These macros ensure that the correct opcode is used and that operands are placed in the expected source/destination slots.

**Example (x86)**:
[suite/tests/api/drdecode_x86.c:60-61]() uses `INSTR_CREATE_mov_st` to create a store.
```c
INSTR_CREATE_mov_st(GD, OPND_CREATE_MEM32(REG_XCX, -3), opnd_create_reg(REG_EAX))
```

**Example (AArch64)**:
The codec system generates these macros to match the ISA's requirements [core/ir/aarch64/encode.c:45-126]().

**Sources**: [core/ir/instr_create_shared_api.h:1-50](), [core/ir/arm/instr_create_api.h:1-100](), [suite/tests/api/drdecode_x86.c:52-77]()

### Platform-Independent XINST_CREATE_* Macros

For common operations like loads, stores, and jumps, DynamoRIO provides `XINST_CREATE_*` macros that map to the appropriate instruction for the current target architecture.

| Macro | General Purpose |
|-------|-----------------|
| `XINST_CREATE_load` | Load a value from memory to a register |
| `XINST_CREATE_store`| Store a register value to memory |
| `XINST_CREATE_move` | Move a value between registers |
| `XINST_CREATE_jump` | Unconditional jump to a PC or label |

**Sources**: [suite/tests/api/drdecode_x86.c:136-137](), [core/ir/instr_create_shared_api.h]()

---

## Architecture Abstraction Layer

The IR serves as a bridge between raw machine code and high-level analysis.

### System Mapping: Native to IR

```mermaid
graph TD
    subgraph "Native Code Space"
        BYTES["Raw Bytes (app_pc)"]
        ENC["Machine Encoding"]
    end

    subgraph "DynamoRIO IR Space"
        INSTR["instr_t Entity"]
        OPND["opnd_t Entity"]
        LIST["instrlist_t"]
    end

    subgraph "Code Entities"
        DECODE_FUNC["decode()"]
        ENCODE_FUNC["instr_encode()"]
        CREATE_MACRO["INSTR_CREATE_nnn"]
    end

    BYTES -->|"Input to"| DECODE_FUNC
    DECODE_FUNC -->|"Produces"| INSTR
    INSTR -->|"Contains"| OPND
    INSTR -->|"Member of"| LIST
    
    CREATE_MACRO -->|"Initializes"| INSTR
    INSTR -->|"Input to"| ENCODE_FUNC
    ENCODE_FUNC -->|"Produces"| ENC
    ENC -->|"Written to"| BYTES
```
**Sources**: [core/ir/decode_shared.c:243-245](), [core/ir/x86/encode.c:37-45](), [core/ir/opnd_api.h:40-44]()

### Data Flow: Decoding and Encoding

The flow of data through the IR involves the `instr_info_t` table, which holds static information about instructions (like implicit eflags or operand types) [core/ir/decode.h:84-122]().

```mermaid
graph LR
    subgraph "Decoding Flow"
        D_BYTES["app_pc bytes"] --> D_DEC["decode()"]
        D_DEC --> D_TABLE["instr_info_t lookup"]
        D_TABLE --> D_INSTR["instr_t populated"]
    end

    subgraph "Encoding Flow"
        E_INSTR["instr_t modified"] --> E_ENC["instr_encode()"]
        E_ENC --> E_TABLE["instr_info_t check"]
        E_TABLE --> E_BYTES["Generated bytes"]
    end
```
**Sources**: [core/ir/decode.h:84-122](), [core/ir/x86/decode.c:138-161](), [core/ir/x86/encode.c:58-123]()

---

## Key Functions and Implementation

### Decoding Entry Points
- `decode(dcontext_t *dcontext, byte *pc, instr_t *instr)`: Decodes a single instruction from `pc` into `instr` [core/ir/x86/decode.c:96-98]().
- `decode_from_copy()`: Decodes from a buffer instead of the original app location.
- `instr_decode_with_current_dcontext()`: Internal helper used when operands need to be validated on-demand [core/ir/instr_inline_api.h:51-54]().

### Encoding Entry Points
- `instr_encode(dcontext_t *dcontext, instr_t *instr, byte *pc)`: Encodes `instr` into the buffer at `pc` [core/ir/x86/encode.c:91-92]().
- `instrlist_encode(dcontext_t *dcontext, instrlist_t *ilist, byte *pc, bool has_labels)`: Encodes an entire list of instructions, resolving relative offsets and labels [suite/tests/api/drdecode_x86.c:64-65]().

### IR Manipulation
- `instr_get_opcode(instr_t *instr)`: Returns the `OP_` constant [core/ir/encode_api.h:121-125]().
- `opnd_get_reg(opnd_t op)`: Extracts the register ID from a register operand [suite/tests/api/drdecode_x86.c:147]().
- `instr_set_translation(instr_t *instr, app_pc pc)`: Sets the original application address for an instruction, crucial for fault translation.

**Sources**: [core/ir/x86/decode.c:96-161](), [core/ir/x86/encode.c:91-123](), [core/ir/instr_inline_api.h:51-54](), [suite/tests/api/drdecode_x86.c:60-158]()

---

## Architecture-Specific Details

### Vector Length Handling
For modern ISAs with variable vector lengths (AArch64 SVE or RISC-V Vector), DynamoRIO maintains a global or thread-local vector length state.
- `dr_set_vector_length(int vl)`: Configures the length in bits (e.g., 128 to 2048 for SVE) [core/ir/decode_shared.c:187-208]().
- `dr_get_vector_length()`: Retrieves the current configured length [core/ir/decode_shared.c:210-214]().

### x86 Specifics
The x86 IR must handle complex prefixing (Lock, Segments, VEX/EVEX).
- `PREFIX_SIGNIFICANT`: Defines which prefixes affect instruction semantics (e.g., `PREFIX_LOCK`, `PREFIX_XACQUIRE`) [core/ir/decode.h:52-54]().
- `opnd_is_vsib(opnd_t op)`: Specifically checks for VSIB (Vector Sparse Index Base) addressing used in AVX instructions [core/ir/opnd_shared.c:180-186]().

**Sources**: [core/ir/decode_shared.c:180-214](), [core/ir/decode.h:52-70](), [core/ir/opnd_shared.c:180-186]()

---

