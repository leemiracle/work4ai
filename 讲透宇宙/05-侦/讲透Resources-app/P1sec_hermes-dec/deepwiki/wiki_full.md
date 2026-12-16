# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [snapcraft.yaml](snapcraft.yaml)

</details>



This page provides installation instructions and basic usage examples to help you begin analyzing Hermes bytecode (HBC) files with `hermes-dec`. By the end of this guide, you will have performed your first disassembly and decompilation of a React Native application's bytecode.

## Prerequisites

`hermes-dec` is designed to be lightweight. The application itself only relies on the Python 3.x standard library for core functionality [README.md:28-28]().

**System Requirements:**
- **Python:** Version 3.10 or higher is required [pyproject.toml:16-16]().
- **Operating System:** Linux (Ubuntu/Archlinux recommended), macOS, or Windows.
- **Tools:** `file` utility (standard on Linux/macOS) for bytecode version identification [README.md:20-22]().

**Target Files:**
- Hermes JavaScript bytecode files (`.bundle` files).
- In Android APKs, these are typically found at `assets/index.android.bundle` [README.md:17-22]().

Sources: [README.md:17-28](), [pyproject.toml:16-16]()

## Installation

You can install the tool through several package managers depending on your distribution.

### Recommended Installation Methods

| Method | Command | Platform |
| :--- | :--- | :--- |
| **Snap** | `sudo snap install hermes-dec` | Ubuntu / Linux |
| **AUR** | `yay -S hermes-dec` | Archlinux |
| **uv** | `uv tool install hermes-dec` | All (requires [astral-uv](https://github.com/astral-sh/uv)) |
| **pipx** | `pipx install hermes-dec` | All |

If using **Snap**, the commands are namespaced:
- `hermes-dec.hbc-disassembler`
- `hermes-dec.hbc-file-parser`
- `hermes-dec.hbc-decompiler`

Sources: [README.md:30-49]()

### Local Development Setup

If you prefer to run from source or contribute to the project:

```bash
git clone https://github.com/P1sec/hermes-dec.git
cd hermes-dec/
```

The project uses `uv` as the build backend [pyproject.toml:2-4](). You can install development and test dependencies using:
- `pip install .[test]` for testing [pyproject.toml:32-32]().
- `pip install .[codegen]` for the opcode/parser generators [pyproject.toml:31-31]().

Sources: [README.md:53-58](), [pyproject.toml:1-33]()

## System Architecture & Data Flow

The following diagram illustrates how the command-line tools interface with the core library components.

### Code Entity Mapping: CLI to Implementation

```mermaid
graph TD
    subgraph "CLI Scripts (project.scripts)"
        HFP_CLI["hbc-file-parser"]
        HDS_CLI["hbc-disassembler"]
        HDC_CLI["hbc-decompiler"]
    end

    subgraph "Implementation Entry Points"
        HFP_MAIN["hermes_dec.parsers.hbc_file_parser:main"]
        HDS_MAIN["hermes_dec.disassembly.hbc_disassembler:main"]
        HDC_MAIN["hermes_dec.decompilation.hbc_decompiler:main"]
    end

    subgraph "Core Logic"
        HBCR["HBCReader (Core Parser)"]
        HDCOMP["HermesDecompiler (Pipeline)"]
    end

    HFP_CLI --> HFP_MAIN
    HDS_CLI --> HDS_MAIN
    HDC_CLI --> HDC_MAIN

    HFP_MAIN --> HBCR
    HDS_MAIN --> HBCR
    HDC_MAIN --> HDCOMP
    HDCOMP --> HBCR
```

**Figure 1: Mapping CLI commands to Python entry points defined in `pyproject.toml`.**

Sources: [pyproject.toml:40-43]()

## First Analysis Workflow

### 1. Extracting the Bundle
Android APK files are ZIP archives. Use any unzipping tool to extract the assets:

```bash
7z x my_application.apk -o app_files
cd app_files
```

Sources: [README.md:60-65]()

### 2. Identifying the Bytecode Version
Check if the bundle is indeed Hermes bytecode and note the version:

```bash
file assets/index.android.bundle
# Output: assets/index.android.bundle: Hermes JavaScript bytecode, version 84
```

Sources: [README.md:70-72]()

### 3. Parsing File Headers
Use `hbc-file-parser` to view the internal structure (string tables, function counts, etc.):

```bash
hbc-file-parser assets/index.android.bundle
```

Sources: [README.md:74-78]()

### 4. Disassembling to Assembly
Generate a `.hasm` file containing the Hermes instructions:

```bash
hbc-disassembler assets/index.android.bundle output.hasm
```

Sources: [README.md:80-84]()

### 5. Decompiling to Pseudo-JS
Generate high-level pseudo-code for easier logic analysis:

```bash
hbc-decompiler assets/index.android.bundle output.js
```

**Note:** The decompiler currently produces pseudo-code. It does not yet fully retranscribe all loop or conditional structures into valid JavaScript [README.md:86-90]().

Sources: [README.md:86-90]()

## Analysis Pipeline Overview

The following diagram bridges the user's "Natural Language" goals (Extract, Disassemble, Decompile) with the specific "Code Entities" that handle them.

### Code Entity Mapping: Analysis Pipeline

```mermaid
flowchart LR
    FILE[".bundle File"] -- "Read" --> READER["HBCReader Class"]
    
    subgraph "Disassembly Path"
        READER -- "Instructions" --> DIS_MAIN["hbc_disassembler.py:main"]
        DIS_MAIN -- "Format" --> HASM["Output .hasm"]
    end

    subgraph "Decompilation Path"
        READER -- "CFG/Tokens" --> DEC_CORE["hermes_dec.decompilation.hbc_decompiler"]
        DEC_CORE -- "Passes" --> PASS1["pass1_set_metadata"]
        PASS1 -- "Passes" --> PASS2["pass2_transform_code"]
        PASS2 -- "Format" --> HJS["Output .js"]
    end
```

**Figure 2: Data flow from raw file to final output via internal classes.**

Sources: [pyproject.toml:41-43](), [README.md:80-90]()

## Troubleshooting & Support

- **Opcodes Reference:** If you encounter unfamiliar instructions in the `.hasm` output, refer to the [auto-generated opcode documentation](https://p1sec.github.io/hermes-dec/opcodes_table.html) [README.md:92-97]().
- **Matrix Chat:** Join the community at [#hermes-dec:matrix.org](https://matrix.to/#/#hermes-dec:matrix.org) [snapcraft.yaml:3-3]().
- **Issue Tracker:** Report bugs at [GitHub Issues](https://github.com/P1sec/hermes-dec/issues) [pyproject.toml:38-38]().

Sources: [README.md:92-97](), [snapcraft.yaml:3-3](), [pyproject.toml:38-38]()

---

# Page: Understanding the Output

# Understanding the Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/build.sh](tests/build.sh)
- [tests/version-84/sample.hermes_dec_header](tests/version-84/sample.hermes_dec_header)
- [tests/version-94/sample.hermes_dec_hasm](tests/version-94/sample.hermes_dec_hasm)
- [tests/version-94/sample.hermes_dec_hdec](tests/version-94/sample.hermes_dec_hdec)
- [tests/version-99-202602/sample.hermes_dec_hdec](tests/version-99-202602/sample.hermes_dec_hdec)

</details>



This page explains the different output formats produced by `hermes-dec`'s command-line tools and how to interpret them. Each tool produces a specific type of analysis artifact, from low-level file metadata to high-level pseudo-code representations.

## Overview of Output Formats

`hermes-dec` produces three distinct output formats, each serving a different analysis purpose:

**System Data Flow and Tool Association**
```mermaid
graph TB
    HBC["HBC File<br/>(e.g., sample.hbc)"]
    
    PARSER["hbc-file-parser"]
    DISASM["hbc-disassembler"]
    DECOMPILE["hbc-decompiler"]
    
    HEADER[".hermes_dec_header<br/>File Metadata"]
    HASM[".hermes_dec_hasm<br/>Disassembly"]
    HDEC[".hermes_dec_hdec<br/>Pseudo-code"]
    
    HBC --> PARSER
    HBC --> DISASM
    HBC --> DECOMPILE
    
    PARSER --> HEADER
    DISASM --> HASM
    DECOMPILE --> HDEC
    
    HEADER --> |"Structural Inspection"| ANALYSIS["Analysis Workflow"]
    HASM --> |"Instruction Analysis"| ANALYSIS
    HDEC --> |"Logic Reconstruction"| ANALYSIS
```

| Tool | Output Format | Primary Use Case | Output File Extension |
|------|--------------|------------------|----------------------|
| `hbc-file-parser` | Structured metadata | File structure inspection, string table analysis | `.hermes_dec_header` |
| `hbc-disassembler` | Assembly-like listing | Instruction-level analysis, control flow inspection | `.hermes_dec_hasm` |
| `hbc-decompiler` | Pseudo-JavaScript | High-level logic understanding, variable tracking | `.hermes_dec_hdec` |

**Sources:** [tests/build.sh:14-18]()

## Header Output Format (.hermes_dec_header)

The header output provides structured metadata about the HBC file, including counts, tables, and debug information.

### File Header Section
The header begins with the file's core metadata in a tabular format. This data is extracted by the `HBCReader` class.

```
+-------------------------------------------------------------------------+
| Magic                        | 0x1f1903c103bc1fc6                       |
+-------------------------------------------------------------------------+
| Version                      | 84                                       |
+-------------------------------------------------------------------------+
| SourceHash                   | dffc754413235dc0b9e33962e6515e2cfb870aa8 |
+-------------------------------------------------------------------------+
| FileLength                   | 0x347c6c                                 |
+-------------------------------------------------------------------------+
| FunctionCount                | 17899                                    |
+-------------------------------------------------------------------------+
```

**Key Fields:**
- **Magic**: File format identifier (`0x1f1903c103bc1fc6`).
- **Version**: Bytecode version (e.g., 84, 94, 99). This determines which version-specific parser (e.g., `hbc94.py`) is used.
- **FunctionCount**: Total number of functions defined in the bytecode.

**Sources:** [tests/version-84/sample.hermes_dec_header:2-13]()

### String Table Section
Strings are categorized into Identifiers and UTF-8/UTF-16 literals.

```
=> <StringKind.Identifier: 1>: 'Animated'
=> <StringKind.Identifier: 1>: 'withTiming'
=> <StringKind.Identifier: 1>: 'Math'
```
**Sources:** [tests/version-84/sample.hermes_dec_header:50-70]()

## Disassembly Output Format (.hermes_dec_hasm)

The disassembly output provides an instruction-level view of the bytecode.

### Function Metadata
Each function starts with a header describing its internal structure:
```
=> [Function #0 "global" of 235 bytes]: 1 params, frame size=16, strict=0, exc handler=0, debug info=1  @ offset 0x00000320
  [Debug offsets: source_locs=0x0, scope_desc_data=0x0]
```
- **frame size**: The number of registers (`Reg8`) allocated for this function's stack frame.
- **offset**: The absolute byte offset in the HBC file where the function's bytecode begins.

**Sources:** [tests/version-94/sample.hermes_dec_hasm:1-2]()

### Instruction Listing
Instructions are displayed with their address, mnemonic, and operands.

```
==> 00000000: <DeclareGlobalVar>: <string_id: 17>  # String: 'testx' (Identifier)
==> 0000000f: <CreateEnvironment>: <Reg8: 1>
==> 00000011: <CreateAsyncClosure>: <Reg8: 2, Reg8: 1, function_id: 1>  # Function: [#1 testx of 30 bytes]
==> 00000018: <PutById>: <Reg8: 0, Reg8: 2, UInt8: 1, string_id: 17>  # String: 'testx' (Identifier)
```
- **Operands**: Registers are shown as `Reg8: N`.
- **Comments**: The `#` suffix provides resolved metadata (e.g., resolving `string_id: 17` to `'testx'`).

**Sources:** [tests/version-94/sample.hermes_dec_hasm:6-12]()

## Decompiled Output Format (.hermes_dec_hdec)

The decompiler attempts to reconstruct high-level JavaScript-like logic. It handles complex features like `async` functions, generators, and try-catch blocks.

### Register and Environment Tracking
The decompiler tracks register assignments and environment (closure) variables.

```javascript
r2 = global;
r4 = async function(a0) { // Original name: testx, environment: r3
    r0 = undefined;
    r1 = arguments;
    r3 = awaitAsyncGenerator;
    // ...
    StoreToEnvironment(env_register=1, slot_index=0, value_register=2);
};
```
- **Environment Names**: When possible, the decompiler identifies original function names and the register used for the lexical environment.
- **Explicit Environment Ops**: Operations like `StoreToEnvironment` and `LoadFromEnvironmentToken` represent closure variable access.

**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:5-16]()

### Control Flow Reconstruction
For complex control flow (like generators), the decompiler uses a `switch-case` state machine within a `for` loop to represent the bytecode's jump logic.

```javascript
_fun7: for(var _fun7_ip = 0; ; ) switch(_fun7_ip) {
case 0:
    r0 = LoadFromEnvironmentToken(register=1, slot_index=3);
    if(!(r0 !== r4)) { _fun7_ip = 396; continue _fun7 }
case 20:
    r0 = arguments[1];
    // ...
case 39: // try_start_0
    // ...
}
```
- **`_fun7_ip`**: Represents the Instruction Pointer.
- **Labels**: Comments like `// try_start_0` or `// catch_target0` identify protected regions and exception handlers parsed from the HBC structure.

**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:21-34]()

## Mapping Code Entities to Output

The following diagram bridges the internal parsing logic to the visual output components.

**Internal Logic to Output Mapping**
```mermaid
graph LR
    subgraph "Internal Classes"
        READER["HBCReader"]
        INST["ParsedInstruction"]
        DECOMP["HermesDecompiler"]
    end

    subgraph "Output Components"
        H_META[".hermes_dec_header Metadata"]
        D_ASM[".hermes_dec_hasm Mnemonic"]
        D_CODE[".hermes_dec_hdec Pseudo-JS"]
    end

    READER --> |"parses Header"| H_META
    INST --> |"provides Opcode"| D_ASM
    DECOMP --> |"transforms to TokenString"| D_CODE

    subgraph "Code Entity Space"
        H_FUNC["Function Header"]
        H_STR["String Table"]
        H_OPS["Opcodes"]
    end

    H_FUNC -.-> H_META
    H_STR -.-> D_ASM
    H_OPS -.-> D_CODE
```

**Sources:** [tests/version-94/sample.hermes_dec_hasm:1-51](), [tests/version-99-202602/sample.hermes_dec_hdec:1-21]()

## Comparison of Version Outputs

Different Hermes versions (e.g., 84 vs 99) result in different instruction sets. `hermes-dec` abstracts these differences but they are visible in the disassembly.

| Feature | Version 84/94 | Version 99 |
|---------|---------------|------------|
| **Async Support** | Uses `CreateAsyncClosure` | Uses `awaitAsyncGenerator` patterns |
| **Environment** | `CreateEnvironment` | `CreateFunctionEnvironment` |
| **Instruction Set** | Standard Hermes Opcodes | Enhanced instructions like `GetParentEnvironment` |

**Sources:** [tests/version-94/sample.hermes_dec_hasm:10](), [tests/version-99-202602/sample.hermes_dec_hdec:1-13]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/opcodes_table.html](docs/opcodes_table.html)

</details>



## Purpose and Scope

This page explains the fundamental concepts required to understand `hermes-dec` and the Hermes bytecode format it processes. It covers what Hermes bytecode is, why it exists, its basic structure, and the versioning challenges that `hermes-dec` addresses. 

For detailed information about specific topics, see:
- [Hermes Bytecode Format](#2.1) for in-depth file structure details.
- [Bytecode Versions and Evolution](#2.2) for version-specific changes.
- [Instruction Set Overview](#2.3) for instruction categories and operand types.

## What is Hermes Bytecode?

Hermes is a JavaScript virtual machine optimized for React Native applications. Instead of executing JavaScript source code directly, Hermes compiles JavaScript into a binary bytecode format (HBC) that can be executed more efficiently on mobile devices [README.md:1-7]().

```mermaid
graph LR
    JS["JavaScript Source<br/>.js files"]
    HERMESC["hermesc<br/>Compiler"]
    HBC["Hermes Bytecode<br/>index.android.bundle<br/>.hbc file"]
    HERMESVM["Hermes VM<br/>Runtime"]
    
    JS -->|"Compile"| HERMESC
    HERMESC -->|"Generates"| HBC
    HBC -->|"Execute"| HERMESVM
```

**Key characteristics:**
- **Binary format**: Not human-readable, unlike minified JavaScript [README.md:24-25]().
- **Magic header**: `0x1F1903C103BC1FC6` (encoded form of "Ἑρμῆ", Greek for Hermes).
- **Versioned**: The bytecode format evolves with Hermes VM releases [README.md:7-11]().
- **Embedded in APKs**: Typically located at `assets/index.android.bundle` in React Native Android apps [README.md:17-22]().

Sources: [README.md:1-25]()

## HBC File Structure Overview

An HBC file consists of multiple sections laid out sequentially. The `HBCReader` class in `hermes-dec` parses these sections in order.

```mermaid
graph TB
    subgraph "HBC File Layout"
        MAGIC["Magic Number<br/>0x1F1903C103BC1FC6"]
        HEADER["BytecodeFileHeader<br/>version, functionCount,<br/>stringCount, etc."]
        FUNCTBL["Function Headers<br/>SmallFunctionHeader[]<br/>or LargeFunctionHeader[]"]
        STRKIND["String Kind Entries<br/>Run-length encoded"]
        IDHASH["Identifier Hashes<br/>uint32[]"]
        STRTBL["String Tables<br/>small_string_table<br/>overflow_string_table<br/>string_storage"]
        ARRAYS["Literal Arrays<br/>SLP format"]
        BIGINT["BigInt Table<br/>(version >= 87)"]
        REGEXP["RegExp Table<br/>& Storage"]
        CJS["CJS Modules"]
        DEBUG["Debug Information<br/>Optional"]
        FOOTER["SHA-1 Footer<br/>(version >= 75)"]
    end
    
    MAGIC --> HEADER
    HEADER --> FUNCTBL
    FUNCTBL --> STRKIND
    STRKIND --> IDHASH
    IDHASH --> STRTBL
    STRTBL --> ARRAYS
    ARRAYS --> BIGINT
    BIGINT --> REGEXP
    REGEXP --> CJS
    CJS --> DEBUG
    DEBUG --> FOOTER
```

The `HBCReader` processes these sections sequentially. For details on the internal implementation of these parsing steps, see [Hermes Bytecode Format](#2.1).

Sources: [README.md:17-22](), [docs/opcodes_table.html:23-38]()

## Bytecode Versioning

One of the most critical aspects of Hermes bytecode is that **the format changes between versions**. The bytecode version number is stored in the file header and determines which fields exist in structures and how instructions are encoded [README.md:7-11]().

### Version Timeline

```mermaid
graph LR
    V51["v0.0.1<br/>HBC 51<br/>Pre-release"]
    V58["v0.0.2<br/>HBC 58<br/>Pre-release"]
    V59["v0.1.0<br/>HBC 59<br/>Public release<br/>July 2019"]
    V84["v0.8.1<br/>HBC 84<br/>Function sources"]
    V87["v0.11.0<br/>HBC 87<br/>BigInt support"]
    V95["v0.12.0<br/>HBC 95<br/>Latest"]
    
    V51 --> V58 --> V59 --> V84 --> V87 --> V95
```

### Version-Dependent Opcodes

The instruction set is highly volatile. For example, the `Add` instruction's opcode value shifts as the VM evolves:

| Instruction | Version 51-76 | Version 83-92 | Version 95-99 |
|-------------|---------------|---------------|---------------|
| `Add`       | `21`          | `22`          | `30`          |

For a comprehensive history of these changes, see [Bytecode Versions and Evolution](#2.2).

Sources: [README.md:7-11](), [docs/opcodes_table.html:40-75]()

## Instructions and Operands

Hermes bytecode consists of instructions that operate on registers (not a stack-based VM). Each instruction has an opcode and zero or more operands.

### Instruction Format

```mermaid
graph LR
    INSTR["Instruction"]
    OPCODE["Opcode<br/>1 byte<br/>e.g., 0x21 = Add"]
    OP1["Operand 1<br/>e.g., Reg8<br/>Destination"]
    OP2["Operand 2<br/>e.g., Reg8<br/>Source 1"]
    OP3["Operand 3<br/>e.g., Reg8<br/>Source 2"]
    
    INSTR --> OPCODE
    INSTR --> OP1
    INSTR --> OP2
    INSTR --> OP3
```

### Instruction Categories

```mermaid
graph TB
    INSTRUCTIONS["Hermes Instructions"]
    
    ARITHMETIC["Arithmetic<br/>Add, Sub, Mul, Div"]
    CONTROL["Control Flow<br/>Jmp, Ret, Throw"]
    FUNCTION["Function Operations<br/>Call, CreateClosure"]
    OBJECT["Object Operations<br/>GetById, PutById"]
    SPECIAL["Special<br/>LoadConstString, CreateRegExp"]
    
    INSTRUCTIONS --> ARITHMETIC
    INSTRUCTIONS --> CONTROL
    INSTRUCTIONS --> FUNCTION
    INSTRUCTIONS --> OBJECT
    INSTRUCTIONS --> SPECIAL
```

For a detailed breakdown of operand types (like `Reg8`, `UInt32`, `Addr8`) and the full instruction set, see [Instruction Set Overview](#2.3).

Sources: [docs/opcodes_table.html:40-88]()

## The Role of hermes-dec

`hermes-dec` provides three levels of analysis for HBC files [README.md:74-91]():

1.  **File inspection** (`hbc-file-parser`): Displays headers, counts, and metadata.
2.  **Disassembly** (`hbc-disassembler`): Converts bytecode to assembly-like text (`.hasm`).
3.  **Decompilation** (`hbc-decompiler`): Reconstructs JavaScript-like pseudo-code.

```mermaid
graph LR
    HBC["HBC File<br/>index.android.bundle"]
    
    INSPECT["hbc-file-parser"]
    META["Metadata Output"]
    
    DISASM["hbc-disassembler"]
    ASM[".hasm File"]
    
    DECOMPILE["hbc-decompiler"]
    PSEUDO[".js Pseudo-code"]
    
    HBC --> INSPECT
    INSPECT --> META
    
    HBC --> DISASM
    DISASM --> ASM
    
    HBC --> DECOMPILE
    DECOMPILE --> PSEUDO
```

Sources: [README.md:74-91]()

---

# Page: Hermes Bytecode Format

# Hermes Bytecode Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/debug_info_parser.py](src/hermes_dec/parsers/debug_info_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)

</details>



This page provides a detailed technical specification of the Hermes Bytecode (HBC) file format. It describes the binary structure, sections, and data organization used to store compiled JavaScript code for the Hermes VM.

For information about how different bytecode versions have evolved over time, see [Bytecode Versions and Evolution](#2.2). For details on how hermes-dec parses these structures, see [HBCReader and File Structure Parsing](#4.1).

## Overview

The HBC file format is a binary container that stores:
- Compiled bytecode instructions for JavaScript functions
- String literals and identifiers with efficient storage
- Function metadata (parameters, frame sizes, etc.)
- Array and object literal data
- Regular expression patterns
- Debug information (source locations, scope descriptors)

The format uses little-endian byte order throughout and employs padding/alignment to 4-byte boundaries between major sections (and 32-byte alignment after the header).

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:42-67](), [src/hermes_dec/parsers/hbc_file_parser.py:148-151]()

## File Structure Overview

```mermaid
graph TB
    subgraph FileLayout["HBC File Layout (Sequential)"]
        Magic["Magic Header<br/>8 bytes<br/>0x1f1903c103bc1fc6"]
        Version["Bytecode Version<br/>4 bytes<br/>uint32"]
        Header["BytecodeFileHeader<br/>Variable size<br/>Padded to 32 bytes"]
        
        FuncHeaders["Function Headers<br/>SmallFunctionHeader[]<br/>16 bytes each"]
        
        StringKinds["String Kind Entries<br/>Run-length encoded<br/>4 bytes each"]
        
        IdHashes["Identifier Hashes<br/>uint32[]<br/>4 bytes each"]
        
        SmallStrTbl["Small String Table<br/>SmallStringTableEntry[]<br/>4 bytes each"]
        
        OverflowStrTbl["Overflow String Table<br/>OffsetLengthPair[]<br/>8 bytes each"]
        
        StringStorage["String Storage Blob<br/>Raw string bytes<br/>UTF-8 or UTF-16"]
        
        Arrays["Array Buffer<br/>Serialized literal arrays"]
        
        ObjKeys["Object Key Buffer<br/>Serialized object keys"]
        
        ObjVals["Object Value Buffer<br/>Serialized object values"]
        
        BigIntTbl["BigInt Table<br/>OffsetLengthPair[]<br/>Version >= 87"]
        
        BigIntStorage["BigInt Storage<br/>Raw bigint bytes"]
        
        RegExpTbl["RegExp Table<br/>OffsetLengthPair[]<br/>8 bytes each"]
        
        RegExpStorage["RegExp Storage<br/>Regex bytecode"]
        
        CJSModules["CommonJS Modules<br/>Module mapping table"]
        
        FuncSources["Function Sources<br/>Source preservation<br/>Version >= 84"]
        
        DebugInfo["Debug Information<br/>Source locations<br/>Scope descriptors"]
        
        Footer["BytecodeFileFooter<br/>SHA-1 hash<br/>20 bytes<br/>Version >= 75"]
    end
    
    Magic --> Version
    Version --> Header
    Header --> FuncHeaders
    FuncHeaders --> StringKinds
    StringKinds --> IdHashes
    IdHashes --> SmallStrTbl
    SmallStrTbl --> OverflowStrTbl
    OverflowStrTbl --> StringStorage
    StringStorage --> Arrays
    Arrays --> ObjKeys
    ObjKeys --> ObjVals
    ObjVals --> BigIntTbl
    BigIntTbl --> BigIntStorage
    BigIntStorage --> RegExpTbl
    RegExpTbl --> RegExpStorage
    RegExpStorage --> CJSModules
    CJSModules --> FuncSources
    FuncSources --> DebugInfo
    DebugInfo --> Footer
```

**Diagram: Complete HBC File Layout**

The file is organized as a sequence of sections, each aligned to 4-byte boundaries. The `BytecodeFileHeader` contains offsets and counts that allow readers to navigate to each section.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:465-499](), [src/hermes_dec/parsers/hbc_file_parser.py:744-790]()

## Magic Number and Version

The file begins with two critical fields that identify it as a valid HBC file and specify its format version:

| Field | Offset | Size | Value | Description |
|-------|--------|------|-------|-------------|
| `magic` | 0x00 | 8 bytes | `0x1f1903c103bc1fc6` | File signature (Greek "Hermes" in UTF-16BE) |
| `version` | 0x08 | 4 bytes | uint32 | Bytecode format version number |

The magic number is the UTF-16 big-endian encoding of the Greek word "Ἑρμῆ" (Hermes). This unique signature allows tools to identify HBC files reliably.

The version field determines which structures and features are present in the file. Different versions may have different header layouts, instruction sets, and section formats.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:69-71](), [src/hermes_dec/parsers/hbc_file_parser.py:465-477]()

## BytecodeFileHeader Structure

After the magic and version, the `BytecodeFileHeader` provides metadata about all sections in the file. This structure is dynamically generated by the `get_header_reader` function based on the detected bytecode version.

```mermaid
graph LR
    subgraph HeaderFields["BytecodeFileHeader Fields (HBCReader.get_header_reader)"]
        BasicFields["Basic Fields<br/>magic (c_uint64)<br/>version (c_uint32)<br/>sourceHash (c_uint8*20)<br/>fileLength (c_uint32)"]
        
        FunctionFields["Function Metadata<br/>globalCodeIndex (c_uint32)<br/>functionCount (c_uint32)"]
        
        StringFields["String Tables<br/>stringKindCount (c_uint32)<br/>identifierCount (c_uint32)<br/>stringCount (c_uint32)<br/>overflowStringCount (c_uint32)<br/>stringStorageSize (c_uint32)"]
        
        BigIntFields["BigInt Data<br/>bigIntCount (c_uint32)<br/>bigIntStorageSize (c_uint32)<br/>Version >= 87"]
        
        RegExpFields["RegExp Data<br/>regExpCount (c_uint32)<br/>regExpStorageSize (c_uint32)"]
        
        ArrayFields["Array Data<br/>arrayBufferSize (c_uint32)<br/>objKeyBufferSize (c_uint32)<br/>objValueBufferSize (c_uint32)"]
        
        ModuleFields["Module Data<br/>segmentID (c_uint32)<br/>cjsModuleCount (c_uint32)<br/>functionSourceCount (c_uint32)"]
        
        DebugFields["Debug Data<br/>debugInfoOffset (c_uint32)"]
        
        OptionFlags["Option Flags<br/>staticBuiltins (1 bit)<br/>cjsModulesStaticallyResolved (1 bit)<br/>hasAsync (1 bit)"]
    end
    
    BasicFields --> FunctionFields
    FunctionFields --> StringFields
    StringFields --> BigIntFields
    BigIntFields --> RegExpFields
    RegExpFields --> ArrayFields
    ArrayFields --> ModuleFields
    ModuleFields --> DebugFields
    DebugFields --> OptionFlags
```

**Diagram: BytecodeFileHeader Field Organization**

### Key Header Fields

| Field | Type | Description |
|-------|------|-------------|
| `sourceHash` | `c_uint8 * 20` | SHA-1 hash of the original JavaScript source |
| `fileLength` | `c_uint32` | Total file length up to the footer |
| `globalCodeIndex` | `c_uint32` | Function ID of the global/entry code |
| `functionCount` | `c_uint32` | Number of functions in the file |
| `stringCount` | `c_uint32` | Total number of strings |
| `identifierCount` | `c_uint32` | Number of strings that are identifiers |
| `debugInfoOffset` | `c_uint32` | Byte offset to debug information section |

The header structure is version-dependent. Fields like `bigIntCount` and `bigIntStorageSize` only exist in version 87 and later. The `functionSourceCount` field was added in version 84.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:144-241]()

### Header Alignment

After all header fields, the file is padded to align the next section to a 32-byte boundary. This ensures optimal memory alignment when the file is mapped into memory.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:455-463](), [src/hermes_dec/parsers/hbc_file_parser.py:499]()

## Function Headers Section

Immediately following the header, the function headers section contains metadata for each function in the bytecode. Hermes uses a bit-packed `SmallFunctionHeader` by default to save space.

```mermaid
graph TB
    subgraph FunctionHeaderFormat["Function Header Structures"]
        SmallHeader["SmallFunctionHeader (HBCReader.get_small_function_header_reader)<br/>16 bytes packed"]
        
        Word1["Word 1 (32 bits)<br/>offset (25 bits)<br/>paramCount (7 bits)"]
        
        Word2["Word 2 (32 bits)<br/>bytecodeSizeInBytes (15 bits)<br/>functionName (17 bits)"]
        
        Word3["Word 3 (32 bits)<br/>infoOffset (25 bits)<br/>frameSize (7 bits)"]
        
        Word4["Word 4 (32 bits)<br/>environmentSize (8 bits)<br/>highestReadCacheIndex (8 bits)<br/>highestWriteCacheIndex (8 bits)<br/>flags (8 bits)"]
        
        Flags["Flags Byte<br/>prohibitInvoke (2 bits)<br/>strictMode (1 bit)<br/>hasExceptionHandler (1 bit)<br/>hasDebugInfo (1 bit)<br/>overflowed (1 bit)"]
        
        LargeHeader["LargeFunctionHeader (HBCReader.get_large_function_header_reader)<br/>28+ bytes<br/>Used when overflowed=1"]
        
        ExcHandlers["Exception Handlers<br/>HBCExceptionHandlerInfo<br/>If hasExceptionHandler=1"]
        
        DebugOffsets["Debug Offsets<br/>DebugOffsets<br/>If hasDebugInfo=1"]
    end
    
    SmallHeader --> Word1
    SmallHeader --> Word2
    SmallHeader --> Word3
    SmallHeader --> Word4
    Word4 --> Flags
    
    SmallHeader -.->|"overflowed=1"| LargeHeader
    SmallHeader -.->|"hasExceptionHandler=1"| ExcHandlers
    SmallHeader -.->|"hasDebugInfo=1"| DebugOffsets
```

**Diagram: Function Header Structure**

### SmallFunctionHeader Fields

| Field | Bits | Description |
|-------|------|-------------|
| `offset` | 25 | Byte offset to function's bytecode |
| `paramCount` | 7 | Number of parameters (including `this`) |
| `bytecodeSizeInBytes` | 15 | Size of function's bytecode in bytes |
| `functionName` | 17 | String table index for function name |
| `infoOffset` | 25 | Offset to exception/debug information |
| `frameSize` | 7 | Number of registers in stack frame |
| `environmentSize` | 8 | Number of closure environment slots |
| `highestReadCacheIndex` | 8 | Maximum property read cache index used |
| `highestWriteCacheIndex` | 8 | Maximum property write cache index used |
| `prohibitInvoke` | 2 | ProhibitInvoke enum (Call/Construct/None) |
| `strictMode` | 1 | Whether function uses strict mode |
| `hasExceptionHandler` | 1 | Whether function has exception handlers |
| `hasDebugInfo` | 1 | Whether function has debug information |
| `overflowed` | 1 | Whether large header is used |

When `overflowed=1`, the function uses a `LargeFunctionHeader` with full 32-bit fields instead of bit-packed fields.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:171-223](), [src/hermes_dec/parsers/hbc_file_parser.py:503-558]()

### Exception Handler Information

Functions with `hasExceptionHandler=1` have an exception handler table stored at their `infoOffset`. The `HBCExceptionHandlerInfo` structure is defined in `get_exception_handler_reader`.

```python
class HBCExceptionHandlerInfo(LittleEndianStructure):
    _fields_ = [
        ('start', c_uint32),
        ('end', c_uint32),
        ('target', c_uint32),
    ]
```

The table begins with a uint32 count, followed by that many `HBCExceptionHandlerInfo` structures.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:421-431](), [src/hermes_dec/parsers/hbc_file_parser.py:538-546]()

### Debug Offsets

Functions with `hasDebugInfo=1` have debug offsets stored at their `infoOffset`. The `DebugOffsets` structure is defined in `get_debug_offsets_reader`.

```python
class DebugOffsets(LittleEndianStructure):
    _fields_ = [
        ('source_locations', c_uint32),
        ('scope_desc_data', c_uint32), # lexical_data before v91
        # ('textified_callees', c_uint32), # Added in v91
    ]
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:433-453](), [src/hermes_dec/parsers/hbc_file_parser.py:550-556]()

## String Storage System

The HBC format uses a multi-tiered string storage system to efficiently store both identifiers and string literals.

```mermaid
graph LR
    subgraph StringSystem["String Storage Architecture"]
        StringKinds["StringKind Entries<br/>Run-length encoded<br/>0=String, 1=Identifier"]
        
        IdHashes["Identifier Hashes<br/>uint32[]<br/>One per identifier"]
        
        SmallTable["SmallStringTableEntry[]<br/>isUTF16 (1 bit)<br/>offset (23 bits)<br/>length (8 bits)"]
        
        OverflowTable["OverflowStringTable[]<br/>Used when length=0xFF<br/>offset (32 bits)<br/>length (32 bits)"]
        
        Storage["String Storage Blob<br/>Raw UTF-8 or UTF-16 bytes"]
    end
    
    StringKinds -.->|"describes"| SmallTable
    SmallTable -->|"length < 0xFF"| Storage
    SmallTable -->|"length = 0xFF"| OverflowTable
    OverflowTable --> Storage
    IdHashes -.->|"parallel to"| StringKinds
```

**Diagram: String Storage System**

### String Kind Entries

The `StringKind` section uses run-length encoding to classify each string as either a regular `String` (0) or an `Identifier` (1).

```python
class StringKindEntry(LittleEndianStructure):
    _fields_ = [
        ('count', c_uint32, 31),
        ('kind', c_uint32, 1),
    ]
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:271-294](), [src/hermes_dec/parsers/hbc_file_parser.py:560-576]()

### Small String Table

Each string has an entry in the `SmallStringTable`. The structure varies slightly by version (specifically the `offset` bit width).

```python
class SmallStringTableEntry(LittleEndianStructure):
    _fields_ = [
        ('isUTF16', c_uint32, 1),
        ('offset', c_uint32, 23), # 22 bits before v56
        ('length', c_uint32, 8),
    ]
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:296-340](), [src/hermes_dec/parsers/hbc_file_parser.py:587-594]()

### Overflow String Table

When a string's length exceeds 254 characters, `length=0xFF` in the small table entry, and the actual length is stored in the overflow table using `OffsetLengthPair`.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:342-354](), [src/hermes_dec/parsers/hbc_file_parser.py:596-603]()

## Serialized Literal Data

The HBC format includes buffers for pre-initialized data structures. These sections use a format called "SLP" (Serialized Literal Pool) and are unpacked using `unpack_slp_array`.

| Section | Description |
|---------|-------------|
| Array Buffer | Serialized array literals |
| Object Key Buffer | Object literal keys |
| Object Value Buffer | Object literal values |
| Literal Value Buffer | Unified literal buffer (Version >= 97) |

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:203-212](), [src/hermes_dec/parsers/hbc_file_parser.py:635-644](), [src/hermes_dec/parsers/serialized_literal_parser.py:1-12]()

## BigInt Table (Version 87+)

Starting with bytecode version 87, the format supports BigInt values.

```python
class BigIntTableEntry(LittleEndianStructure):
    _fields_ = [
        ('offset', c_uint32),
        ('length', c_uint32),
    ]
```

The BigInt storage section contains the raw bytes of each BigInt value in little-endian format.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:184-194](), [src/hermes_dec/parsers/hbc_file_parser.py:646-661]()

## Regular Expression Storage

Regular expressions are stored in two parts: a table of `OffsetLengthPair` entries and a storage blob containing the compiled regex bytecode. Regex decompilation is handled by `decompile_regex` in `regexp_bytecode_parser.py`.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:663-678](), [src/hermes_dec/parsers/regexp_bytecode_parser.py:35-38]()

## Debug Information Section

The debug information section is located at the offset specified by `debugInfoOffset` in the main header. It uses SLEB128 (varint) encoding for compactness.

```mermaid
graph TB
    subgraph DebugLayout["Debug Information Layout"]
        DebugHeader["DebugInfoHeader<br/>Variable size"]
        
        FilenameTable["Filename Table<br/>OffsetLengthPair[]"]
        
        FilenameStorage["Filename Storage<br/>Raw filename bytes"]
        
        FileRegions["File Regions<br/>DebugFileRegion[]"]
        
        SourcesData["Sources Data<br/>Variable-length encoded<br/>Line/column information"]
        
        ScopeDescData["Scope Descriptor Data<br/>Lexical scope information"]
        
        TextifiedData["Textified Data<br/>Variable names (v91+)"]
        
        StringTable["String Table<br/>Additional debug strings (v91+)"]
    end
    
    DebugHeader --> FilenameTable
    FilenameTable --> FilenameStorage
    FilenameStorage --> FileRegions
    FileRegions --> SourcesData
    SourcesData --> ScopeDescData
    ScopeDescData --> TextifiedData
    TextifiedData --> StringTable
```

**Diagram: Debug Information Structure**

### Source Location Data

The sources data section uses `read_varint` (SLEB128) to store source locations for each bytecode instruction.

```python
def print_debug_info(buf: BytesIO, version: int):
    function_index = read_varint(buf)
    current_line = read_varint(buf)
    current_column = read_varint(buf)
    # ... address_delta, line_delta, column_delta ...
```

Sources: [src/hermes_dec/parsers/debug_info_parser.py:7-106](), [src/hermes_dec/parsers/hbc_file_parser.py:706-739]()

## File Footer (Version 75+)

Files with bytecode version 75 and later include a footer with integrity verification.

```python
class BytecodeFileFooter(LittleEndianStructure):
    _fields_ = [
        ('sha1', c_uint8 * SHA1_NUM_BYTES),
    ]
```

The SHA-1 hash covers the entire file from the magic number through the last byte of debug information.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:486-489]()

## Alignment and Padding Rules

Throughout the file, sections are aligned to specific boundaries using the `align_over_padding` method.

```python
def align_over_padding(self, padding_amount = 4):
    current_pos = self.file_buffer.tell()
    if current_pos % padding_amount != 0:
        self.file_buffer.read(-current_pos % padding_amount)
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:455-463]()

---

# Page: Bytecode Versions and Evolution

# Bytecode Versions and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/opcodes_table.html](docs/opcodes_table.html)
- [src/hermes_dec/utils/git_tags.ps1](src/hermes_dec/utils/git_tags.ps1)
- [src/hermes_dec/utils/git_tags.sh](src/hermes_dec/utils/git_tags.sh)

</details>



## Purpose and Scope

This page explains the Hermes bytecode versioning system, how bytecode formats have evolved over time, and how `hermes-dec` manages compatibility across multiple versions. It covers the version numbering scheme, the mapping between bytecode versions and Hermes releases, and the runtime version selection mechanism.

For information about how specific bytecode instructions work, see [2.3. Instruction Set Overview](). For details on the version-specific parser modules themselves, see [6.2. Version-Specific Modules]().

## Version Numbering Scheme

Hermes bytecode uses an integer version number embedded in the file header to indicate format compatibility. The version number is a monotonically increasing unsigned 32-bit integer that increments when breaking changes are made to the bytecode format.

**HBC Version Detection and Dispatch Flow**
```mermaid
graph LR
    subgraph "HBC File Structure"
        MAGIC["Magic Number<br/>0x1f1903c103bc1fc6"]
        VERSION["Bytecode Version<br/>uint32"]
        HEADER["File Headers"]
    end
    
    subgraph "Version Detection [src/parsers/hbc_bytecode_parser.py]"
        HBCREADER["HBCReader"]
        GETPARSER["get_parser()"]
    end
    
    subgraph "Version Selection [src/parsers/hbc_bytecode_parser.py]"
        PARSERTBL["parser_module_tbl"]
        MODULE["hbc99.py<br/>hbc95.py<br/>etc."]
    end
    
    MAGIC --> VERSION
    VERSION --> HEADER
    
    VERSION --> HBCREADER
    HBCREADER --> GETPARSER
    GETPARSER --> PARSERTBL
    PARSERTBL --> MODULE
```
**Sources:** [src/parsers/hbc_bytecode_parser.py:83-133]()

The version number serves several purposes:

| Purpose | Description |
|---------|-------------|
| **Format Validation** | Ensures the parser understands the file structure. |
| **Feature Detection** | Indicates which instructions and features (like BigInt) are available. |
| **Compatibility Checking** | Allows tools to warn about unsupported or ancient formats. |
| **Parser Selection** | Determines which version-specific module (e.g., `hbc95.py`) to use. |

## Version History and Major Milestones

Hermes bytecode has evolved significantly since its initial release. The following timeline shows major version milestones based on the `git_tags.sh` mapping:

**Hermes Bytecode Version Timeline**
```mermaid
timeline
    title Hermes Bytecode Version Timeline
    section Early Releases
        Version 51 : v0.0.1 (Pre-public)
        Version 59 : v0.1.0 (First public, Jul 2019)
    section Major Format Changes
        Version 72 : Nov 2019 (Predefined string IDs removed)
        Version 76 : v0.7.0 (Aug 2020)
    section Modern Era
        Version 84 : v0.8.1 to v0.10.0 (Jul 2021)
        Version 87 : Jul 2022 (BigInt added)
        Version 95 : Mar 2023 (Current stable)
        Version 99 : Feb 2026 (Development)
```
**Sources:** [src/hermes_dec/utils/git_tags.sh:10-71]()

### Supported Versions

The `hermes-dec` tool maintains a mapping of Git tags and commit hashes to specific bytecode versions.

| Version | Hermes Tag/Commit | Notable Changes |
|---------|-------------------|-----------------|
| 51 | `v0.0.1` | Initial supported version [src/hermes_dec/utils/git_tags.sh:11]() |
| 72 | `d1637f2` | Removal of predefined strings [src/hermes_dec/utils/git_tags.sh:27]() |
| 84 | `v0.9.0` | Bumped down from 86 [src/hermes_dec/utils/git_tags.sh:51]() |
| 92 | `b544ff4` | Short-lived changes, later reverted [src/hermes_dec/utils/git_tags.sh:60]() |
| 95 | `f6b56d3` | Stable release Mar 2023 [src/hermes_dec/utils/git_tags.sh:64]() |
| 97 | `16b5ada` | Hermes static support [src/hermes_dec/utils/git_tags.sh:66]() |
| 99 | `913d31a` | Latest development version [src/hermes_dec/utils/git_tags.sh:70]() |

## Version-to-Release Mapping

The relationship between Git tags, commits, and bytecode versions is maintained in `git_tags.sh` (and `git_tags.ps1` for Windows). This serves as the authoritative source for version mapping.

**Mapping Logic Space**
```mermaid
graph TB
    subgraph "Version Mapping [src/hermes_dec/utils/git_tags.sh]"
        GITTAGS["GIT_TAGS array"]
        TAGTOVERSION["TAG_TO_VERSION associative array"]
    end
    
    subgraph "Parser Dispatch [src/parsers/hbc_bytecode_parser.py]"
        PMT["parser_module_tbl"]
    end
    
    GITTAGS -->|"References"| TAGTOVERSION
    TAGTOVERSION -->|"Maps to"| PMT
    PMT -->|"Loads"| HBC_MODS["hbc90.py, hbc95.py, etc."]
```
**Sources:** [src/hermes_dec/utils/git_tags.sh:10-105](), [src/hermes_dec/utils/git_tags.ps1:4-100]()

### Example Mappings
The `TAG_TO_VERSION` dictionary associates commit hashes with internal version identifiers:
- `[b544ff4]='hbc92'` [src/hermes_dec/utils/git_tags.sh:98]()
- `[f6b56d3]='hbc95'` [src/hermes_dec/utils/git_tags.sh:100]()
- `[913d31a]='hbc99'` [src/hermes_dec/utils/git_tags.sh:104]()

## Format Evolution and Breaking Changes

### Ancient Formats (Pre-Version 72)
Before version 72, Hermes used a system of predefined string identifiers. This was a significant breaking change in the file format. The `get_parser` function explicitly warns when encountering these versions:
> "This file uses an ancient Hermes bytecode format, which is not supported."
**Sources:** [src/parsers/hbc_bytecode_parser.py:119-121]()

### Opcode Shifts
Individual instruction opcodes frequently change between versions. The `docs/opcodes_table.html` tracks these shifts across versions 51 through 99.

| Instruction | v51 Opcode | v84 Opcode | v99 Opcode |
|-------------|------------|------------|------------|
| `Add` | 21 [docs/opcodes_table.html:41]() | 22 [docs/opcodes_table.html:57]() | 30 [docs/opcodes_table.html:71]() |
| `Add32` | N/A | 185 [docs/opcodes_table.html:76]() | N/A |
| `AddEmptyString` | 113 [docs/opcodes_table.html:89]() | 121 [docs/opcodes_table.html:137]() | 134 [docs/opcodes_table.html:171]() |

### Version 92-93-94 Anomaly
A notable case of bytecode evolution occurred in early 2023. Changes introduced in version 92 were reverted in version 93 (back to the state of version 91), and then reintroduced in version 94.
**Sources:** [src/hermes_dec/utils/git_tags.sh:60-63](), [src/parsers/hbc_bytecode_parser.py:110-116]()

## Parser Selection Mechanism

### The get_parser() Function
The `get_parser()` function in `hbc_bytecode_parser.py` dynamically selects the appropriate parser module based on the bytecode version.

**Parser Selection Logic**
```mermaid
graph TD
    START["get_parser(bytecode_version)"]
    
    CHECK72{"version < 72?"}
    CHECK96{"version > 96?"}
    
    WARN_OLD["Warning: Ancient format"]
    WARN_NEW["Warning: Development version"]
    
    LOOKUP["Iterate parser_module_tbl<br/>(reversed keys)"]
    FIND{"Find max version<br/>≤ input version"}
    
    SELECT["Select parser module"]
    RETURN["Return parser module"]
    
    START --> CHECK72
    CHECK72 -->|Yes| WARN_OLD
    CHECK72 -->|No| CHECK96
    CHECK96 -->|Yes| WARN_NEW
    CHECK96 -->|No| LOOKUP
    WARN_OLD --> LOOKUP
    WARN_NEW --> LOOKUP
    
    LOOKUP --> FIND
    FIND --> SELECT
    SELECT --> RETURN
```
**Sources:** [src/parsers/hbc_bytecode_parser.py:83-133]()

### Fallback Strategy
The selection algorithm uses a **fallback-to-nearest-lower-version** strategy. This ensures that if a specific version (e.g., 96) doesn't have its own parser module, it uses the most recent compatible one (e.g., 95).

```python
for min_version in reversed(sorted(parser_module_tbl)):
    if bytecode_version >= min_version:
        parser_module = parser_module_tbl[min_version]
        break
```
**Sources:** [src/parsers/hbc_bytecode_parser.py:128-131]()

### Parser Module Table
The `parser_module_tbl` defines the boundaries for these version groups:
- **90, 93**: Use `hbc90` [src/parsers/hbc_bytecode_parser.py:113-115]()
- **92, 94**: Use `hbc92` [src/parsers/hbc_bytecode_parser.py:112-116]()
- **95**: Use `hbc95` [src/parsers/hbc_bytecode_parser.py:117]()

---
**Sources:**
- `docs/opcodes_table.html`
- `src/hermes_dec/utils/git_tags.sh`
- `src/hermes_dec/utils/git_tags.ps1`
- `src/parsers/hbc_bytecode_parser.py`

---

# Page: Instruction Set Overview

# Instruction Set Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/opcodes_table.html](docs/opcodes_table.html)
- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc84.py](src/hermes_dec/parsers/hbc_opcodes/hbc84.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc99.py](src/hermes_dec/parsers/hbc_opcodes/hbc99.py)

</details>



This page provides an overview of the Hermes virtual machine instruction set, including operand types, instruction categories, and how instructions are represented in `hermes-dec`. For information about how bytecode files are structured, see [Hermes Bytecode Format](#2.1). For details on how instructions are parsed from bytecode, see [Bytecode Instruction Parsing](#4.2). For the complete cross-version opcode reference table, see the [opcodes_table.html documentation](https://p1sec.github.io/hermes-dec/opcodes_table.html).

## Operand Types

Hermes bytecode instructions use a fixed set of operand types that define the size and interpretation of instruction parameters. Each operand type maps to a native C type and has a specific byte width.

### Operand Type Definitions

| Operand Type | Native Type | Size (bytes) | Purpose |
|--------------|-------------|--------------|---------|
| `Reg8` | `uint8_t` | 1 | Register index (0-255) |
| `Reg32` | `uint32_t` | 4 | Extended register index |
| `UInt8` | `uint8_t` | 1 | Unsigned 8-bit integer |
| `UInt16` | `uint16_t` | 2 | Unsigned 16-bit integer |
| `UInt32` | `uint32_t` | 4 | Unsigned 32-bit integer |
| `Addr8` | `int8_t` | 1 | Signed 8-bit relative address offset |
| `Addr32` | `int32_t` | 4 | Signed 32-bit relative address offset |
| `Imm32` | `int32_t` | 4 | Immediate 32-bit signed integer value |
| `Double` | `double` | 8 | IEEE 754 double-precision floating point |

These operand types are instantiated as Python `OperandType` objects in the version-specific modules, such as `hbc84.py` [src/hermes_dec/parsers/hbc_opcodes/hbc84.py:17-25]() or `hbc99.py` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:17-25]().

```mermaid
graph TB
    subgraph "Operand Type System"
        DEFFILE["BytecodeList.def<br/>(Hermes Source)"]
        PARSER["hermes_bytecode_structs_parser.py"]
        PYMODULE["hbc*.py module"]
        
        OPTYPE["OperandType class<br/>def_classes.py"]
        
        REG8["Reg8<br/>OperandType('Reg8', 'uint8_t')"]
        REG32["Reg32<br/>OperandType('Reg32', 'uint32_t')"]
        UINT8["UInt8<br/>OperandType('UInt8', 'uint8_t')"]
        UINT16["UInt16<br/>OperandType('UInt16', 'uint16_t')"]
        UINT32["UInt32<br/>OperandType('UInt32', 'uint32_t')"]
        ADDR8["Addr8<br/>OperandType('Addr8', 'int8_t')"]
        ADDR32["Addr32<br/>OperandType('Addr32', 'int32_t')"]
        IMM32["Imm32<br/>OperandType('Imm32', 'int32_t')"]
        DOUBLE["Double<br/>OperandType('Double', 'double')"]
    end
    
    DEFFILE --> PARSER
    PARSER --> PYMODULE
    PYMODULE --> OPTYPE
    OPTYPE --> REG8 & REG32 & UINT8 & UINT16 & UINT32 & ADDR8 & ADDR32 & IMM32 & DOUBLE
```

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc84.py:17-25](), [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:17-25]()

## Operand Meanings

Beyond their basic type, some operands have special semantic meanings that indicate they reference specific tables within the bytecode file. The `OperandMeaning` enumeration defines these semantic interpretations [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:41-44]().

| Operand Meaning | Description | Example Instructions |
|-----------------|-------------|---------------------|
| `string_id` | Index into the string table | `GetById`, `PutById`, `DeclareGlobalVar` |
| `function_id` | Index into the function table | `CreateClosure`, `CreateGenerator` |
| `bigint_id` | Index into the bigint table | `LoadConstBigInt` |

In the generated Python modules, these meanings are assigned to specific instruction operands. For example, in `hbc84.py`, the `DeclareGlobalVar` instruction's first operand is marked as a `string_id` [src/hermes_dec/parsers/hbc_opcodes/hbc84.py:150-152]().

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:41-44](), [src/hermes_dec/parsers/hbc_opcodes/hbc84.py:150-152]()

## Instruction Format

Each instruction consists of:
1. **Opcode byte** - identifies the instruction.
2. **Operands** - parameters following the opcode, defined by the instruction's signature.

The `ParsedInstruction` class in `hbc_bytecode_parser.py` represents a decoded instruction instance, holding the `Instruction` definition and the extracted argument values [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:47-58]().

```mermaid
graph LR
    subgraph "Instruction in Bytecode"
        OPCODE["Opcode<br/>1 byte"]
        OP1["Operand 1"]
        OP2["Operand 2"]
        OPN["..."]
    end
    
    subgraph "ParsedInstruction Object"
        INST_REF["inst: Instruction"]
        ARG1["arg1: object"]
        ARG2["arg2: object"]
        NEXT_POS["next_pos: int"]
    end
    
    OPCODE --> INST_REF
    OP1 --> ARG1
    OP2 --> ARG2
```

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:47-58]()

## Instruction Categories

The Hermes instruction set can be organized into functional categories. The following examples use opcodes from version 84 [src/hermes_dec/parsers/hbc_opcodes/hbc84.py]() and version 99 [src/hermes_dec/parsers/hbc_opcodes/hbc99.py]().

### Arithmetic and Logical Operations

Binary operations on values.

| Instruction | Operands (v99) | Description |
|-------------|----------|-------------|
| `Add` | Reg8, Reg8, Reg8 | JS addition/concatenation [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:106]() |
| `Sub` | Reg8, Reg8, Reg8 | JS subtraction [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:122]() |
| `Mul` | Reg8, Reg8, Reg8 | JS multiplication [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:112]() |
| `BitAnd` | Reg8, Reg8, Reg8 | Bitwise AND [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:132]() |

### Comparison Operations

| Instruction | Operands (v99) | Description |
|-------------|----------|-------------|
| `Eq` | Reg8, Reg8, Reg8 | Equality: `Arg1 = Arg2 == Arg3` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:90]() |
| `StrictEq` | Reg8, Reg8, Reg8 | Strict equality: `Arg1 = Arg2 === Arg3` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:92]() |
| `Less` | Reg8, Reg8, Reg8 | Less than: `Arg1 = Arg2 < Arg3` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:98]() |

### Object and Property Operations

Hermes uses specialized instructions for object creation and property access.

- **Object Creation**: `NewObject` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:48](), `NewObjectWithBuffer` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:29]().
- **Property Access**: `GetById` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:216](), `PutById` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:245]().

```mermaid
graph TB
    subgraph "Object/Array Operations"
        NEWOBJ["NewObject<br/>NewObjectWithBuffer"]
        NEWARR["NewArray<br/>NewArrayWithBuffer"]
        GETID["GetById<br/>GetByIdLong"]
        PUTID["PutById<br/>PutByIdLong"]
    end
```

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:29-245]()

### Control Flow Instructions

Control flow is managed via jumps and returns. Jumps typically have an `Addr8` (short) and `Addr32` (long) variant.

- **Unconditional**: `Jmp` / `JmpLong`.
- **Conditional**: `JmpTrue` / `JmpTrueLong`, `JmpFalse` / `JmpFalseLong`.
- **Return**: `Ret` [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:456]().

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:456]()

## Version-Specific Differences

The instruction set evolves across bytecode versions. This includes renumbering opcodes or adding new instructions like `Add32` (32-bit integer addition) [docs/opcodes_table.html:76-87]().

The `get_parser` function in `hbc_bytecode_parser.py` selects the correct version-specific module (e.g., `hbc51` through `hbc99`) to ensure the correct instruction definitions are used for a given HBC file [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:170-207]().

```mermaid
graph TB
    subgraph "Version Dispatch"
        BC_VER["Bytecode Version"]
        GET_P["get_parser()"]
        MOD_TBL["parser_module_tbl"]
        HBC99["hbc99.py"]
        HBC84["hbc84.py"]
    end
    
    BC_VER --> GET_P
    GET_P --> MOD_TBL
    MOD_TBL --> HBC99
    MOD_TBL --> HBC84
```

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc_bytecode_parser.py:170-207](), [docs/opcodes_table.html:76-87]()

## Reference Documentation

For complete instruction documentation with operand details and cross-version comparison, consult:
- **HTML Table**: [docs/opcodes_table.html](docs/opcodes_table.html) - comprehensive cross-version opcode reference [docs/opcodes_table.html:1-39]().
- **Python Modules**: `src/hermes_dec/parsers/hbc_opcodes/hbc*.py` - Machine-generated instruction definitions for each supported version.

---

# Page: Command-Line Tools

# Command-Line Tools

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



This page provides an overview of the three primary command-line utilities provided by `hermes-dec` for analyzing Hermes bytecode files. These tools offer progressive levels of inspection, from basic header parsing to full decompilation. For detailed documentation of each tool's options and capabilities, see the individual tool pages ([hbc-file-parser](#3.1), [hbc-disassembler](#3.2), [hbc-decompiler](#3.3)).

For information about the underlying parsing system that powers these tools, see [Parsing System Architecture](#4). For details on the decompilation pipeline specifically, see [Decompilation Pipeline](#5).

## Tool Comparison

The three command-line tools serve different analysis purposes and produce different outputs:

| Tool | Purpose | Output Format | Primary Use Case | Complexity |
|------|---------|---------------|------------------|------------|
| `hbc-file-parser` | Inspect file structure and metadata | Human-readable text | Quick file identification and header inspection | Low |
| `hbc-disassembler` | Convert bytecode to assembly | `.hasm` file (assembly listing) | Understanding low-level bytecode operations | Medium |
| `hbc-decompiler` | Reconstruct pseudo-code | `.js` or `.hdec` file | Recovering high-level program logic | High |

**Sources:** [README.md:76-90](), [pyproject.toml:41-43]()

## Command-Line Entry Points

The following diagram maps the command-line scripts to their internal entry points and core logic classes.

```mermaid
graph TB
    subgraph "CLI Scripts"
        FP_S["hbc-file-parser"]
        DIS_S["hbc-disassembler"]
        DEC_S["hbc-decompiler"]
    end
    
    subgraph "Main Entry Points"
        FP_M["hermes_dec.parsers.hbc_file_parser:main"]
        DIS_M["hermes_dec.disassembly.hbc_disassembler:main"]
        DEC_M["hermes_dec.decompilation.hbc_decompiler:main"]
    end
    
    subgraph "Core Logic Entities"
        HBCREADER["class HBCReader<br/>(hbc_file_parser.py)"]
        DIS_FUNC["disassemble_function()<br/>(hbc_disassembler.py)"]
        DEC_STATE["class HermesDecompiler<br/>(defs.py)"]
    end
    
    FP_S --> FP_M
    DIS_S --> DIS_M
    DEC_S --> DEC_M
    
    FP_M --> HBCREADER
    DIS_M --> HBCREADER
    DIS_M --> DIS_FUNC
    DEC_M --> HBCREADER
    DEC_M --> DEC_STATE
```

**Sources:** [pyproject.toml:41-43](), [hbc-file-parser:99-100](), [hbc-disassembler:23-25](), [hbc-decompiler:126-126]()

## Tool Workflow and Data Flow

The workflow typically begins with an extracted Hermes bundle from an APK.

```mermaid
graph LR
    subgraph "Input Source"
        HBC["HBC File<br/>(index.android.bundle)"]
    end
    
    subgraph "hbc-file-parser"
        FP_READ["HBCReader.read_whole_file()"]
        FP_OUT["pretty_print_structure()"]
    end
    
    subgraph "hbc-disassembler"
        DIS_PARSE["parse_hbc_bytecode()"]
        DIS_OUT["repr(ParsedInstruction)"]
    end
    
    subgraph "hbc-decompiler"
        DEC_PASSES["Pass 1-4 Transformations"]
        DEC_OUT["DecompiledFunctionBody.output_code()"]
    end
    
    HBC --> FP_READ
    FP_READ --> FP_OUT
    
    HBC --> DIS_PARSE
    DIS_PARSE --> DIS_OUT
    
    HBC --> DEC_PASSES
    DEC_PASSES --> DEC_OUT
```

**Sources:** [hbc-file-parser:39-40](), [hbc-disassembler:72-73](), [hbc-decompiler:65-78]()

## Basic Usage Examples

### File Parser

The file parser provides quick inspection of HBC file structure without full disassembly. It is the primary tool for verifying if a file is a valid Hermes bundle and checking its version.

```bash
hbc-file-parser assets/index.android.bundle
```

This command outputs header information directly to stdout, including:
- Magic number verification (`0x1F1903C103BC1FC6`) [hbc-file-parser:69-71]()
- Bytecode version [hbc-file-parser:154-154]()
- Function, string, and RegExp counts [hbc-file-parser:164-197]()
- Debug information offsets [hbc-file-parser:135-142]()

**Sources:** [README.md:76-78](), [hbc-file-parser:152-222]()

### Disassembler

The disassembler converts bytecode instructions into a human-readable assembly format, listing every instruction within every function defined in the bundle.

```bash
# Output to file
hbc-disassembler assets/index.android.bundle /tmp/output.hasm

# Output to stdout (omit second parameter)
hbc-disassembler assets/index.android.bundle
```

The output contains:
- Function headers with metadata (params, frame size, offset) [hbc-disassembler:48-67]()
- Sequential instruction listings using `parse_hbc_bytecode` [hbc-disassembler:72-73]()
- Exception handler target addresses [hbc-disassembler:29-36]()

**Sources:** [README.md:82-84](), [hbc-disassembler:125-149]()

### Decompiler

The decompiler performs multi-pass analysis to reconstruct pseudo-code. It is the most advanced tool in the suite, attempting to recover high-level logic.

```bash
hbc-decompiler assets/index.android.bundle /tmp/output.js
```

The decompiler runs through several passes defined in `hbc-decompiler.py`:
1. `pass1_set_metadata`: Control flow and block identification. [hbc-decompiler:66-66]()
2. `pass2_transform_code`: Conversion to `TokenString`. [hbc-decompiler:69-69]()
3. `pass3_parse_forin_loops`: Structural loop recovery. [hbc-decompiler:72-72]()
4. `pass4_name_closure_vars`: Variable naming and scoping. [hbc-decompiler:75-75]()

**Sources:** [README.md:88-90](), [hbc-decompiler:64-79]()

## Progressive Analysis Workflow

These tools support a progressive workflow where each level provides deeper insight:

```mermaid
graph TB
    START["Obtain HBC file from APK"]
    
    STEP1["Step 1: Verify file type<br/>'file' command or hbc-file-parser"]
    CHECK1{Valid HBC?}
    
    STEP2["Step 2: Inspect headers<br/>hbc-file-parser"]
    REVIEW1["Review metadata:<br/>Version, FunctionCount"]
    
    STEP3["Step 3: Disassemble<br/>hbc-disassembler"]
    REVIEW2["Review .hasm:<br/>Opcodes, Operands"]
    
    STEP4["Step 4: Decompile<br/>hbc-decompiler"]
    REVIEW3["Review .js:<br/>Logic, Control Flow"]
    
    START --> STEP1
    STEP1 --> CHECK1
    CHECK1 -->|Yes| STEP2
    CHECK1 -->|No| START
    STEP2 --> REVIEW1
    REVIEW1 --> STEP3
    STEP3 --> REVIEW2
    REVIEW2 --> STEP4
    STEP4 --> REVIEW3
```

**Sources:** [README.md:59-90]()

## Version Compatibility

All tools rely on `HBCReader` to detect the bytecode version from the file header [hbc-file-parser:154-154](). The system then uses `get_parser()` to select the appropriate version-specific module (e.g., `hbc84.py`) [hbc-file-parser:32-32]().

Supported bytecode versions mentioned in the codebase include:
- Version 59 (Hermes v0.1.0) [README.md:7-7]()
- Version 84 (Common in React Native 0.70+) [README.md:21-21]()
- Version 99 (Latest supported) [hbc-file-parser:73-73]()

**Sources:** [README.md:7-22](), [hbc-file-parser:73-73]()

## Documentation Resources

| Resource | Purpose | Location |
|----------|---------|----------|
| `opcodes_table.html` | Instruction reference with cross-version comparison | [README.md:94-94]() |
| Individual tool pages | Detailed command-line options and examples | Sections [hbc-file-parser](#3.1), [hbc-disassembler](#3.2), [hbc-decompiler](#3.3) |
| `pyproject.toml` | Script entry point definitions | [pyproject.toml:40-47]() |

**Sources:** [README.md:94-97](), [pyproject.toml:40-47]()

---

# Page: hbc-file-parser

# hbc-file-parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbc-decompiler](hbc-decompiler)
- [hbc-disassembler](hbc-disassembler)
- [hbc-file-parser](hbc-file-parser)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)
- [tests/version-84/sample.hermes_dec_header](tests/version-84/sample.hermes_dec_header)
- [tests/version-94/sample.hermes_dec_header](tests/version-94/sample.hermes_dec_header)
- [tests/version-99-202602/sample.hermes_dec_header](tests/version-99-202602/sample.hermes_dec_header)

</details>



## Purpose and Scope

The `hbc-file-parser` is a command-line tool that inspects Hermes bytecode files and displays their structural metadata. It provides a human-readable view of file headers, string tables, function metadata, and debug information without disassembling the actual bytecode instructions. This tool is useful for quickly understanding the contents and organization of an HBC file.

For disassembling bytecode instructions into assembly format, see [hbc-disassembler](3.2). For decompiling to pseudo-JavaScript, see [hbc-decompiler](3.3). For understanding the underlying file format, see [Hermes Bytecode Format](2.1).

## Command-Line Interface

The tool accepts a single required argument specifying the input HBC file:

```bash
hbc-file-parser <input_file>
```

**Arguments:**
- `input_file` (required): Path to the Hermes bytecode file to inspect.

**Example:**
```bash
hbc-file-parser tests/sample.android.bundle
```

The tool writes output to standard output and can be redirected to a file if needed:

```bash
hbc-file-parser tests/sample.android.bundle > output.hermes_dec_header
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:906-921](), [hbc-file-parser:906-921]()

## Tool Architecture

```mermaid
graph TB
    subgraph "Input"
        HBC["HBC Bytecode File"]
    end
    
    subgraph "hbc-file-parser Entry Point"
        MAIN["main()"]
        ARGPARSE["ArgumentParser"]
        FILE["open(input_file, 'rb')"]
    end
    
    subgraph "HBCReader Processing"
        READER["HBCReader()"]
        READ_WHOLE["read_whole_file()"]
        
        HEADER["read_header_from_buffer()"]
        FUNCS["read_functions()"]
        STRINGS["read_string_kinds()<br/>read_small_string_table()<br/>read_string_storage()"]
        BIGINTS["read_bigints()"]
        REGEXP["read_regexp()"]
        DEBUG["read_debug_info()"]
    end
    
    subgraph "Output Formatting"
        PRETTY["pretty_print_structure()"]
        CUSTOM["Custom print loops"]
        REGEX_DEC["decompile_regex()"]
        DEBUG_PRINT["print_debug_info()"]
    end
    
    subgraph "Output"
        STDOUT["Standard Output<br/>.hermes_dec_header"]
    end
    
    HBC --> MAIN
    MAIN --> ARGPARSE
    ARGPARSE --> FILE
    FILE --> READER
    READER --> READ_WHOLE
    
    READ_WHOLE --> HEADER
    READ_WHOLE --> FUNCS
    READ_WHOLE --> STRINGS
    READ_WHOLE --> BIGINTS
    READ_WHOLE --> REGEXP
    READ_WHOLE --> DEBUG
    
    HEADER --> PRETTY
    FUNCS --> CUSTOM
    STRINGS --> CUSTOM
    BIGINTS --> CUSTOM
    REGEXP --> REGEX_DEC
    DEBUG --> DEBUG_PRINT
    
    PRETTY --> STDOUT
    CUSTOM --> STDOUT
    REGEX_DEC --> STDOUT
    DEBUG_PRINT --> STDOUT
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:792-925](), [hbc-file-parser:792-925]()

## Output Format

The tool produces output organized into several distinct sections. Below is a detailed breakdown of each section with examples from the sample output.

### Section 1: Bytecode File Header

The header section displays fields from the `BytecodeFileHeader` structure, formatted as a table using `pretty_print_structure` [src/hermes_dec/parsers/pretty_print.py:1-50]().

```
+-------------------------------------------------------------------------+
| Magic                        | 0x1f1903c103bc1fc6                       |
+-------------------------------------------------------------------------+
| Version                      | 94                                       |
+-------------------------------------------------------------------------+
| SourceHash                   | a692192bdc8ee6f7b2b9918faf18a64db39587c8 |
+-------------------------------------------------------------------------+
| FileLength                   | 2256                                     |
+-------------------------------------------------------------------------+
| GlobalCodeIndex              | 0                                        |
+-------------------------------------------------------------------------+
| FunctionCount                | 8                                        |
+-------------------------------------------------------------------------+
```

**Key Fields:**

| Field | Description |
|-------|-------------|
| `Magic` | Magic number identifying HBC files (`0x1f1903c103bc1fc6`) [src/hermes_dec/parsers/hbc_file_parser.py:69-71]() |
| `Version` | Bytecode version number (determines format compatibility) |
| `SourceHash` | SHA-1 hash of the original JavaScript source |
| `FileLength` | Total file size in bytes |
| `GlobalCodeIndex` | Function index of the global code entry point |
| `FunctionCount` | Number of functions in the file |
| `StringCount` | Number of strings in the string table |
| `RegExpCount` | Number of regular expressions |
| `BigIntCount` | Number of BigInt values (version ≥87 only) [src/hermes_dec/parsers/hbc_file_parser.py:184-194]() |
| `DebugInfoOffset` | Offset to debug information section |
| `HasAsync` | Whether file contains async functions |

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:806](), [tests/version-94/sample.hermes_dec_header:1-52]()

### Section 2: String Table

The string table lists all strings in the file, annotated with their `StringKind` (String or Identifier):

```
=> StringKind.String: '' 
=> StringKind.String: 'AAAAAAAA' 
=> StringKind.String: 'Bon-jour : ' 
=> StringKind.Identifier: 'testx' 
=> StringKind.Identifier: 'alert' 
=> StringKind.Identifier: 'console' 
```

**String Kinds:**
- `StringKind.String`: Regular string literals [src/hermes_dec/parsers/hbc_file_parser.py:94]()
- `StringKind.Identifier`: Property names and identifiers [src/hermes_dec/parsers/hbc_file_parser.py:95]()
- `StringKind.Predefined`: Legacy kind, merged with Identifier in newer versions [src/hermes_dec/parsers/hbc_file_parser.py:96]()

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:836-838](), [tests/version-94/sample.hermes_dec_header:54-87]()

### Section 3: Function Headers

Function metadata is displayed with offset, size, parameter count, and function name:

```
=> [Function #0 global of 235 bytes]: 1 params @ offset 0x00000320
=> [Function #1 testx of 30 bytes]: 2 params @ offset 0x0000040b
=> [Function #2 ?anon_0_testx of 9 bytes]: 2 params @ offset 0x00000429
=> [Function #6 ze of 54 bytes]: 1 params @ offset 0x0000056a
```

Each line shows:
- Function index number
- Function name (from string table)
- Bytecode size in bytes
- Parameter count
- Bytecode offset in the file

Anonymous functions generated by the compiler are prefixed with `?anon_`.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:840-851](), [tests/version-94/sample.hermes_dec_header:88-95]()

### Section 4: BigInt Values

BigInt literals are displayed with their numeric values:

```
=> BigInts:
=> BigInt: 12345678901234567890
```

This section is only present for bytecode version ≥87 (Hermes 0.12.0+) [src/hermes_dec/parsers/hbc_file_parser.py:184-194]().

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:875-877](), [tests/version-94/sample.hermes_dec_header:97-98]()

### Section 5: Regular Expressions

Regular expressions are shown with both their raw bytecode and decompiled pattern using `decompile_regex` [src/hermes_dec/parsers/regexp_bytecode_parser.py:1-40]():

```
=> Regexp #0: 0000010007040b16444b4f4f4444204a504f4420443039440a5c20204020050b...
  => Decompiled:  /DKOODD JPOD D09D\n\\  @ .\r\n\t@ \x00 D+D  /igm
```

The decompilation reconstructs the original regex pattern with flags.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:880-884](), [tests/version-94/sample.hermes_dec_header:99-100]()

### Section 6: Function Sources

For bytecode version ≥84, this section maps function IDs to their original source string IDs:

```
=> Function source #0: functionId 3 = string @ 00000000
=> Function source #1: functionId 5 = string @ 00000000
```

This enables source-level debugging by preserving mappings to original function source code.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:898-903](), [tests/version-94/sample.hermes_dec_header:102-103]()

### Section 7: Debug Information

The debug section displays detailed debugging metadata including filenames, line mappings, and scope information via `print_debug_info` [src/hermes_dec/parsers/debug_info_parser.py:33-84]():

```
=> Debug data:

+------------------------------+
| Filename count         | 1   |
+------------------------------+
| Filename storage size  | 9   |
+------------------------------+
| File region count      | 1   |
+------------------------------+

+------------+
| Offset | 0 |
+------------+
| Length | 9 |
+------------+
b'sample.js'

Function index: 0
Start line: 7
Start column: 1
  Address 24: Line 7 - Column 1 - Statement 0 - Scope address 0 - Env register 2
  Address 35: Line 7 - Column 1 - Statement 0 - Scope address 0 - Env register 2
```

This information enables mapping bytecode addresses back to source locations.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:905-921](), [tests/version-94/sample.hermes_dec_header:105-243]()

## Output Structure Mapping

```mermaid
graph LR
    subgraph "HBC File Sections"
        H["BytecodeFileHeader"]
        SK["StringKindEntry[]"]
        ST["SmallStringTableEntry[]"]
        SS["String Storage Blob"]
        FH["SmallFunctionHeader[]"]
        BI["BigIntTableEntry[]"]
        RE["RegExpTableEntry[]"]
        DI["Debug Info Section"]
    end
    
    subgraph "HBCReader Attributes"
        HOBJ["header"]
        SKOBJ["string_kinds"]
        STOBJ["strings"]
        FHOBJ["function_headers"]
        BIOBJ["bigint_values"]
        REOBJ["regexp_table<br/>regexp_storage"]
        DIOBJ["debug_info_header<br/>sources_data_storage"]
    end
    
    subgraph "Output Sections"
        O1["Section 1:<br/>Header Table"]
        O2["Section 2:<br/>String Listings"]
        O3["Section 3:<br/>Function Metadata"]
        O4["Section 4:<br/>BigInt Values"]
        O5["Section 5:<br/>RegExp Decompilation"]
        O6["Section 7:<br/>Debug Info"]
    end
    
    H --> HOBJ
    SK --> SKOBJ
    ST --> STOBJ
    FH --> FHOBJ
    BI --> BIOBJ
    RE --> REOBJ
    DI --> DIOBJ
    
    HOBJ --> O1
    SKOBJ --> O2
    STOBJ --> O2
    FHOBJ --> O3
    BIOBJ --> O4
    REOBJ --> O5
    DIOBJ --> O6
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:104-142](), [src/hermes_dec/parsers/hbc_file_parser.py:792-925]()

## Data Flow

```mermaid
graph TB
    subgraph "File Reading Phase"
        F["Input File"]
        BUF["BufferedReader"]
        
        MAGIC["Check Magic<br/>0x1f1903c103bc1fc6"]
        VER["Read Version"]
        PARSER["get_parser(version)"]
    end
    
    subgraph "Sequential Parsing Phase"
        RH["read_header_from_buffer()"]
        RF["read_functions()"]
        RSK["read_string_kinds()"]
        RIH["read_identifier_hashes()"]
        RSST["read_small_string_table()"]
        ROST["read_overflow_string_table()"]
        RSS["read_string_storage()"]
        RA["read_arrays()"]
        RBI["read_bigints()"]
        RRE["read_regexp()"]
        RDI["read_debug_info()"]
    end
    
    subgraph "Output Generation Phase"
        PH["Print Header"]
        PS["Print Strings"]
        PF["Print Functions"]
        PBI["Print BigInts"]
        PRE["Print RegExps<br/>+ decompile_regex()"]
        PDI["Print Debug Info<br/>+ print_debug_info()"]
    end
    
    F --> BUF
    BUF --> MAGIC
    MAGIC --> VER
    VER --> PARSER
    PARSER --> RH
    
    RH --> RF
    RF --> RSK
    RSK --> RIH
    RIH --> RSST
    RSST --> ROST
    ROST --> RSS
    RSS --> RA
    RA --> RBI
    RBI --> RRE
    RRE --> RDI
    
    RH --> PH
    RSS --> PS
    RSK --> PS
    RF --> PF
    RBI --> PBI
    RRE --> PRE
    RDI --> PDI
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:744-790]()

## When to Use This Tool

The `hbc-file-parser` is appropriate for:
1. **Quick File Inspection**: Verify HBC validity and version.
2. **String Table Analysis**: Extract all constants and identifiers.
3. **Function Inventory**: List all functions without disassembling.
4. **Size Analysis**: Analyze space distribution across sections.
5. **Regex Extraction**: Extract and decompile regular expressions.
6. **Debug Info Verification**: Examine source mappings.

## Version Compatibility

The tool adapts to bytecode versions through `get_parser()` [src/hermes_dec/parsers/hbc_bytecode_parser.py:32](). The version is read from the file header at offset 8:

```python
version = int.from_bytes(self.file_buffer.read(4), 'little')
self.parser_module = get_parser(version)
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:476-477]()

## Implementation Details

### Core Classes and Functions

**`HBCReader` class** [src/hermes_dec/parsers/hbc_file_parser.py:99-790]()

The main parsing class. It uses dynamically-generated `ctypes.LittleEndianStructure` classes to handle version differences in headers [src/hermes_dec/parsers/hbc_file_parser.py:144-148]().

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `get_header_reader()` | Generates version-specific header structure [src/hermes_dec/parsers/hbc_file_parser.py:144]() |
| `get_small_func_header_reader()` | Generates function header structure [src/hermes_dec/parsers/hbc_file_parser.py:236]() |
| `read_whole_file()` | Orchestrates complete file parsing [src/hermes_dec/parsers/hbc_file_parser.py:469]() |

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:99-790]()

---

# Page: hbc-disassembler

# hbc-disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbc-decompiler](hbc-decompiler)
- [hbc-disassembler](hbc-disassembler)
- [hbc-file-parser](hbc-file-parser)
- [src/hermes_dec/disassembly/hbc_disassembler.py](src/hermes_dec/disassembly/hbc_disassembler.py)
- [src/hermes_dec/utils/regen_hbc_opcodes.ps1](src/hermes_dec/utils/regen_hbc_opcodes.ps1)
- [tests/version-94/sample.hermes_dec_hasm](tests/version-94/sample.hermes_dec_hasm)
- [tests/version-99-202602/sample.hermes_dec_hasm](tests/version-99-202602/sample.hermes_dec_hasm)

</details>



The `hbc-disassembler` tool converts Hermes bytecode (HBC) files into human-readable assembly-like text format (.hasm files). It provides a lower-level view of the bytecode than the decompiler, showing individual instructions with their operands and inline comments that resolve string IDs, function IDs, and other references.

For higher-level pseudo-code output, see [hbc-decompiler](#3.3). For metadata inspection without full disassembly, see [hbc-file-parser](#3.1).

## Command-Line Usage

The disassembler is invoked through the `hbc-disassembler` entry point:

```bash
hbc-disassembler <input_file> [output_file]
```

**Arguments:**
- `input_file` (required): Path to the HBC bytecode file. [src/hermes_dec/disassembly/hbc_disassembler.py:131-131]()
- `output_file` (optional): Path for disassembly output. If omitted, prints to stdout. [src/hermes_dec/disassembly/hbc_disassembler.py:132-132]()

**Example:**
```bash
hbc-disassembler index.android.bundle output.hasm
```

Sources: [src/hermes_dec/disassembly/hbc_disassembler.py:125-152]()

## Architecture and Data Flow

The following diagram illustrates the data flow from the raw HBC file through the parsing layers to the final disassembled output.

**Disassembly Pipeline**
```mermaid
graph TB
    subgraph "Input"
        HBC["HBC File"]
    end
    
    subgraph "hbc_disassembler.py"
        MAIN["main()"]
        DOASM["do_disassemble()"]
        DIS_FUNC["disassemble_function()"]
    end
    
    subgraph "HBCReader (hbc_file_parser.py)"
        READER["HBCReader"]
        FUNCHDRS["function_headers: List"]
        STRINGS["strings: List[str]"]
        EXCH["function_id_to_exc_handlers: Dict"]
        DEBUGH["function_id_to_debug_offsets: Dict"]
    end
    
    subgraph "Bytecode Parser (hbc_bytecode_parser.py)"
        PARSE["parse_hbc_bytecode()"]
        PINST["ParsedInstruction"]
    end
    
    subgraph "Output"
        STDOUT["stdout / .hasm file"]
    end
    
    HBC --> MAIN
    MAIN --> DOASM
    DOASM --> READER
    READER --> FUNCHDRS
    READER --> STRINGS
    READER --> EXCH
    READER --> DEBUGH
    
    DOASM --> DIS_FUNC
    DIS_FUNC --> PARSE
    PARSE --> PINST
    
    STRINGS -.->|"resolve string_id"| PINST
    EXCH -.->|"format exception handlers"| DIS_FUNC
    DEBUGH -.->|"format debug offsets"| DIS_FUNC
    
    PINST --> STDOUT
    DIS_FUNC --> STDOUT
```

**Processing Flow:**

1. **File Reading**: `HBCReader.read_whole_file()` parses the HBC file structure, extracting all sections. [src/hermes_dec/disassembly/hbc_disassembler.py:88-88]()
2. **Function Iteration**: The tool iterates through `hbc_reader.function_headers`. [src/hermes_dec/disassembly/hbc_disassembler.py:119-122]()
3. **Instruction Parsing**: `parse_hbc_bytecode()` yields `ParsedInstruction` objects for each bytecode instruction. [src/hermes_dec/disassembly/hbc_disassembler.py:72-72]()
4. **Output Formatting**: Each instruction is printed using its `repr()` which includes formatted text and inline comments. [src/hermes_dec/disassembly/hbc_disassembler.py:73-73]()

Sources: [src/hermes_dec/disassembly/hbc_disassembler.py:83-123](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:12-182]()

## Internal Components

### disassemble_function() Function

This function handles the formatting for a specific function's bytecode and metadata.

```mermaid
graph LR
    subgraph "disassemble_function()"
        START["Get Function Metadata"]
        EXC["Check hasExceptionHandler"]
        DBG["Check hasDebugInfo"]
        PRINT_HDR["Print Function Header"]
        LIST["Iterate parse_hbc_bytecode()"]
        PRINT_INST["Print Instruction repr()"]
        
        START --> EXC
        EXC --> DBG
        DBG --> PRINT_HDR
        PRINT_HDR --> LIST
        LIST --> PRINT_INST
    end
```

The function performs the following steps:
- Resolves the function name from `hbc_reader.strings`. [src/hermes_dec/disassembly/hbc_disassembler.py:56-56]()
- Formats exception handler ranges (start, end, target) if `hasExceptionHandler` is true. [src/hermes_dec/disassembly/hbc_disassembler.py:29-36]()
- Formats debug offsets for source locations and scope descriptors if `hasDebugInfo` is true. [src/hermes_dec/disassembly/hbc_disassembler.py:39-45]()
- Prints a detailed header including params, frame size, and bytecode offset. [src/hermes_dec/disassembly/hbc_disassembler.py:47-67]()

Sources: [src/hermes_dec/disassembly/hbc_disassembler.py:23-81]()

### ParsedInstruction Class

The `ParsedInstruction` class (imported from `hbc_bytecode_parser`) represents a single disassembled instruction. It holds the instruction definition and the values of its operands (arg1 through arg6). [src/hermes_dec/parsers/hbc_bytecode_parser.py:12-24]()

## Output Format

### Function Header

Each function begins with a header block:

```text
=> [Function #<id> "<name>" of <bytes> bytes]: <params> params, frame size=<size>, strict=<bool>, exc handler=<bool>, debug info=<bool>  @ offset 0x<hex>
  [Exception handlers: [start=0x<hex>, end=0x<hex>, target=0x<hex>] ...]
  [Debug offsets: source_locs=0x<hex>, scope_desc_data=0x<hex>]
```

**Fields:**
- **Function ID**: The index in the function header table. [src/hermes_dec/disassembly/hbc_disassembler.py:55-55]()
- **Function Name**: Resolved from the string table. [src/hermes_dec/disassembly/hbc_disassembler.py:56-56]()
- **Kind**: Normal, Generator, or Async function. [src/hermes_dec/disassembly/hbc_disassembler.py:50-54]()
- **Frame Size**: Number of registers allocated for the function. [src/hermes_dec/disassembly/hbc_disassembler.py:59-59]()
- **Offset**: Byte offset in the original file. [src/hermes_dec/disassembly/hbc_disassembler.py:63-63]()

Sources: [src/hermes_dec/disassembly/hbc_disassembler.py:47-67]()

### Instruction Listing

After the header, instructions are printed with a `==>` prefix:

```text
Bytecode listing:

==> <address>: <instruction_name>: <operand_list>  # Comments
```

**Example from sample output:**

```text
==> 00000000: <DeclareGlobalVar>: <string_id: 17>  # String: 'testx' (Identifier)
==> 00000011: <CreateAsyncClosure>: <Reg8: 2, Reg8: 1, function_id: 1>  # Function: [#1 testx of 30 bytes]: 2 params @ offset 0x0000040b
```

Sources: [tests/version-94/sample.hermes_dec_hasm:4-15]()

## Reading Disassembled Output

### Understanding Operands

Operand names indicate their semantic meaning:

| Operand Name | Description | Example |
|--------------|-------------|---------|
| `Reg8`, `Reg32` | Register number | `Reg8: 1` → Register 1 |
| `string_id` | Index into string table | `string_id: 17` |
| `function_id` | Index into function table | `function_id: 1` |
| `Addr8`, `Addr32` | Relative jump offset | `Addr8: 117` |
| `UInt8`, `UInt32` | Immediate integer value | `UInt8: 42` |
| `Double` | Immediate double value | `Double: 7.3` |

Sources: [tests/version-94/sample.hermes_dec_hasm:6-43](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:26-60]()

### Inline Comment Resolution

The disassembler automatically resolves references to make output more readable:

- **String Resolution**: Shows the actual string value and whether it is an `Identifier` or a literal `String`. [tests/version-94/sample.hermes_dec_hasm:6-6]()
- **Function Resolution**: Shows function name, size, and parameter count for closure creation. [tests/version-94/sample.hermes_dec_hasm:10-10]()
- **Address Calculation**: Converts relative offsets to absolute addresses within the function bytecode. [tests/version-94/sample.hermes_dec_hasm:93-93]()
- **Built-in Functions**: Identifies calls to internal Hermes built-ins. [tests/version-94/sample.hermes_dec_hasm:65-65]()

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:37-79](), [tests/version-94/sample.hermes_dec_hasm:6-93]()

## Exception Handler Output

Functions with exception handlers display structured exception information below the main header:

```text
[Exception handlers: [start=0x1e, end=0x32, target=0x34] ]
```

**Fields:**
- `start`: Bytecode offset where the `try` block begins. [src/hermes_dec/disassembly/hbc_disassembler.py:33-33]()
- `end`: Bytecode offset where the `try` block ends. [src/hermes_dec/disassembly/hbc_disassembler.py:34-34]()
- `target`: Bytecode offset of the exception handler (`catch` block). [src/hermes_dec/disassembly/hbc_disassembler.py:35-35]()

Sources: [src/hermes_dec/disassembly/hbc_disassembler.py:29-36]()

---

# Page: hbc-decompiler

# hbc-decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbc-decompiler](hbc-decompiler)
- [hbc-disassembler](hbc-disassembler)
- [hbc-file-parser](hbc-file-parser)
- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)
- [tests/build.sh](tests/build.sh)
- [tests/version-84/sample.hermes_dec_hdec](tests/version-84/sample.hermes_dec_hdec)
- [tests/version-94/sample.hermes_dec_hdec](tests/version-94/sample.hermes_dec_hdec)
- [tests/version-99-202602/sample.hermes_dec_hdec](tests/version-99-202602/sample.hermes_dec_hdec)

</details>



## Purpose and Scope

The `hbc-decompiler` command-line tool transforms Hermes bytecode (HBC) files into pseudo-JavaScript code. The output is not valid JavaScript but provides a higher-level representation than assembly, making it easier to understand program logic. The decompiler preserves the register-based execution model and exposes control flow using labeled `for/switch/case` constructs.

For lower-level analysis of bytecode instructions, see [hbc-disassembler](#3.2). For file structure inspection, see [hbc-file-parser](#3.1). For details on the internal decompilation pipeline architecture, see [Decompilation Pipeline](#5).

## Command-Line Interface

```bash
hbc-decompiler <input_file> [output_file]
```

**Arguments:**
- `input_file`: Path to the HBC bytecode file (required).
- `output_file`: Path for the decompiled output (optional; if omitted, writes to stdout).

**Example Usage:**
```bash
# Output to stdout
hbc-decompiler assets/index.android.bundle

# Write to file
hbc-decompiler assets/index.android.bundle /tmp/decompiled.hdec
```

The tool automatically detects the bytecode version and selects the appropriate parser module.

**Sources:** [hbc-decompiler:117-146](), [src/hermes_dec/decompilation/hbc_decompiler.py:117-146]()

## Entry Point and Execution Flow

The following diagram maps the high-level decompilation process to specific functions and classes within the codebase.

### Decompilation Entry Point Mapping
```mermaid
graph TB
    CLI["main()<br/>hbc_decompiler.py:117"]
    State["HermesDecompiler state<br/>defs.py:25"]
    Reader["HBCReader<br/>hbc_file_parser.py:99"]
    Decomp["do_decompilation()<br/>hbc_decompiler.py:97"]
    Global["Decompile global function<br/>decompile_function()<br/>hbc_decompiler.py:39"]
    Direct["Decompile CallDirect functions<br/>calldirect_function_ids"]
    Output["dehydrated.output_code(state)<br/>defs.py:113"]
    
    CLI --> State
    State --> Decomp
    Decomp --> Reader
    Reader --> Global
    Global --> Direct
    Direct --> Output
    
    Global -.->|"Pass 1-4 for each function"| Global
    Direct -.->|"Pass 1-4 for each function"| Direct
```

**Execution Steps:**

1. **Initialization**: Creates `HermesDecompiler` state object [src/hermes_dec/decompilation/hbc_decompiler.py:126]().
2. **File Parsing**: Instantiates `HBCReader` and parses the entire file [src/hermes_dec/decompilation/hbc_decompiler.py:99-102]().
3. **Global Function**: Decompiles the entry point function at `header.globalCodeIndex` [src/hermes_dec/decompilation/hbc_decompiler.py:106-109]().
4. **Direct Call Functions**: Decompiles functions referenced by `CallDirect` instructions identified during parsing [src/hermes_dec/decompilation/hbc_decompiler.py:112-113]().
5. **Output**: Writes results to the specified file or stdout [src/hermes_dec/decompilation/hbc_decompiler.py:130-142]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:39-146](), [src/hermes_dec/decompilation/defs.py:25-113]()

## Multi-Pass Decompilation Architecture

The decompiler uses a pipeline of four passes to transform raw bytecode into structured pseudo-code.

### Pipeline Data Flow
```mermaid
graph LR
    Input["DecompiledFunctionBody<br/>function_id, function_object"]
    
    P1["pass1_set_metadata<br/>• Build BasicBlock CFG<br/>• Identify jump targets<br/>• Map exception handlers"]
    
    P2["pass2_transform_code<br/>• Parse bytecode<br/>• Generate TokenString<br/>• Create Token objects"]
    
    P3["pass3_parse_forin_loops<br/>• Identify ForInLoopInit<br/>• Match with NextIter<br/>• Create NestedFrame"]
    
    P4["pass4_name_closure_vars<br/>• Track Environment objects<br/>• Name closure variables<br/>• Replace env operations"]
    
    Output["output_code()<br/>• Process TokenStrings<br/>• Apply indentation<br/>• Generate .hdec"]
    
    Input --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> Output
```

| Pass | Module | Primary Function | Purpose |
|------|--------|------------------|---------|
| 1 | `pass1_set_metadata.py` | `pass1_set_metadata()` | Identifies control flow structures, basic blocks, and exception handlers [src/hermes_dec/decompilation/hbc_decompiler.py:66](). |
| 2 | `pass2_transform_code.py` | `pass2_transform_code()` | Converts instructions into a stream of `TokenString` objects [src/hermes_dec/decompilation/hbc_decompiler.py:69](). |
| 3 | `pass3_parse_forin_loops.py` | `pass3_parse_forin_loops()` | Recognizes and reconstructs `for...in` loop patterns [src/hermes_dec/decompilation/hbc_decompiler.py:72](). |
| 4 | `pass4_name_closure_vars.py` | `pass4_name_closure_vars()` | Resolves environment variables and provides readable names for closure captures [src/hermes_dec/decompilation/hbc_decompiler.py:75](). |

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:64-78](), [hbc-decompiler:64-78]()

## Core Data Structures

The decompilation logic relies on several key classes defined in `hermes_dec.decompilation.defs`.

### Class Relationship Diagram
```mermaid
classDiagram
    class HermesDecompiler {
        +HBCReader hbc_reader
        +Set~int~ calldirect_function_ids
        +str input_file
        +Optional~str~ output_file
        +int indent_level
    }
    
    class DecompiledFunctionBody {
        +int function_id
        +object function_object
        +bool is_global
        +bool is_async
        +bool is_generator
        +List~BasicBlock~ basic_blocks
        +List~TokenString~ statements
        +output_code(state)
    }
    
    class TokenString {
        +List~Token~ tokens
        +ParsedInstruction assembly
    }
    
    class BasicBlock {
        +int start_address
        +int end_address
        +List~BasicBlock~ child_nodes
    }
    
    HermesDecompiler --> DecompiledFunctionBody : manages
    DecompiledFunctionBody --> BasicBlock : analyzes
    DecompiledFunctionBody --> TokenString : contains
```

**Key Classes:**

- **`HermesDecompiler`**: Holds the global state of the decompilation process, including the file reader and shared configuration [src/hermes_dec/decompilation/defs.py:25]().
- **`DecompiledFunctionBody`**: Stores the metadata and intermediate representation for a single function being decompiled [src/hermes_dec/decompilation/defs.py:27]().
- **`TokenString`**: Represents a single statement in the decompiled output, composed of individual tokens [src/hermes_dec/decompilation/defs.py:27]().

**Sources:** [src/hermes_dec/decompilation/defs.py:24-28](), [src/hermes_dec/decompilation/hbc_decompiler.py:24-28]()

## Understanding Decompiled Output

### Register-Based Representation

Hermes is a register-based VM. The decompiler maintains this model, representing local variables as `rN` and arguments as `aN`.

```javascript
r2 = global;
r4 = async function(a0) { 
    r0 = undefined;
    r1 = arguments;
    r4 = r1;
};
```
**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:5-10]()

### Control Flow: The for/switch Pattern

Functions with non-trivial control flow are represented using a labeled `for` loop and a `switch` on the virtual instruction pointer (`_funN_ip`).

```javascript
_fun7: for(var _fun7_ip = 0; ; ) switch(_fun7_ip) {
case 0:
    r0 = LoadFromEnvironmentToken(register=1, slot_index=3);
    if(!(r0 !== r4)) { _fun7_ip = 396; continue _fun7 }
case 20:
    r0 = arguments[1];
    // ...
case 396:
    r0 = 3;
}
```
In this pattern, `continue _fun7` acts as a jump to a specific basic block (case).

**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:21-163]()

### Exception Handling and Try Blocks

Exception handlers are identified in Pass 1 and rendered as comments and catch targets in the output.

```javascript
case 39: // try_start_0
    r2 = r4;
    StoreToEnvironment(env_register=1, slot_index=3, value_register=4);
case 129: // try_end0
    return r7;
case 352: // catch_target0
    CatchBlockStart(arg_register=5);
    throw r5;
```
**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:34-141]()

### Closure and Environment Naming

Pass 4 attempts to resolve closure variables. Instead of raw environment slot indices, it generates names like `_closureN_slotM`.

```javascript
r7 = LoadFromEnvironmentToken(register=1, slot_index=0);
var _closure0_slot0 = r7;
```
**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:108-109]()

## Limitations

- **Unsupported Instructions**: If an instruction is unknown or not handled by the transformation pass, it is rendered as `// Unsupported instruction: <Name>: <Operands>;` [tests/version-99-202602/sample.hermes_dec_hdec:1]().
- **Unreachable Code**: The decompiler identifies code that cannot be reached based on static analysis [tests/version-99-202602/sample.hermes_dec_hdec:162]().
- **Fallback to Disassembly**: If a critical error occurs during any decompilation pass, the tool falls back to raw disassembly for that specific function to ensure output is still provided [src/hermes_dec/decompilation/hbc_decompiler.py:91-94]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:79-95](), [tests/version-99-202602/sample.hermes_dec_hdec:1-162]()

---

# Page: Parsing System Architecture

# Parsing System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)

</details>



This document provides an architectural overview of the hermes-dec parsing system, which is responsible for reading and interpreting Hermes bytecode (HBC) files. The parsing system implements a multi-layered architecture that handles file structure parsing, bytecode instruction decoding, and version-specific format variations.

For details on specific parsing components, see:
- File structure parsing: [HBCReader and File Structure Parsing](#4.1)
- Instruction parsing: [Bytecode Instruction Parsing](#4.2)
- Regex bytecode: [Regular Expression Bytecode](#4.3)
- Debug information: [Debug Information Parsing](#4.4)
- Version selection: [Version-Specific Parser Selection](#4.5)

For the decompilation pipeline that consumes parsed data, see [Decompilation Pipeline](#5).

## Architecture Overview

The parsing system follows a layered architecture where each layer handles a specific aspect of the HBC file format. The system is designed to accommodate multiple bytecode versions through dynamic parser selection and version-dependent structure generation.

**Diagram: Core Parsing Components and Relationships**

```mermaid
graph TB
    subgraph "Entry Points"
        FileBuffer["BufferedReader<br/>(file_buffer)"]
    end
    
    subgraph "Core Parser Class"
        HBCReader["HBCReader<br/>src/hermes_dec/parsers/hbc_file_parser.py"]
    end
    
    subgraph "Dynamic Structure Generators"
        GetHeaderReader["get_header_reader()"]
        GetSmallFuncHeaderReader["get_small_func_header_reader()"]
        GetStringKindEntryReader["get_string_kind_entry_reader()"]
        GetOffsetLengthPairReader["get_offset_length_pair_reader()"]
    end
    
    subgraph "Parsed Data Structures"
        Header["header: BytecodeFileHeader<br/>CTypesReader instance"]
        FunctionHeaders["function_headers: List[object]<br/>SmallFunctionHeader[]"]
        Strings["strings: List[str]<br/>string_kinds: List[StringKind]"]
        BigInts["bigint_values: List[int]"]
        RegExps["regexp_table: List[object]<br/>regexp_storage: BytesIO"]
        DebugInfo["debug_info_header: object<br/>debug_*_storage: BytesIO"]
    end
    
    subgraph "Instruction Parsing Layer"
        ParseHBCBytecode["parse_hbc_bytecode()<br/>src/hermes_dec/parsers/hbc_bytecode_parser.py"]
        ParsedInstruction["ParsedInstruction<br/>inst, arg1-arg6, original_pos"]
    end
    
    subgraph "Version Selection"
        GetParser["get_parser(bytecode_version)<br/>src/hermes_dec/parsers/hbc_bytecode_parser.py"]
        ParserModule["parser_module<br/>(hbc51, hbc58, ..., hbc99)"]
    end
    
    subgraph "Specialized Parsers"
        ParseRegex["parse_regex()<br/>src/hermes_dec/parsers/regexp_bytecode_parser.py"]
        ReadVarint["read_varint()<br/>src/hermes_dec/parsers/debug_info_parser.py"]
    end
    
    FileBuffer --> HBCReader
    HBCReader --> GetHeaderReader
    HBCReader --> GetSmallFuncHeaderReader
    HBCReader --> GetStringKindEntryReader
    HBCReader --> GetOffsetLengthPairReader
    
    GetHeaderReader --> Header
    GetSmallFuncHeaderReader --> FunctionHeaders
    GetStringKindEntryReader --> Strings
    GetOffsetLengthPairReader --> BigInts
    GetOffsetLengthPairReader --> RegExps
    
    HBCReader --> Header
    HBCReader --> FunctionHeaders
    HBCReader --> Strings
    HBCReader --> BigInts
    HBCReader --> RegExps
    HBCReader --> DebugInfo
    
    Header -.->|provides version| GetParser
    GetParser --> ParserModule
    ParserModule -.->|used by| ParseHBCBytecode
    FunctionHeaders --> ParseHBCBytecode
    HBCReader -.->|provides context| ParseHBCBytecode
    
    ParseHBCBytecode --> ParsedInstruction
    
    RegExps --> ParseRegex
    DebugInfo --> ReadVarint
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:99-143](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:7-34](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]()

## Layered Parsing Architecture

The parsing system implements three distinct layers, each responsible for a specific level of abstraction:

### Layer 1: File Structure Parsing

The `HBCReader` class [src/hermes_dec/parsers/hbc_file_parser.py:99-143]() serves as the top-level parser that orchestrates the reading of the entire HBC file. It uses dynamically generated `ctypes.LittleEndianStructure` subclasses to parse binary data in a version-dependent manner.

**Key responsibilities:**
- Magic number validation against `HEADER_MAGIC` [src/hermes_dec/parsers/hbc_file_parser.py:69-71]()
- Version detection from the file header [src/hermes_dec/parsers/hbc_file_parser.py:154]()
- SHA-1 source hash extraction [src/hermes_dec/parsers/hbc_file_parser.py:156-158]()
- Sequential parsing of file sections including strings, functions, and debug info.

**Diagram: HBCReader Data Flow**

```mermaid
graph LR
    subgraph "File Sections in Order"
        Magic["Magic Number<br/>0x1f1903c103bc1fc6"]
        Version["Bytecode Version<br/>uint32"]
        FileHeader["BytecodeFileHeader"]
        FuncTable["Function Headers"]
        StringKinds["String Kinds<br/>(RLE encoded)"]
        IdentHashes["Identifier Hashes"]
        SmallStrings["Small String Table"]
        OverflowStrings["Overflow String Table"]
        StringStorage["String Storage Blob"]
        Arrays["Array/Object Buffers"]
        BigInts["BigInt Table<br/>(version >= 87)"]
        RegExps["RegExp Table/Storage"]
        CJSModules["CommonJS Modules"]
        FuncSources["Function Sources<br/>(version >= 84)"]
        DebugInfo["Debug Information"]
    end
    
    subgraph "HBCReader Methods"
        ReadHeader["get_header_reader()"]
        ReadFunctions["get_small_func_header_reader()"]
        ReadStringKinds["get_string_kind_entry_reader()"]
        ReadOffsetPairs["get_offset_length_pair_reader()"]
    end
    
    Magic --> ReadHeader
    Version --> ReadHeader
    FileHeader --> ReadHeader
    
    FuncTable --> ReadFunctions
    StringKinds --> ReadStringKinds
    SmallStrings --> ReadOffsetPairs
    OverflowStrings --> ReadOffsetPairs
    BigInts --> ReadOffsetPairs
    RegExps --> ReadOffsetPairs
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:144-212](), [src/hermes_dec/parsers/hbc_file_parser.py:271-294]()

### Layer 2: Bytecode Instruction Parsing

The `parse_hbc_bytecode()` function [src/hermes_dec/parsers/hbc_bytecode_parser.py:212-258]() reads the bytecode stream for a specific function and generates `ParsedInstruction` objects. Each instruction contains its opcode, operands, and metadata.

**ParsedInstruction Structure:**
- `inst`: Reference to the `Instruction` class from the version-specific module [src/hermes_dec/parsers/hbc_bytecode_parser.py:48]()
- `arg1` through `arg6`: Decoded operand values [src/hermes_dec/parsers/hbc_bytecode_parser.py:49-54]()
- `original_pos`: Byte offset in the function [src/hermes_dec/parsers/hbc_bytecode_parser.py:56]()
- `next_pos`: Byte offset of the next instruction [src/hermes_dec/parsers/hbc_bytecode_parser.py:57]()
- `hbc_reader`: Reference to parent `HBCReader` for context lookups [src/hermes_dec/parsers/hbc_bytecode_parser.py:58]()

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-59](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:212-258]()

### Layer 3: Specialized Data Parsers

Specialized parsers handle domain-specific bytecode formats:

**Regular Expression Parser** [src/hermes_dec/parsers/regexp_bytecode_parser.py:386-437]():
- Parses the separate regex bytecode format using `parse_regex`.
- Decompiles patterns into strings via `decompile_regex`.

**Debug Information Parser** [src/hermes_dec/parsers/debug_info_parser.py:6-31]():
- Decodes variable-length integers (SLEB128 format).
- Parses source location mappings and extracts scope descriptor data via `print_debug_info`.

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:35-40](), [src/hermes_dec/parsers/regexp_bytecode_parser.py:35-38]()

## Version Management and Dynamic Parser Selection

The parsing system handles multiple bytecode format versions through a dynamic parser selection mechanism. The `get_parser()` function [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]() maps bytecode version numbers to version-specific Python modules.

**Diagram: Version Selection Mechanism**

```mermaid
graph TB
    subgraph "Input"
        VersionNumber["bytecode_version: int<br/>(from file header)"]
    end
    
    subgraph "get_parser Function"
        ParserModuleTbl["parser_module_tbl: dict<br/>version -> module mapping"]
        FallbackLogic["Fallback Logic<br/>Select max version <= target"]
    end
    
    subgraph "Version-Specific Modules"
        HBC51["hbc51<br/>Bytecode v51"]
        HBC84["hbc84<br/>Bytecode v84"]
        HBC95["hbc95<br/>Bytecode v95"]
        HBC99["hbc99<br/>Bytecode v99"]
        Others["hbc58, hbc59, hbc61, hbc62,<br/>hbc68-70, hbc72-73,<br/>hbc76, hbc80-87,<br/>hbc89-90, hbc92, hbc97, hbc98"]
    end
    
    subgraph "Module Contents"
        OpcodeToInst["_opcode_to_instruction: dict<br/>opcode byte -> Instruction class"]
        BuiltinNames["_builtin_function_names: list<br/>Built-in function names"]
        InstructionClasses["Instruction subclasses<br/>LoadParam, Mov, Add, etc."]
    end
    
    VersionNumber --> ParserModuleTbl
    ParserModuleTbl --> FallbackLogic
    
    FallbackLogic --> HBC51
    FallbackLogic --> HBC84
    FallbackLogic --> HBC95
    FallbackLogic --> HBC99
    FallbackLogic --> Others
    
    HBC51 --> OpcodeToInst
    HBC51 --> BuiltinNames
    HBC51 --> InstructionClasses
```

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]()

## Dynamic Structure Generation

The parsing system uses dynamically generated `ctypes.LittleEndianStructure` classes to handle version-dependent binary formats. This approach allows a single codebase to handle multiple format variations without code duplication.

**Example: Version-Dependent Header Structure**

The `get_header_reader()` method [src/hermes_dec/parsers/hbc_file_parser.py:144-212]() generates different header structures based on the bytecode version:

| Version Condition | Added/Changed Fields |
|------------------|--------------|
| `>= 87` | `bigIntCount`, `bigIntStorageSize` |
| `>= 97` | `literalValueBufferSize`, `objShapeTableCount` |
| `>= 98` | `numStringSwitchImms` |
| `< 78` | `cjsModuleOffset` (renamed to `segmentID` later) |

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:184-215]()

## Operand Resolution and Context Lookups

The `ParsedInstruction` class provides a `__repr__()` method [src/hermes_dec/parsers/hbc_bytecode_parser.py:60-167]() that resolves operand values into human-readable comments by referencing the parent `HBCReader`:

**Resolution Types:**

| Operand Meaning | Resolution Method | Example Output |
|----------------|------------------|----------------|
| `string_id` | `hbc_reader.strings[operand_value]` | `# String: 'myFunction' (Identifier)` |
| `bigint_id` | `hbc_reader.bigint_values[operand_value]` | `# BigInt: 12345` |
| `function_id` | `hbc_reader.function_headers[operand_value]` | `# Function: [#5 myFunc of 120 bytes]` |
| `Addr8`/`Addr32` | `original_pos + operand_value` | `# Address: 000002a4` |

**Special Instructions:**

- `NewArrayWithBuffer`: Unpacks serialized literal array using `unpack_slp_array` [src/hermes_dec/parsers/hbc_bytecode_parser.py:109-119]().
- `NewObjectWithBuffer`: Unpacks keys and values, handling the structural changes introduced in version 97 [src/hermes_dec/parsers/hbc_bytecode_parser.py:120-148]().
- `CallBuiltin`: Resolves built-in function names from the version-specific module [src/hermes_dec/parsers/hbc_bytecode_parser.py:149-161]().

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:75-108](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:120-148]()

---

# Page: HBCReader and File Structure Parsing

# HBCReader and File Structure Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)
- [src/hermes_dec/parsers/pretty_print.py](src/hermes_dec/parsers/pretty_print.py)

</details>



## Purpose and Scope

This document covers the `HBCReader` class and its role in parsing the structural layout of Hermes bytecode (HBC) files. The `HBCReader` is responsible for reading and interpreting the file format itself—headers, function tables, string tables, and all other top-level sections of an HBC file.

**What this page covers:**
- The `HBCReader` class architecture and attributes.
- Version-dependent structure generation using `ctypes`.
- Sequential parsing of HBC file sections.
- Alignment and padding logic.

**What this page does NOT cover:**
- Parsing individual bytecode instructions (see [Bytecode Instruction Parsing](#4.2)).
- Regular expression bytecode parsing (see [Regular Expression Bytecode](#4.3)).
- Detailed debug information structures (see [Debug Information Parsing](#4.4)).
- Version selection and parser module lookup (see [Version-Specific Parser Selection](#4.5)).

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:99-790]()

---

## HBC File Structure Overview

An HBC file follows a strictly sequential layout with multiple sections. The parser must read these sections in order, as each section's size is determined by counts and offsets stored in earlier sections.

### File Layout Diagram

```mermaid
graph TB
    subgraph "HBC File Layout"
        MAGIC["Magic Number<br/>0x1f1903c103bc1fc6<br/>(8 bytes)"]
        VERSION["Bytecode Version<br/>(4 bytes)"]
        HASH["Source Hash SHA1<br/>(20 bytes)"]
        HEADER["BytecodeFileHeader<br/>(variable size)"]
        PAD1["Padding to 32-byte boundary"]
        
        FUNCHDRS["Function Headers Table<br/>SmallFunctionHeader[]<br/>count from header.functionCount"]
        
        STRKINDS["String Kind Entries<br/>count from header.stringKindCount"]
        IDENTHASH["Identifier Hashes<br/>uint32[]<br/>count from header.identifierCount"]
        
        SMALLSTR["Small String Table<br/>SmallStringTableEntry[]<br/>count from header.stringCount"]
        OVERSTR["Overflow String Table<br/>OffsetLengthPair[]<br/>count from header.overflowStringCount"]
        STRSTOR["String Storage Blob<br/>size from header.stringStorageSize"]
        
        ARRAYS["Array Buffers<br/>size from header.arrayBufferSize"]
        OBJKEYS["Object Key Buffer<br/>size from header.objKeyBufferSize"]
        OBJVALS["Object Value Buffer<br/>size from header.objValueBufferSize"]
        
        BIGINT["BigInt Table<br/>(version >= 87)<br/>count from header.bigIntCount"]
        BIGINTSTOR["BigInt Storage<br/>size from header.bigIntStorageSize"]
        
        REGEXP["RegExp Table<br/>OffsetLengthPair[]<br/>count from header.regExpCount"]
        REGEXSTOR["RegExp Storage<br/>size from header.regExpStorageSize"]
        
        CJS["CJS Module Table<br/>count from header.cjsModuleCount"]
        
        FUNCSRC["Function Sources<br/>(version >= 84)<br/>count from header.functionSourceCount"]
        
        DEBUG["Debug Information<br/>at offset header.debugInfoOffset"]
        
        FOOTER["BytecodeFileFooter<br/>SHA1 hash (20 bytes)<br/>(version >= 75)"]
    end
    
    MAGIC --> VERSION
    VERSION --> HASH
    HASH --> HEADER
    HEADER --> PAD1
    PAD1 --> FUNCHDRS
    FUNCHDRS --> STRKINDS
    STRKINDS --> IDENTHASH
    IDENTHASH --> SMALLSTR
    SMALLSTR --> OVERSTR
    OVERSTR --> STRSTOR
    STRSTOR --> ARRAYS
    ARRAYS --> OBJKEYS
    OBJKEYS --> OBJVALS
    OBJVALS --> BIGINT
    BIGINT --> BIGINTSTOR
    BIGINTSTOR --> REGEXP
    REGEXP --> REGEXSTOR
    REGEXSTOR --> CJS
    CJS --> FUNCSRC
    FUNCSRC --> DEBUG
    DEBUG --> FOOTER
```

The file begins with a magic number (`HEADER_MAGIC = 0x1f1903c103bc1fc6`), which represents the UTF-16BE encoding of "Ἑρμῆ" (Hermes in Greek) [src/hermes_dec/parsers/hbc_file_parser.py:69-71](). The bytecode version follows immediately, determining how subsequent sections are structured.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:42-71](), [src/hermes_dec/parsers/hbc_file_parser.py:152-243]()

---

## HBCReader Class Architecture

The `HBCReader` class is the primary interface for parsing HBC files. It maintains all parsed data as instance attributes and provides methods for reading each file section.

### Class Structure

```mermaid
classDiagram
    class HBCReader {
        +header: object
        +function_headers: List[object]
        +function_id_to_exc_handlers: Dict
        +function_id_to_debug_offsets: Dict
        
        +string_kinds: List[StringKind]
        +identifier_hashes: List[int]
        +small_string_table: List[object]
        +overflow_string_table: List[object]
        +strings: List[str]
        
        +literal_values: bytes
        +arrays: bytes
        +object_keys: bytes
        +object_values: bytes
        
        +bigint_values: List[int]
        +regexp_table: List[object]
        +regexp_storage: BytesIO
        
        +cjs_modules: List[object]
        +function_sources: List[object]
        
        +debug_info_header: object
        +debug_string_table: List[object]
        +debug_string_storage: BytesIO
        +debug_file_regions: List[object]
        
        +parser_module: module
        +file_buffer: BufferedReader
        
        +read_whole_file(file_buffer)
        +read_header_from_buffer()
        +read_functions()
        +read_string_kinds()
        +read_identifier_hashes()
        +read_small_string_table()
        +read_overflow_string_table()
        +read_string_storage()
        +read_arrays()
        +read_bigints()
        +read_regexp()
        +read_cjs_modules()
        +read_function_sources()
        +read_debug_info()
        +align_over_padding(padding_amount)
        
        +get_header_reader(bytecode_version): type
        +get_small_func_header_reader(): type
        +get_large_func_header_reader(): type
        +get_string_kind_entry_reader(): type
        +get_small_string_table_entry_reader(): type
        +get_offset_length_pair_reader(): type
        +get_debug_info_header_reader(): type
        +get_exception_handler_info_reader(): type
        +get_debug_offsets_reader(): type
    }
```

The class follows a clear separation between:
1. **Reader factory methods** (`get_*_reader()`): Generate version-specific `ctypes` structures [src/hermes_dec/parsers/hbc_file_parser.py:144-453]().
2. **Parsing methods** (`read_*()`): Read and populate data from the file buffer [src/hermes_dec/parsers/hbc_file_parser.py:465-742]().
3. **Storage attributes**: Hold all parsed data [src/hermes_dec/parsers/hbc_file_parser.py:104-142]().

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:99-742]()

---

## Dynamic Structure Generation with ctypes

A key design feature of `HBCReader` is its use of dynamically generated `ctypes.LittleEndianStructure` classes. Instead of hardcoding structure definitions for each version, the parser generates structures on-the-fly based on the bytecode version.

### Example: BytecodeFileHeader Generation

The `get_header_reader()` method constructs the header structure:

```mermaid
graph LR
    VERSION["bytecode_version<br/>parameter"]
    
    BASE["Create base fields:<br/>• magic: c_uint64<br/>• version: c_uint32<br/>• sourceHash: c_uint8[20]<br/>• fileLength: c_uint32<br/>• globalCodeIndex: c_uint32<br/>• functionCount: c_uint32<br/>• stringKindCount: c_uint32<br/>• ..."]
    
    CHECK87{"version >= 87?"}
    ADD87["Add bigint fields:<br/>• bigIntCount: c_uint32<br/>• bigIntStorageSize: c_uint32"]
    
    CONT["Continue with:<br/>• regExpCount<br/>• regExpStorageSize"]
    
    CHECK97{"version < 97?"}
    OLD_BUFFERS["Add:<br/>• arrayBufferSize<br/>• objKeyBufferSize<br/>• objValueBufferSize"]
    NEW_BUFFERS["Add:<br/>• literalValueBufferSize<br/>• objKeyBufferSize<br/>• objShapeTableCount"]
    
    FLAGS["Add flag fields:<br/>• staticBuiltins: c_uint8, 1<br/>• cjsModulesStaticallyResolved<br/>• hasAsync"]
    
    STRUCT["Set _fields_ on<br/>CTypesReader class"]
    
    RETURN["Return<br/>CTypesReader type"]
    
    VERSION --> BASE
    BASE --> CHECK87
    CHECK87 -->|Yes| ADD87
    CHECK87 -->|No| CONT
    ADD87 --> CONT
    CONT --> CHECK97
    CHECK97 -->|Yes| OLD_BUFFERS
    CHECK97 -->|No| NEW_BUFFERS
    OLD_BUFFERS --> FLAGS
    NEW_BUFFERS --> FLAGS
    FLAGS --> STRUCT
    STRUCT --> RETURN
```

The method defines a nested `CTypesReader` class, builds a field list conditionally based on the version, assigns it to `_fields_`, and returns the class itself [src/hermes_dec/parsers/hbc_file_parser.py:144-243]().

**Version-dependent fields:**

| Bytecode Version | Field Added / Changed | Purpose |
|------------------|-----------------------|---------|
| >= 87 | `bigIntCount`, `bigIntStorageSize` | Support for BigInt literals [src/hermes_dec/parsers/hbc_file_parser.py:184-194]() |
| >= 97 | `literalValueBufferSize`, `objShapeTableCount` | Changed buffer management for literals [src/hermes_dec/parsers/hbc_file_parser.py:207-212]() |
| >= 98 | `numStringSwitchImms` | Support for string switch optimization [src/hermes_dec/parsers/hbc_file_parser.py:213-214]() |
| >= 84 | `functionSourceCount` | Preserved function source text [src/hermes_dec/parsers/hbc_file_parser.py:224-229]() |

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:144-243]()

---

## Sequential Parsing Flow

The `read_whole_file()` method orchestrates the entire parsing process. It calls individual section readers in a specific order, matching the file's sequential layout.

### Parsing Sequence Diagram

```mermaid
flowchart TD
    START["read_whole_file(file_buffer)"]
    
    HEADER["read_header_from_buffer()<br/>• Validate magic number<br/>• Read bytecode version<br/>• Get parser module<br/>• Parse BytecodeFileHeader<br/>• Align to 32-byte boundary"]
    
    FUNCS["read_functions()<br/>• Read SmallFunctionHeader array<br/>• Handle overflowed headers<br/>• Read exception handler info<br/>• Read debug offsets"]
    
    STRKIND["read_string_kinds()<br/>• Read StringKind entries<br/>• Decode run-length encoding"]
    
    IDHASH["read_identifier_hashes()<br/>• Read uint32 hash array"]
    
    SMALLSTR["read_small_string_table()<br/>• Read SmallStringTableEntry array"]
    
    OVERSTR["read_overflow_string_table()<br/>• Read OffsetLengthPair array"]
    
    STRSTOR["read_string_storage()<br/>• Read string storage blob<br/>• Decode strings using tables"]
    
    ARRAYS["read_arrays()<br/>• Read array/literal buffers"]
    
    BIGINT_CHECK{"header.version >= 87?"}
    BIGINT["read_bigints()<br/>• Read BigIntTableEntry array<br/>• Read bigint storage"]
    SKIP_BIGINT["bigint_values = []"]
    
    REGEXP["read_regexp()<br/>• Read regexp table<br/>• Read regexp storage"]
    
    CJS["read_cjs_modules()<br/>• Read CJS module table"]
    
    FUNCSRC_CHECK{"header.version >= 84?"}
    FUNCSRC["read_function_sources()<br/>• Read function source entries"]
    
    DEBUG["read_debug_info()<br/>• Seek to debugInfoOffset<br/>• Read debug info sections"]
    
    END["Parsing complete"]
    
    START --> HEADER
    HEADER --> FUNCS
    FUNCS --> STRKIND
    STRKIND --> IDHASH
    IDHASH --> SMALLSTR
    SMALLSTR --> OVERSTR
    OVERSTR --> STRSTOR
    STRSTOR --> ARRAYS
    ARRAYS --> BIGINT_CHECK
    BIGINT_CHECK -->|Yes| BIGINT
    BIGINT_CHECK -->|No| SKIP_BIGINT
    BIGINT --> REGEXP
    SKIP_BIGINT --> REGEXP
    REGEXP --> CJS
    CJS --> FUNCSRC_CHECK
    FUNCSRC_CHECK -->|Yes| FUNCSRC
    FUNCSRC_CHECK -->|No| DEBUG
    FUNCSRC --> DEBUG
    DEBUG --> END
```

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:744-790]()

---

## Function Headers Parsing

Function headers may reference additional data (exception handlers, debug offsets) and may overflow into larger structures.

### Function Header Parsing Logic

```mermaid
graph TD
    START["read_functions()"]
    ALIGN["align_over_padding(4)"]
    
    LOOP_START["For each function"]
    
    READ_SMALL["Read SmallFunctionHeader"]
    SAVE_POS["Save current file position"]
    
    CHECK_OVERFLOW{"function_header.overflowed?"}
    
    CALC_OFFSET["Calculate large header offset"]
    SEEK_LARGE["Seek to large header offset"]
    READ_LARGE["Read LargeFunctionHeader"]
    
    SEEK_INFO["Seek to infoOffset"]
    
    CHECK_EXC{"hasExceptionHandler?"}
    READ_EXC["Read exception handler array"]
    
    CHECK_DEBUG{"hasDebugInfo?"}
    READ_DEBUG["Read DebugOffsets structure"]
    
    RESTORE_POS["Seek back to saved position"]
    
    LOOP_END["Next function"]
    
    START --> ALIGN
    ALIGN --> LOOP_START
    LOOP_START --> READ_SMALL
    READ_SMALL --> SAVE_POS
    SAVE_POS --> CHECK_OVERFLOW
    
    CHECK_OVERFLOW -->|Yes| CALC_OFFSET
    CALC_OFFSET --> SEEK_LARGE
    SEEK_LARGE --> READ_LARGE
    READ_LARGE --> CHECK_EXC
    
    CHECK_OVERFLOW -->|No| SEEK_INFO
    SEEK_INFO --> CHECK_EXC
    
    CHECK_EXC -->|Yes| READ_EXC
    CHECK_EXC -->|No| CHECK_DEBUG
    READ_EXC --> CHECK_DEBUG
    
    CHECK_DEBUG -->|Yes| READ_DEBUG
    CHECK_DEBUG -->|No| RESTORE_POS
    READ_DEBUG --> RESTORE_POS
    
    RESTORE_POS --> LOOP_END
```

**Key aspects:**
1. **Small vs. Large Headers**: Most functions use `SmallFunctionHeader` (16 bytes) [src/hermes_dec/parsers/hbc_file_parser.py:245-263](). If any field overflows, a `LargeFunctionHeader` (40 bytes) is used [src/hermes_dec/parsers/hbc_file_parser.py:265-294]().
2. **Exception Handlers**: An array of `HBCExceptionHandlerInfo` structures follows if the flag is set [src/hermes_dec/parsers/hbc_file_parser.py:537-547]().
3. **Debug Offsets**: A `DebugOffsets` structure is read if `hasDebugInfo` is true [src/hermes_dec/parsers/hbc_file_parser.py:549-556]().

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:503-559]()

---

## String System Parsing

The string system uses a run-length encoded "kind" table and a two-tiered offset/length approach.

### String Decoding Process

The `read_string_storage()` method performs the actual string decoding [src/hermes_dec/parsers/hbc_file_parser.py:605-633]():

1. **Lookup in small table**: For each string index, read `small_string_table[index]`.
2. **Check overflow**: If `length == 0xFF`, use `overflow_string_table[offset]` instead [src/hermes_dec/parsers/hbc_file_parser.py:614-617]().
3. **Read from blob**: Seek to `offset` in string storage, read `length` bytes.
4. **Decode encoding**: Decode as UTF-16LE if `isUTF16` is set, otherwise decode each byte as a character [src/hermes_dec/parsers/hbc_file_parser.py:623-631]().

**String kind types:**

| StringKind | Value | Purpose |
|------------|-------|---------|
| `String` | 0 | Regular string literal |
| `Identifier` | 1 | Variable/property name |
| `Predefined` | 2 | Unused since version 71 |

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:93-97](), [src/hermes_dec/parsers/hbc_file_parser.py:605-633]()

---

## BigInt and RegExp Storage

### BigInt Parsing (Version >= 87)

The `read_bigints()` method [src/hermes_dec/parsers/hbc_file_parser.py:646-678]():
1. Reads an array of `OffsetLengthPair` structures (`bigIntCount` entries).
2. Reads the bigint storage blob.
3. Converts bytes to Python `int` using `int.from_bytes(..., 'little')` [src/hermes_dec/parsers/hbc_file_parser.py:671-676]().

### RegExp Parsing

The `read_regexp()` method [src/hermes_dec/parsers/hbc_file_parser.py:680-692]():
1. Reads `regexp_table` as an array of `OffsetLengthPair`.
2. Reads `regexp_storage` as a `BytesIO` buffer for later consumption by the regex parser.

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:646-692]()

---

## Alignment and Padding

The `align_over_padding()` method ensures the file cursor aligns to specified boundaries.

```python
def align_over_padding(self, padding_amount):
    current_pos = self.file_buffer.tell()
    if current_pos % padding_amount != 0:
        self.file_buffer.read(padding_amount - (current_pos % padding_amount))
```

**Padding rules:**
- **32-byte alignment**: Required after `BytecodeFileHeader` [src/hermes_dec/parsers/hbc_file_parser.py:499]().
- **4-byte alignment**: Used before tables like `function_headers` [src/hermes_dec/parsers/hbc_file_parser.py:510](), `string_kinds` [src/hermes_dec/parsers/hbc_file_parser.py:564](), and `small_string_table` [src/hermes_dec/parsers/hbc_file_parser.py:588]().

Sources: [src/hermes_dec/parsers/hbc_file_parser.py:455-463]()

---

## Integration with Pretty Printing

The `pretty_print_structure` function in `pretty_print.py` is used to visualize the parsed `ctypes` structures for debugging or CLI output.

```mermaid
graph LR
    CTYPES["ctypes_structure"]
    KV["structure_to_key_values_strings()"]
    TABLE["pretty_print_table()"]
    
    CTYPES --> KV
    KV --> TABLE
```

It iterates through `_fields_` of the structure [src/hermes_dec/parsers/pretty_print.py:24](), stringifies values (handling bytes and integers), and formats them into an ASCII table with aligned columns [src/hermes_dec/parsers/pretty_print.py:67-103]().

Sources: [src/hermes_dec/parsers/pretty_print.py:17-103]()

---

# Page: Bytecode Instruction Parsing

# Bytecode Instruction Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/pass1_set_metadata.py](src/hermes_dec/decompilation/pass1_set_metadata.py)
- [src/hermes_dec/decompilation/pass3_parse_forin_loops.py](src/hermes_dec/decompilation/pass3_parse_forin_loops.py)
- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_opcodes/def_classes.py](src/hermes_dec/parsers/hbc_opcodes/def_classes.py)

</details>



This page describes how individual Hermes bytecode instructions are parsed from the bytecode stream within function bodies. It covers the `ParsedInstruction` class, the instruction parsing logic in `parse_hbc_bytecode`, operand interpretation, and the structure of version-specific instruction definitions.

For information about parsing the overall file structure and function headers, see [HBCReader and File Structure Parsing](#4.1). For details on how version-specific parser modules are selected at runtime, see [Version-Specific Parser Selection](#4.5).

---

## Overview

Bytecode instruction parsing transforms raw bytes from a function's bytecode into structured `ParsedInstruction` objects. Each instruction consists of:
- An **opcode** (single byte) identifying the instruction type.
- **Operands** of various types and sizes (registers, integers, addresses, etc.).
- **Metadata** such as position and optional jump tables.

The parsing process is version-aware, using instruction definitions from modules like `hbc95.py` that define the structure and semantics of each opcode.

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-58](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:207-248]()

---

## Core Data Structures

### ParsedInstruction Class

The `ParsedInstruction` class represents a fully parsed bytecode instruction with all operands decoded:

```mermaid
classDiagram
    class ParsedInstruction {
        +Instruction inst
        +object arg1
        +object arg2
        +object arg3
        +object arg4
        +object arg5
        +object arg6
        +List~int~ switch_jump_table
        +int original_pos
        +int next_pos
        +HBCReader hbc_reader
        +__repr__() str
    }
    
    class Instruction {
        +str name
        +int opcode
        +List~Operand~ operands
        +int binary_size
        +bool has_ret_target
        +structure LittleEndianStructure
    }
    
    class Operand {
        +OperandType operand_type
        +OperandMeaning operand_meaning
    }
    
    class OperandType {
        +str name
        +c_type _SimpleCData
    }
    
    class OperandMeaning {
        <<enumeration>>
        string_id
        bigint_id
        function_id
    }
    
    ParsedInstruction --> Instruction
    Instruction --> Operand
    Operand --> OperandType
    Operand --> OperandMeaning
```

**Field Descriptions:**

| Field | Type | Purpose |
|-------|------|---------|
| `inst` | `Instruction` | Instruction definition from version-specific module [src/hermes_dec/parsers/hbc_bytecode_parser.py:48]() |
| `arg1` - `arg6` | `object` | Decoded operand values (type depends on operand) [src/hermes_dec/parsers/hbc_bytecode_parser.py:49-54]() |
| `switch_jump_table` | `Optional[List[int]]` | Jump table for `SwitchImm` instruction [src/hermes_dec/parsers/hbc_bytecode_parser.py:55]() |
| `original_pos` | `int` | Byte offset of instruction within function [src/hermes_dec/parsers/hbc_bytecode_parser.py:56]() |
| `next_pos` | `int` | Byte offset where next instruction begins [src/hermes_dec/parsers/hbc_bytecode_parser.py:57]() |
| `hbc_reader` | `HBCReader` | Reference to reader for resolving strings/functions [src/hermes_dec/parsers/hbc_bytecode_parser.py:58]() |

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-59](), [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:19-84]()

### Instruction Class

Version-specific modules define `Instruction` objects that describe each opcode. These are instantiated with a name, opcode, and a list of `OperandType` objects.

Each `Instruction` specifies:
- **name**: Mnemonic like `GetById`, `Call`, `LoadConstString`.
- **opcode**: Numeric opcode value (0-255).
- **operands**: List of `Operand` objects defining operand structure.
- **binary_size**: Total size in bytes (1 byte for opcode + `sizeof(structure)`).
- **structure**: A `ctypes.LittleEndianStructure` dynamically generated to match the operands.

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:48-84]()

### Operand Types

Operand types define the binary representation and size using `ctypes`:

| Type | C Type | Description |
|------|--------|-------------|
| `int8_t` | `c_int8` | Signed 8-bit integer |
| `int32_t` | `c_int32` | Signed 32-bit integer |
| `uint8_t` | `c_uint8` | Unsigned 8-bit integer |
| `uint16_t` | `c_uint16` | Unsigned 16-bit integer |
| `uint32_t` | `c_uint32` | Unsigned 32-bit integer |
| `double` | `c_double` | IEEE 754 double-precision float |

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:19-33]()

---

## The Parsing Process

### parse_hbc_bytecode Function

The `parse_hbc_bytecode` function is a generator that yields `ParsedInstruction` objects for a given function header:

```mermaid
graph TD
    Start["parse_hbc_bytecode(function_header, hbc_reader)"]
    Start --> Seek["Seek to function_header.offset"]
    Seek --> CreateBuf["Create BytesIO buffer with function bytecode"]
    CreateBuf --> Loop{"While bytes remain"}
    
    Loop -->|Yes| ReadOpcode["Read 1-byte opcode"]
    ReadOpcode --> LookupInst["Lookup instruction from<br/>_opcode_to_instruction[opcode]"]
    LookupInst --> CreateStruct["Access pre-built<br/>inst.structure"]
    CreateStruct --> ReadOperands["Read operands into structure<br/>buf.readinto(structure)"]
    ReadOperands --> BuildResult["Build ParsedInstruction<br/>with inst, arg1-arg6, positions"]
    BuildResult --> CheckSwitch{"Is SwitchImm?"}
    
    CheckSwitch -->|Yes| ReadJumpTable["Read jump table from<br/>aligned offset"]
    ReadJumpTable --> YieldInst["Yield ParsedInstruction"]
    CheckSwitch -->|No| YieldInst
    
    YieldInst --> Loop
    Loop -->|No| End["End"]
```

**Implementation Details:**

1. **Function Bytecode Extraction**: Seeks to the function's bytecode offset and reads exactly `bytecodeSizeInBytes` bytes into a local `BytesIO` buffer [src/hermes_dec/parsers/hbc_bytecode_parser.py:207-213]().
2. **Opcode Reading**: Reads a single byte opcode at the current position [src/hermes_dec/parsers/hbc_bytecode_parser.py:221]().
3. **Instruction Lookup**: Maps opcode to `Instruction` object from the version-specific `parser_module._opcode_to_instruction` [src/hermes_dec/parsers/hbc_bytecode_parser.py:222-224]().
4. **Operand Decoding**: Uses `readinto()` to populate the instruction's `ctypes.LittleEndianStructure` from the bytecode stream [src/hermes_dec/parsers/hbc_bytecode_parser.py:226-227]().
5. **Position Tracking**: Records `original_pos` (instruction start) and `next_pos` (next instruction start) [src/hermes_dec/parsers/hbc_bytecode_parser.py:230-243]().
6. **Special Handling**: Instructions like `SwitchImm` require reading additional data (jump tables) from the file buffer [src/hermes_dec/parsers/hbc_bytecode_parser.py:244-251]().

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:207-253]()

---

## Operand Interpretation

### Reading Operands with ctypes

Each `Instruction` dynamically generates a `LittleEndianStructure` representing its binary layout during initialization:

```python
# From def_classes.py
self.structure = type(
    name,
    (LittleEndianStructure,),
    dict(
        _pack_=True,
        _fields_=[
            ('arg%d' % (pos + 1), operand.c_type)
            for pos, operand in enumerate(args)
        ],
    ),
)
```

The structure fields are then copied to the `ParsedInstruction` object attributes `arg1` through `arg6` [src/hermes_dec/parsers/hbc_bytecode_parser.py:231-237]().

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:71-81](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:231-237]()

### Operand Meaning (Semantic Interpretation)

Some operands have **semantic meaning** beyond their raw numeric value. The `OperandMeaning` enum identifies these:

```mermaid
graph LR
    subgraph "Operand Meanings"
        OM1["OperandMeaning.string_id"]
        OM2["OperandMeaning.bigint_id"]
        OM3["OperandMeaning.function_id"]
    end
    
    subgraph "Resolution Process"
        StringID["String ID operand"] --> |"hbc_reader.strings[id]"| StringValue["Actual string value"]
        BigIntID["BigInt ID operand"] --> |"hbc_reader.bigint_values[id]"| BigIntValue["BigInt value"]
        FunctionID["Function ID operand"] --> |"hbc_reader.function_headers[id]"| FunctionHeader["Function metadata"]
    end
    
    OM1 -.->|"Identifies"| StringID
    OM2 -.->|"Identifies"| BigIntID
    OM3 -.->|"Identifies"| FunctionID
```

The `__repr__` method of `ParsedInstruction` uses these meanings to resolve values for display:
- `string_id`: Resolves via `hbc_reader.strings` [src/hermes_dec/parsers/hbc_bytecode_parser.py:78-82]().
- `bigint_id`: Resolves via `hbc_reader.bigint_values` [src/hermes_dec/parsers/hbc_bytecode_parser.py:83-87]().
- `function_id`: Resolves via `hbc_reader.function_headers` [src/hermes_dec/parsers/hbc_bytecode_parser.py:88-103]().

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:75-103](), [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:36-40]()

---

## Special Instruction Handling

### SwitchImm Jump Tables

The `SwitchImm` instruction implements switch statements with a jump table stored separately from the operands. The jump table is read from an aligned offset within the function's bytecode. Each entry is a 4-byte offset relative to the instruction position:

```python
# Implementation in parse_hbc_bytecode
if inst.name == 'SwitchImm':
    result.switch_jump_table = []
    hbc_reader.file_buffer.seek(
        function_header.offset + original_pos + result.arg2
    )
    hbc_reader.align_over_padding()
    for jump_table_entry in range(result.arg4, result.arg5 + 1):
        result.switch_jump_table.append(
            int.from_bytes(hbc_reader.file_buffer.read(4), 'little')
            + original_pos
        )
```

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:244-251]()

### NewArrayWithBuffer and NewObjectWithBuffer

These instructions create arrays/objects from pre-serialized literal data. The `__repr__` method unpacks and displays these literal values using `unpack_slp_array()`:

- **Arrays**: Unpacked from `hbc_reader.arrays` or `hbc_reader.literal_values` (depending on version) [src/hermes_dec/parsers/hbc_bytecode_parser.py:109-119]().
- **Objects**: Unpacked from `object_keys` and `object_values`, or via `object_shape_keys` in newer versions [src/hermes_dec/parsers/hbc_bytecode_parser.py:120-148]().

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:109-148]()

---

## Integration with Decompilation

The parsed instructions are consumed by the decompilation pipeline. In **Pass 1**, `parse_hbc_bytecode` is used to identify jump targets and return anchors to build the Control Flow Graph (CFG):

```python
# From pass1_set_metadata.py
for instruction in parse_hbc_bytecode(
    function_body.function_object, state.hbc_reader
):
    if instruction.inst.name[0] == 'J' or instruction.inst.name.startswith(
        'SaveGenerator'
    ):
        function_body.jump_anchors[instruction.next_pos] = instruction
        function_body.jump_targets.add(
            instruction.original_pos + instruction.arg1
        )
```

**Sources:** [src/hermes_dec/decompilation/pass1_set_metadata.py:47-56]()

---

## Summary

Bytecode instruction parsing converts raw bytes into structured `ParsedInstruction` objects through:

1. **Version-aware instruction definitions** from modules like `hbc95.py`.
2. **Dynamic structure generation** using `ctypes` for operand decoding.
3. **Semantic operand resolution** for strings, functions, and other references via the `HBCReader`.
4. **Special handling** for complex instructions like `SwitchImm` and buffer-based literal creation.

The resulting `ParsedInstruction` objects provide a complete representation of each bytecode instruction, used extensively for disassembly and as the foundation for control flow analysis in the decompiler.

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:1-253](), [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:1-84]()

---

# Page: Regular Expression Bytecode

# Regular Expression Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/regexp_bytecode_parser.py](src/hermes_dec/parsers/regexp_bytecode_parser.py)
- [src/hermes_dec/utils/regex_bytecode_structs_parser.py](src/hermes_dec/utils/regex_bytecode_structs_parser.py)
- [tests/test_regexp_bytecode_parser.py](tests/test_regexp_bytecode_parser.py)

</details>



This page documents the Regular Expression bytecode format used by Hermes, which is separate from the main instruction bytecode covered in [Bytecode Instruction Parsing](4.2). Regular expressions in JavaScript are compiled to their own bytecode format with distinct opcodes and semantics. This page covers the regex bytecode structure, parsing implementation, and decompilation process.

For information about how regex bytecode is stored within HBC files, see [HBCReader and File Structure Parsing](4.1). For the main instruction bytecode format, see [Bytecode Instruction Parsing](4.2).

## Regex Bytecode Format Overview

Hermes compiles JavaScript regular expressions into a compact bytecode format with its own instruction set, completely separate from the main HBC instruction opcodes. Each compiled regex stored in an HBC file consists of a header followed by a sequence of regex-specific opcodes.

The format is defined in the Hermes source repository at `include/hermes/Regex/RegexBytecode.h` and `include/hermes/Regex/RegexOpcodes.def`, with serialization logic in `lib/Support/RegExpSerialization.cpp` [src/hermes_dec/parsers/regexp_bytecode_parser.py:24-33]().

### Regex Bytecode Header

Every compiled regex begins with a 6-byte header structure:

Title: Regex Bytecode Header Layout
```mermaid
graph LR
    subgraph "RegexBytecodeHeader (6 bytes)"
        A["markedCount<br/>(uint16)"]
        B["loopCount<br/>(uint16)"]
        C["syntaxFlags<br/>(uint8)"]
        D["constraints<br/>(uint8)"]
    end
    
    A --> B --> C --> D
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:86-94]()

The header fields serve the following purposes:

| Field | Type | Purpose |
|-------|------|---------|
| `markedCount` | `uint16` | Number of capturing groups in the regex |
| `loopCount` | `uint16` | Number of loop constructs (*, +, {n,m}) |
| `syntaxFlags` | `uint8` | Regex flags (g, i, m, u, s, y, d) as bitfield |
| `constraints` | `uint8` | Optimization hints for the matcher |

Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:86-94]()

### Syntax Flags

The `syntaxFlags` field encodes standard JavaScript regex flags as bit flags:

Title: SyntaxFlags Bitfield Definition
```mermaid
graph TB
    subgraph "SyntaxFlags Bitfield"
        B0["Bit 0: ICASE<br/>Case-insensitive"]
        B1["Bit 1: GLOBAL<br/>Global match"]
        B2["Bit 2: MULTILINE<br/>^ and $ match line breaks"]
        B3["Bit 3: UNICODE<br/>Unicode mode"]
        B4["Bit 4: DOTALL<br/>. matches newline"]
        B5["Bit 5: STICKY<br/>Sticky matching"]
        B6["Bit 6: INDICES<br/>Capture indices"]
    end
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:65-75]()

### Match Constraints

The `constraints` field provides optimization hints to the regex matcher:

| Constraint | Meaning |
|------------|---------|
| `MatchConstraintNonASCII` | Pattern contains characters > 127 |
| `MatchConstraintAnchoredAtStart` | Pattern must match at position 0 |
| `MatchConstraintNonEmpty` | Pattern requires at least 1 character |

Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:77-81]()

## Regex Opcode Set

Regex bytecode uses a completely separate opcode space from HBC instructions. The opcodes represent regex matching primitives:

### Core Matching Opcodes

Title: Regex Primitive Opcodes
```mermaid
graph TB
    subgraph "Character Matching"
        MC8["MatchChar8<br/>Match single byte"]
        MC16["MatchChar16<br/>Match single UTF-16"]
        MNC8["MatchNChar8<br/>Match N bytes"]
        MABI["MatchAnyButNewline<br/>Match . (classic)"]
        MA["MatchAny<br/>Match . (dotall)"]
    end
    
    subgraph "Control Flow"
        ALT["Alternation<br/>Branch point"]
        JMP["Jump32<br/>Unconditional jump"]
        GOAL["Goal<br/>Match success"]
    end
    
    subgraph "Anchors & Boundaries"
        LA["LeftAnchor<br/>Match ^"]
        RA["RightAnchor<br/>Match $"]
        WB["WordBoundary<br/>Match \\b or \\B"]
    end
    
    subgraph "Grouping & Backrefs"
        BMS["BeginMarkedSubexpression<br/>Start capture ("]
        EMS["EndMarkedSubexpression<br/>End capture )"]
        BR["BackRef<br/>Match \\1, \\2, etc."]
    end
    
    subgraph "Quantifiers & Loops"
        BL["BeginLoop<br/>Start {n,m} loop"]
        EL["EndLoop<br/>End loop"]
        W1L["Width1Loop<br/>Optimized loop"]
    end
    
    subgraph "Character Classes"
        BRK["Bracket<br/>Match [abc]"]
        U16BRK["U16Bracket<br/>Unicode [abc]"]
    end
    
    subgraph "Lookaround"
        LKA["Lookaround<br/>(?=...) (?!...)"]
    end
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:101-137]()

### Opcode Evolution Across Versions

The regex opcode set has evolved across Hermes versions:

| Bytecode Version | Additions |
|-----------------|-----------|
| 51-59 | Base opcode set |
| 60 (v0.1.1) | `MatchNChar8`, `MatchNCharICase8` - optimized multi-char matching |
| 66 (v0.3.0) | `U16Bracket`, `U16MatchChar32`, `U16MatchCharICase32`, `U16MatchAnyButNewline` - Unicode support |
| 74 (v0.4.0) | `MatchAny`, `U16MatchAny` - dotall flag support |
| 79 | `BeginLoop` structure change (lookaround handling) |

Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:38-62](), [src/hermes_dec/parsers/regexp_bytecode_parser.py:97-149]()

## Parsing Architecture

The regex bytecode parser is implemented in `regexp_bytecode_parser.py` and operates independently from the main instruction parser. It utilizes `ctypes` structures that were originally scaffolded using a libclang-based tool [src/hermes_dec/utils/regex_bytecode_structs_parser.py:9-19]().

Title: Regex Parsing Pipeline
```mermaid
graph TB
    subgraph "Parser Entry Point"
        PR["parse_regex()<br/>bytecode_version, input_bytes"]
    end
    
    subgraph "Version-Dependent Setup"
        OE["get_opcodes_enum()<br/>Generate opcode enum"]
        VER["bytecode_version"]
    end
    
    subgraph "Parsing Loop"
        RH["Read opcode byte"]
        LU["Lookup opcode in enum"]
        GS["Get structure class<br/>globals()[opcode.name + 'Insn']"]
        RS["Read structure from buffer"]
        SP["Special processing<br/>(Bracket ranges, MatchNChar)"]
    end
    
    subgraph "Output"
        PI["ParsedRegex<br/>header + instructions[]"]
    end
    
    PR --> VER
    VER --> OE
    OE --> RH
    RH --> LU
    LU --> GS
    GS --> RS
    RS --> SP
    SP --> RH
    SP --> PI
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:386-437]()

### Instruction Structure Classes

Each opcode has a corresponding `ctypes.LittleEndianStructure` class defining its binary layout. These were generated based on the Hermes `RegexBytecode.h` headers [src/hermes_dec/utils/regex_bytecode_structs_parser.py:119-162]().

Title: Regex Instruction Structure Mapping
```mermaid
graph LR
    subgraph "No Operands"
        GA["GoalInsn"]
        LA["LeftAnchorInsn"]
        RA["RightAnchorInsn"]
    end
    
    subgraph "Single Character"
        MC8["MatchChar8Insn<br/>c: uint8"]
        MC16["MatchChar16Insn<br/>c: uint16"]
        U16MC32["U16MatchChar32Insn<br/>c: uint32"]
    end
    
    subgraph "Control Flow"
        ALT["AlternationInsn<br/>secondaryBranch: uint32<br/>constraints: 2x uint8"]
        JMP["Jump32Insn<br/>target: uint32"]
    end
    
    subgraph "Complex"
        BRK["BracketInsn<br/>rangeCount: uint32<br/>flags: bitfield<br/>+ BracketRange[] array"]
        MNC["MatchNChar8Insn<br/>charCount: uint8<br/>+ bytes array"]
    end
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:156-351]()

### Special Parsing Cases

Two instruction types require additional parsing beyond their fixed-size structure:

1. **Bracket Instructions** (`Bracket`, `U16Bracket`): After reading the instruction structure, the parser reads `rangeCount` additional range pairs from the buffer [src/hermes_dec/parsers/regexp_bytecode_parser.py:418-425]().
2. **MatchNChar Instructions** (`MatchNChar8`, `MatchNCharICase8`): These instructions are followed by a variable-length byte array of length `charCount` [src/hermes_dec/parsers/regexp_bytecode_parser.py:427-432]().

## Decompilation Process

The `decompile_regex()` function reconstructs the original JavaScript regex pattern from the parsed bytecode.

Title: Regex Decompilation Logic
```mermaid
graph TB
    subgraph "Decompilation Strategy"
        D["decompile_regex()<br/>ParsedRegex"]
    end
    
    subgraph "State Tracking"
        ALT_MAP["secondary_branch_to_alternation_pos"]
        JUMP_MAP["alternation_pos_to_jump_target"]
        LOOP_STK["pending_beginloop_instructions"]
        W1_STK["pending_1width_instructions"]
    end
    
    subgraph "Instruction Processing"
        BMS["BeginMarkedSubexpression<br/>Output '('"]
        EMS["EndMarkedSubexpression<br/>Output ')'"]
        MC["MatchChar*<br/>Output escaped char"]
        BRK["Bracket<br/>Output [ranges]"]
        ALT["Alternation<br/>Track branches, output '(?:'"]
        JMP["Jump32<br/>Output '|'"]
        BL["BeginLoop<br/>Output '(?:', push to stack"]
        EL["EndLoop<br/>Output ')', pop stack, output {n,m}"]
    end
    
    subgraph "Output Construction"
        PAT["Build pattern string"]
        FLAGS["Append flags from header"]
    end
    
    D --> ALT_MAP & JUMP_MAP & LOOP_STK & W1_STK
    ALT_MAP & JUMP_MAP & LOOP_STK & W1_STK --> BMS & EMS & MC & BRK & ALT & JMP & BL & EL
    BMS & EMS & MC & BRK & ALT & JMP & BL & EL --> PAT
    PAT --> FLAGS
```
Sources: [src/hermes_dec/parsers/regexp_bytecode_parser.py:462-622]()

### Character and Range Escaping

Regex decompilation requires careful character escaping. The parser maintains specific maps for metacharacters:
- `REGULAR_ESCAPE_MAP`: Escapes characters like `()[]{}?*+|^$/.` [src/hermes_dec/parsers/regexp_bytecode_parser.py:369-375]().
- `RANGE_ESCAPE_MAP`: Escapes characters specifically inside bracket ranges like `[]-` [src/hermes_dec/parsers/regexp_bytecode_parser.py:377-380]().

### Loop Quantifier Generation

The `loop_ending_to_string()` helper converts loop instruction parameters (`min`, `max`, `greedy`) to standard quantifier syntax (`*`, `+`, `?`, `{n}`, `{n,m}`) [src/hermes_dec/parsers/regexp_bytecode_parser.py:439-454]().

## Testing and Validation

The regex parser is validated against known bytecode sequences to ensure correct escaping and reconstruction. For instance, the parser correctly handles escaped character sequences like `://` and complex combinations like `/^https?:\/\/.*?\//` [tests/test_regexp_bytecode_parser.py:10-23]().

---

# Page: Debug Information Parsing

# Debug Information Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/debug_info_parser.py](src/hermes_dec/parsers/debug_info_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)

</details>



This page documents how `hermes-dec` parses debug information embedded in Hermes bytecode files. Debug information maps bytecode addresses to source code locations (filenames, line numbers, column numbers) and provides scope and variable naming data when available.

## Overview

Debug information in HBC files is optional metadata that preserves the relationship between compiled bytecode and the original JavaScript source code. When present, it enables:

- **Source location mapping**: Correlating bytecode addresses to line and column numbers in source files.
- **Filename tracking**: Identifying which source file(s) contributed to the bytecode.
- **Scope information**: Understanding lexical scope boundaries.
- **Variable naming data**: Recovering original variable names (introduced in bytecode version 91).

Debug information is controlled by the `hasDebugInfo` flag in each function's header [src/hermes_dec/parsers/hbc_file_parser.py:229-231](). The global debug information section is located at the offset specified by `debugInfoOffset` in the file header [src/hermes_dec/parsers/hbc_file_parser.py:236-238]().

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:220-250](), [src/hermes_dec/parsers/debug_info_parser.py:41-57]()

## Debug Information Structure

### File Layout

The debug information section consists of multiple components with version-dependent layouts. The `HBCReader` class manages these components as separate `BytesIO` or list structures [src/hermes_dec/parsers/hbc_file_parser.py:135-142]().

```mermaid
graph TB
    subgraph "HBC File Structure"
        HEADER["BytecodeFileHeader<br/>debugInfoOffset field"]
        FUNCTIONS["Function Headers<br/>hasDebugInfo flags"]
        DEBUGSECTION["Debug Information Section"]
    end
    
    subgraph "Debug Section Components (HBCReader)"
        DEBUGHDR["DebugInfoHeader<br/>filename_count<br/>scope_desc_data_offset<br/>debug_data_size"]
        FILENAMES["debug_string_table<br/>OffsetLengthPair[]"]
        FILENAMESTORAGE["debug_string_storage<br/>Raw string bytes"]
        FILEREGIONS["debug_file_regions<br/>DebugFileRegion[]"]
        SOURCES["sources_data_storage<br/>Variable-length encoded<br/>source location mappings"]
        SCOPEDESC["scope_desc_data_storage<br/>Lexical scope information"]
        TEXTIFIED["textified_data_storage<br/>version >= 91 only"]
        STRINGTABLE["string_table_storage<br/>version >= 91 only"]
    end
    
    subgraph "Per-Function Debug Info"
        FUNCHEADER["Function Header<br/>hasDebugInfo=1"]
        DEBUGOFFSETS["DebugOffsets<br/>source_locations offset<br/>scope_desc_data offset"]
    end
    
    HEADER -->|"points to"| DEBUGSECTION
    FUNCTIONS -->|"references"| DEBUGOFFSETS
    DEBUGSECTION --> DEBUGHDR
    DEBUGHDR --> FILENAMES
    FILENAMES --> FILENAMESTORAGE
    DEBUGHDR --> FILEREGIONS
    DEBUGHDR --> SOURCES
    DEBUGHDR --> SCOPEDESC
    DEBUGHDR --> TEXTIFIED
    DEBUGHDR --> STRINGTABLE
    
    FUNCHEADER --> DEBUGOFFSETS
    DEBUGOFFSETS -->|"offsets into"| SOURCES
    DEBUGOFFSETS -->|"offsets into"| SCOPEDESC
```

**Diagram: Debug Information Section Layout**

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:135-142](), [src/hermes_dec/parsers/hbc_file_parser.py:378-407](), [src/hermes_dec/parsers/hbc_file_parser.py:433-453]()

### Data Structures

#### DebugInfoHeader

The `DebugInfoHeader` describes the layout and size of all debug data components. Its fields vary significantly between bytecode versions [src/hermes_dec/parsers/hbc_file_parser.py:378-407]().

| Field (version < 91) | Type | Description |
|---------------------|------|-------------|
| `filename_count` | `c_uint32` | Number of filename entries |
| `filename_storage_size` | `c_uint32` | Size of filename string storage in bytes |
| `file_region_count` | `c_uint32` | Number of file region mappings |
| `scope_desc_data_offset` | `c_uint32` | Offset to scope descriptor data |
| `debug_data_size` | `c_uint32` | Total size of debug data section |

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:378-393]()

#### DebugFileRegion

Maps bytecode address ranges to source filenames using `from_address` and `filename_id` [src/hermes_dec/parsers/hbc_file_parser.py:409-419]().

#### DebugOffsets

Per-function structure indicating offsets into the debug data for that specific function. In version 91+, it includes `textified_callees` [src/hermes_dec/parsers/hbc_file_parser.py:433-453]().

## Variable-Length Integer Encoding

Debug information uses a variant of SLEB128 (Signed Little Endian Base 128) encoding. The `read_varint` function in `debug_info_parser.py` implements this decoding logic [src/hermes_dec/parsers/debug_info_parser.py:7-38]().

```mermaid
graph LR
    subgraph "read_varint (SLEB128 Decoding)"
        INIT["result = 0<br/>shift = 0"]
        READ["buf.read(1)"]
        EXTRACT["result |= (byte & 0x7F) << shift"]
        SHIFT["shift += 7"]
        CHECK{"byte & 0x80?"}
        SIGNEXT["Sign-extend if<br/>byte & 0x40"]
        RETURN["Return result"]
    end
    
    INIT --> READ
    READ --> EXTRACT
    EXTRACT --> SHIFT
    SHIFT --> CHECK
    CHECK -->|"Yes"| READ
    CHECK -->|"No"| SIGNEXT
    SIGNEXT --> RETURN
```

**Diagram: SLEB128 Variable-Length Integer Decoding**

The function handles sign extension by checking the `0x40` bit of the final byte [src/hermes_dec/parsers/debug_info_parser.py:29-36]().

**Sources:** [src/hermes_dec/parsers/debug_info_parser.py:7-38]()

## Source Location Mappings

Source location data maps bytecode instruction addresses to their original source positions. This data is stored in a compressed, delta-encoded format.

### Parsing Algorithm

The `print_debug_info` function iterates through the debug buffer to reconstruct absolute addresses and line/column numbers from relative deltas [src/hermes_dec/parsers/debug_info_parser.py:41-124]().

1. **Function Header**: Reads `function_index`, `current_line`, and `current_column` [src/hermes_dec/parsers/debug_info_parser.py:44-48]().
2. **Delta Entries**: Loops until `address_delta` is `-1` or `None` [src/hermes_dec/parsers/debug_info_parser.py:59-61]().
3. **Version Specifics**:
   - Versions 94-96 read `scope_address` and `env_register` [src/hermes_dec/parsers/debug_info_parser.py:64-66]().
   - Version 99+ reads `env_idx` [src/hermes_dec/parsers/debug_info_parser.py:67-68]().
4. **Statement Flags**: The `line_delta` field uses its lowest bit as a flag for `statement_delta` [src/hermes_dec/parsers/debug_info_parser.py:75-77]().

```mermaid
graph TD
    subgraph "print_debug_info Logic"
        START["Read function_index, line, column"]
        LOOP["Read address_delta"]
        IS_END{"delta == -1?"}
        READ_DELTAS["Read line_delta, column_delta"]
        STMT_CHECK{"line_delta & 1?"}
        READ_STMT["Read statement_delta"]
        UPDATE["Update current_address, line, column"]
        PRINT["Print mapping entry"]
    end

    START --> LOOP
    LOOP --> IS_END
    IS_END -->|"No"| READ_DELTAS
    READ_DELTAS --> STMT_CHECK
    STMT_CHECK -->|"Yes"| READ_STMT
    STMT_CHECK -->|"No"| UPDATE
    READ_STMT --> UPDATE
    UPDATE --> PRINT
    PRINT --> LOOP
    IS_END -->|"Yes"| START
```

**Diagram: Source Location Delta Decoding**

**Sources:** [src/hermes_dec/parsers/debug_info_parser.py:41-124]()

## Version Evolution

The debug information format has evolved to include more metadata for scoping and environment tracking:

| Bytecode Version | Changes in Debug Info |
|------------------|----------------------|
| **< 91** | Standard line/column mapping. |
| **91** | Added `textified_data_offset` and `string_table_offset` to header [src/hermes_dec/parsers/hbc_file_parser.py:395-400](). |
| **94 - 96** | Added `scope_address` and `env_register` to delta entries [src/hermes_dec/parsers/debug_info_parser.py:64-66](). |
| **99+** | Added `env_idx` (Scope table index) to delta entries [src/hermes_dec/parsers/debug_info_parser.py:67-68](). |

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:383-407](), [src/hermes_dec/parsers/debug_info_parser.py:64-107]()

## Integration in HBCReader

The `HBCReader` class handles the physical reading of these sections from the file buffer [src/hermes_dec/parsers/hbc_file_parser.py:116]().

1. **Header Parsing**: Detects version and selects the correct `DebugInfoHeader` structure [src/hermes_dec/parsers/hbc_file_parser.py:378-407]().
2. **Buffer Management**: Separates the raw debug blob into `sources_data_storage`, `scope_desc_data_storage`, and (if v91+) `textified_data_storage` and `string_table_storage` [src/hermes_dec/parsers/hbc_file_parser.py:139-142]().
3. **Function Mapping**: Associates each function ID with its specific debug offsets [src/hermes_dec/parsers/hbc_file_parser.py:107]().

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:107-142](), [src/hermes_dec/parsers/hbc_file_parser.py:378-453]()

---

# Page: Version-Specific Parser Selection

# Version-Specific Parser Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc51.py](src/hermes_dec/parsers/hbc_opcodes/hbc51.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc84.py](src/hermes_dec/parsers/hbc_opcodes/hbc84.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc98.py](src/hermes_dec/parsers/hbc_opcodes/hbc98.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc99.py](src/hermes_dec/parsers/hbc_opcodes/hbc99.py)

</details>



## Purpose and Scope

This page documents the mechanism by which `hermes-dec` selects the appropriate parser module for a given Hermes bytecode version. When parsing an HBC file, the system must use instruction definitions and builtin function lists that correspond to the specific bytecode format version found in the file header. This page explains the `get_parser()` function, the `parser_module_tbl`, and the fallback logic that enables forward compatibility.

For information about the actual parsing of bytecode instructions using the selected parser, see [Bytecode Instruction Parsing](4.2). For details on how version-specific modules are generated from Hermes source definitions, see [Parser Module Generation](7.2).

## Overview of Version Selection Process

When the `HBCReader` encounters an HBC file, it extracts the bytecode version number from the file header. This version number is then passed to the `get_parser()` function, which returns the appropriate parser module containing instruction definitions, operand types, and builtin function names for that version.

```mermaid
flowchart TD
    HBC["HBC File<br/>(with version number in header)"]
    READER["HBCReader<br/>Extract bytecode_version"]
    GETPARSER["get_parser(bytecode_version)<br/>hbc_bytecode_parser.py:170"]
    LOOKUP["parser_module_tbl lookup<br/>Dict[int, module]"]
    FALLBACK["Fallback Logic<br/>Find largest version <= target"]
    MODULE["Selected Parser Module<br/>(e.g., hbc99, hbc95, hbc92)"]
    WARNING["Warning Messages<br/>Ancient or development versions"]
    
    HBC --> READER
    READER --> GETPARSER
    GETPARSER --> LOOKUP
    LOOKUP -->|"Version in table"| MODULE
    LOOKUP -->|"Version not in table"| FALLBACK
    FALLBACK --> MODULE
    GETPARSER --> WARNING
    MODULE --> PARSE["Parse Instructions<br/>Using module definitions"]
    
    style GETPARSER fill:#e1f5ff
    style MODULE fill:#ffe1e1
```

**Diagram: Version Selection Flow**

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-222]()

## The `get_parser()` Function

The `get_parser()` function is the central dispatch mechanism for version-specific parser selection. It is defined in `hbc_bytecode_parser.py` and serves as the gateway to version-appropriate instruction definitions.

### Function Signature and Location

```python
def get_parser(bytecode_version: int) -> 'module':
```

Location: [src/hermes_dec/parsers/hbc_bytecode_parser.py:170]()

### Implementation Details

The function performs three main operations:

1.  **Module Table Lookup**: Maintains a dictionary mapping bytecode versions to imported parser modules.
2.  **Warning Emission**: Issues warnings for unsupported or experimental versions.
3.  **Fallback Selection**: Uses the closest available parser for versions without explicit support.

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-222]()

## The Parser Module Table

The `parser_module_tbl` dictionary is the core data structure that maps bytecode version numbers to their corresponding parser modules. This table is defined within the `get_parser()` function and contains entries for all supported Hermes bytecode versions.

### Table Structure and Contents

```mermaid
graph TB
    subgraph "parser_module_tbl Dictionary"
        V51["51 → hbc51<br/>(v0.0.1)"]
        V58["58 → hbc58<br/>(v0.0.3)"]
        V72["72 → hbc72<br/>(Post-predefined strings)"]
        V84["84 → hbc84<br/>(v0.8.1)"]
        V92["92 → hbc92<br/>(Reverted changes)"]
        V93["93 → hbc90<br/>(Special case)"]
        V94["94 → hbc92<br/>(Reintroduced)"]
        V99["99 → hbc99<br/>(Latest)"]
        
        DOTS1["..."]
        DOTS2["..."]
    end
    
    subgraph "Parser Modules"
        HBC51["hbc51.py<br/>_opcode_to_instruction<br/>_builtin_function_names"]
        HBC58["hbc58.py"]
        HBC72["hbc72.py"]
        HBC84["hbc84.py"]
        HBC90["hbc90.py"]
        HBC92["hbc92.py"]
        HBC99["hbc99.py"]
    end
    
    V51 --> HBC51
    V58 --> HBC58
    V72 --> HBC72
    V84 --> HBC84
    V92 --> HBC92
    V93 -.->|"Maps to older version"| HBC90
    V94 --> HBC92
    V99 --> HBC99
    
    style V93 fill:#fff4e1
    style V94 fill:#fff4e1
```

**Diagram: Parser Module Table Mappings**

### Version Coverage

The table includes mappings for the following version ranges:

| Version Range | Module Examples | Notes |
|---------------|-----------------|-------|
| 51-71 | `hbc51`, `hbc58`, `hbc62` | Early versions with predefined strings (pre-72) |
| 72-75 | `hbc72`, `hbc73` | Post-predefined string removal (version 72 threshold) |
| 76-91 | `hbc76`, `hbc84`, `hbc90` | Stable development period |
| 92-99 | `hbc92`, `hbc95`, `hbc99` | Recent versions with special version 93/94 handling |

Location: [src/hermes_dec/parsers/hbc_bytecode_parser.py:171-209]()

### Special Version Mappings

Two versions have special handling due to the non-linear evolution of the Hermes Git tree:

*   **Version 93**: Maps to `hbc90` because version 92 changes were reverted.
*   **Version 94**: Maps to `hbc92` because version 92 changes were reintroduced.

Comment from source: [src/hermes_dec/parsers/hbc_bytecode_parser.py:197-202]()
> "The changes introduced in Hermes bytecode version 92 were reverted to the state of version 91 after a few days from their introduction in the Git tree, into a new version 93, and reintroduced in version 94."

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:171-209]()

## Fallback Logic

The fallback mechanism enables `hermes-dec` to handle bytecode versions that haven't introduced parsing changes since the last explicitly supported version. This is critical for forward compatibility with new Hermes releases.

### Fallback Algorithm

```mermaid
flowchart TD
    START["Input: bytecode_version"]
    EXACT{{"bytecode_version<br/>in parser_module_tbl?"}}
    RETURN_EXACT["Return exact match"]
    
    SORT["Sort table keys<br/>in descending order"]
    ITERATE["Iterate through versions<br/>from highest to lowest"]
    CHECK{{"Current version<br/><= bytecode_version?"}}
    FOUND["Found: Use this<br/>parser module"]
    NEXT["Check next<br/>lower version"]
    
    START --> EXACT
    EXACT -->|"Yes"| RETURN_EXACT
    EXACT -->|"No"| SORT
    SORT --> ITERATE
    ITERATE --> CHECK
    CHECK -->|"Yes"| FOUND
    CHECK -->|"No"| NEXT
    NEXT --> ITERATE
    
    style FOUND fill:#e1ffe1
```

**Diagram: Fallback Selection Algorithm**

### Implementation

The fallback logic is implemented as a loop through sorted table keys: [src/hermes_dec/parsers/hbc_bytecode_parser.py:218-221]()

```python
for min_version in reversed(sorted(parser_module_tbl)):
    if bytecode_version >= min_version:
        parser_module = parser_module_tbl[min_version]
        break
```

This approach assumes that bytecode formats are backward-compatible within reason, meaning a newer version without instruction changes can be parsed using the most recent available parser module.

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:218-221]()

## Warning System

The `get_parser()` function includes validation logic that emits warnings for bytecode versions outside the well-supported range.

### Warning Conditions

**Ancient Versions (< 72)**: [src/hermes_dec/parsers/hbc_bytecode_parser.py:211-213]()
```python
if bytecode_version < 72:
    warning('This file uses an ancient Hermes bytecode format, which ' +
            'is not supported.')
```
Versions below 72 used predefined string identifiers. The current codebase does not support this format.

**Development Versions (> 99)**: [src/hermes_dec/parsers/hbc_bytecode_parser.py:214-216]()
```python
elif bytecode_version > 99:
    warning(('Bytecode version %d corresponds to a development or ' +
            'recent version of the Hermes bytecode and is not ' +
            'formally supported by the current tool.') % bytecode_version)
```
Versions above 99 are considered development or unreleased versions. The tool will attempt to parse them using fallback logic, but compatibility is not guaranteed.

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:211-216]()

## Version-Specific Module Structure

Each parser module (e.g., `hbc99.py`, `hbc51.py`) follows a consistent structure and provides the same interface to the parsing system.

### Module Contents

```mermaid
graph LR
    subgraph "Parser Module (e.g., hbc99.py)"
        OPERANDS["OperandType Definitions<br/>Reg8, UInt32, Addr8, etc."]
        INSTRUCTIONS["Instruction Instances<br/>Unreachable, Call, Ret, etc."]
        OPCODE_MAP["_opcode_to_instruction<br/>Dict[int, Instruction]"]
        NAME_MAP["_name_to_instruction<br/>Dict[str, Instruction]"]
        BUILTINS["_builtin_function_names<br/>List[str]"]
    end
    
    DEFCLASSES["def_classes.py<br/>OperandType<br/>Instruction<br/>OperandMeaning"]
    
    OPERANDS -.->|"Uses"| DEFCLASSES
    INSTRUCTIONS -.->|"Uses"| OPERANDS
    INSTRUCTIONS -.->|"Uses"| DEFCLASSES
    OPCODE_MAP -.->|"Built from"| INSTRUCTIONS
    NAME_MAP -.->|"Built from"| INSTRUCTIONS
    
    style OPCODE_MAP fill:#e1f5ff
    style BUILTINS fill:#ffe1e1
```

**Diagram: Parser Module Component Structure**

### Key Module Components

Each version-specific module provides:

1.  **OperandType Definitions**: [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:17-25]()
    *   `Reg8`, `Reg32`: Register operands (8-bit and 32-bit indices).
    *   `UInt8`, `UInt16`, `UInt32`: Unsigned integer operands.
    *   `Addr8`, `Addr32`: Relative address offsets (signed).
    *   `Imm32`: Immediate 32-bit signed integer.
    *   `Double`: Double-precision floating-point.

2.  **Instruction Definitions**: [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:27-147]()
    *   Each instruction is an instance of the `Instruction` class.
    *   Contains opcode number, operand types, and metadata.
    *   Example: `Unreachable = Instruction('Unreachable', 0, [], globals())` [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:27]()

3.  **Operand Meanings**: [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:207-223]()
    *   Some operands have special semantic meanings that are annotated.
    *   `OperandMeaning.string_id`: Operand is an index into the string table.
    *   Example: `DeclareGlobalVar.operands[0].operand_meaning = OperandMeaning.string_id` [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:207]()

Sources: [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-235](), [src/hermes_dec/parsers/hbc_opcodes/hbc51.py:1-235]()

## Integration with HBC Parsing

The selected parser module is used by `ParsedInstruction` to interpret bytecode and provide human-readable annotations.

### Annotation Logic

The `ParsedInstruction.__repr__` method uses the `hbc_reader.parser_module` to identify builtin functions and resolve operand meanings: [src/hermes_dec/parsers/hbc_bytecode_parser.py:60-167]()

*   **Builtin Functions**: Uses `get_builtin_functions(self.hbc_reader.parser_module)` to resolve names for `CallBuiltin` [src/hermes_dec/parsers/hbc_bytecode_parser.py:155-156]().
*   **String IDs**: Resolves `OperandMeaning.string_id` against `hbc_reader.strings` [src/hermes_dec/parsers/hbc_bytecode_parser.py:78-82]().
*   **Function IDs**: Resolves `OperandMeaning.function_id` to function headers [src/hermes_dec/parsers/hbc_bytecode_parser.py:88-103]().

Sources: [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-167]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)

</details>



This document provides a comprehensive overview of the multi-pass decompilation system in `hermes-dec`. The decompilation pipeline transforms Hermes bytecode into readable pseudo-JavaScript through a sequential series of analysis and transformation passes.

For detailed information about the core data structures used throughout the pipeline, see [Core Data Structures](#5.1). For implementation details of individual passes, see sections [Pass 1: Control Flow Analysis](#5.2) through [Pass 4: Closure Variable Naming](#5.5). For information about how the final code is generated and formatted, see [Code Generation and Output](#5.6).

## Pipeline Architecture

The decompilation pipeline is implemented as a four-pass sequential processing system. Each pass takes a `DecompiledFunctionBody` object as input, enriches it with additional information, and passes it to the next stage. The pipeline is coordinated by the `decompile_function()` function in `src/hermes_dec/decompilation/hbc_decompiler.py`, which invokes each pass in sequence [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]().

### Pipeline Passes Overview

```mermaid
graph LR
    INPUT["HBCReader<br/>Parsed Bytecode"]
    INIT["Initialize<br/>DecompiledFunctionBody"]
    
    PASS1["pass1_set_metadata()<br/>Control Flow Analysis"]
    PASS2["pass2_transform_code()<br/>Code Transformation"]
    PASS3["pass3_parse_forin_loops()<br/>Loop Recognition"]
    PASS4["pass4_name_closure_vars()<br/>Variable Naming"]
    OUTPUT["output_code()<br/>Generate Output"]
    
    INPUT --> INIT
    INIT --> PASS1
    PASS1 --> PASS2
    PASS2 --> PASS3
    PASS3 --> PASS4
    PASS4 --> OUTPUT
    
    PASS1 -.->|"Populates:<br/>basic_blocks<br/>jump_targets<br/>exc_handlers"| PASS1
    PASS2 -.->|"Populates:<br/>statements<br/>(List[TokenString])"| PASS2
    PASS3 -.->|"Populates:<br/>nested_frames<br/>Modifies statements"| PASS3
    PASS4 -.->|"Populates:<br/>local_items<br/>Modifies statements"| PASS4
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:65-78](), [src/hermes_dec/decompilation/defs.py:120-154]()

| Pass | Function | Primary Purpose | Key Outputs |
|------|----------|-----------------|-------------|
| **Pass 1** | `pass1_set_metadata()` | Build control flow graph and identify basic blocks | `basic_blocks`, `jump_targets`, `jump_anchors`, `ret_anchors`, exception handler mappings |
| **Pass 2** | `pass2_transform_code()` | Convert bytecode instructions to token representations | `statements` (list of `TokenString` objects) |
| **Pass 3** | `pass3_parse_forin_loops()` | Identify and reconstruct for-in loop patterns | `nested_frames` containing loop boundaries |
| **Pass 4** | `pass4_name_closure_vars()` | Track environments and name closure variables | `local_items` with `Environment` objects, modified `statements` |

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:65-75]()

## Entry Point and State Management

The decompilation process begins with the `do_decompilation()` function [src/hermes_dec/decompilation/hbc_decompiler.py:97-115](), which initializes the global state and orchestrates the decompilation of all functions in the bytecode file.

### Decompilation State Objects

```mermaid
graph TB
    STATE["HermesDecompiler<br/>(Global State)"]
    READER["hbc_reader: HBCReader"]
    FUNCBODY["DecompiledFunctionBody<br/>(Per-Function State)"]
    
    STATE -->|"Contains"| READER
    STATE -->|"Tracks"| CALLDIRECT["calldirect_function_ids: Set[int]"]
    STATE -->|"Maintains"| INDENT["indent_level: int"]
    
    STATE -->|"Passed to"| FUNCBODY
    
    FUNCBODY -->|"References"| FUNCOBJ["function_object<br/>(from HBCReader)"]
    FUNCBODY -->|"Contains"| BLOCKS["basic_blocks: List[BasicBlock]"]
    FUNCBODY -->|"Contains"| STMTS["statements: List[TokenString]"]
    FUNCBODY -->|"Contains"| FRAMES["nested_frames: List[NestedFrame]"]
    FUNCBODY -->|"Contains"| ENVS["local_items: Dict[int, Environment]"]
```

**Sources:** [src/hermes_dec/decompilation/defs.py:22-33](), [src/hermes_dec/decompilation/defs.py:120-154]()

The `HermesDecompiler` class serves as a container for global state shared across all function decompilations [src/hermes_dec/decompilation/defs.py:22-33](). It holds:

- **`hbc_reader`**: The `HBCReader` instance containing the parsed bytecode file.
- **`calldirect_function_ids`**: A set tracking which functions are called via `CallDirect` instructions, requiring decompilation [src/hermes_dec/decompilation/hbc_decompiler.py:104-113]().
- **`indent_level`**: Current indentation level for output formatting [src/hermes_dec/decompilation/defs.py:33]().

The `DecompiledFunctionBody` class represents the state for a single function being decompiled [src/hermes_dec/decompilation/defs.py:120-154](). It accumulates information through the pipeline passes:

- **Metadata**: `function_id`, `function_name`, `function_object`, `is_global`, `is_closure`, `is_async`, `is_generator`.
- **Control Flow**: `basic_blocks`, `jump_anchors`, `jump_targets`, exception handler information.
- **Intermediate Representation**: `statements` (list of `TokenString` objects containing tokens).
- **High-Level Structures**: `nested_frames` for loops, `local_items` for environment tracking.
- **Closure Information**: `parent_environment`, `environment_id`.

**Sources:** [src/hermes_dec/decompilation/defs.py:22-33](), [src/hermes_dec/decompilation/defs.py:120-154]()

## Function Processing Workflow

The `decompile_function()` function orchestrates the complete decompilation of a single function by initializing state, invoking passes, and generating output [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]().

```mermaid
graph TD
    START["decompile_function(state, function_id, **kwargs)"]
    
    INIT["Initialize DecompiledFunctionBody"]
    SETFUNC["Set function_object from HBCReader"]
    SETGLOBAL["Set is_global flag"]
    SETKWARGS["Apply kwargs (is_closure, etc.)"]
    GETEXC["Get exception handlers if present"]
    
    P1["pass1_set_metadata(state, dehydrated)"]
    P2["pass2_transform_code(state, dehydrated)"]
    P3["pass3_parse_forin_loops(state, dehydrated)"]
    P4["pass4_name_closure_vars(state, dehydrated)"]
    
    OUT["dehydrated.output_code(state)"]
    END["Return"]
    
    START --> INIT
    INIT --> SETFUNC
    SETFUNC --> SETGLOBAL
    SETGLOBAL --> SETKWARGS
    SETKWARGS --> GETEXC
    GETEXC --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> OUT
    OUT --> END
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]()

### Initialization Phase

The function begins by creating a `DecompiledFunctionBody` instance and populating it with basic metadata [src/hermes_dec/decompilation/hbc_decompiler.py:41-47]():

```python
dehydrated = DecompiledFunctionBody()
dehydrated.function_id = function_id
dehydrated.function_object = state.hbc_reader.function_headers[function_id]
dehydrated.is_global = (
    function_id == state.hbc_reader.header.globalCodeIndex
)
```

The `**kwargs` parameter allows passing additional context when decompiling nested closures, such as `parent_environment`, `environment_id`, `is_closure`, `is_generator`, and `is_async` flags [src/hermes_dec/decompilation/hbc_decompiler.py:51-52]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:41-62]()

## Pass 1: Control Flow Analysis

The first pass analyzes the bytecode instructions to identify control flow structures and build a control flow graph (CFG) represented as `BasicBlock` objects.

For details, see [Pass 1: Control Flow Analysis](#5.2).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:66](), [src/hermes_dec/decompilation/defs.py:43-101]()

## Pass 2: Code Transformation

Pass 2 iterates through all bytecode instructions and transforms each into a `TokenString` containing a sequence of `Token` objects. This creates an intermediate representation that preserves semantic information.

For details, see [Pass 2: Code Transformation](#5.3).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:69](), [src/hermes_dec/decompilation/defs.py:154]()

## Pass 3: Loop Recognition

Pass 3 identifies for-in loop patterns in the token stream by recognizing the specific instruction sequences (like `GetPNameList` and `GetNextPName`) that the Hermes compiler generates for `for...in` loops.

For details, see [Pass 3: Loop Recognition](#5.4).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:72](), [src/hermes_dec/decompilation/defs.py:152]()

## Pass 4: Closure Variable Naming

Pass 4 tracks environment objects and generates human-readable names for closure-captured variables. It processes environment-related tokens and replaces register-based environment operations with named variable references.

For details, see [Pass 4: Closure Variable Naming](#5.5).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:75](), [src/hermes_dec/decompilation/defs.py:114-118]()

## Output Generation

After all passes complete, `output_code()` generates the final decompiled output by traversing the statement list and rendering tokens to text with appropriate formatting and indentation [src/hermes_dec/decompilation/defs.py:157-211]().

For details, see [Code Generation and Output](#5.6).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:78](), [src/hermes_dec/decompilation/defs.py:157-211]()

## Multi-Function Processing

The complete decompilation process handles multiple functions through the `do_decompilation()` workflow [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]().

```mermaid
graph TD
    START["do_decompilation(state, file_handle)"]
    
    READ["state.hbc_reader.read_whole_file()"]
    
    INIT["Initialize calldirect_function_ids = set()"]
    
    GLOBAL["Decompile global function"]
    
    TRACK["During decompilation:<br/>CallDirect instructions add to<br/>calldirect_function_ids"]
    
    LOOP["For each function_id in<br/>sorted(calldirect_function_ids)"]
    
    DECOMP["decompile_function(state, function_id)"]
    
    START --> READ
    READ --> INIT
    INIT --> GLOBAL
    GLOBAL --> TRACK
    TRACK --> LOOP
    LOOP --> DECOMP
    DECOMP --> LOOP
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]()

The decompilation process:

1. **Parses the entire HBC file** using `HBCReader.read_whole_file()` [src/hermes_dec/decompilation/hbc_decompiler.py:102]().
2. **Decompiles the global function** (specified by `header.globalCodeIndex`) [src/hermes_dec/decompilation/hbc_decompiler.py:106-109]().
3. **Tracks direct calls**: Whenever a `CallDirect` instruction is encountered during Pass 2, the target function ID is added to `state.calldirect_function_ids` [src/hermes_dec/decompilation/hbc_decompiler.py:104]().
4. **Iterates through discovered functions**: After global decompilation, it iterates through `calldirect_function_ids` and decompiles each referenced function [src/hermes_dec/decompilation/hbc_decompiler.py:112-113]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)

</details>



This page documents the fundamental data structures used throughout the decompilation pipeline. These classes and types serve as the intermediate representation that passes through the multi-pass decompilation system, accumulating information and transformation at each stage.

---

## Overview of Data Structure Relationships

The decompilation system uses a hierarchical set of data structures. At the top level, `HermesDecompiler` maintains global state. For each function being decompiled, a `DecompiledFunctionBody` object is created, which contains lists of `BasicBlock` objects (representing control flow), `NestedFrame` objects (representing high-level constructs), and `TokenString` objects (representing statements). Each `TokenString` contains a list of `Token` subclass instances that represent the semantic elements of the decompiled code.

### Entity Relationship Diagram
This diagram maps the natural language concepts of "Functions" and "Statements" to their specific code entities in the `hermes_dec` namespace.

```mermaid
graph TB
    subgraph "Global State [src/hermes_dec/decompilation/defs.py]"
        HD["HermesDecompiler<br/>State container"]
    end
    
    subgraph "Per-Function State [src/hermes_dec/decompilation/defs.py]"
        DFB["DecompiledFunctionBody<br/>Function container"]
        
        BB["BasicBlock<br/>Control flow node"]
        NF["NestedFrame<br/>High-level construct"]
        TS["TokenString<br/>Statement"]
    end
    
    subgraph "Statement Components [src/hermes_dec/decompilation/defs.py]"
        TOK["Token (base class)<br/>Semantic element"]
        
        LHREG["LeftHandRegToken"]
        RHREG["RightHandRegToken"]
        FTIDX["FunctionTableIndex"]
        JUMP["JumpCondition/<br/>JumpNotCondition"]
        ENV["GetEnvironmentToken/<br/>StoreToEnvironment"]
        RAW["RawToken"]
    end
    
    HD -->|"creates/manages"| DFB
    DFB -->|"contains list"| BB
    DFB -->|"contains list"| NF
    DFB -->|"contains list"| TS
    TS -->|"contains list"| TOK
    TOK -->|"subclasses"| LHREG
    TOK -->|"subclasses"| RHREG
    TOK -->|"subclasses"| FTIDX
    TOK -->|"subclasses"| JUMP
    TOK -->|"subclasses"| ENV
    TOK -->|"subclasses"| RAW
```

Sources: [src/hermes_dec/decompilation/defs.py:22-501]()

---

## HermesDecompiler Class

The `HermesDecompiler` class serves as the global state container for the entire process. It is instantiated in the `main` function of the decompiler [src/hermes_dec/decompilation/hbc_decompiler.py:126-128]() and maintains references to parsing infrastructure and tracks global analysis state.

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `input_file` | `str` | Path to the HBC file being decompiled [src/hermes_dec/decompilation/defs.py:23-23]() |
| `output_file` | `Optional[str]` | Path to output file (or None for stdout) [src/hermes_dec/decompilation/defs.py:24-24]() |
| `calldirect_function_ids` | `Set[int]` | Set of function IDs that are directly called (used to distinguish named functions from closures) [src/hermes_dec/decompilation/defs.py:26-26]() |
| `hbc_reader` | `HBCReader` | The parser instance for reading bytecode structures [src/hermes_dec/decompilation/defs.py:28-28]() |
| `indent_level` | `int` | Current indentation level during code output (default: 0) [src/hermes_dec/decompilation/defs.py:33-33]() |

Sources: [src/hermes_dec/decompilation/defs.py:22-34](), [src/hermes_dec/decompilation/hbc_decompiler.py:126-128]()

---

## DecompiledFunctionBody Class

`DecompiledFunctionBody` is the central data structure for representing a single decompiled function. It is initialized in `decompile_function` [src/hermes_dec/decompilation/hbc_decompiler.py:41-47]() and accumulates information through all four decompilation passes.

### Function Metadata

| Attribute | Type | Description |
|-----------|------|-------------|
| `function_id` | `int` | Numeric identifier from the function table [src/hermes_dec/decompilation/defs.py:123-123]() |
| `function_name` | `str` | Function name from string table [src/hermes_dec/decompilation/defs.py:122-122]() |
| `function_object` | `object` | Reference to the HBC function header structure [src/hermes_dec/decompilation/defs.py:124-124]() |
| `is_global` | `bool` | Whether this is the global (entry point) function [src/hermes_dec/decompilation/defs.py:121-121]() |
| `is_closure` | `bool` | Whether this function is a closure/anonymous function [src/hermes_dec/decompilation/defs.py:142-142]() |
| `is_async` | `bool` | Whether this is an async function [src/hermes_dec/decompilation/defs.py:143-143]() |
| `is_generator` | `bool` | Whether this is a generator function [src/hermes_dec/decompilation/defs.py:144-144]() |

### Exception Handling

| Attribute | Type | Description |
|-----------|------|-------------|
| `exc_handlers` | `HBCExceptionHandlerInfo` | Exception handler metadata from HBC file [src/hermes_dec/decompilation/defs.py:125-125]() |
| `try_starts` | `Dict[int, List[str]]` | Mapping of addresses to try block start labels [src/hermes_dec/decompilation/defs.py:127-127]() |
| `try_ends` | `Dict[int, List[str]]` | Mapping of addresses to try block end labels [src/hermes_dec/decompilation/defs.py:128-128]() |
| `catch_targets` | `Dict[int, List[str]]` | Mapping of addresses to catch block labels [src/hermes_dec/decompilation/defs.py:129-129]() |

### Control Flow Tracking

| Attribute | Type | Description |
|-----------|------|-------------|
| `jump_anchors` | `Dict[int, ParsedInstruction]` | Addresses associated with jump/switch/yield instructions [src/hermes_dec/decompilation/defs.py:131-133]() |
| `ret_anchors` | `Dict[int, ParsedInstruction]` | Addresses associated with a return instruction [src/hermes_dec/decompilation/defs.py:134-136]() |
| `throw_anchors` | `Dict[int, ParsedInstruction]` | Addresses associated with a throw instruction [src/hermes_dec/decompilation/defs.py:137-139]() |
| `jump_targets` | `Set[int]` | Set of all jump target addresses [src/hermes_dec/decompilation/defs.py:140-140]() |

### Code Output Method

The `output_code()` method [src/hermes_dec/decompilation/defs.py:157-291]() generates the final decompiled JavaScript-like output. It handles the `for(;;) switch` pattern used for control flow flattening [src/hermes_dec/decompilation/defs.py:202-211]().

Sources: [src/hermes_dec/decompilation/defs.py:120-291](), [src/hermes_dec/decompilation/hbc_decompiler.py:41-78]()

---

## BasicBlock Class

The `BasicBlock` class represents a single basic block in the control flow graph. It defines a sequence of instructions with a single entry and exit point.

### Address Boundaries

| Attribute | Type | Description |
|-----------|------|-------------|
| `start_address` | `int` | Bytecode offset where this block begins [src/hermes_dec/decompilation/defs.py:44-44]() |
| `end_address` | `int` | Bytecode offset where this block ends [src/hermes_dec/decompilation/defs.py:45-45]() |

### Control Flow Classification Flags

The class uses boolean flags to classify the block's behavior:

- `may_be_cycling_anchor`: Indicates the presence of a loop [src/hermes_dec/decompilation/defs.py:51-51]().
- `is_unconditional_return_end`: Block ends with return [src/hermes_dec/decompilation/defs.py:58-58]().
- `is_conditional_jump_anchor`: Block ends with a conditional jump [src/hermes_dec/decompilation/defs.py:68-68]().

### Graph Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `child_nodes` | `List[BasicBlock]` | Successor blocks in control flow [src/hermes_dec/decompilation/defs.py:77-77]() |
| `parent_nodes` | `List[BasicBlock]` | Predecessor blocks in control flow [src/hermes_dec/decompilation/defs.py:78-78]() |

Sources: [src/hermes_dec/decompilation/defs.py:43-101]()

---

## TokenString and Token Type Hierarchy

`TokenString` [src/hermes_dec/decompilation/defs.py:293-296]() is a container for a single statement, consisting of a list of `Token` objects. The `Token` base class [src/hermes_dec/decompilation/defs.py:298-303]() is the parent for all semantic elements.

### Token Hierarchy and Data Flow
This diagram illustrates how bytecode instructions are transformed into a hierarchy of Token objects that eventually produce JavaScript strings.

```mermaid
graph LR
    subgraph "Instruction Parsing [src/hermes_dec/parsers/hbc_bytecode_parser.py]"
        PI["ParsedInstruction"]
    end

    subgraph "Intermediate Representation [src/hermes_dec/decompilation/defs.py]"
        TS["TokenString"]
        T["Token (Base)"]
        
        subgraph "Concrete Tokens"
            LHR["LeftHandRegToken"]
            RHR["RightHandRegToken"]
            FTI["FunctionTableIndex"]
            JC["JumpCondition"]
            ENV["GetEnvironmentToken"]
        end
    end

    subgraph "Output Space"
        JS["JavaScript Output"]
    end

    PI -->|"Pass 2 Transform"| TS
    TS -->|"contains"| T
    T --> LHR
    T --> RHR
    T --> FTI
    T --> JC
    T --> ENV
    
    LHR -->|"__str__()"| JS
    RHR -->|"__str__()"| JS
    FTI -->|"closure_decompile()"| JS
```

### Specialized Tokens

- **`FunctionTableIndex`**: Represents a reference to another function. It includes a `closure_decompile` method [src/hermes_dec/decompilation/defs.py:445-486]() which handles recursive decompilation of closures and generators.
- **`LeftHandRegToken` / `RightHandRegToken`**: Represent register assignments (`r0 = ...`) and reads [src/hermes_dec/decompilation/defs.py:329-333, 367-371]().
- **`StoreToEnvironment`**: Tracks variable storage in closure environments [src/hermes_dec/decompilation/defs.py:402-405]().

Sources: [src/hermes_dec/decompilation/defs.py:293-501]()

---

## Data Flow Through Decompilation Passes

The following diagram shows how the core data structures are created and populated through the pipeline defined in `decompile_function` [src/hermes_dec/decompilation/hbc_decompiler.py:39-95]().

```mermaid
graph LR
    subgraph "Initialization"
        START["decompile_function()"]
        CREATE["Create DecompiledFunctionBody"]
    end
    
    subgraph "Pass 1: Metadata"
        P1["pass1_set_metadata()"]
        P1BB["Populate basic_blocks[]"]
    end
    
    subgraph "Pass 2: Transformation"
        P2["pass2_transform_code()"]
        P2TS["Create TokenString & Tokens"]
    end
    
    subgraph "Pass 3: Loops"
        P3["pass3_parse_forin_loops()"]
        P3NF["Create NestedFrame"]
    end
    
    subgraph "Pass 4: Naming"
        P4["pass4_name_closure_vars()"]
        P4ENV["Populate Environment"]
    end
    
    subgraph "Output"
        OUT["output_code()"]
    end
    
    START --> CREATE
    CREATE --> P1
    P1 --> P1BB
    P1BB --> P2
    P2 --> P2TS
    P2TS --> P3
    P3 --> P3NF
    P3NF --> P4
    P4 --> P4ENV
    P4ENV --> OUT
```

Sources: [src/hermes_dec/decompilation/hbc_decompiler.py:39-95](), [src/hermes_dec/decompilation/defs.py:157-291]()

---

# Page: Pass 1: Control Flow Analysis

# Pass 1: Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/pass1_set_metadata.py](src/hermes_dec/decompilation/pass1_set_metadata.py)
- [src/hermes_dec/decompilation/pass3_parse_forin_loops.py](src/hermes_dec/decompilation/pass3_parse_forin_loops.py)
- [src/hermes_dec/parsers/hbc_opcodes/def_classes.py](src/hermes_dec/parsers/hbc_opcodes/def_classes.py)

</details>



## Purpose and Scope

Pass 1 is the first stage of the decompilation pipeline, responsible for analyzing control flow structures in Hermes bytecode and building a Control Flow Graph (CFG). This pass identifies basic blocks, jump targets, exception handlers, and constructs the graph relationships that subsequent passes will use to transform bytecode into higher-level constructs.

This page documents the `pass1_set_metadata` function and the `BasicBlock` data structures it creates. For information about how bytecode is transformed into tokens, see [Pass 2: Code Transformation](). For details on the overall pipeline architecture, see [Decompilation Pipeline]().

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:15-168](), [src/hermes_dec/decompilation/defs.py:38-143]()

## Overview of Pass 1 Execution

The `pass1_set_metadata` function takes a `HermesDecompiler` state object and a `DecompiledFunctionBody` instance, then populates the function body with control flow metadata and a graph of basic blocks.

```mermaid
graph TD
    Input["pass1_set_metadata(state, function_body)"]
    
    Step1["Initialize Metadata<br/>function_name, nested_frames<br/>ret_anchors, throw_anchors<br/>jump_anchors, jump_targets"]
    
    Step2["Process Exception Handlers<br/>try_starts, try_ends<br/>catch_targets dictionaries"]
    
    Step3["Parse Bytecode Instructions<br/>Identify control flow ops:<br/>Jump, Switch, Yield, Ret, Throw"]
    
    Step4["Determine Basic Block Boundaries<br/>Union of all control flow points"]
    
    Step5["Create BasicBlock Objects<br/>Set start/end addresses<br/>Set anchor flags"]
    
    Step6["Link BasicBlock Graph<br/>child_nodes, parent_nodes<br/>error_handling edges"]
    
    Output["function_body.basic_blocks populated<br/>CFG ready for Pass 2"]
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Output
```

**Diagram: Pass 1 Execution Flow**

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:15-188]()

## Data Structures

### DecompiledFunctionBody Metadata

Pass 1 initializes and populates several attributes on the `DecompiledFunctionBody` object:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `function_name` | `str` | Function name from string table |
| `nested_frames` | `List[NestedFrame]` | Initialized empty, used in Pass 3 |
| `ret_anchors` | `Dict[int, ParsedInstruction]` | Maps unreachable addresses after Ret instructions |
| `throw_anchors` | `Dict[int, ParsedInstruction]` | Maps unreachable addresses after Throw instructions |
| `jump_anchors` | `Dict[int, ParsedInstruction]` | Maps next addresses of Jump/Switch/Yield instructions |
| `jump_targets` | `Set[int]` | All addresses that are targets of jumps |
| `try_starts` | `Dict[int, List[str]]` | Exception handler start boundaries with labels |
| `try_ends` | `Dict[int, List[str]]` | Exception handler end boundaries with labels |
| `catch_targets` | `Dict[int, List[str]]` | Exception handler catch entry points with labels |
| `basic_blocks` | `List[BasicBlock]` | Ordered list of basic blocks forming the CFG |

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:19-71]()

### BasicBlock Structure

The `BasicBlock` class represents a contiguous sequence of bytecode instructions with a single entry point and single exit point:

```mermaid
classDiagram
    class BasicBlock {
        +int start_address
        +int end_address
        +bool may_be_cycling_anchor
        +bool may_be_cycling_target
        +bool is_unconditional_throw_anchor
        +bool is_unconditional_return_end
        +bool is_unconditional_jump_anchor
        +bool is_yield_action_anchor
        +bool is_conditional_jump_anchor
        +bool if_switch_action_anchor
        +Optional[ParsedInstruction] anchor_instruction
        +Optional[List[int]] jump_targets_for_anchor
        +List[BasicBlock] child_nodes
        +List[BasicBlock] parent_nodes
        +List[BasicBlock] error_handling_child_nodes
        +List[BasicBlock] error_handling_parent_nodes
        +bool stay_visible
    }
```

**Diagram: BasicBlock Class Structure**

The flags on `BasicBlock` categorize how control flow exits from the block:

- **Terminating blocks**: `is_unconditional_return_end`, `is_unconditional_throw_anchor`
- **Transfer blocks**: `is_unconditional_jump_anchor`, `is_yield_action_anchor`
- **Branching blocks**: `is_conditional_jump_anchor`, `if_switch_action_anchor`

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:104-164]()

## Exception Handler Processing

Pass 1 processes exception handlers early to record their boundaries as basic block delimiters.

```mermaid
graph LR
    Input["function_body.exc_handlers<br/>from HBCReader"]
    
    Process["For each handler:<br/>handler.start → try_starts<br/>handler.end → try_ends<br/>handler.target → catch_targets"]
    
    Labels["Labels like:<br/>'try_start_0'<br/>'try_end0'<br/>'catch_target0'"]
    
    Output["Dictionaries populated:<br/>try_starts, try_ends<br/>catch_targets"]
    
    Input --> Process
    Process --> Labels
    Labels --> Output
```

**Diagram: Exception Handler Boundary Recording**

The function checks if `function_body.function_object.hasExceptionHandler` is true, then iterates through handlers. Each handler has three boundary addresses: `start`, `end`, and `target`.

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:33-43]()

## Control Flow Instruction Identification

Pass 1 parses all bytecode instructions for the function to identify control flow operations using `parse_hbc_bytecode`:

```mermaid
graph TD
    Start["parse_hbc_bytecode(function_object, hbc_reader)"]
    
    CheckInst{"Instruction type?"}
    
    Jump["Jump-like:<br/>name[0] == 'J' or<br/>SaveGenerator*"]
    JumpAction["jump_anchors[next_pos] = inst<br/>jump_targets.add(original_pos + arg1)"]
    
    Switch["SwitchImm"]
    SwitchAction["jump_anchors[next_pos] = inst<br/>jump_targets.add(original_pos + arg3)<br/>jump_targets.add(all switch_jump_table entries)"]
    
    Ret["Ret"]
    RetAction["ret_anchors[next_pos] = inst"]
    
    Throw["Throw"]
    ThrowAction["throw_anchors[next_pos] = inst"]
    
    Other["Other instruction"]
    Continue["Continue to next"]
    
    Start --> CheckInst
    CheckInst --> Jump
    CheckInst --> Switch
    CheckInst --> Ret
    CheckInst --> Throw
    CheckInst --> Other
    
    Jump --> JumpAction
    Switch --> SwitchAction
    Ret --> RetAction
    Throw --> ThrowAction
    Other --> Continue
    
    JumpAction --> Continue
    SwitchAction --> Continue
    RetAction --> Continue
    ThrowAction --> Continue
```

**Diagram: Control Flow Instruction Classification**

The key insight is that control flow instructions create basic block boundaries at their `next_pos` (the address after them) and at their target addresses.

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:47-71]()

## Basic Block Boundary Determination

Basic block boundaries are computed as the union of all addresses where control flow can change:

```python
basic_block_boundaries = (
    {0}
    | function_body.try_starts.keys()
    | function_body.try_ends.keys()
    | function_body.catch_targets.keys()
    | function_body.jump_anchors.keys()
    | function_body.ret_anchors.keys()
    | function_body.throw_anchors.keys()
    | function_body.jump_targets
)
```

This creates boundaries at:

| Boundary Type | Source | Reason |
|--------------|--------|---------|
| Address 0 | Hardcoded | Function entry point |
| `try_starts.keys()` | Exception handlers | Try block begins |
| `try_ends.keys()` | Exception handlers | Try block ends |
| `catch_targets.keys()` | Exception handlers | Catch handler entry |
| `jump_anchors.keys()` | Jump/Switch/Yield | After control transfer |
| `ret_anchors.keys()` | Ret instructions | After return |
| `throw_anchors.keys()` | Throw instructions | After throw |
| `jump_targets` | Jump/Switch/Yield | Target of control transfer |

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:82-91]()

## Basic Block Creation

Once boundaries are determined, Pass 1 creates `BasicBlock` objects for each contiguous range:

```mermaid
graph TD
    Input["Sorted basic_block_boundaries"]
    
    Init["basic_block_start = 0<br/>may_have_fallen_through = False"]
    
    Loop["For each boundary in sorted order"]
    
    Create["Create BasicBlock:<br/>start_address = basic_block_start<br/>end_address = current_boundary"]
    
    CheckAnchor{"Check anchor<br/>at end address"}
    
    RetAnchor["Set is_unconditional_return_end<br/>may_have_fallen_through = False"]
    
    ThrowAnchor["Set is_unconditional_throw_anchor<br/>may_have_fallen_through = False"]
    
    JumpAnchor["Classify jump type:<br/>Jmp* → is_unconditional_jump_anchor<br/>J* → is_conditional_jump_anchor<br/>SwitchImm → if_switch_action_anchor<br/>SaveGenerator* → is_yield_action_anchor"]
    
    LinkFallThrough{"may_have_fallen_through?"}
    
    LinkPrev["Link to previous block:<br/>basic_block.parent_nodes.append(prev)<br/>prev.child_nodes.append(basic_block)"]
    
    Append["Append to basic_blocks list"]
    
    Next["basic_block_start = current_boundary"]
    
    Input --> Init
    Init --> Loop
    Loop --> Create
    Create --> LinkFallThrough
    LinkFallThrough -->|Yes| LinkPrev
    LinkFallThrough -->|No| CheckAnchor
    LinkPrev --> CheckAnchor
    CheckAnchor -->|ret_anchors| RetAnchor
    CheckAnchor -->|throw_anchors| ThrowAnchor
    CheckAnchor -->|jump_anchors| JumpAnchor
    CheckAnchor -->|None| Append
    RetAnchor --> Append
    ThrowAnchor --> Append
    JumpAnchor --> Append
    Append --> Next
    Next --> Loop
```

**Diagram: Basic Block Creation Loop**

The `may_have_fallen_through` variable tracks whether the previous block can fall through to the current block. It's set to `False` after unconditional jumps, returns, and throws.

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:101-166]()

## Control Flow Graph Construction

After creating all basic blocks, Pass 1 links them into a graph structure:

### Normal Control Flow Edges

```mermaid
graph LR
    subgraph "Jump Target Linking"
        Block1["BasicBlock with<br/>jump_targets_for_anchor"]
        Target1["start_to_basic_block[target1]"]
        Target2["start_to_basic_block[target2]"]
        
        Block1 -->|"child_nodes"| Target1
        Block1 -->|"child_nodes"| Target2
        Target1 -->|"parent_nodes"| Block1
        Target2 -->|"parent_nodes"| Block1
    end
```

**Diagram: Jump-Based Control Flow Linking**

For each basic block with `jump_targets_for_anchor` set, the code:
1. Looks up the `BasicBlock` at each jump target address using `start_to_basic_block` dictionary.
2. Adds the target block to the current block's `child_nodes` list.
3. Adds the current block to the target block's `parent_nodes` list.

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:168-179]()

### Exception Handling Edges

Pass 1 iterates through `error_handlers` and checks if any `BasicBlock` falls within the range of a try block. If so, it links the block to the catch target block via `error_handling_child_nodes`.

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:183-188]()

## Anchor Instructions and Classification

Each basic block may have an `anchor_instruction` that defines how control flow exits the block:

| Instruction Pattern | Block Flag Set | `jump_targets_for_anchor` | Fall-Through? |
|---------------------|----------------|---------------------------|---------------|
| `Jmp`, `JmpLong` | `is_unconditional_jump_anchor` | `[original_pos + arg1]` | No |
| `SwitchImm` | `if_switch_action_anchor` | `[original_pos + arg3, *switch_jump_table]` | No |
| `SaveGenerator*` | `is_yield_action_anchor` | `[original_pos + arg1]` | Yes |
| `J*` (other) | `is_conditional_jump_anchor` | `[original_pos + arg1]` | Yes |
| `Ret` | `is_unconditional_return_end` | None | No |
| `Throw` | `is_unconditional_throw_anchor` | None | No |

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:121-162]()

## Integration with Decompilation Pipeline

Pass 1 is the entry point for structural analysis. It populates the `DecompiledFunctionBody` with the initial CFG which is subsequently refined by other passes.

```mermaid
graph LR
    P1["Pass 1: Control Flow Analysis"]
    P2["Pass 2: Code Transformation"]
    P3["Pass 3: Loop Recognition"]
    
    P1 -->|"BasicBlock Graph"| P2
    P2 -->|"Statements & Frames"| P3
```

**Diagram: Pass 1 in the Pipeline Context**

Sources: [src/hermes_dec/decompilation/pass1_set_metadata.py:15-17](), [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:34-36]()

---

# Page: Pass 2: Code Transformation

# Pass 2: Code Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/pass2_transform_code.py](src/hermes_dec/decompilation/pass2_transform_code.py)
- [src/hermes_dec/parsers/serialized_literal_parser.py](src/hermes_dec/parsers/serialized_literal_parser.py)

</details>



## Purpose and Scope

Pass 2 is the second stage of the `hermes-dec` decompilation pipeline, responsible for transforming raw bytecode instructions into an intermediate token-based representation. This pass converts each parsed bytecode instruction into a `TokenString` object containing a sequence of tokens that represent the decompiled code structure. This stage acts as the bridge between the raw `ParsedInstruction` objects and the high-level JavaScript constructs reconstructed in later passes.

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:1-900](), [src/hermes_dec/decompilation/defs.py:1-50]()

## Function Entry Point

The `pass2_transform_code` function is the main entry point for Pass 2. It accepts a `HermesDecompiler` state object and a `DecompiledFunctionBody` instance. It iterates through all bytecode instructions for the function using `parse_hbc_bytecode` and populates the `function_body.statements` list with `TokenString` objects.

**Function Signature:**
[src/hermes_dec/decompilation/pass2_transform_code.py:52-54]()
```python
def pass2_transform_code(state: HermesDecompiler, function_body: DecompiledFunctionBody)
```

The function initializes `function_body.statements` as an empty list and appends one `TokenString` per instruction. Each `TokenString` contains a list of token objects (e.g., `LHRT`, `AT`, `RT`) and a reference to the original assembly instruction in the `assembly` attribute.

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:52-105]()

## Instruction Processing Loop

The core of Pass 2 is a large conditional structure that maps Hermes opcodes to JavaScript-like token sequences.

### System Entity Mapping
The following diagram bridges the "Natural Language" concepts of JavaScript operations to the specific "Code Entities" used in the transformation logic.

```mermaid
graph TD
    subgraph "Instruction Parsing"
        INST["parse_hbc_bytecode()"]
        OP_EXT["getattr(instruction, 'argN')"]
    end

    subgraph "Transformation Logic (pass2_transform_code.py)"
        MATCH{"instruction.inst.name"}
        
        subgraph "Token Generation"
            TS["TokenString (TS)"]
            LHRT["LeftHandRegToken"]
            RHRT["RightHandRegToken"]
            AT["AssignmentToken"]
            RT["RawToken"]
        end
    end

    INST --> OP_EXT
    OP_EXT --> MATCH
    MATCH -->|"Add"| TS_ADD["TS([LHRT, AT, RHRT, RT(' + '), RHRT])"]
    MATCH -->|"Call"| TS_CALL["TS([LHRT, AT, RHRT, RT('['), ...])"]
    MATCH -->|"GetById"| TS_GBI["TS([LHRT, AT, RHRT, DAT, RT(string)])"]
    
    TS_ADD -.-> TS
    TS_CALL -.-> TS
    TS_GBI -.-> TS
```
Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:105-119](), [src/hermes_dec/decompilation/pass2_transform_code.py:180-204]()

## Token Type Aliases

To maintain brevity in the extensive instruction mapping, the function defines several local aliases for classes imported from `hermes_dec.decompilation.defs`.

| Alias | Class | Purpose |
| :--- | :--- | :--- |
| `TS` | `TokenString` | Container for a line of code tokens |
| `LHRT` | `LeftHandRegToken` | Destination register (e.g., `r0 = ...`) |
| `RHRT` | `RightHandRegToken` | Source register reference |
| `AT` | `AssignmentToken` | The `=` operator |
| `RT` | `RawToken` | Literal strings or operators (e.g., ` + `, ` / `) |
| `DAT` | `DotAccessorToken` | The `.` operator for property access |
| `FTI` | `FunctionTableIndex` | Reference to another function/closure |
| `JC` / `JNC` | `JumpCondition` / `JumpNotCondition` | Control flow markers for jumps |

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:56-100]()

## Instruction Categories

### Arithmetic and Bitwise
Standard binary operations are converted into a three-token pattern: `DestReg = LeftReg OP RightReg`.

*   **Standard Ops**: `Add`, `Sub`, `Mul`, `Div`, `Mod`, `BitAnd`, `BitOr`, `BitXor`, `LShift`, `RShift`, `URshift`. [src/hermes_dec/decompilation/pass2_transform_code.py:113-172]()
*   **Unary Ops**: `BitNot` (`~`), `Negate` (`-`). [src/hermes_dec/decompilation/pass2_transform_code.py:152-158](), [src/hermes_dec/decompilation/pass2_transform_code.py:539-541]()
*   **Pseudo-Instructions**: `Add32`, `Sub32`, `Mul32` are rendered as `__uasm` calls (e.g., `__uasm.add32(op2, op3)`). [src/hermes_dec/decompilation/pass2_transform_code.py:120-135]()

### Function Calls
Calls are complex because Hermes uses different conventions for argument passing depending on the call variant.

```mermaid
graph LR
    subgraph "Call Types"
        C_VAR["Call / CallLong"]
        C_FIXED["Call1 / Call2 / Call3 / Call4"]
        C_DIR["CallDirect"]
    end

    subgraph "Logic in pass2_transform_code.py"
        ARG_CALC["Calculate frame offset:<br/>frameSize - 7 - op3"]
        BIND_TOK["BindToken (BIND)"]
        FTI_TOK["FunctionTableIndex (FTI)"]
    end

    C_VAR --> ARG_CALC
    C_FIXED --> BIND_TOK
    C_DIR --> FTI_TOK
```

*   **Variadic Calls**: `Call` and `CallLong` calculate arguments relative to the `frameSize` of the `function_header`. Arguments are pulled from the stack frame registers. [src/hermes_dec/decompilation/pass2_transform_code.py:180-204]()
*   **Fixed Calls**: `Call1`-`Call4` use specific registers passed as operands `op4`, `op5`, `op6`. [src/hermes_dec/decompilation/pass2_transform_code.py:205-222]()
*   **Direct Calls**: `CallDirect` uses a `FunctionTableIndex` to point directly to a function in the HBC function table. [src/hermes_dec/decompilation/pass2_transform_code.py:223-245]()

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:180-245]()

### Object and Array Initialization
Pass 2 handles literal initialization by interacting with the `SerializedLiteralParser` (SLP).

*   **NewObjectWithBuffer**: Uses `unpack_slp_array` to extract keys and values from the HBC `object_keys` and `object_values` buffers. [src/hermes_dec/decompilation/pass2_transform_code.py:566-583]()
*   **NewArrayWithBuffer**: Similar to objects, it unpacks values from the `arrays` buffer using the provided index (`op4`) and count (`op3`). [src/hermes_dec/decompilation/pass2_transform_code.py:553-565]()

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:553-583](), [src/hermes_dec/parsers/serialized_literal_parser.py:97-136]()

### Environment and Scoping
Instructions that manage closures and scoped variables use specialized tokens:
*   **GetEnvironment**: Uses `GetEnvironmentToken` to track the environment register and its depth. [src/hermes_dec/decompilation/pass2_transform_code.py:277-278]()
*   **LoadFromEnvironment / StoreToEnvironment**: Use `LFET` and `STE` tokens. These are later resolved to actual variable names in Pass 4. [src/hermes_dec/decompilation/pass2_transform_code.py:488-490](), [src/hermes_dec/decompilation/pass2_transform_code.py:657-659]()

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:277-278](), [src/hermes_dec/decompilation/pass2_transform_code.py:488-490](), [src/hermes_dec/decompilation/pass2_transform_code.py:657-659]()

### Control Flow (Jumps)
Jumps are converted into `JumpCondition` (`JC`) or `JumpNotCondition` (`JNC`) tokens.
*   **Forward Jumps (`op1 > 0`)**: Usually converted to `JNC` (Jump if Not Condition) to facilitate `if(...) { ... }` reconstruction. [src/hermes_dec/decompilation/pass2_transform_code.py:341-347]()
*   **Backward Jumps (`op1 <= 0`)**: Usually converted to `JC` (Jump if Condition) to facilitate loop reconstruction. [src/hermes_dec/decompilation/pass2_transform_code.py:348-354]()

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:341-431]()

## Special Handling: Regular Expressions
The `CreateRegExp` instruction requires escaping characters that are valid in Hermes strings but invalid in JavaScript regex literals (like `/`). It uses the string table to retrieve the pattern (`op2`) and flags (`op3`).

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:173-188]()

## Unsupported Opcodes
If an instruction name is not recognized in the `if/elif` chain, it is appended as a comment:
```python
lines.append(TS([RT('// Unsupported instruction: %r' % instruction)], assembly=[instruction]))
```
Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:892-894]()

---

# Page: Pass 3: Loop Recognition

# Pass 3: Loop Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/pass1_set_metadata.py](src/hermes_dec/decompilation/pass1_set_metadata.py)
- [src/hermes_dec/decompilation/pass3_parse_forin_loops.py](src/hermes_dec/decompilation/pass3_parse_forin_loops.py)
- [src/hermes_dec/parsers/hbc_opcodes/def_classes.py](src/hermes_dec/parsers/hbc_opcodes/def_classes.py)

</details>



## Purpose and Scope

Pass 3 identifies and reconstructs high-level `for...in` loop patterns from bytecode instructions. This pass operates on the token-based intermediate representation produced by Pass 2 and creates `NestedFrame` structures that define loop boundaries for proper code generation in the output phase.

The implementation is contained within `pass3_parse_forin_loops` and specifically targets the `GetPNameList` and `GetNextPName` instruction sequences generated by the Hermes compiler for property iteration.

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:34-36](), [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:57-60]()

## For...In Loop Compilation in Hermes

The Hermes bytecode compiler translates JavaScript `for...in` loops into a specific instruction sequence. Pass 3 recognizes these patterns by looking for specific Token types mapped from the original opcodes:

| Hermes Instruction | Token Representation | Purpose |
|-------------------|---------------------|---------|
| `GetPNameList` | `ForInLoopInit` (FILI) | Initialize iteration over object properties |
| `GetNextPName` | `ForInLoopNextIter` (FILNI) | Get the next property name in iteration |
| Conditional jumps | `JumpNotCondition` (JNC) | Forward jumps used for loop exit |
| Conditional jumps | `JumpCondition` (JC) | Backward jumps used for iteration |

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:38-55](), [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:61-75]()

## Pass Execution Flow

The following diagram illustrates how `pass3_parse_forin_loops` processes the `DecompiledFunctionBody` statements to identify loop structures.

```mermaid
graph TB
    Input["DecompiledFunctionBody.statements"]
    Scan["Scan for ForInLoopInit (FILI)"]
    FindNext["Locate matching ForInLoopNextIter (FILNI)"]
    CalcBounds["Calculate loop boundaries:<br/>begin_address & end_address"]
    ValidateJumps{"Validate jump types<br/>(JC vs JNC)"}
    CheckEdge{"Check for<br/>orphan blocks?"}
    CreateFrame["Create NestedFrame object<br/>in function_body.nested_frames"]
    RewriteTokens["Rewrite tokens to<br/>'for (reg in reg)' syntax"]
    ClearJumps["Clear original jump tokens<br/>from statements"]
    Continue["Continue to next statement"]
    Output["Updated DecompiledFunctionBody"]
    
    Input --> Scan
    Scan --> FindNext
    FindNext --> CalcBounds
    CalcBounds --> ValidateJumps
    ValidateJumps -->|"JNC/JNC (Standard)"| CheckEdge
    ValidateJumps -->|"JC/JC (Nested)"| Continue
    CheckEdge -->|"No conflicts"| CreateFrame
    CheckEdge -->|"Orphan detected"| Continue
    CreateFrame --> RewriteTokens
    RewriteTokens --> ClearJumps
    ClearJumps --> Continue
    Continue --> Scan
    Scan -->|"EOF"| Output
```

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:34-164]()

## Token Recognition Algorithm

The pass iterates through `function_body.statements`, searching for the characteristic pattern of a `for...in` loop:

1.  **Seek Initialization**: It looks for a statement where `tokens[0]` is an instance of `ForInLoopInit` (FILI) [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:61-63]().
2.  **Seek Iteration Step**: It searches forward in the statement list for the first occurrence of `ForInLoopNextIter` (FILNI) [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:66-74]().
3.  **Determine Entry**: The `begin_address` is defined as the address of the instruction immediately following the loop initialization and its associated conditional jump [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:77-79]().

### Loop Boundary and Jump Logic

The logic differentiates between standard loops and potential nested structures based on whether the control flow uses forward (`JumpNotCondition`) or backward (`JumpCondition`) jumps.

```mermaid
graph LR
    subgraph "Standard Loop Pattern"
        FILI["ForInLoopInit"] --> JNC1["JumpNotCondition (Exit)"]
        JNC1 --> Body["Loop Body Statements"]
        Body --> FILNI["ForInLoopNextIter"]
        FILNI --> JNC2["JumpNotCondition (Repeat)"]
    end
    
    subgraph "Entity Mapping"
        FILI -.->|"Maps to"| GPNL["GetPNameList"]
        FILNI -.->|"Maps to"| GPN["GetNextPName"]
        JNC1 -.->|"Target"| EndAddr["end_address"]
    end
```

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:124-133]()

## Edge Case: Orphan Basic Blocks

A conservative check is performed to ensure that the loop reconstruction doesn't "swallow" unrelated code. If the target addresses of the two conditional jumps (`boundary_1` and `boundary_2`) differ, the pass scans the range between them. If any instructions are found in this "orphan" range, the `for...in` reconstruction is aborted for that specific instance.

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:129-146]()

## Token Rewriting and Structural Update

Once a loop is successfully identified:
1.  **NestedFrame Creation**: A `NestedFrame(begin_address, end_address)` is appended to `function_body.nested_frames`. This is used by the code generator to handle indentation and curly braces [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:148-150]().
2.  **Statement Transformation**: The original `ForInLoopInit` statement is rewritten into a high-level `for` token sequence [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:152-159]():
    *   `RT('for')`
    *   `LPT()` (Left Parenthesis)
    *   `LHRT(...)` (The register receiving the property name)
    *   `RT(' in ')`
    *   `RHRT(...)` (The register containing the object being iterated)
    *   `RPT()` (Right Parenthesis)
3.  **Cleanup**: The tokens for the matching `FILNI` and the two associated jump instructions are cleared (set to an empty list) to prevent them from appearing in the final source output [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:160-162]().

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:148-164]()

## Limitations

*   **Nested Loops**: The current implementation contains logic for handling nested loops (where `JC` tokens are present), but this logic is currently commented out/disabled as it "does not always work" [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:81-115]().
*   **Variable Naming**: At this stage, the loop still uses register identifiers (e.g., `r1`). Final variable naming is handled in later passes.

**Sources:** [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:91](), [src/hermes_dec/decompilation/pass3_parse_forin_loops.py:155-157]()

---

# Page: Pass 4: Closure Variable Naming

# Pass 4: Closure Variable Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/pass4_name_closure_vars.py](src/hermes_dec/decompilation/pass4_name_closure_vars.py)
- [src/hermes_dec/utils/original_function_builtins_c_src/Builtins-hbc96.def](src/hermes_dec/utils/original_function_builtins_c_src/Builtins-hbc96.def)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc96.h](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc96.h)

</details>



## Purpose and Scope

Pass 4 transforms Hermes bytecode environment operations into readable variable declarations and references. When JavaScript closures capture variables from outer scopes, Hermes bytecode represents these using explicit environment objects and environment access instructions. This pass tracks the environment hierarchy, assigns meaningful names to closure-captured variables, and replaces low-level environment operations with standard variable syntax.

This pass processes the `TokenString` objects generated by Pass 2 (see [5.3]()) and operates after Pass 3 (see [5.4]()) has identified loop structures. The resulting named variables are then formatted into decompiled output by the code generation stage (see [5.6]()).

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:50-163]()

## Background: Closures and Environments in Hermes

JavaScript closures allow inner functions to access variables from outer scopes. Hermes implements this through an explicit environment chain at runtime. Each environment is a storage object containing slots for captured variables, with a pointer to its parent environment.

Hermes handles instructions such as `GetEnvironment`, `CreateEnvironment`, `StoreToEnvironment`, and `LoadFromEnvironment` by interacting with the current function's environment or parent environments fetched through a linked list.

Consider this JavaScript:
```javascript
function outer() {
    var x = 10;
    function inner() {
        return x + 1;
    }
    return inner;
}
```

Hermes compiles this to bytecode operations:
- `CreateEnvironment` - Creates a new environment object.
- `StoreToEnvironment` - Stores a value to an environment slot.
- `GetEnvironment` - Retrieves an environment at a specific nesting level.
- `LoadFromEnvironment` - Loads a value from an environment slot.

Pass 4's job is to reverse this transformation, converting environment operations back into recognizable variable references like `_closureN_slotM`.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:33-47](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def:217-222]()

## Core Data Structures

### Environment Class

The `Environment` class tracks a single environment object's state. It is defined in `defs.py` and used extensively during this pass.

| Field | Type | Purpose |
|-------|------|---------|
| `parent_environment` | `Optional[Environment]` | Reference to the enclosing environment. |
| `nesting_quantity` | `int` | Nesting depth level (0 for outermost). |
| `slot_index_to_varname` | `Dict[int, str]` | Maps slot indices to generated variable names. |

```mermaid
graph TB
    subgraph "Environment_Hierarchy"
        ENV0["Environment<br/>nesting_quantity=0<br/>slots={0:'_closure0_slot0'}"]
        ENV1["Environment<br/>nesting_quantity=1<br/>slots={0:'_closure1_slot0', 1:'_closure1_slot1'}"]
        ENV2["Environment<br/>nesting_quantity=2<br/>slots={0:'_closure2_slot0'}"]
        
        ENV2 -->|"parent_environment"| ENV1
        ENV1 -->|"parent_environment"| ENV0
    end
    
    subgraph "Function_Context"
        FB["DecompiledFunctionBody"]
        PARENT["parent_environment<br/>(from outer scope)"]
        LOCAL["local_items: Dict[int, Environment]<br/>(register → Environment)"]
        
        FB --> PARENT
        FB --> LOCAL
    end
    
    LOCAL -.->|"register r1"| ENV0
    LOCAL -.->|"register r2"| ENV1
```

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:7-31](), [src/hermes_dec/decompilation/pass4_name_closure_vars.py:61-75]()

### Relevant Token Types

Pass 4 processes these token types from the `TokenString` objects:

| Token Class | Purpose | Action Taken |
|------------|---------|--------------|
| `NewEnvironmentToken` | Creates root environment | Create `Environment`, silence instruction. |
| `NewInnerEnvironmentToken` | Creates nested environment | Create child `Environment`. |
| `GetEnvironmentToken` | Retrieves environment at nesting level | Track environment, silence instruction. |
| `StoreToEnvironment` | Stores value to environment slot | Generate `var` declaration or assignment. |
| `LoadFromEnvironmentToken` | Loads value from environment slot | Replace with variable name. |
| `FunctionTableIndex` | References a closure function | Set `parent_environment` attribute. |

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:68-163]()

## Algorithm Overview

The `pass4_name_closure_vars` function iterates through every statement and token in a `DecompiledFunctionBody` to map registers to environments and name variables.

```mermaid
graph TD
    START["pass4_name_closure_vars(state, function_body)"]
    INIT["Initialize local_items: Dict[int, Environment]<br/>Get parent_environment from function_body"]
    
    LOOP["For each statement in function_body.statements"]
    TOKEN["For each token in statement.tokens"]
    
    CHECK_NEW["NewEnvironmentToken?"]
    CHECK_INNER["NewInnerEnvironmentToken?"]
    CHECK_GET["GetEnvironmentToken?"]
    CHECK_FTI["FunctionTableIndex?"]
    CHECK_STORE["StoreToEnvironment?"]
    CHECK_LOAD["LoadFromEnvironmentToken?"]
    
    NEW_ENV["Create Environment with parent_environment<br/>Store in local_items[register]<br/>Clear line.tokens"]
    
    INNER_ENV["Get outer from local_items[parent_register]<br/>Create child Environment<br/>Store in local_items[dest_register]"]
    
    GET_ENV["Walk parent chain by nesting_level<br/>Store Environment in local_items[register]<br/>Clear line.tokens"]
    
    FTI_ENV["Set token.parent_environment from local_items"]
    
    STORE_ENV["Generate variable name: _closureN_slotM<br/>If first store: emit 'var name = value'<br/>Else: emit 'name = value'"]
    
    LOAD_ENV["Generate variable name: _closureN_slotM<br/>Replace line.tokens[2] with RawToken(name)"]
    
    START --> INIT
    INIT --> LOOP
    LOOP --> TOKEN
    TOKEN --> CHECK_NEW
    
    CHECK_NEW -->|Yes| NEW_ENV
    CHECK_NEW -->|No| CHECK_INNER
    
    CHECK_INNER -->|Yes| INNER_ENV
    CHECK_INNER -->|No| CHECK_GET
    
    CHECK_GET -->|Yes| GET_ENV
    CHECK_GET -->|No| CHECK_FTI
    
    CHECK_FTI -->|Yes| FTI_ENV
    CHECK_FTI -->|No| CHECK_STORE
    
    CHECK_STORE -->|Yes| STORE_ENV
    CHECK_STORE -->|No| CHECK_LOAD
    
    CHECK_LOAD -->|Yes| LOAD_ENV
    CHECK_LOAD -->|No| TOKEN
    
    NEW_ENV --> TOKEN
    INNER_ENV --> TOKEN
    GET_ENV --> TOKEN
    FTI_ENV --> TOKEN
    STORE_ENV --> TOKEN
    LOAD_ENV --> TOKEN
    
    TOKEN --> LOOP
    LOOP --> END["Return"]
```

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:50-163]()

## Detailed Processing Steps

### Step 1: Initialization

The pass begins by initializing tracking structures:

```python
function_body.local_items: Dict[int, Environment] = {}
parent_environment = function_body.parent_environment
```

The `local_items` dictionary maps register numbers to `Environment` objects. The `parent_environment` is the environment passed from the outer function scope.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:61-63]()

### Step 2: Environment Creation

When encountering `NewEnvironmentToken` or `NewInnerEnvironmentToken`:

```mermaid
graph LR
    subgraph "NewEnvironmentToken_Processing"
        NET["NewEnvironmentToken(register=r1)"]
        CREATE1["Create Environment(<br/>  parent=parent_environment,<br/>  nesting=parent.nesting + 1,<br/>  slots={}<br/>)"]
        STORE1["local_items[r1] = new_env"]
        CLEAR1["line.tokens = []"]
        
        NET --> CREATE1 --> STORE1 --> CLEAR1
    end
    
    subgraph "NewInnerEnvironmentToken_Processing"
        NIET["NewInnerEnvironmentToken(<br/>  dest_register=r2,<br/>  parent_register=r1<br/>)"]
        LOOKUP["outer_env = local_items[r1]"]
        CREATE2["Create Environment(<br/>  parent=outer_env,<br/>  nesting=outer_env.nesting + 1,<br/>  slots={}<br/>)"]
        STORE2["local_items[r2] = new_env"]
        
        NIET --> LOOKUP --> CREATE2 --> STORE2
    end
```

The tokens are cleared (silenced) for `NewEnvironmentToken` because environment creation is implicit in the closure variable declarations.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:68-92]()

### Step 3: Environment Retrieval

`GetEnvironmentToken` instructions retrieve an environment from the parent chain:

```python
environment = parent_environment
for nesting in range(token.nesting_level):
    environment = environment.parent_environment

function_body.local_items[token.register] = environment
line.tokens = []  # Silence this instruction in the produced decompiled code
```

This walks up the parent chain by the specified `nesting_level`.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:94-100]()

### Step 4: Closure Function Tracking

When encountering `FunctionTableIndex` tokens (representing closures), the pass sets the `parent_environment` if an `environment_id` is present:

```python
if token.environment_id is not None:
    token.parent_environment = function_body.local_items[token.environment_id]
```

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:102-112]()

### Step 5: Variable Storage

`StoreToEnvironment` tokens are transformed into variable declarations or assignments:

```mermaid
graph TD
    STE["StoreToEnvironment(<br/>  env_register=r1,<br/>  slot_index=0,<br/>  value_register=r5<br/>)"]
    
    LOOKUP_ENV["env = local_items[r1]"]
    GEN_NAME["varname = '_closure{nesting}_slot{index}'"]
    
    CHECK["slot_index in env.slot_index_to_varname?"]
    
    FIRST_STORE["First store:<br/>env.slot_index_to_varname[slot_index] = varname<br/>tokens = [RawToken('var ' + varname),<br/>          AssignmentToken(),<br/>          RightHandRegToken(value_register)]"]
    
    REASSIGN["Reassignment:<br/>tokens = [RawToken(varname),<br/>          AssignmentToken(),<br/>          RightHandRegToken(value_register)]"]
    
    STE --> LOOKUP_ENV
    LOOKUP_ENV --> GEN_NAME
    GEN_NAME --> CHECK
    CHECK -->|No| FIRST_STORE
    CHECK -->|Yes| REASSIGN
```

The distinction between first store and reassignment is important for generating valid JavaScript:
- First store: `var _closure1_slot0 = r5`
- Reassignment: `_closure1_slot0 = r5`

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:114-149]()

### Step 6: Variable Loading

`LoadFromEnvironmentToken` is replaced with the generated variable name:

```python
var_name = '_closure%d_slot%d' % (
    function_body.local_items[token.register].nesting_quantity,
    token.slot_index,
)
line.tokens[2] = RT(var_name)
```

This transforms `r1 = LoadFromEnvironment(r2, slot=0)` into `r1 = _closure1_slot0`.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:150-163]()

## Variable Naming Convention

Closure variables follow the pattern: `_closure{nesting}_slot{index}`

| Component | Meaning | Example |
|-----------|---------|---------|
| `_closure` | Prefix indicating closure variable | Always present |
| `{nesting}` | Environment nesting level (0-based) | `0`, `1`, `2`, etc. |
| `_slot` | Delimiter | Always `_slot` |
| `{index}` | Slot index within environment | `0`, `1`, `2`, etc. |

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:121-126](), [src/hermes_dec/decompilation/pass4_name_closure_vars.py:157-160]()

## Implementation Details

### Function Signature

```python
def pass4_name_closure_vars(
    state: HermesDecompiler, function_body: DecompiledFunctionBody
):
```

**Parameters:**
- `state`: The global `HermesDecompiler` state.
- `function_body`: The `DecompiledFunctionBody` being processed.

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:50-51]()

### Key Classes Referenced

The pass relies on these classes from `defs.py`:

| Class | Purpose |
|-------|---------|
| `Environment` | Tracks environment hierarchy and slot names. |
| `TokenString` | Container for tokens representing one statement. |
| `NewEnvironmentToken` | Token for environment creation. |
| `GetEnvironmentToken` | Token for environment retrieval. |
| `StoreToEnvironment` | Token for storing to environment slot. |
| `LoadFromEnvironmentToken` | Token for loading from environment slot. |
| `FunctionTableIndex` | Token representing a closure reference. |
| `RawToken` | Token containing raw text. |
| `AssignmentToken` | Token representing assignment operator. |

**Sources:** [src/hermes_dec/decompilation/pass4_name_closure_vars.py:7-31]()

---

# Page: Code Generation and Output

# Code Generation and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)
- [src/hermes_dec/parsers/pretty_print.py](src/hermes_dec/parsers/pretty_print.py)

</details>



## Purpose and Scope

This page describes the final stage of the decompilation pipeline: generating readable pseudo-JavaScript code from the intermediate representation produced by earlier passes. After control flow analysis ([5.2]()), code transformation ([5.3]()), loop recognition ([5.4]()), and closure variable naming ([5.5]()) have completed, the `output_code` method transforms the `TokenString` objects and metadata into formatted text output.

For information about the Token type hierarchy and data structures used during decompilation, see [5.1]().

## Output Format Overview

The decompiler generates pseudo-JavaScript with the following characteristics:

| Feature | Output Format |
|---------|---------------|
| **Registers** | Visible as `r0`, `r1`, `r2`, etc. |
| **Multiple basic blocks** | Wrapped in `for...switch` construct |
| **Control flow** | Represented via `_fun{id}_ip = X; continue _fun{id}` |
| **Nested functions** | Inline closure definitions |
| **Exception handlers** | Comments like `// try_start_0`, `// catch_target0` |
| **Loop patterns** | Reconstructed `for...in` loops |

The output is not valid JavaScript but provides human-readable representation of the bytecode's logic.

**Example output structure:**

```javascript
function testFunction(a0) {
    _fun2: for(var _fun2_ip = 0; ; ) switch(_fun2_ip) {
case 0:
        r1 = global;
        r2 = r1.console;
        // ... more statements
case 45:
        return r0;
    }
}
```

Sources: `[src/hermes_dec/decompilation/defs.py:157-211]()`

## The output_code Method

The `DecompiledFunctionBody.output_code` method in `src/hermes_dec/decompilation/defs.py` serves as the primary code generation entry point. It orchestrates the conversion of the intermediate representation into formatted text.

```mermaid
graph TD
    OutputCode["DecompiledFunctionBody.output_code(state)"]
    GenerateProto["Generate function prototype<br/>(async/generator/closure)"]
    SetupFrames["Setup nested_frame and<br/>basic_block address lists"]
    ForSwitch["Add for-switch wrapper<br/>(if multiple blocks)"]
    ProcessStmts["Process each statement<br/>in self.statements"]
    HandleTokens["Convert tokens to text<br/>via str(op)"]
    CloseBlocks["Close control structures<br/>and function braces"]
    
    OutputCode --> GenerateProto
    GenerateProto --> SetupFrames
    SetupFrames --> ForSwitch
    ForSwitch --> ProcessStmts
    ProcessStmts --> HandleTokens
    HandleTokens --> CloseBlocks
    
    HandleTokens -->|isinstance(op, FunctionTableIndex)| FuncTableIdx["FunctionTableIndex.<br/>closure_decompile()"]
    FuncTableIdx -->|recursive| OutputCode
```

Sources: `[src/hermes_dec/decompilation/defs.py:157-291]()`

## Function Prototype Generation

Function prototypes are generated based on function metadata, distinguishing between global code, regular functions, closures, generators, and async functions.

### Prototype Components

```mermaid
graph LR
    Start["output_code start"]
    IsGlobal{"self.is_global?"}
    AsyncCheck{"self.is_async?"}
    GenCheck{"self.is_generator?"}
    ClosureCheck{"is_closure or<br/>is_generator?"}
    NamedFunc["'function name(...)'"]
    AnonymousFunc["'function(...)'"]
    AsyncPrefix["Add 'async '"]
    GenStar["Add '*'"]
    
    Start --> IsGlobal
    IsGlobal -->|No| AsyncCheck
    IsGlobal -->|Yes| SkipProto["Skip prototype<br/>(global function)"]
    AsyncCheck -->|Yes| AsyncPrefix
    AsyncCheck -->|No| GenCheck
    AsyncPrefix --> GenCheck
    GenCheck -->|Yes| GenStar
    GenCheck -->|No| ClosureCheck
    GenStar --> ClosureCheck
    ClosureCheck -->|No| NamedFunc
    ClosureCheck -->|Yes| AnonymousFunc
```

The code generates function signatures with the following patterns:

| Function Type | Output Pattern |
|---------------|----------------|
| Global | No prototype (code only) |
| Regular named | `function name(a0, a1, ...) {` |
| Async | `async function name(a0, a1, ...) {` |
| Generator | `function* (a0, a1, ...) {` |
| Async generator | `async function* (a0, a1, ...) {` |
| Closure | `function(a0, a1, ...) { // Original name: ...` |

**Key implementation details:**

- Parameters are generated as `a0`, `a1`, etc., based on `self.function_object.paramCount - 1` `[src/hermes_dec/decompilation/defs.py:172-175]()`.
- Closures and generators include comments with original names and environment IDs `[src/hermes_dec/decompilation/defs.py:178-184]()`.
- Indentation level is incremented after opening the function body `[src/hermes_dec/decompilation/defs.py:186]()`.

Sources: `[src/hermes_dec/decompilation/defs.py:160-186]()`

## Control Flow Representation

Functions with multiple basic blocks are wrapped in a `for...switch` construct that enables explicit control flow via instruction pointer manipulation.

### The for-switch Pattern

When `len(basic_block_starts) > 1`, the decompiler generates a labeled for-loop and a switch statement:

```javascript
_fun{id}: for(var _fun{id}_ip = 0; ; ) switch(_fun{id}_ip) {
case 0:
    // statements for basic block starting at address 0
case 45:
    // statements for basic block starting at address 45
}
```

This pattern provides:
- **Explicit jumps**: `_fun{id}_ip = target; continue _fun{id}`.
- **Case labels**: Mark basic block entry points.
- **Fall-through**: Natural for sequential code.
- **Exception markers**: Comments at case labels.

```mermaid
graph TD
    CheckBlocks{"len(basic_block_starts) > 1?"}
    ForSwitch["Output for-switch wrapper<br/>_fun{id}: for(var _fun{id}_ip = 0; ; )"]
    SwitchOpen["Output switch(_fun{id}_ip) {"]
    NoWrapper["Skip wrapper"]
    IncIndent["Increment state.indent_level"]
    
    CheckBlocks -->|Yes| ForSwitch
    CheckBlocks -->|No| NoWrapper
    ForSwitch --> SwitchOpen
    SwitchOpen --> IncIndent
    
    ProcessLoop["Process statements loop"]
    CaseLabel["Output case {address}:<br/>at basic block starts"]
    ExcComments["Add exception handler<br/>comments"]
    
    IncIndent --> ProcessLoop
    ProcessLoop --> CaseLabel
    CaseLabel --> ExcComments
```

Sources: `[src/hermes_dec/decompilation/defs.py:202-211]()`

## Statement Processing Loop

The main processing loop iterates through `self.statements`, handling nested frames, basic blocks, and token conversion.

### Processing Flow

```mermaid
graph TD
    ForEach["For each statement in<br/>self.statements"]
    HasAsm{"statement.assembly<br/>exists?"}
    GetPos["pos = statement.assembly[0].<br/>original_pos"]
    
    CheckFrameEnd{"pos in<br/>nested_frame_ends?"}
    CloseFrame["Output closing brace<br/>decrement indent"]
    
    CheckBlockStart{"pos in<br/>basic_block_starts?"}
    CaseLabel["Output case {pos}:"]
    CheckExc["Add exception comments<br/>if applicable"]
    
    CheckFrameStart{"pos in<br/>nested_frame_starts?"}
    OpenFrame["Output opening brace<br/>increment indent"]
    
    HasTokens{"statement.tokens<br/>exists?"}
    ProcessTokens["Process token list"]
    
    ForEach --> HasAsm
    HasAsm -->|Yes| GetPos
    GetPos --> CheckFrameEnd
    CheckFrameEnd -->|Yes| CloseFrame
    CheckFrameEnd -->|No| CheckBlockStart
    CloseFrame --> CheckBlockStart
    CheckBlockStart -->|Yes| CaseLabel
    CheckBlockStart -->|No| CheckFrameStart
    CaseLabel --> CheckExc
    CheckExc --> CheckFrameStart
    CheckFrameStart -->|Yes| OpenFrame
    CheckFrameStart -->|No| HasTokens
    OpenFrame --> HasTokens
    HasAsm -->|No| HasTokens
    HasTokens -->|Yes| ProcessTokens
```

**Nested frame handling:**
- `nested_frame_ends` triggers closing braces and dedenting `[src/hermes_dec/decompilation/defs.py:285-288]()`.
- `nested_frame_starts` triggers opening braces and indenting `[src/hermes_dec/decompilation/defs.py:222-226]()`.
- These correspond to high-level constructs like `for...in` loops created in Pass 3 ([5.4]()).

**Exception handler annotations:**
- `try_starts`, `try_ends`, and `catch_targets` dictionaries map addresses to labels `[src/hermes_dec/decompilation/defs.py:213-220]()`.
- Comments like `// try_start_0`, `// catch_target0` appear at case labels.

Sources: `[src/hermes_dec/decompilation/defs.py:213-228]()`

## Token Conversion and Special Handling

The inner token processing loop converts `Token` objects to their string representations, with special handling for control flow and closures.

### Token Processing

```mermaid
graph TD
    WhileLoop["While statement.tokens<br/>not empty"]
    PopToken["op = statement.tokens.pop(0)"]
    
    IsFuncIdx{"isinstance(op,<br/>FunctionTableIndex)?"}
    CallClosure["op.closure_decompile(state)"]
    
    IsJumpNot{"isinstance(op,<br/>JumpNotCondition)?"}
    BuildCond["Build condition string<br/>from remaining tokens"]
    CheckFalse{"condition == 'false'?"}
    UnconditionalJump["Output unconditional jump"]
    NegateCondition["Output negated if-block<br/>with jump"]
    
    IsJumpCond{"isinstance(op,<br/>JumpCondition)?"}
    CheckTrue{"condition == 'true'?"}
    CondJump["Output if-block with jump"]
    
    DefaultOutput["sys.stdout.write(str(op))"]
    
    WhileLoop --> PopToken
    PopToken --> IsFuncIdx
    IsFuncIdx -->|Yes| CallClosure
    IsFuncIdx -->|No| IsJumpNot
    
    IsJumpNot -->|Yes| BuildCond
    BuildCond --> CheckFalse
    CheckFalse -->|Yes| UnconditionalJump
    CheckFalse -->|No| NegateCondition
    
    IsJumpNot -->|No| IsJumpCond
    IsJumpCond -->|Yes| BuildCond
    BuildCond --> CheckTrue
    CheckTrue -->|Yes| UnconditionalJump
    CheckTrue -->|No| CondJump
    
    IsJumpCond -->|No| DefaultOutput
```

### Special Token Handlers

**FunctionTableIndex:**
- Represents references to other functions (closures, generators, builtins).
- `closure_decompile` method handles inline decompilation of nested closures `[src/hermes_dec/decompilation/defs.py:445-458]()`.
- Named functions and builtins are replaced with their names `[src/hermes_dec/decompilation/defs.py:461-465]()`.
- Unknown function references show metadata `[src/hermes_dec/decompilation/defs.py:467-473]()`.

**JumpNotCondition (forward jumps):**
- Collects remaining tokens as condition string `[src/hermes_dec/decompilation/defs.py:238]()`.
- If condition is `'false'`, generates unconditional jump `[src/hermes_dec/decompilation/defs.py:240-245]()`.
- Otherwise, generates negated if-statement: `if(!(condition)) { jump }` `[src/hermes_dec/decompilation/defs.py:247-259]()`.

**JumpCondition (backward jumps):**
- Collects remaining tokens as condition string `[src/hermes_dec/decompilation/defs.py:261]()`.
- If condition is `'true'`, generates unconditional jump `[src/hermes_dec/decompilation/defs.py:263-268]()`.
- Otherwise, generates if-statement: `if(condition) { jump }` `[src/hermes_dec/decompilation/defs.py:270-277]()`.

**Default tokens:**
- All other tokens use their `__str__` method `[src/hermes_dec/decompilation/defs.py:279]()`.
- Includes `LeftHandRegToken`, `RightHandRegToken`, `RawToken`, operators, etc.

Sources: `[src/hermes_dec/decompilation/defs.py:230-283]()`

## Indentation Management

Indentation is managed via `state.indent_level`, which tracks the current nesting depth. Each indentation level corresponds to 4 spaces.

### Indentation Rules

| Event | Effect |
|-------|--------|
| Enter function body | `indent_level += 1` |
| Exit function body | `indent_level -= 1` |
| Add for-switch wrapper | `indent_level += 1` |
| Close for-switch wrapper | `indent_level -= 1` |
| Open nested frame | `indent_level += 1` |
| Close nested frame | `indent_level -= 1` |

**Output pattern:**
```python
output += (' ' * (state.indent_level * 4)) + 'statement;\n'
```

The indentation is applied:
- Before for-switch wrappers `[src/hermes_dec/decompilation/defs.py:203-205]()`.
- Before case labels `[src/hermes_dec/decompilation/defs.py:208]()`.
- Before nested frame braces `[src/hermes_dec/decompilation/defs.py:224-226]()`.
- Before each statement `[src/hermes_dec/decompilation/defs.py:231]()`.
- Before closing braces `[src/hermes_dec/decompilation/defs.py:286-291]()`.

Sources: `[src/hermes_dec/decompilation/defs.py:33](), [src/hermes_dec/decompilation/defs.py:186](), [src/hermes_dec/decompilation/defs.py:203](), [src/hermes_dec/decompilation/defs.py:225](), [src/hermes_dec/decompilation/defs.py:286](), [src/hermes_dec/decompilation/defs.py:290]()`

## Statement Termination

The decompiler distinguishes between block constructs (no semicolon) and regular statements (semicolon).

### Termination Logic

```mermaid
graph LR
    ProcessTokens["Process all tokens<br/>in statement"]
    CheckBlock{"is_block<br/>flag set?"}
    AddNewline["Output newline only"]
    AddSemicolon["Output semicolon<br/>and newline"]
    
    ProcessTokens --> CheckBlock
    CheckBlock -->|Yes| AddNewline
    CheckBlock -->|No| AddSemicolon
```

The `is_block` flag is set when:
- Statement starts with `for` + `(` (for-in loops) `[src/hermes_dec/decompilation/defs.py:232]()`.
- Statement contains `JumpNotCondition` with non-false condition `[src/hermes_dec/decompilation/defs.py:247]()`.
- Statement contains `JumpCondition` with non-true condition `[src/hermes_dec/decompilation/defs.py:270]()`.

Regular statements get semicolons `[src/hermes_dec/decompilation/defs.py:283]()`, while blocks get only newlines `[src/hermes_dec/decompilation/defs.py:281]()`.

Sources: `[src/hermes_dec/decompilation/defs.py:232](), [src/hermes_dec/decompilation/defs.py:247](), [src/hermes_dec/decompilation/defs.py:270](), [src/hermes_dec/decompilation/defs.py:280-283]()`

## Nested Closure Decompilation

When a `FunctionTableIndex` token represents a closure or generator, the decompiler recursively invokes the decompilation process to inline the nested function definition.

### Closure Decompilation Flow

```mermaid
graph TD
    FTI["FunctionTableIndex token"]
    CallClosure["closure_decompile(parent_closure)"]
    CheckType{"is_closure or<br/>is_generator?"}
    Inline["Recursively call<br/>hbc_decompiler.decompile_function()"]
    GetName["_name_if_any()"]
    HasName{"name exists?"}
    OutputName["sys.stdout.write(name)"]
    OutputMeta["Output function metadata"]
    
    FTI --> CallClosure
    CallClosure --> CheckType
    CheckType -->|Yes| Inline
    CheckType -->|No| GetName
    GetName --> HasName
    HasName -->|Yes| OutputName
    HasName -->|No| OutputMeta
    
    Inline -->|passes environment| RecurseDecomp["decompile_function()<br/>with parent_environment<br/>and environment_id"]
```

**Key aspects:**

- Closures and generators are decompiled inline `[src/hermes_dec/decompilation/defs.py:449-458]()`.
- The recursive call passes `parent_environment` and `environment_id` for closure variable resolution.
- Builtin functions are replaced with their names from the builtin function list `[src/hermes_dec/decompilation/defs.py:477-479]()`.
- Named functions use their function name from the string table `[src/hermes_dec/decompilation/defs.py:482-485]()`.
- Unknown function references show a debug representation `[src/hermes_dec/decompilation/defs.py:467-473]()`.

Sources: `[src/hermes_dec/decompilation/defs.py:433-486]()`

## Output Destination Control

The decompilation output can be directed to either stdout or a file, controlled by command-line arguments in `src/hermes_dec/decompilation/hbc_decompiler.py`.

### Output Flow

```mermaid
graph TD
    ParseArgs["ArgumentParser.parse_args()"]
    HasOutputFile{"output_file<br/>specified?"}
    OpenInput["Open input_file (rb)"]
    SaveStdout["Save original sys.stdout"]
    OpenOutput["Open output_file (w, utf-8)"]
    RedirectStdout["sys.stdout = file_handle"]
    Decompile["do_decompilation()"]
    RestoreStdout["sys.stdout = original"]
    PrintSuccess["Print success message"]
    
    ConfigureUtf8["sys.stdout.reconfigure<br/>(encoding='utf-8')"]
    
    ParseArgs --> HasOutputFile
    HasOutputFile -->|Yes| OpenInput
    HasOutputFile -->|No| ConfigureUtf8
    OpenInput --> SaveStdout
    SaveStdout --> OpenOutput
    OpenOutput --> RedirectStdout
    RedirectStdout --> Decompile
    Decompile --> RestoreStdout
    RestoreStdout --> PrintSuccess
    
    ConfigureUtf8 --> Decompile
```

**File output mode:**
- Saves original `sys.stdout` reference `[src/hermes_dec/decompilation/hbc_decompiler.py:132]()`.
- Opens output file with UTF-8 encoding `[src/hermes_dec/decompilation/hbc_decompiler.py:133]()`.
- Temporarily redirects `sys.stdout` using a context manager `[src/hermes_dec/decompilation/hbc_decompiler.py:133]()`.
- Restores original `sys.stdout` after decompilation `[src/hermes_dec/decompilation/hbc_decompiler.py:135]()`.
- Prints success message to terminal `[src/hermes_dec/decompilation/hbc_decompiler.py:138]()`.

**Stdout mode:**
- Reconfigures stdout to UTF-8 encoding `[src/hermes_dec/decompilation/hbc_decompiler.py:141]()`.
- Output goes directly to terminal via `do_decompilation()` `[src/hermes_dec/decompilation/hbc_decompiler.py:142]()`.

Sources: `[src/hermes_dec/decompilation/hbc_decompiler.py:117-143]()`

## Integration with Decompilation Pipeline

The `output_code` method is called as the final step in `decompile_function` after all decompilation passes complete:

```mermaid
graph LR
    DecompileFunc["decompile_function(state, function_id)"]
    Pass1["pass1_set_metadata"]
    Pass2["pass2_transform_code"]
    Pass3["pass3_parse_forin_loops"]
    Pass4["pass4_name_closure_vars"]
    Output["dehydrated.output_code(state)"]
    
    DecompileFunc --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Pass4
    Pass4 --> Output
```

The main decompilation entry point `do_decompilation` calls `decompile_function` for:
1. The global function (identified by `globalCodeIndex`) `[src/hermes_dec/decompilation/hbc_decompiler.py:109]()`.
2. All functions referenced by `CallDirect` instructions collected in `state.calldirect_function_ids` `[src/hermes_dec/decompilation/hbc_decompiler.py:112-113]()`.

Each function's output is followed by a blank line `[src/hermes_dec/decompilation/hbc_decompiler.py:110](), [src/hermes_dec/decompilation/hbc_decompiler.py:114]()`.

Sources: `[src/hermes_dec/decompilation/hbc_decompiler.py:39-115]()`

---

# Page: Version Management System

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

# Page: Bytecode Version History

# Bytecode Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/utils/git_tags.ps1](src/hermes_dec/utils/git_tags.ps1)
- [src/hermes_dec/utils/git_tags.sh](src/hermes_dec/utils/git_tags.sh)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc97.h](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc97.h)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc98.h](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc98.h)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc99.h](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc99.h)

</details>



## Purpose and Scope

This page documents the chronological evolution of Hermes bytecode versions, explaining how version numbers map to specific Hermes VM releases and what changes occurred in each version. It covers the version tracking system implemented in [src/hermes_dec/utils/git_tags.sh]() and how `hermes-dec` uses this information to select appropriate parser modules.

For information about the parser modules themselves (`hbc51.py` through `hbc99.py`), see **6.2 Version-Specific Modules**. For details on runtime parser selection and fallback logic, see **4.5 Version-Specific Parser Selection**.

## Version Numbering System

Hermes bytecode versions are monotonically increasing integers embedded in the HBC file header. The version number is independent of the Hermes VM release version (e.g., Hermes v0.12.0 uses bytecode version 89, not 120).

**Key characteristics:**
- Version numbers start at 51 (pre-release v0.0.1) [src/hermes_dec/utils/git_tags.sh:11]().
- Not all version numbers have corresponding parser modules (only versions with instruction set or format changes).
- Version increments do not always indicate breaking changes; some are "no codegen change" updates [src/hermes_dec/utils/git_tags.sh:15]().
- Some versions were reverted or skipped entirely, such as version 92 [src/hermes_dec/utils/git_tags.sh:60-61]().

| Bytecode Version | First Appearance | Status |
|------------------|------------------|--------|
| 51 | v0.0.1 (pre-release) | Supported |
| 59 | v0.1.0 (first public release) | Supported |
| 72 | v0.4.0 (removed predefined strings) | Minimum practical version |
| 84 | v0.8.1 → v0.10.0 (stable period) | Widely deployed |
| 89 | v0.12.0 | Stable release |
| 92 | Reverted after 3 days | Special case |
| 97 | Hermes Static (May 2024) | Supported |
| 98 | v250829098.0.2 (Nov 2025) | Supported |
| 99 | Development (Feb 2026) | Latest |

Sources: [src/hermes_dec/utils/git_tags.sh:10-71](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc98.h:23](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc99.h:23]()

## Version Mapping System Architecture

The version tracking system in `hermes-dec` relies on `git_tags.sh` (Bash) and `git_tags.ps1` (PowerShell) to maintain the canonical mapping between Hermes VM source code revisions and bytecode versions.

### Version Data Flow

```mermaid
graph TB
    subgraph "Hermes VM Repository"
        TAGS["Git Tags<br/>(v0.0.1, v0.12.0, etc)"]
        COMMITS["Git Commits<br/>(ee7a2db, f6b56d3, etc)"]
    end
    
    subgraph "git_tags.sh / git_tags.ps1"
        GITTAGS["GIT_TAGS Array<br/>Ordered list of tags/hashes"]
        TAGMAP["TAG_TO_VERSION Map<br/>Commit hash -> hbc version"]
    end
    
    subgraph "Parser Module Selection"
        MODULETBL["parser_module_tbl<br/>Version -> Module mapping"]
        GETPARSER["get_parser()<br/>Version selection logic"]
    end
    
    subgraph "Generated Modules"
        HBC51["hbc51.py"]
        HBC89["hbc89.py"]
        HBC98["hbc98.py"]
        HBC99["hbc99.py"]
    end
    
    TAGS --> GITTAGS
    COMMITS --> GITTAGS
    COMMITS --> TAGMAP
    
    GITTAGS -.->|"Informs code generation"| HBC51
    GITTAGS -.->|"Informs code generation"| HBC89
    GITTAGS -.->|"Informs code generation"| HBC98
    GITTAGS -.->|"Informs code generation"| HBC99
    
    TAGMAP -.->|"Documents mapping"| MODULETBL
    
    HBC51 --> MODULETBL
    HBC89 --> MODULETBL
    HBC98 --> MODULETBL
    HBC99 --> MODULETBL
    
    MODULETBL --> GETPARSER
    
    GETPARSER -->|"Selects closest<br/>version <= target"| HBC89
```

**GIT_TAGS Array Structure**

The `GIT_TAGS` array in [src/hermes_dec/utils/git_tags.sh:10-71]() lists Git references in chronological order. This list is used by download scripts to fetch the correct Hermes source for parser generation.

**TAG_TO_VERSION Map**

The `TAG_TO_VERSION` associative array maps commit hashes to internal module names (e.g., `hbc98`). This ensures that even if a version was never a "stable" release, the tool knows which instruction set definitions to apply.

```bash
declare -A TAG_TO_VERSION=(
    [ee7a2db]='hbc61'
    [becc964]='hbc98'
    [913d31a]='hbc99'
)
```

Sources: [src/hermes_dec/utils/git_tags.sh:73-105](), [src/hermes_dec/utils/git_tags.ps1:68-100]()

## Timeline of Major Bytecode Versions

### Pre-Release Era (Versions 51-58)

**Version 51** (v0.0.1)
- First implementation of HBC format [src/hermes_dec/utils/git_tags.sh:11]().
- Basic instruction set for early testing.

**Version 58** (v0.0.3)
- Final pre-release refinements [src/hermes_dec/utils/git_tags.sh:13]().

### Public Release and Stabilization (Versions 59-84)

**Version 59** (v0.1.0, July 12, 2019)
- **First public release** of Hermes VM [src/hermes_dec/utils/git_tags.sh:14]().

**Version 72** (commit d1637f2, November 26, 2019)
- **Critical change**: Removal of predefined string identifiers [src/hermes_dec/utils/git_tags.sh:27](). Versions prior to this are considered "ancient" and have limited support.

**Version 84** (v0.8.1 through v0.10.0)
- **Longest stable period**. Although WebAssembly intrinsics were added in versions 85/86, they were disabled by default, and the version number was bumped back down to 84 for releases v0.9.0 and v0.10.0 [src/hermes_dec/utils/git_tags.sh:49-52]().

### Modern and Future Versions (85-99)

**Version 87** (July 9, 2022)
- Introduction of BigInt support [src/hermes_dec/utils/git_tags.sh:55]().

**Version 89** (v0.12.0, August 24, 2022)
- Major stable release version [src/hermes_dec/utils/git_tags.sh:57]().

**Version 92 / 94** (Feb-Mar 2023)
- Version 92 contained a change reverted after three days (version 93), then reintroduced in version 94 [src/hermes_dec/utils/git_tags.sh:60-63]().

**Version 97** (May 24, 2024)
- Hermes Static release, based off the version 90 architecture [src/hermes_dec/utils/git_tags.sh:66]().

**Version 98** (Aug 30, 2024)
- Stable release tagged `hermes-v250829098.0.10` in February 2026 [src/hermes_dec/utils/git_tags.sh:67-69]().

**Version 99** (Feb 12, 2026)
- Latest development version [src/hermes_dec/utils/git_tags.sh:70]().

Sources: [src/hermes_dec/utils/git_tags.sh:10-71](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc97.h:23](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc98.h:23](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc99.h:23]()

## Version-Specific Feature Matrix

| Feature | Version | Description |
|---------|---------|-------------|
| Predefined Strings | < 72 | Hardcoded strings in VM; removed in v72. |
| WebAssembly Intrinsics | 85-86 | Added, then disabled/reverted to v84 in some branches. |
| BigInt | 87 | Added BigInt literal and operation support. |
| Regex Engine Update | 96 | Changes to the regex engine without main bytecode changes. |
| Hermes Static | 97 | Support for static compilation features. |

Sources: [src/hermes_dec/utils/git_tags.sh:49-66]()

## Parser Module Selection Logic

The `hermes-dec` tool uses a sparse mapping table to associate a bytecode version found in a file header with a Python parser module.

### Logic Flow: Natural Language to Code Entity

```mermaid
graph LR
    subgraph "HBC File Header"
        HDR_VER["BYTECODE_VERSION<br/>(e.g. 98)"]
    end

    subgraph "Selection Logic (get_parser)"
        FIND["Find highest module <= version"]
    end

    subgraph "Code Entities"
        TAGMAP["TAG_TO_VERSION<br/>(git_tags.ps1)"]
        HBC98_MOD["hbc98.py"]
        HBC99_MOD["hbc99.py"]
    end

    HDR_VER --> FIND
    FIND --> HBC98_MOD
    TAGMAP -.->|"Defines mapping for"| HBC98_MOD
```

**Implementation Detail:**
The tool iterates through supported versions in reverse order. If a file is version 98, it looks for an exact match. If the file were version 93 (the reverted version), the tool would fall back to the version 90 parser as specified in the logic described in [src/hermes_dec/utils/git_tags.sh:62]().

Sources: [src/hermes_dec/utils/git_tags.sh:60-71](), [src/hermes_dec/utils/git_tags.ps1:68-100]()

---

# Page: Version-Specific Modules

# Version-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_opcodes/hbc51.py](src/hermes_dec/parsers/hbc_opcodes/hbc51.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc61.py](src/hermes_dec/parsers/hbc_opcodes/hbc61.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc62.py](src/hermes_dec/parsers/hbc_opcodes/hbc62.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc68.py](src/hermes_dec/parsers/hbc_opcodes/hbc68.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc84.py](src/hermes_dec/parsers/hbc_opcodes/hbc84.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc90.py](src/hermes_dec/parsers/hbc_opcodes/hbc90.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc95.py](src/hermes_dec/parsers/hbc_opcodes/hbc95.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc98.py](src/hermes_dec/parsers/hbc_opcodes/hbc98.py)
- [src/hermes_dec/parsers/hbc_opcodes/hbc99.py](src/hermes_dec/parsers/hbc_opcodes/hbc99.py)

</details>



## Purpose and Scope

This page documents the version-specific parser modules (`hbc51.py` through `hbc99.py`) that define bytecode instruction sets for different Hermes bytecode versions. These modules serve as runtime adapters that allow `hermes-dec` to parse and interpret bytecode from any supported Hermes version. Each module contains instruction definitions, operand type specifications, and builtin function mappings specific to a particular bytecode version.

For information about how these modules are generated from Hermes source code, see [Parser Module Generation](). For the historical timeline of bytecode versions, see [Bytecode Version History]().

## Module Structure and Organization

The version-specific modules are located in `src/hermes_dec/parsers/hbc_opcodes/` and follow a consistent naming convention where the module name directly corresponds to the bytecode version number (e.g., `hbc99.py` for bytecode version 99).

**Directory Structure:**
```
src/hermes_dec/parsers/hbc_opcodes/
├── __init__.py
├── def_classes.py       # Base classes used by all modules
├── hbc51.py            # Bytecode version 51
├── hbc62.py            # Bytecode version 62
├── ...
├── hbc98.py            # Bytecode version 98
└── hbc99.py            # Bytecode version 99
```

Each module is auto-generated from Hermes source definitions and includes a header comment indicating this:

```python
"""
Note: The contents of the current file have been automatically
generated by the "utils/hermes_bytecode_structs_parser.py"
script

Please do not edit it manually. 👍
"""
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-8](), [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:1-8]()

### Module Naming and Version Mapping

```mermaid
graph TB
    subgraph "Git Tags to Module Names"
        V0_0_1["v0.0.1<br/>Git Tag"]
        V0_12_0["v0.12.0<br/>Git Tag"]
        V0_13_0["v0.13.0<br/>Git Tag"]
    end
    
    subgraph "Bytecode Versions"
        BC51["Bytecode<br/>Version 51"]
        BC94["Bytecode<br/>Version 94"]
        BC96["Bytecode<br/>Version 96"]
    end
    
    subgraph "Parser Modules"
        HBC51["hbc51.py"]
        HBC94["hbc92.py<br/>(Re-introduced)"]
        HBC96["hbc96.py"]
    end
    
    V0_0_1 --> BC51
    V0_12_0 --> BC94
    V0_13_0 --> BC96
    
    BC51 --> HBC51
    BC94 --> HBC94
    BC96 --> HBC96
```

## Core Components of a Version Module

Each version-specific module exports several key data structures that define the bytecode format for that version.

### Exported Data Structures

| Symbol | Type | Purpose |
|--------|------|---------|
| `_instructions` | `List[Instruction]` | All instruction definitions for this version |
| `_opcode_to_instruction` | `Dict[int, Instruction]` | Maps opcode byte values to instruction objects |
| `_name_to_instruction` | `Dict[str, Instruction]` | Maps instruction names to instruction objects |
| `_builtin_function_names` | `List[str]` | Ordered list of builtin function names |

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:15](), [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:15]()

### Operand Type Definitions

Each module defines operand types that specify the size and interpretation of instruction operands using the `OperandType` class from `def_classes.py`.

```mermaid
graph LR
    subgraph "Operand Type Definitions"
        Reg8["Reg8<br/>uint8_t<br/>Register 0-255"]
        Reg32["Reg32<br/>uint32_t<br/>Extended register"]
        UInt8["UInt8<br/>uint8_t<br/>Unsigned 8-bit"]
        UInt16["UInt16<br/>uint16_t<br/>Unsigned 16-bit"]
        UInt32["UInt32<br/>uint32_t<br/>Unsigned 32-bit"]
        Addr8["Addr8<br/>int8_t<br/>Jump offset ±127"]
        Addr32["Addr32<br/>int32_t<br/>Long jump offset"]
        Imm32["Imm32<br/>int32_t<br/>Immediate value"]
        Double["Double<br/>double<br/>Float constant"]
    end
    
    subgraph "Binary Representation"
        B1["1 byte"]
        B2["2 bytes"]
        B4["4 bytes"]
        B8["8 bytes"]
    end
    
    Reg8 --> B1
    UInt8 --> B1
    Addr8 --> B1
    
    UInt16 --> B2
    
    Reg32 --> B4
    UInt32 --> B4
    Addr32 --> B4
    Imm32 --> B4
    
    Double --> B8
```

Example from `hbc99.py`:

```python
Reg8 = OperandType('Reg8', 'uint8_t')
Reg32 = OperandType('Reg32', 'uint32_t')
UInt8 = OperandType('UInt8', 'uint8_t')
UInt16 = OperandType('UInt16', 'uint16_t')
UInt32 = OperandType('UInt32', 'uint32_t')
Addr8 = OperandType('Addr8', 'int8_t')
Addr32 = OperandType('Addr32', 'int32_t')
Imm32 = OperandType('Imm32', 'int32_t')
Double = OperandType('Double', 'double')
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:17-25]()

### Instruction Definitions

Instructions are defined using the `Instruction` class, which encapsulates the instruction name, opcode number, and operand specifications.

**Instruction Definition Anatomy:**

```mermaid
graph TB
    subgraph "Instruction Object"
        NAME["name: str<br/>'GetById'"]
        OPCODE["opcode: int<br/>69"]
        OPERANDS["operands: List[Operand]<br/>[Reg8, Reg8, UInt8, UInt16]"]
    end
    
    subgraph "Operand Specifications"
        OP1["Operand 0<br/>Reg8<br/>destination"]
        OP2["Operand 1<br/>Reg8<br/>object"]
        OP3["Operand 2<br/>UInt8<br/>cache index"]
        OP4["Operand 3<br/>UInt16<br/>string_id<br/>MEANING ATTACHED"]
    end
    
    OPERANDS --> OP1
    OPERANDS --> OP2
    OPERANDS --> OP3
    OPERANDS --> OP4
    
    subgraph "OperandMeaning Enum"
        STRING["string_id<br/>Index into string table"]
    end
    
    OP4 --> STRING
```

Example instruction definitions from `hbc99.py`:

```python
# Simple instruction with no operands
Unreachable = Instruction('Unreachable', 0, [], globals())

# Complex instruction with 4 operands
GetById = Instruction('GetById', 69, [Reg8, Reg8, UInt8, UInt16], globals())

# Attach semantic meaning to operand 3 (0-indexed)
GetById.operands[3].operand_meaning = OperandMeaning.string_id
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:27, 216, 224]()

### Operand Meanings

The `OperandMeaning` enum provides semantic interpretation for operands that reference tables:

| Meaning | Purpose | Example Instructions |
|---------|---------|---------------------|
| `string_id` | Index into string table | `GetById`, `PutById`, `DeclareGlobalVar` |
| `function_id` | Index into function table | `CreateClosure`, `CallDirect` |

**Assignment Pattern:**
```python
DeclareGlobalVar = Instruction('DeclareGlobalVar', 67, [UInt32], globals())
DeclareGlobalVar.operands[0].operand_meaning = OperandMeaning.string_id
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:208-210]()

## Version-Specific Differences

Different bytecode versions exhibit significant changes in instruction sets and operand layouts.

### Evolution of Object Creation

In earlier versions like `hbc51.py`, `NewObjectWithBuffer` took five operands:
```python
NewObjectWithBuffer = Instruction(
    'NewObjectWithBuffer', 0, [Reg8, UInt16, UInt16, UInt16, UInt16], globals()
)
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc51.py:27-29]()

By version 99 (`hbc99.py`), the instruction was simplified to three operands and its opcode changed:
```python
NewObjectWithBuffer = Instruction(
    'NewObjectWithBuffer', 1, [Reg8, UInt16, UInt16], globals()
)
```
**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:29-31]()

### Instruction Additions

New instructions are introduced to support language features or optimizations. For example, `hbc99.py` includes specialized array and object instructions not found in `hbc51.py`:
- `NewTypedObjectWithBuffer` (Opcode 4) [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:41-46]()
- `NewFastArray` (Opcode 10) [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:64]()
- `PrivateIsIn` (Opcode 50) [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:146-148]()

## Summary

Version-specific modules serve as the foundation for `hermes-dec`'s multi-version support:

1. **Encapsulation**: Each module fully defines the instruction set for one bytecode version.
2. **Auto-generation**: Modules are generated from authoritative Hermes source definitions.
3. **Operand Metadata**: The use of `OperandMeaning` allows the decompiler to correctly resolve table indices to strings or function names.
4. **Consistency**: Despite bytecode evolution, the internal structure of these modules remains uniform, allowing the `HBCReader` to interface with them through a common API.

**Sources:** [src/hermes_dec/parsers/hbc_opcodes/hbc51.py:1-240](), [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-240](), [src/hermes_dec/parsers/hbc_opcodes/hbc99.py:1-240]()

---

# Page: Code Generation System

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

# Page: Opcode Table Generation

# Opcode Table Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/opcodes_table.html](docs/opcodes_table.html)
- [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py](src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc99.def](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc99.def)

</details>



## Purpose and Scope

This page documents the `hermes_bytecode_structs_table_gen.py` script, which generates the cross-version opcode documentation table (`opcodes_table.html`). This automated tool processes Hermes VM source definition files across multiple bytecode versions to create comprehensive reference documentation showing how instructions have evolved over time.

For information about generating the runtime parser modules (`hbc*.py`), see [7.2 Parser Module Generation](). For details on supporting new Hermes versions, see [7.3 Adding Support for New Versions]().

## Overview

The opcode table generator performs multi-version analysis by parsing instruction definitions from multiple Hermes VM releases and combining them into a single HTML table. Each row represents an instruction, and each column represents a bytecode version, showing the opcode number and operand structure. Changes between versions are automatically detected and highlighted.

### System Data Flow

The following diagram illustrates how the generator bridges the gap between raw Hermes source definitions and the final documentation.

**Title: Opcode Table Generation Data Flow**
```mermaid
graph TB
    subgraph "Input Source Files"
        DEF["BytecodeList-*.def files<br/>(e.g., BytecodeList-hbc99.def)"]
        VER["BytecodeVersion-*.h files<br/>(BYTECODE_VERSION constants)"]
    end
    
    subgraph "hermes_bytecode_structs_table_gen.py"
        PARSE["main() function<br/>Regex extraction of directives"]
        BUILD["InstructionRow & ColumnInfo<br/>Data aggregation"]
        DIFF["Change Detection Logic<br/>Compare version columns"]
        GEN["HTML Generation<br/>Template-based output"]
    end
    
    subgraph "Output Documentation"
        HTML["docs/opcodes_table.html<br/>Cross-version comparison table"]
    end
    
    DEF --> PARSE
    VER --> PARSE
    PARSE --> BUILD
    BUILD --> DIFF
    DIFF --> GEN
    GEN --> HTML
```

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:1-356](), [docs/opcodes_table.html:1-32]()

## Input Sources

The generator processes definition files from the Hermes VM source tree, which are stored in the `src/hermes_dec/utils/original_hermes_bytecode_c_src/` directory. These files define the instruction set and structure for each bytecode version.

### Git Tags and Versions

The script processes a hardcoded list of git tags in the `GIT_TAGS` list that represent significant bytecode format changes:

| Git Tag | Description |
|---------|-------------|
| `v0.0.1` to `v0.2.1` | Early development versions |
| `hbc70`, `hbc73` | Intermediate format markers |
| `v0.7.0` to `v0.12.0` | Stable releases |
| `hbc90` to `hbc99` | Modern bytecode versions |

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:15-17]()

### Definition File Format

Each version requires two input files:

1. **BytecodeList-{tag}.def**: Contains instruction definitions using C preprocessor macros.
   - `DEFINE_OPERAND_TYPE(name, c_type)`: Defines operand types [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def:67]().
   - `DEFINE_OPCODE_N(name, operands...)`: Defines instructions with N operands [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def:86]().
   - `OPERAND_FUNCTION_ID(name, index)`: Annotates operand meanings [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def:60]().

2. **BytecodeVersion-{tag}.h**: Contains the `BYTECODE_VERSION` constant.

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:97-112](), [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc98.def:1-76]()

## Core Data Structures

The generator uses specialized classes to represent instruction data across versions:

### OperandInfo

Represents a single operand within an instruction definition.

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:22-33]()

### ColumnInfo

Represents instruction details for a specific bytecode version. It includes the `to_html()` method which generates the table cell, applying the `changed` CSS class if `has_changed_from_previous` is true [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:56-57]().

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:42-72]()

### InstructionRow

Represents a single instruction across all bytecode versions, mapping version integers to `ColumnInfo` objects.

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:75-77]()

### Entity Mapping

The following diagram maps the Python classes to the concepts they represent in the Hermes VM.

**Title: Code Entity to Hermes Concept Mapping**
```mermaid
classDiagram
    class InstructionRow {
        +str instruction_name
        +Dict bytecode_version_to_columns
    }
    class ColumnInfo {
        +int raw_opcode
        +int struct_size_bytes
        +bool has_changed_from_previous
        +to_html()
    }
    class OperandInfo {
        +str operand_c_type
        +str operand_readable_type
        +str operand_meaning
    }

    InstructionRow "1" *-- "many" ColumnInfo : Version Instance
    ColumnInfo "1" *-- "many" OperandInfo : Structure Definition
    
    note for InstructionRow "Represents a Hermes Mnemonic<br/>(e.g., 'Add')"
    note for ColumnInfo "Represents a specific Opcode Value<br/>(e.g., 21 in HBC 51)"
    note for OperandInfo "Represents a Bytecode Operand<br/>(e.g., Reg8)"
```

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:22-77]()

## Processing Pipeline

The `main()` function implements a multi-stage pipeline to build and analyze instruction definitions.

### Stage 1: Version and Definition Extraction

For each tag in `GIT_TAGS`, the script:
1. Opens the version header and extracts the `BYTECODE_VERSION` using `search(r'BYTECODE_VERSION = (\d+)', ...)` [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:108-112]().
2. Reads the corresponding `.def` file [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:123-124]().
3. Performs a "backport" of `OPERAND_FUNCTION_ID` for older versions (pre-0.12.0) to ensure consistent documentation [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:130-153]().

### Stage 2: Directive Parsing

The script iterates through the lines of the `.def` file:
- **Comments**: Triple-slash comments (`///`) are accumulated in `accumulated_comment` to serve as documentation [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:162-170]().
- **Directives**: Macros like `DEFINE_OPCODE` or `OPERAND_STRING_ID` are matched using regex [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:172]().
- **Opcode Definition**: The nested `define_opcode()` function creates the `ColumnInfo`, calculates `struct_size_bytes` by summing `C_TYPE_TO_RAW_SIZE` values, and assigns the current `opcode_count` [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:180-232]().

### Stage 3: Multi-Version Analysis

After parsing all files, the script iterates through `instruction_name_to_row` and compares each version column to the one preceding it [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:251-279]().
- It builds a `plain_text_desc` containing operand types and sizes [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:257-270]().
- It compares the current column's operands and description to the previous version to set `has_changed_from_previous` [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:273-279]().

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:91-280]()

## HTML Output Generation

The script generates `docs/opcodes_table.html` [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:19]().

### Table Structure

The generated HTML includes:
- **CSS Styles**: Defines the `.changed` class with a red background (`#AB3535`) [docs/opcodes_table.html:17-19]().
- **Headers**: Columns for the instruction name, each bytecode version (51, 58, 59, etc.), and a final documentation column [docs/opcodes_table.html:28-37]().
- **Rows**: Each row represents one mnemonic (e.g., `Add`). Cells contain the opcode number, and the `title` attribute provides a tooltip with operand details [docs/opcodes_table.html:41-74]().

### Example Output Snippet

```html
<tr>
    <td>Add</td>
    <td title="Reg8, Reg8, Reg8 (total size 3)...">21</td>
    <!-- ... intermediate versions ... -->
    <td title="Reg8, Reg8, Reg8 (total size 3)...">30</td>
    <td>Reg8, Reg8, Reg8 (total size 3)<br><br>Arg1 = Arg2 + Arg3...</td>
</tr>
```

**Sources**: [docs/opcodes_table.html:1-75](), [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:281-346]()

## Usage

To update the opcode documentation:

1. Ensure the latest Hermes `.def` and `.h` files are placed in `src/hermes_dec/utils/original_hermes_bytecode_c_src/`.
2. Update the `GIT_TAGS` list in the script if a new version is added.
3. Run the script:
   ```bash
   python3 src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py
   ```

**Sources**: [src/hermes_dec/utils/hermes_bytecode_structs_table_gen.py:1-20]()

---

# Page: Parser Module Generation

# Parser Module Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/disassembly/hbc_disassembler.py](src/hermes_dec/disassembly/hbc_disassembler.py)
- [src/hermes_dec/parsers/regexp_bytecode_parser.py](src/hermes_dec/parsers/regexp_bytecode_parser.py)
- [src/hermes_dec/utils/hermes_bytecode_structs_parser.py](src/hermes_dec/utils/hermes_bytecode_structs_parser.py)
- [src/hermes_dec/utils/regen_hbc_opcodes.ps1](src/hermes_dec/utils/regen_hbc_opcodes.ps1)
- [src/hermes_dec/utils/regen_hbc_opcodes.py](src/hermes_dec/utils/regen_hbc_opcodes.py)
- [src/hermes_dec/utils/regen_hbc_opcodes.sh](src/hermes_dec/utils/regen_hbc_opcodes.sh)
- [src/hermes_dec/utils/regen_hbc_regex_parser.py](src/hermes_dec/utils/regen_hbc_regex_parser.py)
- [src/hermes_dec/utils/regex_bytecode_structs_parser.py](src/hermes_dec/utils/regex_bytecode_structs_parser.py)

</details>



This page documents the `hermes_bytecode_structs_parser.py` script, which automatically generates Python parser modules (`hbc51.py`, `hbc58.py`, etc.) from Hermes VM source definition files. These generated modules define the instruction set and operand types for each bytecode version, enabling hermes-dec to parse different bytecode formats.

## Overview of the Generation Process

The parser module generator reads C/C++ definition files from the Hermes VM source code and transforms them into Python modules that define instruction classes, operand types, and builtin function names. Each bytecode version gets its own dedicated Python module.

**Process Flow Diagram**
```mermaid
graph TB
    subgraph "Input Files Per Version"
        DEFFILE["BytecodeList-{tag}.def<br/>Instruction definitions"]
        VERSIONFILE["BytecodeVersion-{tag}.h<br/>Version number"]
        BUILTINS["Builtins-{tag}.def<br/>Builtin function names"]
    end
    
    subgraph "Generator Script"
        PARSER["hermes_bytecode_structs_parser.py"]
        SCANNER["Version Scanner<br/>Scans available .def files"]
        VERSIONREAD["Version Reader<br/>Extracts BYTECODE_VERSION"]
        BUILTINPARSE["Builtin Parser<br/>Extracts function names"]
        DIRECTIVEPROC["Directive Processor<br/>Handles DEFINE_* macros"]
        BACKPORT["Compatibility Backporter<br/>Adds OPERAND_FUNCTION_ID"]
        CODEGEN["Python Code Generator<br/>Generates module source"]
    end
    
    subgraph "Output Module"
        PYMODULE["hbc{version}.py<br/>Generated parser module"]
        OPERANDS["OperandType definitions<br/>Reg8, UInt32, etc."]
        INSTRUCTIONS["Instruction objects<br/>with operands & metadata"]
        DICTS["Lookup dictionaries<br/>_opcode_to_instruction<br/>_name_to_instruction"]
        BUILTINLIST["_builtin_function_names list"]
    end
    
    DEFFILE --> PARSER
    VERSIONFILE --> PARSER
    BUILTINS --> PARSER
    
    PARSER --> SCANNER
    SCANNER --> VERSIONREAD
    VERSIONREAD --> BUILTINPARSE
    BUILTINPARSE --> DIRECTIVEPROC
    DIRECTIVEPROC --> BACKPORT
    BACKPORT --> CODEGEN
    
    CODEGEN --> PYMODULE
    
    PYMODULE --> OPERANDS
    PYMODULE --> INSTRUCTIONS
    PYMODULE --> DICTS
    PYMODULE --> BUILTINLIST
```

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:1-178]()

## Input File Structure

The generator processes three types of input files for each Hermes version:

### BytecodeList Definition Files

These files use C preprocessor macros to define the instruction set. Each instruction is declared using directives like `DEFINE_OPCODE`, `DEFINE_JUMP`, and `DEFINE_OPERAND_TYPE`.

| Directive Pattern | Purpose | Example |
|-------------------|---------|---------|
| `DEFINE_OPERAND_TYPE(name, c_type)` | Define an operand type | `DEFINE_OPERAND_TYPE(Reg8, uint8_t)` |
| `DEFINE_OPCODE(name, op1, op2, ...)` | Define an instruction | `DEFINE_OPCODE(Add, Reg8, Reg8, Reg8)` |
| `DEFINE_JUMP_N(name, ...)` | Define jump instruction with short/long variants | `DEFINE_JUMP_2(JmpTrue)` |
| `DEFINE_RET_TARGET(name)` | Mark instruction as return target | `DEFINE_RET_TARGET(Call)` |
| `OPERAND_STRING_ID(name, index)` | Mark operand as string table index | `OPERAND_STRING_ID(GetById, 4)` |
| `OPERAND_FUNCTION_ID(name, index)` | Mark operand as function table index | `OPERAND_FUNCTION_ID(CallDirect, 3)` |
| `OPERAND_BIGINT_ID(name, index)` | Mark operand as BigInt table index | `OPERAND_BIGINT_ID(LoadConstBigInt, 2)` |

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:116-154]()

### BytecodeVersion Header Files

Simple C header files containing a constant definition for the bytecode version number. The generator extracts this value using `search(r'BYTECODE_VERSION = (\d+)', version_file_contents)` and uses it to name the output Python module.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:35-44]()

### Builtins Definition Files

These files declare built-in functions using macros like `BUILTIN_METHOD`, `PRIVATE_BUILTIN`, and `JS_BUILTIN`. The generator joins operands with dots to create qualified names like `"Math.abs"` or `"JSON.parse"`.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:46-55]()

## Processing Pipeline

The `main()` function in `hermes_bytecode_structs_parser.py` orchestrates the entire flow.

**Code Entity Mapping: Generation Pipeline**
```mermaid
graph TB
    START["main()"]
    
    FORLOOP["For each git_tag in git_tags"]
    
    READVERSION["Read BytecodeVersion-{tag}.h<br/>Extract bytecode_version"]
    
    READBUILTINS["Read Builtins-{tag}.def<br/>Parse builtin declarations<br/>Build builtin_function_names list"]
    
    READDEF["Read BytecodeList-{tag}.def<br/>into input_source string"]
    
    BACKPORT["Check for OPERAND_FUNCTION_ID<br/>If missing, append backport directives"]
    
    SPLITLINES["Split input_source into lines"]
    
    PROCESSLINE["Process each line"]
    
    MATCHDIRECTIVE{"match(r'^((?:DEFINE|OPERAND)...')"}
    
    OPERANDTYPE["DEFINE_OPERAND_TYPE<br/>Generate: name = OperandType(...)"]
    
    OPCODE["DEFINE_OPCODE<br/>Generate: name = Instruction(...)"]
    
    JUMP["DEFINE_JUMP<br/>Generate two instructions:<br/>name and nameLong"]
    
    RETTARGET["DEFINE_RET_TARGET<br/>Set: name.has_ret_target = True"]
    
    OPERANDMEAN["OPERAND_*<br/>Set: name.operands[i].operand_meaning"]
    
    APPENDDICT["Append dictionary generators<br/>_opcode_to_instruction<br/>_name_to_instruction"]
    
    APPENDBUILTINS["Append _builtin_function_names list"]
    
    WRITEOUT["Write to hbc{version}.py"]
    
    START --> FORLOOP
    FORLOOP --> READVERSION
    READVERSION --> READBUILTINS
    READBUILTINS --> READDEF
    READDEF --> BACKPORT
    BACKPORT --> SPLITLINES
    SPLITLINES --> PROCESSLINE
    PROCESSLINE --> MATCHDIRECTIVE
    
    MATCHDIRECTIVE -->|Yes| OPERANDTYPE
    MATCHDIRECTIVE -->|Yes| OPCODE
    MATCHDIRECTIVE -->|Yes| JUMP
    MATCHDIRECTIVE -->|Yes| RETTARGET
    MATCHDIRECTIVE -->|Yes| OPERANDMEAN
    
    OPERANDTYPE --> PROCESSLINE
    OPCODE --> PROCESSLINE
    JUMP --> PROCESSLINE
    RETTARGET --> PROCESSLINE
    OPERANDMEAN --> PROCESSLINE
    
    PROCESSLINE -->|Done| APPENDDICT
    APPENDDICT --> APPENDBUILTINS
    APPENDBUILTINS --> WRITEOUT
```

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:14-171]()

## Directive Processing Logic

The generator parses each directive type with specific handling logic:

### DEFINE_OPERAND_TYPE Processing

When encountering `DEFINE_OPERAND_TYPE(Reg8, uint8_t)`, the generator produces:
`Reg8 = OperandType('Reg8', 'uint8_t')`

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:125-129]()

### DEFINE_OPCODE Processing

For standard opcodes, the generator creates an `Instruction` object. The `Instruction` constructor receives the name, auto-incremented `opcode_count`, and the list of operand types.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:130-132]()

### DEFINE_JUMP Processing

Jump instructions produce two variants: a short variant (e.g., `Addr8`) and a long variant (e.g., `Addr32`). The `opcode_count` is incremented by 2.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:135-143]()

### OPERAND_* Processing

These directives annotate specific operands with semantic meaning using the `OperandMeaning` enum.
- `OPERAND_BIGINT_ID` -> `OperandMeaning.bigint_id`
- `OPERAND_FUNCTION_ID` -> `OperandMeaning.function_id`
- `OPERAND_STRING_ID` -> `OperandMeaning.string_id`

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:147-154]()

## Compatibility Backporting

To maintain consistent disassembly output across versions, the generator backports `OPERAND_FUNCTION_ID` declarations for older bytecode versions (pre-0.12.0) that lack them. This includes declarations for `CallDirect`, `CreateClosure`, `CreateGenerator`, and `CreateAsyncClosure`.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:85-113]()

## Generated Output Structure

Each generated module (e.g., `hbc95.py`) follows a standardized structure:

1.  **Module Header**: Imports `def_classes` and initializes `_instructions`.
2.  **Operand Type Definitions**: Variables like `Reg8 = OperandType(...)`.
3.  **Instruction Definitions**: Variables like `Add = Instruction(...)`.
4.  **Metadata flags**: Settings like `Call.has_ret_target = True`.
5.  **Lookup Dictionaries**: `_opcode_to_instruction` and `_name_to_instruction`.
6.  **Builtin Function Names**: `_builtin_function_names` list for `CallBuiltin` resolution.

**Sources:** [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:61-78](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:156-165]()

## Integration and Execution

The generation is typically triggered via shell or PowerShell scripts that fetch source codes and then run the Python generator.

**Execution Chain**
```mermaid
graph LR
    SHELL["regen_hbc_opcodes.sh"]
    PS1["regen_hbc_opcodes.ps1"]
    GETSRC["get_source_codes.sh/ps1"]
    PYGEN["hermes_bytecode_structs_parser.py"]
    RUFF["ruff format"]
    
    SHELL --> GETSRC
    SHELL --> PYGEN
    PYGEN --> RUFF
    
    PS1 --> GETSRC
    PS1 --> PYGEN
    PYGEN --> RUFF
```

**Sources:** [src/hermes_dec/utils/regen_hbc_opcodes.sh:1-20](), [src/hermes_dec/utils/regen_hbc_opcodes.ps1:1-24]()

---

# Page: Adding Support for New Versions

# Adding Support for New Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_opcodes/hbc98.py](src/hermes_dec/parsers/hbc_opcodes/hbc98.py)
- [src/hermes_dec/utils/git_tags.sh](src/hermes_dec/utils/git_tags.sh)
- [src/hermes_dec/utils/hermes_bytecode_structs_parser.py](src/hermes_dec/utils/hermes_bytecode_structs_parser.py)
- [src/hermes_dec/utils/regen_hbc_opcodes.py](src/hermes_dec/utils/regen_hbc_opcodes.py)
- [src/hermes_dec/utils/regen_hbc_regex_parser.py](src/hermes_dec/utils/regen_hbc_regex_parser.py)

</details>



This page provides a step-by-step guide for maintainers on how to add support for a new Hermes bytecode version to the hermes-dec codebase. For information about how the code generation system works internally, see [Opcode Table Generation](#7.1) and [Parser Module Generation](#7.2). For details on how version selection works at runtime, see [Version-Specific Parser Selection](#4.5).

## Purpose and Scope

When a new version of the Hermes VM is released, it may introduce changes to the bytecode format, instruction set, or file structure. This guide walks through the process of:

1. Identifying when a new bytecode version requires support.
2. Obtaining the necessary definition files from the Hermes source.
3. Updating the version tracking system.
4. Generating parser modules and documentation.
5. Validating the implementation.

This is a manual process that must be performed by maintainers each time a new Hermes release introduces bytecode format changes.

## When to Add a New Version

Not every Hermes release requires adding a new bytecode version to hermes-dec. Use the following criteria:

**Add support when:**
- The `BYTECODE_VERSION` constant in `include/hermes/BCGen/HBC/BytecodeVersion.h` has been incremented [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:42-44]().
- New opcodes have been added to `include/hermes/BCGen/HBC/BytecodeList.def` [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:116-132]().
- Existing opcode structures have been modified (operand types, counts, or meanings) [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:147-154]().
- Built-in function lists have changed in `include/hermes/VM/Builtins.def` [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:47-55]().

**Skip support when:**
- Only the Git tag version changes (e.g., v0.4.0 → v0.4.1) with no bytecode version bump [src/hermes_dec/utils/git_tags.sh:29-36]().
- The release notes indicate "no codegen changes" [src/hermes_dec/utils/git_tags.sh:15-26]().
- Internal VM changes don't affect the serialized bytecode format.

Sources: [src/hermes_dec/utils/git_tags.sh:10-71](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:24-55]()

## Version Support Overview

```mermaid
graph TB
    subgraph "Hermes Release"
        RELEASE["New Hermes Release<br/>(e.g., v0.13.0)"]
        REPO["facebook/hermes<br/>GitHub Repository"]
        DEFFILES["Definition Files<br/>BytecodeList.def<br/>Builtins.def<br/>BytecodeVersion.h"]
    end
    
    subgraph "Manual Steps"
        IDENTIFY["Identify Bytecode<br/>Version Number"]
        DOWNLOAD["Download .def Files<br/>to utils/original_*_c_src/"]
        UPDATE_TAGS["Update GIT_TAGS<br/>and TAG_TO_VERSION<br/>in git_tags.sh"]
    end
    
    subgraph "Code Generation"
        RUN_PARSER["Run<br/>hermes_bytecode_structs_parser.py"]
        RUN_REGEN["Run<br/>regen_hbc_opcodes.py"]
    end
    
    subgraph "Generated Artifacts"
        HBCPY["src/parsers/hbc_opcodes/hbc*.py<br/>Instruction definitions"]
    end
    
    subgraph "Runtime Integration"
        UPDATE_PARSER_TBL["Update parser_module_tbl<br/>in hbc_bytecode_parser.py"]
        TEST["Test with Sample<br/>HBC Files"]
    end
    
    RELEASE --> REPO
    REPO --> DEFFILES
    DEFFILES --> IDENTIFY
    IDENTIFY --> DOWNLOAD
    DOWNLOAD --> UPDATE_TAGS
    UPDATE_TAGS --> RUN_PARSER
    UPDATE_TAGS --> RUN_REGEN
    RUN_PARSER --> HBCPY
    HBCPY --> UPDATE_PARSER_TBL
    UPDATE_PARSER_TBL --> TEST
```

Sources: [src/hermes_dec/utils/git_tags.sh:10-105](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:14-59](), [src/hermes_dec/utils/regen_hbc_opcodes.py:11-14]()

## Step 1: Obtain Hermes Definition Files

### Identify the Release

1. Monitor the [Hermes GitHub releases page](https://github.com/facebook/hermes/releases) for new versions.
2. Check the commit history for changes to `BytecodeVersion.h`.
3. Look for commits that bump `BYTECODE_VERSION`.

### Download Required Files

For each new bytecode version, download these files from the Hermes repository at the appropriate Git tag or commit hash:

| File | Purpose | Destination Directory |
|------|---------|----------------------|
| `include/hermes/BCGen/HBC/BytecodeList.def` | Opcode definitions, operand types | `utils/original_hermes_bytecode_c_src/` |
| `include/hermes/VM/Builtins.def` | Built-in function names | `utils/original_function_builtins_c_src/` |
| `include/hermes/BCGen/HBC/BytecodeVersion.h` | Version number constant | `utils/original_hermes_bytecode_c_src/` |

**Naming convention:** Append the Git tag or version identifier to each filename (e.g., `BytecodeList-v0.13.0.def`). The parser expects this format [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:24-38]().

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:16-38]()

## Step 2: Update Version Tracking

Edit `src/hermes_dec/utils/git_tags.sh` to add the new version to the version tracking arrays.

### Add to GIT_TAGS Array

The `GIT_TAGS` array contains the Git tags or commit hashes that should be processed. Add your new tag to this array [src/hermes_dec/utils/git_tags.sh:10-71]():

```bash
GIT_TAGS=(
    'v0.0.1' # Bytecode version 51
    # ... existing entries ...
    'becc964' # Bytecode version 98
    '913d31a' # Bytecode version 99 - NEW VERSION
)
```

### Add to TAG_TO_VERSION Map

The `TAG_TO_VERSION` associative array maps commit hashes to `hbc*` module names. Add an entry for commit-based tags [src/hermes_dec/utils/git_tags.sh:73-105]():

```bash
declare -A TAG_TO_VERSION=(
    # ... existing entries ...
    [becc964]='hbc98'
    [913d31a]='hbc99' # NEW ENTRY
)
```

Sources: [src/hermes_dec/utils/git_tags.sh:10-105]()

## Step 3: Generate Parser Module

```mermaid
graph LR
    subgraph "Input Files"
        BYTECODE_LIST["BytecodeList-v0.13.0.def<br/>DEFINE_OPCODE<br/>DEFINE_OPERAND_TYPE"]
        BUILTINS["Builtins-v0.13.0.def<br/>BUILTIN_METHOD"]
        VERSION["BytecodeVersion-v0.13.0.h<br/>BYTECODE_VERSION = 99"]
    end
    
    subgraph "Parser Script"
        SCRIPT["hermes_bytecode_structs_parser.py"]
        PARSE_VERSION["Extract bytecode_version"]
        PARSE_BUILTINS["Parse builtin names"]
        PARSE_OPCODES["Parse opcode definitions"]
    end
    
    subgraph "Generated Output"
        HBC99["src/parsers/hbc_opcodes/hbc99.py"]
        INSTS["Instruction objects"]
        BUILTINS_LIST["_builtin_function_names list"]
    end
    
    BYTECODE_LIST --> SCRIPT
    BUILTINS --> SCRIPT
    VERSION --> SCRIPT
    
    SCRIPT --> PARSE_VERSION
    SCRIPT --> PARSE_BUILTINS
    SCRIPT --> PARSE_OPCODES
    
    PARSE_VERSION --> HBC99
    PARSE_BUILTINS --> BUILTINS_LIST
    PARSE_OPCODES --> INSTS
    
    BUILTINS_LIST --> HBC99
    INSTS --> HBC99
```

### Run the Parser Generator

Execute the wrapper script which triggers the underlying shell script and Python generator [src/hermes_dec/utils/regen_hbc_opcodes.py:11-14]():

```bash
cd src/hermes_dec/utils/
python3 regen_hbc_opcodes.py
```

### Verify Generated Module Structure

The generated `hbc*.py` file (e.g., `hbc98.py`) should contain:

1. **OperandType definitions**: (e.g., `Reg8 = OperandType('Reg8', 'uint8_t')`) [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:17-25]().
2. **Instruction objects**: (e.g., `NewObject = Instruction('NewObject', 4, [Reg8], globals())`) [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:41]().
3. **Operand Meanings**: Assignment of special meanings like `string_id` or `function_id` [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:207-229]().
4. **Lookup Dictionaries**: `_opcode_to_instruction` and `_name_to_instruction` [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:156-157]().
5. **Built-in function names**: `_builtin_function_names` list [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:161-165]().

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:40-171](), [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-233](), [src/hermes_dec/utils/regen_hbc_opcodes.py:11-14]()

## Step 4: Update Runtime Parser Selection

### Add to parser_module_tbl

The `get_parser` function (located in `src/hermes_dec/parsers/hbc_bytecode_parser.py`) uses a `parser_module_tbl` to dispatch the correct version module. You must import the new `hbcXX` module and add it to this table.

### Understanding Fallback Logic

The system iterates through supported versions in reverse order. If a specific version isn't found, it falls back to the highest supported version lower than the requested one [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:89-114]() (Conceptual logic similar to backporting).

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:89-114](), [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-8]()

## Step 5: Validation and Testing

### Compile Test Files

Use the Hermes compiler (`hermesc`) from the new version to compile test JavaScript files.

### Validation Checklist

| Component | Test | Expected Result |
|-----------|------|-----------------|
| **Header Parsing** | Parse bytecode version | Matches the new version number |
| **Instruction Parsing** | All opcodes recognized | No `NotImplementedError` during disassembly |
| **Operand Meanings** | String/Function IDs | Correct names appear in disassembly comments [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:207-229]() |
| **Decompilation** | Pass execution | No crashes during `pass1` through `pass4` |

Sources: [src/hermes_dec/parsers/hbc_opcodes/hbc98.py:1-233](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:147-154]()

## Common Issues and Solutions

### Issue: Backporting Function IDs

Older versions of Hermes didn't always explicitly mark operands as `OPERAND_FUNCTION_ID`. The generator script contains logic to backport these declarations for versions earlier than `0.12.0` to ensure disassembly remains readable [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:85-112]().

### Issue: Jump Instruction Variants

Jump instructions often have both short (`Addr8`) and long (`Addr32`) variants. The parser handles the `DEFINE_JUMP` macro to generate both automatically [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:135-143]().

Sources: [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:85-112](), [src/hermes_dec/utils/hermes_bytecode_structs_parser.py:135-143]()

---

# Page: Working with Sample Files

# Working with Sample Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/build.sh](tests/build.sh)
- [tests/version-94/sample.js](tests/version-94/sample.js)
- [tests/version-99-202602/sample.hermes_dec_hdec](tests/version-99-202602/sample.hermes_dec_hdec)
- [tests/version-99-202602/sample.js](tests/version-99-202602/sample.js)

</details>



This document explains the sample files included in the `tests/` directory and how to use them for learning hermes-dec and testing your own JavaScript code. The sample files provide a complete reference showing how JavaScript code transforms through compilation and analysis across different bytecode versions.

For detailed explanation of the JavaScript features in sample.js, see [Sample JavaScript Code](#8.1). For walkthrough of the output formats, see [Understanding Sample Outputs](#8.2). For building your own test cases, see [Build System and Testing](#8.3).

## Overview

The `tests/` directory contains a reference implementation demonstrating hermes-dec's capabilities across multiple bytecode formats, including versions 84, 94, and 99. The centerpiece is [tests/version-99-202602/sample.js:1-60](), a JavaScript file designed to exercise various language features that produce interesting bytecode patterns.

The directory structure contains:
- **Source**: `sample.js` - Original JavaScript code [tests/version-99-202602/sample.js:1-60]()
- **Binary**: `sample.hbc` - Compiled Hermes bytecode [tests/build.sh:8]()
- **hermes-dec outputs**: Files generated by hermes-dec tools [tests/build.sh:15-17]()
- **Hermes reference outputs**: Files generated by official Hermes `hbcdump` for comparison [tests/build.sh:10-12]()
- **Build script**: `build.sh` - Regenerates all outputs from source [tests/build.sh:1-18]()

## File Relationships and Build Process

**Diagram: Sample File Generation Pipeline**

```mermaid
graph TB
    subgraph "Source"
        JS["sample.js<br/>JavaScript source"]
    end
    
    subgraph "Compilation"
        HERMESC["hermesc compiler<br/>~/hermes/build/bin/hermesc"]
    end
    
    subgraph "Binary Bytecode"
        HBC["sample.hbc<br/>HBC bytecode"]
    end
    
    subgraph "hermes-dec Tools"
        PARSER["hbc-file-parser"]
        DISASM["hbc-disassembler"]
        DECOMPILE["hbc-decompiler"]
    end
    
    subgraph "Hermes Reference Tools"
        HBCDUMP["hbcdump<br/>~/hermes/build/bin/hbcdump"]
    end
    
    subgraph "hermes-dec Outputs"
        HEADER["sample.hermes_dec_header<br/>File structure metadata"]
        HASM["sample.hermes_dec_hasm<br/>Disassembly with annotations"]
        HDEC["sample.hermes_dec_hdec<br/>Decompiled pseudo-code"]
    end
    
    subgraph "Hermes Reference Outputs"
        RAW["sample.hermes_raw_hasm<br/>Raw disassembly"]
        PRETTY["sample.hermes_pretty_hasm<br/>Pretty disassembly"]
        OBJDUMP["sample.hermes_objdump_hasm<br/>objdump-style"]
    end
    
    subgraph "Automation"
        BUILD["build.sh<br/>Regenerate all outputs"]
    end
    
    JS --> HERMESC
    HERMESC --> HBC
    
    HBC --> PARSER
    HBC --> DISASM
    HBC --> DECOMPILE
    HBC --> HBCDUMP
    
    PARSER --> HEADER
    DISASM --> HASM
    DECOMPILE --> HDEC
    
    HBCDUMP --> RAW
    HBCDUMP --> PRETTY
    HBCDUMP --> OBJDUMP
    
    BUILD -.->|orchestrates| HERMESC
    BUILD -.->|orchestrates| PARSER
    BUILD -.->|orchestrates| DISASM
    BUILD -.->|orchestrates| DECOMPILE
    BUILD -.->|orchestrates| HBCDUMP
```

Sources: [tests/build.sh:1-18]()

## Sample File Reference

| File | Type | Purpose | Tool |
|------|------|---------|------|
| `sample.js` | JavaScript | Original source with various JS features | Hand-written |
| `sample.hbc` | Binary | Compiled bytecode | `hermesc` |
| `sample.hermes_dec_header` | Text | File structure, strings, functions, debug info | `hbc-file-parser` |
| `sample.hermes_dec_hasm` | Text | Annotated disassembly with comments | `hbc-disassembler` |
| `sample.hermes_dec_hdec` | Text | Decompiled pseudo-JavaScript | `hbc-decompiler` |
| `sample.hermes_raw_hasm` | Text | Raw disassembly from official tool | `hbcdump -raw-disassemble` |
| `sample.hermes_pretty_hasm` | Text | Pretty disassembly with source locations | `hbcdump -pretty-disassemble` |
| `sample.hermes_objdump_hasm` | Text | objdump-style disassembly | `hbcdump -objdump-disassemble` |
| `build.sh` | Shell script | Regenerates all outputs from source | `bash` |

Sources: [tests/version-99-202602/sample.js:1-60](), [tests/build.sh:1-18](), [tests/version-99-202602/sample.hermes_dec_hdec:1-170]()

## Key Features Demonstrated

The sample files demonstrate the full spectrum of hermes-dec capabilities, particularly handling modern Hermes features like async/await and generators.

### JavaScript Features Exercised

**Diagram: JavaScript Features to Bytecode Patterns**

```mermaid
graph LR
    subgraph "sample.js Features"
        ASYNC["Async Functions<br/>testx()"]
        GEN["Generators<br/>gen()"]
        CLOSURE["Closures<br/>zb inside ze"]
        EXCEPT["Exception Handling<br/>try/catch blocks"]
        REGEX["Regular Expressions<br/>/dkooDD.../gmi"]
        UNICODE["Unicode Strings<br/>D+D +D\u202f+D"]
    end
    
    subgraph "Bytecode Patterns"
        ASYNC --> ASYNC_BC["CreateFunctionEnvironment<br/>awaitAsyncGenerator"]
        GEN --> GEN_BC["CreateGeneratorClosure<br/>Yield/Resume patterns"]
        CLOSURE --> CLOSURE_BC["StoreToEnvironment<br/>LoadFromEnvironmentToken"]
        EXCEPT --> EXCEPT_BC["CatchBlockStart<br/>try_start/try_end markers"]
        REGEX --> REGEX_BC["CreateRegExp<br/>Regex bytecode section"]
        UNICODE --> UNICODE_BC["UTF-16 string storage"]
    end
```

Sources: [tests/version-99-202602/sample.js:7-55](), [tests/version-99-202602/sample.hermes_dec_hdec:6-166]()

## Using Sample Files for Learning

### 1. Understanding Decompilation Output

The decompiler transforms bytecode into readable pseudo-code, though it notes instructions it cannot yet fully abstract.

**Example from Decompiled Output:**
- **Async Function**: `r4 = async function(a0) { ... }` [tests/version-99-202602/sample.hermes_dec_hdec:6]()
- **Environment Handling**: `StoreToEnvironment(env_register=1, slot_index=0, value_register=2);` [tests/version-99-202602/sample.hermes_dec_hdec:16]()
- **Control Flow**: `_fun7: for(var _fun7_ip = 0; ; ) switch(_fun7_ip) { ... }` [tests/version-99-202602/sample.hermes_dec_hdec:21]()

### 2. Tracing Control Flow and Exceptions

The sample files demonstrate how complex control flow like generators and try/catch blocks are represented. The decompiler uses a state-machine approach (`switch(_fun7_ip)`) to reconstruct the logic from flat bytecode.

**Exception Handling Example:**
- Try/Catch regions are marked: `case 34: // try_start_0` [tests/version-99-202602/sample.hermes_dec_hdec:34]()
- Catch blocks start with metadata: `CatchBlockStart(arg_register=5);` [tests/version-99-202602/sample.hermes_dec_hdec:138]()

### 3. Analyzing Environment and Closures

The decompiler tracks environment registers and closure variables.
- **Parent Environments**: `// Unsupported instruction: <GetParentEnvironment>: <Reg8: 1, UInt8: 0>;` [tests/version-99-202602/sample.hermes_dec_hdec:12]()
- **Closure Naming**: `var _closure0_slot0 = r7;` [tests/version-99-202602/sample.hermes_dec_hdec:109]()

## Workflow for Testing New JavaScript

To test your own JavaScript code:

1. **Write JavaScript**: Create a `.js` file in a version-specific folder (e.g., `version-99-202602/mytest.js`).
2. **Compile**: Use `hermesc -emit-binary -out=mytest.hbc mytest.js` [tests/build.sh:8]().
3. **Analyze**: Run the `hbc-file-parser`, `hbc-disassembler`, and `hbc-decompiler` on your new `.hbc` file [tests/build.sh:15-17]().
4. **Compare**: Check your output against the existing `sample.hermes_dec_hdec` to see how your code's patterns compare to known structures.

**Diagram: Testing Workflow**

```mermaid
graph LR
    subgraph "Your Workflow"
        YOUR_JS["your_code.js"]
        YOUR_HBC["your_code.hbc"]
        YOUR_HDEC["your_code.hermes_dec_hdec"]
    end
    
    subgraph "Reference"
        SAMPLE_JS["sample.js"]
        SAMPLE_HDEC["sample.hermes_dec_hdec"]
    end
    
    YOUR_JS --> YOUR_HBC
    YOUR_HBC --> YOUR_HDEC
    
    YOUR_JS -.->|compare patterns| SAMPLE_JS
    YOUR_HDEC -.->|compare logic| SAMPLE_HDEC
```

Sources: [tests/build.sh:1-18]()

## Regenerating Sample Files

The [tests/build.sh:1-18]() script is the source of truth for how to generate all sample outputs. It iterates through supported versions (84, 94, 99) and runs the full suite of analysis tools.

```bash
# Navigate to tests directory
cd tests/

# Run build script
./build.sh
```

**Prerequisites:**
- Hermes compiler (`hermesc`) and `hbcdump` must be available in the path specified in the script (defaulting to `~/hermes/build/bin/`) [tests/build.sh:8-10]().

## Next Steps

- **Detailed JavaScript walkthrough**: See [Sample JavaScript Code](#8.1) for line-by-line explanation of what each JavaScript feature produces in bytecode.
- **Output format guide**: See [Understanding Sample Outputs](#8.2) for detailed walkthrough of each output file format.
- **Build system and testing**: See [Build System and Testing](#8.3) for complete guide to compiling and analyzing your own JavaScript.

Sources: [tests/version-99-202602/sample.js:1-60](), [tests/version-99-202602/sample.hermes_dec_hdec:1-170](), [tests/build.sh:1-18]()

---

# Page: Sample JavaScript Code

# Sample JavaScript Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/version-94/sample.js](tests/version-94/sample.js)
- [tests/version-99-202602/sample.js](tests/version-99-202602/sample.js)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of the sample JavaScript code used for testing and demonstrating the capabilities of `hermes-dec`. The sample file, located at `tests/version-94/sample.js` and `tests/version-99-202602/sample.js`, serves as a comprehensive test case that exercises different aspects of the Hermes bytecode format and the decompilation pipeline.

For information about the compiled outputs of this code, see [8.2 Understanding Sample Outputs](). For instructions on building your own test cases, see [8.3 Build System and Testing]().

## Overview

The sample code in [tests/version-94/sample.js:1-60]() is a deliberately constructed test file that demonstrates a wide range of JavaScript features that translate into distinct bytecode patterns. The file contains approximately 60 lines of code that exercise:

*   **Async/await and generator functions**: Requiring special bytecode instructions and complex control flow.
*   **Exception handling**: Creating nested control flow graphs with specific exception handlers.
*   **Closure variable capture**: Demonstrating environment management and variable scoping in bytecode.
*   **Regular expressions**: Stored in a separate bytecode format within the HBC file.
*   **Unicode and escape sequences**: Testing string storage formats (ASCII vs. UTF-16).
*   **Recursive function calls**: Both direct and indirect recursion patterns.
*   **Complex expressions**: Involving type coercion, operator precedence, and BigInt (commented out in some versions).

Sources: [tests/version-94/sample.js:1-60](), [tests/version-99-202602/sample.js:1-60]()

## Function Declarations and Structure

The sample defines four named functions and one anonymous closure, each demonstrating different function types supported by Hermes.

### Function Mapping Architecture

```mermaid
graph TB
    subgraph "Global Scope"
        GLOBAL["Function&lt;global&gt;0<br/>Main execution context"]
    end
    
    subgraph "Async Function: testx"
        TESTX["NCFunction&lt;testx&gt;1<br/>async function testx(y)"]
        TESTX_WRAP["NCFunction&lt;?anon_0_testx&gt;2<br/>Generator wrapper"]
        TESTX_BODY["Function&lt;?anon_0_?anon_0_testx&gt;3<br/>Async generator body"]
    end
    
    subgraph "Generator Function: gen"
        GEN["NCFunction&lt;gen&gt;4<br/>function* gen()"]
        GEN_BODY["Function&lt;?anon_0_gen&gt;5<br/>Generator body"]
    end
    
    subgraph "Recursive Functions"
        ZE["Function&lt;ze&gt;6<br/>function ze()"]
        ZB["Function&lt;zb&gt;7<br/>Closure (var zb)"]
    end
    
    GLOBAL -- "CreateAsyncClosure" --> TESTX
    TESTX -- "wraps" --> TESTX_WRAP
    TESTX_WRAP -- "CreateGenerator" --> TESTX_BODY
    
    GLOBAL -- "CreateGeneratorClosure" --> GEN
    GEN -- "CreateGenerator" --> GEN_BODY
    
    GLOBAL -- "CreateClosure" --> ZE
    ZE -- "CreateClosure" --> ZB
    ZB -- "Recursive Call" --> ZB
    ZE -- "Recursive Call" --> ZE
```

**Bytecode Function Mapping Table:**

| Source Function | Type | Key Characteristics |
| :--- | :--- | :--- |
| `testx` | `NCFunction` | Async function using `GetBuiltinClosure` for `spawnAsync`. |
| `gen` | `NCFunction` | Generator function wrapper. |
| `ze` | `Function` | Regular function with environment creation for closures. |
| `zb` | `Function` | Closure accessing parent environment (captured `zb` variable). |

Sources: [tests/version-94/sample.js:7-50](), [tests/version-99-202602/sample.js:7-50]()

### Async and Generator Patterns

The `testx` async function [tests/version-94/sample.js:7-14]() demonstrates how Hermes implements async/await by wrapping the logic in a generator-like structure. This involves instructions such as `StartGenerator`, `SaveGenerator`, and `ResumeGenerator` to handle suspension points at `await` keywords.

The `gen` generator function [tests/version-94/sample.js:16-36]() demonstrates the use of `yield` [tests/version-94/sample.js:17]() and complex nested `try/catch` blocks. In bytecode, this results in multiple exception handler entries that map specific bytecode ranges to handler offsets.

Sources: [tests/version-94/sample.js:7-36](), [tests/version-99-202602/sample.js:7-36]()

## String Encoding and Identifiers

The sample demonstrates both string encoding formats used by Hermes: ASCII and UTF-16.

### String Storage Analysis

```mermaid
graph LR
    subgraph "ASCII Strings"
        S_HELLO["'Hello! Exception handling'"]
        S_A["'a'"]
        S_BONJOUR["'bonjour'"]
    end
    
    subgraph "UTF-16 Strings"
        S_UNICODE1["'dçdàçD°D+D'<br/>Contains non-ASCII"]
        S_UNICODE2["'D+D +D\u202f+D...'<br/>Contains \u202f and É"]
    end
    
    subgraph "Identifier Table"
        I_TESTX["'testx'"]
        I_CONSOLE["'console'"]
        I_LOG["'log'"]
    end
    
    S_UNICODE1 -.->|"Used in"| EXPR1["432 * 'dçdàçD°D+D'"]
    S_UNICODE2 -.->|"Used in"| EXPR2["42 + 'D+D +D...'"]
```

**Encoding Logic:**
*   **ASCII**: Used for strings containing only characters < 0x80, such as `'Hello! Exception handling'` [tests/version-94/sample.js:23]().
*   **UTF-16**: Used for strings with multibyte characters, such as the expression on line 28 containing `ç` and `à` [tests/version-94/sample.js:28]().
*   **Identifiers**: Strings used for property names (e.g., `console`, `log`) are stored in the identifier table with associated hashes for fast lookup.

Sources: [tests/version-94/sample.js:8,23,28](), [tests/version-99-202602/sample.js:8,23,28]()

## Regular Expression Bytecode

The sample defines a complex regular expression on line 55:
`test2 = /dkooDD JPOD D09D\n\\  @ .\r\n\t@ \x00 D+D  /gmi` [tests/version-94/sample.js:55]().

This is particularly interesting for analysis because:
1.  **Separate Format**: Regex patterns are not stored as standard Hermes bytecode but in a specialized regex bytecode format.
2.  **Compilation**: The `hermes-dec` parser must handle the `RegExp` section of the HBC file, which includes flags (global, multiline, ignoreCase) and the compiled matching state machine.
3.  **Instruction**: The global scope uses `CreateRegExp` to instantiate this object.

Sources: [tests/version-94/sample.js:55-56](), [tests/version-99-202602/sample.js:55-56]()

## Control Flow and Exception Handling

The `gen` function contains deeply nested `try/catch` blocks [tests/version-94/sample.js:18-35]().

### Nested Exception Handler Flow

```mermaid
graph TD
    subgraph "Function: gen()"
        START["Start"] --> TRY1["Try Block 1 (Line 18)"]
        TRY1 --> TRY2["Try Block 2 (Line 19)"]
        TRY2 --> GEN_NEXT["gen().next()"]
        
        GEN_NEXT -- "Exception" --> CATCH1["Catch Block 1 (Line 22)"]
        CATCH1 -- "Exception" --> CATCH2["Catch Block 2 (Line 26)"]
        
        CATCH2 --> TRY3["Try Block 3 (Line 27)"]
        TRY3 --> IF_COND["if(432 * '...' + 478)"]
        IF_COND -- "Exception" --> CATCH3["Catch Block 3 (Line 32)"]
    end
```

In the bytecode, these are represented as `ExceptionHandler` structures. Each handler defines a `start` and `end` offset. If an instruction within `[start, end)` throws, the VM jumps to the `target` offset. This structure is essential for `hermes-dec` to reconstruct high-level `try/catch` statements during the [5.2 Pass 1: Control Flow Analysis]() phase.

Sources: [tests/version-94/sample.js:18-35](), [tests/version-99-202602/sample.js:18-35]()

## Closure Variable Capture

The `ze` function [tests/version-94/sample.js:39-50]() demonstrates environment management. It defines a local variable `zb` which is a function that calls itself recursively.

### Environment Management Logic

*   **CreateEnvironment**: Function `ze` creates an environment to store `zb`.
*   **StoreToEnvironment**: The closure `zb` is stored in the environment.
*   **GetEnvironment / LoadFromEnvironment**: Inside the `zb` function [tests/version-94/sample.js:44](), the bytecode must retrieve the environment to access the `zb` variable for the recursive call.

This pattern is a primary target for the [5.5 Pass 4: Closure Variable Naming]() pass, which attempts to resolve these environment slots back to human-readable variable names.

Sources: [tests/version-94/sample.js:39-50](), [tests/version-99-202602/sample.js:39-50]()

---

# Page: Understanding Sample Outputs

# Understanding Sample Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/version-84/sample.hermes_dec_hasm](tests/version-84/sample.hermes_dec_hasm)
- [tests/version-84/sample.hermes_dec_hdec](tests/version-84/sample.hermes_dec_hdec)
- [tests/version-94/sample.hermes_dec_hasm](tests/version-94/sample.hermes_dec_hasm)
- [tests/version-94/sample.hermes_dec_hdec](tests/version-94/sample.hermes_dec_hdec)
- [tests/version-94/sample.hermes_pretty_hasm](tests/version-94/sample.hermes_pretty_hasm)
- [tests/version-94/sample.hermes_raw_hasm](tests/version-94/sample.hermes_raw_hasm)
- [tests/version-99-202602/sample.hermes_dec_hasm](tests/version-99-202602/sample.hermes_dec_hasm)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of the output files generated by hermes-dec's tools when analyzing bytecode. It explains how to read and interpret each output format: metadata summaries, instruction-level disassembly, and decompiled pseudo-code. The system handles multiple bytecode versions (e.g., v84, v94, v99), adapting its output to reflect changes in the Hermes instruction set and file structure.

Sources: [tests/version-94/sample.hermes_dec_hasm:1-51](), [tests/version-84/sample.hermes_dec_hasm:1-65](), [tests/version-94/sample.hermes_dec_hdec:1-65]()

## Output Format Overview

```mermaid
graph TD
    subgraph "Input Space"
        HBC_FILE["sample.hbc<br/>(Binary Bytecode)"]
    end
    
    subgraph "Code Entity Space (hermes-dec)"
        PARSER["hbc-file-parser<br/>(HBCReader)"]
        DISASM["hbc-disassembler<br/>(Instruction Parsing)"]
        DECOMPILE["hbc-decompiler<br/>(HermesDecompiler)"]
    end
    
    subgraph "Output Space"
        HEADER[".hermes_dec_header<br/>File Metadata"]
        HASM[".hermes_dec_hasm<br/>Disassembly"]
        HDEC[".hermes_dec_hdec<br/>Decompiled Code"]
    end
    
    HBC_FILE --> PARSER
    HBC_FILE --> DISASM
    HBC_FILE --> DECOMPILE
    
    PARSER --> HEADER
    DISASM --> HASM
    DECOMPILE --> HDEC
```

**Output Characteristics Comparison**

| Format | Tool | Verbosity | Use Case | Key Features |
|--------|------|-----------|----------|--------------|
| `.hermes_dec_header` | `hbc-file-parser` | Low | Quick metadata inspection | String table, function count, version |
| `.hermes_dec_hasm` | `hbc-disassembler` | High | Instruction-level analysis | Opcodes, register usage, jump targets |
| `.hermes_dec_hdec` | `hbc-decompiler` | Medium | Logic comprehension | Control flow reconstruction, variable naming |

Sources: [tests/version-94/sample.hermes_pretty_hasm:1-16](), [tests/version-94/sample.hermes_raw_hasm:1-16]()

## Header and Metadata Formats

The metadata output (often found within `.hermes_pretty_hasm` or generated by the file parser) summarizes the HBC structure.

### Global File Information
The header identifies the environment where the bytecode was compiled.
- **Bytecode version**: e.g., 94 or 99 [tests/version-94/sample.hermes_pretty_hasm:2]().
- **Source hash**: SHA1 of the original JS [tests/version-94/sample.hermes_pretty_hasm:3]().
- **Function/String count**: Inventory of file contents [tests/version-94/sample.hermes_pretty_hasm:4-5]().

### Global String Table
Strings are categorized by usage:
- **String**: Literal values [tests/version-94/sample.hermes_pretty_hasm:30]().
- **Identifier**: Property names and variable names [tests/version-94/sample.hermes_pretty_hasm:35]().

Sources: [tests/version-94/sample.hermes_pretty_hasm:1-51]()

## Disassembly Format (.hasm)

The `.hasm` file produced by `hbc-disassembler` provides a human-readable view of the virtual machine's operations.

### Function Header
Each function block begins with its metadata:
- **ID and Name**: e.g., `Function #0 "global"` [tests/version-94/sample.hermes_dec_hasm:1]().
- **Frame Size**: Number of registers allocated [tests/version-94/sample.hermes_dec_hasm:1]().
- **Param Count**: Number of arguments accepted [tests/version-94/sample.hermes_dec_hasm:1]().

### Instruction Breakdown

```mermaid
graph LR
    subgraph "HASM Instruction Components"
        OFFSET["Offset<br/>00000018"]
        OPCODE["Opcode<br/>PutById"]
        OPERANDS["Operands<br/>Reg8: 0, Reg8: 2, string_id: 17"]
        RESOLVED["Comment<br/># String: 'testx'"]
    end
    
    OFFSET --> OPCODE
    OPCODE --> OPERANDS
    OPERANDS --> RESOLVED
```

**Common Patterns in Disassembly:**
1. **Global Setup**: `DeclareGlobalVar` ensures identifiers exist in the global scope [tests/version-94/sample.hermes_dec_hasm:6-8]().
2. **Closure Creation**: `CreateClosure` or `CreateAsyncClosure` links a function ID to an environment [tests/version-94/sample.hermes_dec_hasm:10,15]().
3. **Property Access**: `PutById` and `GetByIdShort` perform object property operations [tests/version-94/sample.hermes_dec_hasm:12,18]().

Sources: [tests/version-94/sample.hermes_dec_hasm:1-51](), [tests/version-99-202602/sample.hermes_dec_hasm:1-51]()

## Decompiled Format (.hdec)

The `.hdec` output attempts to reconstruct the original logic into a JavaScript-like syntax.

### Register and Variable Mapping
The decompiler represents VM registers as `rN`.
- **Assignments**: `r0 = global;` [tests/version-94/sample.hermes_dec_hdec:66]().
- **Property Access**: `r2 = r4.testx;` [tests/version-94/sample.hermes_dec_hdec:19]().
- **Method Calls**: `r1 = r2.bind(r3)(r1);` [tests/version-94/sample.hermes_dec_hdec:26](). The `.bind()` syntax is used to represent the `this` context passing in bytecode calls.

### Control Flow Reconstruction
For complex structures like generators or loops, the decompiler uses a state-machine pattern:
- **Generator Loop**: Uses a `for...switch` pattern to handle `ResumeGenerator` and `SaveGenerator` points [tests/version-94/sample.hermes_dec_hdec:12-16]().
- **Jump Logic**: Replaces bytecode offsets with `case` labels and `_funN_ip` updates [tests/version-94/sample.hermes_dec_hdec:16]().

### Exception Handling
Try-catch blocks are marked with comments indicating the scope of the handler:
- **Markers**: `// try_start_0`, `// catch_target0` [tests/version-94/sample.hermes_dec_hdec:85,93]().
- **Entry**: `CatchBlockStart(arg_register=4);` [tests/version-94/sample.hermes_dec_hdec:94]().

Sources: [tests/version-94/sample.hermes_dec_hdec:1-140](), [tests/version-84/sample.hermes_dec_hdec:1-110]()

## Version-Specific Differences

The outputs vary significantly between bytecode versions, reflecting the evolution of the Hermes engine.

### Version 84 vs 94
- **Global Initialization**: Version 84 (often from React Native bundles) shows heavy initialization of `__DEV__`, `process`, and `NODE_ENV` [tests/version-84/sample.hermes_dec_hasm:5-46]().
- **Decompilation**: Version 84 bundles often feature deeply nested closures for module loading (e.g., `metroRequire`) [tests/version-84/sample.hermes_dec_hdec:89-110]().

### Version 99 (Modern Hermes)
- **New Opcodes**: Introduces instructions like `CreateFunctionEnvironment` [tests/version-99-202602/sample.hermes_dec_hasm:6]() and `PutByIdLoose` [tests/version-99-202602/sample.hermes_dec_hasm:12]().
- **Environment Handling**: Uses `StoreNPToEnvironment` for non-pointer environment storage [tests/version-99-202602/sample.hermes_dec_hasm:81]().

Sources: [tests/version-84/sample.hermes_dec_hasm:1-65](), [tests/version-99-202602/sample.hermes_dec_hasm:1-110]()

## Side-by-Side Comparison

| JavaScript Concept | Disassembly (.hasm) | Decompiled (.hdec) |
| :--- | :--- | :--- |
| **Variable Decl** | `<DeclareGlobalVar>: <string_id: 17>` | `testx = undefined;` |
| **Object Access** | `<GetByIdShort>: <Reg8: 3, Reg8: 2, ...>` | `r3 = r2.ze;` |
| **Function Call** | `<Call1>: <Reg8: 3, Reg8: 3, Reg8: 1>` | `r3 = r3.bind(r3)(r1);` |
| **RegExp** | `<CreateRegExp>: <Reg8: 3, ...>` | `r1 = /pattern/gmi;` |

Sources: [tests/version-94/sample.hermes_dec_hasm:6,18,22,23](), [tests/version-94/sample.hermes_dec_hdec:1,181,185,186]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/build.sh](tests/build.sh)
- [tests/test_regexp_bytecode_parser.py](tests/test_regexp_bytecode_parser.py)
- [tests/version-84/sample.hbc](tests/version-84/sample.hbc)
- [tests/version-94/sample.hbc](tests/version-94/sample.hbc)
- [tests/version-99-202602/sample.hbc](tests/version-99-202602/sample.hbc)
- [tests/version-99-202602/sample.hermes_dec_hdec](tests/version-99-202602/sample.hermes_dec_hdec)

</details>



This document describes the build and testing infrastructure in `hermes-dec`, specifically focusing on the `tests/build.sh` script that automates the process of compiling JavaScript test files and generating reference outputs. This system enables developers to validate parser implementations, test decompilation accuracy, and create sample files for documentation purposes.

For information about the sample JavaScript code itself, see **8.1 Sample JavaScript Code**. For understanding the generated output formats, see **8.2 Understanding Sample Outputs**.

## Overview

The `hermes-dec` testing system consists of a shell script that orchestrates multiple tools to create a complete set of test artifacts from a single JavaScript source file. The script compiles JavaScript to HBC bytecode using the official `hermesc` compiler, generates multiple disassembly formats using both Hermes native tools (`hbcdump`) and `hermes-dec` tools, and produces decompiled output for comparison across different bytecode versions.

**Sources:** [tests/build.sh:1-18]()

## Build System Architecture

The following diagram illustrates the complete build and testing workflow:

Title: Build System Data Flow
```mermaid
graph TB
    subgraph "Input Space"
        SAMPLEJS["sample.js<br/>JavaScript source"]
    end
    
    subgraph "Hermes Native Space"
        HERMESC["hermesc<br/>Hermes compiler<br/>~/hermes/build/bin/hermesc"]
        SAMPLEHBC["sample.hbc<br/>HBC bytecode file"]
        HBCDUMP["hbcdump<br/>~/hermes/build/bin/hbcdump"]
        RAWDISASM["sample.hermes_raw_hasm<br/>Raw disassembly"]
        PRETTYDISASM["sample.hermes_pretty_hasm<br/>Pretty disassembly"]
        OBJDISASM["sample.hermes_objdump_hasm<br/>Objdump-style disassembly"]
    end
    
    subgraph "Hermes-Dec Entity Space"
        FILEPARSER["hbc-file-parser<br/>Header inspector"]
        DISASSEMBLER["hbc-disassembler<br/>Disassembler"]
        DECOMPILER["hbc-decompiler<br/>Decompiler"]
        
        HEADER["sample.hermes_dec_header<br/>File structure"]
        HASM["sample.hermes_dec_hasm<br/>Disassembly"]
        HDEC["sample.hermes_dec_hdec<br/>Decompiled code"]
    end
    
    SAMPLEJS -->|"hermesc -emit-binary"| HERMESC
    HERMESC --> SAMPLEHBC
    
    SAMPLEHBC -->|"-raw-disassemble"| HBCDUMP
    HBCDUMP --> RAWDISASM
    
    SAMPLEHBC -->|"-pretty-disassemble"| HBCDUMP
    HBCDUMP --> PRETTYDISASM
    
    SAMPLEHBC -->|"-objdump-disassemble"| HBCDUMP
    HBCDUMP --> OBJDISASM
    
    SAMPLEHBC --> FILEPARSER
    FILEPARSER --> HEADER
    
    SAMPLEHBC --> DISASSEMBLER
    DISASSEMBLER --> HASM
    
    SAMPLEHBC --> DECOMPILER
    DECOMPILER --> HDEC
```

**Sources:** [tests/build.sh:7-17]()

## Prerequisites

The build system requires the following components to be installed and configured:

| Component | Purpose | Location |
|-----------|---------|----------|
| `hermesc` | Hermes bytecode compiler | `~/hermes/build/bin/hermesc` |
| `hbcdump` | Hermes native disassembler | `~/hermes/build/bin/hbcdump` |
| `hbc-file-parser` | Header and metadata inspector | `../hbc-file-parser` |
| `hbc-disassembler`| Bytecode disassembler | `../hbc-disassembler` |
| `hbc-decompiler`  | Bytecode to JS decompiler | `../hbc-decompiler` |

The script assumes a specific directory structure where the Hermes VM is built at `~/hermes/build/` and the `hermes-dec` tools are located in the parent directory of the `tests/` folder.

**Sources:** [tests/build.sh:8-17]()

## The build.sh Script Breakdown

The [tests/build.sh]() script performs the following operations in sequence:

### Script Initialization

```bash
#!/bin/bash
set -x
cd "$(dirname "$0")"
```

The script uses `set -x` to print each command before executing. It changes to the script's directory to ensure relative paths for the `hermes-dec` tools (`../hbc-*`) work correctly.

**Sources:** [tests/build.sh:1-5]()

### Compilation and Native Disassembly

The script first compiles the sample for the latest supported version (e.g., version 99) and generates reference files using the native Hermes toolset:

```bash
DIR="version-99-202602"
~/hermes/build/bin/hermesc -emit-binary -out=${DIR}/sample.hbc ${DIR}/sample.js

echo disassemble | ~/hermes/build/bin/hbcdump  -raw-disassemble ${DIR}/sample.hbc > ${DIR}/sample.hermes_raw_hasm
echo disassemble | ~/hermes/build/bin/hbcdump  -pretty-disassemble ${DIR}/sample.hbc > ${DIR}/sample.hermes_pretty_hasm
echo disassemble | ~/hermes/build/bin/hbcdump  -objdump-disassemble ${DIR}/sample.hbc > ${DIR}/sample.hermes_objdump_hasm
```

**Sources:** [tests/build.sh:7-12]()

### Multi-Version Analysis Loop

The core of the testing system is a loop that iterates through different Hermes bytecode versions (84, 94, 99) to verify `hermes-dec` compatibility:

```bash
for DIR in version-84 version-94 version-99-202602; do
    ../hbc-file-parser ${DIR}/sample.hbc > ${DIR}/sample.hermes_dec_header
    ../hbc-disassembler ${DIR}/sample.hbc ${DIR}/sample.hermes_dec_hasm
    ../hbc-decompiler ${DIR}/sample.hbc ${DIR}/sample.hermes_dec_hdec
done
```

Title: Multi-Version Test Execution
```mermaid
flowchart TD
    START["Start Multi-Version Loop"]
    V84["Process version-84"]
    V94["Process version-94"]
    V99["Process version-99-202602"]
    
    subgraph "Analysis Pipeline per Version"
        PARSE["hbc-file-parser"]
        DISASM["hbc-disassembler"]
        DECOMP["hbc-decompiler"]
    end
    
    START --> V84
    V84 --> PARSE
    PARSE --> DISASM
    DISASM --> DECOMP
    DECOMP --> V94
    V94 --> PARSE
    V94 -.-> V99
    V99 --> PARSE
```

**Sources:** [tests/build.sh:14-18]()

## Compiling Custom JavaScript Files

To analyze your own JavaScript files, you can mimic the steps in the build script:

1.  **Compile**: Use `hermesc` to generate the `.hbc` file.
2.  **Analyze**: Run the `hermes-dec` suite against the generated binary.

| Tool | Typical Usage | Output Description |
|------|---------------|--------------------|
| `hbc-file-parser` | `./hbc-file-parser file.hbc > out.txt` | Dumps headers, function offsets, and string tables. |
| `hbc-disassembler`| `./hbc-disassembler file.hbc out.hasm` | Creates a readable assembly listing of instructions. |
| `hbc-decompiler`  | `./hbc-decompiler file.hbc out.hdec` | Attempts to reconstruct JavaScript source code. |

**Sources:** [tests/build.sh:15-17]()

## Testing Regex Parsing

In addition to the shell-based integration tests, the system includes Python unit tests for specific subsystems like the Regular Expression bytecode parser.

```python
def test_regexp_with_quoted_backslash():
    d = decompile_regex(
        parse_regex(96, BytesIO(b'\x00\x00\x02...')),
    )
    assert d == r'/^https?:\/\/.*?\//'
```

These tests verify that the `parse_regex` and `decompile_regex` functions correctly handle complex escape sequences and patterns found in Hermes-specific regex bytecode.

**Sources:** [tests/test_regexp_bytecode_parser.py:14-24]()

## Output Verification

The build system produces `.hdec` files that contain the decompiled representation of the bytecode. For example, in `version-99`, the decompiler output includes metadata about closures and environments:

```javascript
r4 = async function(a0) { // Original name: testx, environment: r3
    r3 = awaitAsyncGenerator;
    // Unsupported instruction: 0000000c: <GetParentEnvironment>: <Reg8: 1, UInt8: 0>;
    r2 = function* (a0) { // Original name: ?anon_0_testx, environment: r1
        // ...
    }
}
```

If an instruction is not yet supported by the decompiler for a specific version, it is emitted as a comment (e.g., `// Unsupported instruction`). This allows developers to quickly identify gaps in version-specific instruction support.

**Sources:** [tests/version-99-202602/sample.hermes_dec_hdec:1-13]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [pyproject.toml](pyproject.toml)
- [snapcraft.yaml](snapcraft.yaml)

</details>



This guide provides technical information for developers who want to contribute to or extend `hermes-dec`. It covers the project structure, core subsystems, development workflow, and common tasks.

For detailed architecture information, see [Architecture Overview](#9.1). For guidance on extending the decompiler specifically, see [Extending the Decompiler](#9.2). For testing procedures, see [Testing and Validation](#9.3).

## Project Structure

The `hermes-dec` codebase is organized into several key directories:

```
hermes-dec/
├── src/
│   ├── parsers/                    # File and bytecode parsing
│   │   ├── hbc_opcodes/           # Version-specific instruction definitions
│   │   │   ├── hbc51.py
│   │   │   ├── hbc58.py
│   │   │   ├── hbc92.py
│   │   │   ├── hbc95.py
│   │   │   └── def_classes.py     # Shared classes for instructions
│   │   ├── hbc_file_parser.py     # HBCReader and file structure parsing
│   │   ├── hbc_bytecode_parser.py # Instruction-level parsing
│   │   ├── regexp_bytecode_parser.py
│   │   └── debug_info_parser.py
│   └── decompilation/
│       ├── defs.py                # Core data structures
│       ├── hbc_decompiler.py      # Main decompiler entry point
│       └── passes/                # Individual decompilation passes
├── utils/
│   ├── hermes_bytecode_structs_parser.py        # Generates hbc*.py
│   ├── hermes_bytecode_structs_table_gen.py     # Generates opcodes_table.html
│   ├── regex_bytecode_structs_parser.py
│   ├── git_tags.sh                              # Version mapping
│   └── original_hermes_bytecode_c_src/          # Source .def files
├── docs/
│   └── opcodes_table.html         # Generated documentation
└── test/
    ├── sample.js                  # Test JavaScript
    ├── sample.hasm                # Disassembly output
    └── build.sh                   # Build test files
```

The codebase follows a clear separation between:
- **Auto-generated code**: Files in `src/parsers/hbc_opcodes/hbc*.py` are generated by scripts in `utils/`
- **Core parsing logic**: Hand-written parsers that use the generated definitions
- **Decompilation logic**: Multi-pass transformation system
- **Code generation tools**: Scripts that process Hermes source files

Sources: Project directory structure; [pyproject.toml:41-46]()

## Core Components

```mermaid
graph TB
    subgraph "Parsing Layer"
        HBCReader["HBCReader<br/>(hbc_file_parser.py)"]
        BytecodeParser["hbc_bytecode_parser<br/>ParsedInstruction"]
        VersionModules["hbc{51,58,92,95}.py<br/>Instruction definitions"]
    end
    
    subgraph "Decompilation Pipeline"
        Decompiler["HermesDecompiler<br/>(defs.py)"]
        FunctionBody["DecompiledFunctionBody<br/>(defs.py)"]
        BasicBlock["BasicBlock<br/>(defs.py)"]
        Tokens["Token hierarchy<br/>(defs.py)"]
    end
    
    subgraph "Code Generation"
        Parser["hermes_bytecode_structs_parser.py"]
        TableGen["hermes_bytecode_structs_table_gen.py"]
        DefFiles["BytecodeList-*.def<br/>Builtins-*.def"]
    end
    
    subgraph "Entry Points"
        FileParser["hbc-file-parser"]
        Disassembler["hbc-disassembler"]
        DecompilerCLI["hbc-decompiler"]
    end
    
    DefFiles --> Parser
    DefFiles --> TableGen
    Parser --> VersionModules
    
    VersionModules --> HBCReader
    VersionModules --> BytecodeParser
    
    HBCReader --> FileParser
    HBCReader --> Disassembler
    HBCReader --> DecompilerCLI
    
    BytecodeParser --> Disassembler
    BytecodeParser --> DecompilerCLI
    
    DecompilerCLI --> Decompiler
    Decompiler --> FunctionBody
    FunctionBody --> BasicBlock
    FunctionBody --> Tokens
```

**Key Classes and Their Roles:**

| Component | File | Purpose |
|-----------|------|---------|
| `HBCReader` | [src/parsers/hbc_file_parser.py]() | Parses HBC file structure, headers, sections |
| `ParsedInstruction` | [src/parsers/hbc_bytecode_parser.py]() | Represents a decoded bytecode instruction |
| `HermesDecompiler` | [src/decompilation/defs.py]() | Main decompiler state object |
| `DecompiledFunctionBody` | [src/decompilation/defs.py]() | Represents a decompiled function with CFG and statements |
| `BasicBlock` | [src/decompilation/defs.py]() | Control flow graph node |
| `Token` subclasses | [src/decompilation/defs.py]() | Intermediate representation for decompiled code |
| `Instruction` | [src/parsers/hbc_opcodes/def_classes.py]() | Defines opcode structure, operands |

Sources: [pyproject.toml:41-43](); [src/parsers/hbc_file_parser.py](); [src/decompilation/defs.py]()

## Development Workflow

### Setting Up Development Environment

1. **Clone the repository**
   ```bash
   git clone https://github.com/P1sec/hermes-dec.git
   cd hermes-dec
   ```

2. **Install dependencies**
   `hermes-dec` uses `uv` for builds and requires Python 3.10+.
   ```bash
   pip install .
   # For development tools (generators)
   pip install .[codegen]
   # For testing
   pip install .[test]
   ```

3. **Verify setup**
   Run the CLI tools defined in `pyproject.toml`:
   ```bash
   hbc-file-parser --help
   hbc-disassembler --help
   hbc-decompiler --help
   ```

Sources: [pyproject.toml:2-40]()

### Making Changes

```mermaid
graph LR
    subgraph "Development Cycle"
        Edit["Edit Source Code"]
        Regen["Regenerate if needed"]
        Test["Run Tests"]
        Verify["Verify Output"]
    end
    
    Edit --> Regen
    Regen --> Test
    Test --> Verify
    Verify --> Edit
    
    subgraph "Regeneration Triggers"
        DefChange["Modified .def files"]
        VersionAdd["Added new version"]
    end
    
    DefChange --> Regen
    VersionAdd --> Regen
```

**Typical development tasks:**

1. **Parser improvements**: Edit files in `src/parsers/` directly.
2. **Decompiler enhancements**: Edit `src/decompilation/` files.
3. **Version support**: Add new `.def` files and regenerate.
4. **Bug fixes**: Identify issue, fix, test with sample files.

Sources: [pyproject.toml:41-46]()

## Code Generation System

The code generation system automatically creates Python modules from Hermes VM source definitions. This ensures compatibility with different bytecode versions.

### Generated Files

```mermaid
graph TB
    subgraph "Input Files"
        BytecodeList["BytecodeList-*.def<br/>Instruction definitions"]
        Builtins["Builtins-*.def<br/>Built-in functions"]
        Version["BytecodeVersion-*.h<br/>Version number"]
    end
    
    subgraph "Generation Scripts"
        StructParser["hermes_bytecode_structs_parser.py<br/>Per-version module generator"]
        TableGen["hermes_bytecode_structs_table_gen.py<br/>Cross-version table generator"]
    end
    
    subgraph "Generated Output"
        HBCModules["hbc51.py, hbc58.py, ..., hbc95.py<br/>Instruction classes<br/>OperandType definitions<br/>_opcode_to_instruction dict<br/>_builtin_function_names list"]
        HTMLTable["opcodes_table.html<br/>Version comparison table<br/>Opcode evolution"]
    end
    
    BytecodeList --> StructParser
    Builtins --> StructParser
    Version --> StructParser
    StructParser --> HBCModules
    
    BytecodeList --> TableGen
    Version --> TableGen
    TableGen --> HTMLTable
```

### Regeneration Process

When Hermes VM definitions are updated or a new version is added:

1. **Place source files** in `utils/original_hermes_bytecode_c_src/`:
   - `BytecodeList-<version>.def`
   - `BytecodeVersion-<version>.h`
   
   And in `utils/original_function_builtins_c_src/`:
   - `Builtins-<version>.def`

2. **Update version mapping** in `utils/git_tags.sh`.

3. **Run parser generator**:
   ```bash
   hermes-dec-regen-pydefs
   ```
   
4. **Run table generator**:
   ```bash
   hermes-dec-regen-html
   ```

Sources: [pyproject.toml:44-46]()

## Common Development Tasks

### Adding a New Instruction Handler

When the decompiler doesn't properly handle an instruction:

1. **Identify the instruction** in `src/parsers/hbc_opcodes/hbc*.py`.
2. **Locate the handler** in `src/decompilation/hbc_decompiler.py`.
3. **Add handling logic** in the appropriate pass (usually Pass 2).
4. **Generate appropriate tokens** from `src/decompilation/defs.py`.

Example flow for a hypothetical instruction:
```mermaid
graph LR
    Instruction["NewOp instruction<br/>detected in pass2"]
    --> Handler["Handle in transform_code"]
    --> Tokens["Create token sequence:<br/>LeftHandRegToken<br/>AssignmentToken<br/>RightHandRegToken"]
    --> Statement["Add to statements list"]
```

Sources: [src/decompilation/defs.py]()

### Improving Control Flow Recognition

To enhance control flow analysis (loops, conditionals):

1. **Examine Pass 1**: Control flow graph construction.
2. **Review `BasicBlock` attributes**: Anchor flags and jump targets.
3. **Update pattern matching** in Pass 3 for loops.
4. **Add `NestedFrame` handling** for new patterns.

Sources: [src/decompilation/defs.py]()

## Architecture Patterns

### Version Selection Pattern

The codebase uses a fallback mechanism for version compatibility. This allows handling intermediate versions without explicit support if the bytecode format hasn't changed.

```mermaid
graph TD
    Request["parse_bytecode(version=92)"]
    --> GetParser["get_parser(92)"]
    --> CheckExact{"Exact match<br/>hbc92.py exists?"}
    
    CheckExact -->|Yes| LoadExact["import hbc92"]
    CheckExact -->|No| FindClosest["Find closest version ≤ 92"]
    FindClosest --> LoadClosest["import hbc{closest}"]
    
    LoadExact --> Return["Return parser module"]
    LoadClosest --> Return
```

Sources: [src/parsers/hbc_bytecode_parser.py]()

### Multi-Pass Decompilation Pattern

The decompiler uses sequential refinement. Each pass reads state from `DecompiledFunctionBody`, adds new information, and does not modify previous pass results (except pattern rewriting).

```mermaid
graph TD
    Start["DecompiledFunctionBody created"]
    --> P1["Pass 1: set_metadata<br/>Build CFG, identify blocks"]
    --> P2["Pass 2: transform_code<br/>Convert to tokens"]
    --> P3["Pass 3: parse_forin_loops<br/>Recognize patterns"]
    --> P4["Pass 4: name_closure_vars<br/>Name variables"]
    --> Output["output_code<br/>Generate final code"]
```

Sources: [src/decompilation/defs.py]()

## Testing Strategy

### Manual Testing

1. **Compile test files**:
   ```bash
   cd test
   ./build.sh
   ```

2. **Test parsing**:
   ```bash
   hbc-file-parser test/sample.hbc
   ```

3. **Test disassembly**:
   ```bash
   hbc-disassembler test/sample.hbc > output.hasm
   ```

### Automated Testing

`hermes-dec` uses `pytest`. You can install the test dependencies via `pip install .[test]`.

Sources: [pyproject.toml:32, 54]()

## Next Steps

- For architectural deep-dive, see [Architecture Overview](#9.1)
- For decompiler extension guide, see [Extending the Decompiler](#9.2)
- For testing procedures, see [Testing and Validation](#9.3)
- For version support details, see [Bytecode Versions and Evolution](#2.2)
- For parser internals, see [Parsing System Architecture](#4)

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)
- [src/hermes_dec/disassembly/hbc_disassembler.py](src/hermes_dec/disassembly/hbc_disassembler.py)
- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)
- [src/hermes_dec/utils/regen_hbc_opcodes.ps1](src/hermes_dec/utils/regen_hbc_opcodes.ps1)

</details>



This document provides a comprehensive architectural overview of `hermes-dec` for developers who want to understand the system's design, contribute improvements, or extend its capabilities. It covers the core components, data flow patterns, key abstractions, and extension points.

## System Overview

`hermes-dec` is organized into three major subsystems that operate on Hermes bytecode files (HBC):

1.  **Parsing Infrastructure** - Core file and bytecode parsing capabilities.
2.  **Analysis Tools** - Command-line utilities for inspection and disassembly.
3.  **Decompilation Pipeline** - Multi-pass decompilation system.

These subsystems are designed to be modular, with the parsing infrastructure serving as a foundation for the analysis and decompilation tools.

## Core Components and Modules

### Primary Modules

```mermaid
graph TB
    subgraph "Entry Points"
        FILEPARSER["hbc-file-parser<br/>(hbc_file_parser.py)"]
        DISASM["hbc-disassembler<br/>(hbc_disassembler.py)"]
        DECOMP["hbc-decompiler<br/>(hbc_decompiler.py)"]
    end
    
    subgraph "Core Parsing Layer"
        HBCREADER["HBCReader<br/>(hbc_file_parser.py:99)"]
        BYTECODEPARSER["parse_hbc_bytecode<br/>(hbc_bytecode_parser.py:240)"]
        GETPARSER["get_parser<br/>(hbc_bytecode_parser.py:170)"]
    end
    
    subgraph "Decompilation System"
        HERMESDEC["HermesDecompiler<br/>(defs.py)"]
        FUNCBODY["DecompiledFunctionBody<br/>(defs.py)"]
        PASS1["pass1_set_metadata<br/>(pass1_set_metadata.py)"]
        PASS2["pass2_transform_code<br/>(pass2_transform_code.py)"]
        PASS3["pass3_parse_forin_loops<br/>(pass3_parse_forin_loops.py)"]
        PASS4["pass4_name_closure_vars<br/>(pass4_name_closure_vars.py)"]
    end
    
    subgraph "Version-Specific Modules"
        HBC51["hbc51.py"]
        HBC99["hbc99.py"]
        DEFCLASSES["def_classes.py<br/>Instruction<br/>OperandType"]
    end
    
    FILEPARSER --> HBCREADER
    DISASM --> HBCREADER
    DISASM --> BYTECODEPARSER
    DECOMP --> HBCREADER
    DECOMP --> HERMESDEC
    
    HBCREADER --> GETPARSER
    BYTECODEPARSER --> GETPARSER
    GETPARSER --> HBC51 & HBC99
    
    HERMESDEC --> FUNCBODY
    HERMESDEC --> PASS1
    PASS1 --> PASS2
    PASS2 --> PASS3
    PASS3 --> PASS4
    
    HBC51 & HBC99 -.-> DEFCLASSES
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:99-143](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-238](), [src/hermes_dec/decompilation/hbc_decompiler.py:15-78](), [src/hermes_dec/disassembly/hbc_disassembler.py:23-74]()

### Module Responsibilities

| Module | Primary Class/Function | Responsibility |
| :--- | :--- | :--- |
| `hbc_file_parser.py` | `HBCReader` | Parses HBC file structure, headers, strings, and function metadata [src/hermes_dec/parsers/hbc_file_parser.py:99](). |
| `hbc_bytecode_parser.py` | `parse_hbc_bytecode()` | Parses raw instruction streams into `ParsedInstruction` objects [src/hermes_dec/parsers/hbc_bytecode_parser.py:240](). |
| `hbc_bytecode_parser.py` | `get_parser()` | Selects version-appropriate parser module based on HBC version [src/hermes_dec/parsers/hbc_bytecode_parser.py:170](). |
| `hbc_disassembler.py` | `disassemble_function()` | Produces human-readable assembly output for a single function [src/hermes_dec/disassembly/hbc_disassembler.py:23](). |
| `hbc_decompiler.py` | `decompile_function()` | Orchestrates the multi-pass decompilation pipeline [src/hermes_dec/decompilation/hbc_decompiler.py:39](). |
| `def_classes.py` | `Instruction`, `OperandType` | Base classes for defining the bytecode instruction set [src/hermes_dec/parsers/hbc_opcodes/def_classes.py:41-44](). |

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:99-143](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-240](), [src/hermes_dec/decompilation/hbc_decompiler.py:39-95]()

## Data Flow Architecture

### File Processing Flow

The `HBCReader` performs a sequential parse of the binary file, using `ctypes.LittleEndianStructure` to map binary data to Python objects.

```mermaid
graph LR
    HBC["HBC File<br/>(Binary)"]
    
    GETREADER["get_header_reader<br/>(hbc_file_parser.py:144)"]
    READFILE["read_whole_file<br/>(hbc_file_parser.py:465)"]
    
    HEADER["header<br/>(magic, version, functionCount)"]
    FUNCHEADERS["function_headers<br/>(offset, bytecodeSize)"]
    STRINGS["strings<br/>(decoded List[str])"]
    
    PARSEDINST["ParsedInstruction<br/>(inst, args, original_pos)"]
    
    HBC --> GETREADER
    GETREADER --> READFILE
    READFILE --> HEADER
    HEADER --> FUNCHEADERS
    FUNCHEADERS --> STRINGS
    
    FUNCHEADERS --> PARSEBYTECODE["parse_hbc_bytecode<br/>(hbc_bytecode_parser.py:240)"]
    PARSEBYTECODE --> PARSEDINST
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:144-182](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-167]()

### Decompilation Pipeline Data Flow

The decompilation process is divided into discrete passes that transform the bytecode into a higher-level representation.

```mermaid
graph TB
    INPUT["Function ID<br/>+ HBCReader"]
    
    CREATE["Create DecompiledFunctionBody<br/>(hbc_decompiler.py:41)"]
    
    P1["pass1_set_metadata<br/>(Control Flow Graph)"]
    P2["pass2_transform_code<br/>(Instruction to Tokens)"]
    P3["pass3_parse_forin_loops<br/>(Loop Reconstruction)"]
    P4["pass4_name_closure_vars<br/>(Variable Naming)"]
    
    OUTPUT["output_code<br/>(hbc_decompiler.py:78)"]
    
    INPUT --> CREATE
    CREATE --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> OUTPUT
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]()

## Key Data Structures

### HBCReader - File Representation

The `HBCReader` class maintains the complete parsed representation of an HBC file, including string tables and function headers.

```mermaid
classDiagram
    class HBCReader {
        +header: LittleEndianStructure
        +function_headers: List[object]
        +strings: List[str]
        +bigint_values: List[int]
        +parser_module: module
        +file_buffer: BufferedReader
        +get_header_reader(version)
        +read_whole_file(file_descriptor)
    }
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:99-143]()

### ParsedInstruction - Bytecode Representation

The `ParsedInstruction` class encapsulates a single instruction, its opcode, and its resolved operands (e.g., string literals or function references).

```mermaid
classDiagram
    class ParsedInstruction {
        +inst: Instruction
        +arg1: object
        +arg2: object
        +arg3: object
        +arg4: object
        +arg5: object
        +arg6: object
        +original_pos: int
        +next_pos: int
        +hbc_reader: HBCReader
        +__repr__()
    }
```

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-167]()

## Version Management System

`hermes-dec` handles the evolution of the Hermes bytecode format through a version-specific parser selection mechanism. The `get_parser` function maintains a mapping of bytecode versions to modules (e.g., `hbc51` through `hbc99`).

```python
# Selection logic snippet
parser_module_tbl = {
    51: hbc51,
    # ...
    97: hbc97,
    98: hbc98,
    99: hbc99,
}
```

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-238]()

## Code Generation Infrastructure

The project uses automated scripts to generate the version-specific parser modules from Hermes source definitions. This ensures accuracy across the many versions of the Hermes engine.

*   `hermes_bytecode_structs_parser.py`: Processes `.def` files from the Hermes source to generate the `hbc*.py` modules.
*   `regen_hbc_opcodes.ps1`: Orchestrates the fetching of source codes and the execution of the parser generator.

**Sources:** [src/hermes_dec/utils/regen_hbc_opcodes.ps1:1-24]()

---

# Page: Extending the Decompiler

# Extending the Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/pass2_transform_code.py](src/hermes_dec/decompilation/pass2_transform_code.py)
- [src/hermes_dec/decompilation/pass4_name_closure_vars.py](src/hermes_dec/decompilation/pass4_name_closure_vars.py)
- [src/hermes_dec/utils/original_function_builtins_c_src/Builtins-hbc96.def](src/hermes_dec/utils/original_function_builtins_c_src/Builtins-hbc96.def)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def)
- [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc96.h](src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeVersion-hbc96.h)

</details>



This page provides guidance for developers who want to extend or modify the decompilation functionality in `hermes-dec`. It covers how to add support for new bytecode instructions, create custom decompilation passes, and modify the token-based intermediate representation used throughout the pipeline.

## Multi-Pass Architecture Overview

The decompiler uses a sequential multi-pass architecture where each pass operates on and refines a `DecompiledFunctionBody` object. The passes execute in order:

### Decompilation Data Flow
```mermaid
graph LR
    INPUT["HBCReader +<br/>function_header"]
    CREATE["Create<br/>DecompiledFunctionBody"]
    P1["pass1_set_metadata<br/>(Control Flow)"]
    P2["pass2_transform_code<br/>(Bytecode → Tokens)"]
    P3["pass3_parse_forin_loops<br/>(Pattern Recognition)"]
    P4["pass4_name_closure_vars<br/>(Environment Tracking)"]
    OUTPUT["output_code<br/>(Tokens → Text)"]
    
    INPUT --> CREATE
    CREATE --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> OUTPUT
    
    STATE["HermesDecompiler state<br/>• hbc_reader<br/>• calldirect_function_ids<br/>• indent_level"]
    
    STATE -.->|"passed to"| P1 & P2 & P3 & P4 & OUTPUT
```

**Key Data Structures**:

| Class | Location | Purpose |
|-------|----------|---------|
| `HermesDecompiler` | [src/hermes_dec/decompilation/defs.py:22-34]() | Global decompiler state and configuration. |
| `DecompiledFunctionBody` | [src/hermes_dec/decompilation/defs.py:120-155]() | Container for a function's decompiled state, including statements and basic blocks. |
| `TokenString` | [src/hermes_dec/decompilation/defs.py:294-306]() | Represents a single logical statement composed of a list of `Token` objects. |
| `BasicBlock` | [src/hermes_dec/decompilation/defs.py:43-101]() | Node in the control flow graph representing a linear sequence of instructions. |

Sources: [src/hermes_dec/decompilation/defs.py:22-306]()

## Adding Support for New Instructions

When a new Hermes bytecode version introduces instructions or you need to improve handling of existing ones, you'll primarily work in `pass2_transform_code.py`.

### Instruction Handling Pipeline
```mermaid
graph TB
    PARSER["parse_hbc_bytecode<br/>(yields ParsedInstruction)"]
    LOOP["for instruction in parse_hbc_bytecode"]
    EXTRACT["Extract operands<br/>op1-op6"]
    MATCH["if instruction.inst.name == ..."]
    CREATE["Create TokenString<br/>with appropriate tokens"]
    APPEND["Append to<br/>function_body.statements"]
    
    PARSER --> LOOP
    LOOP --> EXTRACT
    EXTRACT --> MATCH
    MATCH --> CREATE
    CREATE --> APPEND
    APPEND --> LOOP
    
    TOKENS["Token Types:<br/>• LHRT (LeftHandRegToken)<br/>• RHRT (RightHandRegToken)<br/>• AT (AssignmentToken)<br/>• RT (RawToken)<br/>• FTI (FunctionTableIndex)<br/>• JC/JNC (Jump tokens)"]
    
    CREATE -.->|uses| TOKENS
```

**Instruction Handling Pattern**:

Each instruction type follows this pattern in [src/hermes_dec/decompilation/pass2_transform_code.py:105-222]():

```python
# Example from pass2_transform_code.py
for instruction in parse_hbc_bytecode(function_header, state.hbc_reader):
    op1 = getattr(instruction, 'arg1', None)
    # ...
    if instruction.inst.name in ('Add', 'AddN'):
        lines.append(
            TS(
                [LHRT(op1), AT(), RHRT(op2), RT(' + '), RHRT(op3)],
                assembly=[instruction],
            )
        )
```

**Example: Call Instructions**

Call instructions require special handling for stack-based arguments. The decompiler calculates argument register indices based on the `frameSize`. See [src/hermes_dec/decompilation/pass2_transform_code.py:180-204]() for the `Call` pattern:

```python
elif instruction.inst.name in ('Call', 'CallLong'):
    args = []
    for register in reversed(
        range(
            function_header.frameSize - 7 - op3,
            function_header.frameSize - 7,
        )
    ):
        args += [RHRT(register), RT(', ')]
    lines.append(
        TS(
            [
                LHRT(op1),
                AT(),
                RHRT(function_header.frameSize - 7),
                RT('['),
                RHRT(op2),
                RT(']'),
                LPT(),
                *args[:-1],
                RPT(),
            ],
            assembly=[instruction],
        )
    )
```

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:105-222]()

## Token Type System

The decompiler uses a strongly-typed token system to represent code elements. All tokens inherit from the `Token` base class.

### Token Class Hierarchy
```mermaid
graph TB
    TOKEN["Token<br/>(base class)"]
    
    LHRT["LeftHandRegToken<br/>register: int"]
    RHRT["RightHandRegToken<br/>register: int"]
    AT["AssignmentToken<br/>' = '"]
    RT["RawToken<br/>token: str"]
    
    ENV_GET["GetEnvironmentToken<br/>register, nesting_level"]
    ENV_STORE["StoreToEnvironment<br/>env_register, slot_index, value_register"]
    ENV_LOAD["LoadFromEnvironmentToken<br/>register, slot_index"]
    
    FTI["FunctionTableIndex<br/>function_id, is_closure, etc."]
    
    JUMP_COND["JumpCondition<br/>target_address"]
    JUMP_NOT["JumpNotCondition<br/>target_address"]
    
    TOKEN --> LHRT & RHRT & AT & RT
    TOKEN --> ENV_GET & ENV_STORE & ENV_LOAD
    TOKEN --> FTI
    TOKEN --> JUMP_COND & JUMP_NOT
```

**Special Token Categories**:

| Category | Purpose | Examples |
|----------|---------|----------|
| Register tokens | Reference VM registers | `LeftHandRegToken`, `RightHandRegToken` |
| Environment tokens | Closure variable access | `GetEnvironmentToken`, `StoreToEnvironment`, `LoadFromEnvironmentToken` |
| Control flow tokens | Jumps and branches | `JumpCondition`, `JumpNotCondition`, `SwitchImm` |
| Function tokens | Function references | `FunctionTableIndex` |
| Generator tokens | Generator state | `StartGenerator`, `SaveGenerator`, `ResumeGenerator` |

Sources: [src/hermes_dec/decompilation/defs.py:298-493]()

## Creating New Decompilation Passes

A decompilation pass is a function that takes `HermesDecompiler` state and a `DecompiledFunctionBody`, then modifies the function body in-place.

### Pass Logic Flow
```mermaid
graph LR
    INPUT_STATE["HermesDecompiler<br/>state"]
    INPUT_BODY["DecompiledFunctionBody<br/>function_body"]
    
    PASS["pass_function<br/>(state, function_body)"]
    
    ITERATE["Iterate over<br/>function_body.statements"]
    ANALYZE["Analyze tokens<br/>and patterns"]
    MODIFY["Modify tokens,<br/>add nested_frames,<br/>update attributes"]
    
    OUTPUT_BODY["Modified<br/>function_body"]
    
    INPUT_STATE --> PASS
    INPUT_BODY --> PASS
    PASS --> ITERATE
    ITERATE --> ANALYZE
    ANALYZE --> MODIFY
    MODIFY --> OUTPUT_BODY
```

### Example: Pass 4 Structure

The closure variable naming pass at [src/hermes_dec/decompilation/pass4_name_closure_vars.py:50-163]() demonstrates key patterns:

1.  **Track state across statements**: It uses `function_body.local_items` to store `Environment` objects [src/hermes_dec/decompilation/pass4_name_closure_vars.py:61]().
2.  **Match specific token types**: It iterates through `line.tokens` and uses `isinstance(token, ...)` to find environment instructions [src/hermes_dec/decompilation/pass4_name_closure_vars.py:68]().
3.  **Replace tokens in-place**: When a closure variable is identified, it replaces raw environment tokens with descriptive `RawToken` names like `_closure0_slot1` [src/hermes_dec/decompilation/pass4_name_closure_vars.py:121-162]().
4.  **Silence instructions**: Instructions like `GetEnvironment` are removed from the final output by setting `line.tokens = []` [src/hermes_dec/decompilation/pass4_name_closure_vars.py:100]().

Sources: [src/hermes_dec/decompilation/pass4_name_closure_vars.py:50-163]()

## Working with Version-Specific Instructions

Instruction definitions are generated from Hermes `.def` files. For example, version 96 is defined in `BytecodeList-hbc96.def`.

### Instruction Generation
```mermaid
graph TB
    DEF_FILE["BytecodeList-hbc96.def<br/>(Hermes source)"]
    PARSER["hermes_bytecode_structs_parser.py"]
    MODULE["hbc96.py<br/>(generated)"]
    
    INST_CLASS["Instruction definition<br/>• name: e.g. NewObject<br/>• operands: e.g. Reg8"]
    
    DEF_FILE --> PARSER
    PARSER --> MODULE
    MODULE --> INST_CLASS
```

**Operand Types**:
Hermes instructions use specific operand types defined in the `.def` files, such as `Reg8`, `Reg32`, `UInt8`, `UInt16`, `Addr8`, and `Addr32` [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def:67-73]().

**Instruction Variants**:
Instructions often have "Long" variants (e.g., `NewObjectWithBuffer` vs `NewObjectWithBufferLong`) which use larger bit-width operands for the same logical operation [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def:88-89]().

Sources: [src/hermes_dec/utils/original_hermes_bytecode_c_src/BytecodeList-hbc96.def:1-110]()

## Best Practices

1.  **Use typed tokens**: Always prefer using specific `Token` subclasses (like `LHRT` or `RHRT`) over `RawToken` when referencing registers. This allows subsequent passes to perform analysis on the registers.
2.  **Preserve assembly context**: When creating a `TokenString`, always pass the original `ParsedInstruction` in the `assembly` list. This is critical for debugging and mapping decompiled code back to bytecode.
3.  **Handle Frame Size**: When implementing call instructions, remember that arguments are relative to the `frameSize`. The `this` argument and parameters are typically found at fixed offsets from the end of the frame [src/hermes_dec/decompilation/pass2_transform_code.py:180-204]().
4.  **Environment Tracking**: If adding support for new closure-related instructions, ensure they are integrated into `pass4_name_closure_vars.py` so variable names are resolved correctly across function boundaries.

Sources: [src/hermes_dec/decompilation/pass2_transform_code.py:1-222](), [src/hermes_dec/decompilation/defs.py:22-306]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [tests/build.sh](tests/build.sh)
- [tests/test_regexp_bytecode_parser.py](tests/test_regexp_bytecode_parser.py)
- [tests/version-99-202602/sample.hermes_dec_hdec](tests/version-99-202602/sample.hermes_dec_hdec)

</details>



## Purpose and Scope

This page describes testing methodologies and validation procedures for `hermes-dec`. It covers the test infrastructure, manual testing workflows, parser validation against reference implementations, and cross-version compatibility testing. For information about the overall architecture, see [9.1 Architecture Overview]().

---

## Test Infrastructure

The `hermes-dec` project maintains a test suite in the `tests/` directory that provides sample files and tooling for manual validation and regression testing.

### Test Directory Structure

The test infrastructure consists of versioned directories containing JavaScript source files and their compiled bytecode counterparts.

| Component | Purpose | File Path |
|-----------|---------|-----------|
| Source JavaScript | Test case with diverse language features | [tests/version-99-202602/sample.js:1-60]() |
| Compiled Bytecode | Binary HBC file generated from `sample.js` | [tests/version-99-202602/sample.hbc:1-13]() |
| Build Script | Automates compilation and tool execution | [tests/build.sh:1-21]() |
| Reference Outputs | Disassembly from official Hermes `hbcdump` tool | [tests/version-99-202602/sample.hermes_raw_hasm:1-377](), [tests/version-99-202602/sample.hermes_pretty_hasm:1-569]() |

### Sample Test Case Features

The `sample.js` file (within versioned test directories) deliberately includes complex JavaScript constructs to exercise the parser and decompiler:

- **Async functions** with `await` expressions.
- **Generator functions** with `yield`.
- **Try-catch exception handling** with nested blocks.
- **Regular expressions** for testing the regex parser.
- **Closure variables** and environment access.
- **String operations** and Unicode escape sequences.

Sources: [tests/version-99-202602/sample.js:1-60](), [tests/version-99-202602/sample.hermes_dec_hdec:6-170]()

---

## Build and Test Workflow

The testing workflow involves compiling source JavaScript using the official Hermes compiler (`hermesc`), generating reference disassemblies using `hbcdump`, and comparing them against `hermes-dec` outputs.

### Test Execution Pipeline

```mermaid
graph TB
    subgraph "Test Preparation"
        JS["sample.js<br/>Source JavaScript"]
        HERMESC["hermesc compiler<br/>~/hermes/build/bin/hermesc"]
        HBC["sample.hbc<br/>Compiled bytecode"]
    end
    
    subgraph "Reference Tool Validation"
        HBCDUMP["hbcdump tool<br/>~/hermes/build/bin/hbcdump"]
        RAW["sample.hermes_raw_hasm<br/>Raw disassembly"]
        PRETTY["sample.hermes_pretty_hasm<br/>Pretty disassembly"]
    end
    
    subgraph "hermes-dec Tool Execution"
        PARSER["hbc-file-parser"]
        DISASM["hbc-disassembler"]
        DECOMPILE["hbc-decompiler"]
        
        HEADER["sample.hermes_dec_header<br/>File structure"]
        HASM["sample.hermes_dec_hasm<br/>Disassembly"]
        HDEC["sample.hermes_dec_hdec<br/>Decompiled code"]
    end
    
    subgraph "Validation"
        COMPARE["Manual comparison<br/>Reference vs hermes-dec"]
    end
    
    JS -->|"hermesc -emit-binary"| HERMESC
    HERMESC --> HBC
    
    HBC -->|"hbcdump -raw-disassemble"| HBCDUMP
    HBCDUMP --> RAW
    HBC -->|"hbcdump -pretty-disassemble"| HBCDUMP
    HBCDUMP --> PRETTY
    
    HBC --> PARSER
    HBC --> DISASM
    HBC --> DECOMPILE
    
    PARSER --> HEADER
    DISASM --> HASM
    DECOMPILE --> HDEC
    
    RAW --> COMPARE
    PRETTY --> COMPARE
    HEADER --> COMPARE
    HASM --> COMPARE
    HDEC --> COMPARE
```

Sources: [tests/build.sh:1-18]()

### Running the Build Script

The `build.sh` script automates the complete test workflow for multiple bytecode versions (e.g., version 84, 94, 99):

```bash
for DIR in version-84 version-94 version-99-202602; do
    ../hbc-file-parser ${DIR}/sample.hbc > ${DIR}/sample.hermes_dec_header
    ../hbc-disassembler ${DIR}/sample.hbc ${DIR}/sample.hermes_dec_hasm
    ../hbc-decompiler ${DIR}/sample.hbc ${DIR}/sample.hermes_dec_hdec
done
```

Sources: [tests/build.sh:14-18]()

---

## Validating Parser Correctness

### Unit Testing: Regular Expression Parser

The project includes specific unit tests for the Regular Expression bytecode parser in `tests/test_regexp_bytecode_parser.py`. This validates that the binary regex format used by Hermes is correctly decoded into standard JavaScript regex strings.

| Test Function | Target | Logic |
|--------------|--------|-------|
| `test_escaping_character_sequences` | `escape` | Validates escaping of forward slashes [tests/test_regexp_bytecode_parser.py:10-11]() |
| `test_regexp_with_quoted_backslash` | `decompile_regex` | Validates full parsing of complex binary regex data [tests/test_regexp_bytecode_parser.py:14-23]() |

Sources: [tests/test_regexp_bytecode_parser.py:1-24]()

### Instruction Parsing Validation

Validation is performed by comparing the output of `hbc-disassembler` with `hbcdump`. Key metrics include:
1. **Opcode Mapping**: Ensuring the numeric opcode in the binary maps to the correct instruction name.
2. **Operand Decoding**: Verifying that registers (e.g., `Reg8`), constants (e.g., `UInt16`), and string indices are extracted correctly.
3. **Environment Tracking**: Validating instructions like `CreateFunctionEnvironment` and `GetParentEnvironment` which are critical for decompilation.

Sources: [tests/version-99-202602/sample.hermes_dec_hdec:1-13](), [tests/build.sh:10-12]()

---

## Decompilation Validation

The decompiler's correctness is validated by inspecting the output in `sample.hermes_dec_hdec`.

### Decompilation Mapping

```mermaid
graph LR
    subgraph "Bytecode Space"
        INST_ENV["CreateFunctionEnvironment<br/>Reg8: 3, UInt8: 0"]
        INST_GET["GetParentEnvironment<br/>Reg8: 1, UInt8: 0"]
        INST_STORE["StoreToEnvironment<br/>env_register=1, slot_index=3"]
    end
    
    subgraph "Decompiled Code Entity"
        ENV_VAR["r3 // environment"]
        ENV_REF["r1 // parent environment"]
        ENV_SLOT["_closure0_slot0"]
    end
    
    INST_ENV -.-> ENV_VAR
    INST_GET -.-> ENV_REF
    INST_STORE -.-> ENV_SLOT
```

Sources: [tests/version-99-202602/sample.hermes_dec_hdec:1-24]()

### Semantic Validation Points

- **Control Flow Reconstruction**: The decompiler uses a `switch(_fun7_ip)` loop pattern to represent complex control flow and `try/catch` blocks. Validation ensures that `case` labels in the decompiled output correspond to the correct bytecode offsets.
- **Environment and Closures**: Validation checks if `LoadFromEnvironmentToken` and `StoreToEnvironment` instructions correctly identify variables captured in closures.
- **Unsupported Instructions**: The decompiler explicitly marks instructions it cannot yet represent as high-level JS (e.g., `// Unsupported instruction: <CreateFunctionEnvironment>`), allowing developers to identify gaps in the implementation.

Sources: [tests/version-99-202602/sample.hermes_dec_hdec:1-60](), [tests/version-99-202602/sample.hermes_dec_hdec:101-125]()

---

## Cross-Version Compatibility

Compatibility is maintained by running the test suite against multiple versions of the Hermes bytecode.

1. **Version Selection**: The `get_parser` logic is validated by ensuring `hbc-file-parser` can read headers from `version-84`, `version-94`, and `version-99` files without error.
2. **Instruction Set Evolution**: By comparing the `sample.hermes_dec_hasm` across versions, developers validate that opcode changes or new operand types in newer HBC versions (like version 99) are correctly handled by the generated parser modules.

Sources: [tests/build.sh:14-18]()

---

# Page: Glossary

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