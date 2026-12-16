# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



The IDAPython Embedded Toolkit is a collection of IDAPython scripts designed to automate the static analysis and reverse engineering of embedded device firmware within IDA Pro 6.95 [README.md:1-3](). The toolkit bridges the gap between manual firmware analysis and automated triage by providing modular scripts that handle binary unpacking, code and data definition, memory access calculations, and peripheral usage identification. 

For details on specific functional modules, see the child pages outlined below:
- [Getting Started & Running Scripts](#1.1) — Detailed execution steps, user prompt interactions (`AskAddr`, `AskFile`), output file handling, and version requirements.
- [Architecture-Agnostic Design](#1.2) — Mechanics of dynamic processor identification via `idaapi.get_inf_structure().procName` and regular expression profiling.

### Toolkit Architecture and Workflow

The following diagram illustrates the high-level organization of the IDAPython Embedded Toolkit, mapping conceptual analysis phases to their respective script categories and execution paths within IDA Pro.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EmbeddedFirmwareDatabase"] --> B["TriageScripts"]
        A --> C["AnalysisScripts"]
        A --> D["AnnotationScripts"]
    end

    subgraph "CodeEntitySpace"
        B --> E["define_code_functions.py"]
        B --> F["define_data_as_types.py"]
        B --> G["make_strings.py"]
        C --> H["data_offset_calc.py"]
        C --> I["find_mem_accesses.py"]
        D --> J["identify_port_use_locations.py"]
        D --> K["label_funcs_with_no_xrefs.py"]
        D --> L["identify_operand_locations.py"]
    end

    E --> M["File Script file... Menu"]
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
Sources: [README.md:18-32](), [README.md:39-40]()

---

## 1.1 Getting Started & Running Scripts

Executing scripts within the IDAPython Embedded Toolkit requires an active IDA Pro 6.95 session with a loaded firmware database [README.md:39-40](). Scripts rely on interactive prompt APIs such as `AskAddr` and `AskFile` to gather user parameters dynamically during execution, and write resulting findings out to structured text reports (e.g., `operand_locations.txt`) [identify_operand_locations.py:33-37](). 

For comprehensive instructions on launching scripts via `File > Script file...`, handling user prompts, and setting up environment dependencies, see [Getting Started & Running Scripts](#1.1).

Sources: [README.md:39-56](), [identify_operand_locations.py:33-37]()

---

## 1.2 Architecture-Agnostic Design

To maintain portability across diverse embedded platforms (such as 8051, PIC, M32R, TMS320C28x, and AVR), the toolkit abstracts processor-specific instruction syntax using regular expression profiles [README.md:57-62](). Scripts automatically query the active architecture string using `idaapi.get_inf_structure().procName` to evaluate corresponding `smart_prolog` and `smart_epilog` matching patterns [README.md:64-67](), [README.md:88-106]().

For detailed guides on adding new processor definitions, handling unsupported architectures via `NotImplementedError`, and customizing regex rules, see [Architecture-Agnostic Design](#1.2).

### Processor Resolution Flow

The following diagram details how scripts resolve the target architecture and dispatch the appropriate regular expression profile at runtime.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        N1["idaapi.get_inf_structure().procName"] --> N2{"processor_name == '8051'"}
        N2 -- "True" --> N3["smart_prolog = re.compile(r'.*') <br/> smart_epilog = re.compile(r'reti{0,1}')"]
        N2 -- "False" --> N4{"processor_name == 'm32r'"}
        N4 -- "True" --> N5["smart_prolog = re.compile(r'push +lr') <br/> smart_epilog = re.compile(r'jmp +lr.*')"]
        N4 -- "False" --> N6["raise NotImplementedError('Unsupported Processor Type.')"]
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
Sources: [README.md:64-67](), [README.md:88-106]()

---

# Page: Getting Started & Running Scripts

# Getting Started & Running Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



## Purpose and Scope
This page covers the operational workflow for loading and executing IDAPython Embedded Toolkit scripts within IDA Pro 6.95. It details the steps required to execute scripts via the IDA user interface, handles interactive user input via built-in API prompts (`AskAddr`, `AskFile`), manages output generation to disk, and summarizes the licensing terms governing the repository.

---

## Loading Scripts in IDA Pro
To run any script from the toolkit, you must have IDA Pro 6.95 installed alongside a functioning IDAPython environment [README.md:39-49](). 

1. **Verify IDAPython Installation**: Confirm that a `Python/` directory exists within your main IDA Pro installation directory, or follow installation guidelines via the official IDAPython repository [README.md:47-51]().
2. **Open the Target Database**: Launch IDA Pro and load the firmware database (`.i64` or `.idb`) you wish to analyze [README.md:39]().
3. **Execute via Script File Menu**: Navigate to the upper menu bar and select **File > Script file...**, then choose the target toolkit script [README.md:39-40, 53-55]().

```
Sources: [README.md:39-55]()
```

---

## Interactive Prompts and Parameter Gathering
Many scripts in the toolkit prompt the user for configuration parameters—such as analysis start/end addresses and file destination paths—before executing their core routines. Functions like `AskAddr` and `AskFile` pause execution to request graphical user input.

For example, in `identify_operand_locations.py`, the script initializes analysis boundaries by querying the database's minimum and maximum effective addresses using `MinEA()` and `MaxEA()`, and prompts for an output file handle via `AskFile`:

```python
start_addr = AskAddr(MinEA(), "Please enter the starting address for the code to be analyzed.")
end_addr = AskAddr(MaxEA(), "Please enter the ending address for the code to be analyzed.")

default_fn = "operand_locations.txt"
filename = AskFile(1, default_fn, "Please choose the location to save the operand use locations file.")
```
*(Source: `identify_operand_locations.py`, lines 33–37)*

### Execution Data Flow
The following diagram illustrates the data flow from user initiation through interactive prompting and database scanning:

```mermaid
graph TD
    A["UserAction: File > Script File"] --> B["IDAPro: Execute Script"]
    B --> C["identify_operand_locations.py"]
    C --> D["AskAddr: MinEA & MaxEA"]
    C --> E["AskFile: Save Destination"]
    D --> F["Database Traversal: NextHead"]
    E --> G["FileSystem: Write Results"]
    F --> H["IDAOutputWindow: Print Disassembly"]
    
    subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    H
    end
```
Sources: [README.md:39-55](), [identify_operand_locations.py:30-47]()

---

## Output Generation and File Handling
Toolkit scripts typically adopt a dual-output strategy:
1. **Interactive Output Window**: Live updates, log messages, and warning notifications are printed directly to the IDA output console.
2. **Persistent Text Files**: Data generated during searches (such as matching instruction addresses or offset calculations) is written to text reports on disk using standard Python file I/O (`open(filename, "w")`) [identify_operand_locations.py:40-46]().

```
Sources: [identify_operand_locations.py:40-46]()
```

---

## Licensing and Copyright
The IDAPython Embedded Toolkit is distributed under the MIT License, permitting modification, distribution, and commercial or private use under the conditions of including the copyright notice and disclaimer [LICENSE:1-21]().

```
MIT License

Copyright (c) 2017 Maddie Stone

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```
*(Source: `LICENSE`, lines 1–13)*

```
Sources: [LICENSE:1-21]()
```

---

# Page: Architecture-Agnostic Design

# Architecture-Agnostic Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [define_code_functions.py](define_code_functions.py)
- [identify_operand_locations.py](identify_operand_locations.py)
- [images/getProcessorScreenShot.png](images/getProcessorScreenShot.png)

</details>



## Purpose and Scope
The IDAPython Embedded Toolkit is engineered to be processor and architecture-agnostic, allowing reverse engineers to apply consistent triage, analysis, and annotation workflows across vastly different embedded firmware architectures (`[README.md:18-20]()`, `[README.md:57-59]()`). By abstracting common procedures—such as traversing unexplored byte ranges, identifying code blocks, and calculating indirect memory offsets—into core routines, the toolkit minimizes duplicate logic (`[README.md:58-60]()`). Where architecture-specific syntax (such as instruction mnemonics, Special Function Registers, or calling conventions) is unavoidable, the toolkit relies on dynamic processor detection and modular regular expression profiles (`[README.md:33-35]`, `[README.md:57-62]()`).

Sources: `[README.md:18-35]`, `[README.md:57-62]()`

---

## Processor Auto-Detection via `idaapi.get_inf_structure().procName`
To achieve architecture-agnostic execution without requiring manual user configuration flags for every run, scripts automatically query IDA Pro's internal database structure to determine the active processor module (`[README.md:64-66]()`). 

The core function utilized across toolkit scripts is:
```python
processor_name = idaapi.get_inf_structure().procName
```
This is executed immediately upon script initialization (e.g., in `define_code_functions.py`) to retrieve IDA's string representation of the current processor (`[README.md:64-66]`, `[define_code_functions.py:35-35]()`). 

Title: Processor Detection and Dispatch Flow
```mermaid
graph TD
    A["StartScript"] --> B["idaapi.get_inf_structure().procName"]
    B --> C{ProcessorCheck}
    C -->|"8051"| D["Load8051Regex"]
    C -->|"PIC18Cxx"| E["LoadPIC18Regex"]
    C -->|"m32r"| F["LoadM32RRegex"]
    C -->|"TMS32028"| G["LoadTMS320Regex"]
    C -->|"AVR"| H["LoadAVRRegex"]
    C -->|Unsupported| I["RaiseNotImplementedError"]
    D --> J["ProceedToAnalysis"]
    E --> J
    F --> J
    G --> J
    H --> J
```
Sources: `[README.md:64-66]`, `[define_code_functions.py:35-65]()`

---

## Regex Profiles (`smart_prolog` / `smart_epilog`)
Because different instruction sets handle function boundaries and register preservation through distinct assembly conventions, scripts like `define_code_functions.py` map the detected `processor_name` to specific regular expression profiles (`[README.md:80-107]`, `[define_code_functions.py:38-67]`). 

These profiles define `smart_prolog` and `smart_epilog` compiled regex patterns (`[README.md:80-107]`, `[define_code_functions.py:38-62]()`). If an architecture does not enforce strict function prologue patterns, the toolkit falls back to generic matchers like `r".*"` while leveraging architecture-specific return instructions (e.g., `reti`, `lretr`, or `return 0`) to bound function creation (`[README.md:83-86]`, `[define_code_functions.py:38-62]()`).

Title: Architecture Profile Selection Dataflow
```mermaid
graph TD
    subgraph "CodeEntitySpace"
      A["define_code_functions.py"]
      B["processor_name = idaapi.get_inf_structure().procName"]
      C["smart_prolog = re.compile()"]
      D["smart_epilog = re.compile()"]
      E["MakeFunction(curr_addr)"]
    end

    subgraph "NaturalLanguageSpace"
      F["FirmwareDatabase"]
      G["InstructionDisassembly"]
    end

    F --> B
    B --> A
    A --> C
    A --> D
    G --> E
    C --> E
    D --> E
```
Sources: `[README.md:80-107]`, `[define_code_functions.py:38-67]()`

---

## Adding New Architectures
When running a toolkit script on an unsupported processor database, the script catches the mismatch, outputs an error message to the console, and raises a `NotImplementedError` (`[README.md:69-70]`, `[define_code_functions.py:63-65]()`). 

Developers can extend support for new architectures by following a structured procedure (`[README.md:68-79]()`):
1. **Identify IDA's Processor String**: Open the target database in IDA Pro and evaluate `idaapi.get_inf_structure().procName` in the bottom interactive Python console or via `images/getProcessorScreenShot.png` (`[README.md:71-74]()`).
2. **Update Conditional Blocks**: Add a corresponding `elif` branch matching the exact string returned by IDA in scripts utilizing architecture profiles (`[README.md:75-76]`, `[define_code_functions.py:38-62]()`).
3. **Define Regular Expressions**: Adapt or copy regular expression definitions (`smart_prolog` and `smart_epilog`) reflecting the assembly patterns of the target architecture's calling conventions (`[README.md:77-79]`, `[define_code_functions.py:38-62]()`).

Sources: `[README.md:68-79]`, `[define_code_functions.py:38-65]`, `[images/getProcessorScreenShot.png:1-138]()`

---

# Page: Triage Scripts

# Triage Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



## Purpose and Scope

When raw embedded firmware binaries are initially loaded into IDA Pro, the database consists entirely of unstructured, unexplored bytes without defined code boundaries, data types, or string references. The triage scripts in the IDAPython Embedded Toolkit automate the essential first phase of reverse engineering by systematically parsing these raw regions [README.md:18-20]. 

This parent page provides a high-level overview of the bootstrap scripts used to transform a raw database into structured code, typed data, and strings. 

```mermaid
graph TD
    A["RawFirmwareBinary"] --> B["TriagePhaseBootstrap"]
    B --> C["define_code_functions.py"]
    B --> D["define_data_as_types.py"]
    B --> E["make_strings.py"]
    C --> F["InstructionAndFunctionStructures"]
    D --> G["ForcedByteWordDwordDefinitions"]
    E --> H["DeclaredASCIIStrings"]
```
Sources: `README.md:18-24`

---

## Triage Workflow Integration

The triage scripts operate sequentially or selectively on address ranges specified via interactive prompts, querying processor information to apply architecture-agnostic logic [README.md:18-35].

```mermaid
graph TD
    U["UserPromptAskAddr"] -->|StartAndEndAddresses| S["AddressRangeBounds"]
    P["idaapi.get_inf_structure.procName"] -->|ProcessorDetection| R["RegularExpressionProfiles"]
    S --> X["ExecutionLoop"]
    R --> X
    X --> I["IDABaseAPIDefinitions"]
```
Sources: `README.md:64-67`, `identify_operand_locations.py:33-47`

---

## 2.1 define_code_functions.py

The `define_code_functions.py` script converts unexplored bytes into valid instructions and automatically identifies and creates function boundaries [README.md:22]. It utilizes architecture-specific regular expression profiles (`smart_prolog` and `smart_epilog`) to determine where functions begin and end across various processor architectures like 8051, PIC18, M32R, TMS320C28x, and AVR [README.md:80-107].

For details, see [define_code_functions.py](#2.1).

Sources: `README.md:22`, `README.md:80-107`

---

## 2.2 define_data_as_types.py

The `define_data_as_types.py` script enforces data typing over specified address ranges in the IDA database [README.md:23]. Firmware binaries often mix code and data regions, and automatic analysis frequently misinterprets raw lookup tables or constants as code. This script allows analysts to force specific data definitions (bytes, words, dwords) over designated blocks.

For details, see [define_data_as_types.py](#2.2).

Sources: `README.md:23`

---

## 2.3 make_strings.py

The `make_strings.py` script scans targeted memory ranges to detect and declare ASCII strings [README.md:24]. Because embedded firmware relies heavily on configuration strings, logs, and command lists that may use non-standard terminators, this script handles detection for strings terminated by `0xD`, `0xA`, or `0x00`.

For details, see [make_strings.py](#2.3).

Sources: `README.md:24`

---

# Page: define_code_functions.py

# define_code_functions.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [define_code_functions.py](define_code_functions.py)

</details>



## Purpose and Scope

`define_code_functions.py` is a triage script designed to bootstrap unexplored or misaligned binary regions within an IDA Pro database. It automates the transition from raw bytes to instructions (`MakeCode`) and subsequently identifies function boundaries using architecture-specific prologue and epilogue regular expression heuristics (`MakeFunction`) [define_code_functions.py:18-20](). 

Sources: [define_code_functions.py:1-26]()

---

## Architecture Selection and Heuristic Profiles

The script queries IDA Pro's kernel using `idaapi.get_inf_structure().procName` to determine the target processor architecture [define_code_functions.py:35](). Based on this string, it configures `smart_prolog` and `smart_epilog` regular expression objects. If an unsupported architecture is encountered, the script prints an error message and raises a `NotImplementedError` [define_code_functions.py:63-65]().

```
+-----------------------------------+
|  idaapi.get_inf_structure().procName  |
+-----------------------------------+
                  |
        +---------+---------+
        |                   |
        v                   v
   [Supported]        [Unsupported]
   - 8051             - Raises
   - PIC18Cxx           NotImplementedError
   - m32r             [define_code_functions.py:63-65]()
   - TMS32028
   - AVR
   [define_code_functions.py:38-62]()
```
*Figure 1: Processor Detection and Rule Selection Flow*

Sources: [define_code_functions.py:30-68]()

---

## User Interaction and Database Preparation

Execution begins by prompting the user for a target address range using IDA's `AskAddr()` built-in function, defaulting to `MinEA()` and `MaxEA()` [define_code_functions.py:70-71](). 

Once valid addresses are supplied, the script queries whether to wipe existing definitions in the range by converting them to undefined bytes via `MakeUnkn(curr_addr, idc.DOUNK_SIMPLE)` [define_code_functions.py:73-78]().

```
+-------------------------------------------------+
|               User Inputs Range                 |
|   AskAddr(MinEA()) & AskAddr(MaxEA())           |
|            [define_code_functions.py:70-71]()    |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
|             Optional: Make Unknown?             |
|          AskYN(0, "Do you want...")             |
|            [define_code_functions.py:74-75]()    |
+-------------------------------------------------+
                         |
           +-------------+-------------+
           | Yes (1)                   | No (!= 1)
           v                           v
+-----------------------+     +-------------------+
| Loop & MakeUnkn()     |     | Proceed directly  |
| [define_code_functions|     | to code parsing   |
|         .py:76-79]()  |     |                   |
+-----------------------+     +-------------------+
```
*Data Flow: Initialization and Pre-processing*

Sources: [define_code_functions.py:70-80]()

---

## Code Conversion and Function Heuristic Engine

After pre-processing the address range, the script executes a two-phase analysis loop:

1. **Code Conversion Phase**: Iterates through unexplored bytes via `FindUnexplored(curr_addr, idaapi.BIN_SEARCH_FORWARD)` and attempts to convert them to instructions using `MakeCode(next_unexplored)` [define_code_functions.py:83-86]().
2. **Function Definition Phase**: Sweeps through the newly created code heads. If an address contains code (`isCode(GetFlags(curr_addr))`) and does not already belong to a function (`GetFunctionAttr(curr_addr, FUNCATTR_START) == BADADDR`), it evaluates the instruction against `smart_prolog` or checks the previous instruction (`PrevHead(curr_addr)`) against `smart_epilog` [define_code_functions.py:91-95](). Upon matching, `MakeFunction(curr_addr)` is invoked [define_code_functions.py:97]().

```
+-------------------------------------------------------+
|                   Code Conversion                     |
|  FindUnexplored() -> MakeCode()                       |
|            [define_code_functions.py:83-86]()          |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                  Function Heuristics                  |
|  isCode() & GetFunctionAttr() == BADADDR              |
|            [define_code_functions.py:91-93]()          |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|  smart_prolog.match(GetDisasm(curr_addr))             |
|  OR                                                   |
|  smart_epilog.match(GetDisasm(PrevHead(curr_addr)))   |
|            [define_code_functions.py:95]()            |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                    MakeFunction()                     |
|  Advance `curr_addr` to FUNCATTR_END                  |
|            [define_code_functions.py:97-99]()          |
+-------------------------------------------------------+
```
*Figure 2: Function Parsing and Heuristic Evaluation*

Sources: [define_code_functions.py:81-101]()

---

## Natural Language to Code Entity Space Mapping

The following diagram bridges high-level heuristic concepts to the concrete IDAPython API functions and variables implemented in the script.

```
+---------------------------------------------------------------------------------+
|                           Natural Language Concepts                             |
|  - Target Processor Detection                                                   |
|  - Address Range Selection                                                      |
|  - Unexplored Byte Clearing                                                     |
|  - Prologue/Epilogue Pattern Matching                                           |
|  - Function Creation                                                            |
+---------------------------------------------------------------------------------+
                                       |
                                       v
+---------------------------------------------------------------------------------+
|                              Code Entity Space                                  |
|  processor_name = idaapi.get_inf_structure().procName                           |
|  start_addr = AskAddr(...), end_addr = AskAddr(...)                             |
|  MakeUnkn(curr_addr, idc.DOUNK_SIMPLE)                                          |
|  smart_prolog.match(...) / smart_epilog.match(...)                              |
|  MakeFunction(curr_addr)                                                        |
+---------------------------------------------------------------------------------+
```
*Sources: [define_code_functions.py:35](), [define_code_functions.py:70-71](), [define_code_functions.py:78](), [define_code_functions.py:95](), [define_code_functions.py:97]()*

Sources: [define_code_functions.py:35-97]()

---

# Page: define_data_as_types.py

# define_data_as_types.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [define_data_as_types.py](define_data_as_types.py)

</details>



## Purpose and Scope

`define_data_as_types.py` is a triage script within the IDAPython Embedded Toolkit designed to force raw byte sequences across a user-specified memory range into structured data types (bytes, words, or double words) within an IDA Pro database [define_data_as_types.py:18-29](). It acts as a foundational database-cleansing and structuring utility when analyzing unmapped or misclassified firmware regions, explicitly overriding pre-existing code or string definitions [define_data_as_types.py:24-25]().

Sources: [define_data_as_types.py:1-63]()

---

## Interactive Prompt and Address Validation

The script initializes by prompting the analyst to select a target address block and data granularity via IDA Pro's built-in interactive dialog functions [define_data_as_types.py:47-51]().

1. **Starting Address**: Collected via `AskAddr(MinEA(), ...)` [define_data_as_types.py:47]().
2. **Ending Address**: Collected via `AskAddr(MaxEA(), ...)` [define_data_as_types.py:48]().
3. **Data Size**: Collected via `AskLong(1, ...)` accepting values of `1` (byte), `2` (word), or `4` (dword) [define_data_as_types.py:51]().

Before modifying the database, the script validates that both addresses are non-null, not equal to `BADADDR`, and that `start_addr < end_addr` [define_data_as_types.py:50]().

```mermaid
graph TD
    A["Start Script"] --> B["AskAddr(MinEA) -> start_addr"]
    B --> C["AskAddr(MaxEA) -> end_addr"]
    C --> D{"Valid Addresses & start_addr < end_addr?"}
    D -- "No" --> E["Print ERROR & Exit"]
    D -- "Yes" --> F["AskLong -> data_size"]
    F --> G{"data_size in 1, 2, 4?"}
    G -- "No" --> H["Warning Invalid Size"]
    G -- "Yes" --> I["MakeUnknown & define_as_data_by_size_for_block"]
```
*Figure 1: Interactive prompt and validation control flow bridging user input parameters to script execution guards.*

Sources: [define_data_as_types.py:47-63]()

---

## Database Cleansing with `MakeUnknown`

Prior to enforcing the new data types, `define_data_as_types.py` purges any existing analysis (such as incorrectly parsed code instructions or strings) in the designated range [define_data_as_types.py:24-25](). 

This is accomplished by invoking `MakeUnknown` with the `DOUNK_SIMPLE` flag [define_data_as_types.py:54]():

```python
MakeUnknown(start_addr, (end_addr - start_addr), DOUNK_SIMPLE)
```[define_data_as_types.py:54]()

This step ensures that IDA Pro's internal database flags for instructions are cleared, preventing structural conflicts when byte, word, or dword items are subsequently overlaid.

Sources: [define_data_as_types.py:24-25, 54]()

---

## Core Iteration Logic: `define_as_data_by_size_for_block`

Once the address range is undefined, the script calls `define_as_data_by_size_for_block(start_addr, end_addr, data_size)` to iterate through the block and apply the requested data type incrementing by `data_size` on each iteration [define_data_as_types.py:33-45, 57]().

```mermaid
graph TD
    subcode["define_as_data_by_size_for_block"]
    subcode --> J["curr_addr = start_addr"]
    J --> K{"curr_addr < end_addr"}
    K -- "True" --> L{"data_size == 1?"}
    L -- "Yes" --> M["MakeByte(curr_addr)"]
    L -- "No" --> N{"data_size == 2?"}
    N -- "Yes" --> O["MakeWord(curr_addr)"]
    N -- "No" --> P{"data_size == 4?"}
    P -- "Yes" --> Q["MakeDword(curr_addr)"]
    P -- "No" --> R["Warning & Break"]
    M --> S["curr_addr += data_size"]
    O --> S
    Q --> S
    S --> K
    K -- "False" --> T["End Block Processing"]
```
*Figure 2: Architectural data flow mapping function `define_as_data_by_size_for_block` to IDA Pro structural definition primitives (`MakeByte`, `MakeWord`, `MakeDword`).*

### Function Implementation Reference

* **`define_as_data_by_size_for_block()`**: Defined at [define_data_as_types.py:33-45]() handles block iteration.
* **`MakeByte()`**: Invoked at [define_data_as_types.py:37]() when `data_size == 1`.
* **`MakeWord()`**: Invoked at [define_data_as_types.py:39]() when `data_size == 2`.
* **`MakeDword()`**: Invoked at [define_data_as_types.py:41]() when `data_size == 4`.
* **`Warning()`**: Invoked at [define_data_as_types.py:43]() and [define_data_as_types.py:60]() for invalid parameters.

Sources: [define_data_as_types.py:33-61]()

---

# Page: make_strings.py

# make_strings.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_strings.py](make_strings.py)

</details>



## Overview & Scope
`make_strings.py` is a triage script designed to bootstrap unknown firmware databases in IDA Pro 6.95 by automatically identifying, undefining, and declaring ASCII strings within a user-specified memory range [make_strings.py:18-27](). Unlike IDA's native string analysis which may miss strings due to overlapping code/data or lack of standard termination, this script performs a linear byte sweep, validating printable ASCII characters and specific whitespace/control characters (`0x9`, `0xD`, `0xA`) before converting the sequence into a defined IDA string [make_strings.py:45-60]().

Sources: [make_strings.py:1-67]()

---

## Configuration Parameters
The script exposes two user-configurable variables at the top of the file to control string detection strictness:
* `min_length`: The minimum number of valid characters required before a sequence is considered a string (default: `5`) [make_strings.py:30]().
* `string_end`: A list of acceptable terminating bytes. By default, this is set to `[0x00]` (Null terminator) [make_strings.py:31-32]().

Sources: [make_strings.py:29-33]()

---

## Execution Flow & System Integration
The script prompts the user for a start and end address via IDA's `AskAddr()` dialog, defaulting to the binary's minimum and maximum effective addresses (`MinEA()` and `MaxEA()`) [make_strings.py:35-36](). 

The following diagram maps the high-level triage operations (Natural Language Space) to their underlying IDAPython implementation (Code Entity Space).

```mermaid
graph TD
    UserPrompt["User Address Input"] -->|AskAddr| ValidateRange["Address Validation check"]
    ValidateRange -->|MinEA / MaxEA / BADADDR| OuterLoop["Linear String Search (string_start)"]
    OuterLoop -->|Byte Inspection| CharCheck["ASCII & Control Character Filter"]
    CharCheck -->|Invalid/Terminator| ValidationCheck["Length & Termination Check"]
    ValidationCheck -->|MakeUnknown| UndefineBytes["Clear Existing Database Metadata"]
    UndefineBytes -->|MakeStr| DeclareString["Define IDA String"]

    sub-graph-code["Code Entities"]
    AskAddr["AskAddr() [make_strings.py:35]"]
    Byte["Byte() [make_strings.py:46]"]
    MakeUnknown["MakeUnknown() [make_strings.py:52]"]
    MakeStr["MakeStr() [make_strings.py:53]"]
    end
```
*Sources: [make_strings.py:35-53]()*

---

## Byte Inspection and Conversion Algorithm
The script utilizes a nested scanning mechanism. The outer loop (`string_start`) advances byte-by-byte through the address range [make_strings.py:42,64](), while the inner loop (`curr_addr`) collects contiguous candidate bytes [make_strings.py:45-49]().

```mermaid
graph TD
    Start["Start Inner Loop curr_addr"] --> FetchByte["Fetch Byte Byte(curr_addr)"]
    FetchByte --> CheckASCII{"Is Printable or 0x9, 0xD, 0xA?"}
    CheckASCII -->|Yes| IncCount["Increment num_chars & curr_addr"]
    IncCount --> Start
    CheckASCII -->|No| CheckTerm{"byte in string_end AND num_chars >= min_length?"}
    CheckTerm -->|Yes| Undefine["MakeUnknown(string_start, length)"]
    Undefine --> MakeString["MakeStr(string_start, curr_addr)"]
    MakeString --> SuccessCheck{"Success == 1?"}
    SuccessCheck -->|Yes| PrintSuccess["Log String Created & Advance string_start"]
    SuccessCheck -->|No| PrintFail["Log String Creation Failed"]
    CheckTerm -->|No| BreakInner["Break Inner Loop & Advance string_start"]
```
*Sources: [make_strings.py:42-64]()*

### Character Validation Rules
Inside the inner loop, a byte is validated as an acceptable character if:
1. It falls within the standard printable ASCII range (`0x1F < byte < 0x7F`) [make_strings.py:47]().
2. It is an approved control/whitespace character: Horizontal Tab (`0x9`), Carriage Return (`0xD`), or Line Feed (`0xA`) [make_strings.py:47]().

If an invalid byte is encountered, the inner loop checks whether the accumulated character count meets `min_length` and whether the breaking byte exists in `string_end` [make_strings.py:51](). If valid, existing code/data definitions at that location are cleared using `MakeUnknown()` with the `DOUNK_SIMPLE` flag before invoking `MakeStr()` [make_strings.py:52-53]().

Sources: [make_strings.py:42-65]()

---

# Page: Analysis & Annotation Scripts

# Analysis & Analysis & Annotation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



The Analysis and Annotation scripts in the IDAPython Embedded Toolkit are designed to extract deeper structural relationships, track operand and hardware port usages, resolve indirect memory accesses, and identify dead code within embedded firmware databases [README.md:25-32](). Operating after the initial triage phase, these scripts leverage regular expressions and IDA Pro's database APIs to build cross-references, calculate offsets, and annotate functions.

For details on architecture-agnostic execution patterns, see [Getting Started & Running Scripts](#1.1).

---

## 3.1. Memory Access Analysis

The memory analysis scripts, `find_mem_accesses.py` and `data_offset_calc.py`, focus on identifying how code interacts with memory, resolving indirect data offsets, creating data references (`add_dref`), and annotating operands using `OpAlt` [README.md:25-27](). These scripts parse disassembly listings via regular expressions tailored to target architectures, enabling automated creation of cross-references for memory-mapped I/O and global variables that IDA's automatic analysis might miss.

For details on regex configuration, `add_dref`, and exported memory maps, see [Memory Access Analysis](#3.1).

Diagram: Memory Analysis Script Architecture Mapping
```mermaid
graph TD
    A["Firmware Database"] --> B["find_mem_accesses.py"]
    A --> C["data_offset_calc.py"]
    B --> D["add_dref()"]
    C --> E["OpAlt()"]
    D --> F["Code-Data Cross References"]
    E --> G["Annotated Disassembly Offsets"]
```
Sources: `README.md:25-27`

---

## 3.2. Operand and Port Location Scanning

Scripts such as `identify_operand_locations.py` and `identify_port_use_locations.py` perform linear sweeps across specified address ranges to locate instructions referencing specific operands or hardware input/output ports [README.md:29, 31](). 

As illustrated in `identify_operand_locations.py`, the scripts prompt the user for start and end addresses using `AskAddr()` and an output file path using `AskFile()` [identify_operand_locations.py:33-37](). They iterate through instructions using `NextHead()`, check code flags via `isCode(GetFlags())`, and match instructions using compiled regular expressions like `regex_operand` before logging hits to disk [identify_operand_locations.py:41-47]().

For details on linear sweep mechanics and port scanning output formats, see [Operand and Port Location Scanning](#3.2).

Diagram: Operand Scanning Execution Flow
```mermaid
graph TD
    Start["User Script Launch"] --> Prompt["AskAddr & AskFile"]
    Prompt --> Loop["NextHead Linear Sweep"]
    Loop --> Check{"isCode()?"}
    Check -- Yes --> Match{"regex_operand.search()?"}
    Check -- No --> Loop
    Match -- Yes --> Log["Write to operand_locations.txt & Output Window"]
    Match -- No --> Loop
    Log --> Loop
```
Sources: `README.md:29, 31`, `identify_operand_locations.py:33-47`

---

## 3.3. Dead Code Labeling

The `label_funcs_with_no_xrefs.py` script automates the identification and annotation of unreferenced code within the IDA database [README.md:30](). By executing a multi-pass cross-reference (xref) cascade, the script identifies functions lacking code or data references and prepends a distinctive `noXrefs_` prefix to their function names.

For details on multi-pass xref traversal algorithms and renaming logic, see [Dead Code Labeling](#3.3).

Sources: `README.md:30`

---

# Page: Memory Access Analysis

# Memory Access Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_offset_calc.py](data_offset_calc.py)
- [find_mem_accesses.py](find_mem_accesses.py)

</details>



The "Memory Access Analysis" page details scripts designed to parse disassembled instructions, identify memory references, resolve indirect offsets against known register or variable values, establish data cross-references (`dref`), enrich IDA databases with inline comments, and export structured mapping files. The primary tools covered in this section are `find_mem_accesses.py` and `data_offset_calc.py`.

---

## 1. Direct Memory Access Identification (`find_mem_accesses.py`)

The `find_mem_accesses.py` script scans a specified code range for target memory access instructions using regular expression matching, extracts the referenced memory address, builds cross-references, queries the value at that address, and generates an exported report file.

### Processor Validation and Configuration
The script queries the current processor name from IDA's kernel information structure using `idaapi.get_inf_structure().procName` [find_mem_accesses.py:45](). It restricts execution to supported architectures, such as the `8051` architecture where absolute data moves (`movx DPTR, #addr`) are matched via regular expressions [find_mem_accesses.py:47-53]():

```python
processor_name = idaapi.get_inf_structure().procName

if processor_name == "8051":
	regex_mem_instruct = re.compile(r"mov +DPTR, #")
	operand_index = 1
else:
	raise NotImplementedError("Unsupported Processor Type")
```

Sources: [find_mem_accesses.py:37-56]()

### Execution Flow and IDA API Integration
The script prompts the user for start and output file boundaries using `AskAddr()` and `AskFile()` [find_mem_accesses.py:60-64](). It traverses instructions head-by-head using `NextHead()` [find_mem_accesses.py:88]():

1. **Instruction Disassembly Match:** Evaluates `GetDisasm(curr_addr)` against `regex_mem_instruct` [find_mem_accesses.py:71]().
2. **Operand Value Extraction:** Retrieves the target address using `GetOperandValue(curr_addr, operand_index)` [find_mem_accesses.py:73]().
3. **Data Cross-Reference (`add_dref`):** Establishes a data cross-reference from the instruction address to the target memory address using `add_dref(curr_addr, mem_addr, dr_T)` [find_mem_accesses.py:76]().
4. **Value Commenting (`MakeComm`):** Fetches a 2-byte word value from the memory address using `Word(mem_addr)` [find_mem_accesses.py:82]() and writes an inline comment via `MakeComm()` [find_mem_accesses.py:83]().
5. **Dictionary Export:** Collects all mapped memory addresses and referencing instruction addresses into `accesses_dict` [find_mem_accesses.py:66]() and writes them out to the selected file path [find_mem_accesses.py:90-94]().

Sources: [find_mem_accesses.py:60-98]()

```mermaid
graph TD
    Start["AskAddr / AskFile"] --> CheckRange["curr_addr < end_addr"]
    CheckRange --> Disasm["GetDisasm(curr_addr)"]
    Disasm --> RegexMatch{"regex_mem_instruct.match()?"}
    RegexMatch -- Yes --> GetVal["GetOperandValue(curr_addr, operand_index)"]
    GetVal --> AddRef["add_dref(curr_addr, mem_addr, dr_T)"]
    AddRef --> WordFetch["Word(mem_addr)"]
    WordFetch --> Comment["MakeComm(curr_addr, format_string)"]
    Comment --> RecordDict["accesses_dict[mem_addr].append(curr_addr)"]
    RecordDict --> Next["NextHead(curr_addr)"]
    RegexMatch -- No --> Next
    Next --> CheckRange
    CheckRange -- False --> Export["Write accesses_dict to filename"]
```
Sources: [find_mem_accesses.py:60-95]()

---

## 2. Offset Calculation and Indirect Addressing (`data_offset_calc.py`)

The `data_offset_calc.py` script resolves indirect register or variable-based offsets (such as frame-pointer relative accesses) to absolute memory addresses. It updates operand displays, generates data cross-references, and logs comments.

### Configuration and Regex Parameters
Users define the base variable string (`offset_var_str`), its known absolute address value (`offset_var_value`), and matching rules for indirect operands and immediate offsets [data_offset_calc.py:38-60]():

```python
offset_var_str = "fp"
offset_var_value = 0x808000		
reg_ex_indirect = re.compile(r"@\(-?0x[0-9A-Fa-f]{1,8}, "+ offset_var_str +"\)")
regex_immediate = re.compile(r"0x[0-9A-Fa-f]{1,8}")
new_opnd_display =  '@[0x%x]' 
reg_ex_add3 = re.compile(r"add3    \w\w, fp, #-?0x[0-9A-Fa-f]{1,8}")
```

Sources: [data_offset_calc.py:38-60]()

### Operand Parsing and Transformation Logic
The analysis loop iterates through address ranges via `NextHead()` [data_offset_calc.py:116]():
* **Operand Retrieval:** Extracts the target instruction operand using `GetOpnd(curr_addr, 1)` [data_offset_calc.py:69]().
* **Immediate Extraction:** Scans for immediate offset hex values using `re.findall(regex_immediate, operand)` [data_offset_calc.py:74]().
* **Arithmetic Resolution:** Calculates the resolved address by adding or subtracting the offset from `offset_var_value` depending on sign detection (`'-' in operand`) [data_offset_calc.py:79-82]().
* **Display Overriding (`OpAlt`):** Modifies how IDA renders the instruction operand via `OpAlt(curr_addr, 1, new_opnd_display % new_opnd)` [data_offset_calc.py:85]().
* **Data Cross-Reference (`add_dref`):** Creates an unconditional data cross-reference (`dr_T`) from the instruction to the calculated address via `add_dref(curr_addr, new_opnd, dr_T)` [data_offset_calc.py:86]().

Sources: [data_offset_calc.py:65-90]()

### Supplementary Instructions (`reg_ex_add3`)
For architectures like M32R that employ explicit addition instructions (e.g., `add3 Reg, fp, #-0x10`), an optional code path matches `reg_ex_add3` [data_offset_calc.py:97-113]() on the full disassembly line (`GetDisasm`), extracts the immediate from the third operand (`GetOpnd(curr_addr, 2)`), injects an annotation via `MakeComm()`, and generates a data cross-reference without overriding the primary operand display [data_offset_calc.py:101-111]().

Sources: [data_offset_calc.py:97-114]()

```mermaid
graph TD
    LoopStart["NextHead(curr_addr)"] --> GetOperand["GetOpnd(curr_addr, 1)"]
    GetOperand --> IndirectMatch{"reg_ex_indirect.match(operand)?"}
    IndirectMatch -- Yes --> FindImm["re.findall(regex_immediate, operand)"]
    FindImm --> CheckSign{"'-' in operand?"}
    CheckSign -- Yes --> Sub["new_opnd = offset_var_value - offset"]
    CheckSign -- No --> Add["new_opnd = offset_var_value + offset"]
    Sub --> ApplyOp["OpAlt(curr_addr, 1, new_opnd_display)"]
    Add --> ApplyOp
    ApplyOp --> MakeDRef["add_dref(curr_addr, new_opnd, dr_T)"]
    MakeDRef --> LoopStart
    IndirectMatch -- No --> Add3Check{"reg_ex_add3.match(GetDisasm)"}
    Add3Check -- Yes --> GetOp3["GetOpnd(curr_addr, 2)"]
    GetOp3 --> FindImm3["re.findall(regex_immediate)"]
    FindImm3 --> Calc3["Compute absolute address"]
    Calc3 --> MakeComm["MakeComm(curr_addr, comment)"]
    MakeComm --> MakeDRef3["add_dref(curr_addr, new_opnd, dr_T)"]
    MakeDRef3 --> LoopStart
    Add3Check -- No --> LoopStart
```
Sources: [data_offset_calc.py:65-116]()

---

# Page: Operand and Port Location Scanning

# Operand and Port Location Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)
- [identify_port_use_locations.py](identify_port_use_locations.py)

</details>



## Purpose and Scope
This section details the analysis and annotation capabilities provided by `identify_operand_locations.py` and `identify_port_use_locations.py`. These scripts perform linear sweeps across specified address ranges in an IDA Pro database to locate specific instruction operands or CPU hardware port references. They enable rapid identification of variable accesses and hardware interaction points across various embedded architectures, outputting findings to text files and optionally annotating the database.

Sources: `README.md:29-31`, `identify_operand_locations.py:18-21`, `identify_port_use_locations.py:18-20`

---

## Operand Location Scanning (`identify_operand_locations.py`)

The `identify_operand_locations.py` script scans an address range for instructions matching a user-defined operand regular expression (`regex_operand`). 

### Key Functions and Control Flow
1. **User Prompting**: The script initializes by requesting the analysis bounds (`start_addr`, `end_addr`) via `AskAddr()` and prompts for an output destination via `AskFile()` [identify_operand_locations.py:33-37]().
2. **Linear Sweep**: It traverses the database starting at `start_addr` up to `end_addr`, advancing via `NextHead(curr_addr)` [identify_operand_locations.py:39-47]().
3. **Instruction Validation**: At each head, it checks `isCode(GetFlags(curr_addr))` to ensure the target address contains valid instructions rather than undefined data [identify_operand_locations.py:42]().
4. **Disassembly & Regex Matching**: It retrieves the instruction text using `GetDisasm(curr_addr)` and evaluates it against `regex_operand.search(instruct)` [identify_operand_locations.py:43-44]().
5. **Output**: Matching instructions are printed to the IDA output console and appended to the target text file with their hexadecimal addresses [identify_operand_locations.py:45-46]().

```mermaid
graph TD
    Start["Start Script"] --> Prompt["AskAddr and AskFile"]
    Prompt --> Init["Set curr_addr = start_addr"]
    Init --> CheckBounds{"curr_addr < end_addr?"}
    CheckBounds -- Yes --> IsCode{"isCode(GetFlags(curr_addr))?"}
    CheckBounds -- No --> End["Close File & Exit"]
    IsCode -- Yes --> GetDis["instruct = GetDisasm(curr_addr)"]
    IsCode -- No --> Next["curr_addr = NextHead(curr_addr)"]
    GetDis --> Match{"regex_operand.search(instruct)?"}
    Match -- Yes --> Write["Write to out_file and Print"]
    Match -- No --> Next
    Write --> Next
    Next --> CheckBounds
```
*Figure 1: Control flow and data processing for `identify_operand_locations.py`.*

Sources: `identify_operand_locations.py:31-47`

---

## Port Use Location Scanning (`identify_port_use_locations.py`)

The `identify_port_use_locations.py` script searches code references for CPU hardware port access using architecture-specific regular expressions (`regex_pinref`) [identify_port_use_locations.py:29-41]().

### Port Regex Configuration
Different architectures map hardware ports differently within their assembly syntax. The script provides predefined patterns for architectures such as PIC18 and 8051 variants [identify_port_use_locations.py:29-41]().

### Function Renaming Logic
In addition to logging port references to a text file, `identify_port_use_locations.py` offers an optional interactive prompt (`AskYN`) to prepend descriptive naming tags to functions interacting with hardware ports [identify_port_use_locations.py:51]().

1. **Detection**: When an instruction matches `regex_pinref.search(instruct)`, the script checks if renaming is enabled (`change_func_nm == 1`) [identify_port_use_locations.py:60-63]().
2. **Function Resolution**: It determines the parent function start address using `GetFunctionAttr(curr_addr, FUNCATTR_START)` [identify_port_use_locations.py:64]().
3. **Name Inspection**: It retrieves the current function name via `GetFunctionName(curr_addr)` and verifies it does not already start with the `"pin"` prefix [identify_port_use_locations.py:66-67]().
4. **Renaming**: It extracts the port identifier using `regex_pinref.findall(instruct)`, constructs a composite name (`pin<Port>Used_<OriginalName>`), and renames the function via `MakeName(func_start_addr, name)` [identify_port_use_locations.py:68-70]().

```mermaid
graph TD
    Start["Start Port Scan"] --> PromptUser["AskAddr, AskFile, AskYN"]
    PromptUser --> LoopInit["curr_addr = start_addr"]
    LoopInit --> Cond{"curr_addr < end_addr?"}
    Cond -- Yes --> CheckCode{"isCode(GetFlags(curr_addr))?"}
    Cond -- No --> Finish["Exit"]
    CheckCode -- Yes --> GetText["instruct = GetDisasm(curr_addr)"]
    CheckCode -- No --> Advance["curr_addr = NextHead(curr_addr)"]
    GetText --> PinMatch{"regex_pinref.search(instruct)?"}
    PinMatch -- Yes --> Log["Write and Print Instruction"]
    PinMatch -- No --> Advance
    Log --> RenameCheck{"change_func_nm == 1?"}
    RenameCheck -- Yes --> GetFunc["func_start_addr = GetFunctionAttr(curr_addr, FUNCATTR_START)"]
    RenameCheck -- No --> Advance
    GetFunc --> ValidFunc{"func_start_addr != BADADDR?"}
    ValidFunc -- Yes --> CheckName["curr_name = GetFunctionName(curr_addr)"]
    ValidFunc -- No --> Advance
    CheckName --> NotPrefixed{"not curr_name.startswith('pin')?"}
    NotPrefixed -- Yes --> MakeNewName["name = 'pin' + port_nums[0] + 'Used_' + curr_name"]
    NotPrefixed -- No --> Advance
    MakeNewName --> ApplyName["MakeName(func_start_addr, name)"]
    ApplyName --> Advance
    Advance --> Cond
```
*Figure 2: Execution pipeline of `identify_port_use_locations.py` including function renaming logic.*

Sources: `identify_port_use_locations.py:45-71`

---

# Page: Dead Code Labeling

# Dead Code Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [label_funcs_with_no_xrefs.py](label_funcs_with_no_xrefs.py)

</details>



## Purpose and Scope

Section 3.3 covers dead code analysis and labeling via `label_funcs_with_no_xrefs.py`. In embedded firmware analysis, many functions may remain unreferenced due to compiler artifacts, unused feature sets, or isolated stubs. This script automates the identification of such "dead code" by performing a multi-pass cross-reference (xref) cascade. It flags functions lacking valid incoming code references—as well as functions whose only callers are themselves dead—by prepending the `noXrefs_` prefix to their identifiers.

Sources: [label_funcs_with_no_xrefs.py:18-24]()

---

## Configuration and User Inputs

Before executing the analysis, the script initializes a set of exceptions and prompts the user for an address range.

### User-Defined Exceptions (`ignore_addrs`)
Certain functions—such as hardware reset vectors, interrupt service routines (ISRs), or unreferenced entry points—naturally lack incoming cross-references within static code analysis but are active components of the firmware. These are specified in the `ignore_addrs` tuple:

```python
ignore_addrs = (0x0, 0x8, 0x18)
```
Functions residing at these addresses are bypassed during the dead code evaluation.

### Address Range Prompting
The script requests a start and end address via IDA Pro's `AskAddr` API, defaulting to the binary's minimum and maximum effective addresses (`MinEA()` and `MaxEA()`):

```python
start_addr = AskAddr(MinEA(), "Please enter the starting address for the functions to be examined.")
end_addr = AskAddr(MaxEA(), "Please enter the ending address for the functions to be examined.")
```

Sources: [label_funcs_with_no_xrefs.py:33-48]()

---

## Multi-Pass Xref Cascade Algorithm

The core mechanism relies on an iterative multi-pass validation loop. Because marking a function as dead (`noXrefs_`) can subsequently render its callers orphan functions (if those callers were only referenced by the newly-labeled dead function), the script loops until a complete pass identifies zero new dead code candidates.

### Diagram: Multi-Pass Execution Flow

```mermaid
graph TD
    Start["StartScript"] --> GetRange["AskAddrStartAndEnd"]
    GetRange --> InitAddr["GetFunctionAttrOrNextFunction"]
    InitAddr --> LoopStart{"curr_addr < end_addr"}
    
    LoopStart -->|Yes| CheckIgnore{"curr_addr in ignore_addrs or starts with noXrefs_?"}
    LoopStart -->|No| CheckCascade{"new_noXrefs_found == True?"}
    
    CheckIgnore -->|Yes| NextFunc["curr_addr = NextFunction"]
    CheckIgnore -->|No| InspectXrefs["xrefs = XrefsTo(curr_addr)"]
    
    InspectXrefs --> IterateXrefs{"Has caller without noXrefs_ prefix?"}
    IterateXrefs -->|Yes| HasValid["has_valid_xref = True"]
    IterateXrefs -->|No| NoValid["has_valid_xref = False"]
    
    HasValid --> NextFunc
    NoValid --> MarkDead["new_noXrefs_found = True & addPrefixToFunctionName"]
    MarkDead --> NextFunc
    
    NextFunc --> CheckBoundary{"curr_addr == BADADDR or >= end_addr"}
    CheckBoundary -->|No| LoopStart
    CheckBoundary -->|Yes| CheckCascade
    
    CheckCascade -->|Yes| ResetPass["curr_addr = start_addr & new_noXrefs_found = False"]
    CheckCascade -->|No| End["Finished"]
    
    ResetPass --> LoopStart
```
*Sources: [label_funcs_with_no_xrefs.py:47-81]()*

---

## Key Functions and Implementation Details

The script defines utility routines to inspect xref structures and rename functions in the IDA database.

### Function: `addPrefixToFunctionName`
```python
def addPrefixToFunctionName(prefix, functionAddr):
	name = GetFunctionName(curr_addr)
	if (name and not name.startswith(prefix)):
		name = prefix + name
		print ("[label_funcs_with_no_xrefs.py] Function 0x%x Name: " % curr_addr) + name
		MakeName(curr_addr, name)
```
This helper checks the existing name of the function at `curr_addr`, verifies that it does not already possess the target `prefix`, constructs the modified identifier string, logs the modification, and commits it to the IDA database via `MakeName()`.

Sources: [label_funcs_with_no_xrefs.py:40-45]()

### Diagram: Code Entity Space Mapping for Xref Validation

```mermaid
graph LR
    subgraph "Code Entity Space"
        CA["curr_addr"]
        IA["ignore_addrs"]
        XT["XrefsTo(curr_addr)"]
        GN["GetFunctionName(curr_addr)"]
        APF["addPrefixToFunctionName(prefix, functionAddr)"]
        MN["MakeName(curr_addr, name)"]
    end

    subgraph "Evaluation Logic"
        CheckPass["Validate Xrefs & Cascade Loop"]
    end

    IA -->|Filter| CA
    CA --> XT
    XT --> GN
    GN --> CheckPass
    CheckPass -->|No Valid Xrefs| APF
    APF --> MN
```
*Sources: [label_funcs_with_no_xrefs.py:37-74]()*

---

## Execution Summary

When executed successfully within the designated address window, the script outputs status logs indicating each renamed function:
- Iteration updates when new dead code relationships are discovered.
- Final completion notice once a stable pass finishes without identifying additional unreferenced routines.

Sources: [label_funcs_with_no_xrefs.py:50-81]()

---

# Page: Android Native Code Tooling

# Android Native Code Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/README.md](Android/README.md)

</details>



The Android native code tooling provided in the `Android/` directory focuses on assisting reverse engineers in analyzing compiled native libraries (`.so` files) within Android applications [Android/README.md:1-7](). These tools address two primary challenges in Android native reverse engineering: resolving indirect Java Native Interface (`JNIEnv`) function pointers and unpacking/decrypting strings from anti-analysis wrappers like the WeddingCake protection framework [Android/README.md:6-26]().

For detailed implementations and instructions, refer to the child pages:
- [JNI Translation (jni_translate.py)](#4.1)
- [WeddingCake Unpacking](#4.2)
- [WeddingCake Anti-Analysis Checks](#4.3)

---

## Android Native Tooling Architecture

```mermaid
graph TD
    A["AndroidNativeLibrary"] --> B["jni_translate.py"]
    A --> C["WeddingCake_decrypt.py"]
    C --> D["WeddingCake_sysprops.txt"]
    
    B --> E["JNIEnvOffsetLookup"]
    C --> F["StringDecryption"]
    D --> G["SystemPropertyChecks"]

    sub-topic1[Android/README.md:1-40]
```
**Sources:** `Android/README.md:1-40`

---

## 4.1. JNI Translation (`jni_translate.py`)

Android applications utilize the Java Native Interface (JNI) to allow compiled C/C++ native libraries to interact with Java and Kotlin runtime components [Android/README.md:6-7](). Every JNI function receives a `JNIEnv` pointer as its first argument [Android/README.md:7-8](). Because `JNIEnv` is structured as a table of function pointers, native code frequently accesses these functions via indirect offset lookups rather than direct symbol calls [Android/README.md:8-9]().

The `jni_translate.py` script automates the identification of these patterns in ARM binaries, tracking register states to resolve offsets (such as `0x1C4` for `GetStaticMethodID`) and injecting descriptive comments into the IDA Pro database [Android/README.md:9-19]().

For a complete breakdown of stateful ARM register tracking and offset table parsing, see [JNI Translation (jni_translate.py)](#4.1).

**Sources:** `Android/README.md:6-20`

---

## 4.2. WeddingCake Unpacking (`WeddingCake_decrypt.py`)

The WeddingCake framework is an Android native anti-analysis wrapper designed to impede reverse engineering through obfuscation and encrypted payloads [Android/README.md:21-26](). 

The `WeddingCake_decrypt.py` IDAPython script targets packed ARM32 ELF binaries to automatically locate, decrypt, and overwrite encrypted strings directly within the IDA database [Android/README.md:27-30](). Execution of this script requires that the `JNI_OnLoad` function is properly defined and exported within the IDA Pro database to serve as an execution anchor [Android/README.md:30-32]().

```mermaid
graph LR
    sub-topic2["Execution Flow"]
    H["PackedARM32ELF"] --> I["JNI_OnLoadAnchor"]
    I --> J["WeddingCake_decrypt.py"]
    J --> K["DecryptStrings"]
    K --> L["PatchIDADatabase"]
```
**Sources:** `Android/README.md:21-33`

For detailed unpacking algorithms and database patching routines, see [WeddingCake Unpacking](#4.2).

**Sources:** `Android/README.md:21-33`

---

## 4.3. WeddingCake Anti-Analysis Checks (`WeddingCake_sysprops.txt`)

As part of its protective wrapper behavior, WeddingCake performs extensive environmental checks to detect emulators, debuggers, and analysis frameworks [Android/README.md:21-26](). 

The `WeddingCake_sysprops.txt` reference file catalogs all system properties queried by the wrapper alongside the specific values that trigger an immediate application termination [Android/README.md:34-36]().

For the complete property reference list and detection mechanisms, see [WeddingCake Anti-Analysis Checks](#4.3).

**Sources:** `Android/README.md:34-36`

---

# Page: JNI Translation (jni_translate.py)

# JNI Translation (jni_translate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/README.md](Android/README.md)
- [Android/jni_translate.py](Android/jni_translate.py)

</details>



## Purpose and Scope

Android applications frequently incorporate native libraries written in C or C++ that communicate with the runtime via the Java Native Interface (JNI) [Android/README.md:3-7](). Every JNI function accepts a `JNIEnv*` pointer as its first parameter, which serves as a pointer to a function pointer table providing access to runtime services [Android/README.md:7](). 

Because native code resolves these capabilities via indirect offset accesses against `JNIEnv*` (e.g., retrieving `GetStaticMethodId` at offset `0x1C4`), raw disassemblies can be difficult to interpret manually [Android/README.md:7-17](). The `jni_translate.py` script parses ARM disassembly within IDA Pro, tracks register states to compute cumulative table offsets, and injects readable function name comments into the database [Android/README.md:9-19](), [Android/jni_translate.py:1-2]().

Sources: [Android/README.md:1-39](), [Android/jni_translate.py:1-22]().

---

## Stateful ARM Register Tracking Architecture

To resolve indirect JNI table lookups, `jni_translate.py` maintains state across instruction streams using global tracking dictionaries [Android/jni_translate.py:10-18](). 

### Key State Variables
- `regs_offsets`: A dictionary mapping register names (e.g., `"R4"`) to their current integer offset value [Android/jni_translate.py:11]().
- `regs_loads`: A dictionary tracking boolean flags indicating whether a given register currently holds the base `JNIEnv` pointer [Android/jni_translate.py:12]().
- `min_func_len`: Minimum instruction boundary check (`0x8` bytes) for valid JNI-accessing functions [Android/jni_translate.py:17]().
- `jnienv`: Dictionary storing known JNIEnv function offsets and their corresponding string names [Android/jni_translate.py:18]().

```mermaid
title "Natural Language Space to Code Entity Space: JNI Tracking Pipeline"

graph TD
    A["Disassembly Instruction Text"] --> B["remove_comment_from_disasm"]
    B --> C{Regex Matcher}
    C -->|REGEX_LDR_JNIE| D["match_ldr_jnie"]
    C -->|REGEX_OPT_ADD| E["match_opt_adds"]
    C -->|REGEX_LDR_MTD1/4| F["match_ldr_mtd1_and_4"]
    C -->|REGEX_LDR_MTD2| G["match_ldr_mtd2"]
    
    D --> H["regs_loads['R0'] = True\nregs_offsets['R0'] = 0"]
    E --> I["regs_offsets['R3'] = offset"]
    F --> J["regs_offsets['dest'] = base + offset"]
    G --> K["Indirect Register Offset Resolution"]
    
    H --> L["Stateful Register Dictionaries\nregs_offsets & regs_loads"]
    I --> L
    J --> L
    K --> L
    L --> M["IDA Disassembly Comment Injection"]
```

Sources: [Android/README.md:9-19](), [Android/jni_translate.py:10-46]().

---

## Regular Expression Profiling and Instruction Matchers

The script employs a comprehensive suite of regular expressions to categorize ARM instructions [Android/jni_translate.py:24-46]() and specific helper functions to update the register states [Android/jni_translate.py:63-218]().

### Instruction Regex Patterns
- `REGEX_PUSH` / `REGEX_POP`: Identifies stack frame boundary instructions [Android/jni_translate.py:24-46]().
- `REGEX_LDR_JNIE`: Matches base pointer loads such as `LDR R4, [R0]` [Android/jni_translate.py:25-26]().
- `REGEX_OPT_ADD` / `REGEX_OPT_MOV`: Captures immediate additions (`ADDS`) and moves (`MOVS`) loading offsets [Android/jni_translate.py:27-30]().
- `REGEX_LDR_MTD1`, `REGEX_LDR_MTD4`, `REGEX_LDR_MTD2`, `REGEX_LDR_MTD3`: Identifies index-based and offset-based method table dereferences [Android/jni_translate.py:35-42]().
- `REGEX_BLX`: Tracks branch-with-link-register calls (`BLX`) [Android/jni_translate.py:43-44]().

```mermaid
title "Instruction Processing Control Flow"

graph TD
    S["Input Instruction Disassembly"] --> T{"match_ldr_jnie"}
    T -->|True| U["Initialize JNIEnv Base Offset (0)"]
    T -->|False| V{"match_opt_adds"}
    V -->|True| W["Update Offset in regs_offsets"]
    V -->|False| X{"match_ldr_mtd1_and_4"}
    X -->|True| Y["Accumulate Method Table Offset"]
    X -->|False| Z["Process MOV, LSL, BLX, or POP"]
```

Sources: [Android/jni_translate.py:24-218]().

---

## Helper Function Reference

| Function Name | File & Line Range | Role |
| --- | --- | --- |
| `remove_comment_from_disasm` | `[Android/jni_translate.py:49-60]()` | Strips existing comments from disassembly strings prior to regex matching. |
| `match_ldr_jnie` | `[Android/jni_translate.py:63-91]()` | Processes instructions loading the base `JNIEnv` pointer table. |
| `match_opt_adds` | `[Android/jni_translate.py:93-127]()` | Handles immediate additions and moves updating offset registers. |
| `match_mov` | `[Android/jni_translate.py:129-150]()` | Propagates offset and load state across register-to-register moves (`MOV`). |
| `match_lsl` | `[Android/jni_translate.py:151-175]()` | Computes logical shift left operations on offset multipliers (`LSLS`). |
| `match_ldr_mtd1_and_4` | `[Android/jni_translate.py:177-207]()` | Parses immediate offset method loads and accumulates total structure offsets. |
| `match_ldr_mtd2` | `[Android/jni_translate.py:209-218]()` | Handles register-indexed method table dereferences. |

Sources: [Android/jni_translate.py:49-218]().

---

# Page: WeddingCake Unpacking

# WeddingCake Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/WeddingCake_decrypt.py](Android/WeddingCake_decrypt.py)

</details>



## Purpose and Scope

This page details the implementation and operational mechanics of the `Android/WeddingCake_decrypt.py` script [Android/WeddingCake_decrypt.py:1-10](). The script is designed to automate the unpacking and decryption of ARM 32-bit Android native libraries packed under the "WEDDINGCAKE" packer scheme [Android/WeddingCake_decrypt.py:1-3](). It locates the entry point via `JNI_OnLoad` anchoring, resolves the decryption subroutine through cross-reference and disassembly analysis, and executes a custom decryption routine to restore the original library text and data sections within an IDA Pro database session.

Sources: [Android/WeddingCake_decrypt.py:1-10]()

---

## 1. Anchoring and Decryption Subroutine Discovery

Before any unpacking can occur, `Android/WeddingCake_decrypt.py` must locate the decryption routine within the binary. It anchors its search using the standard JNI export `JNI_OnLoad` [Android/WeddingCake_decrypt.py:6-7](). 

The `find_decrypt_sub()` function [Android/WeddingCake_decrypt.py:26-49]() performs this process:
1. It queries the database export table using `Entries()` to find the address where `JNI_OnLoad` is defined and exported [Android/WeddingCake_decrypt.py:28-34]().
2. It advances past the prologue of `JNI_OnLoad` (`+ 0xD0`) and iterates through instructions using `NextHead()` and `GetDisasm()` [Android/WeddingCake_decrypt.py:39-42]().
3. It identifies branch-with-link (`BL`) instructions pointing to candidate subroutines [Android/WeddingCake_decrypt.py:43-44]().
4. It validates candidate subroutines by checking if their cross-reference count (`XrefsTo()`) exceeds 5, designating the target as `decrypt_sub_addr` [Android/WeddingCake_decrypt.py:45-48]().

```mermaid
graph TD
    A["Entries"] --> B["find_decrypt_sub"]
    B --> C["JNI_OnLoad Addr Location"]
    C --> D["NextHead/GetDisasm Iteration"]
    D --> E["BL Instruction Match"]
    E --> F["XrefsTo Check > 5"]
    F --> G["decrypt_sub_addr Resolved"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
    end
```
Sources: [Android/WeddingCake_decrypt.py:26-49]()

---

## 2. Decryption Algorithm Implementation

Once the decryption routine is isolated, the toolkit simulates or executes the custom decryption algorithm. The core routine resides in `decrypt()` [Android/WeddingCake_decrypt.py:79-178](), supported by helper math functions `arith_shift_rt()` [Android/WeddingCake_decrypt.py:53-62]() and `signed_ble()` [Android/WeddingCake_decrypt.py:66-75]().

### Mathematical Helpers
* **`arith_shift_rt(num, shifts)`**: Performs an arithmetic right shift on `num` by `shifts` bits while preserving the sign bit across negative values [Android/WeddingCake_decrypt.py:53-62]().
* **`signed_ble(left_reg, right_reg)`**: Evaluates signed "Branch if Less than or Equal" logic across positive and negative register states [Android/WeddingCake_decrypt.py:66-75]().

### Decryption Routine (`decrypt`)
The `decrypt` function processes encrypted byte arrays (`array`, `array_len`, `array_0To255`, `array_0x400`) [Android/WeddingCake_decrypt.py:79-178]():
* It validates input buffer lengths and constraints [Android/WeddingCake_decrypt.py:80-85]().
* It executes a multi-stage decoding loop inspecting bitwise flags (`reg_6 & 0x80`), shifting sliding windows, and updating index offsets [Android/WeddingCake_decrypt.py:92-124]().
* It performs transformation passes utilizing lookup tables (`array_0x400`, `array_0To255`) and modulo arithmetic against `last_byte` to reverse the packer's substitution and transposition ciphers [Android/WeddingCake_decrypt.py:147-178]().

```mermaid
graph TD
    Start["decrypt"] --> Validate["Length & Null Checks"]
    Validate --> BitLoop["Bitwise Flag Extraction Loop"]
    BitLoop --> ShiftEval["arith_shift_rt & signed_ble Evaluation"]
    ShiftEval --> Transform["Substitution Table Lookup array_0x400"]
    Transform --> WriteBack["Decrypted Buffer Finalization"]

    subgraph "Code Entity Space"
        Start
        Validate
        BitLoop
        ShiftEval
        Transform
        WriteBack
    end
```
Sources: [Android/WeddingCake_decrypt.py:53-178]()

---

## 3. Database State and Backup Handling

The unpacking workflow interacts directly with the IDA Pro database session. 
* A constant path `DATABASE_BACKUP = "decrypted_database_bkup.idb"` is defined to store a safe recovery checkpoint before destructive patching [Android/WeddingCake_decrypt.py:16]().
* Arrays targeted for decryption (`arrays_to_dec`) and calculated lengths (`saved_lens`) are tracked dynamically during analysis before writing the cleartext bytes back into the database segments [Android/WeddingCake_decrypt.py:19-21]().

Sources: [Android/WeddingCake_decrypt.py:12-22]()

---

# Page: WeddingCake Anti-Analysis Checks

# WeddingCake Anti-Analysis Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/WeddingCake_sysprops.txt](Android/WeddingCake_sysprops.txt)

</details>



## Purpose and Scope

This page documents the anti-analysis and emulator detection reference dataset stored in `Android/WeddingCake_sysprops.txt` [Android/WeddingCake_sysprops.txt:1-38](). The WeddingCake packing framework utilizes these system property queries to identify execution within sandboxed analysis environments, Android emulators (such as VirtualBox, Genymotion, Goldfish, and Ranchu), and cloud-based debugging infrastructure (such as Google Cloud Engine). When any of these properties match the predefined triggering values, the sample aborts execution.

Sources: [Android/WeddingCake_sysprops.txt:1-38]()

---

## Anti-Analysis Property Categories

The reference file `Android/WeddingCake_sysprops.txt` categorizes checks into four primary vectors: active monitoring services, virtualization hardware flags, device/product build fingerprints, and debugging/factory test configurations.

```mermaid
graph TD
    Root["WeddingCake_sysprops.txt"] --> Services["init.svc.* Service Monitors"]
    Root --> Hardware["Hardware & Virtualization"]
    Root --> Build["Product & Build Fingerprints"]
    Root --> Testing["Debug & Factory Flags"]

    Services --> S1["gce_fs_monitor (running)"]
    Services --> S2["dempeventlog / dumpipclog (running)"]
    Services --> S3["dumplogcat / filemon (running)"]

    Hardware --> H1["gce_x86 (GCE/Virtual Device)"]
    Hardware --> H2["vbox86 (VirtualBox)"]
    Hardware --> H3["goldfish / ranchu (Android Emulator)"]

    Build --> B1["Google SDK & Product Strings"]
    Build --> B2["Genymotion Manufacturer"]
    Build --> B3["Droid4x Device Profiles"]

    Testing --> T1["ro.boot.selinux (disable)"]
    Testing --> T2["ro.factorytest (true/1/y)"]
    Testing --> T3["ro.kernel.android.checkjni (true/1/y)"]
```

Sources: [Android/WeddingCake_sysprops.txt:1-38]()

---

## Detailed Check Reference

### 1. Service Monitors (`init.svc.*`)
WeddingCake checks whether specific monitoring or logging daemons are actively running in the Android service registry. If these system services are detected as `running`, the environment is flagged as an analysis sandbox or debug harness [Android/WeddingCake_sysprops.txt:2-7]().

| System Property Checked | Trigger Value | Description |
| :--- | :--- | :--- |
| `init.svc.gce_fs_monitor` | `running` | Google Cloud Engine file system monitor [Android/WeddingCake_sysprops.txt:2-2]() |
| `init.svc.dempeventlog` | `running` | Event logging service [Android/WeddingCake_sysprops.txt:3-3]() |
| `init.svc.dumpipclog` | `running` | IPC communication logging service [Android/WeddingCake_sysprops.txt:4-4]() |
| `init.svc.dumplogcat` | `running` | Logcat capture service [Android/WeddingCake_sysprops.txt:5-5]() |
| `init.svc.dumplogcat-efs` | `running` | Encrypted file system logcat capture [Android/WeddingCake_sysprops.txt:6-6]() |
| `init.svc.filemon` | `running` | File system monitoring daemon [Android/WeddingCake_sysprops.txt:7-7]() |

Sources: [Android/WeddingCake_sysprops.txt:2-7]()

### 2. Hardware and Virtualization Identifiers
These properties inspect the underlying platform hardware configuration to detect common hypervisors, standard Android emulator BSPs, and cloud virtualization layers [Android/WeddingCake_sysprops.txt:8-11,15-18,32-37]().

| System Property Checked | Trigger Value | Target Emulator / Environment |
| :--- | :--- | :--- |
| `ro.hardware.virtual_device` | `gce_x86` | Google Cloud Engine x86 virtual device [Android/WeddingCake_sysprops.txt:8-8]() |
| `ro.kernel.androidboot.hardware` | `gce_x86` | GCE kernel boot parameter [Android/WeddingCake_sysprops.txt:9-9]() |
| `ro.boot.hardware` | `gce_x86` | GCE bootloader hardware tag [Android/WeddingCake_sysprops.txt:11-11]() |
| `ro.boot.selinux` | `disable` | Disabled SELinux enforcement policy [Android/WeddingCake_sysprops.txt:12-12]() |
| `ro.hardware.virtual_device` | `vbox86` | VirtualBox x86 virtual device [Android/WeddingCake_sysprops.txt:15-15]() |
| `ro.kernel.androidboot.hardware` | `vbox86` | VirtualBox kernel boot parameter [Android/WeddingCake_sysprops.txt:16-16]() |
| `ro.hardware` | `vbox86` | VirtualBox hardware identifier [Android/WeddingCake_sysprops.txt:17-17]() |
| `ro.boot.hardware` | `vbox86` | VirtualBox bootloader hardware tag [Android/WeddingCake_sysprops.txt:18-18]() |
| `ro.kernel.androidboot.hardware` | `goldfish` | Legacy Android emulator (`goldfish`) [Android/WeddingCake_sysprops.txt:32-32]() |
| `ro.hardware` | `goldfish` | Legacy emulator hardware tag [Android/WeddingCake_sysprops.txt:33-33]() |
| `ro.boot.hardware` | `goldfish` | Legacy emulator bootloader tag [Android/WeddingCake_sysprops.txt:34-34]() |
| `ro.hardware.audio.primary` | `goldfish` | Emulator audio driver indicator [Android/WeddingCake_sysprops.txt:35-35]() |
| `ro.kernel.androidboot.hardware` | `ranchu` | Modern QEMU 2+ Android emulator (`ranchu`) [Android/WeddingCake_sysprops.txt:36-36]() |
| `ro.hardware` | `ranchu` | Modern emulator hardware tag [Android/WeddingCake_sysprops.txt:37-37]() |
| `ro.boot.hardware` | `ranchu` | Modern emulator bootloader tag [Android/WeddingCake_sysprops.txt:38-38]() |

Sources: [Android/WeddingCake_sysprops.txt:8-18,32-38]()

### 3. Product, Brand, and Manufacturer Fingerprints
WeddingCake checks build-time properties that identify standard Android Open Source Project (AOSP) build configurations, SDK simulator targets, and third-party emulators like Genymotion and Droid4x [Android/WeddingCake_sysprops.txt:19-31]().

| System Property Checked | Trigger Value | Target Build / Emulator |
| :--- | :--- | :--- |
| `ro.build.product` | `google_sdk` | Google SDK Simulator [Android/WeddingCake_sysprops.txt:19-19]() |
| `ro.build.product` | `Droid4x` | Droid4x Emulator [Android/WeddingCake_sysprops.txt:20-20]() |
| `ro.build.product` | `sdk_x86` | x86 SDK Build [Android/WeddingCake_sysprops.txt:21-21]() |
| `ro.build.product` | `sdk_google` | Google APIs SDK Build [Android/WeddingCake_sysprops.txt:22-22]() |
| `ro.build.product` | `vbox86p` | VirtualBox AOSP Product Profile [Android/WeddingCake_sysprops.txt:23-23]() |
| `ro.product.manufacturer` | `Genymotion` | Genymotion Virtual Device [Android/WeddingCake_sysprops.txt:24-24]() |
| `ro.product.brand` | `generic` / `generic_x86` | Generic AOSP Build [Android/WeddingCake_sysprops.txt:25-26]() |
| `ro.product.device` | `generic` / `generic_x86` / `generic_x86_x64` | Generic AOSP Device Target [Android/WeddingCake_sysprops.txt:27-29]() |
| `ro.product.device` | `Droid4x` | Droid4x Device Target [Android/WeddingCake_sysprops.txt:30-30]() |
| `ro.product.device` | `vbox86p` | VirtualBox Device Target [Android/WeddingCake_sysprops.txt:31-31]() |

Sources: [Android/WeddingCake_sysprops.txt:19-31]()

### 4. Debugging and Testing Flags
Testing indicators flag factory environments, diagnostic boot modes, and developer instrumentation [Android/WeddingCake_sysprops.txt:12-14]().

| System Property Checked | Trigger Value | Description |
| :--- | :--- | :--- |
| `ro.boot.selinux` | `disable` | Permissive/Disabled SELinux state [Android/WeddingCake_sysprops.txt:12-12]() |
| `ro.factorytest` | `true` OR `1` OR `y` | Factory test mode enabled [Android/WeddingCake_sysprops.txt:13-13]() |
| `ro.kernel.android.checkjni` | `true` OR `1` OR `y` | JNI checking instrumentation enabled [Android/WeddingCake_sysprops.txt:14-14]() |

Sources: [Android/WeddingCake_sysprops.txt:12-14]()

---

## Execution Evaluation Logic

The following diagram details the evaluation flow executed by the unpacked binary when referencing property check lists such as `WeddingCake_sysprops.txt` [Android/WeddingCake_sysprops.txt:1-38]().

```mermaid
graph TD
    Start["InitializePropertyCheck"] --> ReadList["LoadPropertyTargetList"]
    ReadList --> LoopProps{"MoreProperties?"}
    LoopProps -->|Yes| GetProp["__system_property_get"]
    GetProp --> CompareVal{"ValueMatchesTrigger?"}
    CompareVal -->|Yes| ExitRoutine["TriggerExit_TerminateProcess"]
    CompareVal -->|No| LoopProps
    LoopProps -->|No| Success["ProceedExecution"]
```

Sources: [Android/WeddingCake_sysprops.txt:1-38]()

---

# Page: Presentations & References

# Presentations & References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presentations/DerbyCon2017.IDAPythonPresentation.pdf](presentations/DerbyCon2017.IDAPythonPresentation.pdf)
- [presentations/RECON2017.LifeChanginMagicIDAPython.pdf](presentations/RECON2017.LifeChanginMagicIDAPython.pdf)

</details>



The purpose of this section is to document the conference slide decks, presentations, and visual assets that provide background material, architectural rationale, and practical demonstrations of the IDAPython Embedded Toolkit. These resources contextualize the automation patterns and heuristics implemented throughout the repository.

For detailed breakdowns of individual presentations and graphical assets, see the child pages:
- [Conference Talks](#5.1)
- [Images & Documentation Assets](#5.2)

---

## 5.1 Conference Talks

The toolkit's design and utility were presented at prominent security conferences, specifically RECON 2017 and DerbyCon 2017. These presentations outline the challenges of reverse engineering embedded firmware and custom architectures without vendor-supplied symbol files or loader modules, demonstrating how IDAPython scripts bridge the gap.

- **RECON 2017 Deck**: Located at `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-10` [presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-10](), this presentation ("The Life-Changing Magic of IDAPython") covers large-scale firmware automation and heuristic triage strategies.
- **DerbyCon 2017 Deck**: Located at `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-10` [presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-10](), this talk focuses on practical IDAPython scripts for embedded device assessments.

For details, see [Conference Talks](#5.1).

Sources: `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-10` [], `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-10` []

---

## 5.2 Images & Documentation Assets

The repository includes visual documentation assets, such as screenshots illustrating IDA Pro configuration steps and processor module setups. These graphics support README files and guide users through initial database setup before running scripts like `define_code_functions.py` or processor-agnostic analysis modules.

- **Processor Configuration Asset**: References `images/getProcessorScreenShot.png`, which illustrates the IDA Pro processor selection dialog used during firmware ingestion.

For details, see [Images & Documentation Assets](#5.2).

Sources: `images/getProcessorScreenShot.png` []

---

## Reference Architecture Mapping

The following diagram maps the conceptual presentation topics and documentation assets to their corresponding repository artifacts and underlying implementation spaces.

```mermaid
graph TD
    A["NaturalLanguagePresentation"] --> B["RECON2017Deck"]
    A --> C["DerbyCon2017Deck"]
    D["DocumentationAsset"] --> E["ProcessorScreenShot"]
    
    B --> F["presentations/RECON2017.LifeChanginMagicIDAPython.pdf"]
    C --> G["presentations/DerbyCon2017.IDAPythonPresentation.pdf"]
    E --> H["images/getProcessorScreenShot.png"]
    
    F --> I["ArchitectureAgnosticAutomation"]
    G --> J["FirmwareTriageScripts"]
    H --> K["IDAProInitialization"]
```
Sources: `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-10` [], `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-10` [], `images/getProcessorScreenShot.png` []

---

# Page: Conference Talks

# Conference Talks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presentations/DerbyCon2017.IDAPythonPresentation.pdf](presentations/DerbyCon2017.IDAPythonPresentation.pdf)
- [presentations/RECON2017.LifeChanginMagicIDAPython.pdf](presentations/RECON2017.LifeChanginMagicIDAPython.pdf)

</details>



## Purpose and Scope
This page documents the conference presentations associated with the IDAPython Embedded Toolkit, specifically the slide decks from RECON 2017 and DerbyCon 2017 authored by Maddie Stone. These presentations outline the methodology, architecture, and practical application of IDAPython automation for firmware reverse engineering and Android native binary analysis. 

Sources: `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-10`, `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-12`

---

## RECON 2017: "The Life Changing Magic of IDAPython"
The RECON 2017 presentation, titled *"The Life Changing Magic of IDAPython"* (`presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-48`), establishes the foundational philosophy of the toolkit: moving away from manual, repetitive triage tasks in embedded firmware reverse engineering toward automated, architecture-agnostic IDAPython scripts.

### Key Themes and Coverage
* **The Embedded Firmware Problem**: Addressing the challenges of analyzing stripped, un-aliased binaries across diverse processor architectures (ARM, MIPS, PowerPC, etc.) without standard symbol tables or header files.
* **Triage Automation Pipeline**: Introducing programmatic database bootstrapping via scripts that parse raw bytes into defined code, functions, data types, and strings.
* **Architecture-Agnostic Design Patterns**: Utilizing `idaapi.get_inf_structure().procName` and regular expression-based prolog/epilog matching to decouple analysis logic from specific CPU instruction sets.

Sources: `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-48`

---

## DerbyCon 2017: IDAPython Presentation
The DerbyCon 2017 presentation (`presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-37`) expands upon the base triage toolkit by focusing on deep cross-referencing, memory access analysis, and specialized tooling for Android native binaries (JNI integration and packed libraries).

### Key Themes and Coverage
* **Advanced Memory Access Analysis**: Automating the detection of memory reads and writes, calculating data offsets, and injecting cross-references (`add_dref`) and comments.
* **Android Native Binaries and JNI Translation**: Automating the identification of JNI interface function pointers, stateful ARM register tracking, and comment injection for obfuscated native libraries.
* **Unpacking Obfuscated Firmware/APKs**: Case studies detailing the programmatic decryption and database patching of custom packers like "WeddingCake".

Sources: `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-37`

---

## Presentation-to-Toolkit Mapping

### Diagram 1: RECON 2017 Topics to Code Entity Space
The following diagram maps high-level concepts presented in the RECON 2017 slide deck to their corresponding implementation files and functions within the codebase.

```mermaid
graph TD
    RECON["RECON 2017 Slide Deck"] --> Triage["Triage Automation"]
    RECON --> Arch["Architecture Agnosticism"]
    
    Triage --> CodeFunc["define_code_functions.py"]
    Triage --> DataDef["define_data_as_types.py"]
    Triage --> Strings["make_strings.py"]
    
    Arch --> ProcDetect["idaapi.get_inf_structure().procName"]
    Arch --> RegexProfiles["smart_prolog / epilog regex"]

    CodeFunc --> FindFunc["find_code_prologue()"]
    DataDef --> ForceBytes["DbgForceByte / DbgForceWord"]
    Strings --> ScanStr["MakeStr() / GetString()"]

    sub-graph-0["Natural Language Space"]
    RECON
    Triage
    Arch

    sub-graph-1["Code Entity Space"]
    CodeFunc
    DataDef
    Strings
    ProcDetect
    RegexProfiles
    FindFunc
    ForceBytes
    ScanStr
```

Sources: `presentations/RECON2017.LifeChanginMagicIDAPython.pdf:1-48`

### Diagram 2: DerbyCon 2017 Topics to Code Entity Space
The following diagram maps the analysis and Android tooling concepts presented at DerbyCon 2017 to their respective code modules and tracking classes.

```mermaid
graph TD
    Derby["DerbyCon 2017 Slide Deck"] --> MemAnalysis["Memory Access Analysis"]
    Derby --> AndroidTool["Android Native Tooling"]
    
    MemAnalysis --> FindMem["find_mem_accesses.py"]
    MemAnalysis --> OffsetCalc["data_offset_calc.py"]
    
    AndroidTool --> JNITrans["jni_translate.py"]
    AndroidTool --> Unpack["WeddingCake_decrypt.py"]
    
    FindMem --> OpAlt["OpAlt / add_dref"]
    JNITrans --> RegTrack["ARM Register State Tracking"]
    Unpack --> PatchDB["Database Patching & JNI_OnLoad"]

    sub-graph-2["Natural Language Space"]
    Derby
    MemAnalysis
    AndroidTool

    sub-graph-3["Code Entity Space"]
    FindMem
    OffsetCalc
    JNITrans
    Unpack
    OpAlt
    RegTrack
    PatchDB
```

Sources: `presentations/DerbyCon2017.IDAPythonPresentation.pdf:1-37`

---

# Page: Images & Documentation Assets

# Images & Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/getProcessorScreenShot.png](images/getProcessorScreenShot.png)

</details>



## Purpose and Scope

This section documents the visual and reference assets maintained within the IDAPython Embedded Toolkit repository, focusing specifically on `images/getProcessorScreenShot.png`. Graphical assets within the toolkit serve to visually substantiate technical documentation, README files, and conference presentations by capturing exact IDA Pro interface states, processor module configurations, and analysis outputs. 

---

## Repository Asset Structure & Storage

All visual documentation assets are housed within the root-level `images/` directory of the repository. These assets are referenced across markdown documentation and slide decks to illustrate reverse engineering workflows, such as architecture detection via `idaapi.get_inf_structure().procName` and automated script execution.

The primary asset in this category is `images/getProcessorScreenShot.png`, which preserves a visual reference of the IDA Pro workspace or configuration dialogs encountered during embedded firmware triage.

```mermaid
graph TD
    Root["IDAPythonEmbeddedToolkit"] --> ImgDir["images/"]
    ImgDir --> ScreenShot["images/getProcessorScreenShot.png"]
    Root --> Readme["README.md"]
    Root --> Docs["Presentations & References"]
    Readme --> RefScreen["References getProcessorScreenShot.png"]
    Docs --> RefScreen
    
    subclassDef code fill:none,stroke:none;
    class Root,ImgDir,ScreenShot,Readme,Docs code;
```

**Sources:** `[images/getProcessorScreenShot.png:1-138]()`

---

## Technical Characteristics of `images/getProcessorScreenShot.png`

The `images/getProcessorScreenShot.png` asset is a Portable Network Graphics (PNG) file containing embedded XMP (Extensible Metadata Platform) metadata. Analysis of the asset header and metadata blocks reveals the following technical specifications:

* **Resolution:** 1920 x 1080 pixels (`[images/getProcessorScreenShot.png:17-18]()`)
* **Color Space & Bit Depth:** Truecolor with alpha/ICC profile data (`[images/getProcessorScreenShot.png:3-5]()`)
* **Metadata Standard:** Adobe XMP Core 5.4.0 (`[images/getProcessorScreenShot.png:12-22]()`)
* **Orientation:** Standard landscape orientation (`tiff:Orientation` value `1`) (`[images/getProcessorScreenShot.png:19-19]`)

Semantically, `getProcessorScreenShot.png` captures UI elements associated with IDA Pro's processor module identification and setup. In the context of the toolkit's architecture-agnostic design—where scripts query processor parameters programmatically—this screenshot provides a visual confirmation of the target processor environment (such as MIPS, ARM, or specialized microcontroller architectures) within the IDA Pro workspace.

```mermaid
graph LR
    PNGFile["images/getProcessorScreenShot.png"] --> XMP["XMP Metadata 1920x1080"]
    XMP --> Dim["Pixel Dimensions 1920x1080"]
    Dim --> IDAGUI["IDA Pro Processor Workspace"]
    IDAGUI --> ProcName["idaapi.get_inf_structure().procName"]
    
    subclassDef code fill:none,stroke:none;
    class PNGFile,XMP,Dim,IDAGUI,ProcName code;
```

**Sources:** `[images/getProcessorScreenShot.png:3-22]()`

---

## Documentation Integration Workflow

Documentation assets like `images/getProcessorScreenShot.png` are integrated into the repository to bridge the gap between abstract IDAPython automation code and tangible IDA Pro user interface interactions. When developers or analysts execute scripts from the `triage/`, `analysis/`, or `android/` directories, visual references clarify expected GUI changes, output windows, and cross-reference structures.

### Asset Consumption Flow

1. **Asset Creation:** Capture of IDA Pro workspace states during script validation (e.g., verifying processor detection or automatic function chunking).
2. **Storage:** Placement of binary graphics within `images/`.
3. **Reference:** Markdown documentation and presentation slides link to these assets to guide users through manual verification steps accompanying automated IDAPython scripts.

**Sources:** `[images/getProcessorScreenShot.png:1-138]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/README.md](Android/README.md)
- [Android/jni_translate.py](Android/jni_translate.py)
- [README.md](README.md)
- [define_code_functions.py](define_code_functions.py)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



## Purpose and Scope
This page defines key terms, IDA Pro API concepts, IDAPython constructs, and embedded reverse engineering terminology used throughout the IDAPython Embedded Toolkit. Each entry references the underlying codebase implementation pointers to assist developers and reverse engineers in mapping conceptual workflows to concrete code entities.

---

## Core Toolkit Terminology & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Processor Name (`procName`)** | The string identifier returned by IDA Pro to specify the target architecture of the loaded binary (e.g., `'8051'`, `'AVR'`, `'m32r'`). Used to branch and select appropriate regular expression rule sets. | [README.md:66-66](), [define_code_functions.py:35-35]() |
| **Smart Prologue/Epilogue (`smart_prolog` / `smart_epilog`)** | Architecture-specific regular expression patterns designed to match function entry (prologue) or exit (epilogue) instructions to aid automatic function boundary delineation. | [README.md:90-91](), [define_code_functions.py:40-41]() |
| **Unexplored Bytes (`FindUnexplored`)** | Raw binary data within an IDA database that has not yet been typed as code or data. The triage scripts search for these ranges to convert them into executable instructions. | [define_code_functions.py:84-84]() |
| **JNIEnv Pointer** | In Android native binaries, a pointer to a table of function pointers (`JNIEnv*`) passed as the first argument to JNI functions. The toolkit tracks its register offsets to identify invoked Java Native Interface methods. | [Android/README.md:7-9](), [Android/jni_translate.py:25-26]() |
| **Operand Location Scanning (`regex_operand`)** | A linear sweep mechanism across instruction heads in an address range to locate references to specific target operands (such as stack offsets or register combinations). | [identify_operand_locations.py:31-47]() |

---

## Architectural Mapping: Natural Language to Code Entities

The following diagrams bridge high-level reverse engineering concepts (Natural Language Space) to the actual functions, variables, and modules implemented in the toolkit (Code Entity Space).

### Diagram 1: Processor Detection and Rule Selection

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Firmware Architecture Identification"]
        B["Function Boundary Heuristics"]
    end

    subgraph "Code Entity Space"
        C["idaapi.get_inf_structure().procName"] -->|Selects| D["processor_name"]
        D -->|Evaluates| E["define_code_functions.py"]
        E -->|Matches| F["smart_prolog / smart_epilog"]
    end

    A --> C
    B --> F
```
Sources: [README.md:66-66](), [define_code_functions.py:35-41]()

---

### Diagram 2: JNIEnv Method Resolution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["JNI Pointer Loading"]
        H["Offset Calculation"]
        I["Comment Injection"]
    end

    subgraph "Code Entity Space"
        J["Android/jni_translate.py"] -->|Matches| K["REGEX_LDR_JNIE"]
        K -->|Tracks State| L["regs_offsets / regs_loads"]
        L -->|Identifies Method| M["match_ldr_mtd1_and_4"]
    end

    G --> K
    H --> L
    I --> M
```
Sources: [Android/jni_translate.py:25-46](), [Android/jni_translate.py:177-206]()