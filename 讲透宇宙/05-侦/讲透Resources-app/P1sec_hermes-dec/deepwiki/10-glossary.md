<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/opcodes_table.html](docs/opcodes_table.html)
- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/pass2_transform_code.py](src/hermes_dec/decompilation/pass2_transform_code.py)
- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)
- [src/hermes_dec/utils/git_tags.sh](src/hermes_dec/utils/git_tags.sh)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used within `hermes-dec`. It serves as a technical reference for onboarding engineers to understand the mapping between Hermes VM concepts and their implementation in this tool.

## Core Terminology

### HBC (Hermes Bytecode)
The binary format used by the Hermes VM to execute JavaScript. It consists of a header, function headers, string tables, and bytecode instructions.
*   **Implementation**: Handled primarily by the `HBCReader` class.
*   **Source**: [src/hermes_dec/parsers/hbc_file_parser.py:99-142](), [README.md:1-21]()

### Basic Block
A sequence of bytecode instructions with exactly one entry point and one exit point. In `hermes-dec`, these are used to build the Control Flow Graph (CFG).
*   **Class**: `BasicBlock` [src/hermes_dec/decompilation/defs.py:43-101]()
*   **Data Flow**: Identified during Pass 1 of decompilation to determine jump targets and exception handler boundaries.

### Token / TokenString
The intermediate representation used by the decompiler to transition from raw bytecode to high-level JavaScript-like syntax. A `TokenString` is a collection of `Token` objects (e.g., `AssignmentToken`, `RawToken`).
*   **Classes**: `TokenString`, `RawToken`, `AssignmentToken`, etc. [src/hermes_dec/decompilation/defs.py:211-230]() (referenced), [src/hermes_dec/decompilation/pass2_transform_code.py:7-38]()
*   **Usage**: Generated in Pass 2 [src/hermes_dec/decompilation/pass2_transform_code.py:52-112]() and rendered into strings in `output_code`.

### SLP (Serialized Literal Parser)
A subsystem for decoding Hermes' serialized literal arrays and objects. These are often used for initializing large arrays or object constants.
*   **Functions**: `unpack_slp_array` [src/hermes_dec/parsers/serialized_literal_parser.py]() (referenced in [src/hermes_dec/parsers/hbc_file_parser.py:29]())
*   **Code Pointer**: Used in `ParsedInstruction` to display human-readable array/object contents in disassembly [src/hermes_dec/parsers/hbc_bytecode_parser.py:109-148]().

---

## System Architecture Mapping

The following diagram bridges the "Natural Language" concepts of Hermes files to the specific Python classes and modules in the `hermes-dec` codebase.

### File Parsing Logic
This diagram shows how the `HBCReader` interacts with version-specific parser modules to interpret the file structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HBCFile["Hermes Bytecode File"]
        Vers["Bytecode Version"]
        Opcodes["Opcode Definitions"]
    end

    subgraph "Code Entity Space"
        Reader["class HBCReader (hbc_file_parser.py)"]
        GetParser["function get_parser (hbc_bytecode_parser.py)"]
        ParserTbl["parser_module_tbl (hbc_bytecode_parser.py)"]
        VerMod["hbcXX.py (e.g., hbc99.py)"]
        StructTable["opcodes_table.html"]
    end

    HBCFile -->|"Read by"| Reader
    Vers -->|"Determines"| GetParser
    GetParser -->|"Look up"| ParserTbl
    ParserTbl -->|"Imports"| VerMod
    Opcodes -->|"Documented in"| StructTable
    Reader -->|"Uses"| VerMod
```
**Sources**: [src/hermes_dec/parsers/hbc_file_parser.py:99-142](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-207](), [docs/opcodes_table.html:23-38]()

---

## Decompilation Entities

### DecompiledFunctionBody
The primary container for a function's metadata during the decompilation pipeline. It stores exception handlers, basic blocks, and the resulting `TokenString` statements.
*   **Class**: `DecompiledFunctionBody` [src/hermes_dec/decompilation/defs.py:120-155]()
*   **Key Attributes**:
    *   `jump_targets`: Set of addresses that are the destination of a jump [src/hermes_dec/decompilation/defs.py:140]().
    *   `statements`: The list of `TokenString` objects representing the code [src/hermes_dec/decompilation/defs.py:154]().

### Pipeline Data Flow
This diagram associates the logical "Passes" of the decompiler with the data structures they manipulate.

```mermaid
graph LR
    subgraph "Decompilation Passes"
        P1["Pass 1: Metadata (pass1_set_metadata.py)"]
        P2["Pass 2: Transform (pass2_transform_code.py)"]
        P4["Pass 4: Naming (pass4_name_closure_vars.py)"]
    end

    subgraph "Code Entities"
        DFB["class DecompiledFunctionBody"]
        Inst["class ParsedInstruction"]
        Env["class Environment"]
        TS["class TokenString"]
    end

    Inst -->|"Input to"| P1
    P1 -->|"Populates CFG in"| DFB
    DFB -->|"Input to"| P2
    P2 -->|"Generates"| TS
    TS -->|"Stored in"| DFB
    P4 -->|"Populates"| Env
    Env -->|"Attached to"| DFB
```
**Sources**: [src/hermes_dec/decompilation/defs.py:114-155](), [src/hermes_dec/decompilation/pass2_transform_code.py:52-101](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-59]()

---

## Abbreviations & Jargon

| Term | Full Name / Meaning | Code Reference |
| :--- | :--- | :--- |
| **CJS** | CommonJS Modules | `cjs_modules` in `HBCReader` [src/hermes_dec/parsers/hbc_file_parser.py:132]() |
| **Reg8 / Reg32** | Register (8-bit or 32-bit) | Used in opcode documentation [docs/opcodes_table.html:41-76]() |
| **Addr8 / Addr32** | Relative Address Offset | Handled in `ParsedInstruction.__repr__` [src/hermes_dec/parsers/hbc_bytecode_parser.py:104-108]() |
| **SLP** | Serialized Literal Parser | `unpack_slp_array` in `serialized_literal_parser.py` [src/hermes_dec/parsers/hbc_file_parser.py:29]() |
| **Hasm** | Hermes Assembly | Mentioned as output format in `README.md` [README.md:83]() |
| **IP** | Instruction Pointer | Represented as `_funX_ip` in generated output [src/hermes_dec/decompilation/defs.py:205]() |

**Sources**: [src/hermes_dec/parsers/hbc_file_parser.py:29-132](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:104-108](), [src/hermes_dec/decompilation/defs.py:205](), [docs/opcodes_table.html:41-76]()