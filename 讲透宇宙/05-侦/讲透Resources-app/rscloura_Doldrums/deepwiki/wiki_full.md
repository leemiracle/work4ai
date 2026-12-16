# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logo.png](logo.png)
- [src/main.py](src/main.py)

</details>



Doldrums is a specialized reverse-engineering tool designed to parse and extract Dart and Flutter class definitions, function signatures, and native code offsets from Android `libapp.so` Ahead-Of-Time (AOT) binaries [README.md:6](). This page provides a high-level architectural summary of the Doldrums tool, linking to child pages for deeper technical dives into its installation, command-line interface, and parsing pipeline.

Sources: `README.md:6-6`, `src/main.py:1-87`

---

## 1.1. Getting Started & CLI Usage

Doldrums relies on external ELF parsing primitives [README.md:12-14]() and provides a straightforward command-line interface to ingest target binaries [README.md:17-22](). The tool extracts isolate snapshots and formats them into human-readable Dart class structures complete with absolute instruction offsets [README.md:24-37](). Verbose execution flags are supported for newer snapshot versions [README.md:19](), [src/main.py:80-84]().

For installation prerequisites (`pyelftools`), command-line invocation syntax (`python3 src/main.py [-v] libapp.so output`), environment configurations, and expected output formats, see [Getting Started & CLI Usage](#1.1).

Sources: `README.md:10-38`, `src/main.py:77-87`

---

## 1.2. End-to-End Parsing Pipeline

The execution flow begins in `src/main.py` [src/main.py:1-86](), where the ELF file is parsed, AOT symbols are isolated via `BaseConstants.kAppAOTSymbols`, and snapshot headers are inspected to extract the 32-byte snapshot hash [src/main.py:12-36](). Based on this hash, Doldrums dynamically dispatches version-specific modules using `importlib` before constructing VM and isolate snapshot trees [src/main.py:33-60]() and writing the final structured class dump [src/main.py:61-75]().

For detailed information on ELF section scanning, snapshot hash verification, dynamic module routing, and class dumping routines, see [End-to-End Parsing Pipeline](#1.2).

Sources: `src/main.py:12-75`

---

## Architecture Overview

The following diagrams illustrate the core architectural components of Doldrums and how data flows from the raw ELF file through the version-dispatch layer and into the resolver and formatting engine.

### System Architecture & Entry Flow

```mermaid
graph TD
    CLI["CLIInput"] --> parseELF["parseELF [src/main.py:12-31]"]
    parseELF --> loadLibraries["loadLibraries [src/main.py:33-60]"]
    loadLibraries --> Snapshot["Snapshot [src/main.py:28-30]"]
    Snapshot --> DartClass["DartClass [src/main.py:72-72]"]
    DartClass --> dump["dump [src/main.py:61-75]"]
```
Sources: `src/main.py:12-75`

### Ingestion & Version Dispatch Pipeline

```mermaid
graph TD
    ELF["ELFFile [src/main.py:13-13]"] --> SymTable["SymbolTableSection [src/main.py:15-16]"]
    SymTable --> AOT["BaseConstants.kAppAOTSymbols [src/main.py:19-24]"]
    AOT --> Hash["snapshotHash [src/main.py:35-36]"]
    Hash --> Dispatch["SUPPORTED_SNAPSHOT [src/main.py:38-41]"]
    Dispatch --> ModLoad["importlib.import_module [src/main.py:48-50]"]
    ModLoad --> Isolate["Snapshot [src/main.py:28-30]"]
```
Sources: `src/main.py:12-59`

---

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [logo.png](logo.png)

</details>



This section covers the setup, prerequisites, command-line interface (CLI) invocation, expected output formats, and environment configuration for Doldrums. Doldrums is designed to parse Dart AOT snapshots embedded within Android Flutter binaries (`libapp.so`) and dump structural class definitions along with their native instruction offsets [README.md:6]().

Sources: [README.md:1-42](), [.gitignore:1-152]()

---

## 1. Prerequisites and Installation

Doldrums is written in Python 3 and relies on `pyelftools` to parse ELF binary structures contained within Android shared libraries. 

### Python Environment Setup
Ensure Python 3 is installed. The primary external dependency required for ELF segment and section header parsing is `pyelftools` [README.md:10-15]().

```bash
pip3 install pyelftools
```

### Development Environment & Version Control (`.gitignore`)
When setting up a development workspace, standard Python bytecode caches, virtual environments, and build directories are excluded by the repository's [.gitignore]() configuration. 

```mermaid
graph TD
    A["Developer Environment"] --> B["pyelftools Package"]
    B --> C["src/main.py Entrypoint"]
    C --> D["libapp.so Binary Target"]

    subgraph "Ignored Artifacts"
        E["__pycache__/"]
        F["*.py[cod]"]
        G[".env / venv/"]
    end
<hr/>
Sources: [.gitignore:1-152](), [README.md:10-15]()
```

Sources: [.gitignore:1-152](), [README.md:10-15]()

---

## 2. Command-Line Invocation

The primary entry point for executing analysis runs is `src/main.py`. The tool accepts the target compiled AOT binary (`libapp.so`) and writes the resolved class structures to a designated output text file [README.md:17-22]().

### Invocation Syntax
```bash
python3 src/main.py [-v] libapp.so output
```

### Arguments and Options
* `python3 src/main.py`: Invokes the core processing script [README.md:21]().
* `-v` (Optional): Enables verbose parsing mode. Note that the verbose flag is specifically supported and functional for Dart snapshot v2.12 modules [README.md:19]().
* `libapp.so`: The target Flutter AOT shared object file containing the Dart VM and isolate snapshots [README.md:6]().
* `output`: The destination file path where resolved class definitions will be serialized [README.md:19]().

```mermaid
graph TD
    CLI["Command Line Interface"] -->|"python3 src/main.py [-v]"| MainScript["src/main.py"]
    MainScript -->|"Reads ELF Sections"| ELFParser["pyelftools ELF Parser"]
    ELFParser -->|"Extracts AOT Blobs"| TargetBinary["libapp.so"]
    MainScript -->|"Writes Class Dump"| OutputFile["output File"]

    subgraph "Execution Flow"
        MainScript
        ELFParser
    end
<hr/>
Sources: [README.md:17-22]()
```

Sources: [README.md:17-22]()

---

## 3. Output Format & Code Offsets

Upon successful deserialization of the isolate snapshot, Doldrums outputs a structured text representation resembling standard Dart class declarations. Each method entry includes its absolute file offset inside `libapp.so`, enabling direct native reverse engineering [README.md:24-37]().

### Example Output Structure
```dart
class MyApp extends StatelessWidget {
    Widget build(DynamicType, DynamicType) {
        Code at absolute offset: 0xec85c
    }

    String myPrint(DynamicType, DynamicType) {
        Code at absolute offset: 0xeca80
    }
}
```

### Absolute Offset Interpretation
The `Code at absolute offset` field specifies the precise byte offset into the `libapp.so` binary where the compiled native machine instructions for that function begin [README.md:37](). Analysts can feed this address directly into disassemblers such as IDA Pro or Ghidra.

Sources: [README.md:24-37]()

---

## 4. Supported Dart Versions & Constraints

Doldrums is built primarily to target Dart version 2.10 releases used in early-to-mid Flutter Android builds, with extended support modules for v2.12 [README.md:6]() [README.md:19](). 

* **Dart 2.10**: Fully supported base target for isolate snapshot parsing, class table reconstruction, and symbol extraction [README.md:6]().
* **Dart 2.12**: Supported with additional capabilities, including enhanced verbose logging (`-v`) for type systems and function signatures [README.md:19]().

Sources: [README.md:6](), [README.md:19]()

---

# Page: End-to-End Parsing Pipeline

# End-to-End Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BaseConstants.py](src/BaseConstants.py)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope
This page details the core orchestration logic implemented in `src/main.py` [src/main.py:1-86](), which serves as the entry point for the Doldrums parsing pipeline. It describes how input ELF binaries (`libapp.so`) are ingested via `pyelftools`, how AOT data and instruction symbols are located using `src/BaseConstants.py` [src/BaseConstants.py:1-14](), how snapshot hashes are extracted to dynamically bind version-specific modules via `importlib`, and how the resulting class definitions and summaries are formatted and dumped to disk.

Sources: `src/main.py:1-87](), [src/BaseConstants.py:1-14]()`

---

## ELF Ingestion and Symbol Location
The pipeline begins in `src/main.py` with `parseELF(fname, **kwargs)` [src/main.py:12-31](), which opens the target file as an `ELFFile` container using `pyelftools` [src/main.py:12-13](). It iterates through ELF sections to locate all instances of `SymbolTableSection` [src/main.py:14-15]() and builds a symbol map linking symbol names to their respective ELF symbol entries [src/main.py:16]().

Using `BaseConstants.kAppAOTSymbols` [src/BaseConstants.py:9-14](), the function locates four critical AOT symbols (`_kDartVmSnapshotData`, `_kDartVmSnapshotInstructions`, `_kDartIsolateSnapshotData`, and `_kDartIsolateSnapshotInstructions`) [src/main.py:19](). For each symbol, it identifies the enclosing ELF section by comparing address ranges (`st_value - sh_addr`) [src/main.py:20-21](), extracts the exact raw byte blob based on section data and symbol size [src/main.py:22-23](), and records both the blob bytes and absolute virtual memory offsets (`st_value`) [src/main.py:24]().

Title: ELF Ingestion and Symbol Extraction Pipeline
```mermaid
graph TD
    A["ELFFile(open(fname))"] --> B["SymbolTableSection"]
    B --> C["symbols_dict"]
    C --> D["BaseConstants.kAppAOTSymbols"]
    D --> E["parseELF"]
    E --> F["VM_Snapshot_Data_Blob"]
    E --> G["VM_Snapshot_Instructions_Blob"]
    E --> H["Isolate_Snapshot_Data_Blob"]
    E --> I["Isolate_Snapshot_Instructions_Blob"]
```
Sources: `src/main.py:12-31](), [src/BaseConstants.py:9-14]()`

---

## Snapshot Hash Detection and Dynamic Version Dispatch
Immediately after extracting the VM data blob (`blobs[0]`), `parseELF()` invokes `loadLibraries(blobs[0])` [src/main.py:26,33-60](). This function reads the snapshot header to determine which version-specific parser modules must be loaded. 

Inside `loadLibraries()`, a `BytesIO` stream is initialized over the VM blob [src/main.py:33-34](). Per the layout, it seeks to offset `20` to read a `32`-byte snapshot hash string (`snapshotHash`) [src/main.py:35-36](). The hash is checked against hardcoded dictionaries: `SUPPORTED_SNAPSHOT` (mapping hashes for Dart v2.10 and v2.12) and `WIP_SNAPSHOT` (for work-in-progress versions) [src/main.py:38-45](). If recognized, `importlib.import_module()` dynamically imports the corresponding version package modules (`Snapshot`, `Resolver`, and `ClassId`) [src/main.py:47-50]().

Title: Version Dispatch and Dynamic Module Loading
```mermaid
graph TD
    A["parseELF"] -->|blobs[0]| B["loadLibraries"]
    B --> C["BytesIO(blob)"]
    C --> D["stream.seek(20)"]
    D --> E["snapshotHash_read_32_bytes"]
    E --> F{"SUPPORTED_SNAPSHOT"}
    F -->|Match| G["importlib.import_module(version.Snapshot)"]
    F -->|Match| H["importlib.import_module(version.Resolver)"]
    F -->|Match| I["importlib.import_module(version.ClassId)"]
    F -->|WIP Match| J["Raise_WIP_Exception"]
    F -->|No Match| K["Raise_Unsupported_Exception"]
```
Sources: `src/main.py:33-60]()`

---

## Snapshot Instantiation and Class Dumping
Once version modules are bound to global variables (`Snapshot`, `DartClass`), control returns to `parseELF()` [src/main.py:56-60]() which instantiates the VM and Isolate `Snapshot` objects [src/main.py:28-29]():
- `vm = Snapshot(blobs[0], offsets[0], blobs[1], offsets[1])` [src/main.py:28]()
- `isolate = Snapshot(blobs[2], offsets[2], blobs[3], offsets[3], vm)` [src/main.py:29]()

The fully parsed `isolate` object is returned to the main execution flow and passed to `dump(isolate, output)` [src/main.py:31,61,85-86](). The `dump()` function writes an ASCII banner to the destination file, outputs the high-level snapshot summary via `snapshot.getSummary()` [src/main.py:61-69](), and iterates through all resolved classes in `snapshot.classes.values()` [src/main.py:70-71](). For each class, it instantiates `DartClass(snapshot, clazz)` [src/main.py:72]() and writes its string representation to the file before closing it [src/main.py:73-75]().

Title: End-to-End Execution and Output Dumper
```mermaid
graph TD
    A["parseELF"] -->|isolate_Snapshot| B["dump(snapshot, output)"]
    B --> C["snapshot.getSummary()"]
    B --> D["snapshot.classes.values()"]
    D --> E["DartClass(snapshot, clazz)"]
    E --> F["str(dartClass)"]
    F --> G["OutputFile_Write"]
```
Sources: `src/main.py:28-31,61-75,85-86]()`

---

# Page: ELF Ingestion & Version Dispatch

# ELF Ingestion & Version Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BaseConstants.py](src/BaseConstants.py)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope
This page provides an overview of the version-agnostic ingestion layer of the Doldrums codebase located in `src/`. This layer is responsible for parsing target ELF binaries (`libapp.so`), locating Dart AOT snapshot symbols, extracting raw memory blobs, decoding snapshot headers, identifying the target Dart SDK version hash, and dynamically routing execution to the appropriate version-specific modules. 

For deep technical details, refer to the child pages:
- [AOT Symbols and Blob Extraction](#2.1)
- [Snapshot Header and Version Detection](#2.2)

---

## Overview of Version-Agnostic Layer

The ingestion and dispatch system acts as the bridge between native ELF container formats and version-specific snapshot deserializers. Using the `pyelftools` library, Doldrums scans the section and symbol tables of a target binary to locate four mandatory Dart AOT symbols (`_kDartVmSnapshotData`, `_kDartVmSnapshotInstructions`, `_kDartIsolateSnapshotData`, and `_kDartIsolateSnapshotInstructions`) [src/main.py:12-25](). 

Once the VM snapshot blob is extracted, its header is read to extract a 32-byte snapshot hash [src/main.py:33-36](). This hash dictates which version package (`v2_10`, `v2_12`, etc.) is dynamically imported via Python's `importlib` to handle subsequent parsing [src/main.py:38-55]().

```mermaid
graph TD
    A["ELFFile(fname)"] --> B["parseELF(fname)"]
    B --> C["SymbolTableSection"]
    C --> D["kAppAOTSymbols"]
    D --> E["ExtractBlobsAndOffsets"]
    E --> F["loadLibraries(blob)"]
    F --> G["importlib.import_module"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Title: ELF Ingestion and Dispatch Pipeline*

Sources: [src/main.py:12-60](), [src/BaseConstants.py:9-14]()

---

## 2.1 AOT Symbols and Blob Extraction

The `BaseConstants.py` module defines the constant array `kAppAOTSymbols`, which enumerates the exact symbol names generated by the Dart AOT compiler for VM and isolate blobs [src/BaseConstants.py:9-14](). During ELF parsing, `parseELF` iterates over these symbol names, locates their corresponding ELF sections, and slices out the exact binary payloads and memory addresses [src/main.py:18-25]().

For detailed information on section/symbol scanning algorithms, byte slicing, and the structural differences between VM and isolate data/instructions blobs and offsets, see [AOT Symbols and Blob Extraction](#2.1).

Sources: [src/BaseConstants.py:9-14](), [src/main.py:12-25]()

---

## 2.2 Snapshot Header and Version Detection

Snapshot header parsing relies on layout constants defined in `BaseConstants.py` (such as `kMagicOffset`, `kLengthOffset`, `kKindOffset`, and `hashSize`) [src/BaseConstants.py:1-8](). `loadLibraries` reads the VM snapshot stream at offset 20 to extract the 32-byte snapshot hash [src/main.py:33-36](). This hash is cross-referenced against `SUPPORTED_SNAPSHOT` and `WIP_SNAPSHOT` lookup tables to dynamically load the correct version modules [src/main.py:38-55]().

```mermaid
graph TD
    H["BytesIO(blob)"] --> I["StreamSeek20"]
    I --> J["Read32ByteSnapshotHash"]
    J --> K{"SUPPORTED_SNAPSHOT?"}
    K -- Yes --> L["ImportVersionModule"]
    K -- No --> M{"WIP_SNAPSHOT?"}
    M -- Yes --> N["RaiseWIPException"]
    M -- No --> O["RaiseUnsupportedException"]

    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
```
*Title: Snapshot Hash Evaluation and Dispatch Flow*

For detailed information on header field sizes, snapshot hash catalogs, and dynamic module binding, see [Snapshot Header and Version Detection](#2.2).

Sources: [src/BaseConstants.py:1-8](), [src/main.py:33-55]()

---

# Page: AOT Symbols and Blob Extraction

# AOT Symbols and Blob Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BaseConstants.py](src/BaseConstants.py)
- [src/main.py](src/main.py)

</details>



The purpose of this page is to detail how Doldrums parses ELF binaries to locate Dart Ahead-Of-Time (AOT) symbols, extract snapshot blobs, and establish the foundational memory offsets required for subsequent snapshot deserialization.

---

## 1. The `kAppAOTSymbols` Registry

Dart AOT-compiled Flutter applications (`libapp.so`) embed four essential global symbols that represent the VM and isolate snapshots (both data and instructions). These symbols are tracked centrally in `src/BaseConstants.py` under the `kAppAOTSymbols` list [src/BaseConstants.py:9-14]().

| Symbol Name | Role | Target Component |
| :--- | :--- | :--- |
| `_kDartVmSnapshotData` | Heap metadata, classes, objects for the Dart VM | VM Snapshot (Data) |
| `_kDartVmSnapshotInstructions` | Native machine code blocks for the Dart VM | VM Snapshot (Instructions) |
| `_kDartIsolateSnapshotData` | Heap metadata, classes, objects for the application isolate | Isolate Snapshot (Data) |
| `_kDartIsolateSnapshotInstructions` | Native machine code blocks for the application isolate | Isolate Snapshot (Instructions) |

Sources: `[src/BaseConstants.py:9-14]()`

---

## 2. ELF Parsing and Symbol Scanning Implementation

The core ingestion logic resides in `src/main.py` within the `parseELF` function [src/main.py:12-31](). It uses the `pyelftools` library to parse the ELF container, locate symbol table sections, and slice out the exact binary blobs for each AOT symbol.

### Algorithm Steps
1. **ELF File Opening**: `ELFFile` opens the target binary in binary read mode (`'rb'`) [src/main.py:13]().
2. **Symbol Table Extraction**: Iterates through ELF sections to find instances of `SymbolTableSection` [src/main.py:14-15]() and constructs a dictionary mapping symbol names to their entries [src/main.py:16]().
3. **Section Mapping**: For each symbol in `BaseConstants.kAppAOTSymbols`, `parseELF` locates the enclosing ELF section by verifying where the symbol's virtual address (`st_value`) falls within a section's address range (`sh_addr` to `sh_addr + data_size`) [src/main.py:19-21]().
4. **Blob Slicing**: Extracts the exact byte blob using the symbol's offset relative to the section start and its size (`st_size`) [src/main.py:22-24]().
5. **Snapshot Instantiation**: Passes the extracted data and instruction blobs along with their absolute memory offsets into the `Snapshot` constructor for both the VM and the Isolate [src/main.py:28-29]().

```mermaid
title "ELF Ingestion and Blob Extraction Pipeline"
graph TD
    A["ELFFile(open fname)"] --> B["iter_sections()"]
    B --> C["SymbolTableSection"]
    C --> D["symbols dictionary"]
    D --> E["BaseConstants.kAppAOTSymbols"]
    E --> F["parseELF()"]
    F --> G["section.data() slicing"]
    G --> H["blobs and offsets lists"]
    H --> I["Snapshot(vm_data, vm_offsets, ...)"]
    H --> J["Snapshot(isolate_data, isolate_offsets, ...)"]

    classDef default font-family:monospace;
```
Sources: `[src/main.py:12-31]`, `[src/BaseConstants.py:9-14]()`

---

## 3. VM vs. Isolate Data and Instructions Blobs

Once the four blobs are extracted from the ELF sections, they are paired into two hierarchical `Snapshot` objects [src/main.py:28-29]().

```mermaid
title "Snapshot Blob Architecture"
graph TD
    subgraph "Virtual Machine"
        VMData["_kDartVmSnapshotData<br/>(Heap & Metadata)"]
        VMInst["_kDartVmSnapshotInstructions<br/>(Machine Code)"]
    end

    subgraph "Application Isolate"
        IsoData["_kDartIsolateSnapshotData<br/>(Isolate Heap & Classes)"]
        IsoInst["_kDartIsolateSnapshotInstructions<br/>(Isolate Machine Code)"]
    end

    Parser["parseELF(fname)"] --> VMData
    Parser --> VMInst
    Parser --> IsoData
    Parser --> IsoInst
    
    IsoData -->|References VM| VMData

    classDef default font-family:monospace;
```

### Data vs. Instructions Blobs
* **Data Blobs (`_kDartVmSnapshotData`, `_kDartIsolateSnapshotData`)**: Contain serialized object graphs, class definitions, constant pools, and metadata. The isolate data blob relies on the VM snapshot data as a parent context during deserialization.
* **Instructions Blobs (`_kDartVmSnapshotInstructions`, `_kDartIsolateSnapshotInstructions`)**: Contain raw, compiled machine code instructions (e.g., ARM64, x86_64). These are referenced by code objects within the data heap via absolute code offsets.

Sources: `[src/main.py:12-31]`, `[src/BaseConstants.py:9-14]()`

---

# Page: Snapshot Header and Version Detection

# Snapshot Header and Version Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)
- [src/v2_10/Constants.py](src/v2_10/Constants.py)

</details>



This page details the structural layout of Dart AOT snapshot headers, the extraction of the 32-byte snapshot hash, and the dynamic version detection and dispatch mechanism using `importlib` that allows Doldrums to support multiple Dart SDK versions.

Sources: `[src/main.py:33-60]`, `[src/v2_10/Constants.py:1-8]()`

---

## Snapshot Header Layout Constants

The Dart VM AOT snapshot begins with a standardized binary header containing magic numbers, length fields, snapshot kind identifiers, and a unique 32-byte hash identifying the exact Dart SDK commit or version [src/v2_10/Constants.py:1-8](). 

As defined in `src/v2_10/Constants.py`, the header fields are structured sequentially:
- `kMagicOffset` (`0`) with size `kMagicSize` (`4`) [src/v2_10/Constants.py:1-2]()
- `kLengthOffset` (`4`) with size `kLengthSize` (`8`) [src/v2_10/Constants.py:3-4]()
- `kKindOffset` (`12`) with size `kKindSize` (`8`) [src/v2_10/Constants.py:5-6]()
- Total header size `kHeaderSize` is `20` bytes [src/v2_10/Constants.py:7]()
- Immediately following the header at offset 20 is the 32-byte `snapshotHash` [src/main.py:35-36](), `[src/v2_10/Constants.py:8]()`.

```mermaid
graph TD
    sub5["Bytes0to4"] -->|"kMagicOffset"| node1["kMagicOffset"]
    sub5 -->|"kLengthOffset"| node2["kLengthOffset"]
    sub5 -->|"kKindOffset"| node3["kKindOffset"]
    sub5 -->|"Offset20"| node4["snapshotHash"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Snapshot Header Byte Layout Mapping*

Sources: `[src/main.py:33-36]`, `[src/v2_10/Constants.py:1-8]()`

---

## Hash Extraction and Version Routing

When `parseELF()` extracts the VM data blob, it invokes `loadLibraries(blobs[0])` to inspect the header and determine which version-specific parsing modules must be loaded [src/main.py:26-36](). 

The function reads 32 bytes starting at stream offset `20` and decodes the result into a UTF-8 string representing the `snapshotHash` [src/main.py:34-36]():

```python
stream = BytesIO(blob)
stream.seek(20)
snapshotHash = stream.read(32).decode('UTF-8')
```
*Reference: `[src/main.py:33-36]()`*

Sources: `[src/main.py:33-36]()`

---

## Supported and WIP Snapshot Tables

Doldrums maintains mapping dictionaries inside `loadLibraries()` to associate known snapshot hashes with their respective version packages (`v2_10`, `v2_12`, and work-in-progress packages like `v2_13`) [src/main.py:38-45]().

- `SUPPORTED_SNAPSHOT`: Maps production-ready hashes to target package directories (e.g., `"8ee4ef7a67df9845fba331734198a953"` maps to `"v2_10"`, and `"5b97292b25f0a715613b7a28e0734f77"` maps to `"v2_12"`) [src/main.py:38-41]().
- `WIP_SNAPSHOT`: Maps experimental or partially supported hashes that will raise an exception indicating work-in-progress status [src/main.py:43-45](), `[src/main.py:51-52]()`.

Sources: `[src/main.py:38-45]()`

---

## Dynamic Dispatch via `importlib`

Once the `snapshotHash` is evaluated against `SUPPORTED_SNAPSHOT`, `importlib.import_module()` dynamically loads the corresponding version package modules (`Snapshot`, `Resolver`, and `ClassId`) at runtime [src/main.py:47-50]().

```mermaid
graph TD
    sub1["parseELF"] -->|"Calls"| sub2["loadLibraries"]
    sub2 -->|"ReadsHash"| sub3["snapshotHash"]
    sub3 -->|"MatchesSUPPORTED_SNAPSHOT"| sub4["importlib.import_module"]
    sub4 -->|"LoadsSnapshot"| sub5["Snapshot"]
    sub4 -->|"LoadsResolver"| sub6["Resolver"]
    sub4 -->|"LoadsClassId"| sub7["ClassId"]
    sub3 -->|"MatchesWIP_SNAPSHOT"| sub8["RaiseException"]
    sub3 -->|"UnknownHash"| sub9["RaiseUnsupportedException"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Dynamic Module Import and Version Dispatch Pipeline*

The resolved modules are dynamically bound to global references (`Snapshot`, `DartClass`), enabling version-agnostic execution in `parseELF()` and `dump()` [src/main.py:56-60]().

Sources: `[src/main.py:33-60]()`

---

# Page: Snapshot Deserialization Engine

# Snapshot Deserialization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Cluster.py](src/v2_10/Cluster.py)
- [src/v2_10/Snapshot.py](src/v2_10/Snapshot.py)

</details>



The snapshot deserialization engine is responsible for parsing serialized Dart VM and isolate heap streams from AOT binaries into structured, traversable Python object graphs. Operating across version-specific packages like `src/v2_10/` and `src/v2_12/`, the engine handles stream navigation, header verification, architecture-specific constants configuration, and two-pass object allocation and filling via cluster handlers.

For details on how individual sub-components operate, refer to the child pages:
- Snapshot Reader: [Snapshot Reader](#3.1)
- Cluster Deserializers: [Cluster Deserializers](#3.2)
- Class IDs and Type Classification: [Class IDs and Type Classification](#3.3)
- Low-Level Support Modules: [Low-Level Support Modules](#3.4)

---

## 3.1. Snapshot Reader

The core orchestration of the snapshot parsing process is driven by the `Snapshot` class defined in `src/v2_10/Snapshot.py`. It accepts raw binary heap data, reads and validates the header, sets up architectural word sizes and alignment rules, establishes base pre-allocated objects, and executes the multi-phase cluster allocation and reference-filling passes.

```mermaid
graph TD
    subcode ["Snapshot.__init__"]
    parseH ["Snapshot.parseHeader"]
    fieldS ["Snapshot.fieldSetup"]
    baseObj ["Snapshot.addBaseObjects"]
    allocC ["Snapshot.readClusterAlloc"]
    fillC ["cluster.readFill"]

    subcode --> parseH
    parseH --> fieldS
    fieldS --> baseObj
    baseObj --> allocC
    allocC --> fillC
```
*Figure 1: High-level initialization flow of the `Snapshot` reader pipeline.*

Sources: `[src/v2_10/Snapshot.py:10-41]`, `[src/v2_10/Snapshot.py:42-54]`

For complete details on stream reading, header/kind parsing, reference table mechanics, and `getSummary()` generation, see [Snapshot Reader](#3.1).

---

## 3.2. Cluster Deserializers

Heap objects in Doldrums are grouped into serialization clusters managed by `Cluster.py`. The engine routes class IDs (`cid`) via `getDeserializerForCid()` to distinct handlers that instantiate appropriate deserializers for classes, functions, code objects, object pools, instances, and typed data blocks.

```mermaid
graph TD
    getCid ["Cluster.getDeserializerForCid"]
    alloc ["readAlloc"]
    fill ["readFill"]
    classDeser ["ClassDeserializer"]
    patchDeser ["PatchClassDeserializer"]
    roDeser ["RODataDeserializer"]

    getCid --> classDeser
    getCid --> patchDeser
    getCid --> roDeser
    classDeser --> alloc
    classDeser --> fill
```
*Diagram 2: Cluster dispatch and lifecycle phases.*

Sources: `[src/v2_10/Cluster.py:9-22]`, `[src/v2_10/Cluster.py:33-47]`

For detailed breakdowns of `readAlloc`/`readFill` passes and the complete catalog of per-CID deserializers, see [Cluster Deserializers](#3.2).

---

## 3.3. Class IDs and Type Classification

The deserialization engine maps raw numeric identifiers to Dart runtime structures using `ClassId` enums and classification helpers. This includes identifying core types, typed-data base/view/external buffers, foreign function interface (FFI) bindings, WebAssembly (WASM) classes, and performing remainder arithmetic against architectural constants.

Sources: `[src/v2_10/ClassId.py:1-50]`, `[src/v2_10/Cluster.py:4-8]`

For a full categorization of class IDs, typed data flags, and arithmetic rules, see [Class IDs and Type Classification](#3.3).

---

## 3.4. Low-Level Support Modules

Low-level stream navigation, numeric decoding, word-size adjustments, alignment calculations, and unboxed field bitmasks are handled by support modules. These include `Constants.py`, `Utils.py` (with `StreamUtils`, `DecodeUtils`, `NumericUtils`), `TypedData.py`, and `UnboxedFieldBitmap.py`.

Sources: `[src/v2_10/Utils.py:1-40]`, `[src/v2_10/UnboxedFieldBitmap.py:1-25]`

For detailed technical references on stream helpers, primitive decoding routines, and bitfield parsing, see [Low-Level Support Modules](#3.4).

---

# Page: Snapshot Reader

# Snapshot Reader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Kind.py](src/v2_10/Kind.py)
- [src/v2_10/Snapshot.py](src/v2_10/Snapshot.py)
- [src/v2_12/Kind.py](src/v2_12/Kind.py)
- [src/v2_12/Snapshot.py](src/v2_12/Snapshot.py)

</details>



The snapshot reader module (`Snapshot.py`) serves as the core deserialization orchestrator for Dart AOT and JIT binary snapshots within Doldrums. It is responsible for streaming binary data, parsing headers, verifying version hashes, establishing architecture-specific constants, setting up base object reference tables, driving the two-phase cluster allocation and filling passes, and parsing snapshot roots.

This page covers the implementation details of `src/v2_10/Snapshot.py` and `src/v2_12/Snapshot.py`, along with their associated version support files (`Kind.py`).

---

## 1. Snapshot Initialization and Data Flow

The `Snapshot` class constructor receives raw byte buffers for data and instructions, wrapping them in a Python `io.BytesIO` stream. It coordinates the entire parsing lifecycle sequentially: parsing the header, configuring field parameters and architecture flags, populating base objects, running allocation passes over object clusters, executing fill passes, and finally reading root references.

Title: "Snapshot Initialization Pipeline"
```mermaid
graph TD
    Start["Snapshot.__init__"] --> ParseHeader["Snapshot.parseHeader"]
    ParseHeader --> FieldSetup["Snapshot.fieldSetup"]
    FieldSetup --> SetConstants["Snapshot.setConstants"]
    SetConstants --> AddBase["Snapshot.addBaseObjects"]
    AddBase --> AllocPass["Snapshot.readClusterAlloc"]
    AllocPass --> FillPass["Cluster.readFill"]
    FillPass --> ReadRoots["Snapshot.readRoots"]
```
Sources: [src/v2_10/Snapshot.py:18-41](), [src/v2_12/Snapshot.py:19-51]()

---

## 2. Header Parsing and Version Verification

The header parser reads fixed-size binary fields from the stream, including the magic number, file length, snapshot kind enum, 32-byte version hash, and feature flags. 

### Header Fields Table

| Field | Read Function / Source | Description |
| :--- | :--- | :--- |
| `magic` | `int.from_bytes(Constants.kMagicSize)` | Snapshot magic number header |
| `size` | `int.from_bytes(Constants.kLengthSize)` | Length of snapshot excluding magic |
| `kind` | `Kind(int.from_bytes(Constants.kKindSize))` | Enum indicating snapshot type (`FULL`, `FULL_AOT`, etc.) |
| `hash` | `stream.read(Constants.hashSize)` | 32-byte hash used to validate Dart version compatibility |
| `features` | `StreamUtils.readString()` | Space-separated feature flag strings |

The version hash check ensures that the input binary matches the expected Dart SDK version parser (e.g., `8ee4ef7a67df9845fba331734198a953` for v2.10, `5b97292b25f0a715613b7a28e0734f77` for v2.12). If the hash mismatches, an exception is raised.

Sources: [src/v2_10/Snapshot.py:42-54](), [src/v2_12/Snapshot.py:52-66](), [src/v2_10/Kind.py:1-27](), [src/v2_12/Kind.py:1-29]()

---

## 3. Field Setup and Architecture Configuration

Following header ingestion, `fieldSetup()` analyzes the parsed feature list to determine compiler options such as product mode, debug mode, precompilation status, and whether bare instructions are used. It computes read-only data offsets (`rodataOffset`) and maps architecture strings (`x64-sysv`, `arm-eabi`, `arm64-sysv`) to internal targets (`X64`, `ARM`, `ARM64`).

Title: "Architecture Configuration Mapping"
```mermaid
graph TD
    FieldSetup["Snapshot.fieldSetup"] --> CheckArch["Snapshot.setConstants"]
    CheckArch -->|x64-sysv| ConfigX64["X64 Config: is64=True"]
    CheckArch -->|arm-eabi| ConfigARM["ARM Config: is64=False, kWordSize=4"]
    CheckArch -->|arm64-sysv| ConfigARM64["ARM64 Config: is64=True"]
```
Sources: [src/v2_10/Snapshot.py:55-96](), [src/v2_12/Snapshot.py:67-108]()

---

## 4. Reference Table Allocation and Base Objects

Snapshots manage object references using a centralized list (`self.references`) initialized with an `'INVALID'` sentinel at index `0`. The method `addBaseObjects()` populates standard Dart VM base objects (such as `Null`, `Sentinel`, `EmptyArray`, dynamic types, cached descriptors, and stub codes) into the reference table before cluster parsing begins.

```python
# Reference tracking initialization pattern
self.references = ['INVALID']
self.nextRefIndex = 1
```

Sources: [src/v2_10/Snapshot.py:97-145](), [src/v2_12/Snapshot.py:109-151]()

---

## 5. Cluster Allocation and Fill Passes

Deserialization of snapshot objects is handled via object clusters. In `v2_10`, clusters are read in a single loop (`readClusterAlloc`), whereas `v2_12` separates canonical clusters from regular clusters (`numCanonicalClusters` vs `numClusters`).

1. **Allocation Pass (`readAlloc`)**: Instantiates deserializers based on Class IDs (`cid`) read from the stream, allocating object slots without resolving internal references.
2. **Fill Pass (`readFill`)**: Iterates through allocated clusters to populate object fields and reference links.
3. **Roots (`readRoots`)**: Reads the object symbol table and instruction stubs.

Sources: [src/v2_10/Snapshot.py:146-152](), [src/v2_12/Snapshot.py:152-157]()

---

# Page: Cluster Deserializers

# Cluster Deserializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Cluster.py](src/v2_10/Cluster.py)
- [src/v2_12/Cluster.py](src/v2_12/Cluster.py)

</details>



## Purpose and Scope
This page details the implementation of cluster deserialization in Doldrums, centered around `Cluster.py` across versioned modules (`src/v2_10/Cluster.py` and `src/v2_12/Cluster.py`). The cluster deserializer subsystem is responsible for translating serialized object clusters from snapshot streams into internal reference structures based on Dart Class IDs (`cid`). It manages the two-phase deserialization lifecycle (`readAlloc` and `readFill`) and handles specialized deserializers for metadata like classes, read-only data, and VM internal structures.

Sources: `[src/v2_10/Cluster.py:1-1110]()`, `[src/v2_12/Cluster.py:1-1025]()`

---

## Dispatch Mechanism: `getDeserializerForCid`

The entry point for retrieving a deserializer for a given Class ID is the `getDeserializerForCid` function. Depending on whether the snapshot includes machine code (`includesCode`) and the specific `cid`, the factory function returns an instantiated deserializer class tailored to handle that object cluster type.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["getDeserializerForCid(includesCode, cid)"] --> B["RODataDeserializer"]
        A --> C["CountDeserializer"]
        A --> D["ClassDeserializer"]
        A --> E["PatchClassDeserializer"]
        A --> F["Other Per-CID Deserializers"]
    end
```

Sources: `[src/v2_10/Cluster.py:9-10]()`, `[src/v2_12/Cluster.py:11-20]()`

---

## Deserialization Lifecycle: `readAlloc` and `readFill` Phases

Deserialization in Doldrums proceeds in two distinct phases to handle circular dependencies and forward references among Dart heap objects:

1. **`readAlloc` Phase**: Scans the snapshot stream to determine counts, allocate reference slots via `snapshot.assignRef()`, and reserve basic structural footprints without reading complex nested pointer fields.
2. **`readFill` Phase**: Revisits the allocated reference indices and populates their fields by reading data streams, resolving references to other heap objects, and updating class tables.

In `src/v2_12/Cluster.py`, an intermediate `LoggingDeserializer` base class wraps these methods to log stream positions when verbose logging is active [src/v2_12/Cluster.py:12-20]().

```mermaid
sequenceDiagram
    participant S as "Snapshot.py"
    participant C as "Cluster.py"
    participant Stream as "StreamUtils"

    Note over S,C: Phase 1: Allocation
    S->>C: readAlloc(snapshot)
    C->>Stream: readUnsigned(snapshot.stream)
    C->>S: assignRef(...)

    Note over S,C: Phase 2: Filling
    S->>C: readFill(snapshot)
    C->>Stream: readCid / readUnsigned
    C->>S: update references[] / classes[]
```

Sources: `[src/v2_10/Cluster.py:12-31]`, `[src/v2_12/Cluster.py:12-35]()`

---

## Catalog of Per-CID Deserializers

The module implements a wide array of deserializers specialized for specific Class IDs and structures:

### 1. `ClassDeserializer` (CID 4)
Handles the deserialization of Dart `Class` objects (`[src/v2_10/Cluster.py:33]`, `[src/v2_12/Cluster.py:46]()`). It operates in two allocation ranges (`predefined` and regular) and reads instance sizes, field offsets, token positions, state bits, and unboxed field bitmaps (`UnboxedFieldBitmap`) for precompiled snapshots (`[src/v2_10/Cluster.py:33-109]`, `[src/v2_12/Cluster.py:46-123]()`).

### 2. `RODataDeserializer` (CIDs 22, 23, 81, 82)
An abstract base deserializer for read-only data sections (`[src/v2_10/Cluster.py:11]`, `[src/v2_12/Cluster.py:22]()`). It seeks into the rodata stream based on object alignment logarithms (`Constants.kObjectAlignmentLog2`) and assigns references directly from the data payload (`[src/v2_10/Cluster.py:12-19]`, `[src/v2_12/Cluster.py:22-31]()`).

### 3. `CountDeserializer`
A lightweight base class for clusters that only require simple counting during allocation, such as patch classes, stubs, and function fragments (`[src/v2_10/Cluster.py:24]`, `[src/v2_12/Cluster.py:37]()`).

Sources: `[src/v2_10/Cluster.py:11-144]`, `[src/v2_12/Cluster.py:21-143]()`

---

## Version Differences: v2_10 vs v2_12

While the overall structure of `Cluster.py` remains identical between Dart 2.10 and Dart 2.12, minor adjustments exist:
* **Logging Integration**: `src/v2_12/Cluster.py` introduces `LoggingDeserializer` to trace alloc/fill offsets using the Python `logging` module (`[src/v2_12/Cluster.py:12-20]()`).
* **Metadata Fields**: Class parsing in v2_12 reads `kernelOffset` (`[src/v2_12/Cluster.py:69]()`), whereas v2_10 reads `binaryDeclaration` (`[src/v2_10/Cluster.py:56]()`) for non-precompiled snapshots.

Sources: `[src/v2_10/Cluster.py:55-58]`, `[src/v2_12/Cluster.py:68-70]()`

---

# Page: Class IDs and Type Classification

# Class IDs and Type Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/ClassId.py](src/v2_10/ClassId.py)
- [src/v2_12/ClassId.py](src/v2_12/ClassId.py)

</details>



## Purpose and Scope
This page details the implementation of Dart VM pre-defined Class IDs (`ClassId`) and type classification logic within Doldrums. In the Dart VM snapshot format, every object is associated with a Class ID (`cid`) that determines its structure, layout, and how it is deserialized. 

This section covers:
- The `ClassId` enumeration mappings for different Dart versions (`v2_10` and `v2_12`).
- Typed data classification helpers using remainder arithmetic (`src/v2_10/ClassId.py` and `src/v2_12/ClassId.py`).
- Special classification categories including Foreign Function Interface (FFI) and WebAssembly (WASM) CIDs.

---

## 1. ClassId Enums and VM Layouts

The `ClassId` enum in each version module defines numeric identifiers for all pre-defined VM internal classes and core library types. These IDs mirror the Dart VM's internal `class_ids.h` definitions.

- **`v2_10`**: Contains 156 predefined class IDs ranging from `ILLEGAL = 0` to `NUM_PREDEFINED = 156`, including dedicated ranges for FFI types (`FFI_POINTER` through `FFI_STRUCT`) and WASM types (`WASM_INT32` through `WASM_VOID`) [src/v2_10/ClassId.py:19-175]().
- **`v2_12`**: Re-indexes several internal classes and introduces new type nodes such as `FUNCTION_TYPE`, while modifying ranges for typed arrays and views [src/v2_12/ClassId.py:19-108]().

```mermaid
graph TD
    sub:ClassIdEnum["ClassId Enum Definitions"]
    v210["src/v2_10/ClassId.py"] -->|Defines| cid210["v2_10 ClassId Range (0 - 156)"]
    v212["src/v2_12/ClassId.py"] -->|Defines| cid212["v2_12 ClassId Range (0 - 148)"]
    
    cid210 --> ffi210["FFI & WASM CIDs (v2.10)"]
    cid212 --> ffi212["Core Type System (v2.12)"]
```
*Sources: [src/v2_10/ClassId.py:1-175](), [src/v2_12/ClassId.py:1-108]()*

---

## 2. Typed Data Classification and Remainder Arithmetic

Typed data arrays, views, and external typed data buffers are packed sequentially into fixed ranges of Class IDs. Rather than listing every single array variant manually in conditional checks, Doldrums uses helper methods leveraging modular remainder arithmetic against constants defined in `Constants.py`.

### Classification Helpers
The `ClassId` class exposes four primary static methods for categorizing typed data [src/v2_10/ClassId.py:6-18]:

1. **`isTypedDataBaseClass(cid)`**: Checks if a given class ID falls within the contiguous range starting from `TYPED_DATA_INT8_ARRAY` up to (but excluding) `BYTE_DATA_VIEW` [src/v2_10/ClassId.py:6-7].
2. **`isTypedDataClass(cid)`**: Identifies internal typed data arrays using remainder arithmetic:
   $$\text{remainder} = (\text{cid} - \text{TYPED\_DATA\_INT8\_ARRAY}) \pmod 3 == \text{kTypedDataCidRemainderInternal}$$
3. **`isExternalTypedDataClass(cid)`**: Identifies external memory-backed typed data using:
   $$\text{remainder} = (\text{cid} - \text{TYPED\_DATA\_INT8\_ARRAY}) \pmod 3 == \text{kTypedDataCidRemainderExternal}$$
4. **`isTypedDataViewClass(cid)`**: Identifies view wrappers (`ByteDataView` or typed data views) via remainder matching or explicit check [src/v2_10/ClassId.py:9-12].

```mermaid
graph TD
    sub:TypedDataLogic["Typed Data Classification Flow"]
    inputCid["Class ID (cid)"] --> checkBase["ClassId.isTypedDataBaseClass(cid)"]
    checkBase -->|Inside Range| checkType{Remainder Modulo 3}
    checkBase -->|Outside Range| notTyped["Not Typed Data"]
    
    checkType -->|kTypedDataCidRemainderInternal| internal["Internal Typed Data"]
    checkType -->|kTypedDataCidRemainderExternal| external["External Typed Data"]
    checkType -->|kTypedDataCidRemainderView| view["Typed Data View"]
```
*Sources: [src/v2_10/ClassId.py:6-18](), [src/v2_12/ClassId.py:6-18]()*

---

## 3. FFI and WASM Classifications

In addition to core Dart instances, the `ClassId` enumeration tracks specialized native interop and compilation targets:

- **FFI Types**: Encompasses pointers, native functions, primitive C types (`FFI_INT8`, `FFI_UINT32`, `FFI_DOUBLE`, etc.), handles, and structs [src/v2_10/ClassId.py:85-102](). These enable Doldrums to resolve native bindings and external function prototypes during class dumping.
- **WASM Types**: Includes WebAssembly primitive representations (`WASM_INT32`, `WASM_INT64`, `WASM_FLOAT`, `WASM_DOUBLE`, `WASM_VOID`) present in specific snapshot builds [src/v2_10/ClassId.py:122-127]().

```mermaid
graph LR
    sub:InteropClassification["Interop & Target Classifications"]
    ClassId["ClassId Enum"] --> FFI["FFI CIDs"]
    ClassId --> WASM["WASM CIDs"]
    
    FFI --> ffiList["FFI_POINTER, FFI_STRUCT, FFI_INT32, ..."]
    WASM --> wasmList["WASM_INT32, WASM_FLOAT, WASM_VOID, ..."]
```
*Sources: [src/v2_10/ClassId.py:85-127]()*

---

# Page: Low-Level Support Modules

# Low-Level Support Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Constants.py](src/v2_10/Constants.py)
- [src/v2_10/TypedData.py](src/v2_10/TypedData.py)
- [src/v2_10/UnboxedFieldBitmap.py](src/v2_10/UnboxedFieldBitmap.py)
- [src/v2_10/Utils.py](src/v2_10/Utils.py)
- [src/v2_12/Constants.py](src/v2_12/Constants.py)
- [src/v2_12/TypedData.py](src/v2_12/TypedData.py)
- [src/v2_12/UnboxedFieldBitmap.py](src/v2_12/UnboxedFieldBitmap.py)
- [src/v2_12/Utils.py](src/v2_12/Utils.py)

</details>



This page covers the low-level support modules shared across snapshot parsing versions (`v2_10` and `v2_12`), located within `src/v2_10/` and `src/v2_12/`. These modules provide core numerical constants, variable-length stream decoding routines, TypedData element sizing logic, unboxed field bitmap tracking, and bit-level decoding helpers required during snapshot deserialization.

---

## 1. Constants (`Constants.py`)

The `Constants` module defines structural layout parameters, object alignment bounds, word sizes, magic offsets, nullability configuration, and symbol identifiers used when reading AOT snapshots.

Key constants defined in `src/v2_10/Constants.py` and `src/v2_12/Constants.py`:
- **Word Size and Alignment**: `kWordSize = 8` `[src/v2_10/Constants.py:12]`, `kObjectAlignment = 16` `[src/v2_10/Constants.py:14]`, and max object alignment `kMaxObjectAlignment = 16` `[src/v2_10/Constants.py:10]`.
- **Snapshot Header Offsets**: `kMagicOffset = 0` `[src/v2_10/Constants.py:1]`, `kLengthOffset = 4` `[src/v2_10/Constants.py:3]`, `kKindOffset = 12` `[src/v2_10/Constants.py:5]`, and `kHeaderSize = 20` `[src/v2_10/Constants.py:7]`.
- **TypedData Classification Remainders**: `kTypedDataCidRemainderInternal = 0` `[src/v2_10/Constants.py:17]`, `kTypedDataCidRemainderView = 1` `[src/v2_10/Constants.py:18]`, and `kTypedDataCidRemainderExternal = 2` `[src/v2_10/Constants.py:19]`.
- **Nullability Bits**: `kNullabilityBitSize = 2` `[src/v2_10/Constants.py:35]` and `kNullabilityBitMask = 3` `[src/v2_10/Constants.py:36]`.
- **AOT Target Symbols**: `kAppAOTSymbols` containing `_kDartVmSnapshotData`, `_kDartVmSnapshotInstructions`, `_kDartIsolateSnapshotData`, and `_kDartIsolateSnapshotInstructions` `[src/v2_10/Constants.py:43-48]`.

Sources: `[src/v2_10/Constants.py:1-48]()`, `[src/v2_12/Constants.py:1-48]()`

---

## 2. Stream and Numeric Utilities (`Utils.py`)

The `Utils` module contains classes for stream parsing (`StreamUtils`), numeric operations (`NumericUtils`), and bitfield extraction (`DecodeUtils`).

### Stream Deserialization (`StreamUtils`)
Dart snapshots employ variable-length integer encoding using marker bytes. `StreamUtils` handles reading variable-length signed/unsigned integers, references, CIDs, booleans, null-terminated strings, and 64-bit words via 32-bit reads.

```mermaid
graph TD
  A["StreamInput"] --> B["StreamUtils.readUnsigned"]
  A --> C["StreamUtils.readInt"]
  A --> D["StreamUtils.readCid"]
  A --> E["StreamUtils.readRef"]
  A --> F["StreamUtils.readString"]
  
  B --> G["StreamUtils.read()"]
  C --> G
  D --> C
  E --> B

  sub0["Constants.py"]
  sub0 -.->|"kNumRead32PerWord"| H["StreamUtils.readWordWith32BitReads"]
  H --> B
  
  style A fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Stream reading data flow across `StreamUtils`.*

Key methods in `StreamUtils` (`[src/v2_10/Utils.py:12-77]`, `[src/v2_12/Utils.py:12-77]`):
- `read(stream, endByteMarker, maxLoops)`: Reads variable-length bytes from the stream using `kDataBitsPerByte = 7` `[src/v2_10/Utils.py:13]` until reaching a termination marker.
- `readUnsigned(stream, size)`: Decodes an unsigned variable-length quantity or raw byte if `size == 8` `[src/v2_10/Utils.py:36-39]`.
- `readInt(stream, size)`: Decodes a signed variable-length integer or raw signed byte if `size == 8` `[src/v2_10/Utils.py:41-44]`.
- `readCid(stream)`: Reads a 32-bit class ID via `readInt(stream, 32)` `[src/v2_10/Utils.py:46-47]`.
- `readRef(stream)`: Reads an object reference index via `readUnsigned(stream)` `[src/v2_10/Utils.py:49-50]`.
- `readString(stream)`: Reads a null-terminated byte string (`b'\x00'`) `[src/v2_10/Utils.py:64-70]`.
- `readWordWith32BitReads(stream)`: Reconstructs a 64-bit word by performing sequential 32-bit unsigned reads according to `Constants.kNumRead32PerWord` `[src/v2_10/Utils.py:72-77]`.

Sources: `[src/v2_10/Utils.py:1-99]`, `[src/v2_12/Utils.py:1-99]`

---

## 3. TypedData Element Handling (`TypedData.py`)

The `TypedData` module handles calculations for buffer and view element sizes based on the class ID (`cid`) of internal, view, or external TypedData objects.

```mermaid
graph TD
  A["elementType(cid)"] -->|cid == BYTE_DATA_VIEW| B["Return element size 1"]
  A -->|isTypedDataClass| C["Calculate offset using kTypedDataCidRemainderInternal"]
  A -->|isTypedDataViewClass| D["Calculate offset using kTypedDataCidRemainderView"]
  A -->|isExternalTypedDataClass| E["Calculate offset using kTypedDataCidRemainderExternal"]
  
  C --> F["elementSize(index) Lookup Table"]
  D --> F
  E --> F
  F --> G["elementSizeInBytes(cid)"]

  style A fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: TypedData element size computation pathway.*

Key functions (`[src/v2_10/TypedData.py:1-18]`, `[src/v2_12/TypedData.py:1-18]`):
- `elementSizeInBytes(cid)`: Returns the byte size of elements for the given TypedData class ID `[src/v2_10/TypedData.py:4-5]`.
- `elementType(cid)`: Dispatches based on whether the CID represents an internal array, a view, or an external buffer, subtracting the respective remainder constant from `Constants` and scaling by 3 `[src/v2_10/TypedData.py:7-15]`.
- `elementSize(index)`: Maps index to concrete byte widths via table lookup `[1, 1, 1, 2, 2, 4, 4, 8, 8, 4, 8, 16, 16, 16]` `[src/v2_10/TypedData.py:17-18]`.

Sources: `[src/v2_10/TypedData.py:1-18]`, `[src/v2_12/TypedData.py:1-18]`

---

## 4. Unboxed Field Bitmap (`UnboxedFieldBitmap.py`)

The `UnboxedFieldBitmap` class tracks unboxed fields inside instances using a bitmask representation.

```mermaid
graph TD
  A["UnboxedFieldBitmap(n)"] --> B["Store integer bitmap in self.bitmap"]
  B --> C["get(position)"]
  C -->|position >= 64| D["Return False"]
  C -->|position < 64| E["Check bit via (self.bitmap >> position) & 1"]

  style A fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: UnboxedFieldBitmap bit extraction flow.*

Key implementation (`[src/v2_10/UnboxedFieldBitmap.py:1-8]`, `[src/v2_12/UnboxedFieldBitmap.py:1-8]`):
- `__init__(self, n)`: Initializes with integer bitfield `n` `[src/v2_10/UnboxedFieldBitmap.py:2-3]`.
- `get(self, position)`: Returns `True` if the bit at `position` is set, with an upper boundary check guarding against bit positions $\ge 64$ `[src/v2_10/UnboxedFieldBitmap.py:5-8]`.

Sources: `[src/v2_10/UnboxedFieldBitmap.py:1-8]`, `[src/v2_12/UnboxedFieldBitmap.py:1-8]`

---

Sources:
- `[src/v2_10/Constants.py:1-48]()`
- `[src/v2_10/TypedData.py:1-18]()`
- `[src/v2_10/UnboxedFieldBitmap.py:1-8]()`
- `[src/v2_10/Utils.py:1-99]()`
- `[src/v2_12/Constants.py:1-48]()`
- `[src/v2_12/TypedData.py:1-18]()`
- `[src/v2_12/UnboxedFieldBitmap.py:1-8]()`
- `[src/v2_12/Utils.py:1-99]()`

---

# Page: Dart Structure Resolution & Output

# Dart Structure Resolution & Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Resolver.py](src/v2_10/Resolver.py)
- [src/v2_12/Resolver.py](src/v2_12/Resolver.py)

</details>



The purpose of this section is to provide an overview of how raw deserialized snapshot references and class tables are translated into readable Dart class definitions. Once the snapshot deserialization engine reconstructs the object graph, the structure resolution layer maps these internal VM references into structured Python objects representing classes, functions, fields, types, and strings, subsequently formatting them into recognizable Dart syntax with absolute code offsets.

For detailed information, see the child pages:
- [Resolver Object Model](#4.1)
- [Dump Formatting and Code Offsets](#4.2)

---

## 4.1 Resolver Object Model

The resolver object model bridges low-level snapshot reference IDs to high-level Python classes (`DartClass`, `DartFunction`, `DartType`, `DartField`, `DartString`, and `DartArray`). In version-specific modules such as `src/v2_12/Resolver.py` and `src/v2_10/Resolver.py`, these wrapper classes dereference the snapshot's internal dictionary and reference tables to expose attributes like class names, supertypes, type parameters, interface lists, methods, and field descriptors.

For instance, `DartClass` initializes its metadata by resolving names, supertypes, and collections of interfaces, fields, and functions through auxiliary wrappers [src/v2_12/Resolver.py:6-14](). Similarly, `DartFunction` resolves result types, parameter signatures, and code entry points [src/v2_12/Resolver.py:36-43]().

### Diagram: Resolver Object Model Architecture

```mermaid
graph TD
    Snapshot["Snapshot Reference Table"] --> DartClass["DartClass (src/v2_12/Resolver.py:6-14)"]
    Snapshot --> DartFunction["DartFunction (src/v2_12/Resolver.py:36-43)"]
    Snapshot --> DartType["DartType (src/v2_12/Resolver.py:54-90)"]
    Snapshot --> DartField["DartField (src/v2_12/Resolver.py:94-98)"]
    DartClass --> DartString["DartString (src/v2_12/Resolver.py:103-105)"]
    DartClass --> DartArray["DartArray (src/v2_12/Resolver.py:110-115)"]
```
Sources: `src/v2_12/Resolver.py:6-115`, `src/v2_10/Resolver.py:6-74`

For full technical details, see [Resolver Object Model](#4.1).

---

## 4.2 Dump Formatting and Code Offsets

Once the object model has resolved the class hierarchy, formatting functions implement the `__str__` magic method across `DartClass`, `DartFunction`, and related entities to reconstruct Dart-compatible syntax strings. This includes formatting generic type parameters (`<T>`), inheritance (`extends`), interface implementations (`implements`), field declarations, and method signatures.

Additionally, `DartFunction` computes absolute assembly instruction offsets by combining the base instruction address of the ELF binary with the relative entry point offset retrieved from the deserialized code object [src/v2_12/Resolver.py:42](). These calculated offsets allow reverse engineers to map high-level Dart methods directly to their native machine code addresses within `libapp.so`.

### Diagram: Dump Formatting & Offset Calculation Flow

```mermaid
graph TD
    ClassObj["DartClass.__str__ (src/v2_12/Resolver.py:15-34)"] --> Syntax["Dart Syntax String Generation"]
    FuncObj["DartFunction.__str__ (src/v2_12/Resolver.py:44-52)"] --> OffsetCalc["Code Offset Computation (src/v2_12/Resolver.py:42)"]
    OffsetCalc --> AbsoluteOffset["Absolute Instruction Address"]
    Syntax --> ConsoleOutput["Formatted Class Dump Output"]
    AbsoluteOffset --> ConsoleOutput
```
Sources: `src/v2_12/Resolver.py:15-52`, `src/v2_10/Resolver.py:15-52`

For full technical details, see [Dump Formatting and Code Offsets](#4.2).

---

# Page: Resolver Object Model

# Resolver Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Resolver.py](src/v2_10/Resolver.py)
- [src/v2_12/Resolver.py](src/v2_12/Resolver.py)

</details>



## Purpose and Scope
The resolver object model provides the translation layer between raw deserialized snapshot references and high-level Dart language constructs. Implemented in version-specific modules (`src/v2_12/Resolver.py` and `src/v2_10/Resolver.py`), these classes ingest dictionary-based reference tables produced by the deserialization engine and construct structured representations of classes, functions, fields, types, strings, and arrays. These representations drive code generation and syntax rendering.

Sources: `src/v2_12/Resolver.py:1-115()`, `src/v2_10/Resolver.py:1-76()`

---

## Core Model Classes

The resolver exposes several primary classes corresponding to Dart programming language concepts:

* `DartClass`: Ingests class metadata including class name, supertype, type parameters, implemented interfaces, member functions, and fields [src/v2_12/Resolver.py:6-13](), [src/v2_10/Resolver.py:6-13]().
* `DartFunction`: Resolves function signatures, return types, parameter types, and computes the absolute instruction offset (`codeOffset`) using the snapshot's instructions base and the function's entry point [src/v2_12/Resolver.py:36-43](), [src/v2_10/Resolver.py:37-43]().
* `DartType`: Evaluates type identifiers based on their `ClassId` (such as `TYPE`, `TYPE_PARAMETER`, `FUNCTION_TYPE`, or `TYPE_ARGUMENTS`), handling base types and complex type references [src/v2_12/Resolver.py:54-90](), [src/v2_10/Resolver.py:54-66]().
* `DartField`: Maps field names and associated `DartType` instances [src/v2_12/Resolver.py:94-98](), [src/v2_10/Resolver.py:70-74]().
* `DartString` and `DartArray`: Extract raw string data and array elements directly from reference indices [src/v2_12/Resolver.py:103-115]().

Sources: `src/v2_12/Resolver.py:6-115()`, `src/v2_10/Resolver.py:6-76()`

---

## Reference Resolution and Construction Flow

The following diagram illustrates how natural language structures map to code entities in `src/v2_12/Resolver.py`, showing how reference IDs are dereferenced into concrete syntax tree components.

### Diagram: Reference Resolution and Code Entity Mapping
```mermaid
graph TD
    Snapshot["SnapshotReferences"] -->|RefId| DartClass["v2_12/Resolver.py:DartClass"]
    DartClass -->|clazz['name']| DartString["v2_12/Resolver.py:DartString"]
    DartClass -->|clazz['superType']| DartType["v2_12/Resolver.py:DartType"]
    DartClass -->|clazz['fields']| DartField["v2_12/Resolver.py:DartField"]
    DartClass -->|clazz['functions']| DartFunction["v2_12/Resolver.py:DartFunction"]
    DartFunction -->|function['code']| CodeOffset["InstructionOffset + EntryPoint"]
    DartField -->|field['type']| DartType
```
Sources: `src/v2_12/Resolver.py:6-105()`

---

## Object Model Hierarchy

The class composition structure defines how containment is represented across fields, functions, and types during output formatting.

### Diagram: Object Model Composition Hierarchy
```mermaid
classDiagram
    class DartClass {
        +name: DartString
        +superType: DartType
        +typeParameters: List
        +interfaces: List
        +functions: List
        +fields: List
        +__str__()
    }
    class DartFunction {
        +name: str
        +resultType: str
        +typeParameters: List
        +codeOffset: int
        +__str__()
    }
    class DartType {
        +name: str
        +types: List
        +__str__()
    }
    class DartField {
        +name: str
        +type: DartType
        +__str__()
    }
    class DartString {
        +data: str
        +__str__()
    }
    class DartArray {
        +data: List
    }

    DartClass --> DartType : "superType/interfaces"
    DartClass --> DartField : "fields"
    DartClass --> DartFunction : "functions"
    DartField --> DartType : "type"
    DartFunction --> DartType : "signature/resultType"
```
Sources: `src/v2_12/Resolver.py:6-115()`

---

## Version-Specific Implementations

The resolver logic diverges slightly between Dart versions to accommodate structural adjustments in snapshot references:

* **Dart 2.10 (`src/v2_10/Resolver.py`)**: References are explicitly dereferenced using `snapshot.references[id]` inside list comprehensions and constructor invocations. For example, `DartType(snapshot, snapshot.references[clazz['superType']])` [src/v2_10/Resolver.py:9](). Type parameters and interface arrays require checking sentinel values like `1` [src/v2_10/Resolver.py:10]().
* **Dart 2.12 (`src/v2_12/Resolver.py`)**: Refinement in reference indexing allows passing raw reference keys directly into wrapper objects, where internal methods handle resolution (e.g., `DartType(snapshot, clazz['superType'])`) [src/v2_12/Resolver.py:9](). `v2_12` also introduces expanded handling for `FUNCTION_TYPE` and `TYPE_ARGUMENTS` class IDs [src/v2_12/Resolver.py:74-90]().

Sources: `src/v2_10/Resolver.py:6-76()`, `src/v2_12/Resolver.py:6-115()`

---

# Page: Dump Formatting and Code Offsets

# Dump Formatting and Code Offsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)
- [src/v2_12/Resolver.py](src/v2_12/Resolver.py)

</details>



## Purpose and Scope

This page details how resolved Dart entities are transformed into readable Dart class declarations and how absolute instruction offsets are computed during the dumping phase of Doldrums. Specifically, it covers the string formatting (`__str__`) methods implemented in `src/v2_12/Resolver.py` and the orchestrating `dump()` routine in `src/main.py`.

Sources: `src/main.py`, `src/v2_12/Resolver.py`

---

## The `dump()` Pipeline in `main.py`

The entry point for generating output is the `dump()` function located in `src/main.py`. This routine accepts an initialized `isolate` snapshot and an output file path, writing an ASCII banner, a high-level summary, and the fully formatted string representation of every discovered class.

```python
def dump(snapshot, output):
    f = open(output, 'w')
    f.write('  ___      _    _                   \n')
    f.write(' |   \\ ___| |__| |_ _ _  _ _ __  ___\n')
    f.write(' | |) / _ \\ / _` | \'_| || | \'  \\(_-<\n')
    f.write(' |___/\\___/_\\__,_|_|  \\_,_|_|_|_/__/\n')
    f.write('-------------------------------------\n\n')
    f.write('# SUMMARY\n\n')
    f.write(snapshot.getSummary())
    f.write('\n\n# CLASSES\n\n')
    for clazz in snapshot.classes.values():
        dartClass = DartClass(snapshot, clazz)
        f.write(str(dartClass))
        f.write('\n\n')
    f.close()
```

*File Citation:* `[src/main.py:61-75]()`

Sources: `src/main.py`

---

## Syntax Rendering in `DartClass` and Supporting Resolvers

The `DartClass` class transforms raw class dictionary structures into valid Dart syntax by inspecting name references, supertypes, type parameters, interfaces, fields, and functions.

### Class Declaration and Inheritance Formatting

`DartClass.__str__()` constructs the class header by conditionally appending generic type parameters, `extends` clauses, and `implements` lists.

```python
	def __str__(self):
		s = 'class ' + str(self.name)
		if self.typeParameters != []:
			s += '<'
			s += ', '.join(list(map(lambda i: str(i), self.typeParameters)))
			s += '>'
		if str(self.superType) != 'Null':
			s += ' extends ' + str(self.superType)
		if self.interfaces != []:
			s += ' implements '
			for interface in self.interfaces:
				s += str(interface) + ', '
			s = s[:-2]
		s += ' {\n'
		for field in self.fields:
			s += spacing + str(field) + '\n'
		s += '\n'
		for function in self.functions:
			s += spacing + str(function) + '\n\n'
		return s.strip() + '\n}'
```

*File Citation:* `[src/v2_12/Resolver.py:15-34]()`

Sources: `src/v2_12/Resolver.py`

---

## Absolute Instruction Offset Computation

Functions mapped through `DartFunction` calculate absolute machine code instruction addresses by combining the base instruction memory offset of the snapshot blob with the entrypoint offset specified within the function's code reference object.

```python
class DartFunction():
	def __init__(self, snapshot, refId):
		function = snapshot.references[refId]
		self.name = snapshot.references[function['name']]['data']
		self.resultType = DartType(snapshot, DartType(snapshot, function['signature']).resultType).name
		self.typeParameters = list(map(lambda i: DartType(snapshot, i), DartArray(snapshot, DartType(snapshot, function['signature']).parameterTypes).data))
		self.codeOffset = snapshot.instructionsOffset + snapshot.references[function['code']]['entryPoint']

	def __str__(self):
		s = str(self.resultType)
		s += ' ' + self.name + '('
		if self.typeParameters != []:
			s += ', '.join(list(map(lambda i: str(i), self.typeParameters)))
			s += ') {\n'
			s += 2 * spacing + 'Code at absolute offset: ' + hex(self.codeOffset) + '\n'
			s += spacing + '}'
		return s
```

*File Citation:* `[src/v2_12/Resolver.py:36-52]()`

Sources: `src/v2_12/Resolver.py`

---

## Architectural Mapping Diagrams

### Diagram 1: Syntax Rendering Data Flow (`Natural Language Space` to `Code Entity Space`)

```mermaid
graph TD
    A["ELFFile"] --> B["parseELF() in src/main.py"]
    B --> C["Snapshot in src/v2_12/Snapshot.py"]
    C --> D["dump() in src/main.py"]
    D --> E["DartClass in src/v2_12/Resolver.py"]
    E --> F["DartField in src/v2_12/Resolver.py"]
    E --> G["DartFunction in src/v2_12/Resolver.py"]
    E --> H["DartType in src/v2_12/Resolver.py"]
    F --> I["Formatted Output Stream"]
    G --> I
    H --> I
```

Sources: `src/main.py`, `src/v2_12/Resolver.py`

### Diagram 2: Code Offset Resolution Architecture

```mermaid
graph TD
    J["Snapshot in src/v2_12/Snapshot.py"] --> K["instructionsOffset"]
    J --> L["references Table"]
    L --> M["Function Record"]
    M --> N["Code Object Reference"]
    N --> O["entryPoint Field"]
    K --> P["DartFunction in src/v2_12/Resolver.py"]
    O --> P
    P --> Q["Absolute codeOffset Calculation"]
```

Sources: `src/main.py`, `src/v2_12/Resolver.py`

---

# Page: Version Support Matrix

# Version Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)

</details>



## Purpose and Scope
The Version Support Matrix page provides a high-level overview of how Doldrums handles varying Dart SDK versions across different Flutter builds. Because Dart virtual machine snapshot formats and metadata layouts evolve between SDK releases, Doldrums abstracts version-specific parsing logic into dedicated packages (`v2_10`, `v2_12`) and flags work-in-progress targets (`v2_13`). During execution, `loadLibraries` [src/main.py:33-60]() inspects the snapshot hash extracted from the binary header to dynamically import the correct parsing modules.

For detailed technical breakdowns of individual version packages and test validation, refer to the child pages:
- [v2_10 Package](#5.1)
- [v2_12 Package and Divergences](#5.2)
- [Test Binaries & Manual Verification](#5.3)

Sources: `[src/main.py:33-60]()`

### Version Dispatch Architecture

```mermaid
graph TD
    A["ELFFile"] --> B["parseELF"]
    B --> C["loadLibraries"]
    C --> D["SUPPORTED_SNAPSHOT"]
    D --> E["v2_10"]
    D --> F["v2_12"]
    D --> G["WIP_SNAPSHOT"]
```

Sources: `[src/main.py:12-55]()`

---

## v2_10 Package
The `src/v2_10` package contains the snapshot deserialization rules, class identifiers, and object resolvers tailored for Dart 2.10 snapshots. It is selected when the 32-byte snapshot hash matches `"8ee4ef7a67df9845fba331734198a953"` [src/main.py:38-39](). 

For a complete walkthrough of `src/v2_10` modules and their specific deserialization behavior, see [v2_10 Package](#5.1).

Sources: `[src/main.py:33-60]()`

---

## v2_12 Package and Divergences
The `src/v2_12` package implements parsing logic for Dart 2.12 binaries, activated upon encountering the hash `"5b97292b25f0a715613b7a28e0734f77"` [src/main.py:40-41](). This version introduces updates to the type system, function types, and object layout structures relative to the older `v2_10` implementation.

For a detailed analysis of these structural divergences and verbose logging behavior, see [v2_12 Package and Divergences](#5.2).

Sources: `[src/main.py:33-60]()`

---

## Test Binaries & Manual Verification
Doldrums maintains test coverage through sample binaries located in the test suites. These binaries include targets compiled for multiple architectures (such as `arm64v8`, `armv7`, and `x64`) alongside reference `.dol` dump outputs used to verify parsing accuracy across versions.

For instructions on executing test binaries and validating output generation, see [Test Binaries & Manual Verification](#5.3).

Sources: `[src/main.py:12-86]()`

### Dynamic Module Resolution

```mermaid
graph TD
    A["snapshotHash"] --> B["importlib.import_module"]
    B --> C["Snapshot"]
    B --> D["Resolver"]
    B --> E["ClassId"]
    C --> F["vm_isolate_snapshots"]
```

Sources: `[src/main.py:33-60]()`

---

# Page: v2_10 Package

# v2_10 Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/ClassId.py](src/v2_10/ClassId.py)
- [src/v2_10/Cluster.py](src/v2_10/Cluster.py)
- [src/v2_10/Resolver.py](src/v2_10/Resolver.py)
- [src/v2_10/Snapshot.py](src/v2_10/Snapshot.py)

</details>



## Purpose and Scope
The `src/v2_10` package implements the parsing engine, object model, and cluster deserialization logic specific to Dart 2.10 snapshots within the Doldrums framework. It ingests binary streams extracted from AOT/JIT binaries, validates the version-specific snapshot hash, classifies objects via Dart Class IDs (`Cid`), deserializes clusters using two-phase allocation and filling, and resolves internal representations into readable Dart code structures.

Sources: `[src/v2_10/Snapshot.py:1-207]()`, `[src/v2_10/Cluster.py:1-1110]`, `[src/v2_10/ClassId.py:1-174]()`, `[src/v2_10/Resolver.py:1-76]()`

---

## Snapshot Parsing and Header Verification

The entry point for processing Dart 2.10 binaries is the `Snapshot` class in `Snapshot.py`. When instantiated, it wraps the snapshot byte array into a `BytesIO` stream, parses the binary header, extracts execution features, and establishes architecture-specific constants.

```
SnapshotInitialization [Snapshot.__init__] --> ParseHeader [Snapshot.parseHeader]
ParseHeader --> HashValidation [Snapshot hash: 8ee4ef7a67df9845fba331734198a953]
HashValidation --> FeatureSetup [Snapshot.fieldSetup]
FeatureSetup --> BaseObjects [Snapshot.addBaseObjects]
BaseObjects --> ClusterAllocation [Snapshot.readClusterAlloc]
```
*Figure 1: Snapshot Initialization and Header Verification Data Flow.*
Sources: `[src/v2_10/Snapshot.py:18-41]()`

The `parseHeader` method reads the magic number, length, snapshot kind, and the 32-byte version hash `8ee4ef7a67df9845fba331734198a953`. If the hash does not match the Dart 2.10 fingerprint, an exception is raised. Feature flags such as `product`, `debug`, and `use_bare_instructions` are parsed from the feature string array to configure execution modes.

Sources: `[src/v2_10/Snapshot.py:42-54]()`, `[src/v2_10/Snapshot.py:55-75]()`

---

## Class ID Classifications and Enums

Object types in the Dart VM are identified by Class IDs (`Cid`). The `ClassId` enum defines predefined class IDs ranging from internal VM objects (`ILLEGAL`, `OBJECT`, `CLASS`, `FUNCTION`, `CODE`) to user types, FFI structures (`FFI_POINTER`, `FFI_STRUCT`), WASM types, and typed data arrays.

```
ClassIdEnum [ClassId.py] --> TypedDataCheck [ClassId.isTypedDataBaseClass]
TypedDataCheck --> ViewCheck [ClassId.isTypedDataViewClass]
TypedDataCheck --> ExternalCheck [ClassId.isExternalTypedDataClass]
TypedDataCheck --> InternalCheck [ClassId.isTypedDataClass]
```
*Figure 2: Typed Data Classification Logic mapped to `ClassId` methods.*
Sources: `[src/v2_10/ClassId.py:1-18]()`

Typed data arrays rely on arithmetic offset checks against `constants.kTypedDataCidRemainderView`, `kTypedDataCidRemainderExternal`, and `kTypedDataCidRemainderInternal` to determine whether a given CID represents an internal array, an external buffer, or a view.

Sources: `[src/v2_10/ClassId.py:6-18]()`

---

## Cluster Deserialization Architecture

Deserialization operates in two passes over object clusters: allocation (`readAlloc`) and filling (`readFill`). The `Cluster.py` module defines deserializers mapped via `getDeserializerForCid`.

```
ClusterLookup [Cluster.getDeserializerForCid] --> RODataDeserializer [RODataDeserializer]
ClusterLookup --> CountDeserializer [CountDeserializer]
ClusterLookup --> ClassDeserializer [ClassDeserializer]
ClassDeserializer --> ReadAllocPhase [ClassDeserializer.readAlloc]
ClassDeserializer --> ReadFillPhase [ClassDeserializer.readFill]
```
*Figure 3: Cluster Deserialization Dispatch and Execution Phases.*
Sources: `[src/v2_10/Cluster.py:9-144]()`

- `RODataDeserializer`: Handles read-only data sections (Class IDs 22, 23, 81, 82) by advancing streams using object alignments.
- `CountDeserializer`: Manages simple counting allocation stubs.
- `ClassDeserializer`: Manages class definitions (`ClassId.CLASS`), parsing predefined class lists, instance sizes, field offsets, token positions, and unboxed field bitmaps.

Sources: `[src/v2_10/Cluster.py:9-135]()`

---

## Object Model and Dart Structure Resolution

The `Resolver.py` module translates raw snapshot reference dictionaries into high-level Python objects that mirror Dart language constructs (`DartClass`, `DartFunction`, `DartType`, `DartField`).

```
SnapshotReferences [Snapshot.references] --> DartClassResolver [Resolver.DartClass]
DartClassResolver --> TypeResolution [Resolver.DartType]
DartClassResolver --> FunctionMapping [Resolver.DartFunction]
FunctionMapping --> CodeOffsetCalculation [codeOffset = instructionsOffset + entryPoint]
```
*Figure 4: Object Resolution Model mapping raw references to Dart constructs.*
Sources: `[src/v2_10/Resolver.py:6-76]()`

- `DartClass`: Extracts class names, supertypes, type parameters, interfaces, functions, and fields, formatting them into standard Dart class syntax via `__str__`.
- `DartFunction`: Resolves return types, parameter types, and computes absolute code offsets using `snapshot.instructionsOffset + snapshot.references[function['code']]['entryPoint']`.
- `DartType` & `DartField`: Handle type dereferencing and field signature rendering.

Sources: `[src/v2_10/Resolver.py:6-76]()`

---

# Page: v2_12 Package and Divergences

# v2_12 Package and Divergences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_12/ClassId.py](src/v2_12/ClassId.py)
- [src/v2_12/Cluster.py](src/v2_12/Cluster.py)
- [src/v2_12/Resolver.py](src/v2_12/Resolver.py)
- [src/v2_12/Snapshot.py](src/v2_12/Snapshot.py)

</details>



## Purpose and Scope

The `src/v2_12` package implements snapshot parsing, object model reconstruction, and reference resolution specifically tailored for Dart 2.12 AOT binaries. Relative to the `src/v2_10` package, `src/v2_12` introduces updated header hashes (`[src/v2_12/Snapshot.py:58-59]()`), expanded `ClassId` enumerations (`[src/v2_12/ClassId.py:101-108]()`), refined type system handling for function types and type parameters (`[src/v2_12/Resolver.py:54-93]()`), and unboxed field bitmap tracking during class deserialization (`[src/v2_12/Cluster.py:118-119]()`).

Sources: `[src/v2_12/Snapshot.py:1-213]`, `[src/v2_12/ClassId.py:1-108]`, `[src/v2_12/Resolver.py:1-115]`

---

## Type System and `DartType` Resolution

The `DartType` class within `src/v2_12/Resolver.py` handles complex Dart 2.12 type structures by inspecting object class IDs (`ClassId`). Unlike older versions, v2_12 explicitly distinguishes between base types, parameterized types, function types, and type arguments.

- **`ClassId.TYPE`**: Resolves either base types via direct name lookup or regular types by mapping through `typeClassId` and retrieving the class name from `snapshot.classes` (`[src/v2_12/Resolver.py:54-64]()`).
- **`ClassId.TYPE_PARAMETER`**: Extracts type parameters and their nested type lists (`[src/v2_12/Resolver.py:65-73]()`).
- **`ClassId.FUNCTION_TYPE`**: Handles function signatures by capturing `resultType` and `parameterTypes` references (`[src/v2_12/Resolver.py:74-82]()`).
- **`ClassId.TYPE_ARGUMENTS`**: Manages explicit type argument vectors (`[src/v2_12/Resolver.py:83-90]()`).

```mermaid
graph TD
    A["DartType.__init__"] --> B{"typee['cid']"}
    B -->|ClassId.TYPE| C["Check typee['isBase']"]
    C -->|True| D["Assign typee['name']"]
    C -->|False| E["Lookup snapshot.classes[typee['typeClassId']]"]
    B -->|ClassId.TYPE_PARAMETER| F["Extract typee['types']"]
    B -->|ClassId.FUNCTION_TYPE| G["Extract resultType and parameterTypes"]
    B -->|ClassId.TYPE_ARGUMENTS| H["Extract typee['types']"]
```
Sources: `[src/v2_12/Resolver.py:54-90]`

---

## Function Signatures and Code Offsets

Function resolution in `src/v2_12/Resolver.py` parses function names, result types, type parameters from signatures, and computes absolute memory instruction offsets. 

- **`DartFunction.__init__`**: Resolves the function name from reference strings, parses result types via signature traversal, extracts generic type parameters, and calculates the absolute code offset using `snapshot.instructionsOffset` combined with the function's code entry point (`[src/v2_12/Resolver.py:36-43]()`).
- **`DartFunction.__str__`**: Renders the function signature, generic parameters, and emits the absolute code offset in hexadecimal format (`[src/v2_12/Resolver.py:44-52]()`).

Sources: `[src/v2_12/Resolver.py:36-53]`

---

## Class IDs, Unboxed Fields, and Deserialization Divergences

The v2_12 package updates `ClassId` definitions to align with Dart 2.12 VM internals, defining predefined classes up to `NUM_PREDEFINED = 148` (`[src/v2_12/ClassId.py:101-108]()`). It also introduces helper methods on `ClassId` for typed data classification, such as `isTypedDataBaseClass`, `isTypedDataViewClass`, `isExternalTypedDataClass`, and `isTypedDataClass` (`[src/v2_12/ClassId.py:5-18]()`).

During cluster fill operations, `ClassDeserializer` reads unboxed field bitmaps for precompiled snapshots when processing non-top-level class IDs (`[src/v2_12/Cluster.py:118-119]()`).

```mermaid
graph TD
    A["Snapshot.__init__"] --> B["Snapshot.parseHeader"]
    B --> C["Snapshot.readClusterAlloc"]
    C --> D["Cluster.getDeserializerForCid"]
    D --> E["ClassDeserializer.readFill"]
    E --> F["UnboxedFieldBitmap"]
    F --> G["Store in snapshot.unboxedFieldsMapAt"]
```
Sources: `[src/v2_12/Snapshot.py:19-48]`, `[src/v2_12/Cluster.py:11-120]`, `[src/v2_12/ClassId.py:1-108]`

---

# Page: Test Binaries & Manual Verification

# Test Binaries & Manual Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/libapp-v2_10-arm64v8.dol](tests/libapp-v2_10-arm64v8.dol)
- [tests/libapp-v2_10-arm64v8.so](tests/libapp-v2_10-arm64v8.so)
- [tests/libapp-v2_10-armv7.so](tests/libapp-v2_10-armv7.so)
- [tests/libapp-v2_10-x64.dol](tests/libapp-v2_10-x64.dol)
- [tests/libapp-v2_10-x64.so](tests/libapp-v2_10-x64.so)

</details>



## Purpose and Scope

This page details the sample test binaries located in the `tests/` directory of the Doldrums codebase, covering various architectures (`arm64v8`, `armv7`, `x64`) and Dart versions (such as `v2.10`), alongside pre-generated `.dol` text dump outputs. It outlines how developers use these artifacts to manually verify parsing logic, inspect extracted class definitions, and ensure cross-platform compatibility without needing physical target hardware or complex cross-compilation environments.

---

## 1. Test Binary Layout & Architecture Coverage

The `tests/` directory contains sample ELF shared libraries (`.so`) representing compiled Flutter AOT application blobs (`libapp.so`) and expected text outputs (`.dol`). These binaries serve as regression test vectors for the snapshot ingestion pipeline (`src/main.py`) and architecture-specific offsets.

| Filename | Architecture | Dart Version | Description |
| :--- | :--- | :--- | :--- |
| `tests/libapp-v2_10-x64.so` [tests/libapp-v2_10-x64.so:1-1]() | x64 (AMD64) | Dart v2.10 | Standard desktop/simulator AOT snapshot binary. |
| `tests/libapp-v2_10-x64.dol` [tests/libapp-v2_10-x64.dol:1-19]() | x64 (AMD64) | Dart v2.10 | Pre-generated expected output dump for x64. |
| `tests/libapp-v2_10-arm64v8.so` [tests/libapp-v2_10-arm64v8.so:1-1]() | ARM64 (v8) | Dart v2.10 | Mobile target AOT snapshot binary (64-bit). |
| `tests/libapp-v2_10-arm64v8.dol` [tests/libapp-v2_10-arm64v8.dol:1-19]() | ARM64 (v8) | Dart v2.10 | Pre-generated expected output dump for arm64v8. |
| `tests/libapp-v2_10-armv7.so` [tests/libapp-v2_10-armv7.so:1-1]() | ARMv7 | Dart v2.10 | Mobile target AOT snapshot binary (32-bit). |

Sources: 
- `tests/libapp-v2_10-arm64v8.dol` [tests/libapp-v2_10-arm64v8.dol:1-19]()
- `tests/libapp-v2_10-x64.dol` [tests/libapp-v2_10-x64.dol:1-19]()

---

## 2. Structure of `.dol` Dumps

The `.dol` files are textual representations of the deserialized Dart VM heap structures, class hierarchies, method signatures, and absolute instruction code offsets extracted from the corresponding `libapp.so` binary.

Each dump begins with a banner, followed by a `# SUMMARY` block detailing snapshot metadata, size, hash, and feature flags, succeeded by a `# CLASSES` block listing parsed types and methods [tests/libapp-v2_10-arm64v8.dol:1-44]().

```mermaid
graph TD
    A["ELF Ingestion File\nlibapp-v2_10-arm64v8.so"] -->|Parsed via| B["src/main.py"]
    B -->|Generates| C["Summary Block\nMagic: 0xf5f5dcdc\nVersion: 8ee4ef7a..."]
    B -->|Deserializes| D["Classes & Methods\n_Uint8ArrayView\n_ByteBuffer"]
    C -->|Written to| E["Text Output File\nlibapp-v2_10-arm64v8.dol"]
    D -->|Written to| E
```

Sources: 
- `tests/libapp-v2_10-arm64v8.dol` [tests/libapp-v2_10-arm64v8.dol:1-44]()

---

## 3. Manual Verification Workflow

Developers can run the complete Doldrums pipeline against the test binaries to verify that changes to the parsing logic do not break compatibility with existing snapshot versions.

```mermaid
sequenceDiagram
    participant User as Developer / CLI
    participant Main as src/main.py
    participant ELF as pyelftools / ELF Parser
    participant Snapshot as src/v2_10/Snapshot.py
    participant Output as .dol File / stdout

    User->>Main: python3 src/main.py -v tests/libapp-v2_10-x64.so output.dol
    Main->>ELF: Ingest ELF headers & locate AOT symbols
    ELF-->>Main: Return isolate/VM snapshot blobs & instructions offset
    Main->>Snapshot: Dispatch to version module (src/v2_10)
    Snapshot->>Snapshot: readAlloc() & readFill() passes
    Snapshot-->>Main: Construct DartClass / DartFunction model objects
    Main->>Output: Render text format and compute absolute code offsets
    Output-->>User: Verification complete (compare with tests/*.dol)
```

Sources: 
- `tests/libapp-v2_10-arm64v8.dol` [tests/libapp-v2_10-arm64v8.dol:7-19]()

---

## 4. Summary Block Analysis

The summary section inside the test `.dol` files records vital runtime characteristics of the compiled Flutter engine. For instance, the `libapp-v2_10-arm64v8.dol` header reports [tests/libapp-v2_10-arm64v8.dol:7-19]():

- **Magic**: `0xf5f5dcdc` ( Dart AOT snapshot magic indicator )
- **Kind**: Full AOT (full + AOT code)
- **Version Hash**: `8ee4ef7a67df9845fba331734198a953` (maps to Dart v2.10 signature table)
- **Features**: `product`, `use_bare_instructions`, `dedup_instructions`, `no-null-safety`
- **Object Counts**: ~58,151 objects across 257 clusters

Sources: 
- `tests/libapp-v2_10-arm64v8.dol` [tests/libapp-v2_10-arm64v8.dol:7-19]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logo.png](logo.png)
- [src/v2_10/ClassId.py](src/v2_10/ClassId.py)
- [src/v2_10/Constants.py](src/v2_10/Constants.py)
- [src/v2_10/Kind.py](src/v2_10/Kind.py)

</details>



This page defines core Dart Virtual Machine (VM) and snapshot concepts used throughout the Doldrums codebase, mapping natural language technical terms directly to their corresponding Python classes, enums, constants, and data structures.

---

## 1. Snapshot and Snapshot Header

A **Snapshot** is a serialized representation of a Dart heap, containing objects, classes, functions, and metadata required to jump-start the Dart VM without re-running initialization scripts. The **Snapshot Header** precedes the snapshot data and defines its structural properties, such as magic numbers, length, and snapshot type.

In Doldrums, header layout parameters are defined as constants, and snapshot kinds are categorized via an enumeration.

```
SnapshotHeaderParsing
[ConstantsPy] --> [MagicField]
[ConstantsPy] --> [LengthField]
[ConstantsPy] --> [KindField]
[KindPy] --> [FullAotKind]
```
*(Sources: [src/v2_10/Constants.py:1-8](), [src/v2_10/Kind.py:3-10]())*

- **`kMagicOffset` / `kMagicSize`**: Identifies the beginning offset and byte size of the snapshot magic signature [src/v2_10/Constants.py:1-2]().
- **`kLengthOffset` / `kLengthSize`**: Specifies where the total length of the snapshot stream is stored [src/v2_10/Constants.py:3-4]().
- **`kKindOffset` / `kKindSize`**: Specifies the offset for the snapshot kind identifier [src/v2_10/Constants.py:5-6]().
- **`Kind`**: Enum representing the operational mode of the snapshot, such as `FULL`, `FULL_JIT`, or `FULL_AOT` [src/v2_10/Kind.py:3-10]().

Sources: [src/v2_10/Constants.py:1-8](), [src/v2_10/Kind.py:3-10]()

---

## 2. Class IDs (CIDs)

A **Class ID (CID)** is a numeric identifier assigned to every distinct class or primitive type within the Dart VM heap. Predefined CIDs represent fundamental system types (such as `OBJECT`, `SMI`, `STRING`, `ARRAY`) and establish a stable index range prior to loading user-defined classes.

```
ClassIdRouting
[ClassIdEnum] --> [ObjectCid]
[ClassIdEnum] --> [InstanceCid]
[ClassIdEnum] --> [TypedDataCid]
```
*(Sources: [src/v2_10/ClassId.py:5-174]())*

- **`ClassId`**: An enumeration mapping VM class identifiers from `ILLEGAL` (0) up to predefined system limits (`NUM_PREDEFINED`) [src/v2_10/ClassId.py:5-174]().
- **`OBJECT` (3)**: The root base class for all Dart reference objects [src/v2_10/ClassId.py:22]().
- **`INSTANCE` (42)**: The base CID for standard user-defined class instances [src/v2_10/ClassId.py:61]().
- **`SMI` (52)**: Small integers represented directly as tagged immediate values [src/v2_10/ClassId.py:71]().

Sources: [src/v2_10/ClassId.py:5-174]()

---

## 3. AOT Symbols and Blobs

**AOT (Ahead-of-Time) Symbols** are exported ELF symbols embedded within a Flutter binary (`libapp.so`). They point to four distinct memory blobs separating VM and Isolate heaps into data segments and instruction segments.

```
AotSymbolResolution
[ConstantsPy] --> [VmSnapshotData]
[ConstantsPy] --> [VmSnapshotInstructions]
[ConstantsPy] --> [IsolateSnapshotData]
[ConstantsPy] --> [IsolateSnapshotInstructions]
```
*(Sources: [src/v2_10/Constants.py:43-48]())*

- **`_kDartVmSnapshotData`**: Points to global VM-wide class structures and shared runtime constants [src/v2_10/Constants.py:44]().
- **`_kDartVmSnapshotInstructions`**: Points to shared native machine code stubs executed by the Dart VM [src/v2_10/Constants.py:45]().
- **`_kDartIsolateSnapshotData`**: Points to application-specific isolate heap objects, class definitions, and symbol tables [src/v2_10/Constants.py:46]().
- **`_kDartIsolateSnapshotInstructions`**: Points to compiled application native functions (`libapp.so` absolute code offsets) [src/v2_10/Constants.py:47]().

Sources: [src/v2_10/Constants.py:43-48]()

---

## 4. Typed Data and Memory Views

**Typed Data** refers to homogeneous arrays of primitive numeric data (e.g., `Int8`, `Float32`) optimized for performance. **Views** and **External Typed Data** allow overlaying or pointing directly to raw underlying byte buffers without copying memory.

```
TypedDataClassification
[ClassIdModule] --> [IsTypedDataBaseClass]
[ClassIdModule] --> [IsTypedDataViewClass]
[ClassIdModule] --> [IsExternalTypedDataClass]
```
*(Sources: [src/v2_10/ClassId.py:6-18](), [src/v2_10/Constants.py:17-19]())*

- **`isTypedDataBaseClass(cid)`**: Checks if a given CID falls within the contiguous range of typed data classes [src/v2_10/ClassId.py:6-7]().
- **`isTypedDataViewClass(cid)`**: Determines if a CID represents a view wrapper using remainder arithmetic against `kTypedDataCidRemainderView` [src/v2_10/ClassId.py:9-12](), [src/v2_10/Constants.py:18]().
- **`isExternalTypedDataClass(cid)`**: Identifies external memory allocations using `kTypedDataCidRemainderExternal` [src/v2_10/ClassId.py:13-15](), [src/v2_10/Constants.py:19]().

Sources: [src/v2_10/ClassId.py:6-18](), [src/v2_10/Constants.py:17-19]()

---

## 5. Object Alignment and Word Size

Heap objects within Dart snapshots adhere to strict alignment and pointer sizing rules determined by target CPU architectures (such as ARM64, ARMv7, or x64).

- **`kWordSize`**: The size of a pointer/word in bytes, set to `8` for 64-bit architectures [src/v2_10/Constants.py:12]().
- **`kObjectAlignment`**: The byte-alignment boundary requirement for heap-allocated objects, typically `16` bytes [src/v2_10/Constants.py:14]().
- **`kMaxObjectAlignment`**: The maximum supported alignment constraint for custom data structures [src/v2_10/Constants.py:10]().

Sources: [src/v2_10/Constants.py:10-15]()