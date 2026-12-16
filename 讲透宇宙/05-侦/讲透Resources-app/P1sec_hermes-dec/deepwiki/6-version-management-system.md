<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 6 Version Management System · fetched 2026-11-16 -->

# Version Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/utils/git_tags.ps1](src/hermes_dec/utils/git_tags.ps1)
- [src/hermes_dec/utils/git_tags.sh](src/hermes_dec/utils/git_tags.sh)

</details>



This document explains how `hermes-dec` manages compatibility across multiple versions of the Hermes bytecode format through version tracking, parser module organization, and runtime selection mechanisms.

For information about the actual bytecode format changes between versions, see [Bytecode Versions and Evolution](#2.2). For details on how parser modules are generated from source definitions, see [Code Generation System](#7).

## Purpose and Scope

The Version Management System enables `hermes-dec` to parse and decompile Hermes bytecode files across a wide range of format versions (v51 through v99). It addresses the challenge that the Hermes VM bytecode format has evolved significantly over time, with changes to instruction opcodes, operand layouts, and file structure.

The system consists of three primary components:

1.  **Version tracking**: Mapping between Hermes VM releases (Git tags/commits) and bytecode version numbers.
2.  **Parser module organization**: Version-specific Python modules (`hbc51.py` through `hbc99.py`) containing instruction definitions.
3.  **Runtime selection**: Dynamic loading of the appropriate parser module based on the version header in the HBC file.

For details, see [Bytecode Version History](#6.1) and [Version-Specific Modules](#6.2).

**Sources:** [src/hermes_dec/utils/git_tags.sh:1-71](), [src/hermes_dec/utils/git_tags.ps1:1-65]()

## Version Tracking and Identification

### Git Tag to Version Mapping

The `git_tags.sh` and `git_tags.ps1` scripts maintain the authoritative mapping between Hermes VM source code releases and bytecode version numbers. This metadata is used by code generation scripts to download and process the correct source definitions from the official Hermes repository.

```mermaid
graph TB
    subgraph "Hermes VM Repository"
        V001["v0.0.1 Tag"]
        V0110["v0.11.0 Tag"]
        V0120["v0.12.0 Tag"]
        COMMIT98["Commit becc964<br/>(v98)"]
        COMMIT99["Commit 913d31a<br/>(v99)"]
    end
    
    subgraph "Bytecode Versions"
        BC51["Version 51"]
        BC85["Version 85"]
        BC89["Version 89"]
        BC98["Version 98"]
        BC99["Version 99"]
    end
    
    V001 --> BC51
    V0110 --> BC85
    V0120 --> BC89
    COMMIT98 --> BC98
    COMMIT99 --> BC99
    
    subgraph "Parser Modules"
        HBC51["hbc51.py"]
        HBC85["hbc85.py"]
        HBC89["hbc89.py"]
        HBC98["hbc98.py"]
        HBC99["hbc99.py"]
    end
    
    BC51 --> HBC51
    BC85 --> HBC85
    BC89 --> HBC89
    BC98 --> HBC98
    BC99 --> HBC99
```

The `GIT_TAGS` array contains version tags and commit hashes that correspond to significant bytecode format changes. The `TAG_TO_VERSION` associative array provides the mapping from these references to internal module identifiers like `hbc98` or `hbc99`.

**Sources:** [src/hermes_dec/utils/git_tags.sh:10-105](), [src/hermes_dec/utils/git_tags.ps1:4-100]()

### Version Number in Bytecode Files

Each HBC bytecode file contains a 32-bit version number in its header. This version number is read during file parsing and used by the `get_parser()` function to select the appropriate parser module.

```mermaid
graph LR
    FILE["HBC File"]
    MAGIC["Magic: 0x1f1903c103bc1fc6"]
    VERSION["Version: uint32"]
    
    FILE --> MAGIC
    MAGIC --> VERSION
    
    VERSION --> GETPARSER["get_parser(bytecode_version)"]
    GETPARSER --> MODULE["Selected Parser Module<br/>(hbc*.py)"]
```

**Sources:** [src/hermes_dec/utils/git_tags.sh:11-70]()

## Parser Module Architecture

### Module Structure

Each version-specific parser module (e.g., `hbc98.py`, `hbc99.py`) is generated from Hermes VM source definitions. These modules contain the necessary metadata for the decompiler to interpret the binary stream.

- **OperandType definitions**: Type specifications (e.g., `Reg8`, `Addr32`, `UInt16`).
- **Instruction classes**: One class per instruction with opcode number and operand layout.
- **Opcode lookup tables**: `_opcode_to_instruction` and `_name_to_instruction` dictionaries.
- **Builtin function names**: `_builtin_function_names` list for disassembly output.

```mermaid
graph TB
    subgraph "Parser Module Entity Space"
        OT["OperandType"]
        INST["Instruction"]
        OT_MAP["_opcode_to_instruction"]
        NAME_MAP["_name_to_instruction"]
        BUILTINS["_builtin_function_names"]
    end
    
    subgraph "Logic Space"
        PARSER["parse_hbc_bytecode()"]
        DISASM["Disassembler"]
        DECOMP["Decompiler"]
    end
    
    OT_MAP --> PARSER
    NAME_MAP --> DISASM
    BUILTINS --> DISASM
    INST --> DECOMP
```

For details, see [Version-Specific Modules](#6.2).

**Sources:** [src/hermes_dec/utils/git_tags.sh:73-105]()

## Runtime Version Selection

### The get_parser Function

The `get_parser()` function performs runtime selection of the appropriate parser module based on the bytecode version number read from the file.

### Parser Module Table

The `parser_module_tbl` dictionary maps bytecode version numbers to imported parser modules. Note that some versions map to the same module if no bytecode changes occurred between them.

**Key observations from the mapping:**
- **Version 92**: Contains changes that were later reverted [src/hermes_dec/utils/git_tags.sh:60-61]().
- **Version 93**: Similar to version 91 [src/hermes_dec/utils/git_tags.sh:62]().
- **Version 97**: Hermes static, based off version 90 [src/hermes_dec/utils/git_tags.sh:66]().
- **Version 98/99**: The most recent supported versions [src/hermes_dec/utils/git_tags.sh:69-70]().

### Fallback Logic

The fallback mechanism allows `hermes-dec` to handle bytecode versions that don't have dedicated parser modules by using the most recent compatible parser. It sorts all available parser version numbers in descending order and finds the highest version number that is less than or equal to the target version.

**Sources:** [src/hermes_dec/utils/git_tags.sh:60-71]()

## Special Version Cases

### Reversions and Static Hermes

The version history is not always linear. 
- **Version 92** introduced changes that were reverted in **Version 93**, then reintroduced in **Version 94** [src/hermes_dec/utils/git_tags.sh:60-63]().
- **Version 97** represents "Hermes static" and is actually based on the older **Version 90** format [src/hermes_dec/utils/git_tags.sh:66]().

**Sources:** [src/hermes_dec/utils/git_tags.sh:60-71]()

---

