# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SVD-Loader.py](SVD-Loader.py)

</details>



The **SVD-Loader-Ghidra** tool bridges microcontroller hardware descriptions and Ghidra's reverse engineering environment. Its primary purpose is to parse CMSIS-SVD (System View Description) XML files and automatically populate a Ghidra project with accurate memory blocks, structured data types representing peripheral registers, and organized symbol namespaces.

At a high level, the project consists of two core architectural components: the Ghidra integration script (`SVD-Loader.py`), which handles Ghidra API interactions, memory reduction, and structure generation; and a ported Python parser library (`cmsis_svd`), which reads and models the hierarchical XML schema into Python objects.

Title: SVD-Loader Component Architecture
```mermaid
graph TD
    SVDFile["SVD XML File"] -->|parsed by| Parser["cmsis_svd.parser.SVDParser"]
    Parser -->|yields model objects| Model["cmsis_svd.model (SVDDevice/Peripheral)"]
    Model -->|processed by| Loader["SVD-Loader.py"]
    Loader -->|creates regions| MemReg["MemoryRegion & reduce_memory_regions"]
    Loader -->|creates data types| Struct["StructureDataType"]
    Loader -->|populates program| GhidraAPI["Ghidra currentProgram API"]
```
Sources: [SVD-Loader.py:1-202](), [README.md:22-33]()

---

## 1.1. Installation and Usage

The SVD-Loader integrates into Ghidra via its Python/Jython script execution engine. Users configure the script directory using Ghidra's Bundle Manager, select an appropriate target SVD file through a file chooser dialog (`askFile`), and execute `SVD-Loader.py` from the Script Manager interface. 

Target validation routines in `SVD-Loader.py` check that the selected processor architecture and endianness match supported configurations (primarily little-endian Cortex-M microcontrollers) before proceeding with layout generation.

For detailed instructions on configuring script search paths, managing bundles, locating SVD sources (such as CMSIS-SVD and Keil packs), and executing the loader, see [Installation and Usage](#1.1).

Sources: [SVD-Loader.py:84-106](), [README.md:5-26]()

---

## 1.2. Licensing and Repository Layout

The repository combines two distinct software components under separate licenses. The core parsing library located in `cmsis_svd/` is a fork of upstream work licensed under the permissive Apache License v2.0. In contrast, the main Ghidra automation script (`SVD-Loader.py`) is licensed under the GNU General Public License v3 (GPLv3).

Title: Repository Structure and Licensing Model
```mermaid
graph TD
    Repo["SVD-Loader-Ghidro Root"] --> Script["SVD-Loader.py (GPLv3)"]
    Repo --> Library["cmsis_svd/ (Apache-2.0)"]
    Library --> Parser["cmsis_svd/parser.py"]
    Library --> Model["cmsis_svd/model.py"]
```
For a comprehensive breakdown of file organization, .gitignore rules, and licensing terms, see [Licensing and Repository Layout](#1.2).

Sources: [README.md:31-33]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the installation and execution procedures for `SVD-Loader-Ghidra`. It covers integrating the repository into Ghidra via the Script and Bundle Managers, sourcing standard CMSIS-SVD description files, and running `SVD-Loader.py` [README.md:1-33]() to populate memory maps, structures, and symbols within a Ghidra project.

---

## Installation via Ghidra Script Manager

To make `SVD-Loader-Ghidra` available within Ghidra, the repository must be registered as a script source directory using Ghidra's built-in Bundle Manager [README.md:5-16](). 

The installation workflow proceeds as follows:
1. Open the **CodeBrowser** tool from the Ghidra Tool Chest [README.md:8]().
2. Navigate to **Window -> Script Manager** [README.md:9]().
3. In the Script Manager dialog, click the **Manage Script Directories** icon located in the upper right [README.md:10]().
4. In the script directories window, click the **Display file chooser to add bundles to list** icon [README.md:11]().
5. Select the local root folder containing your clone of the `SVD-Loader-Ghidra` repository [README.md:12]().
6. Close the Bundle Manager window [README.md:13]().
7. Search for `SVD` within the Script Manager filter box [README.md:14]().
8. Locate `SVD-Loader.py` under the `leveldown security` category and check its selection box to enable it [README.md:15-20]().

```
+-----------------------------------------------------------------+
|                        Ghidra CodeBrowser                       |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                         Script Manager                          |
+-----------------------------------------------------------------+
                                 |
           +---------------------+---------------------+
           |                                           |
           v                                           v
+-----------------------------+             +-----------------------------+
| Manage Script Directories   |             | Search Filter: "SVD"        |
+-----------------------------+             +-----------------------------+
           |                                           |
           v                                           v
+-----------------------------+             +-----------------------------+
| Add Bundle File Chooser     |             | Enable "SVD-Loader.py"      |
+-----------------------------+             +-----------------------------+
```
*Figure 1: Script Manager and Bundle Registration Flow [README.md:5-16]*

Sources: `README.md:5-16`

---

## Obtaining SVD Files

System View Description (SVD) files conforming to the CMSIS-SVD standard are XML files that describe the microcontroller's memory layout, peripheral registers, and bitfields. Before running the loader script, an appropriate SVD file for the target device must be acquired. 

Common repositories and sources for SVD files include:
- **cmsis-svd Repository**: A community-maintained collection of over 650 SVD files [README.md:22-24] (`https://github.com/posborne/cmsis-svd/`).
- **Keil Software Packs**: Official vendor-supplied packs containing SVD files for numerous microcontroller families [README.md:25] (`https://www.keil.com/pack`).

Sources: `README.md:22-26`

---

## Running the Loader

Once installed and activated in the Script Manager, `SVD-Loader.py` can be executed against any loaded binary in Ghidra [README.md:18-20]().

```
+--------------------------+
|  Target Binary in Ghidra |
+--------------------------+
             |
             v
+--------------------------+
|  Script Manager (Jython) |
+--------------------------+
             |
             v
+--------------------------+
|      SVD-Loader.py       |
+--------------------------+
             |
             v
+------------------------------------------------------------+
|  - Creates Uninitialized Memory Blocks (`MemoryRegion`)    |
|  - Generates Peripheral Structures (`StructureDataType`)   |
|  - Applies Namespaces and Symbols (`Peripherals`)          |
+------------------------------------------------------------+
```
*Figure 2: Execution Flow of SVD-Loader.py within Ghidra*

Sources: `README.md:18-20`

---

# Page: Licensing and Repository Layout

# Licensing and Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [cmsis_svd/__init__.py](cmsis_svd/__init__.py)

</details>



## Purpose and Scope

This page details the licensing models, third-party component attribution, repository structure, and build/ignore rules governing the `SVD-Loader-Ghidra` codebase. Understanding the dual-license structure is essential for compliance when integrating, modifying, or distributing the loader or its bundled parsing submodules.

---

## Licensing Architecture

The repository enforces a dual-licensing scheme, separating the core Ghidra integration loader script from the embedded `cmsis_svd` Python parsing library port.

* **GPLv3 License**: The primary loader logic and overall repository integration scripts are licensed under the GNU General Public License v3.0 [LICENSE:1-2]. This copyleft license governs the execution flow within the Ghidra environment.
* **Apache-2.0 License**: The bundled parsing library located in the `cmsis_svd/` directory is derived from Paul Osborne's Python CMSIS-SVD parser and is licensed under the Apache License, Version 2.0 [cmsis_svd/__init__.py:4-14].

```mermaid
graph TD
    Repo["Repository Root"] --> Loader["SVD-Loader.py (GPLv3)"]
    Repo --> Parser["cmsis_svd/ (Apache-2.0)"]
    Loader -->|Imports and uses| Parser
    
    classDef default fill:none,stroke:none;
```
*Figure 1: Component Licensing Mapping to Code Entities*

Sources: `[LICENSE:1-2]`, `[cmsis_svd/__init__.py:4-14]`

---

## Repository Layout and Git Configuration

The repository layout distinguishes between Ghidra script entrypoints, third-party parsing modules, and administrative metadata. The `.gitignore` file controls local build artifacts and Python cache files generated during execution inside the Ghidra Jython environment.

```
SVD-Loader-Ghidra/
├── .gitignore
├── LICENSE
├── SVD-Loader.py
└── cmsis_svd/
    ├── __init__.py
    ├── parser.py
    └── model.py
```

The version control exclusion rules target compiled Java classes and Python bytecode caches [.gitignore:1-3]:
* `*.class`: Excludes compiled Java bytecode artifacts.
* `__pycache__`: Excludes Python interpreter runtime bytecode caches.

```mermaid
graph TD
    Git["Git Repository Root"] --> Ignore[".gitignore"]
    Git --> RootFiles["SVD-Loader.py & LICENSE"]
    Git --> SVDDir["cmsis_svd/"]
    
    Ignore -->|Excludes| PyCache["__pycache__"]
    Ignore -->|Excludes| ClassFiles["*.class"]
    
    SVDDir --> Init["__init__.py"]
    SVDDir --> Parser["parser.py"]
    SVDDir --> Model["model.py"]
    
    classDef default fill:none,stroke:none;
```
*Figure 2: Repository Layout and File Dependencies*

Sources: `[.gitignore:1-3]`, `[cmsis_svd/__init__.py:1-18]`

---

# Page: Ghidra Loader Script

# Ghidra Loader Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SVD-Loader.py](SVD-Loader.py)

</details>



The main Ghidra loader script, located at `SVD-Loader.py` [SVD-Loader.py:1-202](), acts as the orchestration entry point for loading CMSIS-SVD (System View Description) files into an active Ghidra program. It coordinates XML parsing via the bundled `cmsis_svd` library, validates target architecture constraints, normalizes overlapping memory regions, provisions uninitialized memory blocks, and builds rich data structures representing hardware peripherals and their respective registers.

Sources: `SVD-Loader.py:1-203`

---

## Execution Flow Overview

When executed inside Ghidra's Jython environment, `SVD-Loader.py` prompts the user for an SVD file, parses the device definition, checks architecture compatibility, reduces memory boundaries to prevent conflict exceptions, creates readable/writable memory blocks, and finally constructs typed structures mapped to peripheral base addresses.

```mermaid
graph TD
    A["User Prompt"] --> B["SVDParser.for_xml_file" / SVD-Loader.py:87]
    B --> C["CPU & Endianness Validation" / SVD-Loader.py:91-105]
    C --> D["Memory Region Reduction" / SVD-Loader.py:122-129]
    D --> E["Uninitialized Block Creation" / SVD-Loader.py:133-151]
    E --> F["Peripheral Structure Generation" / SVD-Loader.py:168-189]
    F --> G["Symbol & Namespace Assignment" / SVD-Loader.py:194-201]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G codeNode;
```
*Figure 2.1: High-level execution workflow of `SVD-Loader.py`.*

Sources: `SVD-Loader.py:84-203`

---

## 2.1. Memory Region Reduction and Block Creation

CMSIS-SVD files frequently define address blocks and peripherals that overlap or over-allocate physical memory space. To resolve these conflicts before instantiating Ghidra memory blocks, the script implements a `MemoryRegion` helper class and a `reduce_memory_regions()` algorithm [SVD-Loader.py:21-74] that sorts and merges overlapping boundaries. Once regions are consolidated, Ghidra's memory manager provisions uninitialized blocks marked as volatile, readable, and writable [SVD-Loader.py:133-151].

For details on overlap handling, `MemoryRegion` methods, and block creation parameters, see [Memory Region Reduction and Block Creation](#2.1).

Sources: `SVD-Loader.py:21-74`, `SVD-Loader.py:122-151`

---

## 2.2. Peripheral Structures and Symbols

After setting up memory blocks, the loader iterates over each peripheral defined in the device model [SVD-Loader.py:155]. It calculates actual peripheral footprints via `calculate_peripheral_size()` [SVD-Loader.py:76-81] to avoid bloated address block sizes, constructs corresponding `StructureDataType` instances [SVD-Loader.py:169], maps registers to appropriate data types (such as `ByteDataType`, `UnsignedShortDataType`, `UnsignedIntegerDataType`, or `UnsignedLongLongDataType`) [SVD-Loader.py:178-185], and applies them to the listing. Additionally, symbols are registered under a dedicated `Peripherals` namespace [SVD-Loader.py:113-116, 195-198].

For details on structure padding, datatype mapping, and namespace management, see [Peripheral Structures and Symbols](#2.2).

Sources: `SVD-Loader.py:76-81`, `SVD-Loader.py:113-116`, `SVD-Loader.py:155-203`

---

## 2.3. Target Validation (Cortex-M, Endianness)

Before performing any database modifications, `SVD-Loader.py` inspects the parsed CPU metadata (`cpu_type` and `cpu_endian`) [SVD-Loader.py:91-93]. The loader currently asserts that target devices utilize little-endian byte ordering [SVD-Loader.py:102-105] and issues warnings if non-Cortex-M architectures are encountered [SVD-Loader.py:98-100], working around constraints inherent to Ghidra's Jython runtime environment.

For details on architecture checks and error handling, see [Target Validation (Cortex-M, Endianness)](#2.3).

Sources: `SVD-Loader.py:91-105`

---

# Page: Memory Region Reduction and Block Creation

# Memory Region Reduction and Block Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SVD-Loader.py](SVD-Loader.py)

</details>



## Purpose and Scope
This section covers the memory region abstraction, overlap reduction logic, and uninitialized memory block creation implemented in `SVD-Loader.py`. CMSIS-SVD files frequently define peripherals with adjacent or overlapping address ranges. The loader normalizes these definitions into unique memory regions and maps them into Ghidra's memory architecture as volatile memory blocks.

Sources: [SVD-Loader.py:21-152]()

---

## The `MemoryRegion` Class

The `MemoryRegion` class (`[SVD-Loader.py:21-61]()`) models a contiguous block of memory associated with one or more peripherals. It tracks start and end boundaries and manages name concatenations when regions are combined.

### Key Attributes and Methods
- `__init__(self, name, start, end, name_parts=None)` (`[SVD-Loader.py:22-30]()`): Initializes region coordinates and validates that `self.start < self.end`.
- `name` property (`[SVD-Loader.py:32-34]()`): Combines `name_parts` into a single underscore-delimited string identifier.
- `length(self)` (`[SVD-Loader.py:36-37]()`): Returns the span of the region (`end - start`).
- `__lt__(self, other)` (`[SVD-Loader.py:39-40]()`): Defines sorting order based on starting addresses.
- `overlaps(self, other)` (`[SVD-Loader.py:53-58]()`): Evaluates whether two memory regions intersect.
- `combine_from(self, other)` (`[SVD-Loader.py:48-51]()`): Mutates the current region by expanding its bounds to encompass `other` and extending `name_parts`.

Sources: [SVD-Loader.py:21-61]()

---

## Region Reduction Algorithm

Because SVD specifications can contain overlapping peripheral definitions, the loader generates an initial list of regions and passes them to `reduce_memory_regions(regions)` (`[SVD-Loader.py:63-74]()`).

```mermaid
datatoentity
    title "Memory Region Reduction Data Flow"
    subgraph SVD-Loader.py
        A["peripherals"] -->|Extract base_address and size| B["MemoryRegion"]
        B --> C["reduce_memory_regions"]
        C --> D["regions.sort"]
        D --> E["region.overlaps"]
        E -->|True| F["result[-1].combine_from"]
        E -->|False| G["result.append"]
        F --> H["memory_regions"]
        G --> H
    end
```
Sources: [SVD-Loader.py:63-74](), [SVD-Loader.py:119-129]()

The reduction process executes the following steps:
1. Sorts the input list of `MemoryRegion` instances in ascending order of start addresses (`[SVD-Loader.py:64]()`).
2. Initializes a result list with the first sorted region (`[SVD-Loader.py:66]()`).
3. Iterates through the remaining regions, checking for overlaps with the last element in `result` (`[SVD-Loader.py:67-68]()`).
4. If an overlap is detected, `combine_from()` merges the region into the existing tail element (`[SVD-Loader.py:69]()`). Otherwise, it is appended as a distinct region (`[SVD-Loader.py:70-71]()`).

Sources: [SVD-Loader.py:63-74]()

---

## Memory Block Creation and Volatile Configuration

After reduction, the loader iterates over `memory_regions` to instantiate corresponding uninitialized memory blocks inside the active Ghidra program (`[SVD-Loader.py:133-150]()`).

```mermaid
datatoentity
    title "Memory Block Creation and Exception Handling Flow"
    subgraph SVD-Loader.py
        I["memory_regions"] --> J["space.getAddress"]
        J --> K["currentProgram.memory.createUninitializedBlock"]
        K --> L["t.setRead / t.setWrite / t.setVolatile"]
        K -->|MemoryConflictException| M[Print Conflict Warning]
        K -->|Exception| N[Print Generic Failure]
    end
```
Sources: [SVD-Loader.py:133-150]()

For each reduced region:
- An address object is retrieved from the default address space via `space.getAddress(r.start)` (`[SVD-Loader.py:136]()`).
- An uninitialized block is created using `currentProgram.memory.createUninitializedBlock(r.name, addr, length, False)` (`[SVD-Loader.py:139]()`).
- Block permissions and properties are explicitly configured:
  - Read: `True` (`[SVD-Loader.py:140]()`)
  - Write: `True` (`[SVD-Loader.py:141]()`)
  - Execute: `False` (`[SVD-Loader.py:142]()`)
  - Volatile: `True` (`[SVD-Loader.py:143]()`), ensuring memory-mapped I/O (MMIO) reads/writes are not optimized out by analysis passes.
  - Comment: `"Generated by SVD-Loader."` (`[SVD-Loader.py:144]()`).

Sources: [SVD-Loader.py:133-144]()

---

## Conflict Handling

Address overlapping conflicts or pre-existing memory block collisions are trapped during block generation (`[SVD-Loader.py:145-150]()`):
- `ghidra.program.model.mem.MemoryConflictException` is caught separately to report address clashes (`[SVD-Loader.py:145-147]()`).
- A broad `Exception` catch block prevents unexpected errors from aborting the entire loader script (`[SVD-Loader.py:148-150]()`).

Sources: [SVD-Loader.py:145-150]()

---

# Page: Peripheral Structures and Symbols

# Peripheral Structures and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SVD-Loader.py](SVD-Loader.py)

</details>



## Purpose and Scope
This section details how parsed CMSIS-SVD peripheral definitions and registers are translated into Ghidra data structures, mapped to appropriate primitive types, organized under the `Peripherals` namespace, and applied to the program listing. 

---

## Peripheral Size Calculation
SVD files frequently define peripheral address blocks that are significantly larger than the actual span of their constituent registers. Storing these oversized bounds can introduce unnecessary memory conflicts or overlap errors [SVD-Loader.py:163-165](). To mitigate this, `calculate_peripheral_size` computes the exact structural length required by evaluating the maximum offset and size among all registers belonging to a peripheral [SVD-Reference: SVD-Loader.py:76-81].

```python
def calculate_peripheral_size(peripheral, default_register_size):
	size = 0
	for register in peripheral.registers:
		register_size = default_register_size if not register._size else register._size
		size = max(size, register.address_offset + register_size/8)
	return size
```

Sources: `[SVD-Loader.py:76-81]`, `[SVD-Loader.py:163-166]()`

---

## StructureDataType Generation and Register Mapping
Once the precise peripheral length is established, an instance of `StructureDataType` is created with the peripheral's name and calculated length [SVD-Loader.py:168-169](). 

The loader iterates through every register defined in the peripheral, resolving its size in bits (falling back to the device's `default_register_size` if undefined) [SVD-Loader.py:175-176](). Register byte widths are mapped to corresponding Ghidra data types using conditional checks:
- **1 byte (8-bit):** `ByteDataType()` [SVD-Loader.py:180-181]()
- **2 bytes (16-bit):** `UnsignedShortDataType()` [SVD-Loader.py:182-183]()
- **8 bytes (64-bit):** `UnsignedLongLongDataType()` [SVD-Loader.py:184-185]()
- **Default (typically 32-bit):** `UnsignedIntegerDataType()` [SVD-Loader.py:178]()

Fields are injected into the structure via `StructureDataType.replaceAtOffset()`, incorporating the register offset, resolved data type, size in bytes, register name, and description [SVD-Loader.py:188]().

```mermaid
title "Register Datatype Selection Logic"

graph TD
    A["register_size"] --> B{"rs == 1"}
    B -- "True" --> C["ByteDataType"]
    B -- "False" --> D{"rs == 2"}
    D -- "True" --> E["UnsignedShortDataType"]
    D -- "False" --> F{"rs == 8"}
    F -- "True" --> G["UnsignedLongLongDataType"]
    F -- "False" --> H["UnsignedIntegerDataType"]
```

Sources: `[SVD-Loader.py:168-189]()`

---

## Peripherals Namespace and Symbol Creation
After constructing the `StructureDataType`, the loader integrates the structure and its associated symbols into the Ghidra workspace:

1. **Namespace Verification/Creation:** The script checks for the existence of a `Peripherals` namespace within the symbol table, creating it with `SourceType.ANALYSIS` if it does not already exist [SVD-Loader.py:113-116]().
2. **Data Type Registration:** The newly generated `peripheral_struct` is registered to the program's `DataTypeManager` (`dtm`) using `DataTypeConflictHandler.REPLACE_HANDLER` to resolve naming collisions [SVD-Loader.py:194]().
3. **Symbol & Listing Application:** A user-defined label bearing the peripheral's name is placed at the peripheral's base address under the `Peripherals` namespace [SVD-Loader.py:195-198](). Finally, `listing.createData()` instantiates the structured data type at the base address [SVD-Loader.py:199-201]().

```mermaid
title "Peripheral Generation and Code Entity Flow"

graph TD
    A["peripherals"] --> B["calculate_peripheral_size"]
    B --> C["StructureDataType"]
    C --> D["StructureDataType.replaceAtOffset"]
    D --> E["DataTypeManager.addDataType"]
    E --> F["symbolTable.createNameSpace"]
    F --> G["symbolTable.createLabel"]
    G --> H["listing.createData"]
```

Sources: `[SVD-Loader.py:113-116]`, `[SVD-Loader.py:166-202]()`

---

# Page: Target Validation (Cortex-M, Endianness)

# Target Validation (Cortex-M, Endianness)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SVD-Loader.py](SVD-Loader.py)

</details>



## Purpose and Scope
This section details the target validation phase executed by `SVD-Loader.py`. After parsing the CMSIS-SVD XML file [SVD-Loader.py:86-88](), the script extracts processor specifications from the device model [SVD-Loader.py:90-95](). It enforces strict compatibility constraints regarding CPU architecture (`CM*` Cortex-M series) and memory endianness (`little`) before proceeding with memory map generation and structure creation.

Sources: `SVD-Loader.py:86-105`

---

## CPU Type Inspection and Validation
The loader queries the device parser to retrieve the core architecture identifier (`cpu.name`) [SVD-Loader.py:91](). It inspects whether the target matches the supported Cortex-M architecture by verifying if the string starts with `CM` [SVD-Loader.py:98](). 

Because certain SVD files omit or specify alternative CPU metadata, the check is non-blocking for non-Cortex types, emitting a warning to the Ghidra console rather than terminating execution [SVD-Loader.py:98-100]().

```mermaid
graph TD
    A["SVDParser"] --> B["parser.get_device().cpu.name"]
    B --> C{{"cpu_type and not cpu_type.startswith('CM')"}}
    C -- Yes --> D["Print Warning: Only Cortex-M supported"]
    C -- No --> E["Proceed to Endianness Check"]
    D --> E

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: CPU Architecture Validation Flow*

Sources: `SVD-Loader.py:90-101`

---

## Endianness Enforcement
Following the CPU type check, the loader inspects the byte-ordering configuration via `parser.get_device().cpu.endian` [SVD-Loader.py:93](). Ghidra's data type and memory layout assumptions for this loader require little-endian formatting.

If `cpu_endian` is defined and evaluated as anything other than `"little"` [SVD-Loader.py:102](), the script prints a failure message and terminates the Jython script execution using `sys.exit(1)` [SVD-Loader.py:103-105](). This prevents incorrect multi-byte register structure generation on big-endian architectures.

```mermaid
graph TD
    F["parser.get_device().cpu.endian"] --> G{{"cpu_endian and cpu_endian != 'little'"}}
    G -- Yes --> H["Print Error and sys.exit(1)"]
    G -- No --> I["Proceed to Listing and DataTypeManager Initialization"]

    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Endianness Enforcement Flow*

Sources: `SVD-Loader.py:92-105`

---

## Jython Environment Constraints
The target validation logic executes within Ghidra's embedded Jython interpreter environment. Key considerations in this context include:
* **Script Termination**: Utilizing `sys.exit(1)` [SVD-Loader.py:105]() safely halts script execution without crashing the parent Ghidra application instance.
* **Default Register Sizing**: Extraction of `default_register_size = parser.get_device().size` [SVD-Loader.py:95]() provides a fallback width for registers that omit an explicit `<size>` element, relying on the validated processor defaults.

Sources: `SVD-Loader.py:91-105`

---

# Page: cmsis_svd Library Port

# cmsis_svd Library Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmsis_svd/__init__.py](cmsis_svd/__init__.py)
- [cmsis_svd/parser.py](cmsis_svd/parser.py)

</details>



## Purpose and Scope

The `cmsis_svd` library port is a bundled Python package (`cmsis_svd/`) responsible for parsing ARM CMSIS-SVD (System View Description) XML files into a structured object hierarchy. Originally created by Paul Osborne [cmsis_svd/__init__.py:2-15] and distributed under the Apache-2.0 license, this library bridges raw hardware description files and the Ghidra loader scripts by transforming XML device layouts into traversable Python models.

As a parent page, this section provides a high-level summary of the parsing subsystem architecture. Detailed technical mechanics for XML parsing and object modeling are documented in the respective child pages:
- For XML parsing logic, element traversal, and data coercion, see [XML Parser (parser.py)](#3.1).
- For the Python class hierarchy, inheritance mechanisms, and serialization, see [Object Model (model.py)](#3.2).

---

## Architecture Overview

The parsing subsystem is split into two primary modules: `parser.py`, which handles XML ingestion and element extraction, and `model.py`, which defines the object-oriented structure of devices, peripherals, registers, and fields.

```mermaid
graph TD
    A["SVD XML File"] -->| "ET.parse(path)" | B["cmsis_svd/parser.py:SVDParser"]
    B -->| "Extracts Tags" | C["cmsis_svd/parser.py:_get_text & _get_int"]
    C -->| "Instantiates Classes" | D["cmsis_svd/model.py:SVDDevice"]
    D -->| "Contains" | E["cmsis_svd/model.py:SVDPeripheral"]
    E -->| "Contains" | F["cmsis_svd/model.py:SVDRegister"]
    F -->| "Contains" | G["cmsis_svd/model.py:SVDField"]
```
*Sources: [cmsis_svd/parser.py:16-166](), [cmsis_svd/__init__.py:1-17]()*

---

## 3.1 XML Parser (`parser.py`)

The `SVDParser` class [cmsis_svd/parser.py:67-73] serves as the primary entry point for reading SVD XML files using Python's standard `ElementTree` library [cmsis_svd/parser.py:16]. It processes hierarchical XML elements, converting raw string attributes into typed Python primitives via robust helper functions such as `_get_text()` [cmsis_svd/parser.py:30-36] and `_get_int()` [cmsis_svd/parser.py:38-65]. 

The parser also handles repeating register arrays and clusters using the `dim` attribute, and normalizes various address and bit-range formats across different vendor SVD implementations.

For deep technical details on element parsing methods, error handling, and dimension expansion, see [XML Parser (parser.py)](#3.1).

*Sources: [cmsis_svd/parser.py:30-166]()*

---

## 3.2 Object Model (`model.py`)

The object model defines a comprehensive hierarchy of Python classes representing microcontroller hardware components. At the root is `SVDDevice`, which contains collections of `SVDPeripheral` instances, which in turn contain `SVDRegister` or `SVDRegisterCluster` objects, down to individual `SVDField` and `SVDEnumeratedValue` elements.

Key features supported by the model layer include `derivedFrom` inheritance for reusing peripheral and register definitions, array expansions, and JSON serialization capabilities for exporting parsed structures.

For details on class definitions, attributes, and serialization logic, see [Object Model (model.py)](#3.2).

*Sources: [cmsis_svd/parser.py:18-26]()*, `[cmsis_svd/model.py]()`

---

## Subsystem Entity Mapping

The following diagram associates natural language architectural concepts with their concrete code entities within the `cmsis_svd` package:

```mermaid
graph LR
    subgraph "Parser Subsystem"
        P1["SVDParser"]
        P2["_get_int"]
        P3["_get_text"]
    end
    subgraph "Model Subsystem"
        M1["SVDDevice"]
        M2["SVDPeripheral"]
        M3["SVDRegister"]
        M4["SVDField"]
    end
    P1 -->| "Instantiates" | M1
    P2 -->| "Converts Values" | M4
    P3 -->| "Extracts Strings" | M2
    M1 -->| "Has Peripherals" | M2
    M2 -->| "Has Registers" | M3
    M3 -->| "Has Fields" | M4
```
*Sources: [cmsis_svd/parser.py:30-73](), [cmsis_svd/parser.py:111-166]()*

---

# Page: XML Parser (parser.py)

# XML Parser (parser.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmsis_svd/parser.py](cmsis_svd/parser.py)

</details>



## Purpose and Scope
This section details the implementation of `cmsis_svd/parser.py`, which acts as the XML parsing engine for the CMSIS-SVD library port. Its primary responsibility is transforming raw CMSIS-SVD XML files into structured Python objects (`SVDDevice`, `SVDPeripheral`, `SVDRegister`, `SVDField`, etc.) that are subsequently consumed by the Ghidra loader scripts [cmsis_svd/parser.py:67-68]().

Sources: [cmsis_svd/parser.py:67-68]()

---

## 1. Helper Functions: `_get_text` and `_get_int`

The parser relies on low-level extraction helpers to safely read XML node attributes and tags without raising exceptions when optional fields are missing.

* `_get_text(node, tag, default=None)`: Attempts to find a child tag within an ElementTree node and returns its `.text` value, falling back to `default` if the tag is absent [cmsis_svd/parser.py:30-36]().
* `_get_int(node, tag, default=None)`: Wraps `_get_text` and parses numeric representations. It supports multiple formats commonly found in vendor SVD files [cmsis_svd/parser.py:38-64]():
  * Hexadecimal values prefixed with `0x` [cmsis_svd/parser.py:43-44]().
  * Binary values prefixed with `#`, including handling vendor-specific wildcard bit patterns (e.g., `#1xx` where `x` is converted to `0`) [cmsis_svd/parser.py:45-55]().
  * Boolean representations where `true` maps to `1` and `false` maps to `0` [cmsis_svd/parser.py:56-59]().
  * Standard decimal integers [cmsis_svd/parser.py:60-61]().

### Number Parsing Logic Flow
```mermaid
graph TD
    Start["_get_int(node, tag)"] --> GetText["_get_text(node, tag)"]
    GetText --> CheckNull{"Value is None?"}
    CheckNull -- Yes --> ReturnDefault["Return default"]
    CheckNull -- No --> StripLower["Strip and lowercase string"]
    StripLower --> CheckHex{"Starts with 0x?"}
    CheckHex -- Yes --> ParseHex["Parse hex string base-16"]
    CheckHex -- No --> CheckBin{"Starts with #?"}
    CheckBin -- Yes --> ParseBin["Replace x with 0 and parse base-2"]
    CheckBin -- No --> CheckBool{"Starts with true/false?"}
    CheckBool -- Yes --> ParseBool["Map true->1, false->0"]
    CheckBool -- No --> ParseDec["Parse decimal integer"]

    Sources: [cmsis_svd/parser.py:38-64]()
```
Sources: [cmsis_svd/parser.py:30-64]()

---

## 2. SVDParser Class & Entrypoints

The `SVDParser` class serves as the main entrypoint for processing SVD files [cmsis_svd/parser.py:67-72]().

* `SVDParser.for_xml_file(cls, path, remove_reserved=False)`: A class method that initializes an `ElementTree` from the given filesystem path and returns an instantiated `SVDParser` object [cmsis_svd/parser.py:70-72]().
* `__init__(self, tree, remove_reserved=False)`: Stores the XML tree root and configuration options such as whether to filter out reserved fields [cmsis_svd/parser.py:106-110]().

Sources: [cmsis_svd/parser.py:67-110]()

---

## 3. Node Parsing Methods

XML node parsing methods traverse the hierarchical structure of the SVD document, converting XML elements into model instances.

| Method Name | Target XML Elements | Created Model Class | Code Reference |
| :--- | :--- | :--- | :--- |
| `_parse_enumerated_value` | `./enumeratedValues/enumeratedValue` | `SVDEnumeratedValue` | [cmsis_svd/parser.py:111-117]() |
| `_parse_field` | `.//field` | `SVDField` | [cmsis_svd/parser.py:119-149]() |
| `_parse_registers` | `.//register` | `SVDRegister` / `SVDRegisterArray` | [cmsis_svd/parser.py:151-166]() |

### XML-to-Object Architecture Mapping

```mermaid
graph TD
    XML["SVD XML File"] -->|SVDParser.for_xml_file| Parser["SVDParser"]
    Parser -->|Calls| ParseReg["_parse_registers"]
    ParseReg -->|Iterates| ParseField["_parse_field"]
    ParseField -->|Iterates| ParseEnum["_parse_enumerated_value"]
    
    ParseEnum -->|Instantiates| ModelEnum["SVDEnumeratedValue"]
    ParseField -->|Instantiates| ModelField["SVDField"]
    ParseReg -->|Instantiates| ModelReg["SVDRegister"]

    Sources: [cmsis_svd/parser.py:70-166]()
```
Sources: [cmsis_svd/parser.py:70-166]()

---

## 4. Dimension (`dim`) and Bit-Range Handling

The parser handles complex SVD features such as register arrays via `dim` attributes and flexible bit range descriptions.

### Field Bit Range Resolution
Within `_parse_field`, bit positions can be specified via `bitRange` (e.g., `[7:0]`), `msb`/`lsb` attributes, or explicit `bitOffset` and `bitWidth` values [cmsis_svd/parser.py:126-138](). The parser normalizes these variations into standard `bit_offset` and `bit_width` properties [cmsis_svd/parser.py:131-137]().

### Dimension Parsing
In `_parse_registers`, the `dim` tag is extracted using `_get_int(register_node, 'dim')` [cmsis_svd/parser.py:158-158](). When present, this indicator dictates whether the parser constructs a single register or an array/cluster structure.

Sources: [cmsis_svd/parser.py:126-158]()

---

# Page: Object Model (model.py)

# Object Model (model.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmsis_svd/model.py](cmsis_svd/model.py)

</details>



## Purpose and Scope

The `cmsis_svd/model.py` module defines the core Python object hierarchy used to represent parsed CMSIS-SVD (System View Description) specifications [cmsis_svd/model.py:1-188](). It provides base classes, element models for devices, peripherals, registers, fields, and enumerated values, along with attribute inheritance handling (`derivedFrom`) and JSON serialization support [cmsis_svd/model.py:50-188]().

Sources: [cmsis_svd/model.py:1-188]()

---

## Core Hierarchy and Base Classes

All SVD model entities inherit from the foundational `SVDElement` class [cmsis_svd/model.py:67-125](). This base class establishes common properties such as parent-child link tracking via `self.parent` [cmsis_svd/model.py:70-71]() and serialization support through custom JSON encoders [cmsis_svd/model.py:50-64]().

Type checking helpers such as `_check_type()` enforce strict parameter types when needed, while `_none_as_empty()` normalizes collection generators [cmsis_svd/model.py:25-48](). The `SVDJSONEncoder` class customizes the standard `json.JSONEncoder` to serialize `SVDElement` instances by introspecting internal attributes and omitting skipped keys defined in `TO_DICT_SKIP_KEYS` [cmsis_svd/model.py:20-64]().

```mermaid
classDiagram
    direction TB
    class SVDElement {
        +object parent
        +_lookup_possibly_derived_attribute(attr)
        +get_derived_from()
        +_get_derived_from(entities, name)
        +to_dict()
    }
    class SVDJSONEncoder {
        +default(obj)
    }
    class SVDEnumeratedValue {
        +string name
        +string description
        +object value
        +bool is_default
    }
    class SVDField {
        +string name
        +string derived_from
        +int bit_offset
        +int bit_width
        +is_enumerated_type
        +is_reserved
    }
    class SVDRegisterArray {
        +int dim
        +int address_offset
    }
    SVDElement <|-- SVDEnumeratedValue
    SVDElement <|-- SVDField
    SVDElement <|-- SVDRegisterArray
    SVDJSONEncoder -- SVDElement : serializes
```
*Figure 1: Class hierarchy of foundational SVD model components in `model.py`.*

Sources: [cmsis_svd/model.py:18-125]()

---

## Inheritance and Attribute Resolution (`derivedFrom`)

CMSIS-SVD allows peripherals, registers, and fields to inherit attributes from other sibling or parent elements using the `derivedFrom` mechanism. The `SVDElement` class implements this dynamic property lookup via `_lookup_possibly_derived_attribute(attr)` [cmsis_svd/model.py:73-106]().

When an attribute lookup occurs, `_lookup_possibly_derived_attribute` checks the element's local private attribute (prefixed with an underscore, e.g., `_access`). If the value is `None`, it climbs the `derived_from` reference chain to resolve the attribute from the parent or ancestor entity [cmsis_svd/model.py:73-95](). For specific register properties stored in `REGISTER_PROPERTY_KEYS`, resolution falls back to the parent container if not explicitly defined on the element itself [cmsis_svd/model.py:21-99]().

```mermaid
graph TD
    AttrRequest[""CodeRequest: getattr(field, "access")""] --> Lookup[""SVDElement._lookup_possibly_derived_attribute(attr)""]
    Lookup --> CheckLocal[""Check local _access attribute""]
    CheckLocal -->|""Value Found""| ReturnVal[""Return local value""]
    CheckLocal -->|""None / Missing""| CheckDerived[""Check get_derived_from()""]
    CheckDerived -->|""Derived Entity Exists""| ResolveAncestor[""Fetch attribute from ancestor""]
    CheckDerived -->|""No derived_from""| CheckParent[""Check REGISTER_PROPERTY_KEYS against parent""]
    CheckParent --> ReturnVal
    ResolveAncestor --> ReturnVal
```
*Figure 2: Attribute resolution flow linking client code requests to base-class `_lookup_possibly_derived_attribute` evaluation.*

Sources: [cmsis_svd/model.py:21-125]()

---

## Component Classes (`SVDField` and `SVDRegisterArray`)

Specific XML nodes are modeled as specialized subclasses of `SVDElement`:

- **`SVDEnumeratedValue`**: Represents allowed bitfield values and descriptions, capturing `name`, `description`, `value`, and `is_default` flags [cmsis_svd/model.py:127-134]().
- **`SVDField`**: Represents a bit-range within a register (`bit_offset`, `bit_width`), handling access permissions, enumerated values, and derived inheritance via `get_derived_from()` [cmsis_svd/model.py:136-162](). Properties like `is_enumerated_type` and `is_reserved` provide quick inspection helpers [cmsis_svd/model.py:163-171]().
- **`SVDRegisterArray`**: Represents repeated register structures defined with dimension parameters (`dim`, `dim_indices`, `dim_increment`) [cmsis_svd/model.py:173-188]().

Sources: [cmsis_svd/model.py:127-188]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SVD-Loader.py](SVD-Loader.py)
- [cmsis_svd/model.py](cmsis_svd/model.py)
- [cmsis_svd/parser.py](cmsis_svd/parser.py)

</details>



This page provides formal technical definitions for core industry standards, reverse engineering frameworks, and internal codebase entities utilized throughout the SVD-Loader-Ghidra project. Each entry details its conceptual role and maps the term to its concrete implementation and code pointers.

---

## 1. External Standards and Frameworks

### CMSIS-SVD (Cortex Microcontroller Software Interface Standard - System View Description)
An XML-based standard defined by ARM that describes the memory layout, peripheral registers, fields, and interrupts of ARM Cortex-M microcontrollers. 
- **Code Reference**: Parsed via `SVDParser` in `[cmsis_svd/parser.py:67-73]()` and instantiated into Python object models in `[cmsis_svd/model.py:1-188]()`.

### Ghidra
An open-source software reverse engineering (SRE) suite developed by the National Security Agency (NSA). Ghidra provides program analysis, disassembly, and decompiler engines, exposed to extension scripts via a Java/Jython API.
- **Code Reference**: Interacted with via Ghidra API imports in `[SVD-Loader.py:14-19]()` using runtime environment handles like `currentProgram`.

Sources: `[SVD-Loader.py:14-19](), [cmsis_svd/parser.py:67-73](), [cmsis_svd/model.py:1-188]()`

---

## 2. Codebase Entities and Data Structures

### MemoryRegion
A helper class defined to represent a continuous block of memory assigned to one or more peripherals. Because certain SVD specifications contain overlapping peripheral address definitions, `MemoryRegion` tracks start and end offsets and provides routines for combining overlapping regions (`combine_with`, `combine_from`, `overlaps`) prior to Ghidra block creation.
- **Code Reference**: Defined at `[SVD-Loader.py:21-61]()`, with reduction logic implemented in `[SVD-Loader.py:63-74]()`.

### SVDParser
The primary entrypoint class for reading and mapping SVD XML files into hierarchical Python object trees. It implements class methods such as `for_xml_file` to initialize `ElementTree` parses and delegates child node extraction (e.g., registers, fields, enumerations) to internal parser methods.
- **Code Reference**: Defined at `[cmsis_svd/parser.py:67-110]()` and parsing methods through `[cmsis_svd/parser.py:111-166]()`.

### SVDElement and Derived Models
The base class for all parsed SVD elements (`SVDDevice`, `SVDPeripheral`, `SVDRegister`, `SVDField`, etc.). It implements attribute lookup inheritance (`_lookup_possibly_derived_attribute`) to handle the SVD `derivedFrom` property, allowing child elements to inherit properties from parent or prototype definitions.
- **Code Reference**: `SVDElement` is defined at `[cmsis_svd/model.py:67-125]()`, with specialized subclasses like `SVDField` at `[cmsis_svd/model.py:136-172]()`.

### Peripherals Namespace
A dedicated symbol namespace created inside the Ghidra program's symbol table to scope all generated peripheral labels, preventing collisions with global program symbols.
- **Code Reference**: Initialized in `[SVD-Loader.py:113-116]()` and applied to peripheral symbol creation at `[SVD-Loader.py:195-198]()`.

### StructureDataType
A Ghidra data type model used to dynamically construct complex C-like structures representing the memory map of peripheral registers. Peripheral sizes are computed via `calculate_peripheral_size`, and individual registers are injected using `replaceAtOffset`.
- **Code Reference**: Structure creation and population logic resides in `[SVD-Loader.py:76-81]()` and `[SVD-Loader.py:168-189]()`.

Sources: `[SVD-Loader.py:21-81](), [SVD-Loader.py:113-116](), [SVD-Loader.py:168-198](), [cmsis_svd/parser.py:67-166](), [cmsis_svd/model.py:67-172]()`

---

## 3. Architecture Mapping Diagrams

The following diagrams bridge natural language domain concepts to their exact code symbols, classes, and file locations within the codebase.

### Diagram 1: Parsing and Object Model Mapping
```mermaid
graph TD
    A["CMSIS-SVD XML File"] -->| "Parsed by" | B["SVDParser (cmsis_svd/parser.py:67)" ]
    B -->| "Instantiates" | C["SVDDevice (cmsis_svd/model.py)" ]
    C -->| "Contains" | D["SVDPeripheral (cmsis_svd/model.py)" ]
    D -->| "Contains" | E["SVDRegister (cmsis_svd/model.py)" ]
    E -->| "Contains" | F["SVDField (cmsis_svd/model.py:136)" ]
    C -.->| "Inheritance resolution" | G["SVDElement._lookup_possibly_derived_attribute (cmsis_svd/model.py:73)" ]
```
Sources: `[cmsis_svd/parser.py:67-73](), [cmsis_svd/model.py:67-136]()`

### Diagram 2: Ghidra Integration and Memory Mapping
```mermaid
graph TD
    H["SVDPeripheral List"] -->| "Checked via calculate_peripheral_size" | I["SVD-Loader.py:76"]
    I -->| "Mapped to" | J["MemoryRegion (SVD-Loader.py:21)"]
    J -->| "Reduced by" | K["reduce_memory_regions (SVD-Loader.py:63)"]
    K -->| "Creates uninitialized block" | L["currentProgram.memory.createUninitializedBlock (SVD-Loader.py:139)"]
    H -->| "Generates structure" | M["StructureDataType (SVD-Loader.py:169)"]
    M -->| "Added to DTM and Symbol Table" | N["Peripherals Namespace (SVD-Loader.py:113)"]
```
Sources: `[SVD-Loader.py:21-81](), [SVD-Loader.py:113-169]()`