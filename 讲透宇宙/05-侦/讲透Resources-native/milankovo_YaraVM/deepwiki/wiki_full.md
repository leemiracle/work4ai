# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/image.png](img/image.png)
- [img/loader.png](img/loader.png)
- [img/regex.png](img/regex.png)

</details>



[Yara](https://github.com/VirusTotal/yara) is a tool for matching patterns in files, commonly used for malware analysis. Yara rules can be compiled into a binary format that can later be loaded and executed. This repository contains a processor module and a loader for IDA Pro, enabling you to load and analyze compiled Yara rules [README.md:2-2]().

The **YaraVM** suite transforms IDA Pro into a specialized reverse engineering environment for these compiled binaries. By providing a custom loader, a processor module for the YARA virtual machine bytecode, and a comprehensive type library, it allows analysts to treat `.yar.bin` files like standard executables—complete with function boundaries, cross-references, and structured data views.

### System Components

The suite consists of three primary components that integrate into the IDA Pro ecosystem:

1.  **Loader (`yara_loader.py`)**: Responsible for identifying the YARA file format, mapping various "arenas" (memory regions) into IDA segments, and performing relocations so that internal pointers function correctly within the database.
2.  **Processor Module (`yara_proc.py`)**: Implements the YARA VM instruction set. It handles disassembly for both standard rule logic and the specialized regex bytecode engine, enabling graph views and execution flow analysis.
3.  **Type Information Library (`libyara.til`)**: Provides C-style structure definitions for internal YARA objects (like `YR_RULE`, `YR_STRING`, and `YR_ARENA_FILE_HEADER`). These are automatically applied by the loader to make the data segments human-readable.

### Integration Workflow

The following diagram illustrates how a raw compiled YARA binary is processed by the YaraVM components to produce an analyzed IDA Database (IDB).

**Diagram: YaraVM Analysis Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        BIN["test.yar.bin (Compiled Rules)"]
    end

    subgraph "IDA Pro + YaraVM Plugin"
        LDR["yara_loader.py (Loader)"]
        PROC["yara_proc.py (Processor)"]
        TIL["libyara.til (Type Library)"]
    end

    subgraph "Code Entity Space (IDB)"
        HDR["YR_ARENA_FILE_HEADER"]
        CODE["YR_CODE_SECTION (Disassembly)"]
        RE["YR_RE_CODE_SECTION (Regex Bytecode)"]
        RULES["YR_RULES_TABLE (Data Structures)"]
    end

    BIN -->|"accept_file() / load_file()"| LDR
    LDR -->|"apply_type()"| TIL
    TIL -->|"Enrich Structures"| RULES
    LDR -->|"Map Segments"| CODE
    LDR -->|"Map Segments"| RE
    CODE -->|"ev_ana_insn / ev_emu_insn"| PROC
    RE -->|"class_to_str()"| PROC
    PROC -->|"Generate Xrefs"| CODE
```
Sources: [README.md:9-11](), [README.md:27-31]()

### Component Interaction

The strength of YaraVM lies in the tight coupling between the loader and the processor. The loader uses the `libyara.til` to define the layout of the rules in memory, while the processor uses those same addresses to resolve operands in the bytecode.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Loader** | Format Ingestion | `accept_file`, `load_file`, `relocate` |
| **Processor** | Instruction Analysis | `yara_processor_t`, `ev_ana_insn`, `OPCODES` |
| **Type Library** | Data Structuring | `YR_RULES`, `YR_RULE`, `YR_ARENA_REF` |

**Diagram: Entity Mapping (Natural Language to Code)**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["File Loading"]
        B["Bytecode Analysis"]
        C["Memory Layout"]
    end

    subgraph "Code Entity Space"
        A1["yara_loader.py"]
        B1["yara_proc.py"]
        C1["libyara.til"]
        
        A2["load_file()"]
        B2["ev_ana_insn()"]
        C2["YR_ARENA_FILE_BUFFER"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    C1 --- C2
```
Sources: [README.md:9-11](), [README.md:27-27]()

### Navigation

This wiki is organized into detailed sections covering the setup and the internal mechanics of each component:

*   **[Getting Started & Installation](#1.1)**: Instructions on how to install the plugin by placing `yara_loader.py`, `yara_proc.py`, and `libyara.til` into the appropriate IDA Pro directories [README.md:5-24]().
*   **[System Architecture Overview](#1.2)**: A deep dive into the data pipeline, explaining how the YARA "Arena" system is translated into the IDA linear address space and how the processor emulates the YARA VM state.

For specific details on the bytecode instruction set or the regex engine, see the **IDA Pro Processor Module** section. For details on the underlying C structures, see the **Type Information Library** section.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive guide for installing and configuring YaraVM within an IDA Pro environment. YaraVM consists of three primary components that must be correctly placed within the IDA directory structure to enable the analysis of compiled YARA rules (`.yar.bin` files).

## Purpose and Scope

The goal of the installation process is to register a new file loader and a custom processor module within IDA Pro. These components work in tandem to parse the YARA arena-based binary format, map its segments into the IDA database (IDB), and provide full disassembly of both YARA logic bytecode and regex engine bytecode.

## Prerequisites

Before installation, ensure you have:
1.  **IDA Pro**: A working installation of IDA Pro (the plugin is written in Python using the `idapython` API).
2.  **YaraVM Source**: Access to the `yara_loader.py`, `yara_proc.py`, and `libyara.til` files.
3.  **Compiled YARA Binary**: A sample file, such as `test.yar.bin`, for verification [README.md:27-27]().

## Installation Steps

The installation involves placing three specific files into their respective subdirectories within the IDA installation folder or the user's IDA profile directory.

### Component Mapping

| File | IDA Directory | Role |
| :--- | :--- | :--- |
| `yara_loader.py` | `loaders/` | Identifies YARA binaries and maps arenas to segments. |
| `yara_proc.py` | `procs/` | Provides the `yara_processor_t` class for disassembly. |
| `libyara.til` | `til/` | Contains C-structure definitions for YARA internals. |

**Sources:** [README.md:9-11]()

### Method 1: Manual Copying
Copy the files directly into your IDA installation directory:
1.  Move `src/yara_loader.py` to `<IDA_INSTALL_DIR>/loaders/` [README.md:9-9]().
2.  Move `src/yara_proc.py` to `<IDA_INSTALL_DIR>/procs/` [README.md:10-10]().
3.  Move `src/libyara.til` to `<IDA_INSTALL_DIR>/til/` [README.md:11-11]().

### Method 2: Symbolic Linking (Recommended for Linux/macOS)
For developers, using symbolic links allows the plugin to update automatically when the source repository is updated. Use the following commands to link to your local IDA profile:

```zsh
mkdir -p ~/.idapro/loaders
mkdir -p ~/.idapro/procs
mkdir -p ~/.idapro/til

ln -s $PWD/src/yara_loader.py ~/.idapro/loaders/yara_loader.py
ln -s $PWD/src/yara_proc.py ~/.idapro/procs/yara_proc.py
ln -s $PWD/src/libyara.til ~/.idapro/til/libyara.til
```
**Sources:** [README.md:17-24]()

## Data Flow: From File to Disassembly

The following diagram illustrates how the installed components interact when a user opens a compiled YARA rule file.

### System Interaction Diagram
"System Components and Data Flow"
```mermaid
graph TD
    subgraph "Filesystem"
        Binary["test.yar.bin"]
    end

    subgraph "IDA Pro Environment"
        Loader["yara_loader.py"]
        Processor["yara_proc.py"]
        TIL["libyara.til"]
    end

    subgraph "IDA Database (IDB)"
        Segments["IDA Segments"]
        Disasm["Disassembly View"]
    end

    Binary -->|"1. Identify (accept_file)"| Loader
    Loader -->|"2. Map Arenas (load_file)"| Segments
    TIL -->|"3. Apply Structs"| Segments
    Segments -->|"4. Analyze Opcodes"| Processor
    Processor -->|"5. Render Mnemonics"| Disasm
```
**Sources:** [README.md:9-12]()

## Loading a Compiled YARA Binary

Once the files are installed, follow these steps to begin analysis:

1.  **Launch IDA Pro** and select **File > Open**.
2.  **Select a compiled YARA file**: Choose a file with the `.yar.bin` extension or a raw binary compiled via `yarac`.
3.  **Loader Selection**: IDA should automatically detect the file type via the `accept_file` function in `yara_loader.py`. Select "Compiled YARA rules" from the loader list [README.md:12-12]().
4.  **Processor Selection**: Ensure the processor is set to "YARA Processor". This activates the `yara_processor_t` class defined in `yara_proc.py`.
5.  **Initial Analysis**:
    *   The loader will map segments such as `YR_CODE_SECTION` and `YR_RE_CODE_SECTION`.
    *   The processor will begin disassembling the bytecode at the entry points defined in the rules table.

### Code-to-System Entity Mapping

This diagram bridges the high-level installation components to the specific classes and functions responsible for the initialization sequence.

"Component to Code Entity Mapping"
```mermaid
graph LR
    subgraph "yara_loader.py"
        AL["accept_file()"]
        LF["load_file()"]
        RL["relocate()"]
    end

    subgraph "yara_proc.py"
        YP["class yara_processor_t"]
        EA["ev_ana_insn"]
        EM["ev_emu_insn"]
    end

    subgraph "libyara.til"
        TS["YR_RULES Struct"]
        TC["YR_CODE_SECTION"]
    end

    AL -->|"Detects Magic"| LF
    LF -->|"Calls"| RL
    LF -->|"Triggers"| YP
    YP -->|"Uses"| EA
    EA -->|"References"| TC
    LF -->|"Loads Types"| TS
```
**Sources:** [README.md:9-11]()

## Troubleshooting

*   **Loader Not Appearing**: Ensure `yara_loader.py` is in the `loaders` directory and not `procs`. Check the IDA console for Python syntax errors during startup.
*   **Missing Types**: If structures like `YR_RULE` are not visible in the "Structures" window, verify that `libyara.til` was placed in the `til` folder and that the loader successfully called the type application logic.
*   **No Disassembly**: If the code sections appear as raw bytes, ensure the processor is set to "YARA" in the "Processor Options" or during the initial load.

**Sources:** [README.md:1-31]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/libyara.til](src/libyara.til)
- [src/yara_loader.py](src/yara_loader.py)
- [src/yara_proc.py](src/yara_proc.py)

</details>



The YaraVM system is designed as a three-layer pipeline that transforms a compiled YARA binary into a fully annotated and interactive IDA Pro database. This architecture allows security researchers to reverse-engineer YARA rules, inspect bytecode logic, and analyze the Aho-Corasick matching engine.

The pipeline consists of three primary components:
1.  **Ingestion (Loader):** Maps the physical file format into logical IDA segments.
2.  **Analysis (Processor):** Disassembles YARA-specific bytecode and emulates control flow.
3.  **Type Information (TIL):** Applies C-style structural definitions to the raw data.

### The Three-Layer Pipeline

The following diagram illustrates the flow of data from a raw `.yar.bin` file through the system components to produce the final analyzed output in IDA Pro.

**Data Flow Architecture**
```mermaid
graph TD
    subgraph "Layer 1: Ingestion"
        A["Compiled YARA (.yar.bin)"] --> B["yara_loader.py"]
        B --> B1["accept_file() Check Magic 'YARA'"]
        B1 --> B2["load_file() Arena Mapping"]
    end

    subgraph "Layer 2: Type Information"
        C["libyara.til"] --> D["apply_type_in_segment()"]
        B2 --> D
        D --> E["Annotated IDA Segments"]
    end

    subgraph "Layer 3: Analysis"
        E --> F["yara_proc.py"]
        F --> G["ev_ana_insn (Disassembly)"]
        F --> H["ev_emu_insn (Xrefs/Flow)"]
        G --> I["Interactive Disassembly View"]
        H --> I
    end

    style A stroke-width:2px
    style I stroke-width:4px
```
**Sources:**
*   [src/yara_loader.py:57-61]() (Magic check)
*   [src/yara_loader.py:151-216]() (Arena mapping logic)
*   [src/yara_proc.py:613-640]() (Processor callbacks)

---

### Layer 1: Ingestion (The Loader)

The `yara_loader.py` module is responsible for parsing the `YR_ARENA_FILE_HEADER` and mapping various "Arenas" (data sections) into IDA segments. Compiled YARA rules are not flat binaries; they are collections of memory pools containing rule metadata, string tables, and bytecode.

Key functions include:
*   `accept_file()`: Validates the "YARA" magic header [src/yara_loader.py:57-61]().
*   `load_file()`: Iterates through the arena descriptors, creating IDA segments for each [src/yara_loader.py:151-216]().
*   `relocate()`: Resolves internal pointers within the arenas to valid IDA Effective Addresses (EAs) [src/yara_loader.py:105-114]().

**Sources:**
*   [src/yara_loader.py:29-41]() (ARENAS Enum)
*   [src/yara_loader.py:93-97]() (REL_to_ea conversion)

---

### Layer 2: Type Information (The TIL)

Once segments are created, the loader uses `libyara.til` to apply structured types. This converts raw hex bytes into readable C structures like `YR_RULE` or `YR_STRING`.

| Segment Name | Type Applied | Description |
| :--- | :--- | :--- |
| `YR_RULES_TABLE` | `YR_RULE` | Array of rule definitions and flags. |
| `YR_STRINGS_TABLE` | `YR_STRING` | Definitions for ASCII/Hex/Regex strings. |
| `YR_NAMESPACES_TABLE` | `YR_NAMESPACE` | Rule namespace metadata. |
| `YR_SUMMARY_SECTION` | `YR_SUMMARY` | Compilation summary statistics. |

**Sources:**
*   [src/yara_loader.py:44-54]() (Type mapping dictionary)
*   [src/yara_loader.py:217-219]() (TIL loading)
*   [src/libyara.til:1-5]() (Type definitions)

---

### Layer 3: Analysis (The Processor Module)

The `yara_proc.py` module implements the `yara_processor_t` class, which teaches IDA how to interpret the YARA Virtual Machine bytecode found in `YR_CODE_SECTION` and `YR_RE_CODE_SECTION`.

**Code-to-System Mapping**
```mermaid
graph LR
    subgraph "IDA SDK Interface"
        PROC["yara_processor_t"]
        ANA["ev_ana_insn"]
        EMU["ev_emu_insn"]
        OUT["ev_out_insn"]
    end

    subgraph "YaraVM Implementation"
        TABLE["OPCODES Table"]
        DECODE["Instruction Decoding"]
        FLOW["Control Flow Analysis"]
    end

    PROC --> ANA
    PROC --> EMU
    PROC --> OUT

    ANA --> TABLE
    ANA --> DECODE
    EMU --> FLOW
    
    DECODE -- "Cites" --> [src/yara_proc.py:63-220]
    FLOW -- "Cites" --> [src/yara_proc.py:440-480]
```

#### Key Components of the Processor:
1.  **Instruction Decoding:** Uses the `OPCODES` table to map byte values to mnemonics and operand types (e.g., `OP1_REL_32`, `OP1_RULE_IDX_64`) [src/yara_proc.py:63-220]().
2.  **Control Flow:** The `ev_emu_insn` callback identifies jump targets (e.g., `OP_JZ`, `OP_JTRUE`) and creates cross-references (`fl_JN`, `fl_F`), allowing IDA to generate functional flow graphs [src/yara_proc.py:440-480]().
3.  **Regex Sub-system:** A specialized handler for `YR_RE_CODE_SECTION` that decodes regex-specific opcodes like `RE_OPCODE_CLASS` and its associated bitfields [src/yara_proc.py:191-220]().

**Sources:**
*   [src/yara_proc.py:27-61]() (Instruction flags)
*   [src/yara_proc.py:613-640]() (Main class definition)
*   [src/yara_proc.py:490-530]() (Output rendering)

---

### System Integration Summary

The integration relies on the `arenas` dictionary to bridge the gap between YARA's internal relative offsets and IDA's linear address space.

**Entity Association Diagram**
```mermaid
classDiagram
    class yara_loader {
        +accept_file()
        +load_file()
        +relocate()
    }
    class yara_processor_t {
        +ev_ana_insn()
        +ev_emu_insn()
        +OPCODES
    }
    class libyara_til {
        +YR_RULE
        +YR_STRING
        +YR_CODE_SECTION
    }

    yara_loader ..> libyara_til : "Applies types to segments"
    yara_loader --> yara_processor_t : "Sets processor type"
    yara_processor_t --> libyara_til : "References structure offsets"
```

**Sources:**
*   [src/yara_loader.py:8-9]() (Arena EA tracking)
*   [src/yara_loader.py:152]() (Processor binding)
*   [README.md:9-11]() (Installation structure)

---

# Page: IDA Pro Loader (yara_loader.py)

# IDA Pro Loader (yara_loader.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yara_loader.py](src/yara_loader.py)

</details>



The `yara_loader.py` file implements the ingestion layer of the YaraVM plugin suite. Its primary responsibility is to identify compiled YARA binaries, parse the YARA arena structure, and map these components into a structured IDA Pro database (IDB). By translating the flat binary into named segments and applying type information, it prepares the environment for the [IDA Pro Processor Module (yara_proc.py)](#3).

## Functional Overview

The loader follows a standard IDA Pro loader lifecycle, beginning with file identification and proceeding to memory mapping and metadata application.

1.  **Identification**: The `accept_file()` function checks for the `YARA` magic header [src/yara_loader.py:57-61]().
2.  **Arena Mapping**: The `load_file()` function parses the `YR_ARENA_FILE_HEADER` to identify the count and location of memory "arenas" [src/yara_loader.py:151-172]().
3.  **Segment Creation**: Each arena is converted into a dedicated IDA segment with appropriate permissions (e.g., `YR_CODE_SECTION` as `CODE`, others as `DATA`) [src/yara_loader.py:191-209]().
4.  **Type Application**: The loader uses the `libyara.til` type library to apply C structures to the newly created segments, making the data human-readable [src/yara_loader.py:217-234]().

### Loader Component Interaction

The following diagram illustrates how the loader's internal functions interact to transform a raw file into a structured database.

**Loader Execution Flow**
```mermaid
graph TD
    subgraph "File Identification"
        A["accept_file()"] --> B{"Magic == 'YARA'?"}
        B -- "Yes" --> C["Return 'yaravm' processor"]
    end

    subgraph "Loading Logic (load_file)"
        D["load_file()"] --> E["Parse Header & Arena Count"]
        E --> F["addSegment() for each Arena"]
        F --> G["file2base() Mapping"]
        G --> H["relocate() loop"]
        H --> I["apply_type_in_segment()"]
    end

    C --> D
```
Sources: [src/yara_loader.py:57-61](), [src/yara_loader.py:151-234]()

## Core Data Structures and Mapping

The loader uses the `ARENAS` enumeration to manage the various sections of a compiled YARA file. These arenas contain everything from the Aho-Corasick transition tables to the actual VM bytecode.

| Arena Constant | Segment Name | Purpose |
| :--- | :--- | :--- |
| `ARENAS.YR_RULES_TABLE` | `YR_RULES_TABLE` | Array of `YR_RULE` structures defining rule metadata. |
| `ARENAS.YR_CODE_SECTION` | `YR_CODE_SECTION` | The primary YARA VM bytecode for rule evaluation. |
| `ARENAS.YR_RE_CODE_SECTION` | `YR_RE_CODE_SECTION` | Specialized bytecode for the YARA RegEx engine. |
| `ARENAS.YR_STRINGS_TABLE` | `YR_STRINGS_TABLE` | Table of `YR_STRING` structures used in pattern matching. |

**Code-to-Entity Mapping: Arena Management**
```mermaid
graph LR
    subgraph "src/yara_loader.py"
        MAP["arena_data_type_mapping"] -- "Maps ID to" --> TYPE["Type String"]
        ARENA_ENUM["ARENAS (IntEnum)"] -- "Defines" --> ID["Arena ID"]
        ARENAS_DICT["arenas {}"] -- "Stores" --> EA["Effective Address (EA)"]
    end

    subgraph "IDA Database (IDB)"
        SEG["idaapi.segment_t"] -- "Represents" --> ID
        ID --> MAP
    end
```
Sources: [src/yara_loader.py:29-54](), [src/yara_loader.py:7-9]()

## Sub-System Summaries

### File Format & Segment Mapping
The YARA format is "arena-based," meaning it consists of multiple contiguous buffers described by a header. The loader parses the `YR_ARENA_FILE_BUFFER` descriptors to determine the size and offset of each section. If an arena is empty in the file, the loader allocates a default scratch space (10,485 bytes) to maintain compatibility with YARA's internal logic.

For details, see [File Format & Segment Mapping](#2.1).

### Relocation System & Type Application
Compiled YARA rules use a relative relocation system. The loader must iterate through the `Relocations` segment and use the `relocate()` function to convert these into absolute 64-bit pointers that IDA can understand. Once addresses are resolved, the loader applies C-style structures (like `YR_NAMESPACE` or `YR_AC_TRANSITION`) from the `libyara` TIL to the memory segments.

For details, see [Relocation System & Type Application](#2.2).

Sources: [src/yara_loader.py:105-115](), [src/yara_loader.py:144-148](), [src/yara_loader.py:201-203]()

---

# Page: File Format & Segment Mapping

# File Format & Segment Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)
- [src/yara_loader.py](src/yara_loader.py)

</details>



This page provides a detailed technical breakdown of the compiled YARA binary format and how the `yara_loader.py` module parses this format to create a structured IDA Pro database. It covers the magic headers, arena descriptors, and the mapping logic that transforms raw file offsets into named IDA segments.

## YARA Compiled File Structure

A compiled YARA rule file is a serialized representation of the YARA compiler's internal state. It consists of a fixed header followed by a series of "arenas"—memory regions that contain specific types of data (rules, strings, bytecode, etc.).

### Magic Header & Arena Count
The file begins with a 4-byte magic signature `YARA` `[src/yara_loader.py:58-59]()`. Immediately following the magic is a single byte (at offset 5) indicating the number of arenas contained within the file `[src/yara_loader.py:157-159]()`.

### Arena Descriptors (`YR_ARENA_FILE_BUFFER`)
The header contains an array of descriptors that define the location and size of each arena. In the codebase, this is treated as an array of `YR_ARENA_FILE_BUFFER` structures.

| Field | Type | Description |
| :--- | :--- | :--- |
| `offset` | `__int64` | The absolute file offset where the arena data begins. |
| `size` | `int` | The size of the arena data in bytes. |

Sources: `[src/yara_loader.py:162-167]()`, `[src/yara_loader.py:178-182]()`

## Arena Definitions

YARA categorizes data into specific arena IDs. These IDs are critical for both the loader (to create segments) and the processor (to resolve references).

| ID | Name | Description |
| :--- | :--- | :--- |
| 0 | `YR_NAMESPACES_TABLE` | Table of namespaces used in the rules. |
| 1 | `YR_RULES_TABLE` | The primary table containing `YR_RULE` structures. |
| 2 | `YR_METAS_TABLE` | Metadata associated with rules. |
| 3 | `YR_STRINGS_TABLE` | Table of `YR_STRING` structures (patterns to match). |
| 4 | `YR_EXTERNAL_VARIABLES_TABLE` | Definitions for external variables. |
| 5 | `YR_SZ_POOL` | String pool containing the actual raw string data/names. |
| 6 | `YR_CODE_SECTION` | The YARA VM bytecode for rule conditions. |
| 7 | `YR_RE_CODE_SECTION` | The bytecode for the regular expression engine. |
| 8 | `YR_AC_TRANSITION_TABLE` | Aho-Corasick automaton transition table. |
| 9 | `YR_AC_STATE_MATCHES_TABLE` | Maps AC states to indices in the match pool. |
| 10 | `YR_AC_STATE_MATCHES_POOL` | Contains `YR_AC_MATCH` structures. |
| 11 | `YR_SUMMARY_SECTION` | Summary information about the compiled rules. |

Sources: `[src/yara_loader.py:29-42]()`, `[src/yara_loader.py:44-54]()`

## Loader Mapping Logic

The `load_file()` function in `yara_loader.py` is responsible for transforming the raw binary into an IDA database. It follows a specific sequence to map file regions to segments.

### Segment Creation Workflow
1. **Header Mapping**: The loader first maps the `Header` segment (containing the magic and arena descriptors) starting at address `0` `[src/yara_loader.py:171-174]()`.
2. **Arena Iteration**: It iterates through the `arenas_count` extracted from the header.
3. **Address Assignment**:
    - If an arena has a `size > 0`, it is mapped to the effective address (EA) corresponding to its file `offset` `[src/yara_loader.py:196-197]()`.
    - If an arena is empty (`size == 0`), it is assigned a virtual address starting from `0x1000000` to prevent collisions and allow for future expansion `[src/yara_loader.py:199-203]()`.
4. **Segment Classification**: Segments are assigned classes. `YR_CODE_SECTION` and `YR_RE_CODE_SECTION` are marked as `CODE`, while others default to `DATA` `[src/yara_loader.py:192-194]()`.

### Mapping Architecture Diagram

**File Layout to IDA Segment Mapping**
This diagram illustrates how the `load_file` function parses the `YR_ARENA_FILE_HEADER` to generate IDA segments.

```mermaid
graph TD
    subgraph "test.yar.bin (File Space)"
        MAGIC["'YARA' Magic"]
        COUNT["Arena Count (Byte 5)"]
        DESC["YR_ARENA_FILE_BUFFER Array"]
        DATA_BLOBS["Raw Arena Data"]
        RELOC_DATA["Relocation Table (End of File)"]
    end

    subgraph "yara_loader.py (Logic Space)"
        L_ACC["accept_file()"]
        L_LOAD["load_file()"]
        L_SEG["addSegment()"]
    end

    subgraph "IDA Pro (Entity Space)"
        S_HDR["'Header' Segment"]
        S_RULES["'YR_RULES_TABLE' Segment"]
        S_CODE["'YR_CODE_SECTION' Segment (CODE)"]
        S_RE["'YR_RE_CODE_SECTION' Segment (CODE)"]
        S_RELOC["'Relocations' Segment"]
    end

    MAGIC --> L_ACC
    COUNT --> L_LOAD
    DESC --> L_LOAD
    L_LOAD --> L_SEG
    L_SEG --> S_HDR
    L_SEG --> S_RULES
    L_SEG --> S_CODE
    L_SEG --> S_RE
    RELOC_DATA --> S_RELOC
```
Sources: `[src/yara_loader.py:57-61]()`, `[src/yara_loader.py:151-216]()`

## Type Mapping & Application

Once segments are created, the loader uses the `arena_data_type_mapping` dictionary to apply C-style structures from the `libyara` Type Information Library (TIL).

### Type Mapping Table

| Arena Name | C Structure (from libyara.til) |
| :--- | :--- |
| `YR_NAMESPACES_TABLE` | `YR_NAMESPACE` |
| `YR_RULES_TABLE` | `YR_RULE` |
| `YR_METAS_TABLE` | `YR_META` |
| `YR_STRINGS_TABLE` | `YR_STRING` |
| `YR_EXTERNAL_VARIABLES_TABLE` | `YR_EXTERNAL_VARIABLE` |
| `YR_AC_TRANSITION_TABLE` | `YR_AC_TRANSITION` |
| `YR_AC_STATE_MATCHES_POOL` | `YR_AC_MATCH` |
| `YR_SUMMARY_SECTION` | `YR_SUMMARY` |

Sources: `[src/yara_loader.py:44-54]()`

### Code Entity Association Diagram

This diagram shows the relationship between the `ARENAS` enumeration, the segment creation functions, and the resulting IDA structures.

```mermaid
graph LR
    subgraph "Code Definitions"
        ENUM_ARENAS["ARENAS (IntEnum)"]
        MAP_TYPES["arena_data_type_mapping (dict)"]
    end

    subgraph "Loader Functions"
        FN_LOAD["load_file()"]
        FN_ADD_SEG["addSegment()"]
        FN_APPLY["apply_type_in_segment()"]
    end

    subgraph "IDA Database"
        IDA_SEG["idaapi.segment_t"]
        IDA_TINFO["idaapi.tinfo_t"]
    end

    ENUM_ARENAS --> FN_LOAD
    FN_LOAD --> FN_ADD_SEG
    FN_ADD_SEG --> IDA_SEG
    MAP_TYPES --> FN_APPLY
    FN_APPLY --> IDA_TINFO
    IDA_TINFO -.->|"Applied To"| IDA_SEG
```
Sources: `[src/yara_loader.py:29-54]()`, `[src/yara_loader.py:64-90]()`, `[src/yara_loader.py:144-148]()`

### Technical Implementation Details
- **Bitnes**: The loader explicitly sets the application bitness to 64-bit using `idaapi.inf_set_app_bitness(64)` `[src/yara_loader.py:153-153]()`.
- **Segment Alignment**: All created segments use `idaapi.saRelPara` (paragraph alignment) and are marked as public (`idaapi.scPub`) `[src/yara_loader.py:88-89]()`.
- **Relocation Segment**: The loader identifies the end of the arena data and maps the remainder of the file into a `Relocations` segment `[src/yara_loader.py:212-215]()`. This segment is vital for the secondary pass that resolves internal pointers.

Sources: `[src/yara_loader.py:151-216]()`

---

# Page: Relocation System & Type Application

# Relocation System & Type Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libyara.til](src/libyara.til)
- [src/yara_loader.py](src/yara_loader.py)

</details>



The YaraVM loader ensures that the flat, arena-based structure of a compiled YARA binary is correctly interpreted by IDA Pro. This process involves two critical phases: transforming internal arena references into absolute Effective Addresses (EAs) and applying C-style type definitions from the `libyara.til` library to the resulting memory segments.

## Relocation System

Compiled YARA rules use an internal referencing system based on "arenas." A reference consists of an arena index and an offset within that arena. The `yara_loader.py` script resolves these into a linear memory space so that IDA's cross-references and analysis engines can function normally.

### Internal Resolution Logic

The core of the relocation system lies in the `relocate()` and `REL_to_ea()` functions. When the loader processes the `Relocations` segment, it iterates through `YR_ARENA_REF` structures to patch pointers throughout the database.

*   **`REL_to_ea(idx, offset)`**: This function maps a YARA arena index (defined in the `ARENAS` enum) to the base EA of the corresponding IDA segment, then adds the offset to return a final absolute address [src/yara_loader.py:93-96]().
*   **`read_relocation(offset)`**: Extracts the 8-byte relocation tuple (4-byte arena ID and 4-byte offset) from a specific address [src/yara_loader.py:99-102]().
*   **`relocate(ea)`**: Performs a "double-hop" resolution. It reads the relocation data at a given address, calculates the target EA via `REL_to_ea`, and then updates the original location with a 64-bit absolute pointer [src/yara_loader.py:105-114]().

### Relocation Data Flow

The following diagram illustrates how the loader transforms a relative YARA reference into a standard IDA 64-bit pointer.

**YARA Reference to IDA EA Translation**
```mermaid
graph TD
    subgraph "Compiled Binary Space"
        REF["YR_ARENA_REF (at Relocations Segment)"]
        VAL["Arena ID: 1 (YR_RULES_TABLE)<br/>Offset: 0x40"]
    end

    subgraph "Code Entity Space (yara_loader.py)"
        F1["read_relocation()"]
        F2["REL_to_ea()"]
        DICT["arenas dict {1: 0x1000400}"]
        F3["idaapi.put_qword()"]
    end

    subgraph "IDA Database (IDB)"
        SEG["YR_RULES_TABLE Segment<br/>Base: 0x1000400"]
        TARGET["Final EA: 0x1000440"]
    end

    REF --> F1
    F1 --> VAL
    VAL --> F2
    F2 --> DICT
    DICT --> TARGET
    TARGET --> F3
```
Sources: [src/yara_loader.py:8-9](), [src/yara_loader.py:93-114]()

---

## Type Application

Once segments are created and relocations are patched, the loader applies high-level C structures to the raw bytes. This transforms the hex view into a structured representation of `YR_RULE`, `YR_STRING`, and other internal YARA entities.

### Type Mapping Dictionary

The loader maintains a mapping between arena indices and their corresponding type names as defined in `libyara.til`.

| Arena Index | Constant | Type String |
| :--- | :--- | :--- |
| 0 | `YR_NAMESPACES_TABLE` | `YR_NAMESPACE` |
| 1 | `YR_RULES_TABLE` | `YR_RULE` |
| 2 | `YR_METAS_TABLE` | `YR_META` |
| 3 | `YR_STRINGS_TABLE` | `YR_STRING` |
| 4 | `YR_EXTERNAL_VARIABLES_TABLE` | `YR_EXTERNAL_VARIABLE` |
| 8 | `YR_AC_TRANSITION_TABLE` | `YR_AC_TRANSITION` |
| 10 | `YR_AC_STATE_MATCHES_POOL` | `YR_AC_MATCH` |
| 11 | `YR_SUMMARY_SECTION` | `YR_SUMMARY` |

Sources: [src/yara_loader.py:29-54]()

### Implementation Details

The application of types is handled by `apply_type()` and `apply_type_in_segment()`.

1.  **`apply_type(ea1, ea2, type_str)`**:
    *   Retrieves the `tinfo_t` object from the IDB's type library using `get_named_type` [src/yara_loader.py:117-120]().
    *   Calculates the number of elements that can fit in the segment by dividing the segment size by the type size [src/yara_loader.py:121-129]().
    *   If the type is small (<= 4 bytes) or the segment is large, it creates an IDA array [src/yara_loader.py:131-136]().
    *   Otherwise, it iterates through the segment, applying the type to each individual element via `idaapi.apply_tinfo` [src/yara_loader.py:138-140]().

2.  **`apply_type_in_segment(name, type_str)`**: A helper that locates a segment by its string name and passes its boundaries to `apply_type()` [src/yara_loader.py:144-148]().

**Type Application Logic Flow**
```mermaid
graph LR
    subgraph "Input"
        SEG_NAME["Segment Name: 'YR_RULES_TABLE'"]
        T_STR["Type: 'YR_RULE'"]
    end

    subgraph "Logic: apply_type_in_segment()"
        G_SEG["idaapi.get_segm_by_name()"]
        A_TYP["apply_type()"]
    end

    subgraph "Logic: apply_type()"
        TIL["libyara.til"]
        TINFO["idaapi.tinfo_t"]
        SIZE["Calculate Array Count"]
        APP["idaapi.apply_tinfo()"]
    end

    SEG_NAME --> G_SEG
    T_STR --> TIL
    TIL --> TINFO
    G_SEG --> A_TYP
    TINFO --> A_TYP
    A_TYP --> SIZE
    SIZE --> APP
```
Sources: [src/yara_loader.py:116-148](), [src/libyara.til:1-10]()

## Integration with `load_file`

The relocation and type application systems are orchestrated within the main `load_file()` entry point. After segments are mapped and the `libyara` TIL is loaded via `idc.add_default_til("libyara")`, the loader loops through the `arena_data_type_mapping` to finalize the database structure [src/yara_loader.py:217-219]().

Sources: [src/yara_loader.py:151-219]()

---

# Page: IDA Pro Processor Module (yara_proc.py)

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

# Page: Instruction Set & Opcode Table

# Instruction Set & Opcode Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yara_proc.py](src/yara_proc.py)

</details>



This page provides a comprehensive reference for the YARA virtual machine instruction set as implemented in the `yara_proc.py` processor module. It covers the operand encoding flags, the primary YARA logic opcodes, and the specialized regex engine opcodes.

## Instruction Flags (FL Enum)

The `FL` (Instruction Flags) enumeration defines how the processor should parse operands following an opcode. These flags are used by the analysis engine to determine operand sizes, whether values are relative offsets, absolute addresses, or indices into the rule table.

| Flag | Description |
| :--- | :--- |
| `OP1`, `OP1_8`, `OP1_16`, `OP1_32` | Operand 1 as a raw value (unspecified size, 8-bit, 16-bit, or 32-bit). |
| `OP1_REL_16`, `OP1_REL_32`, `OP1_REL_64` | Operand 1 as a relative offset (signed) for jumps or iterations. |
| `OP1_ABS_64` | Operand 1 as a 64-bit absolute address (often used in `OP_PUSH`). |
| `OP1_RULE_IDX_32`, `OP1_RULE_IDX_64` | Operand 1 as an index into the YARA rules table. |
| `OP2_*` / `OP3_*` | Same as above, but for the second and third operands respectively. |
| `RE_CLASS` | Indicates a specialized 32-byte bitfield operand for Regex character classes. |
| `NOFLOW` | Indicates a terminal instruction (e.g., `OP_HALT`, `RE_OPCODE_MATCH`) that stops execution flow. |

**Sources:** [src/yara_proc.py:27-61]()

## Logic Opcode Table

The primary YARA logic engine uses these opcodes to evaluate rule conditions. These are typically found in the `YR_CODE_SECTION` segment of a compiled YARA binary.

| Value | Mnemonic | Flags | Description |
| :--- | :--- | :--- | :--- |
| 255 | `OP_HALT` | `FL.NOFLOW` | Terminates VM execution. |
| 13 | `OP_PUSH` | `FL.OP1_ABS_64` | Pushes a 64-bit absolute value/address onto the stack. |
| 28 | `OP_INIT_RULE` | `FL.OP1_REL_32 \| FL.OP2_RULE_IDX_32` | Initializes a rule; contains a jump offset and a rule index. |
| 29 | `OP_MATCH_RULE` | `FL.OP1_RULE_IDX_64` | Evaluates if a specific rule index has matched. |
| 47 | `OP_JFALSE` | `FL.OP1_REL_32` | Jump to relative offset if the top of stack is false. |
| 61 | `OP_JZ` | `FL.OP1_REL_32` | Jump to relative offset if the top of stack is zero. |
| 63 | `OP_PUSH_8` | `FL.OP1_8` | Pushes an 8-bit immediate value. |
| 65 | `OP_PUSH_32` | `FL.OP1_32` | Pushes a 32-bit immediate value. |

**Sources:** [src/yara_proc.py:63-190]()

## Regex Engine Opcodes

Regex opcodes are distinct from standard logic opcodes and are primarily found in the `YR_RE_CODE_SECTION`. They handle pattern matching logic, character classes, and repetitions.

| Value | Mnemonic | Flags | Description |
| :--- | :--- | :--- | :--- |
| 0xA2 | `RE_OPCODE_LITERAL` | `FL.OP1_8` | Matches a single literal byte. |
| 0xA5 | `RE_OPCODE_CLASS` | `FL.RE_CLASS` | Matches a character class (32-byte bitfield). |
| 0xAD | `RE_OPCODE_MATCH` | `FL.NOFLOW` | Indicates a successful regex match. |
| 0xB4 | `RE_OPCODE_REPEAT_ANY_GREEDY` | `FL.OP1_16 \| FL.OP2_16` | Greedy repetition of any character. |
| 0xC2 | `RE_OPCODE_JUMP` | `FL.OP1_REL_16` | Relative jump within regex bytecode. |
| 0xC3 | `RE_OPCODE_REPEAT_START_GREEDY` | `FL.OP1_16 \| FL.OP2_16 \| FL.OP3_REL_32` | Starts a greedy repetition block. |

**Sources:** [src/yara_proc.py:191-213]()

## Data Flow: From Bytecode to IDA Instruction

The following diagram illustrates how the `yara_processor_t` class consumes raw bytes from the IDA database and uses the `OPCODES` table to populate the `insn_t` structure.

### Instruction Decoding Pipeline
```mermaid
graph TD
    subgraph "IDA Core"
        A["ev_ana_insn callback"]
    end

    subgraph "yara_proc.py"
        B["get_wide_byte()"]
        C["OPCODES table lookup"]
        D["FL Flag check"]
        E["Operand Parsing"]
        F["insn_t structure"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    style B stroke-dasharray: 5 5
    style C stroke-width:2px
```
**Sources:** [src/yara_proc.py:63-213](), [src/yara_proc.py:27-61]()

## Operand Encoding Schemes

The `yara_proc.py` module implements specific logic to handle the varied operand types defined in the `FL` enum.

### 1. Relative Offsets
For opcodes like `OP_JFALSE` or `OP_INIT_RULE`, the processor reads a 32-bit signed integer and adds it to the current instruction's address (`insn.ea`) to calculate the target branch address.
- **Implementation:** Uses `struct.unpack('<i', ...)` for sign extension.
- **IDA Mapping:** These are represented as `o_near` operand types.

### 2. Rule Indices
Opcodes like `OP_MATCH_RULE` use a 64-bit index. The processor module provides a helper (conceptually `rule_idx_to_addr`) to map these indices back to the physical address of the `YR_RULE` structure in the `YR_RULES_TABLE` segment.

### 3. Regex Classes
The `RE_OPCODE_CLASS` is followed by a 256-bit (32-byte) bitfield where each bit represents an ASCII character. 
- **Encoding:** `FL.RE_CLASS`
- **Analysis:** The analyzer consumes 32 bytes of data.
- **Output:** The output phase converts this bitfield into a human-readable string (e.g., `[a-zA-Z0-9]`) for the disassembly view.

### Opcode to Operand Mapping
```mermaid
graph LR
    subgraph "OPCODES Entry"
        M["Mnemonic (e.g. OP_INIT_RULE)"]
        F["Flags (e.g. OP1_REL_32 | OP2_RULE_IDX_32)"]
    end

    subgraph "Operand Encoding Space"
        O1["Operand 1: 4-byte Signed Offset"]
        O2["Operand 2: 4-byte Unsigned Index"]
    end

    M --- F
    F --> O1
    F --> O2

    O1 --> R1["IDA: o_near (Cross-Ref)"]
    O2 --> R2["IDA: o_imm (Rule Table Index)"]
```
**Sources:** [src/yara_proc.py:27-61](), [src/yara_proc.py:96]()

---

# Page: Instruction Analysis & Emulation Cycle

# Instruction Analysis & Emulation Cycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yara_proc.py](src/yara_proc.py)

</details>



This page provides a technical deep dive into the core analysis and emulation logic of the YaraVM processor module. It focuses on how raw bytecode is transformed into structured instructions and how the control flow graph is reconstructed within IDA Pro.

## Overview of the Analysis Cycle

The analysis cycle is driven by two primary callbacks in the `yara_processor_t` class: `ev_ana_insn` (the analyzer) and `ev_emu_insn` (the emulator). The analyzer is responsible for decoding bytes into an `insn_t` structure, while the emulator handles cross-references (xrefs) and flow control.

### Data Flow: Bytecode to Instruction

The transition from raw bytes in the `YR_CODE_SECTION` or `YR_RE_CODE_SECTION` to a structured IDA instruction follows a strict pipeline:

1.  **Opcode Fetch**: The first byte is read and matched against the `OPCODES` table [src/yara_proc.py:63-214]().
2.  **Operand Decoding**: Based on the flags (`FL`) associated with the opcode, the analyzer consumes subsequent bytes (8, 16, 32, or 64-bit values).
3.  **Address Resolution**: Relative offsets are converted to absolute Effective Addresses (EAs), and YARA rule indices are resolved to their physical structure locations.

### Logic Flow Diagram

The following diagram illustrates the interaction between the analyzer and the underlying data structures.

**Instruction Decoding Pipeline**
```mermaid
graph TD
    subgraph "IDA Core"
        A["ev_ana_insn(insn)"]
        B["ev_emu_insn(insn)"]
    end

    subgraph "yara_proc.py"
        C["get_wide_byte(insn.ea)"]
        D["OPCODES Table Lookup"]
        E["Operand Parsing (FL Flags)"]
        F["rule_idx_to_addr()"]
        G["add_cref / add_dref"]
    end

    A --> C
    C --> D
    D --> E
    E -- "Rule Index" --> F
    F --> A
    A --> B
    B -- "Flow/Xrefs" --> G
```
Sources: [src/yara_proc.py:27-61](), [src/yara_proc.py:63-214](), [src/yara_proc.py:441-550](), [src/yara_proc.py:553-611]()

## Instruction Analysis (`ev_ana_insn`)

The `ev_ana_insn` function [src/yara_proc.py:441-550]() performs the heavy lifting of operand decoding. It uses the `insn_t` object to store instruction metadata.

### Operand Types and Flag Handling
The analyzer iterates through the defined flags for an opcode to populate `insn.Op1`, `insn.Op2`, and `insn.Op3`.

| Flag Type | Implementation Logic | Operand Mapping |
| :--- | :--- | :--- |
| `OP1_8` | Consumes 1 byte via `insn.get_next_byte()` | `o_imm` |
| `OP1_REL_32` | Consumes 4 bytes; `insn.ea + value + insn.size` | `o_near` |
| `OP1_RULE_IDX_64` | Consumes 8 bytes; passed to `rule_idx_to_addr()` | `o_mem` |
| `OP1_ABS_64` | Consumes 8 bytes as an absolute value | `o_imm` |

### Rule Index Resolution
Instructions like `OP_INIT_RULE` [src/yara_proc.py:96]() and `OP_MATCH_RULE` [src/yara_proc.py:97]() use rule indices rather than direct pointers. The function `rule_idx_to_addr(idx)` [src/yara_proc.py:417-438]() resolves these:

1.  It locates the `YR_RULES_TABLE` segment [src/yara_proc.py:421]().
2.  It calculates the offset: `rules_table_start + (idx * sizeof(YR_RULE))`.
3.  This allows IDA to link bytecode logic directly to the rule metadata defined in the TIL [src/yara_proc.py:431-438]().

Sources: [src/yara_proc.py:417-438](), [src/yara_proc.py:441-550]()

## Instruction Emulation (`ev_emu_insn`)

The `ev_emu_insn` function [src/yara_proc.py:553-611]() manages the side effects of an instruction, primarily focusing on how IDA connects different parts of the binary.

### Cross-Reference Generation
The emulator inspects the operand types set during analysis to create IDA xrefs:

*   **Flow Xrefs (`fl_F`, `fl_JN`)**: For jump instructions (e.g., `OP_JZ`, `OP_JTRUE`), the emulator calls `insn.add_cref(op.addr, 0, fl_JN)` [src/yara_proc.py:575-576](). This enables IDA's Graph View to render branches.
*   **Data Xrefs (`dr_O`)**: For instructions referencing rule structures or memory, `insn.add_dref(op.addr, 0, dr_O)` is called [src/yara_proc.py:583-584]().
*   **Sequential Flow**: Unless the `NOFLOW` flag [src/yara_proc.py:60]() is present (e.g., `OP_HALT`), the emulator adds a standard flow xref to the next instruction: `add_cref(insn.ea, insn.ea + insn.size, fl_F)` [src/yara_proc.py:609-611]().

### Sign Extension and Relative Offsets
Relative offsets in YARA bytecode (like `OP1_REL_16` or `OP1_REL_32`) are often signed. The analyzer ensures these are correctly sign-extended before adding them to the current `insn.ea` to prevent wrapping errors in the IDA database [src/yara_proc.py:463-470]().

**Code Entity Association: Emulation Logic**
```mermaid
graph LR
    subgraph "Instruction State"
        INSN["insn_t (IDA SDK)"]
        OPS["insn.ops[n]"]
    end

    subgraph "yara_proc.py Logic"
        EMU["ev_emu_insn"]
        FT["Feature Flags (insn.get_canon_feature)"]
        XREF["add_cref / add_dref"]
    end

    EMU --> FT
    FT -- "CF_JUMP" --> XREF
    EMU --> OPS
    OPS -- "o_near" --> XREF
    OPS -- "o_mem" --> XREF
```
Sources: [src/yara_proc.py:553-611](), [src/yara_proc.py:27-61]()

## Summary of Opcode Analysis Behavior

| Opcode Category | Analyzer Behavior (`ev_ana_insn`) | Emulator Behavior (`ev_emu_insn`) |
| :--- | :--- | :--- |
| **Arithmetic/Logic** | Sets `insn.size` only (0 operands). | Adds `fl_F` to next instruction. |
| **Jumps (JZ, JTRUE)** | Decodes `OP1_REL_32` to `o_near`. | Adds `fl_JN` to target; `fl_F` to next. |
| **Rule Ops (INIT_RULE)** | Decodes index via `rule_idx_to_addr`. | Adds `dr_O` to the `YR_RULE` struct. |
| **Terminators (HALT)** | Marks as `NOFLOW`. | Does NOT add `fl_F` to next instruction. |

Sources: [src/yara_proc.py:63-132](), [src/yara_proc.py:441-550](), [src/yara_proc.py:553-611]()

---

# Page: Disassembly Output & Regex Bytecode

# Disassembly Output & Regex Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/regex.png](img/regex.png)
- [src/yara_proc.py](src/yara_proc.py)

</details>



This page documents the output phase of the YaraVM processor module, focusing on how internal instruction representations are rendered into human-readable text within IDA Pro. It specifically details the specialized handling for the YARA regex engine's bytecode, including character class bitfield expansion and the dedicated disassembly view for the `YR_RE_CODE_SECTION`.

## Instruction Rendering (ev_out_*)

The rendering of YARA instructions is handled by three primary callbacks in the `yara_processor_t` class: `ev_out_insn`, `ev_out_mnem`, and `ev_out_operand`. These functions bridge the gap between the analyzed `insn_t` structure and the IDA text display.

### Mnemonic and Instruction Output
The `ev_out_mnem` callback retrieves the mnemonic string from the `OPCODES` table based on the instruction's `itype` [src/yara_proc.py:648-651](). The `ev_out_insn` function serves as the high-level orchestrator, calling `out_mnemonic` and then iterating through the instruction's operands to generate the final line of assembly [src/yara_proc.py:638-646]().

### Operand Formatting
The `ev_out_operand` callback determines how individual operands are displayed based on their type and the flags defined in the `OPCODES` table [src/yara_proc.py:653-677]().

| Operand Type | Formatting Logic |
| :--- | :--- |
| **Immediate** (`o_imm`) | Rendered as a hex value using `out_value`. |
| **Relative Offset** (`o_near`) | Rendered as a target address using `out_address`. |
| **Rule Index** (`o_mem`) | Converted to a rule name or address via `rule_idx_to_addr` and rendered as a name reference. |
| **Regex Class** (`o_void`) | Specialized handling for `RE_OPCODE_CLASS` using `class_to_str`. |

**Sources:**
- `yara_processor_t.ev_out_insn`: [src/yara_proc.py:638-646]()
- `yara_processor_t.ev_out_mnem`: [src/yara_proc.py:648-651]()
- `yara_processor_t.ev_out_operand`: [src/yara_proc.py:653-677]()

## Regex Bytecode Sub-system

YARA utilizes a custom regex engine with its own bytecode format, typically located in the `YR_RE_CODE_SECTION`. Unlike standard YARA logic opcodes, regex opcodes often deal with character sets and complex repetition logic.

### RE_OPCODE_CLASS and Bitfield Expansion
The `RE_OPCODE_CLASS` (0xA5) represents a character class (e.g., `[a-z0-9]`). In the compiled binary, this is represented by a 32-byte (256-bit) bitfield where each bit corresponds to an ASCII character [src/yara_proc.py:194]().

The `class_to_str()` function is responsible for converting this 32-byte bitfield into a readable string [src/yara_proc.py:317-347]().
1. It iterates through all 256 possible bit positions.
2. It identifies contiguous ranges of set bits.
3. It formats these ranges (e.g., `0x30-0x39` for digits) or individual characters.
4. It returns a string wrapped in brackets, such as `[a-zA-Z]`.

### Regex Analysis Flow
During the analysis phase (`ev_ana_insn`), if a `RE_OPCODE_CLASS` is encountered, the analyzer consumes the subsequent 32 bytes from the database to populate the operand information [src/yara_proc.py:539-543]().

### Diagram: Regex Bytecode Processing
The following diagram illustrates the flow from raw bytes in the `YR_RE_CODE_SECTION` to the formatted disassembly output in IDA.

**Regex Instruction Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["get_bytes() @ YR_RE_CODE_SECTION"] --> B["ev_ana_insn()"]
        B --> C["FL.RE_CLASS Detection"]
        C --> D["insn_t.ops[0]"]
        D --> E["ev_out_operand()"]
        E --> F["class_to_str()"]
        F --> G["IDA Output Window"]
    end

    subgraph "Natural Language Space"
        H["Raw Bytecode"] --> I["Instruction Analysis"]
        I --> J["Bitfield Extraction"]
        J --> K["Character Range Calculation"]
        K --> L["Mnemonic Rendering"]
    end

    B -- "consumes 32 bytes" --> H
    F -- "generates [a-z]" --> L
```

**Sources:**
- `class_to_str` implementation: [src/yara_proc.py:317-347]()
- `RE_OPCODE_CLASS` definition: [src/yara_proc.py:194]()
- Bitfield consumption in `ev_ana_insn`: [src/yara_proc.py:539-543]()

## Specialized Disassembly View

The `YR_RE_CODE_SECTION` is treated differently than the standard `YR_CODE_SECTION`. While the standard section contains the high-level rule logic (jumps, matches, and rule initializations), the RE section contains the state machine for string matching.

### Instruction Table (OPCODES) for Regex
The `OPCODES` table includes the `RE_OPCODE_*` series, which are essential for rendering the regex logic [src/yara_proc.py:191-218]().

| Opcode | Mnemonic | Flag/Operand |
| :--- | :--- | :--- |
| `0xA0` | `RE_OPCODE_ANY` | None |
| `0xA2` | `RE_OPCODE_LITERAL` | `FL.OP1_8` (Byte) |
| `0xA5` | `RE_OPCODE_CLASS` | `FL.RE_CLASS` (32-byte bitfield) |
| `0xC0` | `RE_OPCODE_SPLIT_A` | `FL.OP1_8` | `FL.OP2_REL_16` |
| `0xC2` | `RE_OPCODE_JUMP` | `FL.OP1_REL_16` |

### Cross-References in Regex
The emulator (`ev_emu_insn`) handles branching within the regex bytecode. For opcodes like `RE_OPCODE_JUMP`, `RE_OPCODE_SPLIT_A`, and `RE_OPCODE_SPLIT_B`, the emulator creates `fl_JN` (Jump Near) cross-references [src/yara_proc.py:623-633](). This allows IDA to build a control flow graph (CFG) for the regex state machine, making it possible to visualize complex patterns.

### Diagram: Processor Output Components
This diagram maps the internal Python classes and tables to the visible components in the IDA UI.

**Mapping Processor Entities to IDA UI**
```mermaid
graph LR
    subgraph "YaraVM Internals"
        T1["OPCODES Table"]
        C1["class_to_str()"]
        P1["yara_processor_t"]
    end

    subgraph "IDA UI Components"
        U1["Mnemonic Column"]
        U2["Operand Column"]
        U3["Cross-Reference (XREF)"]
    end

    T1 -- "Mnemonic Strings" --> U1
    P1 -- "ev_out_mnem" --> U1
    P1 -- "ev_out_operand" --> U2
    C1 -- "Regex Class Expansion" --> U2
    P1 -- "ev_emu_insn" --> U3
```

**Sources:**
- `OPCODES` regex definitions: [src/yara_proc.py:191-218]()
- Regex jump emulation: [src/yara_proc.py:623-633]()
- `ev_out_operand` regex logic: [src/yara_proc.py:672-675]()

---

# Page: Type Information Library (libyara.til)

# Type Information Library (libyara.til)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libyara.til](src/libyara.til)

</details>



The Type Information Library (`libyara.til`) is a compiled IDA Pro Type Library that provides the essential C structure definitions and function prototypes required to interpret compiled YARA binaries. In the YaraVM ecosystem, this file acts as the bridge between raw bytes in an IDA database and the high-level domain objects used by the YARA engine (rules, strings, namespaces, and the virtual machine state).

## Purpose and Scope

When IDA Pro loads a file, it lacks intrinsic knowledge of the YARA-specific data layouts used in the "Arena" memory management system. The `libyara.til` file allows the [IDA Pro Loader (yara_loader.py)](#2) to automatically apply complex structures to the segments it creates.

The TIL serves two primary roles:
1.  **Data Structure Definition**: It defines the memory layout of YARA's internal objects, such as `YR_RULES`, `YR_RULE`, and `YR_STRING`, allowing the user to see formatted data instead of raw hex.
2.  **API Surface Mapping**: It contains the function signatures for the public libyara C API. This is critical for the processor module to identify and label external calls if the binary being analyzed interacts with the YARA library itself.

### Integration within YaraVM

The following diagram illustrates how the `libyara.til` file is consumed by the YaraVM components to transform an IDA database from raw segments into a typed workspace.

**Type Enrichment Workflow**
```mermaid
graph TD
    subgraph "Input Space"
        BIN[".yar.bin File"]
        TIL["libyara.til"]
    end

    subgraph "YaraVM Loader (yara_loader.py)"
        L_START["accept_file()"] --> L_LOAD["load_file()"]
        L_LOAD --> SEG["Create Segments"]
        SEG --> AT["apply_type_in_segment()"]
    end

    subgraph "IDA Database (IDB)"
        S1["YR_RULES_TABLE Segment"]
        S2["YR_CODE_SECTION Segment"]
    end

    TIL -- "Provides Definitions" --> AT
    AT -- "Apply YR_RULES" --> S1
    AT -- "Apply Bytecode Types" --> S2
```
**Sources:** [src/libyara.til:1-30](), [yara_loader.py:228-255]()

---

## Core YARA Data Structures

The TIL defines the complete hierarchy of structures used by YARA to manage rules at rest and during execution. These structures are applied to specific segments by the loader using the `arena_data_type_mapping` table.

Key structures included in the TIL:
*   **`YR_RULES`**: The root structure representing a set of compiled rules.
*   **`YR_RULE`**: Metadata for a single rule (flags, identifier, namespace).
*   **`YR_STRING`**: Represents a string pattern within a rule, linking to its bytecode or literal data.
*   **`YR_ARENA_FILE_HEADER`**: The file-level header used to validate compiled YARA binaries.

For a detailed breakdown of these structures and how they map to the YARA Arena, see [Core YARA Data Structures](#4.1).

**Sources:** [src/libyara.til:1-10](), [yara_loader.py:34-45]()

---

## libyara C API Reference

Beyond data structures, the `libyara.til` file exports the function signatures for the standard YARA C library. This allows YaraVM to provide context when the YARA engine is embedded within other applications.

The TIL captures the following functional areas:
*   **Lifecycle Management**: `yr_initialize`, `yr_finalize`.
*   **Compilation**: `yr_compiler_add_string`, `yr_compiler_get_rules`.
*   **Scanning**: `yr_rules_scan_mem`, `yr_rules_scan_file`.

For the full list of supported functions and their parameter types as defined in the TIL, see [libyara C API Reference](#4.2).

**Sources:** [src/libyara.til:11-25]()

---

## Technical Mapping: TIL to Code Entities

The TIL enables the association of "Natural Language" concepts (like a YARA Rule) with "Code Entities" (specific offsets and structures in the IDB).

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Logical Concept"
        Rule["YARA Rule Definition"]
        Namespace["Namespace Grouping"]
        Header["Arena Header"]
    end

    subgraph "Code Entity (libyara.til)"
        YR_RULE["struct YR_RULE"]
        YR_NS["struct YR_NAMESPACE"]
        YR_HDR["struct YR_ARENA_FILE_HEADER"]
    end

    subgraph "IDA Implementation"
        Apply["apply_type()"]
        Map["arena_data_type_mapping"]
    end

    Rule --> YR_RULE
    Namespace --> YR_NS
    Header --> YR_HDR

    YR_RULE --> Map
    YR_NS --> Map
    YR_HDR --> Apply
```

**Sources:** [yara_loader.py:34-50](), [src/libyara.til:1-5]()

## Usage and Placement

To use the Type Library, the `libyara.til` file must be placed in the IDA Pro user directory or the global `til` directory:
*   **Windows**: `%AppData%\Hex-Rays\IDA Pro\til\pc\`
*   **Linux/macOS**: `~/.idapro/til/pc/`

The loader specifically looks for this library by name to perform its type application logic during the `load_file` process.

**Sources:** [yara_loader.py:228-235]()

---

# Page: Core YARA Data Structures

# Core YARA Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libyara.til](src/libyara.til)
- [src/yara_loader.py](src/yara_loader.py)

</details>



This page documents the C structures defined in `libyara.til` and how they are applied to IDA Pro segments by the YaraVM loader. These structures represent the internal memory layout of a compiled YARA rule file, organized into distinct "arenas" that store everything from rule logic and string pools to Aho-Corasick transition tables.

## Arena-to-Type Mapping

The YARA compiler serializes data into multiple buffers called arenas. The YaraVM loader (`yara_loader.py`) maps these arenas to specific IDA segments and applies the corresponding C structures from the Type Information Library (TIL).

### Mapping Table
The `arena_data_type_mapping` dictionary defines which high-level structure governs each segment.

| Arena ID | Arena Name | Applied C Structure | Description |
| :--- | :--- | :--- | :--- |
| 0 | `YR_NAMESPACES_TABLE` | `YR_NAMESPACE` | Logical grouping of rules. |
| 1 | `YR_RULES_TABLE` | `YR_RULE` | The primary array of rule definitions. |
| 2 | `YR_METAS_TABLE` | `YR_META` | Metadata associated with rules (author, description). |
| 3 | `YR_STRINGS_TABLE` | `YR_STRING` | String definitions ($s1, $s2, etc.) used in rules. |
| 4 | `YR_EXTERNAL_VARIABLES_TABLE` | `YR_EXTERNAL_VARIABLE` | Variables provided at scan time. |
| 8 | `YR_AC_TRANSITION_TABLE` | `YR_AC_TRANSITION` | Aho-Corasick automaton state transitions. |
| 10 | `YR_AC_STATE_MATCHES_POOL` | `YR_AC_MATCH` | List of matches associated with AC states. |
| 11 | `YR_SUMMARY_SECTION` | `YR_SUMMARY` | Global counts and statistics for the rule set. |

Sources: [src/yara_loader.py:29-54]()

## Core Structure Definitions

The following structures are the primary entities analyzed within the IDA database.

### YR_RULE
The central structure representing a single YARA rule. It contains pointers to its namespace, identifier, and the bytecode (condition) that IDA's processor module disassembles.
*   **Key Fields**: `identifier`, `tags`, `strings` (pointer to the first `YR_STRING`), `condition` (pointer into `YR_CODE_SECTION`).

### YR_STRING
Represents a pattern (string, hex, or regex) defined within a rule.
*   **Key Fields**: `identifier`, `length`, `flags` (ASCII, Wide, NoCase), and `data`.

### YR_AC_TRANSITION & YR_AC_MATCH
These structures facilitate the Aho-Corasick multi-string matching engine.
*   `YR_AC_TRANSITION`: Encodes the state machine's "next state" logic based on input bytes.
*   `YR_AC_MATCH`: Links a specific state in the automaton back to the `YR_STRING` that was matched.

Sources: [src/yara_loader.py:44-54](), [src/libyara.til:1-10]()

## Data Flow: From File to Typed Segment

The following diagram illustrates how the `yara_loader.py` script ingests the raw binary, identifies the arenas using the `YR_ARENA_FILE_HEADER`, and applies the types from `libyara.til`.

### Ingestion and Type Application Flow
```mermaid
graph TD
    subgraph "Binary File"
        Header["YR_ARENA_FILE_HEADER"]
        Buffers["YR_ARENA_FILE_BUFFER (Array)"]
        RawData["Raw Arena Data"]
    end

    subgraph "yara_loader.py"
        Load["load_file()"]
        Map["arena_data_type_mapping"]
        Apply["apply_type_in_segment()"]
    end

    subgraph "IDA Database (IDB)"
        SegRules["Segment: YR_RULES_TABLE"]
        SegStrings["Segment: YR_STRINGS_TABLE"]
        TypeRules["Type: YR_RULE"]
        TypeStrings["Type: YR_STRING"]
    end

    Header --> Load
    Buffers --> Load
    Load --> Map
    Map --> Apply
    Apply --> SegRules
    Apply --> SegStrings
    TypeRules -.-> SegRules
    TypeStrings -.-> SegStrings
```
Sources: [src/yara_loader.py:151-174](), [src/yara_loader.py:44-54](), [src/yara_loader.py:144-148]()

## Relocation and Reference System

Because YARA rules use relative offsets within arenas to maintain portability, the loader must resolve these into absolute Effective Addresses (EAs) for IDA.

### YR_ARENA_REF
A 64-bit structure used during the relocation phase.
*   **Structure**: Consists of an `arena_id` (4 bytes) and an `offset` (4 bytes).
*   **Resolution**: The function `REL_to_ea(idx, offset)` looks up the base address of the segment corresponding to `idx` and adds the `offset`.

### Relocation Logic
```mermaid
graph LR
    subgraph "Code Entity Space"
        RelocFunc["relocate(ea)"]
        ReadReloc["read_relocation(ea)"]
        ToEA["REL_to_ea(idx, offset)"]
    end

    subgraph "Data Entities"
        ARENA_REF["YR_ARENA_REF (id, offset)"]
        ArenasDict["arenas{} dictionary"]
    end

    RelocFunc --> ReadReloc
    ReadReloc --> ARENA_REF
    ARENA_REF --> ToEA
    ToEA --> ArenasDict
    ArenasDict --> FinalEA["IDA Effective Address"]
```
Sources: [src/yara_loader.py:8-10](), [src/yara_loader.py:93-115]()

## Summary Section
The `YR_SUMMARY` structure is applied to the `YR_SUMMARY_SECTION` (Arena 11). It provides a high-level overview of the compiled rule file's contents, used by the loader to validate the file integrity and size.

| Field | Description |
| :--- | :--- |
| `num_rules` | Total number of `YR_RULE` entries in the rules table. |
| `num_strings` | Total number of `YR_STRING` entries in the strings table. |
| `num_namespaces` | Total number of `YR_NAMESPACE` entries. |

Sources: [src/yara_loader.py:41](), [src/yara_loader.py:53]()

---

# Page: libyara C API Reference

# libyara C API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libyara.til](src/libyara.til)

</details>



This page provides a detailed technical reference for the public libyara C API functions as captured and defined within the YaraVM Type Information Library (TIL). It covers the lifecycle of the YARA compiler, the scanning mechanisms, and the persistence of compiled rules.

## Overview and Purpose

The libyara C API is the foundational interface used by YARA to interact with its scanning engine and compiler. In the context of YaraVM, these definitions are stored in `libyara.til` [src/libyara.til:1-30](), allowing IDA Pro to recognize and apply types to the data structures and function calls found within compiled YARA binaries. This reference documents the primary functions required to initialize the engine, compile rules from strings or files, and execute scans against memory or files.

## API Lifecycle and Data Flow

The interaction with libyara typically follows a strict lifecycle: initialization, object creation (compiler/rules), action (scanning/persistence), and finalization.

### System Lifecycle Diagram: libyara C API

The following diagram illustrates the relationship between the natural language API concepts and the specific C function symbols defined in the library.

"libyara API Data Flow"
```mermaid
graph TD
    subgraph "Initialization & Finalization"
        INIT["yr_initialize()"]
        FIN["yr_finalize()"]
    end

    subgraph "Compiler Lifecycle"
        COMP_CREATE["yr_compiler_create()"]
        COMP_ADD["yr_compiler_add_string()"]
        COMP_GET["yr_compiler_get_rules()"]
        COMP_DESTROY["yr_compiler_destroy()"]
    end

    subgraph "Rules Management"
        RULE_LOAD["yr_rules_load()"]
        RULE_SAVE["yr_rules_save()"]
        RULE_SCAN["yr_rules_scan_mem()"]
        RULE_DESTROY["yr_rules_destroy()"]
    end

    INIT --> COMP_CREATE
    COMP_CREATE --> COMP_ADD
    COMP_ADD --> COMP_GET
    COMP_GET --> RULE_SCAN
    COMP_GET --> RULE_SAVE
    RULE_LOAD --> RULE_SCAN
    RULE_SCAN --> RULE_DESTROY
    COMP_GET --> RULE_DESTROY
    RULE_DESTROY --> COMP_DESTROY
    COMP_DESTROY --> FIN

    style INIT stroke-width:2px
    style FIN stroke-width:2px
```
**Sources:** [src/libyara.til:1-30]()

---

## Core API Functions

### Initialization and Global State
Before any libyara functions can be called, the library must be initialized to set up internal tables (such as the hash table for the Aho-Corasick automaton).

| Function | Description |
| :--- | :--- |
| `yr_initialize()` | Initializes the library. Must be called before any other function. |
| `yr_finalize()` | Deallocates global resources. Should be called at program termination. |

### Compiler Lifecycle
The compiler is used to transform YARA source code (text) into compiled bytecode.

*   **`yr_compiler_create(YR_COMPILER** compiler)`**: Allocates a new compiler instance.
*   **`yr_compiler_add_string(YR_COMPILER* compiler, const char* string, const char* namespace)`**: Adds a YARA rule string to the compiler. This triggers the lexer and parser.
*   **`yr_compiler_get_rules(YR_COMPILER* compiler, YR_RULES** rules)`**: Finalizes the compilation process and produces a `YR_RULES` object ready for scanning.

### Scanning Functions
These functions apply a compiled `YR_RULES` set against a target buffer or file.

*   **`yr_rules_scan_mem(YR_RULES* rules, uint8_t* buffer, size_t buffer_size, int flags, YR_CALLBACK_FUNC callback, void* user_data, int timeout)`**: Scans a block of memory.
*   **`yr_rules_scan_file(YR_RULES* rules, const char* filename, int flags, YR_CALLBACK_FUNC callback, void* user_data, int timeout)`**: Scans a file on disk.
*   **`yr_rules_scan_proc(YR_RULES* rules, int pid, int flags, YR_CALLBACK_FUNC callback, void* user_data, int timeout)`**: Scans the memory of a running process.

### Persistence (Serialization)
YARA allows saving compiled rules to a binary format, which is the format YaraVM is designed to analyze.

*   **`yr_rules_save(YR_RULES* rules, const char* filename)`**: Serializes the `YR_RULES` structure and its associated arenas into a file.
*   **`yr_rules_load(const char* filename, YR_RULES** rules)`**: Deserializes a compiled YARA binary from disk back into a `YR_RULES` structure.

**Sources:** [src/libyara.til:1-30]()

---

## Callback Mechanism: `YR_CALLBACK_FUNC`

Scanning functions use a callback mechanism to report matches and other events back to the caller. This is defined in the TIL as `YR_CALLBACK_FUNC`.

### Callback Data Flow

"Callback Execution and Context"
```mermaid
graph LR
    subgraph "libyara Engine"
        SCAN["yr_rules_scan_mem"]
        MATCH["Match Detected"]
    end

    subgraph "User Application"
        CB["YR_CALLBACK_FUNC"]
        UD["user_data pointer"]
    end

    SCAN --> MATCH
    MATCH -- "calls" --> CB
    CB -- "accesses" --> UD
    CB -- "returns" --> SCAN

    note right of CB
        Arguments:
        1. message (int)
        2. message_data (void*)
        3. user_data (void*)
    end
```

The `message` parameter indicates the type of event (e.g., `CALLBACK_MSG_RULE_MATCHING`, `CALLBACK_MSG_RULE_NOT_MATCHING`, `CALLBACK_MSG_SCAN_FINISHED`). The `message_data` pointer is cast to the appropriate structure (like `YR_RULE*`) based on the message type.

**Sources:** [src/libyara.til:1-30]()

---

## Technical Implementation in YaraVM

In YaraVM, these C API definitions are critical for the loader and processor to interpret the binary.

1.  **Type Mapping**: The loader uses the definitions in the TIL to map the `YR_ARENA_FILE_HEADER` and subsequent `YR_ARENA_FILE_BUFFER` entries into IDA segments.
2.  **Cross-References**: When the processor encounters an opcode like `OP_INIT_RULE`, it uses the `YR_RULE` structure definition from the TIL to calculate the correct offset to the rule's name or metadata.
3.  **Symbolic Analysis**: By having the C API signatures in the TIL, YaraVM can automatically rename and retype function pointers if they appear in the data sections of the compiled YARA binary.

**Sources:** [src/libyara.til:1-30]()

---

# Page: Test Artifacts & Example Rules

# Test Artifacts & Example Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiled_rules/test.yar](compiled_rules/test.yar)
- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)

</details>



This section provides an overview of the `compiled_rules/` directory, which contains the essential artifacts used to validate the YaraVM plugin. These files serve as the primary "ground truth" for testing the loader's segment mapping, the processor's disassembly accuracy, and the type library's structure application.

The test suite consists of a human-readable YARA source file and its corresponding compiled binary, which contains the bytecode and data structures analyzed by YaraVM within IDA Pro.

### Artifact Relationship

The relationship between the source rules and the binary artifact is illustrated below. The source defines the logic, while the binary contains the serialized `YR_ARENA` structures and bytecode that `yara_loader.py` and `yara_proc.py` operate upon.

**Diagram: Artifact Compilation and Analysis Flow**
```mermaid
graph LR
    subgraph "Natural Language Space (Source)"
        SR["test.yar"]
    end

    subgraph "Code Entity Space (Binary & Plugin)"
        BIN["test.yar.bin"]
        LOADER["yara_loader.py"]
        PROC["yara_proc.py"]
        TIL["libyara.til"]
    end

    SR -- "yr_compiler_save" --> BIN
    BIN -- "accept_file()" --> LOADER
    LOADER -- "create segments" --> PROC
    TIL -- "apply_type()" --> LOADER
    PROC -- "ev_ana_insn" --> BIN
```
**Sources:** [compiled_rules/test.yar:1-41](), [compiled_rules/test.yar.bin:1-1]()

---

### Source YARA Rules (`test.yar`)

The `test.yar` file defines a variety of YARA rules designed to exercise different parts of the YARA engine and, consequently, the YaraVM processor. It includes:

*   **Simple Conditions:** Rules like `dummy_cond` and `dummy_private` test basic boolean logic and private rule flags [compiled_rules/test.yar:2-12]().
*   **String Matching:** The `string` rule utilizes `ascii` and `wide` modifiers to test how the loader handles string pool offsets [compiled_rules/test.yar:14-21]().
*   **Hexadecimal Patterns:** The `hexstring` rule tests raw byte sequence matching [compiled_rules/test.yar:23-30]().
*   **Complex Regex & Dependencies:** The `regex` rule combines regular expressions with cross-rule dependencies (e.g., `not hexstring or string`), forcing the processor to handle `OP_INIT_RULE` and `OP_MATCH_RULE` opcodes [compiled_rules/test.yar:32-41]().

For a detailed breakdown of the syntax and logic used in these rules, see **[Source YARA Rules (test.yar)](#5.1)**.

**Sources:** [compiled_rules/test.yar:1-41]()

---

### Compiled Binary (`test.yar.bin`)

The `test.yar.bin` file is the compiled output of the source rules. It is a serialized "Arena" format that YaraVM is specifically designed to reverse engineer. 

| Component | Description |
| :--- | :--- |
| **Magic Header** | The file begins with the `YARA` magic signature [compiled_rules/test.yar.bin:1-1](). |
| **Arena Headers** | Contains `YR_ARENA_FILE_HEADER` and `YR_ARENA_FILE_BUFFER` structures that define the layout of the rules, strings, and code [compiled_rules/test.yar.bin:1-1](). |
| **Bytecode** | The `YR_CODE_SECTION` containing the virtual machine instructions for evaluating rule conditions. |
| **Regex Engine** | The `YR_RE_CODE_SECTION` containing specialized bytecode for the YARA regex engine. |

When loaded into IDA Pro, this file serves as the demonstration target. The loader maps these binary blobs into segments such as `YR_RULES_TABLE` and `YR_STRINGS_TABLE`, allowing the processor to provide a structured disassembly of the underlying logic.

For details on the binary layout and how it is consumed by the plugin, see **[Compiled Binary (test.yar.bin)](#5.2)**.

**Sources:** [compiled_rules/test.yar.bin:1-1]()

---

### Integration with YaraVM

The following diagram bridges the physical file components found in `test.yar.bin` to the internal logic of the YaraVM plugin.

**Diagram: Mapping Binary Blobs to Code Entities**
```mermaid
graph TD
    subgraph "test.yar.bin (File)"
        MAGIC["'YARA' Magic"]
        STR_POOL["String Pool ('dummy', 'default')"]
        CODE_BLOB["Bytecode Blobs"]
    end

    subgraph "YaraVM Plugin Logic"
        LDR_ACC["yara_loader.py: accept_file()"]
        LDR_MAP["yara_loader.py: arena_data_type_mapping"]
        PRC_OP["yara_proc.py: OPCODES table"]
    end

    MAGIC --> LDR_ACC
    STR_POOL --> LDR_MAP
    CODE_BLOB --> PRC_OP
```
**Sources:** [compiled_rules/test.yar.bin:1-2](), [compiled_rules/test.yar.bin:2-2]()

---

# Page: Source YARA Rules (test.yar)

# Source YARA Rules (test.yar)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiled_rules/test.yar](compiled_rules/test.yar)

</details>



This page provides a detailed technical breakdown of `compiled_rules/test.yar`. This file serves as the primary test suite for the YaraVM plugin, containing a variety of YARA rule constructs—ranging from simple boolean logic to complex regular expressions and cross-rule dependencies—designed to exercise the loader and processor module's disassembly capabilities.

## Overview of Test Rules

The `test.yar` file is structured to validate specific features of the YARA bytecode engine. When compiled into `test.yar.bin`, these rules translate into specific `OPCODE` sequences that the `yara_proc.py` module must interpret.

| Rule Name | Purpose | Key Bytecode Features |
| :--- | :--- | :--- |
| `dummy_cond` | Basic equality | `OP_OBJ_VALUE`, `OP_INT_EQ` |
| `dummy_private` | Rule visibility | `RULE_G_PRIVATE` flag, `OP_INT_EQ` |
| `string` | String matching | `OP_STR_CNF`, `OP_COUNT`, `OP_ALL_IN` |
| `hexstring` | Byte pattern matching | `OP_STR_CNF`, `OP_ANY_IN` |
| `regex` | Regex & Dependencies | `RE_OPCODE` series, `OP_MATCH_RULE` |

**Sources:** [compiled_rules/test.yar:1-42]()

---

## Logical and Private Rules

The first two rules in the test set focus on basic integer comparisons and the impact of rule modifiers on the compiled output.

### dummy_cond
The `dummy_cond` rule evaluates a constant expression `1 == 1`. In the compiled binary, this results in the YARA VM pushing two integer constants onto the stack and executing an equality check.
*   **Source:** [compiled_rules/test.yar:2-6]()
*   **Logic:** Always evaluates to true.

### dummy_private
The `dummy_private` rule demonstrates the `private` modifier. Private rules do not report matches to the calling application but can be used as dependencies for other rules.
*   **Source:** [compiled_rules/test.yar:8-12]()
*   **Logic:** Always evaluates to false (`1 == 0`).
*   **Impact:** In the processor module, this rule's index is used by the `regex` rule via `OP_MATCH_RULE` [yara_proc.py:102-102]().

---

## String and Hexstring Matching

These rules test the handling of the `strings:` definition block and the logic required to aggregate match results.

### string Rule
This rule defines two variations of the same literal:
1.  `$s1`: ASCII encoded "dummy" [compiled_rules/test.yar:17-17]().
2.  `$s2`: Wide (UTF-16LE) encoded "dummy" [compiled_rules/test.yar:18-18]().

The condition `all of them` [compiled_rules/test.yar:20-20]() compiles into bytecode that iterates through the string identifiers associated with the rule and checks if their match count is non-zero.

### hexstring Rule
The `hexstring` rule utilizes raw byte patterns:
*   `$h1`: `{ 64 75 6d 6d 79 }` [compiled_rules/test.yar:26-26]().
*   `$h2`: `{ 64 75 6d 6d 79 00 }` [compiled_rules/test.yar:27-27]().

The condition `any of them` [compiled_rules/test.yar:29-29]() results in an `OP_OR` logic chain or a specialized `OP_ANY_IN` instruction in the YARA bytecode.

**Sources:** [compiled_rules/test.yar:14-30]()

---

## Regex and Rule Dependencies

The `regex` rule is the most complex artifact in the test suite, combining the YARA regex engine with cross-rule boolean logic.

### Regular Expression Bytecode
The rule defines two complex patterns:
*   `$r1`: `/d(a|b|c)um[1-9]{1,11}y/` [compiled_rules/test.yar:35-35](). This exercises `RE_OPCODE_ANY`, `RE_OPCODE_CLASS` (for `[1-9]`), and `RE_OPCODE_REPEAT_ANY`.
*   `$r2`: `/dummy/i` [compiled_rules/test.yar:36-36](). The `i` suffix triggers case-insensitive matching logic in the regex engine.

### Cross-Rule Dependency Logic
The condition for the `regex` rule demonstrates how YARA references other rules:
```yara
condition:
    all of them and
    not hexstring or
    string
```
[compiled_rules/test.yar:38-41]()

In the compiled bytecode, `hexstring` and `string` are not evaluated as strings but as rule matches. The processor module handles this using `OP_MATCH_RULE`, which takes a rule index as an operand [yara_proc.py:102-102]().

### Data Flow: Rule to Bytecode

The following diagram illustrates how the `regex` rule's condition is parsed and transformed into entities handled by the YaraVM processor.

**Rule Dependency and Regex Logic Flow**
```mermaid
graph TD
    subgraph "YARA Source (test.yar)"
        R1["rule regex"]
        C1["condition: all of them"]
        C2["not hexstring"]
        C3["or string"]
    end

    subgraph "IDA Processor (yara_proc.py)"
        OP_STR["OP_STR_CNF / OP_ALL_IN"]
        OP_MR["OP_MATCH_RULE"]
        OP_NOT["OP_NOT"]
        OP_OR["OP_OR"]
    end

    subgraph "Regex Engine (YR_RE_CODE_SECTION)"
        RE_CLASS["RE_OPCODE_CLASS ([1-9])"]
        RE_ALT["RE_OPCODE_ALT (a|b|c)"]
    end

    R1 --> C1
    R1 --> C2
    R1 --> C3

    C1 --> OP_STR
    C2 --> OP_NOT
    OP_NOT --> OP_MR
    C3 --> OP_MR
    
    OP_MR -- "rule_idx_to_addr()" --> OP_OR
    
    R1 -- "contains $r1" --> RE_CLASS
    R1 -- "contains $r1" --> RE_ALT
```
**Sources:** [compiled_rules/test.yar:32-41](), [yara_proc.py:102-102](), [yara_proc.py:483-490]()

---

## Syntax Mapping to Processor Entities

The table below maps YARA syntax found in `test.yar` to the internal representation and disassembly logic within the `yara_proc.py` module.

| YARA Syntax | Code Entity / Opcode | Implementation Detail |
| :--- | :--- | :--- |
| `rule <name>` | `OP_INIT_RULE` | Marks the start of rule evaluation logic [yara_proc.py:100-100](). |
| `wide` / `ascii` | `YR_STRING` flags | Handled during loader phase and stored in `YR_RULES_TABLE` [yara_loader.py:143-146](). |
| `[1-9]` | `RE_OPCODE_CLASS` | Disassembled by `class_to_str()` using a 32-byte bitfield [yara_proc.py:534-555](). |
| `not <rule>` | `OP_MATCH_RULE` | Followed by `OP_NOT`. The operand is a `rule_idx` [yara_proc.py:102-102](). |

**Sources:** [yara_proc.py:100-102](), [yara_proc.py:534-555](), [yara_loader.py:143-146]()

---

# Page: Compiled Binary (test.yar.bin)

# Compiled Binary (test.yar.bin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)
- [img/image.png](img/image.png)
- [img/loader.png](img/loader.png)

</details>



This page describes the structure and composition of the compiled YARA binary artifact `test.yar.bin`. This file serves as the primary demonstration target for YaraVM, illustrating how high-level YARA rules are transformed into a serialized format containing headers, string pools, rule metadata, and bytecode instructions.

## Overview

The `test.yar.bin` file is a serialized YARA ruleset generated by the `yr_rules_save` function of the libyara library. It is not a standard executable but a proprietary data format designed to be loaded by `yr_rules_load`. YaraVM's `yara_loader.py` interprets this format to map it into IDA Pro's memory space, while `yara_proc.py` provides the logic to disassemble the embedded bytecode.

### Data Flow into IDA Pro

The following diagram illustrates how the raw binary data from `test.yar.bin` is processed and represented within IDA Pro.

**Binary Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Binary File: test.yar.bin"
        A["Magic: 'YARA'"] --> B["YR_ARENA_FILE_HEADER"]
        B --> C["Arena Buffers (Rules, Code, Strings)"]
    end

    subgraph "Code Entity Space: yara_loader.py"
        D["accept_file()"] -- "Validates Magic" --> E["load_file()"]
        E --> F["map_segments()"]
        F --> G["relocate()"]
    end

    subgraph "IDA Pro Database (IDB)"
        H["HEADER Segment"]
        I["YR_CODE_SECTION"]
        J["YR_RULES_TABLE"]
    end

    C -- "Serialized Data" --> F
    F -- "Memory Mapping" --> H
    F -- "Memory Mapping" --> I
    F -- "Memory Mapping" --> J
    G -- "Fixup Pointers" --> J
```
**Sources:** [compiled_rules/test.yar.bin:1-1]()

## Binary Structure

The binary is organized into "Arenas," which are contiguous memory regions used by libyara to store different types of data.

### 1. Magic Header
The file begins with the 4-byte magic string `YARA` `[compiled_rules/test.yar.bin:1-1]()`. This is the signature checked by `yara_loader.py` in the `accept_file` function to confirm the file type.

### 2. File Header (`YR_ARENA_FILE_HEADER`)
Immediately following the magic is the `YR_ARENA_FILE_HEADER`. This structure defines the versioning and the number of arenas contained within the file.
*   **Version:** Ensures compatibility between the compiler and the loader.
*   **Arena Count:** Specifies how many `YR_ARENA_FILE_BUFFER` descriptors follow.

### 3. Arena Descriptors and Data
Each arena is described by a `YR_ARENA_FILE_BUFFER` which contains the size and offset of the data within the binary. YaraVM maps these into specific IDA segments:

| Arena Name | Content Description |
| :--- | :--- |
| `YR_RULES_TABLE` | Array of `YR_RULE` structures containing pointers to conditions and strings. |
| `YR_STRINGS_TABLE` | Metadata for strings (identifiers like `$s1`, `$h1`). |
| `YR_CODE_SECTION` | The compiled YARA bytecode for rule conditions. |
| `YR_RE_CODE_SECTION` | Specialized bytecode for the YARA regular expression engine. |
| `YR_ARENA_STRINGS` | The raw string pool (e.g., "default", "dummy_cond"). |

**Sources:** [compiled_rules/test.yar.bin:1-2]()

## Embedded Rule and Variable Identifiers

The `test.yar.bin` file contains specific identifiers from the `test.yar` source. These are stored in the `YR_ARENA_STRINGS` section and referenced by the rules.

### String Pool Layout
The string pool contains the names of rules, namespaces, and variable identifiers. In `test.yar.bin`, you will find:
*   **Namespaces:** `default` `[compiled_rules/test.yar.bin:1-1]()`.
*   **Rule Names:** `dummy_cond`, `dummy_private`, `string`, `hexstring`, `regex` `[compiled_rules/test.yar.bin:1-1]()`.
*   **Variables:**
    *   `$s1`, `$s2` (from the `string` rule).
    *   `$h1`, `$h2` (from the `hexstring` rule).
    *   `$r1`, `$r2` (from the `regex` rule).

### Bytecode Associations
The bytecode in `YR_CODE_SECTION` uses these identifiers to perform matches. For example, an `OP_MATCH_RULE` instruction will reference a rule index, which the YaraVM processor resolves back to the rule name for display in IDA.

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Logical Space (test.yar)"
        R1["Rule: 'string'"]
        V1["Var: '$s1'"]
    end

    subgraph "Binary Space (test.yar.bin)"
        B1["YR_RULE Structure"]
        B2["YR_STRING Structure"]
        B3["OP_PUSH_S1 Bytecode"]
    end

    subgraph "IDA Analysis (YaraVM)"
        I1["rule_idx_to_addr()"]
        I2["yara_processor_t.ev_ana_insn"]
    end

    R1 -- "Compiles to" --> B1
    V1 -- "Compiles to" --> B2
    B3 -- "Refers to" --> B2
    B1 -- "Located via" --> I1
    B3 -- "Decoded by" --> I2
```
**Sources:** [compiled_rules/test.yar.bin:1-1]()

## Usage in YaraVM

When `test.yar.bin` is loaded into IDA Pro:
1.  **Segment Mapping:** The loader creates segments like `YR_CODE_SECTION` starting at their relative offsets within the arena system.
2.  **Relocation:** Pointers within the `YR_RULE` and `YR_STRING` structures (which are originally relative to the arena start) are converted into absolute Effective Addresses (EAs) in the IDA database.
3.  **Disassembly:** The processor module targets the `YR_CODE_SECTION`. It interprets bytes as YARA opcodes (e.g., `OP_INIT_RULE`, `OP_AND`).
4.  **Regex Analysis:** If the rules contain regular expressions, the `YR_RE_CODE_SECTION` is analyzed using the specialized regex opcode table.

**Sources:** [compiled_rules/test.yar.bin:1-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compiled_rules/test.yar](compiled_rules/test.yar)
- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)
- [src/libyara.til](src/libyara.til)
- [src/yara_loader.py](src/yara_loader.py)
- [src/yara_proc.py](src/yara_proc.py)

</details>



This page provides a comprehensive glossary of terms, concepts, and code entities used within the YaraVM project. It covers the intersection of YARA internals, IDA Pro SDK development, and the specific implementation details of the YaraVM loader and processor.

## YARA Domain Concepts

Definitions related to the YARA engine's internal representation of rules and compiled binaries.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Arena** | A contiguous memory block in a compiled YARA file containing specific data types (e.g., rules, strings, or bytecode). | [src/yara_loader.py:29-41]() |
| **Bytecode** | The custom instruction set executed by the YARA VM to evaluate rule conditions. | [src/yara_proc.py:63-217]() |
| **Condition** | The logic part of a YARA rule, compiled into `YR_CODE_SECTION` bytecode. | [compiled_rules/test.yar:4-5]() |
| **Regex Bytecode** | A specialized instruction set used by YARA's internal regular expression engine, stored in `YR_RE_CODE_SECTION`. | [src/yara_proc.py:191-217]() |
| **Rule Index** | A unique identifier for a rule within the `YR_RULES_TABLE`. | [src/yara_proc.py:37-37]() |

### Code Entity Mapping: YARA Internals
The following diagram maps YARA's logical components to the `ARENAS` enumeration used by the loader to organize the IDA database.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rule Logic"]
        B["Regular Expressions"]
        C["Rule Metadata"]
        D["String Patterns"]
    end

    subgraph "Code Entity Space (yara_loader.py)"
        A --> E["ARENAS.YR_CODE_SECTION"]
        B --> F["ARENAS.YR_RE_CODE_SECTION"]
        C --> G["ARENAS.YR_METAS_TABLE"]
        D --> H["ARENAS.YR_STRINGS_TABLE"]
    end

    E --- I["YR_CODE_SECTION (6)"]
    F --- J["YR_RE_CODE_SECTION (7)"]
    G --- K["YR_METAS_TABLE (2)"]
    H --- L["YR_STRINGS_TABLE (3)"]
```
Sources: [src/yara_loader.py:29-41](), [src/yara_loader.py:44-54]()

---

## YaraVM Implementation Terms

Terms specific to how YaraVM bridges YARA binaries into IDA Pro.

### Arena Relocation
The process of converting relative offsets within the compiled file into absolute Effective Addresses (EAs) in the IDA database.
*   **REL_to_ea**: A helper function that takes an arena index and a relative offset to calculate a physical address. [src/yara_loader.py:93-96]()
*   **relocate**: The core logic that reads YARA relocation entries and patches the IDA database to ensure pointers between segments are valid. [src/yara_loader.py:105-114]()

### Instruction Flags (FL)
An enumeration used in `yara_proc.py` to define the operand types and flow control characteristics of YARA opcodes.
*   **OP1_REL_32**: Indicates the first operand is a 32-bit relative offset (typically for jumps). [src/yara_proc.py:33-33]()
*   **OP1_RULE_IDX_64**: Indicates the first operand is a 64-bit index into the rules table. [src/yara_proc.py:37-37]()
*   **RE_CLASS**: A special flag for regex character classes (e.g., `[a-z]`), which occupy 32 bytes of bitfield data. [src/yara_proc.py:59-59]()

### Type Mapping
The association between a YARA Arena and a C structure defined in `libyara.til`.
*   **arena_data_type_mapping**: A dictionary mapping `ARENAS` values to string names of C structures like `YR_RULE` or `YR_NAMESPACE`. [src/yara_loader.py:44-54]()

---

## IDA Pro SDK Terminology

Terms from the IDA Pro API utilized by the plugin.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **EA (Effective Address)** | A unique linear address representing a byte in the IDA database. | [src/yara_loader.py:105-105]() |
| **TIL (Type Information Library)** | A binary file containing C-style type definitions (structs, enums, function signatures). | [src/libyara.til:1-1]() |
| **Processor Module** | A plugin that implements the `processor_t` class to provide disassembly for a specific architecture. | [src/yara_proc.py:231-231]() |
| **Loader** | A plugin that identifies file formats and maps them into IDA segments via `load_file`. | [src/yara_loader.py:151-151]() |
| **Segment** | A range of EAs in IDA with specific permissions and names (e.g., "CODE", "DATA"). | [src/yara_loader.py:64-90]() |

### Code Entity Mapping: Instruction Lifecycle
This diagram illustrates how the `yara_processor_t` class interacts with the IDA SDK to process YARA bytecode.

```mermaid
graph LR
    subgraph "IDA SDK Callbacks"
        EV_ANA["ev_ana_insn"]
        EV_EMU["ev_emu_insn"]
        EV_OUT["ev_out_insn"]
    end

    subgraph "YaraVM Logic (yara_proc.py)"
        EV_ANA --> ANA["ana_insn()"]
        EV_EMU --> EMU["emu_insn()"]
        EV_OUT --> OUT["out_insn()"]
    end

    ANA --> OP["OPCODES Table"]
    EMU --> XREF["add_cref / add_dref"]
    OUT --> MNEM["out_mnem"]
```
Sources: [src/yara_proc.py:231-270](), [src/yara_proc.py:63-217]()

---

## Abbreviations

*   **AC**: Aho-Corasick. Used in `YR_AC_TRANSITION_TABLE` for string matching state machines. [src/yara_loader.py:38-38]()
*   **RE**: Regular Expression. Used in `YR_RE_CODE_SECTION`. [src/yara_loader.py:37-37]()
*   **OP**: Opcode. The first byte of an instruction. [src/yara_proc.py:63-63]()
*   **SZ**: Size (specifically the string size pool). [src/yara_loader.py:35-35]()
*   **TIL**: Type Information Library. [README.md:11-11]()

---
**Sources:**
*   [src/yara_loader.py:29-54]()
*   [src/yara_loader.py:64-114]()
*   [src/yara_proc.py:27-61]()
*   [src/yara_proc.py:63-217]()
*   [src/yara_proc.py:231-270]()
*   [README.md:1-24]()
*   [compiled_rules/test.yar:1-41]()