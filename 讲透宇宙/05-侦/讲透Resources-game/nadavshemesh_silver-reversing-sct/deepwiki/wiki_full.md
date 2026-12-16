# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/img/silver_alpha.png](docs/img/silver_alpha.png)
- [docs/img/silver_logo.png](docs/img/silver_logo.png)
- [docs/index.md](docs/index.md)
- [readme.md](readme.md)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



`silver-reversing-sct` is a C toolchain designed to read, decompile, modify, and compile internal binary scripts (`.sct`) of the 1999 action-RPG *Silver* (developed by Spiral House and published by Infogrames) to and from a human-readable scripting dialect known as `.tsct` ("Translated SCT") [readme.md:3-17](). 

The toolchain consists of three core components:
1. **Binary Reverse Engineering** — Parsing the proprietary five-section binary layout of `.sct` files, including header fields, script tables, code streams, data objects, and link tables [readme.md:15-18]().
2. **Decompiler (`disasm_file`)** — Translates binary `.sct` streams into structured `.tsct` scripts backed by catalog lookups for game functions and variables [sct/convert/convert.c:82-107]().
3. **Compiler (`asm_file`)** — Tokenizes and parses `.tsct` text files back into valid binary `.sct` files ready to be loaded by the game engine [sct/convert/convert.c:109-171]().

```mermaid
graph TD
    A[".sct Binary File"] --> B["disasm_file (sct/convert/convert.c)"]
    B --> C["sct_f Structure & Object Model"]
    C --> D[".tsct Human-Readable Script"]
    D --> E["asm_file (sct/convert/convert.c)"]
    E --> F[".sct Compiled Binary File"]

    sub:Sources["Sources: sct/convert/convert.c:82-171"]
```

Sources: [readme.md:3-17](), [sct/convert/convert.c:82-171]()

---

## Toolchain Architecture & Workflow

The core architecture revolves around the `sct_f` file structure, which maintains pointers to script tables, code sections, data sections, and reference link tables [sct/convert/convert.c:82-171](). When executing operations, `main` dispatches to either `disasm_file` or `asm_file`, utilizing pattern matching engines and object structures (`code_obj`, `data_obj`, `expression`, `expr_obj`) to represent instructions and data [sct/convert/convert.c:82-171](), [sct/structure/object.h:9-62]().

```mermaid
graph TD
    Sub["sct.c Main Dispatch"] --> Dis["disasm_file (sctbin.c)"]
    Sub --> Asm["asm_file (sctasm.c)"]
    
    Dis --> SF["sct_f File Object"]
    Asm --> SF
    
    SF --> CO["code_obj (object.h)"]
    SF --> DO["data_obj (object.h)"]
    SF --> EX["expression (object.h)"]

    sub:Sources["Sources: sct/convert/convert.c:82-171, sct/structure/object.h:9-62"]
```

Sources: [sct/convert/convert.c:82-171](), [sct/structure/object.h:9-62]()

---

## Getting Started: Building and Running sct.exe

For details on building the executable via `gcc`, configuring `cmd.txt`, using command-line flags, and managing output file conventions, see [Getting Started: Building and Running sct.exe](#1.1).

To build the toolchain from source using `gcc`, run the compilation command linking all necessary parser, game, utility, and printing modules [readme.md:61-67]():

```bash
gcc -I .\ .\utils.c .\sct\sct.c .\sct\structure\object.c .\sct\structure\pattern.c .\sct\print\asm\console.c .\sct\game\gamefunc.c .\sct\convert\convert.c .\sct\convert\asm\sctasm.c .\sct\convert\bin\sctbin.c .\sct\catalog.c .\file\fileutils.c .\sct\print\bin\console.c .\sct\game\gamevar.c .\sct\print\bin\file.c .\sct\print\asm\file.c -o .\sct.exe
```

The compiled binary `sct.exe` accepts an operation mode and a target file path [readme.md:41-48]():
```
Usage: ./sct.exe [operation] [full_path_to_sct/tsct file]
```

Sources: [readme.md:41-67]()

---

## Repository Map

For a comprehensive tour of top-level directories (`sct/`, `file/`, `eng/`, `docs/`, `out/`) and their specific code modules, see [Repository Map](#1.2).

The repository is organized into distinct functional directories separating binary conversion logic, file utilities, documentation catalogs, dialogue tools, and decompiled script corpora.

Sources: [readme.md:22-39](), [docs/index.md:1-27]()

---

# Page: Getting Started: Building and Running sct.exe

# Getting Started: Building and Running sct.exe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmd.txt](cmd.txt)
- [docs/img/silver_alpha.png](docs/img/silver_alpha.png)
- [docs/img/silver_logo.png](docs/img/silver_logo.png)
- [out/david.tsct](out/david.tsct)
- [out/fuge.tsct](out/fuge.tsct)
- [out/jennifer.tsct](out/jennifer.tsct)
- [readme.md](readme.md)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



This page covers the technical procedures for building the `sct.exe` toolchain using GCC, invoking its command-line interface (CLI) for decompilation and compilation operations, understanding input/output conventions, and reviewing repository exclusion rules.

---

## Building `sct.exe` via GCC

The toolchain is written in standard C and compiled using GCC. The build invocation compiles core utilities, pattern engines, binary parsers (`sctbin.c`), assembly compilers (`sctasm.c`), game registries, and output printers into a single executable `sct.exe`.

### Build Command
Run the following GCC command from the root repository directory [readme.md:63-67](), [cmd.txt:2-3]():

```bash
gcc -I .\ .\utils.c .\sct\sct.c .\sct\structure\object.c .\sct\structure\pattern.c .\sct\print\asm\console.c .\sct\game\gamefunc.c .\sct\convert\convert.c .\sct\convert\asm\sctasm.c .\sct\convert\bin\sctbin.c .\sct\catalog.c .\file\fileutils.c .\sct\print\bin\console.c .\sct\game\gamevar.c .\sct\print\bin\file.c .\sct\print\asm\file.c -o .\sct.exe
```

### Build Components Table
| Component Source | Role in Executable |
| :--- | :--- |
| `sct/sct.c` | Core SCT file structure parsing (`form_structure`), script offset calculation, and table lookups [sct/sct.c:1-123]() |
| `sct/convert/convert.c` | Orchestration entry points for disassembly (`disasm_file`) and assembly (`asm_file`) [sct/convert/convert.c:82-171]() |
| `sct/convert/bin/sctbin.c` | Binary script parsing, pattern matching, and code object generation |
| `sct/convert/asm/sctasm.c` | Assembly tokenization, syntax analysis, and token-join rules |
| `sct/structure/object.c` | Data structures (`code_obj`, `data_obj`, `expression`, `expr_obj`) initialization and printing [sct/structure/object.c:1-177]() |
| `file/fileutils.c` | File system utilities and GCC backup routines (`backup_file_gcc`) |

Sources: [readme.md:61-67](), [cmd.txt:1-4](), [sct/sct.c:86-112]()

---

## CLI Usage and Operation Flags

The compiled executable `sct.exe` accepts an operation mode flag followed by the full file path to the target `.sct` or `.tsct` script [readme.md:41-48](), [cmd.txt:5-9]():

```bash
.\sct.exe [operation] [full_path_to_sct/tsct file]
```

### Operation Modes
* **`0` (Decompile):** Reads a compiled binary `.sct` script and produces a human-readable text representation (`.tsct`) [readme.md:43](), [cmd.txt:6]().
* **`1` (Compile):** Reads a `.tsct` script and compiles it back into the binary `.sct` format expected by Silver's game engine [readme.md:44](), [cmd.txt:8]().

### Example Invocations
1. **Decompiling a level script (`veranda.sct`):**
   ```bash
   .\sct.exe 0 "D:\SteamLibrary\steamapps\common\Silver\silver\levels\gno\veranda\veranda.sct"
   ```
   *Generated output:* `veranda.tsct` created in the same directory [readme.md:50-54]().

2. **Compiling back to binary (`veranda.tsct`):**
   ```bash
   .\sct.exe 1 "D:\SteamLibrary\steamapps\common\Silver\silver\levels\gno\veranda\veranda.tsct"
   ```
   *Generated output:* Overwrites or creates `veranda.sct` [readme.md:56-59]().

Sources: [readme.md:41-59](), [cmd.txt:1-9]()

---

## Decompilation and Compilation Execution Flow

When an operation is dispatched, the CLI validates the file path using a regular expression check (`is_filepath_valid`) [sct/sct.c:3-17]() to ensure the extension matches `*.sct` or `*.tsct` (case-insensitive). 

```mermaid
graph TD
  A["User CLI Input"] --> B["is_filepath_valid (sct.c)"]
  B --> C{"Operation Flag"}
  C -->|0: Decompile| D["disasm_file (convert.c)"]
  C -->|1: Compile| E["asm_file (convert.c)"]
  
  D --> F["form_structure (sct.c)"]
  F --> G["build_scripts_order (sctbin.c)"]
  G --> H["disasm_script (convert.c)"]

  E --> I["tokenize_next_section (sctasm.c)"]
  I --> J["asm_read_code_block (sctasm.c)"]

  subCodeSpace["Code Entity Space"]
  D -.-> subCodeSpace
  E -.-> subCodeSpace

  style A fill:#f9f,stroke:#333,stroke-width:2px
  style D fill:#bbf,stroke:#333,stroke-width:2px
  style E fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 1: CLI Dispatch and Pipeline Execution Flow*

Sources: [sct/sct.c:3-17](), [sct/convert/convert.c:82-171]()

---

## Decompile (`disasm_file`) vs Compile (`asm_file`) Implementation

The C backend handles file transformation through two primary orchestrators defined in `sct/convert/convert.c`:

```mermaid
graph TD
  subgraph Decompilation_Pipeline ["Decompilation Pipeline (disasm_file)"]
    DF["disasm_file(filepath)"] --> BK1["backup_file_gcc(filepath)"]
    BK1 --> FS["form_structure(file)"]
    FS --> BSO["build_scripts_order(sct_file)"]
    BSO --> BDL["build_data_from_link_table(sct_file)"]
    BDL --> DS_LOOP["For each script: disasm_script()"]
  end

  subgraph Compilation_Pipeline ["Compilation Pipeline (asm_file)"]
    AF["asm_file(filepath)"] --> BK2["backup_file_gcc(filepath)"]
    BK2 --> INIT["Allocate sct_f structure"]
    INIT --> BSL["build_scripts_lables_and_order()"]
    BSL --> BDS["build_data_section()"]
    BDS --> TK_LOOP["tokenize_next_section() & asm_read_code_block()"]
  end

  style Decompilation_Pipeline fill:#eee,stroke:#333,stroke-width:1px
  style Compilation_Pipeline fill:#eee,stroke:#333,stroke-width:1px
```
*Figure 2: Pipeline Execution Details in convert.c*

### Decompile Operations (`disasm_file`)
1. Creates a safety backup of the source file via `backup_file_gcc` [sct/convert/convert.c:83]()
2. Parses binary headers via `form_structure` [sct/convert/convert.c:90](), [sct/sct.c:86-112]()
3. Resolves script boundaries and link tables via `build_scripts_order` and `build_data_from_link_table` [sct/convert/convert.c:94-95]()
4. Iterates over all scripts, invoking `disasm_script` to map binary tokens to identified patterns (`bin_identify_cp`) [sct/convert/convert.c:98-103]()

### Compile Operations (`asm_file`)
1. Backs up the input `.tsct` text file via `backup_file_gcc` [sct/convert/convert.c:110]()
2. Initializes a new `sct_f` binary representation structure [sct/convert/convert.c:116-121]()
3. Scans labels and sections via `build_scripts_lables_and_order` and `build_data_section` [sct/convert/convert.c:128-129]()
4. Tokenizes script blocks and parses assembly tokens via `asm_read_code_block` [sct/convert/convert.c:143-147]()

Sources: [sct/convert/convert.c:82-171](), [sct/sct.c:86-112]()

---

## Output Directory Conventions and Safety

* **In-Place Generation:** Output files (`.tsct` or `.sct`) are written directly to the same directory as the input file path supplied to the CLI [readme.md:50-59]().
* **Overwriting Warning:** The toolchain **overwrites** existing files without prompting. Users are strongly advised to create backups prior to execution [readme.md:41-42]().

Sources: [readme.md:41-42], [readme.md:50-59]()

---

## Repository Ignores (`.gitignore`)

To keep the development and reverse engineering workspace clean, the `.gitignore` configuration excludes IDE metadata, system stack dumps, and batch translation helper scripts [.gitignore:1-7]():

```text
.vscode/
vscode/
\.vscode/
*.stackdump
ps_make_scts.txt
scts.txt
trans_all.ps1
```

Sources: [.gitignore:1-7]()

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/silver_alpha.png](docs/img/silver_alpha.png)
- [docs/img/silver_logo.png](docs/img/silver_logo.png)
- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [eng.exe](eng.exe)
- [eng/eng.c](eng/eng.c)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a technical tour of the top-level directories and file organization within the `silver-reversing-sct` repository [readme.md:1-82](). Understanding the layout of `sct/`, `file/`, `eng/`, `docs/`, and `out/` is essential for navigating the codebase, locating conversion pipelines, game semantics registries, auxiliary tooling, and generated artifact corpora.

---

## Top-Level Directory Layout

The repository is divided into functional units handling binary translation, auxiliary file manipulation, documentation catalogs, and compiled script outputs. 

```mermaid
graph TD
    Root["silver-reversing-sct root"] --> Sct["sct/ (Core Engine & Pipelines)"]
    Root --> File["file/ (File & Path Utilities)"]
    Root --> Eng["eng/ (Dialogue Tool)"]
    Root --> Docs["docs/ (Format Specs & Catalogs)"]
    Root --> Out["out/ (Script Corpus & Mods)"]

    Sct --> SctFiles["sct.c, sctbin.c, sctasm.c, pattern.c, object.c"]
    File --> FileFiles["fileutils.c, fileutils.h"]
    Eng --> EngFiles["eng.c"]
    Docs --> DocFiles["format.md, gamevars.md, catalogs"]
    Out --> OutFiles["level scripts, definition files, mods/"]
```
*Sources: [readme.md:1-82](), [file/fileutils.h:1-19](), [eng/eng.c:1-77]()*

---

## Detailed Directory Breakdown

### The `sct/` Directory
The `sct/` directory houses the core reverse-engineering, decompiler (`sctbin.c`), compiler (`sctasm.c`), pattern matching engine (`pattern.c`), object model (`object.c`), and game semantics registries (`gamefunc.c`, `gamevar.c`, `catalog.c`). It is organized into subdirectories:
- `sct/structure/`: Contains internal AST and representation structures (`object.c`) and pattern definitions (`pattern.c`).
- `sct/convert/`: Contains the binary parser and decompiler (`sctbin.c`), the assembly compiler (`sctasm.c`), and general dispatch conversion logic (`convert.c`).
- `sct/game/`: Implements game-specific function registries (`gamefunc.c`) and game variable resolution (`gamevar.c`).
- `sct/print/`: Contains file and console serialization handlers for both assembly (`print/asm/`) and binary (`print/bin/`) formats.

```mermaid
graph TD
    subgraph "Natural Language Space: Core Subsystems"
        Decompiler["Binary Decompiler Pipeline"]
        Compiler["Assembly Compiler Pipeline"]
        PatternEngine["Pattern Matching Engine"]
        GameSemantics["Game Semantics Layer"]
        PrintSubsys["Serialization & Printing"]
    end

    subgraph "Code Entity Space: Module Files"
        SctBin["sct/convert/bin/sctbin.c"]
        SctAsm["sct/convert/asm/sctasm.c"]
        Pattern["sct/structure/pattern.c"]
        Object["sct/structure/object.c"]
        GameFunc["sct/game/gamefunc.c"]
        GameVar["sct/game/gamevar.c"]
        PrintFileBin["sct/print/bin/file.c"]
        PrintFileAsm["sct/print/asm/file.c"]
    end

    Decompiler --> SctBin
    Compiler --> SctAsm
    PatternEngine --> Pattern
    PatternEngine --> Object
    GameSemantics --> GameFunc
    GameSemantics --> GameVar
    PrintSubsys --> PrintFileBin
    PrintSubsys --> PrintFileAsm
```
*Sources: [readme.md:63-67]()*, [sct/convert/bin/sctbin.c](), [sct/convert/asm/sctasm.c](), [sct/structure/pattern.c](), [sct/structure/object.c](), [sct/game/gamefunc.c](), [sct/game/gamevar.c]()*

### The `file/` Directory
The `file/` directory provides utility functions for path manipulation, directory extraction, filename extraction without extensions, and file size querying [file/fileutils.h:1-19]().
- `file/fileutils.c`: Implements POSIX/GCC-compatible file operations such as `getFileSize()`, `getDir()`, `getFilename()`, `getFilenameNoExt()`, `getFilenameExt()`, and `backup_file_gcc()` [file/fileutils.c:3-166]().
- `file/fileutils.h`: Declares path buffer constants (`MAX_FILENAME`, `MAX_PATH`, `MAX_DIR_PATH`) and function prototypes [file/fileutils.h:1-19]().

Sources: [file/fileutils.c:1-166](), [file/fileutils.h:1-19]()

### The `eng/` Directory
The `eng/` directory contains auxiliary tooling for handling game dialogue files (`.eng`).
- `eng/eng.c`: Implements an XOR-based cipher/decipher tool (`xor_file()`) that converts `.eng` dialogue binary blobs into readable decoded files (`.dec`) and vice versa using a sliding XOR key sequence starting at `0x52` incremented by `0x54` per byte [eng/eng.c:10-54]().

Sources: [eng/eng.c:1-77]()

### The `docs/` Directory
The `docs/` directory contains documentation markdown files detailing the `.sct` binary format layout, script tables, code sections, data types, link tables, and generated catalogs for game variables and functions [docs/sct/code.md:1-197](), [docs/sct/data.md:1-31](), [docs/sct/link.md:1-47](), [docs/sct/script.md:1-32]().

Sources: [docs/sct/code.md:1-197](), [docs/sct/data.md:1-31](), [docs/sct/link.md:1-47](), [docs/sct/script.md:1-32]()

### The `out/` Directory
The `out/` directory contains the complete corpus of decompiled script artifacts (`.tsct`), non-level definition scripts (`weapons.tsct`, `chartemp.tsct`, etc.), and mod case studies such as the Easier Bell Password mod (`out/mods/easier_bell_pwd/`) [readme.md:21-34]().

Sources: [readme.md:21-34]()

---

# Page: The .sct Binary Format

# The .sct Binary Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/veranda_img.png](docs/img/veranda_img.png)
- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/format.md](docs/sct/format.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [docs/sct/veranda.sct](docs/sct/veranda.sct)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)

</details>



## Purpose and Scope
This page provides a high-level overview of the binary file structure and execution semantics used by Silver's `.sct` level scripting files [docs/sct/format.md:3-7](). These files define game events, character interactions, item states, and script logic that are interpreted in real-time by the game engine [docs/sct/format.md:4-7](). For deep technical specifications, consult the child pages linked below.

Sources: `docs/sct/format.md:3-7`

---

## Binary File Structure Overview
A binary `.sct` file is organized into five sequential sections, parsed using little-endian byte ordering [docs/sct/format.md:28-32](). 

```mermaid
graph TD
    title ["Figure 1: SCT Binary Layout to Documentation Mapping"]
    BinaryFile["".sct Binary File [docs/sct/format.md:28-39]()""] --> Header[""1. Header [docs/sct/format.md:34]()""]
    BinaryFile --> CodeSec[""2. Code Section [docs/sct/format.md:35]()""]
    BinaryFile --> ScriptTable[""3. Script Offset Table [docs/sct/format.md:36]()""]
    BinaryFile --> DataSec[""4. Data Section [docs/sct/format.md:37]()""]
    BinaryFile --> LinkTable[""5. Link Table [docs/sct/format.md:38]()""]

    Header --> HDetails[""File metadata & offsets [docs/sct/format.md:34]()""]
    CodeSec --> CDetails[""Bytecode streams, code blocks, control flow [docs/sct/code.md:4-25]()""]
    ScriptTable --> SDetails[""Script index pointers calculated from code section offset [docs/sct/script.md:4-7]()""]
    DataSec --> DDetails[""Integers, arrays, null-terminated strings [docs/sct/data.md:4-11]()""]
    LinkTable --> LDetails[""DATA_CODE / DATA_DS runtime address resolution [docs/sct/link.md:14-23]()""]
```
Sources: `docs/sct/format.md:28-39`, `docs/sct/code.md:4-25`, `docs/sct/script.md:4-7`, `docs/sct/data.md:4-11`, `docs/sct/link.md:14-23`

---

## Predefined Script Execution Rules
Level scripts adhere to strict runtime execution conventions based on their ordering within the script table [docs/sct/format.md:41-45]().

```mermaid
graph TD
    title ["Figure 2: Execution Rules to Script Entity Mapping"]
    ExecutionRules[""Predefined Execution Rules [docs/sct/format.md:41-45]()""] --> Rule1[""First Script: Main Entry / on_load [docs/sct/format.md:43]()""]
    ExecutionRules --> Rule2[""Second Script: Infinite Loop [docs/sct/format.md:44]()""]
    ExecutionRules --> Rule3[""Third Script: Room Exit [docs/sct/format.md:45]()""]

    Rule1 --> ScriptStruct1[""script / code_obj structure [docs/sct/code.md:9-27]()""]
    Rule2 --> ScriptStruct2[""script / code_obj structure [docs/sct/code.md:9-27]()""]
    Rule3 --> ScriptStruct3[""script / code_obj structure [docs/sct/code.md:9-27]()""]
```
Sources: `docs/sct/format.md:41-45`, `docs/sct/code.md:9-27`

---

## Sub-Topics and Child Pages

### 2.1 Header, Script Table and Code Section
For details, see [Header, Script Table and Code Section](#2.1).

The header and script table define the entry points and layout boundaries of the script file [docs/sct/format.md:34-36](), [docs/sct/script.md:4-7](). The script table contains 4-byte offsets relative to the start of the code section [docs/sct/script.md:5-6](). The code section itself houses bytecode instructions grouped into sized code blocks [docs/sct/code.md:31-34](), along with control-flow structures such as `if`, `else`, `switch`, and `while` loops [docs/sct/code.md:40-125]().

Sources: `docs/sct/format.md:34-36`, `docs/sct/code.md:31-125`, `docs/sct/script.md:4-7`

### 2.2 Data Section and Link Table
For details, see [Data Section and Link Table](#2.2).

The data section stores raw values including integer literals, integer arrays, and ASCII strings [docs/sct/data.md:4-11](). Because data items require proper alignment and variable references point into this section [docs/sct/data.md:15-18](), [docs/sct/link.md:5-7](), the link table maps code and data references to absolute runtime addresses using `DATA_CODE` (`0x40`) and `DATA_DS` (`0xC0`) marker bytes [docs/sct/link.md:14-23]().

Sources: `docs/sct/data.md:4-18`, `docs/sct/link.md:5-23`

### 2.3 The .tsct Language
For details, see [The .tsct Language](#2.3).

To enable human editing and reverse engineering, the toolchain translates binary sections into `.tsct`, a clean assembly-like representation [docs/sct/format.md:10](). This dialect introduces explicit data sections (`._DATA`), predefined execution blocks (`._on_load`, `._infinite_loop`, `._on_exit`), and high-level expressions, comments, and function calls.

Sources: `docs/sct/format.md:10`, `docs/sct/code.md:4-25`

---

# Page: Header, Script Table and Code Section

# Header, Script Table and Code Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



## Purpose and Scope
This page details the binary structure and parsing logic of the first three components of a Silver `.sct` binary script file: the file header, the script offset table, and the code section. It covers how file headers are decoded into structure metadata, how script offsets are resolved from the script table, and how the decompiler consumes the bytecode token stream into structured code objects (`code_obj`) and control-flow blocks using the pattern engine.

Sources: `[sct/sct.c:1-123]()`, `[sct/convert/convert.c:18-80]()`

---

## Header Structure and Offsets
The `.sct` binary file begins with a fixed-layout header (conventionally 32 bytes or `0x20` bytes) that defines the offsets and sizes of all subsequent sections. The decompiler parses this header using `form_structure()`, which reads specific 4-byte integers from absolute offsets within the file stream (`[sct/sct.c:86-112]()`).

The table below outlines the core header fields extracted by `form_structure`:

| Offset | Field Name | Description | Code Entity / Struct Field |
| :--- | :--- | :--- | :--- |
| `0x04` | Number of Scripts | Total count of scripts contained in the file | `sct_s->num_of_scripts` `[sct/sct.c:89]()` |
| `0x08` | Main Script Offset | Entry point script index/offset | `sct_s->main_script_off` `[sct/sct.c:92]()` |
| `0x0C` | Script Table Offset | Byte offset where the script offset array begins | `sct_s->script_table_off` `[sct/sct.c:95]()` |
| `0x10` | Data Section Size | Size of the data section in bytes | `sct_s->data_sec_size` `[sct/sct.c:99]()` |
| `0x14` | Data Section Offset | Byte offset where the data section begins | `sct_s->data_sec_off` `[sct/sct.c:102]()` |
| `0x18` | Link Table Size | Number of entries in the link table | `sct_s->link_table_size` `[sct/sct.c:105]()` |
| `0x1C` | Link Table Offset | Byte offset where the link table begins | `sct_s->link_table_off` `[sct/sct.c:108]()` |

```mermaid
graph TD
    File["FILE* sctfile"] -->|fseek to 0x04| ReadNum["fread num_of_scripts"]
    File -->|fseek to 0x08| ReadMain["fread main_script_off"]
    File -->|fseek to 0x0C| ReadStOff["fread script_table_off"]
    File -->|fseek to 0x10| ReadDsSize["fread data_sec_size"]
    File -->|fseek to 0x14| ReadDsOff["fread data_sec_off"]
    File -->|fseek to 0x18| ReadLtSize["fread link_table_size"]
    File -->|fseek to 0x1C| ReadLtOff["fread link_table_off"]
    
    ReadNum --> Struct["sct_s structure object"]
    ReadMain --> Struct
    ReadStOff --> Struct
    ReadDsSize --> Struct
    ReadDsOff --> Struct
    ReadLtSize --> Struct
    ReadLtOff --> Struct

    subCode ["Code Entity: form_structure() in sct/sct.c"]
    style subCode fill:none,stroke:none
```
Sources: `[sct/sct.c:86-112]()`

---

## Script Offset Resolution
The script table is an array of 4-byte integers located at `script_table_off`. Each entry represents a word offset pointing into the code section. The code section itself starts immediately after the header at offset `0x20` (`[docs/sct/script.md:5-14]()`).

Two primary functions handle script offset resolution in `sct/sct.c`:
1. `get_script_off(int script_num, sct_f* sf)`: Seeks directly into the file stream at the computed table offset, reads the 4-byte script offset word, and converts it to a file byte offset via `script_offset * 4 + 0x20` (`[sct/sct.c:19-35]()`).
2. `get_script_offset(int script_num, sct_f* sf)`: Retrieves the offset from an in-memory cached `script_table` array populated during parsing (`[sct/sct.c:37-47]()`).
3. `get_script_offset_sorted(int script_num, sct_f* sf)`: Sorts a copy of the script table using `qsort` and `cmp_nums` to resolve scripts sequentially regardless of binary table order (`[sct/sct.c:60-78]()`).

```mermaid
graph TD
    Input["get_script_off(script_num, sf)"] --> Check["Verify script_num < num_of_scripts"]
    Check --> CalcTable["table_offset = script_table_off + (script_num + 1) * 4"]
    CalcTable --> FSeek["fseek(sf->file, table_offset, SEEK_SET)"]
    FSeek --> FRead["fread(&script_offset, 4, 1, sf->file)"]
    FRead --> Convert["file_offset = (script_offset * 4) + 0x20"]
    Convert --> Output["Return byte offset"]

    subCode ["Code Entity: get_script_off() in sct/sct.c"]
    style subCode fill:none,stroke:none
```
Sources: `[sct/sct.c:19-78]()`, `[docs/sct/script.md:4-24]()`

---

## Bytecode Token Stream and Opcode Encoding
Once a script's offset is resolved, `disasm_script()` reads the script header (size in words) and loads the raw bytecode token stream into memory (`[sct/convert/convert.c:18-47]()`). 

The bytecode interpreter stream consists of instruction tokens, literal values (`0x00000002` followed by a number), variables, control flow headers, and expressions (`[docs/sct/code.md:31-188]()`).

### Control Flow and Structural Tokens
- **Code Blocks**: Declared using token `0xFFFFFFFC` followed by a 4-byte size indicator (`[docs/sct/code.md:31-37]()`).
- **If Statements**: Encoded as `0x00000001 0x00000000` followed by an expression and a code block (`[docs/sct/code.md:94-98]()`).
- **Else Statements**: Encoded as `0x00000001 0x00000001` followed by a code block (`[docs/sct/code.md:105-108]()`).
- **While Loops**: Encoded as `0x00000001 0x00000007` followed by an expression and a code block (`[docs/sct/code.md:120-123]()`).
- **Switch Statements**: Encoded with header `0x00000001 0x00000009`, case counts, default case offsets, case values, case target offsets, an expression, and a code block containing all cases (`[docs/sct/code.md:40-74]()`).

### Disassembly Data Flow
The decompiler iterates over the token stream, invoking the pattern matching engine via `bin_identify_cp()` to recognize known instruction patterns, creating `code_obj` structures, and assembling them into doubly-linked syntax tree nodes (`[sct/convert/convert.c:48-80]()`).

```mermaid
graph TD
    Disasm["disasm_script()"] --> ReadHeader["Read script_len (words)"]
    ReadHeader --> ReadTokens["fread bin_tokens into script_code_ptr"]
    ReadTokens --> Loop{"tokens_read < script_len"}
    Loop -->|Yes| Identify["bin_identify_cp(script->script_code_ptr)"]
    Identify --> Match{"res.is_identified"}
    Match -->|Yes| CreateObj["bin_create_code_obj(res.match, res.vars, ...)"]
    CreateObj --> MakeNode["create_node(co)"]
    MakeNode --> Insert["insert_node(script->code_nodes, code_node)"]
    Insert --> AdvPtr["Advance token_ptr"]
    AdvPtr --> Loop
    Match -->|No| AdvPtr
    Loop -->|No| Return["Return script*"]

    subCode ["Code Entity: disasm_script() in sct/convert/convert.c"]
    style subCode fill:none,stroke:none
```
Sources: `[sct/convert/convert.c:18-80]()`, `[docs/sct/code.md:31-188]()`, `[sct/structure/object.h:50-62]()`

---

# Page: Data Section and Link Table

# Data Section and Link Field

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)
- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)

</details>



This page details the binary layout of the data section and the link table within Silver `.sct` binary scripts. It covers how raw binary blobs are interpreted into distinct types (strings, integers, arrays, and pointers), the mechanics of `DATA_CODE` and `DATA_DS` link references, and how the decompiler uses the link table to perform boundary reconstruction via `build_data_from_link_table` [sct/convert/bin/sctbin.c:43]().

---

## Data Object Layout and Types

The data section of an `.sct` binary contains raw bytes representing application state, string literals, configuration parameters, and arrays used by script code blocks. Because the underlying storage is untyped, the decompiler relies on structural heuristics and link table analysis to classify data into specific formats:

1. **Integer Literals**: 4-byte scalar values aligned on 4-byte boundaries.
2. **Integer Arrays**: Consecutive 4-byte integers grouped together.
3. **Strings**: Null-terminated ASCII sequences. Because strings can be of arbitrary length, padding bytes (`0x00`, `0xAA`, or random memory residues) are appended to maintain 4-byte alignment [docs/sct/data.md:15-18]().
4. **Data Pointers**: References pointing to other data elements, explicitly tracked by the link table [docs/sct/data.md:26]().

In the decompiler codebase, each discovered entity in the data section is encapsulated by the `data_obj` structure managed inside `sct/convert/bin/sctbin.c` [sct/convert/bin/sctbin.c:122-170]().

### Diagram: Natural Language Types to Code Entities (`data_obj`)

```mermaid
graph TD
    A["RawBinaryBlob"] --> B["data_obj"]
    B --> C["id_Field"]
    B --> D["byte_size_Field"]
    B --> E["references_Field"]
    B --> F["data_references_Field"]
    B --> G["data_Pointer"]
    
    H["StringLiteral"] -.-> B
    I["IntegerArray"] -.-> B
    J["ScalarInteger"] -.-> B
    
    style A fill:#fff,stroke:#333,stroke-width:1px
    style B fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [docs/sct/data.md:5-29](), [sct/convert/bin/sctbin.c:122-170]()*

Sources: [docs/sct/data.md:5-29](), [sct/convert/bin/sctbin.c:122-170]()

---

## Link Table Structure and References

The link table bridges code execution instructions with runtime memory locations in the data section [docs/sct/link.md:5](). Each link entry is precisely 4 bytes long, comprising a 3-byte offset and a 1-byte type prefix [docs/sct/link.md:9](). 

During binary parsing (`build_data_from_link_table`), the engine extracts these references and evaluates their high-order byte prefix to determine whether they target the code section or the data section [sct/convert/bin/sctbin.c:66-80]():

- **`DATA_CODE` (Prefix `0x40`)**: Indicates a data reference located inside the code section. The offset is measured from the beginning of the code section (`0x24`) [docs/sct/link.md:15-18]().
- **`DATA_DS` (Prefix `0xC0`)**: Indicates a nested data reference located within the data section itself. The offset is measured from the beginning of the data section [docs/sct/link.md:20-23]().

### Diagram: Link Table Resolution Architecture

```mermaid
graph TD
    A["LinkTableOffset"] --> B["fread_refs"]
    B --> C["Check_Prefix_Byte"]
    C -->|0x40000000| D["Ref_Is_Code"]
    C -->|0xC0000000| E["Ref_Is_Data"]
    
    D --> F["Calculate_Code_Offset"]
    E --> G["Calculate_Data_Offset"]
    
    F --> H["build_data_from_link_table"]
    G --> H
    
    style A fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [docs/sct/link.md:9-23](), [sct/convert/bin/sctbin.c:43-110]()*

Sources: [docs/sct/link.md:9-23](), [sct/convert/bin/sctbin.c:43-110]()

---

## Boundary Reconstruction

Determining where one data object ends and the next begins is a core challenge in decompiling untyped binary scripts. The toolchain solves this via **boundary reconstruction** inside `build_data_from_link_table` [sct/convert/bin/sctbin.c:43]().

1. **Reference Collection**: The parser scans the link table to discover all referenced indices into the data section [sct/convert/bin/sctbin.c:59-80]().
2. **Sorting and Grouping**: Distinct reference IDs are sorted using `qsort` and compared against `compare_data_obj_ids` [sct/convert/bin/sctbin.c:136-137]().
3. **Size Calculation**: The byte size of a data object is derived by calculating the distance (in 4-byte words) between consecutive references. For the final item in the table, the size is determined by measuring up to the start of the link table offset [sct/convert/bin/sctbin.c:140-150]().
4. **Data Word Patching**: If raw words need adjustment during recompilation or analysis, `replace_data_word_in_data_obj_by_offset` updates the matching `data_obj` buffer directly [sct/convert/bin/sctbin.c:25-41]().

> **Note on Unused Variables**: Variables that are never referenced in the link table will not have explicit entries. Consequently, the decompiler groups unreferenced trailing bytes into the preceding variable's allocation window. This does not impact runtime execution since unreferenced data is inert [docs/sct/link.md:46-47]().

Sources: [docs/sct/link.md:46-47](), [sct/convert/bin/sctbin.c:25-170]()

---

# Page: The .tsct Language

# The .tsct Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/exbarrac.tsct](out/exbarrac.tsct)
- [out/veranda.tsct](out/veranda.tsct)
- [sct/convert/asm/sctasm.h](sct/convert/asm/sctasm.h)
- [sct/print/asm/file.c](sct/print/asm/file.c)
- [sct/print/bin/console.c](sct/print/bin/console.c)
- [sct/print/bin/console.h](sct/print/bin/console.h)
- [sct/sct.h](sct/sct.h)
- [utils.c](utils.c)
- [utils.h](utils.h)

</details>



## Purpose and Scope
This page details the `.tsct` text assembly language used by the `silver-reversing-sct` toolchain. The `.tsct` dialect serves as a human-readable, editable intermediary format representing compiled Silver (1999) `.sct` binary scripts. It structures low-level bytecode into high-level constructs including data definitions (`._DATA`), runtime execution lifecycle handlers (`._on_load`, `._infinite_loop`, `._on_exit`), subroutines (`._SCRIPT_X`), control flow statements (`if`, `switch`), and expression trees.

Sources: `[sct/print/asm/file.c:1-196]()`, `[out/veranda.tsct:1-137]()`

---

## 1. File Structure and Top-Level Sections

A `.tsct` source file divides into a global data definition block followed by execution blocks and subroutine labels. 

### The `._DATA` Section
The `._DATA` block defines persistent data objects, coordinate vectors, strings, arrays, and complex embedded structures such as enemy generation parameters. Data objects are referenced throughout the script code using labels (e.g., `init_position`, `VAR_20`).

```tsct
._DATA
	init_position	{ -6883, 0, -3005 }	
	VAR_20	{ -5933, 2000, -3650, -5493, 2200, -3457 }	
	VAR_33	"no"	
	enemy_gen_script	{ 0, 1, 5, VAR_20, 8, 1, 4, 2, 5, VAR_21, 9, 0, 1, 1, -1 }	
```

### Lifecycle and Entry Points
Every level script defines three mandatory lifecycle hooks that map to specific script execution slots in the binary runtime:
* `._on_load`: Executed once when the room or level script is loaded into memory. Used to spawn background sounds, set up background music (`play_bgm`), and evaluate initial room states.
* `._infinite_loop`: Executed continuously on every game tick while the script remains active.
* `._on_exit`: Executed when the player leaves the room or the script terminates, handling state persistence and room clearing flags.

### Subroutines (`._SCRIPT_X`)
Modular logic blocks are defined using numerical or symbolic labels prefixed with `._SCRIPT_`. These are invoked dynamically via bytecode execution calls from lifecycle hooks or other scripts.

Sources: `[out/veranda.tsct:12-152]()`, `[out/exbarrac.tsct:12-114]()`

---

## 2. Statements, Control Flow, and Execution

The `.tsct` syntax translates control flow structures into indented blocks parsed and serialized by `write_asm_code_obj` [sct/print/asm/file.c:118-175]().

```mermaid
graph TD
    TSCT["".tsct Text File""] --> PARSER[""asm_read_code_block""]
    PARSER --> CO[""code_obj Struct""]
    CO --> TYPE{"cp->type"}
    TYPE -->|IF_STATEMENT| IF[""write_asm_code_obj (if/else)""]
    TYPE -->|SWITCH| SW[""write_asm_switch_code_obj""]
    TYPE -->|FUNCTION_CALL| FC[""write_asm_expr""]
    TYPE -->|EXECUTE| EX[""execute SCRIPT_X""]
```
Sources: `[sct/print/asm/file.c:105-175](), [sct/convert/asm/sctasm.h:23-23]()`

### Function Calls and Expressions
Functions are invoked using the `call` keyword followed by the function identifier and comma-separated arguments enclosed in parentheses [sct/print/asm/file.c:86-103]():
```tsct
call play_loaded_sound(int 1, int -1, int 63, int 0)
var bezerk_imp = call create_enemy(int 103, int 1, var &init_position, int 25)
```

### Conditionals (`if` / `else`)
Conditional branching supports relational expressions and logical checks. Code blocks associated with branches are nested using indentation and curly braces [sct/print/asm/file.c:156-175]():
```tsct
if(gamevar is_room_cleared)
 {
		execute SCRIPT_15
}
else
 {
		switch(gamevar room_state)
		 {
				case 1
					execute SCRIPT_5
					break 
				default 
					gamevar room_state = int 0
					break 
		}
}
```
Sources: `[out/veranda.tsct:61-81](), [sct/print/asm/file.c:118-175]()`

---

## 3. Variables and Expression Parsing

Variables and data references within `.tsct` expressions fall into distinct categories handled by the expression serialization subsystem [sct/print/asm/file.c:45-84]():

```mermaid
graph TD
    NS[""Natural Language Space: .tsct Expressions""] --> CE[""Code Entity Space: expression Structure""]
    CE --> EO[""expr_obj Array (expr->expr_objs)""]
    EO --> EP[""expr_pattern (OPERATOR, FUNCTION, VAR, ADDROF_VAR_PTR)""]
    EP --> BIN[""Binary Token Stream (print_bin_expr_obj)""]
```
Sources: `[sct/print/asm/file.c:45-84](), [sct/print/bin/console.c:66-84]()`

### Variable Classifications
* Local / Script Variables: Prefaced with `var` (e.g., `var VAR_3`, `var DAVID`).
* Game / Engine Globals: Prefaced with `gamevar` (e.g., `gamevar room_state`, `gamevar script_time`).
* Data Address Pointers: Referenced using the address-of operator `&` combined with a data label (e.g., `var &init_position`).

### Expression Tokenization
Expressions are parsed into sequences of `expr_obj` structures. Operators (`+`, `-`, `++`, `=`, `==`) and operands are printed with appropriate spacing constraints [sct/print/asm/file.c:45-84]():
```tsct
var VAR_54 = gamevar script_time + int 300 + call randomize_int(int 0, int 200)
var VAR_24 ++ 
```
Sources: `[sct/print/asm/file.c:45-84](), [out/veranda.tsct:139-144]()`

---

## 4. Generated Comments and Metadata Hints

During decompilation, the toolchain embeds high-level diagnostic comments into the `.tsct` file to document opaque binary structures. 

### Enemy Generation Script Interpretation
Complex binary blobs representing enemy wave spawners, wandering behaviors, or AI scripts are parsed and annotated with block comment interpretations:
```tsct
	/* 
		Interpretation of: enemy_gen_script

		Generate at 5 positions from: VAR_20
		Order of positions: Sequential
		Total waves: 1; 4 enemies generated in each wave.
		Trigger wave when there are less than 1 enemies left.
		Delay for first enemy: 50; delay between each enemy: 0
		Enemies:
			flying_imps
			...
 	*/
	enemy_gen_script	{ 0, 1, 5, VAR_20, 8, 1, 4, 2, 5, VAR_21, 9, 0, 1, 1, 105, 105, 105, 105, -1, 5, 0, 50, 6, 1, 7, 1, 1, -1 }	
```

### Sound and Asset Hints
Inline comments map numeric sound or asset IDs to their descriptive string names based on registered asset catalogs:
```tsct
call play_loaded_sound(int 1, int -1, int 63, int 0 /* play the sound 'gnoamb1' */)
```
Sources: `[out/veranda.tsct:22-36](), [out/veranda.tsct:53-60]()`

---

# Page: Toolchain Architecture

# Toolchain Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



## Purpose and Scope

The `silver-reversing-sct` toolchain coordinates bi-directional translation between Silver's binary script format (`.sct`) and the human-readable assembly dialect (`.tsct`). The central dispatcher manages execution flow based on command-line parameters, routing requests between the decompiler pipeline and the compiler pipeline while utilizing a shared memory object model and a pattern matching engine. 

For deep technical details on individual phases, refer to the child pages:
- Decompiler Pipeline: [Decompiler Pipeline (sctbin.c)](#3.1)
- Compiler Pipeline: [Compiler Pipeline (sctasm.c)](#3.2)
- Pattern Matching Engine: [Pattern Matching Engine](#3.3)
- Object Model and Utilities: [Object Model and Utilities](#3.4)
- Output and Printing: [Output / Printing Subsystem](#3.5)

Sources: [sct/convert/convert.c:82-171](), [sct/convert/bin/sctbin.c:9-41]()

---

## High-Level Dispatch and Pipeline Integration

The command-line interface and main entry points dispatch control to either `disasm_file()` or `asm_file()` located in `sct/convert/convert.c`. The decompiler reads raw byte streams, parses file headers and script tables, maps data references via the link table, and converts bytecode tokens into abstract syntax trees using pattern matching. Conversely, the compiler tokenizes human-readable text blocks, resolves symbolic names, reconstructs data sections, and serializes structures back into binary `.sct` files.

```mermaid
graph TD
    sub5["Main Dispatch"]
    sub5 -->|Mode 0: Decompile| A["disasm_file(char* filepath)<br/>sct/convert/convert.c"]
    sub5 -->|Mode 1: Compile| B["asm_file(char* filepath)<br/>sct/convert/convert.c"]
    
    A --> C["build_scripts_order<br/>sct/convert/bin/sctbin.c"]
    A --> D["build_data_from_link_table<br/>sct/convert/bin/sctbin.c"]
    A --> E["disasm_script<br/>sct/convert/convert.c"]
    
    B --> F["count_file_sections<br/>sct/convert/asm/sctasm.c"]
    B --> G["build_data_section<br/>sct/convert/asm/sctasm.c"]
    B --> H["asm_read_code_block<br/>sct/convert/asm/sctasm.c"]

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Figure 3.1: Top-level dispatch architecture from `main` to decompiler and compiler pipelines.*

Sources: [sct/convert/convert.c:82-171]()

---

## 3.1 Decompiler Pipeline (sctbin.c)

The decompiler pipeline processes binary `.sct` inputs by reading script boundaries (`build_scripts_order`), parsing the link table to reconstruct data objects (`build_data_from_link_table`), and identifying bytecode patterns (`bin_identify_cp`) to produce hierarchical control-flow nodes. 

For full technical specifications on binary token parsing and hint generation, see [Decompiler Pipeline (sctbin.c)](#3.1).

Sources: [sct/convert/bin/sctbin.c:9-177](), [sct/convert/convert.c:18-80]()

---

## 3.2 Compiler Pipeline (sctasm.c)

The compiler pipeline parses text-based `.tsct` files by reading tokens, joining keywords and symbols according to custom layout rules, building data and symbol tables, and assembling control-flow structures back into valid binary bytecode streams.

For full technical specifications on tokenization, section counting, and symbol linking, see [Compiler Pipeline (sctasm.c)](#3.2).

Sources: [sct/convert/asm/sctasm.c:3-127](), [sct/convert/convert.c:109-171]()

---

## 3.3 Pattern Matching Engine

The pattern matching engine matches sequences of binary opcodes or text tokens against pre-defined `code_pattern` and `expr_pattern` definitions. It uses `VAR` placeholders and mode flags (`MODE_BIN` vs `MODE_ASM`) to bind concrete values or variable names during conversion.

For full technical specifications on pattern structures, type enums, and comparison results, see [Pattern Matching Engine](#3.3).

Sources: [sct/structure/pattern.h]()

---

## 3.4 Object Model and Utilities

The toolchain relies on a shared in-memory object hierarchy defined in `sct/structure/object.h`. Core structures include `sct_f` (file context), `sct_s` (header structure), `script`, `code_obj`, `data_obj`, and `expression`. Auxiliary utilities provide linked list management, custom allocators (`w_malloc`), and string processing heuristics.

```mermaid
graph TD
    sub6["Core Object Model"]
    sub6 -->|File Container| A["sct_f<br/>sct/sct.h"]
    A -->|Header Structure| B["sct_s<br/>sct/sct.h"]
    A -->|Array of Scripts| C["script<br/>sct/convert/convert.c"]
    A -->|Data Section Objects| D["data_obj<br/>sct/structure/object.h"]
    
    C -->|Code Nodes List| E["code_obj<br/>sct/structure/object.h"]
    E -->|Expression Nodes| F["expression<br/>sct/structure/object.h"]
    F -->|Expression Objects| G["expr_obj<br/>sct/structure/object.h"]
    
    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Figure 3.2: Shared object model relationship hierarchy.*

For full technical specifications on structures and memory management utilities, see [Object Model and Utilities](#3.4).

Sources: [sct/structure/object.h:9-68](), [sct/structure/object.c:3-177]()

---

## 3.5 Output / Printing Subsystem

The output subsystem formats and serializes internal decompiler and compiler data structures into console logs or persistent files. It provides dedicated file and console printers (`write_asm_file`, `write_sct_bin_file`) for both assembly text representations and binary archives.

For full technical specifications on serialization routines and debug dumps, see [Output / Printing Subsystem](#3.5).

Sources: [sct/print/asm/file.c](), [sct/print/bin/file.c]()

---

# Page: Decompiler Pipeline (sctbin.c)

# Decompiler Pipeline (sctbin.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)
- [sct/convert/bin/sctbin.h](sct/convert/bin/sctbin.h)

</details>



The decompiler pipeline implemented in `[sct/convert/bin/sctbin.c]()` handles the transformation of raw Silver `.sct` binary files into structured intermediate representations and human-readable assembly (`.tsct`). It performs binary layout parsing, script table ordering, link table resolution, data object reconstruction, pattern identification, and expression building.

Sources: `[sct/convert/bin/sctbin.c:1-177]()`, `[sct/convert/bin/sctbin.h:1-12]()`

---

## Script Table Resolution: `build_scripts_order`

The binary script file format stores an array of script offsets within its script table section. The function `build_scripts_order` reads this table to establish the starting offsets for each individual script inside the file structure.

- **Function Signature**: `void build_scripts_order(sct_f* sf)`
- **Mechanism**:
  1. Locates the script table offset from `sf->structure->script_table_off`.
  2. Reads the array of script offsets into memory based on `sf->structure->num_of_scripts`.
  3. Allocates `sf->script_table` using `w_malloc` and copies the resolved script offsets.

Sources: `[sct/convert/bin/sctbin.c:9-23]()`, `[sct/convert/bin/sctbin.h:12]()`

---

## Data Section Reconstruction and Link Table Processing

Silver binaries maintain a link table that references data objects and code segments within the data section (`_DATA`). The decompiler processes these raw entries to reconstruct discrete variables and arrays.

### Key Functions
- `build_data_from_link_table`: Parses the link table, differentiates between `DATA_CODE` (`0x40000000`) and `DATA_DS` (`0xC0000000`) references, counts distinct usages, sorts data objects by identifier, and creates typed `data_obj` instances.
- `replace_data_word_in_data_obj_by_offset`: Modifies specific words within data objects based on their offset from the data section start.

```mermaid
graph TD
    A["sct_f* sct"] --> B["build_data_from_link_table"]
    B --> C["ReadLinkTableOffsets"]
    C --> D["FilterPrefix0x40000000Or0xC0000000"]
    D --> E["CountDistinctReferences"]
    E --> F["qsortDataObjectsById"]
    F --> G["AllocateAndPopulateDataObjects"]
    G --> H["sct->data_section"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Link Table to Data Object Pipeline.*

Sources: `[sct/convert/bin/sctbin.c:25-177]()`, `[sct/convert/bin/sctbin.h:8]()`

---

## Pattern Identification and Code Generation

Bytecode parsing relies on pattern matching structures (`code_pattern` and `expr_pattern`) to map raw token sequences to high-level statement objects (`code_obj`).

### Identification and Creation Mechanics
- `bin_identify_cp`: Evaluates current token positions against known binary code patterns, returning a `cp_cmp_result` status.
- `bin_create_code_obj`: Instantiates a `code_obj` structure using matched pattern variables (`vars`) and token position pointers.

```mermaid
graph TD
    A["void** token_pos_ptr"] --> B["bin_identify_cp"]
    B --> C{"CheckPatternMatch"}
    C -->|Match Found| D["bin_create_code_obj"]
    C -->|No Match| E["ReturnNullOrNext"]
    D --> F["code_obj* GeneratedNode"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Binary Code Object Parsing Workflow.*

Sources: `[sct/convert/bin/sctbin.h:10-11]()`, `[sct/convert/bin/sctbin.c:1-177]()`

---

## Expression Parsing: `bin_create_expr_obj`

Expressions embedded within control flow statements or assignments are parsed via `bin_create_expr_obj`. This function consumes expression patterns and token pointers to build recursive expression trees (`expr_obj`).

- **Function Signature**: `expr_obj* bin_create_expr_obj(expr_pattern* expr, int* vars, void** token_pos_ptr, sct_f* sf)`
- **Behavior**: Translates binary operator tokens and operands into typed expression nodes used during code generation and assembly printing.

Sources: `[sct/convert/bin/sctbin.h:9]()`

---

## Control-Flow Readers and Hint Comments

The decompiler maintains global state counters and heuristic flags to inject explanatory comments and handle assignment boundaries during binary inspection:

- `during_assingment`: Boolean flag tracking when the pipeline is parsing an active assignment expression.
- `last_data_obj_cp`: Tracks the most recently processed data object context pointer.
- `general_param_hint_counter`, `global_arr_index_name_counter`, `global_arr_name_counter`: Incrementing counters used to generate human-readable names for anonymous parameters and array variables when reconstructing `.tsct` scripts.

Sources: `[sct/convert/bin/sctbin.c:3-8]()`

---

# Page: Compiler Pipeline (sctasm.c)

# Compiler Pipeline (sctasm.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/asm/sctasm.h](sct/convert/asm/sctasm.h)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)
- [sct/print/bin/console.c](sct/print/bin/console.c)
- [sct/print/bin/console.h](sct/print/bin/console.h)
- [sct/sct.h](sct/sct.h)

</details>



The compiler pipeline is responsible for parsing human-readable `.tsct` assembly scripts, performing lexical analysis and tokenization, resolving token-join rules, constructing data sections and symbol link tables, and matching patterns via `asm_identify_cp` and `asm_identify_expr` to emit valid Silver `.sct` binary files.

## Tokenization and Lexical Analysis

The tokenizer processes source assembly files character by character to extract discrete tokens while handling whitespace, operators, separator characters, string literals, and comments. 

The function `read_word()` reads the next token from the input `FILE*` stream `[sct/convert/asm/sctasm.c:42-127]`. It filters out separator characters defined by `is_separator_char()` [sct/convert/asm/sctasm.c:3-8] unless they are part of special operators or string literals. Special multi-character tokens like `-=` are handled via `peek_next_char()` [sct/convert/asm/sctasm.c:30-36, 50-57]. String literals enclosed in double quotes (`"`) are captured fully [sct/convert/asm/sctasm.c:60-75]. 

Comments are automatically stripped during tokenization:
* Multi-line comments (`/* ... */`) are skipped by scanning until the closing delimiter `[sct/convert/asm/sctasm.c:77-88]`.
* Single-line comments (`// ...`) skip all characters until a newline character `[sct/convert/asm/sctasm.c:102-112]`.

Keywords such as `var`, `gamevar`, `call`, and `int` are identified via `is_keyword()` [sct/convert/asm/sctasm.c:17-28].

```mermaid
graph TD
    Start["read_word(FILE* f, char* dest)"] --> CheckSep["is_separator_char(c)"]
    CheckSep -->|Yes| Skip["Skip leading separators"]
    Skip --> CheckString["c == '\"'"]
    CheckSep -->|No| CheckSpecial["is_special_char(c)"]
    CheckString -->|Yes| ReadString["Extract string literal"]
    CheckSpecial -->|Yes| ReadSpecial["Extract operator/special token"]
    CheckSpecial -->|No| CheckComment["Check for // or /* comments"]
    CheckComment -->|Yes| SkipComment["Bypass comment block"]
    CheckComment -->|No| ReadWord["Accumulate standard word until separator"]
    ReadWord --> Return["Return token stream"]
```
Sources: `[sct/convert/asm/sctasm.c:3-127]()`, `[sct/convert/asm/sctasm.h:1-35]()`

## Data Section Building and Symbol Links

Data sections and symbol links are built during the assembly phase to reconstruct the binary's data objects and resolve cross-references between data addresses and code segments. 

The function `build_data_section()` parses the `._DATA` section of the `.tsct` script, allocating data objects and tracking references similarly to the binary parsing counterpart `build_data_from_link_table()` [sct/convert/bin/sctbin.c:43-177]. Links between data segments and code segments are established using helper routines like `create_data_data_link()` and `create_data_code_link_with_dr()` defined in the assembler header `[sct/convert/asm/sctasm.h:27-29]`.

```mermaid
graph TD
    A["._DATA Section Token Stream"] --> B["build_data_section(sct_f* sf)"]
    B --> C["Parse Data Objects and Types"]
    C --> D["Allocate data_obj entries in sct_f"]
    D --> E["create_data_data_link / create_data_code_link_with_dr"]
    E --> F["Resolve Symbol Links and Offsets"]
```
Sources: `[sct/convert/asm/sctasm.h:14-29]`, `[sct/convert/bin/sctbin.c:43-177]`

## Pattern Identification and Code Object Assembly

Assembly translation relies heavily on matching token sequences against known instruction patterns (`code_pattern` and `expr_pattern`). 

The function `asm_identify_cp()` evaluates the current token position against registered code patterns, returning a `cp_cmp_result` indicating whether a match is exact, partial, or failed `[sct/convert/asm/sctasm.h:15]`. Once a pattern is matched, `asm_create_code_obj()` instantiates a `code_obj` structure binding the matched pattern, extracted variables, and nested child nodes `[sct/convert/asm/sctasm.h:16]`.

```mermaid
graph TD
    A["Token Stream Position (char*** token_pos_ptr)"] --> B["asm_identify_cp(char*** token_pos_ptr, sct_f* sf)"]
    B --> C{{"Match Result (cp_cmp_result)"}}
    C -->|Exact Match| D["asm_create_code_obj(code_pattern* cp, ...)"]
    C -->|No Match| E["Report Syntax/Pattern Error"]
    D --> F["Populate code_obj fields & variables"]
```
Sources: `[sct/convert/asm/sctasm.h:15-16]()`

## Control-Flow Assembly and Expression Parsing

Complex expressions and control-flow blocks (such as `if`, `switch`, loops, and function calls) require specialized recursive parsing routines.

* Expressions are parsed via `asm_read_expression()`, which handles variable declarations and operator precedence (`[sct/convert/asm/sctasm.h:30]()`).
* Function calls and expression arguments are processed through `asm_read_function_expr()` (`[sct/convert/asm/sctasm.h:21]()`).
* Code blocks (such as conditional bodies or loop blocks) are read using `asm_read_code_block()`, which consumes a specified token count or structural delimiter block (`[sct/convert/asm/sctasm.h:23]()`).

```mermaid
graph TD
    A["Control Flow Token Stream"] --> B["asm_read_expression()"]
    A --> C["asm_read_code_block()"]
    B --> D["asm_read_function_expr()"]
    D --> E["Build Expression Tree (expr_obj)"]
    C --> F["Construct Nested code_obj Nodes"]
    E --> G["Final Binary Code Emission"]
    F --> G
```
Sources: `[sct/convert/asm/sctasm.h:21-23,30]()`

---

# Page: Pattern Matching Engine

# Pattern Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sct/game/gamevar.h](sct/game/gamevar.h)
- [sct/structure/pattern.c](sct/structure/pattern.c)
- [sct/structure/pattern.h](sct/structure/pattern.h)

</details>



The Pattern Matching Engine forms the core abstraction layer used by both the decompiler (`sctbin.c`) and compiler (`sctasm.c`) pipelines to translate between raw bytecode streams and human-readable `.tsct` assembly statements or expressions. It relies on declarative template structures—`code_pattern` and `expr_pattern`—to match opcode sequences or token arrays, resolve placeholders, and categorize statements.

## Pattern Definitions and Placeholders

The engine defines patterns using template arrays of integers (for binary opcodes and tokens) and strings (for assembly tokens). Placeholders are represented by the `VAR` macro (`-9` in binary, `"-9"` or `S_VAR` in assembly) [sct/structure/pattern.h:7-8](). 

The fundamental structures governing code and expression patterns are defined as follows:

```c
typedef struct code_pattern {
    c_type type;
    int asm_var_num;
    int bin_var_num;
    int bin_token_num;
    int bin_extra_token_num;
    int asm_token_num;
    char* name;
    char** var_names;
    int* bin_var_pos;
    int* bin_tokens;
    int* asm_var_pos;
    char** asm_tokens;
} code_pattern;

typedef struct expr_pattern {
    expr_type type;
    int bin_var_num;
    int bin_token_num;
    int asm_var_num;
    int asm_token_num;
    char* name;
    int* bin_var_pos;
    int* bin_tokens;
    int* asm_var_pos;
    char** asm_tokens;
} expr_pattern;
```
*Cited from [sct/structure/pattern.h:23-49]()*

Sources: `[sct/structure/pattern.h:1-50]()`

---

## MODE_BIN vs MODE_ASM and Type Enumerations

The engine operates under two primary translation modes (`mode`), determining whether matching occurs against binary streams or text-based assembly tokens [sct/structure/pattern.h:13]():
- `MODE_BIN`: Matches against raw integer token streams loaded from `.sct` binary files.
- `MODE_ASM`: Matches against tokenized string streams parsed from `.tsct` assembly files.

### Statement Types (`c_type`)
Code patterns correspond to specific high-level language constructs identified by `c_type` [sct/structure/pattern.h:16-18]():
- `EXPRESSION`, `IF_STATEMENT`, `ELSE_STATEMENT`, `SWITCH`, `BREAK`
- `FUNCTION_CALL`, `SCRIPT_CALL`, `ASSIGNMENT`
- `VAR_INC`, `VAR_DEC`, `CODE_BLOCK`, `CODE_BLOCK_CASES`
- `CASE_AID`, `ROOM_VAR_PTR`, `CP_VAR_PTR`, `CP_DATA_INDEX_PTR`
- `UNKNOWN`, `RET`

### Expression Types (`expr_type`)
Expression patterns categorize finer-grained data evaluations via `expr_type` [sct/structure/pattern.h:19-20]():
- `OPERATOR`, `INTEGER`, `ADDROF_VAR_PTR`, `DATA_INDEX_PTR`, `VAR_PTR`
- `FUNCTION`, `GAME_VAR`, `MUL_EXP_OP`, `FUNC_PTR`, `INLINE_AID`

Sources: `[sct/structure/pattern.h:13-22]()`

---

## Comparison Results and Matching

When the engine attempts to match a stream against defined patterns, it yields structured comparison result objects: `cp_cmp_result` for statement patterns and `expr_cmp_result` for expression patterns [sct/structure/pattern.h:51-65]():

```c
typedef struct cp_cmp_result {
    bool is_identified;
    int var_num;
    code_pattern *match;
    void* tokens_pos;
    void* vars;
} cp_cmp_result;

typedef struct expr_cmp_result {
    bool is_identified;
    int var_num;
    expr_pattern *match;
    void* tokens_pos;
    void* vars;
} expr_cmp_result;
```
*Cited from [sct/structure/pattern.h:51-65]()*

These structures record whether a match succeeded (`is_identified`), a pointer to the matched `code_pattern` or `expr_pattern`, the number of variables captured (`var_num`), the position within the token stream (`tokens_pos`), and extracted variable payloads (`vars`).

Sources: `[sct/structure/pattern.h:51-65]()`

---

## Pattern Initialization Architecture

Patterns are instantiated during toolchain startup via functions like `init_cp_func_call()`, `init_cp_if()`, and `init_cp_var()` [sct/structure/pattern.c:85-146](). For instance, a function call pattern maps binary tokens `[0, 3, VAR, VAR]` to the assembly string representation `call S_VAR` [sct/structure/pattern.c:88-95]().

```mermaid
graph TD
    NaturalLanguage["Human-Readable .tsct Assembly"] -->|asm_tokens| MatchEngine[Pattern Matching Engine]
    BinaryBytecode["Raw .sct Binary Tokens"] -->|bin_tokens| MatchEngine
    
    MatchEngine -->|Evaluates| CodePatternStruct[code_pattern Struct]
    MatchEngine -->|Evaluates| ExprPatternStruct[expr_pattern Struct]
    
    CodePatternStruct -->|Factory Func| InitFuncCall[init_cp_func_call]
    CodePatternStruct -->|Factory Func| InitIf[init_cp_if]
    CodePatternStruct -->|Factory Func| InitVar[init_cp_var]
    
    InitFuncCall -->|Yields| CmpResult[cp_cmp_result]
    InitIf -->|Yields| CmpResult
    InitVar -->|Yields| CmpResult
```
*Diagram: Bridging Natural Language Space to Code Entity Space for Pattern Matching*

Sources: `[sct/structure/pattern.c:85-146](), [sct/structure/pattern.h:1-84]()`

---

# Page: Object Model and Utilities

# Object Model and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/print/asm/file.c](sct/print/asm/file.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)
- [utils.c](utils.c)
- [utils.h](utils.h)

</details>



This page covers the core data structures, memory management routines, string heuristics, and file utility functions that form the foundation of the `silver-reversing-sct` toolchain. These structures bridge raw binary streams (`.sct`) and tokenized assembly (`.tsct`), defining how scripts, code patterns, expressions, and data objects are manipulated in memory.

---

## 1. Core Object Model Structures

The toolchain represents binary files, scripts, code statements, expressions, and data elements using standardized C structs defined in `[sct/structure/object.h]()` and `[utils.h]().`

### `sct_f` and `sct_s` (File and Structure Context)
The file context (`sct_f`) wraps a standard `FILE*` stream alongside header layout metadata (`sct_s`). The header structure is parsed via `form_structure` in `[sct/sct.c:86-112]()`, capturing script table offsets, data section bounds, and link table dimensions.

### `script`
A script entity represents an individual executable block within a `.sct` binary or `.tsct` file. It holds the script number, name (e.g., `._SCRIPT_0`), code size in words, a raw code pointer, and a linked list of code nodes (`[sct/convert/convert.c:18-80]().`)

### `code_obj`
Representing a matched code instruction or control-flow construct, `code_obj` contains a pointer to its pattern (`code_pattern* cp`), binary and assembly variable lists (`bin_vars`, `asm_vars`), hint comments, nested code blocks (`code_nodes`), and associated expression nodes (`[sct/structure/object.h:50-62]()`). They are initialized using `init_code_obj` and `create_and_init_c_obj` (`[sct/structure/object.c:3-21]().`)

### `data_obj`
The `data_obj` struct models entries in the binary's data section (strings, numbers, or arrays). It tracks item IDs, reference counts, byte sizes, raw byte buffers (`byte* data`), and referee lists (`e_referees`, `c_referees`, `d_references`) (`[sct/structure/object.h:9-24]()`). Initialization and debugging output are handled by `init_data_obj` and `print_data_obj` (`[sct/structure/object.c:35-111]().`)

### `expression` and `expr_obj`
Expressions are composed of an array of `expr_obj` structures (`expression`), where each `expr_obj` references an `expr_pattern`, variables, sub-expression nodes, and optional literal data (`[sct/structure/object.h:35-48]()`).

```mermaid
graph TD
    sub:sct_f["sct_f (File Context)"] --> sub:sct_s["sct_s (Header Layout)"]
    sub:sct_f --> sub:script["script[] (Scripts Array)"]
    sub:script --> sub:node["node* code_nodes"]
    sub:node --> sub:code_obj["code_obj (Instruction)"]
    sub:code_obj --> sub:code_pattern["code_pattern* cp"]
    sub:code_obj --> sub:expression["node* expression_nodes"]
    sub:expression --> sub:expr_obj["expression (Expr List)"]
    sub:expr_obj --> sub:expr_pattern["expr_pattern* expr_p"]
    sub:sct_f --> sub:data_obj["data_obj[] (Data Section)"]
```
*Sources: [sct/sct.c:86-112](), [sct/structure/object.h:9-62](), [sct/structure/object.c:3-49](), [sct/convert/convert.c:18-80]()*

---

## 2. Memory Management and Linked Lists (`utils.c`)

The utility layer provides safe wrappers around standard memory allocation functions and implements a generic singly-linked list (`node`) used extensively throughout the decompiler and compiler pipelines.

### Safe Allocators
* `w_malloc(size_t size)`: Wraps `malloc`, printing an error and terminating the process via `exit(-1)` if allocation fails (`[utils.c:3-10]()`).
* `w_calloc(size_t size)`: Wraps `calloc` with equivalent safety guarantees (`[utils.c:12-19]()`).
* `aapts(char* str)`: Allocates and duplicates a string safely (`[utils.c:21-27]().`)

### Linked List Management (`node`)
The generic `node` struct contains a `void* item` pointer and a `struct node* next` pointer (`[utils.h:41-44]()`). Key list operations include:
* `create_node(void* item)` / `init_node(void* item)`: Allocates and initializes a node (`[utils.c:69-83]()`).
* `insert_node(node** head, node* new)`: Appends a node to the end of a list (`[utils.c:105-116]()`).
* `get_node(node** head, int pos)`: Retrieves a node at a given index (`[utils.c:93-103]()`).
* `remove_node(node** head, int pos)`: Removes and frees a node at a specified position (`[utils.c:138-159]()`).
* `free_list(node** head)`: Recursively frees all nodes in a list (`[utils.c:178-189]().`)

```mermaid
graph TD
    sub:alloc["Memory Allocators"] --> sub:wmalloc["w_malloc() / w_calloc()"]
    sub:wmalloc --> sub:check["Check NULL -> exit(-1)"]
    sub:list["Linked List Engine"] --> sub:init["init_node() / create_node()"]
    sub:list --> sub:insert["insert_node() / link_node()"]
    sub:list --> sub:traverse["get_node() / count_node_list()"]
    sub:list --> sub:free["free_node_to_end() / free_list()"]
```
*Sources: [utils.c:3-19](), [utils.c:69-189](), [utils.h:41-44]()*

---

## 3. String Heuristics and ASCII Utilities

Because Silver binary scripts store mixed data (strings, numbers, raw pointers) in the data section without explicit type tags, the decompiler relies on heuristics to classify byte sequences.

### Heuristic Functions (`utils.c`)
* `is_printable_ascii(char ch)`: Validates if a character is within printable ASCII range or whitespace (`[utils.c:203-206]()`).
* `is_string(byte* str, int len)`: Analyzes a byte buffer to determine if it represents a valid null-terminated string (`[utils.c:233-261]`). It checks non-printable character ratios, null-byte densities, letter counts, and spacing to avoid misinterpreting raw integer arrays as strings.
* `string_remove_special_chars(char* str)`: Strips non-alphanumeric characters to normalize identifiers (`[utils.c:216-231]().`)

*Sources: [utils.c:203-261]()*

---

## 4. File I/O and Path Utilities (`file/fileutils.c`)

Path manipulation and file management routines handle target asset discovery, file sizing, and automatic backup creation before modification.

### Key File Utilities
* `getFileSize(FILE* f)`: Determines total stream length via `fseek` and `ftell` (`[file/fileutils.c:3-9]()`).
* `getDir(filepath)`, `getFilename(filepath)`, `getFilenameNoExt(filepath)`, `getFilenameExt(filepath)`: Regular expression-based path parsers that split file paths into directories and extensions (`[file/fileutils.c:52-136]()`).
* `backup_file_gcc(char* filepath)`: Automatically copies target `.sct` or `.tsct` files into a local `backup/` subdirectory before compilation or disassembly operations (`[file/fileutils.c:138-166]().`)

```mermaid
graph TD
    sub:fileutils["file/fileutils.c"] --> sub:size["getFileSize()"]
    sub:fileutils --> sub:path["Path Parsing Regex"]
    sub:path --> sub:dir["getDir()"]
    sub:path --> sub:fname["getFilename()"]
    sub:path --> sub:ext["getFilenameExt() / getFilenameNoExt()"]
    sub:fileutils --> sub:backup["backup_file_gcc()"]
    sub:backup --> sub:mkdir["Create backup/ dir"]
    sub:backup --> sub:copy["Byte-by-byte file copy"]
```
*Sources: [file/fileutils.c:3-166](), [file/fileutils.h:9-19]()*

---

# Page: Output / Printing Subsystem

# Output / Printing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sct/convert/asm/sctasm.h](sct/convert/asm/sctasm.h)
- [sct/print/asm/console.c](sct/print/asm/console.c)
- [sct/print/asm/file.c](sct/print/asm/file.c)
- [sct/print/bin/console.c](sct/print/bin/console.c)
- [sct/print/bin/console.h](sct/print/bin/console.h)
- [sct/print/bin/file.c](sct/print/bin/file.c)
- [sct/sct.h](sct/sct.h)
- [utils.c](utils.c)
- [utils.h](utils.h)

</details>



The Output / Printing Subsystem is responsible for serializing internal toolchain objects (`sct_f`, `script`, `code_obj`, `data_obj`, `expression`) into human-readable assembly text (`.tsct` files), compiled binary scripts (`.sct` files), and formatted console debug dumps. It acts as the terminal phase of both the decompiler and compiler pipelines, translating AST-like graph structures back into physical files or diagnostic stdout representations.

Sources: `sct/print/asm/file.c:1-196]`, `sct/print/bin/file.c:1-199]`, `sct/print/asm/console.c:1-204]`, `sct/print/bin/console.c:1-163]()`

---

## 1. Assembly and Text File Serialization (`.tsct`)

The assembly printing subsystem (`sct/print/asm/file.c`) serializes the hierarchical code objects and expressions managed by `sct_f` into human-readable assembly format (`.tsct`). 

### Key Functions and Data Flow
- `write_asm_file`: Iterates over all scripts stored in `sct_f->scripts` and dispatches each to script-level serialization (`sct/print/asm/file.c:193-204` - *Note: referenced from console/file context*).
- `write_asm_code_obj`: Handles indentation levels via `f_indent`, writes out keyword tokens from `code_pattern`, processes inner expressions via `write_asm_expression`, and recursively traverses nested child code nodes (`sct/print/asm/file.c:118-175`).
- `write_asm_expr`: Unrolls expression objects (`expr_obj`), matches variable slots (`is_var_pos_expr`), formats operators, and appends hint comments (`sct/print/asm/file.c:45-84`).

```mermaid
graph TD
    A["sct_f* sf"] --> B["write_asm_file"]
    B --> C["write_asm_script"]
    C --> D["write_asm_code_nodes"]
    D --> E["write_asm_code_obj"]
    E --> F{"Has Expressions?"}
    F -->|Yes| G["write_asm_expression"]
    F -->|No| H["Function Call Check"]
    E --> I{"Has Nested Blocks?"}
    I -->|Yes| D
    G --> J["write_asm_expr"]

    sub: "Code Entity Space"
    click A "sct/sct.h"
    click B "sct/print/asm/file.c"
    click E "sct/print/asm/file.c"
    click G "sct/print/asm/file.c"
    click J "sct/print/asm/file.c"
```
*Figure 1: Assembly Printing Data Flow bridging natural concepts to `write_asm_code_obj` and `write_asm_expr`.*

Sources: `sct/print/asm/file.c:45-196]()`

---

## 2. Binary File Serialization (`.sct`)

The binary file writer (`sct/print/bin/file.c`) reconstructs a compliant Silver `.sct` binary file stream from the processed `sct_f` object model.

### Serialization Steps
1. **Header Serialization (`write_sct_header`)**: Writes the 36-byte file header containing magic numbers, script counts, table offsets for the script table, data section size/offset, and link table size/offset (`sct/print/bin/file.c:3-16`).
2. **Code Section (`write_bin_code_section`)**: Iterates through scripts and code nodes, serializing binary bytecode tokens and embedded variable indices (`sct/print/bin/file.c:196-199`). Special control structures like `SWITCH` statements are handled by `write_bin_switch_code_obj` with explicit case/offset padding (`sct/print/bin/file.c:18-78`).
3. **Data Section (`write_bin_data_section`)**: Dumps all raw data objects stored in `sf->data_section` (`sct/print/bin/file.c:152-160`).
4. **Link Table (`write_bin_link_table`)**: Iterates over `sf->data_link_table` nodes, calculating reference offsets (`DATA_CODE` vs `DATA_DS`) and writing pointer resolutions (`sct/print/bin/file.c:173-180`).

```mermaid
graph TD
    A["sct_f* sf"] --> B["write_sct_bin_file"]
    B --> C["write_sct_header"]
    B --> D["write_bin_code_section"]
    B --> E["write_bin_data_section"]
    B --> F["write_bin_link_table"]
    
    D --> G["write_bin_script"]
    G --> H["write_bin_code_obj"]
    H --> I{"Is SWITCH?"}
    I -->|Yes| J["write_bin_switch_code_obj"]
    I -->|No| K["Standard Token & Expr Write"]

    sub: "Binary Writer Entities"
    click B "sct/print/bin/file.c"
    click C "sct/print/bin/file.c"
    click D "sct/print/bin/file.c"
    click E "sct/print/bin/file.c"
    click F "sct/print/bin/file.c"
    click J "sct/print/bin/file.c"
```
*Figure 2: Binary Generation Pipeline mapping high-level write calls to `write_sct_header`, `write_bin_code_section`, and `write_bin_link_table`.*

Sources: `sct/print/bin/file.c:3-199]()`

---

## 3. Console Debug Dumps and Diagnostics

Both assembly and binary printing subsystems feature console debugging utilities (`sct/print/asm/console.c` and `sct/print/bin/console.c`) used to output diagnostic information directly to standard output (`stdout`).

### Assembly Console Dumps
- `print_asm_file` and `print_asm_script` print color-coded assembly representations using ANSI escape sequences defined in `utils.h` (`sct/print/asm/console.c:193-204`).
- `print_token_area_details` inspects token segment windows around parsing errors, printing hex or string segments to help diagnose malformed bytecode or syntax issues (`sct/print/asm/console.c:24-35`).

### Binary Console Dumps
- `print_bin_file` and `print_bin_code_obj` dump raw hex-formatted token arrays to the console [sct/print/bin/console.c:94-163]().
- `print_bin_token_seg` formats binary streams into rows of 32-bit hexadecimal words with specialized pointer highlighting (`sct/print/bin/console.c:4-14`).

```mermaid
graph TD
    A["Diagnostic Trigger / Error"] --> B["print_token_area_details"]
    B --> C{"Mode Check"}
    C -->|MODE_BIN| D["print_bin_token_seg"]
    C -->|MODE_ASM| E["print_asm_token_seg"]
    
    F["Console Dump Request"] --> G["print_bin_file"]
    G --> H["print_bin_script"]
    H --> I["print_bin_code_obj"]
    I --> J["print_bin_data_section"]

    sub: "Console Entities"
    click B "sct/print/asm/console.c"
    click D "sct/print/bin/console.c"
    click E "sct/print/asm/console.c"
    click G "sct/print/bin/console.c"
    click J "sct/print/bin/console.c"
```
*Figure 3: Diagnostic and Console Dump Subsystem interaction paths.*

Sources: `sct/print/asm/console.c:24-35]`, `sct/print/bin/console.c:4-163]()`

---

# Page: Game Semantics Layer

# Game Semantics Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/gamevar_refs/0.md](docs/catalog/gamevar_refs/0.md)
- [docs/catalog/gamevar_refs/1.md](docs/catalog/gamevar_refs/1.md)
- [docs/catalog/gamevar_refs/3.md](docs/catalog/gamevar_refs/3.md)
- [docs/catalog/gamevar_refs/4.md](docs/catalog/gamevar_refs/4.md)
- [docs/catalog/gamevars.md](docs/catalog/gamevars.md)
- [sct/game/gamefunc.c](sct/game/gamefunc.c)
- [sct/game/gamefunc.h](sct/game/gamefunc.h)
- [sct/game/gamevar.c](sct/game/gamevar.c)

</details>



The Game Semantics Layer is responsible for translating raw numeric IDs, memory offsets, and bytecode tokens from Silver's (1999) binary scripts into meaningful human-readable identifiers. Without this layer, decompiled scripts would consist entirely of anonymous `func_0xNN` calls and unindexed numeric memory addresses. This layer initializes global registries for game functions, variable structures, enemy generator patterns, and asset catalogs, enabling both the decompiler and compiler to map between binary data and domain-specific names.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TSCT["".tsct Source Code""]
        CAT[""docs/catalog/gamevars.md""]
        FUNC_CAT[""functions.md Catalogs""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        GV[""game_var struct sct/game/gamevar.h""]
        GF[""game_fun struct sct/game/gamefunc.h""]
        INIT_F[""init_game_functions() sct/game/gamefunc.c""]
        INIT_V[""init_game_vars() sct/game/gamevar.c""]
        EGS[""enemy_gen_script sct/game/gamefunc.h""]
    end

    TSCT --> INIT_F
    TSCT --> INIT_V
    CAT --> GV
    FUNC_CAT --> GF
    INIT_F --> GF
    INIT_V --> GV
    INIT_F --> EGS
```
*Sources: [sct/game/gamefunc.h:11-58](), [sct/game/gamevar.c:3-15](), [docs/catalog/gamevars.md:1-12]() *

For details on each sub-topic, refer to the following child pages:
- [Game Functions Registry](#4.1)
- [Game Variables and Memory Offsets](#4.2)
- [Enemy Generator Scripts](#4.3)
- [Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)](#4.4)

---

## 4.1 Game Functions Registry

The Game Functions Registry translates raw function identifiers into descriptive names, argument counts, and typing rules. It is initialized via `init_game_functions()` which populates an array of `game_fun` structures [sct/game/gamefunc.h:50-58](). Each entry holds metadata including the function ID, parameter count, description, default name, forced argument types (`forced_type`), and catalog references (`catalog_ref`).

Additionally, the registry manages variable hint names (`var_hint_name`) and maps out catalog-backed parameters to help maintain clean signatures in `.tsct` output files.

For details, see [Game Functions Registry](#4.1).

*Sources: [sct/game/gamefunc.h:39-58](), [sct/game/gamefunc.c:8-9]() *

---

## 4.2 Game Variables and Memory Offsets

Game variables represent direct pointers or values within Silver's engine memory space. The `game_var` structure [sct/game/gamevar.c:3-15]() tracks these bindings using triple-offset addressing (`first_offset`, `second_offset`, `third_offset`) alongside byte lengths and identifiers. Helper functions like `init_game_vars()` populate the master array with engine properties such as `CURRENT_LEVEL`, `CURRENT_SCENE`, and `HP` [sct/game/gamevar.c:53-123]().

This subsystem is heavily cross-referenced by markdown documentation catalogs under `docs/catalog/gamevars.md` and individual variable reference pages [docs/catalog/gamevars.md:11-133](), which track every usage site across the script corpus.

For details, see [Game Variables and Memory Offsets](#4.2).

*Sources: [sct/game/gamevar.c:3-123](), [docs/catalog/gamevars.md:11-133]() *

---

## 4.3 Enemy Generator Scripts

Enemy generators manage encounter spawns, waves, drop tables, and positioning within level rooms. The toolchain parses raw data objects into structured `enemy_gen_script` instances [sct/game/gamefunc.h:18-37]() using pattern-matching engines such as `enemy_gen_identify_cp()` [sct/game/gamefunc.c:72-119]() and predefined code patterns like `create_door_cp()` and `create_wave_threshold_cp()` [sct/game/gamefunc.c:144-198]().

During decompilation, these structures are evaluated to reconstruct encounter logic (waves, drop items, and delays) and inject descriptive interpretation comments directly into the generated `.tsct` files.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TSCT_FILE["".tsct Encounter Code""]
        COMMENTS[""Generated Interpretation Comments""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DATA_OBJ[""data_obj structure""]
        EGS_STRUCT[""enemy_gen_script struct sct/game/gamefunc.h""]
        CP_MATCH[""enemy_gen_identify_cp() sct/game/gamefunc.c""]
        PATTERNS[""enemy_gen_code_patterns sct/game/gamefunc.c""]
    end

    DATA_OBJ --> CP_MATCH
    PATTERNS --> CP_MATCH
    CP_MATCH --> EGS_STRUCT
    EGS_STRUCT --> COMMENTS
    COMMENTS --> TSCT_FILE
```
*Sources: [sct/game/gamefunc.h:18-37](), [sct/game/gamefunc.c:72-119](), [sct/game/gamefunc.c:144-198]() *

For details, see [Enemy Generator Scripts](#4.3).

*Sources: [sct/game/gamefunc.h:18-37](), [sct/game/gamefunc.c:72-198]() *

---

## 4.4 Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)

Asset catalogs provide the definitive mapping between numeric identifiers and human-readable names for game entities such as items, enemies, characters, levels, sound events, and 3D visual effects. Maintained primarily as markdown documentation files under `docs/catalog`, these catalogs are utilized by the decompiler converter logic to substitute raw integers with named symbols during script generation.

For details, see [Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)](#4.4).

*Sources: [sct/game/gamefunc.h:11-16]() *

---

# Page: Game Functions Registry

# Game Functions Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/func_refs/112.md](docs/catalog/func_refs/112.md)
- [docs/catalog/func_refs/114.md](docs/catalog/func_refs/114.md)
- [docs/catalog/func_refs/126.md](docs/catalog/func_refs/126.md)
- [docs/catalog/func_refs/162.md](docs/catalog/func_refs/162.md)
- [docs/catalog/func_refs/164.md](docs/catalog/func_refs/164.md)
- [docs/catalog/func_refs/171.md](docs/catalog/func_refs/171.md)
- [docs/catalog/functions.md](docs/catalog/functions.md)
- [sct/game/gamefunc.c](sct/game/gamefunc.c)
- [sct/game/gamefunc.h](sct/game/gamefunc.h)

</details>



### Purpose and Scope
The Game Functions Registry layer bridges raw bytecode function identifiers and generic script calls to semantically meaningful game function signatures, parameter hints, type-forcing rules, and catalog-backed references. This subsystem initializes and exposes Silver's built-in function metadata (`0x139` total functions), enabling the decompiler and compiler pipelines to output readable `.tsct` code enriched with parameter types, variable hints, and cross-references.

Sources: `[sct/game/gamefunc.h:1-3]()`, `[sct/game/gamefunc.c:8-11]()`

---

## 1. The `game_fun` Structure and Registry Models

At the core of the function registry is the `game_fun` data structure, which encapsulates metadata for each built-in engine function. Associated helper structs handle catalog references, type constraints, and variable naming hints.

```mermaid
graph TD
    sub-section["Code Entity Space"]
    GF["game_fun struct\nsct/game/gamefunc.h:50"] --> ID["id (int)"]
    GF --> Name["name / default_name (char*)"]
    GF --> Params["params (int)"]
    GF --> Desc["desc (char*)"]
    GF --> FT["forced_types (node**)\nsct/game/gamefunc.h:56"]
    GF --> CR["cat_ref (catalog_ref*)\nsct/game/gamefunc.h:57"]
    
    FT --> TF["forced_type struct\nsct/game/gamefunc.h:44"]
    TF --> DT["type (data_type)"]
    TF --> HN["hint_name (var_hint_name*)\nsct/game/gamefunc.h:39"]

    CR --> CTR["catalog_ref struct\nsct/game/gamefunc.h:11"]
    CTR --> CType["type (cat_type)"]
    CTR --> VIndex["var_index (int)"]
```
*Figure 1: Structural Hierarchy of Game Function Metadata Entities.*

Sources: `[sct/game/gamefunc.h:11-58]()`

### Key Data Types
- `game_fun`: Stores the function's integer ID, parameter count, description, default name, resolved name, a linked list (`node**`) of forced parameter types, and an optional `catalog_ref`.
- `catalog_ref`: Associates a parameter position or return value with an asset catalog (e.g., items, characters, sounds) using a `cat_type`, variable index, and optional string prefixes/postfixes (`[sct/game/gamefunc.h:11-16]()`).
- `forced_type`: Enforces explicit data types (`data_type`) on specific parameter slots, accompanied by a `var_hint_name` structure tracking usage counts and custom variable identifiers (`[sct/game/gamefunc.h:44-48]()`).

Sources: `[sct/game/gamefunc.h:11-58]`, `[sct/game/gamefunc.c:19-27]()`

---

## 2. Registry Initialization and Management

The global function registry is populated during toolchain startup via `init_game_functions()`. It allocates and configures the `game_functions` array of size `GAME_FUNCTIONS_NUM` (`0x139`) (`[sct/game/gamefunc.h:1]`, `[sct/game/gamefunc.c:66]()`).

```mermaid
sequenceDiagram
    participant Main as Main Execution
    participant GF as gamefunc.c
    participant Arr as game_functions Array

    Main->>GF: init_game_functions(game_functions)
    activate GF
    GF->>Arr: Allocate and populate 0x139 game_fun entries
    GF->>GF: init_enemy_gen_code_patterns()
    deactivate GF
```
*Figure 2: Initialization Sequence for Game Functions and Pattern Matchers.*

### Runtime Functions
- `init_game_functions(game_fun** functions_arr)`: Initializes the global function table, assigning names, parameter counts, and catalog bindings (`[sct/game/gamefunc.h:66]`).
- `print_game_function(game_fun* gf)`: Dumps function metadata (`func_name`, `func_params`, `func_description`) to standard output for debugging (`[sct/game/gamefunc.c:13-17]()`).
- `get_game_func_by_name(char* name)`: Searches the registry for a specific function name (`[sct/game/gamefunc.h:68]()`).
- `free_game_functions(game_fun** functions_arr)`: Releases allocated memory for all registered functions and their associated lists (`[sct/game/gamefunc.h:67]()`).

Sources: `[sct/game/gamefunc.h:62-69]`, `[sct/game/gamefunc.c:13-17]`

---

## 3. Catalog Integration and Reference Tracking

The documentation catalogs under `docs/catalog/` serve as external human-readable indices mapping raw function IDs to documented names and script usages.

```mermaid
graph LR
    sub-section["Natural Language to Code Space"]
    ID114["Function ID 114"] --> Name114["get_selected_hero()\ndocs/catalog/functions.md:50"]
    Name114 --> RefFile["func_refs/114.md\ndocs/catalog/func_refs/114.md:1"]
    RefFile --> TSCT1["adesew02.tsct\nadesew02.tsct:165"]
    RefFile --> TSCT2["centre01.tsct\ncentre01.tsct:65"]

    ID162["Function ID 162"] --> Name162["play_loaded_sound()\ndocs/catalog/functions.md:62"]
    Name162 --> RefFile2["func_refs/162.md\ndocs/catalog/func_refs/162.md:1"]
    RefFile2 --> TSCT3["adesew01.tsct\nadesew01.tsct:76"]
```
*Figure 3: Mapping Function IDs to Catalog References and Decompiled Script Usages.*

### Function Catalogs (`functions.md`)
The master catalog `docs/catalog/functions.md` indexes engine functions, providing their string IDs, argument counts, formatted parameter signatures, and global reference counts (`[docs/catalog/functions.md:1-12]()`). For example:
- ID `6`: `add_item_to_char` (4 args) `[docs/catalog/functions.md:12]()`
- ID `114`: `get_selected_hero` (0 args, 77 references) `[docs/catalog/functions.md:50]()`
- ID `162`: `play_loaded_sound` (4 args, 1074 references) `[docs/catalog/functions.md:62]()`
- ID `164`: `run_enemy_generator` (2 args, 263 references) `[docs/catalog/functions.md:63]()`

### Reference Catalogs (`func_refs/*.md`)
Individual reference files (e.g., `docs/catalog/func_refs/114.md`, `docs/catalog/func_refs/112.md`, `docs/catalog/func_refs/126.md`, `docs/catalog/func_refs/171.md`) record exact file paths, line numbers, and snippet contexts where functions are invoked across the script corpus (`[docs/catalog/func_refs/114.md:1-74]()`, `[docs/catalog/func_refs/112.md:1-83]()`, `[docs/catalog/func_refs/126.md:1-77]()`, `[docs/catalog/func_refs/171.md:1-42]()`).

Sources: `[docs/catalog/functions.md:1-86]`, `[docs/catalog/func_refs/114.md:1-74]`, `[docs/catalog/func_refs/112.md:1-83]`, `[docs/catalog/func_refs/126.md:1-77]`, `[docs/catalog/func_refs/171.md:1-43]`

---

## 4. Enemy Generator Pattern Matching Subsystem

In addition to standard function metadata, `gamefunc.c` handles enemy generator scripts via specialized code patterns (`code_pattern`) and matching engines (`[sct/game/gamefunc.c:72-119]()`).

### Pattern Matching Implementation
- `enemy_gen_identify_cp(int** token_pos_ptr)`: Iterates through `ENEMY_GEN_CP_NUM` (`15`) predefined patterns (`enemy_gen_code_patterns`), comparing bytecode tokens against expected constants and variable placeholders (`[sct/game/gamefunc.c:72-119]()`).
- Pattern Constructors: Helper routines like `create_door_cp()`, `create_item_drops_cp()`, `create_wave_threshold_cp()`, and `create_pos_cp()` construct structural matching rules for doors, item drops, wave thresholds, and spawn positions (`[sct/game/gamefunc.c:144-213]()`).
- `enemy_gen_script`: Holds parsed parameters for enemy waves, spawn positions, door IDs, item drops, and delays (`[sct/game/gamefunc.h:18-37]()`, `[sct/game/gamefunc.c:120-142]()`).

Sources: `[sct/game/gamefunc.h:1-38]`, `[sct/game/gamefunc.c:72-213]`

---

# Page: Game Variables and Memory Offsets

# Game Variables and Memory Offsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/gamevar_refs/0.md](docs/catalog/gamevar_refs/0.md)
- [docs/catalog/gamevar_refs/1.md](docs/catalog/gamevar_refs/1.md)
- [docs/catalog/gamevar_refs/100.md](docs/catalog/gamevar_refs/100.md)
- [docs/catalog/gamevar_refs/103.md](docs/catalog/gamevar_refs/103.md)
- [docs/catalog/gamevar_refs/104.md](docs/catalog/gamevar_refs/104.md)
- [docs/catalog/gamevar_refs/119.md](docs/catalog/gamevar_refs/119.md)
- [docs/catalog/gamevar_refs/120.md](docs/catalog/gamevar_refs/120.md)
- [docs/catalog/gamevar_refs/122.md](docs/catalog/gamevar_refs/122.md)
- [docs/catalog/gamevar_refs/123.md](docs/catalog/gamevar_refs/123.md)
- [docs/catalog/gamevar_refs/124.md](docs/catalog/gamevar_refs/124.md)
- [docs/catalog/gamevar_refs/3.md](docs/catalog/gamevar_refs/3.md)
- [docs/catalog/gamevar_refs/4.md](docs/catalog/gamevar_refs/4.md)
- [docs/catalog/gamevars.md](docs/catalog/gamevars.md)
- [sct/game/gamevar.c](sct/game/gamevar.c)

</details>



### Purpose and Scope
This section details how the Silver (1999) script engine manages and accesses game state through global game variables. It covers the `game_var` internal data structure, the concept of triple-offset addressing used to map script references to engine memory structures, lookup mechanisms implemented in the codebase, and the accompanying markdown catalogs (`gamevars.md` and `gamevar_refs/`) that trace every variable's usage across the decompiled script corpus.

---

### 1. The `game_var` Structure and Initialization

In the C toolchain, game variables are represented programmatically and initialized via specific registration routines. The core allocator and struct builder is `init_gv`, which allocates a `game_var` instance using `w_malloc` and assigns its metadata and addressing offsets [sct/game/gamevar.c:3-15].

```c
game_var* init_gv(int id, char* name, char* desc, int first_off, int second_off, int third_off, int len);
``` [sct/game/gamevar.c:3-15]

Specialized room and state variables also have dedicated constructor functions, such as `init_gv_room_cleared`, `init_gv_room_state`, and `init_gv_room_timer`, which configure persistent or transient room tracking parameters [sct/game/gamevar.c:17-51]. The global registry is populated via `init_game_vars`, registering variables ranging from simple flags and input coordinates (`script_trigger`, `CURSOR_X`, `MOUSE_X`) to complex engine pointer tables (`global_inventory_p`, `item_table`, `character_stats_p`) [sct/game/gamevar.c:53-123].

```mermaid
graph TD
    A["init_game_vars"] --> B["init_gv(id, name, desc, fo, so, to, len)"]
    B --> C["w_malloc(sizeof(game_var))"]
    C --> D["game_var Structure Instance"]
    
    subclass["Code Entities"]
    style A fill:#none,stroke:#000
    style B fill:#none,stroke:#000
    style C fill:#none,stroke:#000
    style D fill:#none,stroke:#000
```
*Diagram 1: Game variable initialization flow mapping natural language definitions to `init_gv` code structures.*

Sources: `sct/game/gamevar.c:3-123`

---

### 2. Triple-Offset Addressing and Memory Layout

Game variables in Silver do not simply map to flat global memory addresses; instead, they utilize a **triple-offset addressing** scheme (`first_offset`, `second_offset`, `third_offset`) coupled with a byte length (`len`) [sct/game/gamevar.c:3-15]. This structure enables the game engine to traverse nested pointer hierarchies and structure offsets dynamically when scripts query or mutate engine states.

Examples of registered variables and their structural parameters include:

| Variable ID | Name | First Offset (`fo`) | Second Offset (`so`) | Third Offset (`to`) | Length (`len`) | Description / Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `script_trigger` | `0x02` | `0x00` | `0x02` | `28` | Script trigger state |
| `1` | `CURRENT_LEVEL` | `0x02` | `0x00` | `0x00` | `4` | Current active world level ID |
| `2` | `CURRENT_SCENE` | `0x02` | `0x00` | `0x01` | `4` | Current active scene/room ID |
| `123` | `is_room_cleared` | `0x04` | `0x09` | `0x2C` | `4` | Marks if room completion criteria are met [sct/game/gamevar.c:17-27] |
| `124` | `room_state` | `0x04` | `0x09` | `0x08` | `4` | Determines current state machine phase of the room [sct/game/gamevar.c:29-39] |
| `125` | `room_timer` | `0x02` | `0x00` | `0x5b` | `4` | Elapsed time tracker since room entry [sct/game/gamevar.c:41-51] |

Sources: `sct/game/gamevar.c:17-51`, `sct/game/gamevar.c:53-123`

---

### 3. Catalog Generation: `gamevars.md` and `gamevar_refs`

To bridge raw bytecode symbols with human-readable script development, the repository maintains generated asset catalogs under `docs/catalog/`. 

* **`docs/catalog/gamevars.md`**: Serves as the master index listing all known game variables, their byte lengths, and total reference counts across the script corpus [docs/catalog/gamevars.md:1-133]. For instance, variables like `script_trigger` and `CURRENT_LEVEL` link directly to their respective reference breakdown files [docs/catalog/gamevars.md:13-14].
* **`docs/catalog/gamevar_refs/{id}.md`**: Detailed sub-catalogs (such as `gamevar_refs/123.md` for `is_room_cleared`, `gamevar_refs/1.md` for `CURRENT_LEVEL`, and `gamevar_refs/120.md` for `MAGIC`) list every occurrence of a variable in the `.tsct` script corpus, providing the source file name, line number, and exact line of reference code [docs/catalog/gamevar_refs/1.md:1-54, docs/catalog/gamevar_refs/123.md:1-88].

```mermaid
graph TD
    A["gamevars.md Master Index"] --> B["gamevar_refs/1.md CURRENT_LEVEL"]
    A --> C["gamevar_refs/123.md is_room_cleared"]
    A --> D["gamevar_refs/124.md room_state"]
    
    B --> E["adesew10.tsct Line 67"]
    C --> F["aftastep.tsct Line 40"]
    D --> G["adesew01.tsct Line 32"]
    
    subclass["Catalog and Corpus Entities"]
    style A fill:#none,stroke:#000
    style B fill:#none,stroke:#000
    style C fill:#none,stroke:#000
    style D fill:#none,stroke:#000
    style E fill:#none,stroke:#000
    style F fill:#none,stroke:#000
    style G fill:#none,stroke:#000
```
*Diagram 2: Architecture of the game variable catalog system mapping master indexes to specific `.tsct` script line references.*

Sources: `docs/catalog/gamevars.md:1-133`, `docs/catalog/gamevar_refs/1.md:1-54`, `docs/catalog/gamevar_refs/123.md:1-88`, `docs/catalog/gamevar_refs/124.md:1-92`

---

# Page: Enemy Generator Scripts

# Enemy Generator Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/exbarrac.tsct](out/exbarrac.tsct)
- [out/veranda.tsct](out/veranda.tsct)
- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)
- [sct/game/gamefunc.c](sct/game/gamefunc.c)
- [sct/game/gamefunc.h](sct/game/gamefunc.h)

</details>



## Purpose and Scope

This page covers the implementation and parsing of enemy generator scripts within the `silver-reversing-sct` toolchain. In Silver (1999), rooms configure enemy spawn encounters, waves, positional data, item drops, and triggering thresholds using binary data blocks known as enemy generator scripts. The decompiler parses these raw byte arrays, matches them against known code and data patterns, and emits human-readable interpretation comments alongside the raw data blocks in generated `.tsct` files.

---

## 1. The `enemy_gen_script` Data Model

Enemy generator parameters are collected and structured into memory using the `enemy_gen_script` structure defined in `[sct/game/gamefunc.h:18-37]()`. This structure tracks spawn coordinates, wave counts, active enemy identification lists, item drop tables, and timing delays.

The script execution order is governed by the `enemy_gen_order` enumeration (`[sct/game/gamefunc.h:5]()`), which defines how enemy positions are chosen:
- `SINGLE`: A single designated position or target.
- `SEQUENTIAL`: Iteration through positions sequentially.
- `RANDOM`: Random selection among available positions.

Individual token components within generator scripts are classified via the `enemy_gen_cp_type` enum (`[sct/game/gamefunc.h:6]()`), covering doors, positions, positional order, waves, enemy counts, wave trigger thresholds, drops, delays, and destination variables.

```c
typedef struct enemy_gen_script {
    int door;
    int num_of_positions;
    enemy_gen_order order;
    int num_of_waves;
    int num_of_enemies_in_list;
    int num_of_items_in_list;
    int num_of_enemies_in_each_wave;
    int num_of_enemies_to_trigger_next_wave;
    int delay_between_enemies;
    int delay_for_first_enemy;
    int pos_var_id;
    int dest_var_id;
    int structs_recognized;
    char* enemy_gen_script_var_name;
    char* pos_var_name;
    char* dest_var_name;
    int* enemies_id_list;
    int* items_drop_id_list;
} enemy_gen_script;
```

Initialization of this structure is performed by `create_and_init_enemy_gen_script()`, which sets default sentinel values (such as `-1` for unassigned door and variable IDs) (`[sct/game/gamefunc.c:120-142]()`).

Sources: `[sct/game/gamefunc.h:5-37](), [sct/game/gamefunc.c:120-142]()`

---

## 2. Pattern Matching and Code Patterns

To interpret raw binary script data, the engine employs a pattern-matching subsystem that evaluates token streams against known layout signatures. 

The core identification function is `enemy_gen_identify_cp(int** token_pos_ptr)`, which iterates through registered code patterns (`enemy_gen_code_patterns`), compares fixed tokens against variable placeholders (`VAR`), and returns a populated `cp_cmp_result` structure containing matched variables and advanced token pointers (`[sct/game/gamefunc.c:72-119]()`).

Specific pattern-factory functions construct the individual pattern definitions:
- `create_door_cp()`: Matches door interaction bindings (`[sct/game/gamefunc.c:144-161]()`).
- `create_item_drops_cp()`: Identifies item drop lists (`[sct/game/gamefunc.c:162-179]()`).
- `create_wave_threshold_cp()`: Matches wave transition thresholds (`[sct/game/gamefunc.c:180-198]()`).
- `create_pos_cp()`: Identifies positional array bindings (`[sct/game/gamefunc.c:200-213]()`).

```mermaid
graph TD
  A["RawBinaryTokenStream"] -->|Passed to| B["enemy_gen_identify_cp"]
  B -->|Evaluates| C["create_door_cp"]
  B -->|Evaluates| D["create_item_drops_cp"]
  B -->|Evaluates| E["create_wave_threshold_cp"]
  B -->|Evaluates| F["create_pos_cp"]
  C --> G["cp_cmp_resultMatch"]
  D --> G
  E --> G
  F --> G
```

Sources: `[sct/game/gamefunc.c:72-213]()`

---

## 3. System Architecture and Data Flow

The following diagram bridges natural language concepts of enemy generation semantics to the exact code entities responsible for parsing, pattern matching, and emitting interpretation data in the toolchain.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["EnemySpawnWave"]
    B["ItemDropTable"]
    C["DoorTrigger"]
  end

  subgraph "CodeEntitySpace"
    D["create_enemy_gen_script_from_data_obj"]
    E["enemy_gen_identify_cp"]
    F["enemy_gen_script"]
    G["code_pattern"]
  end

  A -->|Parsed By| D
  B -->|Parsed By| D
  C -->|Matched By| E
  E -->|Uses| G
  D -->|Populates| F
```

Sources: `[sct/game/gamefunc.h:64](), [sct/game/gamefunc.c:72-119]()`

---

## 4. Generated `.tsct` Interpretation Comments

When the decompiler successfully parses an enemy generator data block, it synthesizes a structured summary comment directly into the output `.tsct` file. This allows developers and modders to inspect spawn behaviors without needing to manually decode raw token arrays.

An example of a generated interpretation comment from `[out/veranda.tsct:22-35]()` is shown below:

```tsct
	/* 
		Interpretation of: enemy_gen_script

		Generate at 5 positions from: VAR_20
		Order of positions: Sequential
		Total waves: 1; 4 enemies generated in each wave.
		Trigger wave when there are less than 1 enemies left.
		Delay for first enemy: 50; delay between each enemy: 0
		Enemies:
			flying_imps
			flying_imps
			flying_imps
			flying_imps
 	*/
	enemy_gen_script	{ 0, 1, 5, VAR_20, 8, 1, 4, 2, 5, VAR_21, 9, 0, 1, 1, 105, 105, 105, 105, -1, 5, 0, 50, 6, 1, 7, 1, 1, -1 }	
```

The raw integer array following the `enemy_gen_script` identifier encodes the operational parameters (such as positioning flags, wave counts, enemy ID `105` for flying imps, and timing delays) which map directly back to the fields of the `enemy_gen_script` struct.

Sources: `[out/veranda.tsct:22-36]()`

---

# Page: Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)

# Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/3d_fx.md](docs/catalog/3d_fx.md)
- [docs/catalog/characters.md](docs/catalog/characters.md)
- [docs/catalog/enemies.md](docs/catalog/enemies.md)
- [docs/catalog/items.md](docs/catalog/items.md)
- [docs/catalog/levels.md](docs/catalog/levels.md)
- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope
This document details the asset catalogs maintained under `docs/catalog/` [docs/index.md:17-28] and explains how the Silver reversing toolchain and converter utilize these structured tables to map raw binary IDs, memory handles, and numeric indices to human-readable names, string IDs, and semantic symbols during decompilation and compilation.

---

## 1. Overview of Asset Catalogs & Definition Scripts
Asset catalogs serve as the semantic bridge between the raw numerical arguments passed to Silver engine functions and the domain concepts they represent. These catalogs are derived directly from core game definition scripts (`weapons.sct`, `chartemp.sct`, `charstat.sct`) [docs/catalog/items.md:9] [docs/catalog/enemies.md:9] [docs/catalog/characters.md:9] or catalog documentation files (`docs/catalog/*.md`) [docs/index.md:20-25].

During script decompilation (`sctbin.c`) and assembly (`sctasm.c`), raw identifiers are cross-referenced with these catalog definitions to output descriptive `.tsct` assembly code rather than opaque byte offsets or magic numbers.

Sources: [docs/index.md:1-27](), [docs/catalog/items.md:9-9](), [docs/catalog/enemies.md:9-9](), [docs/catalog/characters.md:9-9]()

---

## 2. Catalog Categories and Data Layouts

### Items Catalog
The items catalog maps item numerical IDs to their corresponding item names and string identifiers (such as `F_MAGIC`, `CATAPULT`, `H_POTION`) [docs/catalog/items.md:13-114]. These values are primarily backed by `weapons.sct` [docs/catalog/items.md:9].
- **Range**: IDs span from `0` (fire) to `114` (nemshld) [docs/catalog/items.md:15-127].
- **Categories**: Magical elements, ranged/melee weapons, scrolls, potions, food, shields, keys, and amulets [docs/catalog/items.md:15-95].

Sources: [docs/catalog/items.md:1-127]()

### Enemies and Characters Catalogs
Enemies and characters use string IDs and numeric handles defined in `chartemp.sct` [docs/catalog/enemies.md:9] and `charstat.sct` [docs/catalog/characters.md:9]. 

* **Enemy Prefixes**: The first letter of an enemy string ID encodes its faction/type behavior [docs/catalog/enemies.md:13-16]:
  - `'h'`: Playable character [docs/catalog/enemies.md:16].
  - `'f'`: Foe/enemy [docs/catalog/enemies.md:16].
  - `'n'`: Neutral entity [docs/catalog/enemies.md:16].
  - Names ending in `.` denote an unplayable friend [docs/catalog/enemies.md:18].
* **Character Handles**: Characters map Dialog IDs, String IDs, and unique engine Handle IDs (e.g., `VHATRED` -> Handle `2293760`) [docs/catalog/characters.md:25-27].

Sources: [docs/catalog/enemies.md:1-195](), [docs/catalog/characters.md:1-156]()

### Levels, Zones, and Rooms
Levels are organized into zones (ATRO, CHAINS, DEADGATE, GNO, RAIN, etc.) containing discrete room numbers mapped to compiled script outputs (`out/*.tsct`) [docs/catalog/levels.md:1-174]. Functions accept these level identifiers to govern room transitions and zone scripts.

Sources: [docs/catalog/levels.md:1-174]()

### Sound Sets and 3D Effects
* **Sound Effects**: Organized into numbered sound sets (`docs/catalog/sound.md:16`) [docs/catalog/sound.md:16-324]. Each set maps an internal sound index to a sample name (e.g., Set 1 Index 1 = `"Dooropn2"`) [docs/catalog/sound.md:17-19]. Ambient script loops load these sets prior to triggering playback [docs/catalog/sound.md:7-8].
* **3D FX**: Lists name IDs, working status, and execution dependencies (e.g., position pointers, scaling vectors) for visual effects like `FIRE`, `SPARK`, and `ROCKFALL` [docs/catalog/3d_fx.md:12-35].

Sources: [docs/catalog/sound.md:1-324](), [docs/catalog/3d_fx.md:1-47]()

---

## 3. Converter Integration & Semantic Resolution

```mermaid
graph TD
    NaturalSpace["Natural Language Space (docs/catalog/*.md)"] --> CatalogStruct["Catalog Lookup Tables"]
    DefinitionScripts["Definition Scripts (weapons.sct, chartemp.sct, charstat.sct)"] --> CatalogStruct
    CatalogStruct --> SctBin["Decompiler (sctbin.c)"]
    CatalogStruct --> SctAsm["Compiler (sctasm.c)"]
    SctBin --> TsctOutput["Human-Readable .tsct Artifacts"]
    SctAsm --> SctBinary["Compiled .sct Binary"]
    
    subgraph "Code Entity Space"
        SctBin
        SctAsm
        CatalogStruct
    end
    
    subgraph "External Artifact Space"
        NaturalSpace
        DefinitionScripts
        TsctOutput
        SctBinary
    end
```
*Figure 1: Bridging Natural Language Catalogs to Code Entity Processing.*
Sources: [docs/index.md:17-27](), [docs/catalog/items.md:9-9](), [docs/catalog/enemies.md:9-9](), [docs/catalog/characters.md:9-9]()

```mermaid
graph LR
    RawID["Raw Binary ID / Index"] --> LookupEngine["Catalog Resolution Engine"]
    LookupEngine --> MatchFound{"Match Found?"}
    MatchFound -->|Yes| NamedSymbol["Emit Named Identifier (e.g., CATAPULT, F_MAGIC)"]
    MatchFound -->|No| RawFallback["Emit Raw Numeric Literal"]
    NamedSymbol --> TsctEmit["Generate .tsct Source Token"]
    RawFallback --> TsctEmit

    subgraph "Code Entity Space"
        LookupEngine
        MatchFound
        NamedSymbol
        RawFallback
        TsctEmit
    end
```
*Figure 2: Data flow for identifier resolution during script translation.*
Sources: [docs/catalog/items.md:13-114](), [docs/catalog/enemies.md:23-195](), [docs/catalog/characters.md:25-156]()

---

# Page: Decompiled Script Corpus (out/)

# Decompiled Script Corpus (out/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/3d_fx.md](docs/catalog/3d_fx.md)
- [docs/catalog/characters.md](docs/catalog/characters.md)
- [docs/catalog/enemies.md](docs/catalog/enemies.md)
- [docs/catalog/items.md](docs/catalog/items.md)
- [docs/catalog/levels.md](docs/catalog/levels.md)
- [out/atro4.tsct](out/atro4.tsct)
- [out/barrlink.tsct](out/barrlink.tsct)
- [out/boilarea.tsct](out/boilarea.tsct)
- [out/courtyrd.tsct](out/courtyrd.tsct)
- [out/davhouse.tsct](out/davhouse.tsct)
- [out/entrance.tsct](out/entrance.tsct)
- [out/fountain.tsct](out/fountain.tsct)
- [out/gnolib1.tsct](out/gnolib1.tsct)
- [out/gnolib2.tsct](out/gnolib2.tsct)
- [out/gotolift.tsct](out/gotolift.tsct)
- [out/h_intomb.tsct](out/h_intomb.tsct)
- [out/nether.tsct](out/nether.tsct)
- [out/swamp1.tsct](out/swamp1.tsct)
- [out/swamp2.tsct](out/swamp2.tsct)

</details>



The `out/` directory houses the complete set of 461 generated binary (`.sct`) and human-readable assembly (`.tsct`) script artifacts produced by the `silver-reversing-sct` toolchain. These files represent all level control scripts, global definitions, character attributes, item properties, and sound/effect mapping tables extracted from Silver (1999). 

This corpus bridges binary game assets and high-level logic, allowing developers and modders to inspect room behaviors, quest flows, and entity attributes.

```mermaid
graph TD
    subcode["Corpus Artifacts (out/)"]
        Levels["Level Scripts<br/>atro4.tsct, courtyrd.tsct<br/>[docs/catalog/levels.md:10-57]()"]
        Defs["Definition Scripts<br/>weapons.sct, charstat.sct<br/>[docs/catalog/items.md:9-127]()"]
        Mods["Modded Scripts<br/>towngate.tsct<br/>[docs/catalog/levels.md:142-142]()"]
    end
    Catalogs["Asset Catalogs<br/>[docs/catalog/index.md]()"] --> Levels
    Catalogs --> Defs
    Levels --> Artifacts[.sct/.tsct Output]
    Defs --> Artifacts
    Mods --> Artifacts

    style Levels fill:none,stroke:#000,stroke-width:2px
    style Defs fill:none,stroke:#000,stroke-width:2px
    style Mods fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/catalog/levels.md:10-142](), [docs/catalog/items.md:9-127]()

---

## 5.1. Level and Room Scripts

Level scripts govern individual in-game rooms across Silver's main world zones (such as ATRO, Chains, Deadgate, Gno, and Rain). Each room script defines zone-specific ambiance, enemy spawn conditions via `enemy_gen_script` structures, localized camera parameters, and trigger handlers for puzzles or cutscenes.

Room scripts follow a standardized execution lifecycle defined by core event blocks (`._on_load`, `._infinite_loop`, and `._on_exit`) alongside modular helper routines designated as `._SCRIPT_N` [out/courtyrd.tsct:41-118](), [out/davhouse.tsct:61-161]().

For details, see [Level and Room Scripts](#5.1).

Sources: [docs/catalog/levels.md:10-174](), [out/courtyrd.tsct:41-118](), [out/davhouse.tsct:61-161]()

---

## 5.2. Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)

Non-level scripts serve as the foundational database for items, enemies, playable characters, sound sets, and visual effects. Rather than controlling room logic, these files act as data catalogs that back the documentation tables under `docs/catalog/` [docs/catalog/items.md:9-127](), [docs/catalog/enemies.md:9-195](), [docs/catalog/characters.md:9-156]().

- `weapons.sct`: Defines item identifiers, magical attributes, and container mappings [docs/catalog/items.md:9-127]().
- `chartemp.sct`: Catalogues enemy templates, spawn profiles, and classification prefixes (`h`, `f`, `n`) [docs/catalog/enemies.md:9-23]().
- `charstat.sct`: Defines base statistics, handle IDs, and dialog associations for characters [docs/catalog/characters.md:9-26]().

For details, see [Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)](#5.2).

Sources: [docs/catalog/items.md:9-127](), [docs/catalog/enemies.md:9-195](), [docs/catalog/characters.md:9-156]()

---

## 5.3. Mods: Easier Bell Password (towngate)

The corpus not only archives original game logic but also supports modding workflows. By decompiling a target binary script like `towngate.sct` into `.tsct`, editors can alter puzzle constraints—such as simplifying complex audio-visual password sequences—and recompile the modified source back into a functional binary asset for the game engine.

```mermaid
flowchart LR
    Original[towngate.sct] -->|Decompile| Source[towngate.tsct]
    Source -->|Edit Logic| Modified[Modified .tsct]
    Modified -->|Compile| Recompiled[towngate.sct]
    Recompiled --> Game[Silver Game Engine]

    style Original fill:none,stroke:#000,stroke-width:2px
    style Source fill:none,stroke:#000,stroke-width:2px
    style Modified fill:none,stroke:#000,stroke-width:2px
    style Recompiled fill:none,stroke:#000,stroke-width:2px
    style Game fill:none,stroke:#000,stroke-width:2px
```

For details, see [Mods: Easier Bell Password (towngate)](#5.3).

Sources: [docs/catalog/levels.md:142-142]()

---

# Page: Level and Room Scripts

# Level and Room Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/adesew02.tsct](out/adesew02.tsct)
- [out/black_in.tsct](out/black_in.tsct)
- [out/boneyard.tsct](out/boneyard.tsct)
- [out/boneyrd3.tsct](out/boneyrd3.tsct)
- [out/cave.tsct](out/cave.tsct)
- [out/centre02.tsct](out/centre02.tsct)
- [out/gnostair.tsct](out/gnostair.tsct)
- [out/gorge.tsct](out/gorge.tsct)
- [out/h_orout.tsct](out/h_orout.tsct)
- [out/h_torain.tsct](out/h_torain.tsct)
- [out/icecave4.tsct](out/icecave4.tsct)
- [out/jack2.tsct](out/jack2.tsct)
- [out/libarea4.tsct](out/libarea4.tsct)
- [out/libarea5.tsct](out/libarea5.tsct)
- [out/mushring.tsct](out/mushring.tsct)
- [out/newleft0.tsct](out/newleft0.tsct)
- [out/palace2.tsct](out/palace2.tsct)
- [out/rayalley.tsct](out/rayalley.tsct)
- [out/tavern01.tsct](out/tavern01.tsct)
- [out/telecave.tsct](out/telecave.tsct)
- [out/towngate.tsct](out/towngate.tsct)
- [out/wizard.tsct](out/wizard.tsct)
- [out/wiztower.tsct](out/wiztower.tsct)

</details>



## Purpose and Scope
This section details the organization, structural anatomy, and execution patterns of per-room level scripts within the decompiled Silver script corpus (`out/`). Level scripts govern runtime behavior, room state transitions, interactive triggers, ambient effects, enemy generation, and character cutscenes across Silver's distinct geographical zones (`atro`, `gno`, `swamp`, `boneyard`, `icecave`, `palace`, etc.). 

---

## Zone Organization and Representative Scripts

Silver's game world is divided into distinct zones, each managed by specific `.tsct` scripts compiled into `.sct` binaries. Below is a breakdown of key zones and their representative room scripts:

| Zone | Zone Prefix / Description | Representative Scripts | Key Functional Role |
| :--- | :--- | :--- | :--- |
| **Atrocity / Caves** | `atro` | `out/cave.tsct` [out/cave.tsct:1-197](), `out/telecave.tsct` [out/telecave.tsct:1-167]() | Ambient sound management, torch animations, random enemy wave generation, treasure chest item seeding. |
| **Gnome Area** | `gno` | `out/gnostair.tsct` [out/gnostair.tsct:1-233](), `out/libarea5.tsct` [out/libarea5.tsct:1-237]() | Boss tracking (`fimpboss`), multi-stage dialog triggers, custom AI script injection (`ai_script`). |
| **Swamp** | `swamp` | `out/h_orout.tsct` [out/h_orout.tsct:1-244]() | Oracle/Haven sequencing, multi-character formation walking, camera/scene overrides. |
| **Ice Caves** | `icecave` | `out/icecave4.tsct` [out/icecave4.tsct:1-246]() | Room state machine synchronization, door triggers (`CLICKED_DOOR`), enemy generators (`enemy_gen_script`). |
| **Town / Palace** | `palace`, `metal` | `out/towngate.tsct` [out/towngate.tsct:1-286](), `out/wiztower.tsct` [out/wiztower.tsct:1-241](), `out/wizard.tsct` [out/wizard.tsct:1-276](), `out/centre02.tsct` [out/centre02.tsct:1-237](), `out/rayalley.tsct` [out/rayalley.tsct:1-272](), `out/black_in.tsct` [out/black_in.tsct:1-236]() | Complex puzzle handling (e.g., bell codes), villager combat AI, Smacker background video playback (`play_2d_anim`), multi-hero state validation. |

Sources: `out/cave.tsct:1-198`, `out/gnostair.tsct:1-234`, `out/wiztower.tsct:1-241`, `out/telecave.tsct:1-167`, `out/h_orout.tsct:1-244`, `out/towngate.tsct:1-286`, `out/wizard.tsct:1-276`, `out/centre02.tsct:1-237`, `out/rayalley.tsct:1-272`, `out/black_in.tsct:1-236`, `out/libarea5.tsct:1-237`, `out/icecave4.tsct:1-246`

---

## Common Script Structure Patterns

Every decompiled level script (`.tsct`) adheres to a uniform structure comprising data declarations and lifecycle event handlers.

### Structural Anatomy
1. **`._DATA`**: Declares local vectors, character handles, position arrays, enemy generator scripts, sound references, and dialogue strings.
2. **`._on_load`**: Executed once when the player enters the room. Handles resource preloading (`load_sound_set`, `load_char`, `load_item`), background music (`play_bgm`), 2D Smacker animations (`play_2d_anim`), and conditional initialization based on `gamevar room_state` and `gamevar is_room_cleared`.
3. **`._infinite_loop`**: Executed every frame while the player remains in the room. Drives ongoing state machines, checks enemy thresholds, and invokes subroutines (`._SCRIPT_3`, `._SCRIPT_4`, etc.).
4. **`._on_exit`**: Executed when leaving the room. Updates `gamevar room_state`, flags `gamevar is_room_cleared = int 1`, and propagates scene overwrite actions to adjacent rooms via `set_scene_overwrite_act()`.
5. **`._SCRIPT_X`**: Numbered subroutines containing modular logic blocks such as dialogue trees, enemy wave spawning, and position checks.

### Diagram: Room Lifecycle Execution Flow
The following diagram maps the logical flow from natural language room lifecycle stages to concrete script sections:

```mermaid
graph TD
    EnterRoom["Player Enters Room"] --> OnLoad["._on_load (Init Resources & State)"]
    OnLoad --> CheckCleared{gamevar is_room_cleared?}
    
    CheckCleared -- True --> RunCleared["Execute Clear Scripts"]
    CheckCleared -- False --> RunStateSwitch["Switch on gamevar room_state"]
    
    RunStateSwitch --> State1["case 1: Execute SCRIPT_X"]
    RunStateSwitch --> State2["case 2: Execute SCRIPT_Y"]
    
    subgraph FrameLoop [._infinite_loop Frame Tick]
        Tick["Frame Update"] --> LoopCheck{Not Cleared?}
        LoopCheck -- Yes --> FrameSwitch["Switch on room_state / Tick Subroutines"]
    end
    
    OnLoad --> FrameLoop
    FrameLoop --> ExitRoom["Player Exits Room"]
    
    ExitRoom --> OnExit["._on_exit (Update room_state & Scene Overwrites)"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `out/cave.tsct:82-149`, `out/gnostair.tsct:24-114`, `out/towngate.tsct:28-114`

---

## Zone Script Case Studies

### 1. Cave & Dungeon Zone (`atro`)
Cave and dungeon scripts emphasize atmosphere, ambient audio looping, and procedural enemy generation. 
* **Initialization (`._on_load`)**: Preloads weapon models (e.g., `load_item(int 93 /* cutlass */)`), plays background tracks (`play_bgm("DeadIn1")`), and binds 2D torch animations via Smacker coordinates (`gamevar SMACKER_X`, `gamevar SMACKER_Y`) [out/cave.tsct:83-112]().
* **Enemy Generators**: Utilizes `enemy_gen_script` structures defined in `._DATA` to spawn waves of monsters (e.g., `bat`, `drop_wraith`, `grow_skel`) based on spatial coordinate arrays [out/cave.tsct:12-80]().

Sources: `out/cave.tsct:1-198`, `out/telecave.tsct:1-167`

### 2. Town & Palace Zone (`palace` / `metal`)
Palace and town scripts feature complex puzzle mechanics, such as sequence verification and multi-character synchronization.
* **Puzzle Logic (`towngate.tsct`)**: Implements bell code verification. It tracks player proximity to input zones (`gamevar global_zone_type`), records timed intervals via `call reset_local_timer()`, compares input arrays (`@arr`), and triggers portcullis animations and sound references upon success [out/towngate.tsct:161-286]().
* **Hero Party Resolution (`wizard.tsct`)**: Iterates through active party members using `call get_david_char()` and `call get_next_char_from_list()`, mapping handle IDs to local variables (`VAR_18` through `VAR_23`) to determine contextual dialogue trees (`S_DVDTHA`, `V_DVDTHA`, `J_DVDTHA`) [out/wizard.tsct:145-181]().

Sources: `out/towngate.tsct:1-286`, `out/wizard.tsct:1-276`, `out/centre02.tsct:1-237`, `out/rayalley.tsct:1-272`

### 3. Gnome & Swamp Zone (`gno`, `swamp`)
* **Boss Tracking (`gnostair.tsct`)**: Room exit logic (`._on_exit`) validates whether `IMPBOSS` (`call is_char_handle_in_level(int 4194304)`) is present to determine whether to increment `gamevar room_state` or reset it to `0` [out/gnostair.tsct:80-114]().
* **AI Script Injection (`libarea5.tsct`)**: Dynamically assigns custom movement and animation behaviors (`play_char_ai_script`) to imp characters using bytecode parameter arrays [out/libarea5.tsct:23-28]().

Sources: `out/gnostair.tsct:1-234`, `out/libarea5.tsct:1-237`, `out/h_orout.tsct:1-244`

---

## Code Entity to Script Mapping Architecture

The following diagram illustrates how high-level game entities (characters, enemy generators, and zone variables) map to the underlying script execution functions called within level scripts:

```mermaid
graph LR
    TSCT["Level Script (.tsct)"] -->|._on_load| LoadCalls["call load_char() / call load_sound_set()"]
    TSCT -->|._infinite_loop| LoopCalls["call run_enemy_generator() / call start_dialog()"]
    TSCT -->|._on_exit| ExitCalls["gamevar room_state = X / call set_scene_overwrite_act()"]

    LoadCalls --> C1["CodeEntity: Game Engine Asset Loader"]
    LoopCalls --> C2["CodeEntity: Runtime Subsystem (AI & Dialogue)"]
    ExitCalls --> C3["CodeEntity: Scene Persistence Manager"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `out/cave.tsct:83-149`, `out/towngate.tsct:28-114`, `out/wiztower.tsct:39-131`

---

# Page: Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)

# Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/alphamap.tsct](out/alphamap.tsct)
- [out/charstat.tsct](out/charstat.tsct)
- [out/chartemp.tsct](out/chartemp.tsct)
- [out/extra.tsct](out/extra.tsct)
- [out/fxscrdef.tsct](out/fxscrdef.tsct)
- [out/sfxdefs.tsct](out/sfxdefs.tsct)
- [out/weapons.tsct](out/weapons.tsct)

</details>



## Purpose and Scope
Definition scripts are non-level data scripts in the Silver (1999) engine that back global asset catalogs, item properties, character archetypes, sound effect tables, and 3D visual effect definitions. Unlike level scripts that control room-specific scripting logic and state machines, definition scripts serve as static data repositories parsed at engine startup. They are compiled to and decompiled from `.sct` binary files via the toolchain and represented in human-readable form under `out/` as `.tsct` files (e.g., `out/weapons.tsct`, `out/chartemp.tsct`, `out/charstat.tsct`, `out/sfxdefs.tsct`, `out/fxscrdef.tsct`, `out/extra.tsct`, `out/alphamap.tsct`).

Sources: `out/weapons.tsct:1-129()`, `out/chartemp.tsct:1-134()`, `out/sfxdefs.tsct:1-190()`

---

## 1. Engine Binding via Gamevar Export Blocks

Definition scripts interface with the Silver engine by assigning nested data block pointers to predefined global engine variables (`gamevar`). Depending on the script type, this binding occurs inside an initialization block such as `._on_load` or `._SCRIPT_0`.

For example, `out/extra.tsct` defines template structures for spells and projectiles and binds them to `extra_templates`:
```tsct
._DATA
	VAR_0	{ VAR_1, 3072, 0, VAR_2, 9216, 0, ... 0 }	
	VAR_1	"iceshard"	
	VAR_2	"icomet"	
...
._on_load
	gamevar extra_templates = var &VAR_0
```

Similarly, `out/alphamap.tsct` binds rendering alpha maps and texture line data tables via script execution blocks:
```tsct
._SCRIPT_0
	gamevar alpha_map_data = var &VAR_8
	gamevar texture_line_data = var &VAR_13
```

```
Title: "Gamevar Binding Architecture"

[DefinitionScript_TSCT] --> [DataSection_DATA]
[DataSection_DATA] --> [VariableReferences_VAR_N]
[InitializationBlock_on_load] -->|Assigns Pointer| [EngineGlobal_gamevar]
[EngineGlobal_gamevar] --> [EngineRuntime_Catalogs]
```
Sources: `out/extra.tsct:12-29()`, `out/alphamap.tsct:1-20()`

---

## 2. Weapon and Equipment Catalog (`weapons.tsct`)

The `weapons.tsct` script defines weapon statistics, inventory item names, damage thresholds, weight values, and equipment category flags. The file is structured around large hierarchical data definitions in the `._DATA` section containing numeric ranges and fixed-width or null-terminated string tokens.

Key elements inside `out/weapons.tsct` include:
* **Item Display Strings:** Character strings representing inventory labels such as `"Money  "`, `"Arrows "`, `"Knives "`, `"Axes   "`, `"Bombs  "`, and `"Fire   "` [out/weapons.tsct:61-66()].
* **Damage and Combat Statistics:** Numerical vectors defining attack speed, base damage ranges, durability coefficients, and critical multipliers [out/weapons.tsct:13-60()].
* **Equipment Compatibility Arrays:** Bitfield and index arrays specifying which character classes or slot types can equip specific items [out/weapons.tsct:123-129()].

```
Title: "Weapon and Equipment Definition Dataflow"

[weapons.sct] -->|Decompilation| [sctbin.c_Parsing] --> [weapons.tsct]
[weapons.tsct] -->|._DATA Arrays| [ItemAttributeVectors]
[weapons.tsct] -->|String Literals| [InventoryLabels]
[InventoryLabels & Attributes] -->|Compilation| [sctasm.c] --> [weapons.sct (Binary)]
```
Sources: `out/weapons.tsct:1-129()`

---

## 3. Character Templates and Statistics (`chartemp.tsct`, `charstat.tsct`)

Character definitions are split across two primary scripts that govern entity instantiation and attribute scaling:

### Character Templates (`chartemp.tsct`)
`chartemp.tsct` maps model/sprite identifiers to behavior templates and spawn properties. Each entry links an internal asset filename string (e.g., `"ffirel\"`, `"ffiresprtpt"`, `"fbearc"`, `"fsgrunt"`, `"frcaptain"`) with state flags, AI profile indices, and default equipment slots [out/chartemp.tsct:12-134()].

### Character Statistics (`charstat.tsct`)
`charstat.tsct` defines base RPG statistics for named characters and enemies (such as `"Edith ="`, `"Georgei"`, `"Flo"`, and `"Longjohn\sf"`). These records define floating-point multiplier arrays for attributes like hit points, mana, strength, and defense ratings [out/charstat.tsct:12-33()].

```
Title: "Character Asset and Stat Registry Mapping"

[chartemp.tsct] -->|Model Identifiers & AI Profiles| [EngineCharacterFactory]
[charstat.tsct] -->|Stat Multipliers & Base Values| [EngineRPGSystem]
[EngineCharacterFactory] --> [ActiveGameWorldEntities]
[EngineRPGSystem] --> [ActiveGameWorldEntities]
```
Sources: `out/chartemp.tsct:1-134()`, `out/charstat.tsct:1-33()`

---

## 4. Sound and Special Effect Definitions (`sfxdefs.tsct`, `fxscrdef.tsct`)

Audio-visual feedback systems rely on declarative definition tables to map game events to specific sound banks and 3D particle scripts.

### Sound Effect Definitions (`sfxdefs.tsct`)
`sfxdefs.tsct` is a massive mapping table containing over 2,200 lines of sound definitions [out/sfxdefs.tsct:1-190()]. Each entry links a sound event ID or trigger condition to audio asset names (e.g., `"thud2"`, `"swrdatt1"`, `"SWRDBLK1"`, `"ARRFLESH"`) along with attenuation, pitch variance, volume, and looping flags:
```tsct
VAR_0	{ 0, VAR_1, 0, 220, 1, 100, -1 }	
VAR_1	"BLANK"	
VAR_2	{ 26, VAR_3, 0, 65, 1, 100, 35, VAR_4, 0, 35, 1, 100, 44, VAR_5, 0, 35, 1, 100, -1 }	
VAR_3	"thud2"	
```

### Special Effect Definitions (`fxscrdef.tsct`)
`fxscrdef.tsct` establishes parameters for 3D visual effects, particle emitters, and spell animations. It organizes numerical parameter lists and type headers terminated by `-1` boundary markers [out/fxscrdef.tsct:1-103()].

Sources: `out/sfxdefs.tsct:1-190()`, `out/fxscrdef.tsct:1-103()`

---

# Page: Mods: Easier Bell Password (towngate)

# Mods: Easier Bell Password (towngate)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/h_orout.tsct](out/h_orout.tsct)
- [out/icecave4.tsct](out/icecave4.tsct)
- [out/mods/easier_bell_pwd/how to use.txt](out/mods/easier_bell_pwd/how to use.txt)
- [out/mods/easier_bell_pwd/towngate.sct](out/mods/easier_bell_pwd/towngate.sct)
- [out/mods/easier_bell_pwd/towngate.tsct](out/mods/easier_bell_pwd/towngate.tsct)
- [out/rayalley.tsct](out/rayalley.tsct)
- [out/towngate.tsct](out/towngate.tsct)
- [out/wizard.tsct](out/wizard.tsct)

</details>



This page provides a technical case study of the Towngate mod included in the `silver-reversing-sct` corpus. It details how human-readable `.tsct` scripts can be edited to alter game logic—specifically bypassing prerequisites and modifying timing constraints—recompiled via the toolchain into binary `.sct` format, and deployed into Silver's file structure.

Sources: [`out/mods/easier_bell_pwd/how to use.txt:1-12`](), [`out/mods/easier_bell_pwd/towngate.tsct:1-60`]()

---

## Mod Objectives and Design

The Towngate level (`levels/rain/towngate/`) features a bell password puzzle that requires the player to visit a tavern in a previous area to discover the sequence (`3, 2, 1`), and then execute the ring sequence within tight timing windows. The easier bell password mod modifies this behavior in two ways:
1. **Bypasses Tavern Dependency**: Hardcodes the code discovery state (`is_code_given = 1`), eliminating the requirement to talk to the chronicler or visit the tavern [out/mods/easier_bell_pwd/towngate.tsct:49]().
2. **Timing Adjustments**: Extends the tolerances and state phases inside the bell interaction script [`out/mods/easier_bell_pwd/towngate.tsct:196-264`]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Player Visits Tavern"] --> B["Obtain Bell Code"]
        B --> C["Walk to Towngate Bell"]
        C --> D["Precise Timing Rings"]
    end

    subgraph "Code Entity Space"
        E["out/mods/easier_bell_pwd/towngate.tsct"] -->|Sets| F["is_code_given = 1"]
        E -->|Modifies| G["_check_password"]
        F --> H["towngate.sct Binary Output"]
        G --> H
    end

    B -.->|Bypassed by| F
    D -.->|Relaxed by| G
```
Sources: [`out/mods/easier_bell_pwd/how to use.txt:1-5`](), [`out/mods/easier_bell_pwd/towngate.tsct:49](), [`out/mods/easier_bell_pwd/towngate.tsct:196-264`]()

---

## Script Modification Comparison

Comparing the original decompiled script `out/towngate.tsct` with the modded script `out/mods/easier_bell_pwd/towngate.tsct` reveals how game variables are initialized differently in the `._DATA` block.

In the modified script, `is_code_given` is explicitly initialized to `1`:
```tsct
is_code_given	1
```
Sources: [`out/mods/easier_bell_pwd/towngate.tsct:49](), [`out/towngate.tsct:12-28`]()

The interaction dispatcher evaluates this state directly during `._check_bell_interaction`:
```tsct
._check_bell_interaction
	if(var is_code_given) {
			if(var code_cracked == int 0) {
					// Lock the door
					execute lock_gate_door
					// Check password
					execute check_password
			}
			else {
					execute check_bell_click
			}
	} else {
		execute lock_gate_door
		execute check_bell_click
	}
```
Sources: [`out/mods/easier_bell_pwd/towngate.tsct:165-179`]()

```mermaid
graph TD
    subgraph "Execution Flow"
        I["_check_bell_interaction"] --> J{"is_code_given == 1?"}
        J -->|Yes, Modded Default| K{"code_cracked == 0?"}
        J -->|No, Original Default| L["execute lock_gate_door"]
        K -->|Yes| M["execute lock_gate_door"]
        M --> N["execute check_password"]
        K -->|No| O["execute check_bell_click"]
        L --> O
    end
```
Sources: [`out/mods/easier_bell_pwd/towngate.tsct:165-179`]()

---

## Compilation and Installation Pipeline

To transform the modified `.tsct` text file back into an executable binary script (`.sct`) compatible with Silver (1999), the toolchain's compiler pipeline (`sctasm.c`) is invoked. 

```mermaid
graph LR
    subgraph "Toolchain Build Pipeline"
        P["towngate.tsct"] --> Q["sct.exe -g"]
        Q --> R["towngate.sct"]
    end

    subgraph "Deployment"
        R --> S["Silver Game Directory Levels"]
        S --> T["rain/towngate/towngate.sct"]
    end
```
Sources: [`out/mods/easier_bell_pwd/how to use.txt:6-12`]()

### Installation Steps
1. Locate the game's installation directory, specifically the target level folder:
   `Silver/silver/levels/rain/towngate/` [out/mods/easier_bell_pwd/how to use.txt:10-11]()
2. Back up the original `towngate.sct` file [out/mods/easier_bell_pwd/how to use.txt:8]().
3. Copy the compiled modded `towngate.sct` into the directory, overwriting the original file [out/mods/easier_bell_pwd/how to use.txt:8]().

Sources: [`out/mods/easier_bell_pwd/how to use.txt:1-12`]()

---

# Page: Auxiliary Tooling and Docs Site

# Auxiliary Tooling and Docs Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/index.md](docs/index.md)
- [eng.exe](eng.exe)
- [eng/eng.c](eng/eng.c)

</details>



The auxiliary tooling and documentation site comprise companion utilities and structured reference catalogs that assist developers and reverse engineers in interacting with Silver's proprietary file formats and debugging environments. This includes the dialogue file transformation tool (`eng/eng.c`), instructions for activating the game's hidden debug console (`docs/console`), and the comprehensive documentation corpus (`docs/index.md`) housing asset catalogs for game variables, functions, items, and sound effects.

For deep technical specifics on sub-topics, refer to the respective child pages:
- [eng.exe Dialogue Tool](#6.1)
- [Game Console and Debugging](#6.2)

---

## eng.exe Dialogue Tool (`eng/eng.c`)

Dialogue scripts in Silver are stored in proprietary `.eng` files encrypted via an incremental XOR byte transformation. The auxiliary program `eng/eng.c` handles decoding and encoding these dialogue script assets to and from plain-text readable formats (`.dec`).

The program exposes an entry point `main` [eng/eng.c:56-77]() that accepts an operation mode (`0` for decode, `1` for encode) and an optional target file path. The core transformation logic resides in `xor_file` [eng/eng.c:10-54](), which reads the source binary, applies an initial XOR key of `0x52` incremented by `0x54` per byte, creates a file backup via `backup_file_gcc`, and outputs the processed stream.

```mermaid
graph TD
    A["main(argc, argv)"] -->|Op=0: Decode| B["xor_file(filepath, 0)"]
    A -->|Op=1: Encode| C["xor_file(filepath, 1)"]
    B --> D["backup_file_gcc(filepath)"]
    C --> D
    D --> E["Apply XOR: buff[i] ^ xor_val"]
    E --> F[".dec or .eng Output File"]

    sub: "Code Entity Space"
    click A "eng/eng.c"
    click B "eng/eng.c"
    click C "eng/eng.c"
    click D "file/fileutils.h"
    click E "eng/eng.c"
```
*Figure 1: Control flow and transformations performed by the `eng.exe` toolchain.*

For details, see [eng.exe Dialogue Tool](#6.1).

**Sources:**
- `eng/eng.c`: [eng/eng.c:1-77]()

---

## Game Console and Debugging (`docs/console`)

Silver features an in-game text console used for debugging and viewing runtime diagnostics. By altering specific configuration flags or memory addresses covered under `docs/console/console.md`, developers can activate Silver's read-only console interface. 

The console operates alongside the decompiled script corpus, allowing interactive observation of game state variables, function calls, and error tracking during level script execution.

For details, see [Game Console and Debugging](#6.2).

**Sources:**
- `docs/index.md`: [docs/index.md:14-16]()

---

## Documentation Site & Asset Catalogs (`docs/index.md`)

The documentation site (`docs/index.md`) serves as the central hub for understanding raw script arguments, numeric IDs, and string identifiers mapped to game concepts [docs/index.md:1-27](). It indexes structured markdown catalogs across several domains:

- **Items Catalog**: Maps item IDs to readable names (`docs/catalog/items.md`).
- **Enemies Catalog**: Identifies creature types and behavioral references (`docs/catalog/enemies.md`).
- **Characters Catalog**: Lists game character indices (`docs/catalog/characters.md`).
- **Levels & Zones Catalog**: Correlates map indices to internal zone/room layouts (`docs/catalog/levels.md`).
- **Sound Effects Catalog**: Tabulates sound sets and index mappings for ambient and trigger audio (`docs/catalog/sound.md`).
- **3D Effects Catalog**: References visual particle and spell FX IDs (`docs/catalog/3d_fx.md`).
- **Game Variables & Functions**: Maps memory offsets and native engine hooks (`docs/catalog/gamevars.md`, `docs/catalog/functions.md`).

```mermaid
graph TD
    A["docs/index.md"] --> B["docs/catalog/items.md"]
    A --> C["docs/catalog/enemies.md"]
    A --> D["docs/catalog/sound.md"]
    A --> E["docs/catalog/gamevars.md"]
    A --> F["docs/catalog/functions.md"]
    D --> G["Sound Set Table: sound num -> name"]

    sub: "Natural Language Space to Code Entity Space"
    click A "docs/index.md"
    click D "docs/catalog/sound.md"
    click F "docs/catalog/functions.md"
```
*Figure 2: Structure of the markdown documentation catalogs supporting asset identification.*

**Sources:**
- `docs/index.md`: [docs/index.md:1-27]()
- `docs/catalog/sound.md`: [docs/catalog/sound.md:1-324]()

---

# Page: eng.exe Dialogue Tool

# eng.exe Dialogue Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eng.exe](eng.exe)
- [eng/eng.c](eng/eng.c)

</details>



## Purpose and Scope
The `eng.exe` utility (source code located at `eng/eng.c`) is a specialized command-line tool designed to decode and encode `.eng` dialogue and text container files used by the Silver game engine. Because Silver obfuscates text and dialogue resource files using a rolling XOR cipher, this tool transforms encrypted binary `.eng` files into readable plaintext-like files (using a `.dec` extension) and vice versa.

Sources: `eng/eng.c:1-78`

---

## Core Transformation Algorithm
The primary routine responsible for file transformation is `xor_file(char* filepath, int op)` [eng/eng.c:10-54]. This function performs a sequential byte-by-byte XOR operation where the encryption/decryption key increments dynamically for each subsequent byte read from the file stream.

### Key Implementation Details
* **Initial XOR Key**: The sequence starts with `xor_val = 0x52` [eng/eng.c:11].
* **Key Increment**: For every processed byte, the key increments by `0x54` (`xor_val += 0x54`) [eng/eng.c:31].
* **Operation Mode**: 
  * `op == 0`: Decodes the input file, outputting to a `.dec` extension [eng/eng.c:14].
  * `op == 1`: Encodes the file, outputting to an `.eng` extension [eng/eng.c:14].
* **Safety Backup**: Prior to modification, `backup_file_gcc(filepath)` [eng/eng.c:25] (provided via `file/fileutils.h`) creates a safety backup of the target file.

```mermaid
graph TD
    A["main(int argc, char* argv[])"] -->| "passes filepath and op" | B["xor_file(char* filepath, int op)"]
    B -->| "calls" | C["backup_file_gcc(char* filepath)"]
    B -->| "reads raw stream" | D["fgetc(FILE* f)"]
    D -->| "applies rolling XOR" | E["buff[i] ^ xor_val"]
    E -->| "writes transformed bytes" | F["fopen(filepath_out, 'w')"]
    
    sub:Sources: eng/eng.c:10-77, file/fileutils.h
```
Sources: `eng/eng.c:10-54`, `file/fileutils.h`

---

## Command-Line Interface and Execution Flow
The entry point `main(int argc, char* argv[])` [eng/eng.c:56-77] manages command-line parameters, validation, and execution delegation.

### Command-Line Arguments
1. **Operation (`op`)**: Optional first argument (`argv[1]`). `0` for decode, `1` for encode. Defaults to `0` [eng/eng.c:59,62].
2. **Filepath**: Optional second argument (`argv[2]`). If omitted, the tool falls back to a hardcoded default path targeting a standard Steam installation of Silver: `D:\SteamLibrary\steamapps\common\Silver\silver\levels\gno\veranda\veranda.eng` [eng/eng.c:57-70].

```mermaid
graph TD
    CLI["CLI Execution"] -->| "argv[1]: op" | CheckOp["Check op == 0 or 1"]
    CheckOp -->| "Invalid" | Err["Print Error and Exit -1"]
    CheckOp -->| "Valid" | CheckPath["Check argv[2]: filepath"]
    CheckPath -->| "Provided" | RunCustom["Execute xor_file(filepath, op)"]
    CheckPath -->| "Omitted" | RunDefault["Execute xor_file(default_filepath, op)"]
    
    sub:Sources: eng/eng.c:56-77
```
Sources: `eng/eng.c:56-77`

---

# Page: Game Console and Debugging

# Game Console and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/img/silver_alpha.png](docs/img/silver_alpha.png)
- [docs/img/silver_logo.png](docs/img/silver_logo.png)
- [docs/index.md](docs/index.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This section details the activation and utilization of Silver's in-game debugging features (`docs/index.md`) alongside the toolchain's internal console printing and diagnostic subsystems (`sct/print/asm/console.c` and `sct/print/bin/console.c`). It explains how developers inspect binary layouts, bytecode streams, and compilation logs during the decompile-modify-compile cycle.

Sources: `[docs/index.md:1-27]()`, `[readme.md:61-68]()`

---

## In-Game Console and Diagnostic Overview
Silver provides built-in debugging documentation and diagnostic hooks referenced under the documentation index (`docs/index.md`). Activating Silver's read-only console enables real-time inspection of game variables, level scripts, and execution flow when testing modified `.sct` binaries (such as custom puzzle modifications or level script tweaks).

Sources: `[docs/index.md:14-15]()`

### Diagram: Console Debugging Data Flow
This diagram bridges the conceptual debugging workflow (Natural Language Space) to the execution modules within `sct.exe` (Code Entity Space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["VerandaScript(.tsct)"] --> NL2["EngineExecution"]
        NL2 --> NL3["InGameConsole"]
    end
    subgraph "CodeEntitySpace"
        CE1["sct/sct.c"] --> CE2["sct/convert/asm/sctasm.c"]
        CE1 --> CE3["sct/convert/bin/sctbin.c"]
        CE3 --> CE4["sct/print/bin/console.c"]
        CE2 --> CE5["sct/print/asm/console.c"]
    end
```
Sources: `[readme.md:41-68]()`

---

## Toolchain Console Printing Subsystems
The toolchain includes dedicated console rendering modules that output structural and debugging information directly to standard output during compilation and analysis operations. These modules are compiled directly into `sct.exe`.

* **Assembly Console Printer (`sct/print/asm/console.c`)**: Handles formatting and printing of decompiled assembly structures, patterns, control flow blocks, and catalog-resolved symbols to the console interface [readme.md:61-68]().
* **Binary Console Printer (`sct/print/bin/console.c`)**: Handles outputting raw binary section dumps, header offsets, link tables, and token-level token streams during binary inspection [readme.md:61-68]().

### Diagram: Console Output Subsystem Architecture
The following class-level structural diagram maps out how the primary compilation dispatcher interfaces with the console printing modules.

```mermaid
classDiagram
    class sct_core {
        +main()
    }
    class asm_console_c {
        +sct/print/asm/console.c
        +write_asm_console()
    }
    class bin_console_c {
        +sct/print/bin/console.c
        +write_bin_console()
    }
    sct_core --> asm_console_c : "outputs .tsct assembly debug"
    sct_core --> bin_console_c : "outputs .sct binary debug"
```
Sources: `[readme.md:61-68]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/veranda_img.png](docs/img/veranda_img.png)
- [docs/sct/format.md](docs/sct/format.md)
- [docs/sct/veranda.sct](docs/sct/veranda.sct)
- [sct/game/gamefunc.c](sct/game/gamefunc.c)
- [sct/game/gamefunc.h](sct/game/gamefunc.h)
- [sct/game/gamevar.h](sct/game/gamevar.h)
- [sct/print/asm/file.c](sct/print/asm/file.c)
- [sct/structure/pattern.c](sct/structure/pattern.c)
- [sct/structure/pattern.h](sct/structure/pattern.h)
- [utils.c](utils.c)
- [utils.h](utils.h)

</details>



## Purpose and Scope
This page defines codebase-specific terms, structures, enums, and architectural concepts used throughout the `silver-reversing-sct` toolchain. It provides exact code pointers and descriptions to help developers navigate the C implementation of the decompiler, compiler, pattern matching engine, and game semantics layer.

Sources: `docs/sct/format.md:3-8`, `utils.h:1-74`

---

## 1. File Formats & Assembly Dialects
- **`.sct`**: The binary level scripting format used by Silver (1999). It consists of five major sections: a header, a code section containing compiled scripts, a script offset table, a data section storing objects and strings, and a link table.
- **`.tsct`**: The human-readable assembly dialect generated by the decompiler and consumed by the compiler. It supports sections like `._DATA`, execution blocks like `._on_load`, `._infinite_loop`, `._on_exit`, control flow statements, and function calls.

Sources: `docs/sct/format.md:28-40`

---

## 2. Core I/O & Memory Management Structures
- **`sct_f`**: File context wrapper struct used during reading, writing, decompilation, and compilation streams.
- **`sct_s`**: Script context struct representing an individual parsed script routine within an `.sct` binary or `.tsct` assembly file.
- **`node`**: Generic singly-linked list node struct used extensively for managing collections of code objects, expressions, and symbols across the codebase (`utils.h:41`).
- **`w_malloc` / `w_calloc`**: Wrapped memory allocation functions that check for allocation failure and terminate the program via `print_err_and_exit` if `NULL` is returned (`utils.c:3-19`).
- **`i_arr` / `s_arr`**: Local array wrapper structs used to hold fixed-size collections of integers (`i_arr`) or strings (`s_arr`) up to `MAX_LOCAL_ARR` during pattern initialization and symbol parsing (`utils.h:32-39`).

```mermaid
graph TD
  Title["Mapping Container Concepts to Code Entities"]
  RuntimeScript["Level Script Routine"] --> SCTS["sct_s struct"]
  FileContext["File Stream I/O"] --> SCTF["sct_f struct"]
  MemoryAlloc["Safe Allocator"] --> WMALLOC["w_malloc() & w_calloc()"]
  LinkedList["Linked List Node"] --> NODE["node struct"]
  Arrays["Local Arrays"] --> IARR["i_arr & s_arr structs"]
```
*Figure 1: Mapping Container Concepts to Code Entities*
Sources: `utils.h:28-44`, `utils.c:3-19`

---

## 3. Abstract Syntax Tree & Object Model
- **`code_obj`**: Represents an executable line or control structure in the AST (e.g., function call, if-statement, variable assignment), linking a `code_pattern` with child expressions and nested code blocks.
- **`data_obj`**: Represents structured entries inside the `.sct` data section, such as strings, numbers, arrays, or enemy generator descriptors.
- **`expression`**: Represents an algebraic or logical expression tree composed of multiple `expr_obj` instances evaluated within code statements.

```mermaid
graph TD
  Title["Mapping AST and Semantics to Code Entities"]
  ASTStatement["High-Level Statement"] --> CO["code_obj struct"]
  ASTExpression["Algebraic Expression"] --> EXPR["expression struct"]
  BinaryOpCode["Binary Opcode Pattern"] --> CP["code_pattern struct"]
  ExpressionPattern["Expression Matcher"] --> EP["expr_pattern struct"]
  DataObject["Data Section Entity"] --> DO["data_obj struct"]
  GameNativeFunction["Engine Function Registry"] --> GF["game_fun struct"]
  GlobalMemoryVar["Global Game Variable"] --> GV["game_var struct"]
```
*Figure 2: Mapping AST and Semantics to Code Entities*
Sources: `sct/structure/object.h:1-50`, `sct/structure/pattern.h:23-49`, `sct/game/gamefunc.h:50-58`, `sct/game/gamevar.h:6-14`

---

## 4. Pattern Matching Engine & Tokens
- **`code_pattern`**: Template structure (`code_pattern`) defining how a binary token sequence maps to a high-level assembly statement (`c_type`) and vice versa (`sct/structure/pattern.h:23-36`).
- **`expr_pattern`**: Template structure (`expr_pattern`) defining how binary expression tokens map to expression AST nodes (`expr_type`) (`sct/structure/pattern.h:38-49`).
- **`VAR` / `S_VAR`**: Constants (`-9` and `"-9"`) used as wildcard placeholders inside `code_pattern` and `expr_pattern` definitions to indicate variable positions (`sct/structure/pattern.h:7-8`).
- **`MODE_BIN` / `MODE_ASM`**: Modes used by pattern matching routines to differentiate between binary token indexing and assembly token indexing (`sct/structure/pattern.h:13`).
- **`c_type`**: Enum classifying code statement types (e.g., `EXPRESSION`, `IF_STATEMENT`, `SWITCH`, `FUNCTION_CALL`, `CP_VAR_PTR`) (`sct/structure/pattern.h:16-18`).
- **`expr_type`**: Enum classifying expression node types (e.g., `OPERATOR`, `INTEGER`, `VAR_PTR`, `FUNCTION`, `GAME_VAR`) (`sct/structure/pattern.h:19-20`).

Sources: `sct/structure/pattern.h:7-49`, `utils.c:72-116`

---

## 5. Binary Layout Sections
- **Link table**: The fifth section of an `.sct` file containing `DATA_CODE` and `DATA_DS` references that resolve absolute addresses and data object boundaries during parsing.
- **Script table**: The third section of an `.sct` file containing absolute byte offsets for each script routine, enabling direct jumps into the code section.

Sources: `docs/sct/format.md:28-40`

---

## 6. Game Semantics & Registry
- **`game_var`**: Structure (`game_var`) representing global game memory variables, tracking triple-offset addresses, lengths, names, and descriptions (`sct/game/gamevar.h:6-14`).
- **`game_fun`**: Structure (`game_fun`) representing engine-level native functions, recording parameter counts, default names, descriptions, forced types, and catalog references (`sct/game/gamefunc.h:50-58`).
- **`forced_type`**: Structure (`forced_type`) specifying data types forced upon particular variable indices in game functions or data objects (`sct/game/gamefunc.h:44-48`).
- **`catalog_ref`**: Structure (`catalog_ref`) linking data object variables to external asset catalogs (items, enemies, characters, levels, sound, 3D FX) with specific prefixes and postfixes (`sct/game/gamefunc.h:11-16`).
- **`var_hint_name`**: Structure (`var_hint_name`) tracking usage counters and semantic names for hint variables during decompilation (`sct/game/gamefunc.h:39-42`).
- **`enemy_gen_script`**: Structure (`enemy_gen_script`) parsed from data objects representing enemy generator configurations, including spawn doors, position variables, waves, enemy lists, item drops, and delays (`sct/game/gamefunc.h:18-37`).

Sources: `sct/game/gamefunc.h:11-58`, `sct/game/gamevar.h:6-14`

---

## 7. Game Environment Concepts
- **Handle ID**: Numeric identifier used by the game engine to reference active runtime entities, characters, or objects in the room.
- **Sound set**: Grouping of audio resources and indices triggered by script routines or event triggers.
- **Zone / room**: Logical partitioning of the game world (e.g., `atro`, `gno`, `swamp`, `boneyard`, `icecave`, `palace`) mapping to specific level `.sct` files and room scripts.

Sources: `docs/sct/format.md:41-44`, `sct/game/gamefunc.h:1-58`

---
Sources: `docs/sct/format.md:3-44`, `utils.h:28-44`, `utils.c:3-19`, `sct/structure/pattern.h:7-49`, `sct/game/gamefunc.h:11-58`, `sct/game/gamevar.h:6-14`