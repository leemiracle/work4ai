<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 7 Code Generation System · fetched 2026-11-16 -->

# Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/utils/hermes_bytecode_structs_parser.py](src/hermes_dec/utils/hermes_bytecode_structs_parser.py)
- [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py](src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py)

</details>



The Code Generation System automates the creation of version-specific bytecode parser modules and cross-version documentation from Hermes VM source definitions. This system processes Hermes `.def` and `.h` files to generate Python modules that define instruction structures, operand types, and builtin functions for each supported bytecode version.

For information about how the generated parser modules are used at runtime, see [Version-Specific Parser Selection](#4.5). For details on the individual generated modules themselves, see [Version-Specific Modules](#6.2).

## Purpose and Scope

The code generation system serves two primary functions:

1.  **Parser Module Generation**: Creates version-specific Python modules (e.g., `hbc51.py`, `hbc99.py`) containing `Instruction` class definitions, `OperandType` mappings, and builtin function name lists.
2.  **Documentation Generation**: Produces `opcodes_table.html`, an interactive cross-version comparison table showing opcode evolution across Hermes releases.

This system eliminates manual maintenance of instruction definitions and ensures consistency with the upstream Hermes VM source code.

## Architecture Overview

The following diagram illustrates the flow from Hermes source definitions to the generated artifacts used by `hermes-dec`.

```mermaid
graph TB
    subgraph "Natural Language & Spec Space"
        HERMES_SRC["Hermes C++ Source (.def/.h)"]
        DOC_SPEC["Opcode Documentation"]
    end

    subgraph "Code Entity Space: Generators"
        TABLE_GEN["hermes_bytecode_structs_table_gen.py"]
        STRUCT_PARSER["hermes_bytecode_structs_parser.py"]
    end

    subgraph "Code Entity Space: Generated Output"
        HTML_TABLE["docs/opcodes_table.html"]
        HBC_MODULES["src/hermes_dec/parsers/hbc_opcodes/hbc*.py"]
    end

    HERMES_SRC --> TABLE_GEN
    HERMES_SRC --> STRUCT_PARSER
    
    TABLE_GEN --> HTML_TABLE
    STRUCT_PARSER --> HBC_MODULES

    HBC_MODULES -.-> |"Imported by"| PARSER_TBL["hbc_file_parser.py:parser_module_tbl"]
```

**Diagram: Code Generation Pipeline Architecture**

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:1-12](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:1-12]()

## Opcode Table Generation

The script `hermes_bytecode_structs_table_gen.py` creates a comprehensive HTML table showing opcode evolution across all supported bytecode versions. It iterates through a list of `GIT_TAGS` [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:15-17]() to find corresponding `.def` files and builds a structural map of every instruction.

### Change Detection
The generator tracks structural changes (size or operand types) between versions. If an instruction's structure differs from the previous version, the `ColumnInfo.has_changed_from_previous` flag is set [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:45-45](), which triggers a CSS highlight in the final HTML [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:56-57]().

For more details, see [Opcode Table Generation](#7.1).

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:22-79](), [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:91-115]()

## Parser Module Generation

The `hermes_bytecode_structs_parser.py` script generates the core parsing logic for `hermes-dec`. It reads `BytecodeList-*.def` and `Builtins-*.def` files to produce Python modules like `hbc99.py`.

### Generator Logic
The script maps C++ macros to Python objects:
- `DEFINE_OPCODE` becomes an `Instruction` instance [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:130-132]().
- `DEFINE_OPERAND_TYPE` becomes an `OperandType` definition [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:125-129]().
- `OPERAND_FUNCTION_ID` and similar macros assign semantic meaning to instruction operands [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:147-154]().

```mermaid
graph LR
    subgraph "Generator: hermes_bytecode_structs_parser.py"
        MATCH["match(r'^((?:DEFINE|OPERAND)...')"]
        GEN_INST["Generate Instruction()"]
        GEN_BUILTIN["Generate _builtin_function_names"]
    end

    subgraph "Output: hbc*.py"
        INST_LIST["_instructions: List[Instruction]"]
        OP_MAP["_opcode_to_instruction: Dict"]
        BUILTIN_LIST["_builtin_function_names: List[str]"]
    end

    MATCH --> GEN_INST
    GEN_INST --> INST_LIST
    INST_LIST --> OP_MAP
    GEN_BUILTIN --> BUILTIN_LIST
```

**Diagram: Parser Module Internal Structure Generation**

For more details, see [Parser Module Generation](#7.2).

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:116-160]()

## Adding Support for New Versions

When a new version of React Native/Hermes is released, maintainers must update the `GIT_TAGS` list and provide the corresponding `.def` and `.h` files from the Hermes source tree.

### Workflow Summary
1.  Add the new tag to `GIT_TAGS` in the generator scripts [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:15-17]().
2.  Place the new `.def` and `.h` files in the `original_hermes_bytecode_c_src` directory.
3.  Run the generators to create the new `hbc*.py` module.
4.  Update the `parser_module_tbl` in the main parsing logic.

For a step-by-step guide, see [Adding Support for New Versions](#7.3).

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:16-38](), [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:97-113]()

---

