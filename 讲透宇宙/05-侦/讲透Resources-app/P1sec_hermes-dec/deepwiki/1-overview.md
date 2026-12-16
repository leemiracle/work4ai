<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [hbc-decompiler](hbc-decompiler)
- [hbc-disassembler](hbc-disassembler)
- [hbc-file-parser](hbc-file-parser)
- [pyproject.toml](pyproject.toml)
- [snapcraft.yaml](snapcraft.yaml)

</details>



## Purpose and Scope

This document provides a high-level introduction to `hermes-dec`, a reverse-engineering tool for analyzing React Native applications compiled to Hermes VM bytecode (HBC). It explains what the tool does, why it exists, and how the major components work together.

For step-by-step usage instructions, see [Getting Started](#1.1). For details on individual command-line tools, see [Command-Line Tools](#3). For deep technical details on the parsing and decompilation systems, see [Parsing System Architecture](#4) and [Decompilation Pipeline](#5).

**Sources:** [README.md:1-91]()

## What is Hermes Bytecode?

The Hermes VM is a JavaScript engine optimized for React Native, announced by Facebook in July 2019. Since React Native 0.70 (September 2022), Hermes has been the default compilation target for Android applications. When a React Native application is built with Hermes enabled, the JavaScript source code is compiled into a binary bytecode format called **HBC** (Hermes Bytecode). [README.md:5-15]()

In Android APK files, this bytecode is typically located at `assets/index.android.bundle`. The file can be identified using the `file` command:

```bash
$ file assets/index.android.bundle
assets/index.android.bundle: Hermes JavaScript bytecode, version 84
```

The `hermes-dec` tool exists to reverse this compilation process, allowing security researchers and developers to analyze the code within React Native applications. [README.md:17-25]()

**Sources:** [README.md:5-25](), [hbc-file-parser:69-71]()

## System Capabilities

`hermes-dec` provides three primary analysis modes, each implemented as a separate command-line tool defined in `project.scripts`:

| Tool | Output Format | Purpose | Code Entry Point |
|------|---------------|---------|------------------|
| `hbc-file-parser` | Standard Output | Inspect file headers, strings, and metadata | [hermes_dec/parsers/hbc_file_parser.py]() |
| `hbc-disassembler` | `.hasm` | Disassemble bytecode to assembly listing | [hermes_dec/disassembly/hbc_disassembler.py]() |
| `hbc-decompiler` | `.js` | Decompile to pseudo-JavaScript | [hermes_dec/decompilation/hbc_decompiler.py]() |

All three tools share a common parsing foundation built on the `HBCReader` class, which handles version-specific bytecode format variations. [hbc-file-parser:99-143]()

The system supports Hermes bytecode versions from early releases up to version 99. [hbc-file-parser:73-78]()

**Sources:** [README.md:74-91](), [pyproject.toml:40-43](), [hbc-file-parser:73-143]()

## Overall System Architecture

```mermaid
graph TB
    subgraph Input["Input Files"]
        HBC["HBC Bytecode<br/>index.android.bundle"]
        HERMESSRC["Hermes VM Sources<br/>BytecodeList.def"]
    end
    
    subgraph CodeGen["Code Generation (Offline)"]
        STRUCTPARSE["hermes_bytecode_structs_parser.py<br/>Generates version-specific modules"]
        TABLEGEN["hermes_bytecode_structs_table_gen.py<br/>Generates opcodes_table.html"]
    end
    
    subgraph Generated["Generated Code"]
        HBCMODS["hbc51.py ... hbc99.py<br/>Instruction definitions<br/>_opcode_to_instruction"]
        OPCTABLE["opcodes_table.html<br/>Cross-version reference"]
    end
    
    subgraph CoreParsing["Core Parsing Layer"]
        HBCREADER["HBCReader<br/>hbc_file_parser.py<br/>Parses file structure"]
        BCPARSER["hbc_bytecode_parser.py<br/>parse_hbc_bytecode()"]
        REGEXPARSER["regexp_bytecode_parser.py<br/>parse_regex()"]
    end
    
    subgraph Tools["Analysis Tools"]
        FILEPARSER["hbc-file-parser"]
        DISASM["hbc-disassembler"]
        DECOMPILE["hbc-decompiler"]
    end
    
    HERMESSRC --> STRUCTPARSE
    HERMESSRC --> TABLEGEN
    STRUCTPARSE --> HBCMODS
    TABLEGEN --> OPCTABLE
    
    HBC --> HBCREADER
    HBCMODS -.->|"imported at runtime"| HBCREADER
    
    HBCREADER --> BCPARSER
    HBCREADER --> REGEXPARSER
    
    HBCREADER --> FILEPARSER
    BCPARSER --> DISASM
    BCPARSER --> DECOMPILE
    
    style HBCREADER fill:#f9f9f9
    style BCPARSER fill:#f9f9f9
    style DECOMPILE fill:#efefef
```

**Diagram: High-Level System Architecture**

The system operates in two phases:
1. **Offline Code Generation**: Automated tools process Hermes VM source definitions to create Python parser modules and documentation. [pyproject.toml:44-46]()
2. **Runtime Analysis**: The `HBCReader` class in `hbc_file_parser.py` loads the binary data, identifies the version, and uses the generated modules to interpret the bytecode. [hbc-file-parser:99-143]()

**Sources:** [pyproject.toml:40-46](), [hbc-file-parser:28-41](), [hbc-decompiler:15-28]()

## Key Code Components

The following diagram maps high-level system concepts to their concrete implementations in the codebase:

```mermaid
graph LR
    subgraph Concepts["System Concepts"]
        C1["File Format Parser"]
        C2["Instruction Parser"]
        C3["Version Selection"]
        C4["Decompilation Pipeline"]
    end
    
    subgraph Code["Code Entities"]
        HBCReaderCls["HBCReader class<br/>hbc_file_parser.py"]
        ParseFunc["parse_hbc_bytecode()<br/>hbc_bytecode_parser.py"]
        GetParser["get_parser()<br/>hbc_bytecode_parser.py"]
        DecompFunc["decompile_function()<br/>hbc_decompiler.py"]
    end
    
    C1 --> HBCReaderCls
    C2 --> ParseFunc
    C3 --> GetParser
    C4 --> DecompFunc
```

**Diagram: Concept-to-Code Mapping**

### Core Classes and Functions

| Concept | Implementation | File | Key Responsibility |
|---------|----------------|------|-------------------|
| File structure parser | `HBCReader` | [hermes_dec/parsers/hbc_file_parser.py]() | Parses headers, strings, and function tables |
| Instruction parser | `parse_hbc_bytecode` | [hermes_dec/parsers/hbc_bytecode_parser.py]() | Decodes individual instructions from buffers |
| Version resolver | `get_parser` | [hermes_dec/parsers/hbc_bytecode_parser.py]() | Returns the appropriate version module (e.g., `hbc84`) |
| Decompilation Engine | `HermesDecompiler` | [hermes_dec/decompilation/defs.py]() | Manages state during the multi-pass decompilation |
| Decompilation Pass 1 | `pass1_set_metadata` | [hermes_dec/decompilation/pass1_set_metadata.py]() | Analyzes control flow and basic blocks |

**Sources:** [hbc-file-parser:99-143](), [hbc-decompiler:15-28](), [hbc-disassembler:23-74]()

## Typical Analysis Workflow

```mermaid
graph TD
    START["User has APK/Bundle"]
    IDENTIFY["Run: file index.android.bundle<br/>Check Hermes version"]
    
    subgraph Analysis["Analysis Options"]
        PARSER["hbc-file-parser<br/>Examine Headers/Metadata"]
        DISASM["hbc-disassembler<br/>View Assembly Listing"]
        DECOMP["hbc-decompiler<br/>View Pseudo-JS Code"]
    end
    
    START --> IDENTIFY
    IDENTIFY --> PARSER
    IDENTIFY --> DISASM
    IDENTIFY --> DECOMP
```

**Diagram: User Workflow**

**Sources:** [README.md:51-91]()

## Installation and Dependencies

The application relies primarily on the Python 3.10+ standard library. [README.md:28](), [pyproject.toml:16]()

You can install the tool via several package managers:
- **Snap**: `sudo snap install hermes-dec` [README.md:34]()
- **AUR**: `yay -S hermes-dec` [README.md:41]()
- **uv**: `uv tool install hermes-dec` [README.md:45]()
- **pipx**: `pipx install hermes-dec` [README.md:48]()

**Sources:** [README.md:26-50](), [pyproject.toml:1-29]()

## Related Pages

- For installation and basic usage: see [Getting Started](#1.1)
- For understanding tool outputs: see [Understanding the Output](#1.2)
- For tool-specific documentation: see [Command-Line Tools](#3)
- For parsing internals: see [Parsing System Architecture](#4)
- For decompilation internals: see [Decompilation Pipeline](#5)

---

