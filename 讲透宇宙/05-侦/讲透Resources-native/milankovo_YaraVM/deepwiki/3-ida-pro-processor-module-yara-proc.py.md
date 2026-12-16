<!-- source: DeepWiki mcp.deepwiki.com · repo milankovo/YaraVM · page 3 IDA Pro Processor Module (yara_proc.py) · fetched 2026-11-16 -->

# IDA Pro Processor Module (yara_proc.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yara_proc.py](src/yara_proc.py)

</details>



The `yara_proc.py` module is the core component of the YaraVM plugin suite that enables IDA Pro to understand and visualize YARA bytecode. By implementing the `ida_idp.processor_t` interface, it transforms raw bytes in the `YR_CODE_SECTION` and `YR_RE_CODE_SECTION` into human-readable assembly.

## Overview of yara_processor_t

The module defines the `yara_processor_t` class, which serves as the entry point for IDA's processor engine [src/yara_proc.py:446-446](). This class handles the complete lifecycle of instruction visualization, from identifying opcodes to emulating control flow for graph view generation.

### Key Responsibilities
*   **Instruction Decoding**: Translates YARA opcodes (e.g., `OP_INIT_RULE`, `OP_PUSH`) into IDA `insn_t` objects.
*   **Operand Parsing**: Decodes immediate values, relative offsets, and rule indices based on the instruction flags.
*   **Control Flow Analysis**: Identifies jump targets and halts to build the function graph.
*   **Regex Disassembly**: Provides specialized handling for the YARA regex engine's custom bytecode.

### Data-Code Relationship
The following diagram illustrates how the Python classes in `yara_proc.py` interact with IDA Pro's SDK structures to produce the disassembly view.

**Processor Module Architecture**
```mermaid
graph TD
    subgraph "IDA SDK Entities"
        IDP["processor_t"]
        INSN["insn_t"]
        OUT["outctx_t"]
    end

    subgraph "yara_proc.py Entities"
        YP["yara_processor_t"]
        OT["OPCODES Table"]
        FL["FL (Flag Enum)"]
    end

    YP -- "inherits" --> IDP
    YP -- "references" --> OT
    OT -- "uses" --> FL
    
    YP -- "populates (ev_ana_insn)" --> INSN
    YP -- "renders (ev_out_insn)" --> OUT
    
    INSN -- "contains" --> OP["Opcode & Operands"]
```
Sources: [src/yara_proc.py:27-61](), [src/yara_proc.py:63-214](), [src/yara_proc.py:446-446]()

---

## Instruction Set & Opcode Table
The processor module maintains a comprehensive mapping of YARA's virtual machine instructions. Each entry in the `OPCODES` table defines the byte value, the mnemonic string, and a set of flags from the `FL` enum that dictate how IDA should parse the subsequent bytes.

*   **Logic Opcodes**: Standard VM operations like `OP_AND` [src/yara_proc.py:66-66](), `OP_PUSH` [src/yara_proc.py:78-78](), and rule-specific logic like `OP_INIT_RULE` [src/yara_proc.py:96-96]().
*   **Operand Encoding**: Uses flags like `OP1_REL_32` or `OP1_RULE_IDX_64` to determine if an operand is a relative jump or a 64-bit index into the rules table [src/yara_proc.py:33-37]().

For a full list of supported opcodes and their encoding schemes, see **[Instruction Set & Opcode Table](#3.1)**.

---

## Instruction Analysis & Emulation Cycle
The "Intelligence" of the processor resides in the analysis and emulation callbacks. These functions allow IDA to understand the "meaning" of the bytes beyond just their text mnemonics.

*   **Analysis (`ev_ana_insn`)**: Consumes bytes from the IDB and populates the `insn_t` structure. It handles the variable-length nature of YARA instructions [src/yara_proc.py:321-321]().
*   **Emulation (`ev_emu_insn`)**: Informs IDA about the execution flow. It creates "Code Xrefs" for jumps (e.g., `OP_JZ`) and "Data Xrefs" for rule references, enabling the use of IDA's Graph View and "X" (cross-references) hotkey [src/yara_proc.py:382-382]().

For details on how offsets are resolved and how the graph is constructed, see **[Instruction Analysis & Emulation Cycle](#3.2)**.

---

## Disassembly Output & Regex Bytecode
The final stage of the processor module is rendering the decoded information into the IDA UI.

*   **Custom Rendering**: The `ev_out_insn` callback formats the instruction and its operands for display [src/yara_proc.py:421-421]().
*   **Regex Engine**: YARA uses a specialized bytecode for its regex engine (prefixed with `RE_OPCODE_*`) [src/yara_proc.py:191-214](). The processor includes a sub-parser to handle complex regex structures like character classes (bitfields) and greedy/ungreedy repeats.

**Regex Analysis Flow**
```mermaid
graph LR
    subgraph "YR_RE_CODE_SECTION"
        RE_BYTE["Raw Regex Bytes"]
    end

    subgraph "yara_proc.py Logic"
        CLASS_STR["class_to_str()"]
        OUT_OP["ev_out_operand()"]
    end

    RE_BYTE -- "RE_OPCODE_CLASS" --> CLASS_STR
    CLASS_STR -- "Formatted Bitfield" --> OUT_OP
    OUT_OP -- "UI Display" --> IDA_VIEW["IDA Disassembly"]
```

For details on regex bitfield visualization and output callbacks, see **[Disassembly Output & Regex Bytecode](#3.3)**.

---
**Sources:**
* [src/yara_proc.py:27-214]() (Opcodes and Flags)
* [src/yara_proc.py:321-444]() (Analysis, Emulation, and Output callbacks)
* [src/yara_proc.py:446-512]() (Processor Class Definition)

---

