# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



`darter` is a Python module designed to fully parse the internal structure of Dart VM snapshots, including native application binaries such as `libapp.so` files from release Flutter applications [README.md:9-10](). It extracts clustered heap data, reconstructs back-references between VM objects, and supports native code disassembly analysis [README.md:12-21]().

This page serves as a high-level parent guide to the architecture of `darter`. For granular details on specific sub-topics, refer to the child pages:
- [Getting Started](#1.1) — Covers installation, optional dependencies, sample usage, and binaries [README.md:37-58]().
- [Getting Started](#1.1) — Covers background on clustered snapshots, snapshot kinds, and reference documentation [README.md:69-107]().

---

## High-Level Architecture

The `darter` parser operates by ingesting raw data and instruction blobs, decoding cluster allocations and object fills, and building an interconnected heap graph of `VMObject` instances [README.md:78-92](). 

### System Component Architecture

```mermaid
graph TD
    File["ELF / AppJIT Blob"] --> Loader["parse_elf_snapshot / parse_appjit_snapshot"]
    Loader --> S["Snapshot [darter/core.py:161]"]
    S --> Clust["make_cluster_handlers [darter/core.py:10]"]
    Clust --> Obj["VMObject [darter/core.py:42]"]
    Obj --> Ref["Reference Graph & refs table"]
    Obj --> Asm["darter.asm Module"]
    Asm --> Cap["Capstone Engine"]
```
*Sources: [README.md:37-47](), [darter/core.py:10-161]()*

The pipeline bridges raw binary inputs into structured Python object graphs, leveraging auxiliary tables and architecture-specific disassembly engines to expose internal Dart runtime constructs [README.md:12-21]().

---

## Child Pages

### 1.1. Getting Started
For information on installing prerequisites such as `pyelftools` and `Capstone`, loading snapshots, and exploring sample binaries in `samples/`, see [Getting Started](#1.1) [README.md:37-58]().

### 1.2. Dart Snapshot Format Primer
For background information regarding clustered object serialization, AOT versus JIT snapshot variants, and version tracking notes in `info/`, see [Dart Snapshot Format Primer](#1.2) [README.md:69-107]().

Sources: [README.md:9-107](), [darter/core.py:10-161]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [samples/arm-app.so](samples/arm-app.so)
- [samples/arm64-app.so](samples/arm64-app.so)

</details>



## Purpose and Scope

The purpose of this page is to guide users through setting up `darter`, installing its optional dependencies for advanced features, understanding the included sample binaries, and executing the initial loading workflow for a Dart VM snapshot. 

`darter` is a specialized Python parser designed to ingest, decode, and analyze binary Dart snapshots—such as the `libapp.so` files found in compiled release Flutter applications [README.md:7-10](). It handles memory structures, heap reference graphs, and object graph construction across multiple architecture configurations and snapshot types (AppAOT, AppJIT, and old snapshots) [README.md:12-15]().

Sources: [README.md:7-15]()

---

## Installation and Dependencies

The core parser implementation requires no external dependencies beyond the Python standard library [README.md:39-40](). However, parsing specific container formats and performing native code analysis require optional third-party packages.

### Dependency Matrix

| Dependency | Purpose | Required For | Code / Module Reference |
| :--- | :--- | :--- | :--- |
| **Python Standard Library** | Core snapshot parsing, heap graph traversal, primitive decoding | All operations | `darter/read.py`, `darter/snapshot.py` |
| **pyelftools** | ELF container parsing and blob extraction | Parsing ELF-wrapped AOT snapshots | `parse_elf_snapshot(...)` [README.md:39-41]() |
| **Capstone Engine** | Instruction disassembly and native reference analysis | Native code analysis and pattern matching | `darter.asm` module [README.md:43-45]() |

### Installing Optional Packages

To install the optional dependencies required for full functionality (ELF extraction and Capstone-based disassembly):

```bash
pip install pyelftools capstone
```

Sources: [README.md:39-46]()

---

## Sample Binaries

To facilitate testing and exploration without requiring a custom-built Flutter application, `darter` provides pre-compiled sample binaries inside the `samples/` directory [README.md:55-57](). These binaries serve as reference artifacts for specific architectures:

*   `samples/arm-app.so`: An ELF AOT snapshot compiled for 32-bit ARM architectures.
*   `samples/arm64-app.so`: An ELF AOT snapshot compiled for 64-bit ARM (AArch64) architectures.

These files allow developers to test `parse_elf_snapshot` routines and verify Capstone disassembly backends immediately after cloning the repository.

Sources: [README.md:55-57](), [samples/arm-app.so:1](), [samples/arm64-app.so:1]()

---

## Architecture to Code Entity Mapping

The following diagram bridges high-level architectural concepts (such as ELF loading and disassembly analysis) with the concrete modules and functions responsible for executing them.

```mermaid
graph TD
    subgraph NaturalLanguage["High-Level Capabilities"]
        ELFLoad["ELF Snapshot Extraction"]
        Disasm["Native Code Disassembly"]
        Graph["Heap Graph Navigation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PE["parse_elf_snapshot() in darter/snapshot.py"]
        CA["darter.asm module / make_engine()"]
        SR["Snapshot class & VMObject in darter/snapshot.py"]
    end

    ELFLoad --> PE
    Disasm --> CA
    Graph --> SR
```
Sources: [README.md:7-21](), [README.md:39-46]()

---

## Loading a Snapshot

Because `darter` does not provide a standalone CLI application, it is designed to be embedded within interactive Python scripts or Jupyter notebooks [README.md:47-49](). The library features zero-configuration autodetection, automatically inspecting snapshot headers to determine architecture settings, flag configurations, and snapshot types [README.md:15-16]().

### Recommended Exploration Workflow

1. Open an interactive Jupyter session [README.md:51-53]().
2. Explore the introductory walkthrough workflow provided in `1-introduction.ipynb` [README.md:51-52]().
3. Advance to `2-playground.ipynb` for advanced queries, string table extractions, and object usage tracking [README.md:52-53]() [README.md:24-28]().

### Snapshot Ingestion Pipeline

The data flow from a raw file on disk to an indexed heap graph is illustrated below:

```mermaid
graph TD
    File["Raw Binary file e.g., samples/arm64-app.so"] -->|parse_elf_snapshot| Extract["Blob & Symbol Extraction"]
    Extract -->|Header & Settings Autodetection| Snap["Snapshot Class Instance"]
    Snap -->|Cluster Reading & CID Linking| Heap["VMObject Reference Graph"]
    Heap -->|darter.asm / Capstone| Disasm["Disassembled Code & Native References"]
```
Sources: [README.md:12-21](), [README.md:39-46](), [samples/arm64-app.so:1]()

---

## License and Compatibility

### Licensing

`darter` is licensed under the **GNU Affero General Public License v3.0 (AGPLv3)** [LICENSE:1-3](). Users incorporating or modifying `darter` within network services or distributed utilities must adhere to the copyleft stipulations defined in the `LICENSE` file.

### Version Compatibility Note

Dart VM snapshot formats change frequently across SDK versions without a standardized formal specification [README.md:1-3](), [README.md:70-73](). The parser implementation was originally engineered targeting dart-sdk version `1ef83b86ae` [README.md:69](). Snapshots generated by modern Dart or Flutter toolchains may require adjustments to match internal VM structural shifts [README.md:1-3]().

Sources: [README.md:1-3](), [README.md:69-73](), [LICENSE:1-3]()

---

# Page: Dart Snapshot Format Primer

# Dart Snapshot Format Primer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [info/info.md](info/info.md)
- [info/serialization-notes.md](info/serialization-notes.md)

</details>



The purpose and scope of this section is to provide essential technical background on Dart VM snapshots, explaining how clustered and image-based snapshots are organized, the distinctions between snapshot kinds (AOT vs JIT), and referencing core serialization details documented in `info/` (`[info/serialization-notes.md]()`, `[info/info.md]()`).

---

## 1. Background on Clustered and Image Snapshots

The Dart Virtual Machine serializes its internal heap state into binary blobs known as snapshots. Rather than serializing individual objects with redundant type metadata, the Dart VM uses *clustered snapshots*. Objects are grouped into clusters by their class ID (CID), allowing type and structural information to be written once per cluster rather than per object `[README.md:82-87]`, `[info/serialization-notes.md:26-27]`.

A snapshot deserialization pipeline generally comprises:
- An **allocation section**, where objects in each cluster are instantiated without their fields populated `[README.md:82]`, `[info/serialization-notes.md:28-32]`.
- A **fill section**, where the fields and internal references of those objects are populated `[README.md:83]`, `[info/serialization-notes.md:33]`.
- A **roots section**, which initializes the `ObjectStore` and anchors global references `[info/serialization-notes.md:34]`.

For architecture-dependent snapshots (such as AOT and JIT binaries), separate data and instruction sections exist, where instructions are aligned and loaded into executable memory spaces.

```mermaid
graph TD
    A["Snapshot Blob"] --> B["Header & Version"]
    B --> C["Allocation Section"]
    C --> D["Fill Section"]
    D --> E["Roots Section"]
    E --> F["Heap Graph & Reference Table"]

    sub-sections
    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    end
```
*Figure 1.1: Clustered Snapshot Parsing Data Flow (`[README.md:80-87]`, `[info/serialization-notes.md:28-34]`).*

**Sources:** `[README.md:80-87]`, `[info/serialization-notes.md:28-34]`

---

## 2. Snapshot Kinds: AOT vs JIT

Dart snapshots come in several distinct variants depending on whether they are intended for Ahead-Of-Time (AOT) execution, Just-In-Time (JIT) compilation, or core library initialization `[info/info.md:34-44]`.

| Snapshot Kind | Description | Includes Code? | Includes Bytecode? |
| :--- | :--- | :--- | :--- |
| `kCore` / `kCoreJIT` | Base core library snapshots | Variable | Variable |
| `kAppJIT` | Application JIT snapshot containing incremental state and bytecode | Yes (FullJIT) | Yes (Full) |
| `kAppAOTBlobs` / `kAppAOTAssembly` / `kAppAOTElf` | Ahead-of-time compiled native snapshots (e.g., Flutter `libapp.so`) | Yes (FullAOT) | No |
| `kVMAOTAssembly` | VM-level AOT snapshot containing VM isolates and core stubs | Yes | No |

As outlined in `[info/serialization-notes.md:11-14]`, snapshots containing native code (`FullJIT`, `FullAOT`) place their instructions section immediately following the snapshot data, aligned to `kMaxObjectAlignment`.

```mermaid
graph LR
    sub-types["Snapshot Types"]
    JIT["kAppJIT / FullJIT"] --> CodeJIT["Contains Bytecode & JIT Code"]
    AOT["kAppAOTElf / FullAOT"] --> CodeAOT["Contains Native AOT Code (e.g., libapp.so)"]
    end
```
*Figure 1.2: Snapshot Kinds and Code Inclusion (`[info/serialization-notes.md:11-14]`, `[info/info.md:34-44]`).*

**Sources:** `[info/serialization-notes.md:11-18]`, `[info/info.md:34-44]`

---

## 3. Snapshot Header and Serialization Reference Notes

Every valid snapshot begins with a strict binary header layout. According to `[info/serialization-notes.md:5-18]`, the header format is structured as follows:

```mermaid
classDiagram
    class SnapshotHeader {
        +int32 magicValue (0xdcdcf5f5)
        +int64 length
        +int64 kind
        +char[32] versionString
        +string featuresString
    }
```
*Figure 1.3: Snapshot Header Layout (`[info/serialization-notes.md:5-18]`).*

### Integer and Varint Encodings
Except for the initial `Header` fields (which are fixed-width integers), integer values throughout the snapshot data are encoded using a modified, inverted SLEB128 variant where the high bit is set to 1 to terminate the integer (`[info/serialization-notes.md:23-24]`). CIDs are typically signed 32-bit integers (`int32`), while object tags are stored as single-byte values (`uint8`) (`[info/serialization-notes.md:20-22]`).

### Instructions and Global Object Pool Layout
In compiled native code snapshots, global data references rely heavily on the Global Object Pool (`ObjectPool`). Register conventions (such as register `r5` holding the pool's data pointer minus one byte) allow compact instruction patching and PC-relative addressing (`[info/serialization-notes.md:39-48]`). Furthermore, `RawInstructions` objects expose multiple entry points depending on whether execution requires monomorphic/polymorphic or checked/unchecked dispatch semantics (`[info/serialization-notes.md:50-86]`).

**Sources:** `[info/serialization-notes.md:1-86]`

---

# Page: Snapshot Parsing Core

# Snapshot Parsing Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



The purpose of this section is to provide a high-level overview of the `darter` snapshot parsing pipeline, which bridges raw binary snapshot files (such as `libapp.so` ELF binaries or AppJIT memory dumps) to a fully resolved, navigable heap graph of `VMObject` instances [darter/core.py:1-48](). 

This page outlines the architecture of the parsing core, covering file loading, snapshot metadata initialization, object cluster handling, reference graph construction, and auxiliary structure decoding. Detailed technical mechanics are documented in the respective child pages linked below.

## Pipeline Architecture

```mermaid
graph TD
    File["SnapshotFile"] --> Loaders["FileLoaders parse_elf_snapshot / parse_appjit_snapshot"]
    Loaders --> Blobs["BlobBuffers Data & Instructions"]
    Blobs --> Pipeline["SnapshotPipeline Snapshot class in darter/core.py"]
    Pipeline --> Handlers["ClusterHandlers make_cluster_handlers"]
    Pipeline --> BaseObjs["BaseObjects init_base_objects"]
    Handlers --> Heap["HeapGraph VMObject and refs table"]
    BaseObjs --> Heap
    Pipeline --> Aux["AuxDecoders parse_pc_descriptors / parse_code_source_map"]
```
*Sources: [darter/core.py:1-13](), [darter/other.py:1-45]()*

---

## 2.1 File Loaders: ELF AOT and AppJIT

Before heap parsing can begin, raw snapshot data must be extracted from container formats or memory images. File loaders analyze ELF section headers, locate symbol tables, extract `.rodata` and `.instructions` segments, handle page alignments, and resolve base VM snapshot dependencies.

For detailed documentation and implementation specifics, see [File Loaders: ELF AOT and AppJIT](#2.1).

*Sources: [darter/core.py:161-165]()*

---

## 2.2 Snapshot Class and Parse Pipeline

The `Snapshot` class serves as the orchestrator for parsing an individual snapshot [darter/core.py:161-165](). It reads the snapshot header, autodetects target architectures and flags, coordinates cluster reading, establishes root objects, resolves class IDs (CIDs), and builds the global object reference graph.

For detailed documentation, see [Snapshot Class and Parse Pipeline](#2.2).

*Sources: [darter/core.py:1-165]()*

---

### 2.2.1 VMObject and the Reference Graph

Every entity residing in the Dart heap is encapsulated as a `VMObject` [darter/core.py:42-48](). A `VMObject` maintains a reference ID (`ref`), a cluster context (`cluster`), and an internal dictionary of fields (`x`) [darter/core.py:43-47](). It provides helper methods to query type information (`is_cid()`, `is_array()`, `is_string()`, `is_instance()`) [darter/core.py:53-60](), extract collection values (`values()`) [darter/core.py:61-72](), format representations (`__str__()`) [darter/core.py:73-84](), and trace object ancestry (`describe()`, `locate()`) [darter/core.py:127-156]().

For detailed documentation, see [Snapshot Class and Parse Pipeline](#2.2).

*Sources: [darter/core.py:42-159]()*

---

### 2.2.2 Reading Primitives

Binary stream consumption relies on helper reading functions for parsing variable-length integers (LEB128/uleb128), null-terminated cstrings, token positions, CIDs, and floating-point values [darter/other.py:5-18](). These primitives provide the foundational byte-level reading operations used throughout cluster parsing and auxiliary structure decoding.

For detailed documentation, see [Snapshot Class and Parse Pipeline](#2.2).

*Sources: [darter/other.py:5-18]()*

---

## 2.3 Cluster Handlers

Dart VM snapshots store serialized objects grouped into **clusters**. The `make_cluster_handlers` function and `HandlerStore` coordinate these clusters using a two-phase allocation and filling strategy [darter/core.py:10-10](). Specialized handlers—such as `RODataHandler`, `ClassHandler`, `InstanceHandler`, `FunctionHandler`, `ObjectPoolHandler`, and string/PC descriptor handlers—transform serialized binary representations into rich Python objects.

For detailed documentation, see [Cluster Handlers](#2.3).

*Sources: [darter/core.py:10-10]()*

---

## 2.4 Auxiliary Structure Decoders

Snapshots frequently embed auxiliary binary structures such as PC descriptors and code source maps. Functions like `parse_pc_descriptors` and `parse_code_source_map` process these data streams via `BytesIO` streams to recover instruction offsets, try-block indices, deoptimization IDs, and code mapping opcodes (`kChangePosition`, `kAdvancePC`, `kPushFunction`, `kPopFunction`, `kNullCheck`) [darter/other.py:8-45]().

For detailed documentation, see [Auxiliary Structure Decoders](#2.4).

*Sources: [darter/other.py:1-45]()*

---

## Natural Language to Code Entity Mappings

To connect abstract parsing concepts to the underlying codebase, the diagrams below map system subsystems to their corresponding classes and functions.

### Core Pipeline Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Snapshot Parser Orchestrator"]
        NL2["Heap Object Wrapper"]
        NL3["Auxiliary Data Decoders"]
    end

    subgraph "CodeEntitySpace"
        CE1["Snapshot in darter/core.py"]
        CE2["VMObject in darter/core.py"]
        CE3["parse_pc_descriptors and parse_code_source_map in darter/other.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
*Sources: [darter/core.py:42-165](), [darter/other.py:8-45]()*

### Object Inspection and Primitives Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N1["Reference Graph Inspection"]
        N2["Variable-Length Integer Readers"]
        N3["Cluster Handler Dispatcher"]
    end

    subgraph "CodeEntitySpace"
        C1["VMObject.locate and VMObject.describe in darter/core.py"]
        C2["readint and read_uleb128 in darter/other.py"]
        C3["make_cluster_handlers in darter/clusters.py"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
```
*Sources: [darter/core.py:10-10](), [darter/core.py:127-156](), [darter/other.py:5-18]()*

---

# Page: File Loaders: ELF AOT and AppJIT

# File Loaders: ELF AOT and AppJIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/constants.py](darter/constants.py)
- [darter/data/class_ids.json](darter/data/class_ids.json)
- [darter/file.py](darter/file.py)

</details>



## Purpose and Scope

The file loader module (`darter/file.py`) is responsible for unwrapping, locating, and reading Dart VM and isolate snapshots from two primary container formats: AOT-compiled ELF shared libraries (such as Flutter's `libapp.so`) and AppJIT snapshot files. It extracts the raw blob buffers and virtual/file offsets for the four standard snapshot regions (VM Data, VM Instructions, Isolate Data, and Isolate Instructions) and instantiates the core `Snapshot` parser for both the base VM and the application isolate.

Sources: `[darter/file.py:1-86](), [darter/constants.py:100-112]()`

---

## ELF AOT Snapshot Parsing (`parse_elf_snapshot`)

The function `parse_elf_snapshot(fname, **kwargs)` parses Ahead-Of-Time (AOT) compiled binaries by inspecting ELF symbol tables. It requires the optional `pyelftools` library.

### Implementation Details

1. **Symbol Table Resolution**: The loader opens the file using `ELFFile` and iterates over sections to locate `SymbolTableSection` instances [darter/file.py:26-29](). It builds a dictionary mapping symbol names to their corresponding ELF symbol entries.
2. **Blob Extraction**: It queries `kAppAOTSymbols` to extract four critical symbols:
   - `_kDartVmSnapshotData` [darter/constants.py:108]()
   - `_kDartVmSnapshotInstructions` [darter/constants.py:109]()
   - `_kDartIsolateSnapshotData` [darter/constants.py:110]()
   - `_kDartIsolateSnapshotInstructions` [darter/constants.py:111]()
   
   For each symbol, the loader finds the containing ELF section, computes the virtual address offset (`st_value - sh_addr`), slices the exact size (`st_size`), and records the virtual address as the segment offset [darter/file.py:33-38]().
3. **Snapshot Pipeline**: 
   - First, a base VM snapshot is parsed by calling `Snapshot` with `vm=True` using the VM data and instructions blobs [darter/file.py:41-44]().
   - Second, the application isolate snapshot is parsed, passing the resulting `base` VM snapshot [darter/file.py:45-48]().
4. **Architecture Validation**: It validates the ELF machine type (`e_machine`) and ELF class (`elfclass`) against the parsed snapshot architecture (`res.arch` and `res.is_64`) [darter/file.py:50-52]().

```mermaid
graph TD
    A["ELF File (fname)"] --> B["ELFFile(open) [darter/file.py:26]"]
    B --> C["SymbolTableSection [darter/file.py:28]"]
    C --> D["kAppAOTSymbols [darter/constants.py:107]"]
    D --> E["Extract Blobs & Virtual Addresses [darter/file.py:32]"]
    E --> F["Snapshot(vm=True) [darter/file.py:42]"]
    E --> G["Snapshot(base=base) [darter/file.py:46]"]
    F --> H["VM Snapshot Parsed"]
    G --> I["Isolate Snapshot Parsed"]
    H --> J["Architecture Validation [darter/file.py:50]"]
    I --> J
```
Sources: `[darter/file.py:17-53](), [darter/constants.py:107-112]()`

---

## AppJIT Snapshot Parsing (`parse_appjit_snapshot`)

The function `parse_appjit_snapshot(fname, base=None, **kwargs)` parses Just-In-Time application snapshots (`AppJIT`), which do not rely on ELF headers but use a custom header format with strict page alignments.

### Implementation Details

1. **Header Validation**: The loader reads an 8-byte magic number from the stream and verifies it against `kAppJITMagic` (`0xf6f6dcdc`) [darter/constants.py:102](), [darter/file.py:60-63](). It then reads four 8-byte signed integers representing the lengths of the snapshot blobs [darter/file.py:64]().
2. **Page Alignment**: Unlike ELF AOT where symbols define exact virtual addresses, AppJIT blobs are aligned to page boundaries (`kAppSnapshotPageSize = 4 * 1024` bytes) [darter/constants.py:103](). Before reading each blob, the file pointer is advanced to the next multiple of `kAppSnapshotPageSize` [darter/file.py:68-71]().
3. **Blob Extraction and Parsing**:
   - Extracts four sequential blobs: VM Data, VM Instructions, Isolate Data, and Isolate Instructions [darter/file.py:67-71]().
   - If the VM data blob is present (`blobs[0]`), it parses the base VM snapshot (`vm=True`) [darter/file.py:74-78](). Otherwise, it skips VM parsing [darter/file.py:79-81]().
   - Finally, it parses the isolate snapshot with the provided or newly parsed `base` snapshot [darter/file.py:83-86]().

```mermaid
graph TD
    A["AppJIT File (fname)"] --> B["Unpack Magic: kAppJITMagic [darter/file.py:61]"]
    B --> C["Unpack 4 Lengths [darter/file.py:64]"]
    C --> D["Align to kAppSnapshotPageSize (4KB) [darter/file.py:69]"]
    D --> E["Read Blob Data & Record Offset [darter/file.py:70]"]
    E --> F{"VM Blob Present? [darter/file.py:74]"}
    F -- Yes --> G["Snapshot(vm=True) [darter/file.py:76]"]
    F -- No --> H["Skip Base VM [darter/file.py:80]"]
    G --> I["Snapshot(base=base) [darter/file.py:84]"]
    H --> I
    I --> J["Return Isolate Snapshot"]
```
Sources: `[darter/file.py:55-86](), [darter/constants.py:101-104]()`

---

# Page: Snapshot Class and Parse Pipeline

# Snapshot Class and Parse Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



This page covers the core parsing pipeline implemented in `darter/core.py`, which transforms raw binary blobs (such as data and instructions sections extracted from an ELF or AppJIT snapshot) into a fully structured heap representation. 

For deep technical details on object representations and reference graphs, see [VMObject and the Reference Graph](#2.2.1). For low-level binary reading utilities, see [Reading Primitives](#2.2.2).

```mermaid
graph TD
    sub:Binary["Binary Blobs"] -->|parse_elf_snapshot| sub:Snapshot["Snapshot Class [darter/core.py:161]"]
    sub:Snapshot -->|Read Headers & Features| sub:Settings["Settings Autodetection [darter/core.py:21]"]
    sub:Snapshot -->|Read Clusters| sub:Clusters["Cluster Handlers [darter/clusters.py]"]
    sub:Snapshot -->|Link CIDs & Roots| sub:Heap["VMObject Heap [darter/core.py:42]"]

    style sub:Binary fill:none,stroke:#333,stroke-width:2px
    style sub:Snapshot fill:none,stroke:#333,stroke-width:2px
    style sub:Settings fill:none,stroke:#333,stroke-width:2px
    style sub:Clusters fill:none,stroke:#333,stroke-width:2px
    style sub:Heap fill:none,stroke:#333,stroke-width:2px
```
Sources: [darter/core.py:1-165]()

---

## 1. Header Parsing and Settings Autodetection

When a snapshot is loaded, the parser reads snapshot headers, flags, and feature strings. The `parse_features` function processes feature tokens (handling optional prefixes such as `no-`) into a configuration dictionary used during parsing [darter/core.py:21-29]. 

Depending on the snapshot version and architecture flags detected in the header, the parser autodetects runtime settings, such as precompiled AOT modes, pointer sizes, and active class ID ranges.

```mermaid
graph LR
    sub:Raw["Raw Feature String"] -->|parse_features| sub:Dict["Feature Dictionary [darter/core.py:21]"]
    sub:Dict -->|Configure| sub:Snapshot["Snapshot Settings"]

    style sub:Raw fill:none,stroke:#333,stroke-width:2px
    style sub:Dict fill:none,stroke:#333,stroke-width:2px
    style sub:Snapshot fill:none,stroke:#333,stroke-width:2px
```
Sources: [darter/core.py:21-29]()

---

## 2. Cluster Reading and Object Allocation

Dart VM snapshots group serialized objects into "clusters" by type or allocation batch. The parse pipeline delegates cluster reading to specialized handlers (see Section 2.3 in the main TOC). 

Clusters are processed in distinct phases (typically allocation and field filling) to handle cyclic references correctly. For details on primitive readers used during cluster parsing, see [Reading Primitives](#2.2.2).

Sources: [darter/core.py:10-13]()

---

## 3. Root Objects and CID Linking

Once clusters are deserialized into memory, the `Snapshot` instance establishes the root object set and resolves Class IDs (Cids) for each object. 

The `format_cid` lambda maps numeric CIDs to predefined class names using `kClassId` [darter/core.py:31-32]. The `VMObject` class provides helper methods like `is_cid`, `is_array`, `is_string`, and `is_instance` to query an object's runtime type based on these linked CIDs [darter/core.py:53-60].

```mermaid
graph TD
    sub:RawCID["Raw CID"] -->|format_cid| sub:Name["Predefined kClassId [darter/core.py:31]"]
    sub:Name -->|Query| sub:VMObj["VMObject.is_cid [darter/core.py:53]"]

    style sub:RawCID fill:none,stroke:#333,stroke-width:2px
    style sub:Name fill:none,stroke:#333,stroke-width:2px
    style sub:VMObj fill:none,stroke:#333,stroke-width:2px
```
Sources: [darter/core.py:31-60]()

---

## 4. The `Snapshot` Class and Table Building

The `Snapshot` class serves as the primary coordinator for the entire parsing pipeline [darter/core.py:161]. It manages the global reference table (`refs`), links base objects (`init_base_objects`), processes object clusters, and constructs the heap graph.

Each parsed heap entity is wrapped in a `VMObject` instance, which tracks its assigned reference index (`ref`), container `cluster`, and internal properties dictionary (`x`) [darter/core.py:42-48]. For more information on navigating these references and locating objects in the heap graph, see [VMObject and the Reference Graph](#2.2.1).

Sources: [darter/core.py:42-165]()

---

# Page: VMObject and the Reference Graph

# VMObject and the Reference Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



## Purpose and Scope
This section covers the representation of parsed Dart VM heap objects via the `VMObject` class in `darter/core.py`. It details how heap objects store their reference IDs, properties, and cluster associations, how base objects and own objects are distinguished, how incoming and outgoing references form a reference graph, and how structural navigation (`describe()` and `locate()`) allows traversing object hierarchies.

---

## 1. VMObject Representation and Classification

The `VMObject` class represents an individual object instantiated from a snapshot cluster [darter/core.py:42-48](). Each object maintains references to its parent snapshot context (`s`), its reference identifier (`ref`), its cluster definition (`cluster`), its parsed fields (`x`), and a list of source references (`src`) [darter/core.py:43-48]().

Objects are categorized into predefined classifications and Class IDs (CIDs) using dedicated helper methods:
- `is_base()` and `is_own()` check whether an object belongs to the preallocated base object set or the snapshot-specific heap using `s.num_base_objects` [darter/core.py:49-52]().
- `is_cid(*names)` matches the object's cluster CID against expected class names defined in `kkClassId` [darter/core.py:53-54]().
- Specialized type checks include `is_array()` (`Array`, `ImmutableArray`) [darter/core.py:55](), `is_string()` (`OneByteString`, `TwoByteString`) [darter/core.py:56](), `is_instance()` [darter/core.py:57-58](), `is_baseobject()` (`BaseObject`) [darter/core.py:59](), and `is_null()` (where `ref == 1`) [darter/core.py:60]().

```mermaid
graph TD
    sub5["VMObject"] --> sub6["__init__(s, ref, cluster, x)"]
    sub5 --> sub7["is_base() / is_own()"]
    sub5 --> sub8["is_cid(*names)"]
    sub5 --> sub9["is_array() / is_string() / is_instance()"]
    sub5 --> sub10["values()"]
```
*Figure 1: VMObject Core Methods and Classifications [darter/core.py:42-72]()*

Sources: [darter/core.py:42-72]()

---

## 2. Reference Graph and Edge Tracking

The reference graph connects snapshot objects through directed edges. While fields parsed into `x` represent outgoing references from an object, incoming references are monitored via the `src` list [darter/core.py:47](). 

Base objects are initialized early and occupy reference indices up to `num_base_objects` [darter/core.py:50](). Objects with `ref == 4` or specific collection types like `GrowableObjectArray` evaluate their internal structures dynamically through `values()`, asserting valid lengths and unwrapping underlying `Mint` lengths and array data [darter/core.py:61-72]().

```mermaid
graph TD
    VMObject[VMObject] -->|has ref & cluster| Snapshot[Snapshot]
    VMObject -->|contains fields| Fields[x dictionary]
    VMObject -->|tracks incoming paths| Sources[src list]
    Snapshot -->|num_base_objects threshold| BaseCheck[is_base() / is_own()]
```
*Figure 2: Reference Graph Integration in Snapshot Parsing [darter/core.py:43-52]() [darter/core.py:143]*

Sources: [darter/core.py:43-52](), [darter/core.py:61-72](), [darter/core.py:143]()

---

## 3. String Representation and Extra Fields

`VMObject` implements string conversion methods to provide readable summaries of heap objects:
- `__str__()` formats objects based on their CID or special states (e.g., base objects, instances, strings) [darter/core.py:73-84]().
- `format_cid(cid)` maps numeric CIDs to names using `kClassId` [darter/core.py:31-32]().
- `unob_string(str)` extracts unobfuscated string values or falls back to raw values [darter/core.py:34]().
- `get_extra_fields()` extracts type-specific details, such as lengths for arrays, targets for `UnlinkedCall`, parameters for `Function`, field offsets and types for `Field`, and URLs for `Library` or `Script` [darter/core.py:85-126]().

Sources: [darter/core.py:31-34](), [darter/core.py:73-126]()

---

## 4. Navigation, `describe()`, and `locate()`

To understand an object's context within the VM, `VMObject` provides structural traversal via `locate()` and `describe()` [darter/core.py:127-156]().

- `describe()` formats full information about an object including its code location path returned by `locate()` [darter/core.py:127-131]().
- `locate()` returns a list of parent objects or positional descriptors, recursively building ancestry paths via `with_next` [darter/core.py:132-156]().
  - For `Code` objects, it inspects `x['owner']`, checks for allocation stubs (`allocation_stub`), or resolves root sources [darter/core.py:138-145]().
  - For `Function` objects, it resolves `ClosureData` parent functions or general owners [darter/core.py:146-149]().
  - For `PatchClass` and `Field`, it traverses origin classes and owners [darter/core.py:150-154]().
  - For `Class`, it terminates the path recursion [darter/core.py:155-156]().

```mermaid
graph TD
    VMObj[VMObject.describe()] --> Loc[VMObject.locate()]
    Loc -->|Is Code CID| CodeCheck[Check owner or allocation_stub]
    Loc -->|Is Function CID| FuncCheck[Check ClosureData or owner]
    Loc -->|Is Field CID| FieldCheck[Check owner]
    Loc -->|Is PatchClass CID| PatchCheck[Check origin_class]
    CodeCheck --> Parent[Parent VMObject]
    FuncCheck --> Parent
    FieldCheck --> Parent
    PatchCheck --> Parent
```
*Figure 3: Ancestry Traversal Pipeline in locate() [darter/core.py:127-156]()*

Sources: [darter/core.py:127-156]()

---

# Page: Reading Primitives

# Reading Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/read.py](darter/read.py)

</details>



## Purpose and Scope

This page documents the binary stream reading primitives defined in `darter/read.py`. These functions are responsible for parsing low-level data structures from Dart VM snapshots, including variable-length integers (varints/LEB128), null-terminated C-strings, class IDs (`cid`), source token positions, booleans, and floating-point numbers.

Sources: [darter/read.py:1-50]()

---

## String and Basic Type Primitives

The module provides straightforward readers for null-terminated strings and single-byte booleans.

- `readcstr(f)` reads bytes from file-like object `f` until a null byte (`0x00`) is encountered, returning the accumulated `bytes` object [darter/read.py:6-14]().
- `read1(f)` reads a single byte and maps `0` to `False` and `1` to `True` [darter/read.py:34]().

```mermaid
graph TD
    A["readcstr(f)"] --> B["f.read(1)"]
    B --> C{"b[0] == 0?"}
    C -- Yes --> D["Return bytes(buf)"]
    C -- No --> E["buf += b"]
    E --> B
    
    F["read1(f)"] --> G["f.read(1)[0]"]
    G --> H{"Map to bool"}
    H --> I["Return True/False"]

    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:6-34]()

---

## Variable-Length Integer Primitives

Dart VM snapshots extensively use variable-length integer encodings to save space. `darter/read.py` implements both standard unsigned LEB128 and Dart's custom variable-length integer format supporting signed values and bit-width checks.

- `read_uleb128(f)` implements standard unsigned LEB128 decoding, shifting 7 bits per continuation byte [darter/read.py:43-50]().
- `readuint(f, bits=64, signed=False)` decodes Dart's custom variable-length integer format, handling sign extension when `signed=True` and checking bit length bounds [darter/read.py:15-28]().
- `readint(f, bits=64)` is a thin wrapper around `readuint` forcing `signed=True` [darter/read.py:30-31]().

```mermaid
graph TD
    J["read_uleb128(f)"] --> K["Read byte b"]
    K --> L["Extract 7 bits & accumulate"]
    L --> M{"b & 0x80 set?"}
    M -- Yes --> K
    M -- No --> N["Return x"]

    O["readuint(f, bits, signed)"] --> P["Read variable bytes"]
    P --> Q["Accumulate payload bits"]
    Q --> R{"signed == True?"}
    R -- Yes --> S["Apply sign extension math"]
    R -- No --> T["Finalize unsigned integer"]
    S --> U["Return integer x"]
    T --> U

    style J fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:15-32](), [darter/read.py:43-50]()

---

## Domain-Specific Readers

Built on top of the integer and byte primitives are domain-specific parsers used throughout the snapshot parsing pipeline:

- `readcid(f)`: Reads a 32-bit integer representing a Class ID (`cid`), implemented via `readint(f, 32)` [darter/read.py:33]().
- `readtokenposition(f)`: Reads a 32-bit integer representing source code token positions, implemented via `readint(f, 32)` [darter/read.py:35]().
- `readfloat(f)`: Reads a 32-bit float by unpacking a bitcast from a 32-bit unsigned varint [darter/read.py:38]().
- `readdouble(f)`: Reads a 64-bit double by unpacking a bitcast from a 70-bit varint [darter/read.py:39]().

```mermaid
graph TD
    V["Domain Reader Calls"] --> W["readcid(f)"]
    V --> X["readtokenposition(f)"]
    V --> Y["readfloat(f)"]
    V --> Z["readdouble(f)"]

    W --> W1["readint(f, 32)"]
    X --> X1["readint(f, 32)"]
    Y --> Y1["readuint(f, 32)"]
    Z --> Z1["readuint(f, 70)"]

    Y1 --> Y2["pack/unpack float"]
    Z1 --> Z2["pack/unpack double"]

    style V fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:33-39]()

---

# Page: Cluster Handlers

# Cluster Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/clusters.py](darter/clusters.py)

</details>



## Purpose and Scope

This page documents the cluster deserialization architecture in `darter`, implemented primarily in `darter/clusters.py`. Cluster handlers translate serialized Dart VM snapshot clusters into structured object representations. The parser utilizes a two-phase allocation and filling lifecycle managed by `make_cluster_handlers` and nested classes inside `HandlerStore`.

Sources: [darter/clusters.py:1-169]()

---

## 1. The Allocation and Filling Lifecycle

Snapshot clusters are deserialized in two distinct phases to handle circular object references and heap dependencies:

1. **Allocation Phase (`alloc`)**: Iterates through the cluster stream, reads counts or metadata, and reserves object slots using `allocref()`.
2. **Filling Phase (`fill`)**: Populates the fields and properties of previously allocated objects from the binary stream, resolving cross-references using `readref()` or `storeref()`.

```mermaid
graph TD
    subgraph "Allocation Phase"
        A["make_cluster_handlers"] --> B["HandlerStore.alloc"]
        B --> C["allocref(cluster, props)"]
    end
    subgraph "Filling Phase"
        D["Snapshot Parsing Core"] --> E["HandlerStore.fill"]
        E --> F["readref(f, context) / storeref"]
    end
    C --> D
    
    Sources: [darter/clusters.py:10-32]()
```

Sources: [darter/clusters.py:10-32]()

---

## 2. Base Handlers

`make_cluster_handlers` defines several base handler classes that implement standard allocation and filling patterns.

| Base Handler | `do_read_from` | Role / Description |
| --- | --- | --- |
| `Handler` | `True` | Abstract base class storing initialization parameters (`cid`) [darter/clusters.py:37-41](). |
| `SimpleHandler` | `True` | Allocates simple objects with no extra metadata by reading an unsigned integer count [darter/clusters.py:42-45](). |
| `LengthHandler` | `True` | Allocates objects that include a length property [darter/clusters.py:46-49](). |
| `RODataHandler` | `False` | Handles read-only data objects, parsing or mapping offsets directly from `rodata` streams [darter/clusters.py:50-64](). |

```mermaid
graph TD
    Handler["Handler"] --> SimpleHandler["SimpleHandler"]
    Handler --> LengthHandler["LengthHandler"]
    Handler --> RODataHandler["RODataHandler"]
    SimpleHandler --> PatchClass["PatchClass / Function"]
    
    Sources: [darter/clusters.py:37-64]()
```

Sources: [darter/clusters.py:37-64]()

---

## 3. Per-Type Handlers in `HandlerStore`

`HandlerStore` aggregates specialized handlers for specific Dart VM object types. Each handler implements type-specific deserialization semantics.

### TypedData
Parses internal and external typed arrays (e.g., `Int8`, `Uint8`, `Float32`). It inspects the class ID string using regular expressions to determine element sizes and unpack formats, optimizing byte reads for `Uint8` arrays.

Sources: [darter/clusters.py:67-98]()

### Class
Handles Dart class definitions. During `alloc`, it processes predefined and user-defined classes [darter/clusters.py:99-105](). During `fill`, it reads class IDs, instance sizes, field offsets, token positions, and state bits [darter/clusters.py:106-127]().

Sources: [darter/clusters.py:99-127]()

### Instance
Manages regular Dart object instances (`do_read_from = False`) [darter/clusters.py:128-129](). It reads field count offsets and allocates instances [darter/clusters.py:130-134](), then populates canonical flags and fields during the fill phase [darter/clusters.py:135-139]().

Sources: [darter/clusters.py:128-139]()

### Mint and Function
* **`Mint`**: Allocates 64-bit integer objects containing canonical flags and values [darter/clusters.py:149-155]().
* **`Function`**: Extends `SimpleHandler` to store references to unoptimized code, bytecodes, or compiled native code depending on snapshot configuration (`is_precompiled`, `includes_bytecode`, `includes_code`) [darter/clusters.py:161-169]().

Sources: [darter/clusters.py:149-169]()

---

## 4. Component Relationship and Code Mapping

The following diagram associates the abstract cluster handler concepts with their concrete code implementations in `darter/clusters.py`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MCH["make_cluster_handlers(s)"] --> HS["HandlerStore"]
        HS --> ROD["RODataHandler"]
        HS --> TD["TypedData"]
        HS --> CLS["Class"]
        HS --> INS["Instance"]
        HS --> FUN["Function"]
    end

    ROD --> |"try_parse_object"| RO["rodata stream"]
    TD --> |"type_associations"| UNP["struct.unpack"]
    CLS --> |"readcid"| CID["Class ID lookup"]
    INS --> |"readref"| REF["Heap Reference"]

    Sources: [darter/clusters.py:10-169]()
```

Sources: [darter/clusters.py:10-169]()

---

# Page: Auxiliary Structure Decoders

# Auxiliary Structure Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/clusters.py](darter/clusters.py)
- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



## Purpose and Scope

The auxiliary structure decoders module, implemented in `darter/other.py`, handles the deserialization of low-level debugging and mapping metadata embedded in Dart VM snapshots. This includes parsing program counter (PC) descriptors (`parse_pc_descriptors`) which map native instruction offsets to metadata like deoptimization IDs and token positions, and code source maps (`parse_code_source_map`) which correlate native instructions back to source code locations.

Sources: `[darter/other.py:1-45]()`

---

## PC Descriptors Decoding

The function `parse_pc_descriptors(data)` processes raw byte streams representing PC descriptors associated with compiled Dart functions. It reads variable-length unsigned integers (`readuleb128`) to reconstruct descriptor entries [darter/other.py:8-22]().

Each entry decodes a `merged_kind` ULEB128 value, from which the descriptor `kind` and `try_index` are extracted using bitwise operations:
- `kind` is retrieved via `kPcDescriptorKindBits[merged_kind & 0b111][0]` [darter/other.py:13-13]().
- `try_index` is shifted right by 3 bits (`merged_kind >> 3`) [darter/other.py:14-14]().
- `pc_offset` is read as a subsequent ULEB128 integer [darter/other.py:15-15]().
- If running under AOT mode (`kind == kkKind['kFullAOT']`), additional fields `deopt_id` and `token_pos` are read [darter/other.py:16-19]().

```mermaid
graph TD
    Data[Bytes] --> Stream["io.BytesIO(data)"]
    Stream --> Loop["while f.tell() < len(data)"]
    Loop --> ReadMerged["readuleb128(f)"]
    ReadMerged --> Extract["Extract kind & try_index"]
    Extract --> ReadOffset["readuleb128(f) -> pc_offset"]
    ReadOffset --> CheckAOT{"kind == kFullAOT?"}
    CheckAOT -->|Yes| ReadAOT["readuleb128(f) -> deopt_id, token_pos"]
    CheckAOT -->|No| Append["Append to elements list"]
    ReadAOT --> Append
```
Sources: `[darter/other.py:8-22]()`

---

## Code Source Map Decoding

Derived from the Dart VM runtime specifications (`runtime/vm/dwarf.cc` and `runtime/vm/code_descriptors.cc`), code source maps are parsed via `parse_code_source_map(data)` [darter/other.py:24-45](). 

The decoder reads 9-bit integers representing opcodes from `kCodeSourceMapOpCodes`, which defines operations such as `kChangePosition`, `kAdvancePC`, `kPushFunction`, `kPopFunction`, and `kNullCheck` [darter/other.py:25-33](). Depending on the decoded opcode, subsequent 32-bit integers are read using `readint` to form instruction offset or source position tuples [darter/other.py:34-44]().

```mermaid
graph TD
    CodeMapInput["Raw CSM Bytes"] --> InitIO["io.BytesIO(data)"]
    InitIO --> ReadOp["readint(f, 9) -> opcode"]
    ReadOp --> MatchOp{"opcode type"}
    MatchOp -->|kChangePosition| Arg32["readint(f, 32)"]
    MatchOp -->|kAdvancePC| Arg32
    MatchOp -->|kPushFunction| Arg32
    MatchOp -->|kPopFunction| NoArg["No arguments"]
    MatchOp -->|kNullCheck| Arg32
    Arg32 --> StoreOp["Append opcode and argument to ops"]
    NoArg --> StoreOp
```
Sources: `[darter/other.py:24-45]()`

---

# Page: VM Metadata and Data Tables

# VM Metadata and Data Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/constants.py](darter/constants.py)
- [darter/data/class_ids.json](darter/data/class_ids.json)

</details>



The purpose of this page is to provide a high-level overview of the static constants, class identifier tables, base object mappings, and runtime architecture offsets that drive the parsing of Dart VM snapshots in `darter`. 

Because this is a parent page, it summarizes the core metadata structures and links out to detailed child pages for deeper implementation mechanics.

Sources: [darter/constants.py:1-112]()

---

## 3.1 Constants and Class IDs

The parsing engine relies on a set of compile-time constants, magic numbers, version hashes, and class identifier (CID) lists defined in `darter/constants.py` and stored as JSON artifacts under `darter/data/`. 

Key elements include:
- **Version & Magic Values**: `EXPECTED_VERSION` and `MAGIC_VALUE` (`0xdcdcf5f5`) used for header validation [darter/constants.py:7-9]().
- **Class IDs (`kClassId`)**: Loaded from `darter/data/class_ids.json`, establishing the numerical ordering and names of Dart VM classes (e.g., `Object`, `Class`, `Function`, `Instance`) [darter/constants.py:16-21]().
- **Snapshot Kinds (`kKind`)**: Defines the target snapshot variety (`kFull`, `kFullJIT`, `kFullAOT`, `kMessage`, `kNone`) [darter/constants.py:41-49]().
- **Architecture Entry Offsets (`kEntryOffsets`)**: Maps monomorphic and polymorphic dispatch offsets per architecture (`ia32`, `x64`, `arm`, `arm64`, `dbc`) for JIT and AOT modes [darter/constants.py:77-98]().

For details, see [Constants and Class IDs](#3.1).

```mermaid
graph TD
  A["MetadataEntryPoint"] --> B["darter/constants.py"]
  B --> C["EXPECTED_VERSION"]
  B --> D["kClassId"]
  B --> E["kKind"]
  B --> F["kEntryOffsets"]
  D --> G["darter/data/class_ids.json"]
```
Sources: [darter/constants.py:1-112](), [darter/data/class_ids.json:1-1]()

---

## 3.2 Base Objects

During heap initialization, the parser sets up pre-allocated references and stub structures known as base objects. These include stub code lists (`kStubCodeList`), cached inline cache (IC) data arrays, argument descriptors, and predefined base entries that mirror the Dart VM's internal bootstrap process.

For details, see [Base Objects](#3.2).

```mermaid
graph TD
  A["BaseObjectInitialization"] --> B["darter/constants.py"]
  B --> C["kStubCodeList"]
  B --> D["kCachedDescriptorCount"]
  B --> E["kCachedICDataArrayCount"]
```
Sources: [darter/constants.py:62-72]()

---

## 3.3 Runtime Offsets and Type Data

`darter` uses derived runtime offsets (`runtime_offsets.json`) and type structure data to accurately traverse heap layouts across varying Dart SDK versions. These tables are generated via auxiliary pipelines and Jupyter notebooks (`type_data_parsing.ipynb`) that inspect target VM header files and binaries.

For details, see [Runtime Offsets and Type Data](#3.3).

```mermaid
graph TD
  A["RuntimeTypePipeline"] --> B["darter/constants.py"]
  B --> C["kRuntimeOffsets"]
  C --> D["darter/data/runtime_offsets.json"]
```
Sources: [darter/constants.py:65-66]()

---

# Page: Constants and Class IDs

# Constants and Class IDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [darter/constants.py](darter/constants.py)
- [darter/data/class_ids.json](darter/data/class_ids.json)
- [darter/data/stub_code_list.json](darter/data/stub_code_list.json)

</details>



## Purpose and Scope

This page details the static constants, magic values, predefined Class IDs (`kClassId`), snapshot kinds, architecture-specific entry offsets, and data file bindings that govern parsing within `darter`. These constants mirror the internal data structures of the Dart VM and are defined primarily in `darter/constants.py` and associated JSON assets.

Sources: `darter/constants.py:1-113`

---

## Version Control and Magic Values

The parser verifies snapshot compatibility using version hashes and header magic numbers. 

- `EXPECTED_VERSION`: A string hash (`'c8562f0ee0ebc38ba217c7955956d1cb'`) representing the expected target Dart VM version compatibility state [darter/constants.py:7]().
- `MAGIC_VALUE`: The primary 32-bit integer magic value (`0xdcdcf5f5`) used to identify valid Dart snapshot streams [darter/constants.py:9]().
- `kSectionMarker`: A 16-bit marker (`0xABAB`) used to delineate sections within snapshot files [darter/constants.py:11]().
- `kAppJITMagic`: The magic value (`0xf6f6dcdc`) specific to AppJIT blob wrappers [darter/constants.py:102]().
- `kAppSnapshotPageSize`: Standard page alignment size (`4 * 1024` bytes) for AppJIT snapshots [darter/constants.py:103]().
- `kAppAOTSymbols`: List of ELF symbols targeted when parsing AppAOT snapshots (`_kDartVmSnapshotData`, `_kDartVmSnapshotInstructions`, `_kDartIsolateSnapshotData`, `_kDartIsolateSnapshotInstructions`) [darter/constants.py:107-112]().

```mermaid
graph TD
    subgraph "Natural Language Space: Snapshot Headers"
        A["Primary Snapshot Magic"]
        B["AppJIT Blob Magic"]
        C["Section Boundary Marker"]
        D["VM Compatibility Version"]
    end

    subgraph "Code Entity Space: darter/constants.py"
        E["MAGIC_VALUE = 0xdcdcf5f5"]
        F["kAppJITMagic = 0xf6f6dcdc"]
        G["kSectionMarker = 0xABAB"]
        H["EXPECTED_VERSION = 'c8562f0ee0ebc38ba217c7955956d1cb'"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `darter/constants.py:7-11`, `darter/constants.py:102-112`

---

## Predefined Class IDs (`kClassId`)

Dart VM predefines a set of core Class IDs (CIDs) representing built-in types (e.g., `Object`, `Class`, `Smi`, `String`). `darter` loads these identifiers dynamically from `darter/data/class_ids.json` [darter/constants.py:16-17]().

- `kClassId`: A list of class names loaded from JSON where index corresponds to the CID [darter/constants.py:16-17]().
- `kkClassId`: A reverse lookup dictionary mapping class name strings back to their numeric CIDs (`{name: cid}`) [darter/constants.py:18]().
- `kNumPredefinedCids`: Total count of predefined Cids (`len(kClassId)`) [darter/constants.py:21]().

### TypedData Helpers

Specialized CIDs and boundary checks are established for `TypedData` arrays and views:
- `kTypedDataInt8ArrayCid`: Lookup for `TypedDataInt8Array` [darter/constants.py:22]().
- `kByteDataViewCid`: Lookup for `ByteDataView` [darter/constants.py:23]().
- `isTypedData(x)` / `isTypedDataView(x)` / `isExternalTypedData(x)`: Lambda functions validating whether a CID falls into internal, view, or external typed data categories based on remainder offsets [darter/constants.py:35-40]().

```mermaid
graph TD
    subgraph "Natural Language Space: Type Categorization"
        I["JSON Class Name List"]
        J["Internal Typed Data Arrays"]
        K["Typed Data Views"]
    end

    subgraph "Code Entity Space: CIDs & Lambdas"
        L["darter/data/class_ids.json"]
        M["kClassId & kkClassId"]
        N["isTypedData(x)"]
        O["isTypedDataView(x)"]
    end

    I --> L
    L --> M
    J --> N
    K --> O
```
Sources: `darter/constants.py:16-40`, `darter/data/class_ids.json:1-1`

---

## Snapshot Kinds and PC Descriptors

Snapshot types and program counter descriptor bitflags are enumerated to classify heap structures and JIT metadata.

- `kKind`: Lists recognized snapshot variants (`kFull`, `kFullJIT`, `kFullAOT`, `kMessage`, `kNone`, `kInvalid`) along with descriptions [darter/constants.py:41-48]().
- `kkKind`: Reverse dictionary mapping snapshot kind identifiers to indices [darter/constants.py:49]().
- `kPcDescriptorKindBits`: Maps JIT program counter descriptor types (`deopt`, `icCall`, `unoptStaticCall`, `runtimeCall`, `osrEntry`, `rewind`, `other`) to their semantic meanings [darter/constants.py:51-59]().
- `kEntryType`: Object entry types (`kTaggedObject`, `kImmediate`, `kNativeFunction`, `kNativeFunctionWrapper`, `kNativeEntryData`) [darter/constants.py:31]().

Sources: `darter/constants.py:31-60`

---

## Architecture Entry Offsets

`kEntryOffsets` provides architecture-specific tuples representing monomorphic and polymorphic entry offsets for JIT and AOT compilation modes [darter/constants.py:77-98]().

| Architecture | JIT (Monomorphic, Polymorphic) | AOT (Monomorphic, Polymorphic) |
| :--- | :--- | :--- |
| `ia32` | `(6, 34)` [darter/constants.py:78-81]() | `(0, 0)` [darter/constants.py:78-81]() |
| `x64` | `(8, 40)` [darter/constants.py:82-85]() | `(8, 32)` [darter/constants.py:82-85]() |
| `arm` | `(0, 40)` [darter/constants.py:86-89]() | `(0, 20)` [darter/constants.py:86-89]() |
| `arm64` | `(8, 48)` [darter/constants.py:90-93]() | `(8, 28)` [darter/constants.py:90-93]() |
| `dbc` | `(0, 0)` [darter/constants.py:94-97]() | `(0, 0)` [darter/constants.py:94-97]() |

Sources: `darter/constants.py:77-98`

---

## Metadata Data Files

Several auxiliary metadata lists are loaded at runtime to support disassembly and heap object interpretation:
- `kStubCodeList`: Loaded from `darter/data/stub_code_list.json`, enumerating stub routine names (e.g., `GetCStackPointer`, `WriteBarrier`, `AllocateArray`) [darter/constants.py:62-63]().
- `kRuntimeOffsets`: Loaded from `darter/data/runtime_offsets.json`, defining field offsets within Dart VM runtime structures [darter/constants.py:65-66]().
- Caching thresholds: `kCachedDescriptorCount = 32` and `kCachedICDataArrayCount = 4` [darter/constants.py:69-71]().

Sources: `darter/constants.py:62-71`, `darter/data/stub_code_list.json:1-1`

---

# Page: Base Objects

# Base Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/data/base_objects.py](darter/data/base_objects.py)

</details>



## Purpose and Scope

The `darter/data/base_objects.py` module is responsible for initializing the pre-allocated Dart VM base objects, standard cids, stub codes, cached argument descriptors, and IC data arrays into a snapshot's reference table (`snapshot.refs`) before the main cluster reading phase begins. These base objects represent well-known runtime structures inherent to the Dart VM that do not need to be parsed dynamically from the heap clusters, but are instead referenced by index.

Sources: [darter/data/base_objects.py:1-48]()

---

## Base Entries Generation

The core of the base object layout is defined by the `make_base_entries` lambda function, which accepts an `includes_code` boolean parameter [darter/data/base_objects.py:9-38](). It returns a list of tuple definitions structured as `(original_code, type, value, additional_fields)`.

The generated entries include:
* **Null and Sentinels**: Core VM singleton constants such as `Object::null()`, `Object::sentinel().raw()`, and `Object::transition_sentinel().raw()` [darter/data/base_objects.py:10-12]().
* **Core Arrays and Types**: Empty arrays, zero arrays, dynamic types, void types, and type arguments [darter/data/base_objects.py:13-17]().
* **Booleans**: `Bool::True().raw()` and `Bool::False().raw()` [darter/data/base_objects.py:18-19]().
* **Context and Descriptor Scopes**: Extractor parameter types/names, empty context scopes, `PcDescriptors`, `LocalVarDescriptors`, and `ExceptionHandlers` [darter/data/base_objects.py:20-25]().
* **Bytecodes**: Implicit getters/setters, static getters, method extractors, closure invocations, and namespace dispatchers [darter/data/base_objects.py:26-33]().
* **Cached Descriptors & IC Data**: Arguments descriptor caches bounded by `kCachedDescriptorCount` and ICData array counts bounded by `kCachedICDataArrayCount` [darter/data/base_objects.py:34-35]().
* **Class Table CIDs**: Iterates over `class_cids` (ranging from `Class` to `Instance`, excluding `Error`, plus `Dynamic` and `Void`) to populate class table references with extra dictionary fields containing the class ID (`cid`) [darter/data/base_objects.py:5-7, 36]().
* **Stub Codes**: If `includes_code` is false, it incorporates entries from `kStubCodeList` [darter/data/base_objects.py:3-37]().

```mermaid
graph TD
    A["make_base_entries"] --> B["NullAndSentinels"]
    A --> C["CoreTypesAndBooleans"]
    A --> D["BytecodesAndContexts"]
    A --> E["CachedDescriptorsAndICData"]
    A --> F["ClassTableEntries"]
    A --> G["StubCodesOptional"]
    
    B --> H["Object::null()"]
    C --> I["Bool::True().raw()"]
    F --> J["class_table()->At(cid)"]
    G --> K["StubCode::EntryAt(i).raw()"]
```
Sources: [darter/data/base_objects.py:1-38]()

---

## Initialization and Reference Table Population

The `init_base_objects` function acts as the public entry point for setting up these pre-allocated entities on a snapshot object [darter/data/base_objects.py:40-48](). 

It performs the following operations:
1. Instantiates a temporary cluster descriptor dictionary with handler and cid set to `'BaseObject'` [darter/data/base_objects.py:41]().
2. Invokes `make_base_entries(includes_code)` to retrieve the raw specification tuples [darter/data/base_objects.py:42]().
3. Defines a local helper `get_data` to map tuples into dictionaries containing `type`, `value`, and any unpacked additional metadata [darter/data/base_objects.py:43]().
4. Populates `snapshot.refs` using 1-based indexing (since reference `0` is illegal in the Dart snapshot heap model), mapping index `i+1` to a newly constructed `Ref` object [darter/data/base_objects.py:44-46]().
5. Updates `snapshot.refs['next']` to point to the next available reference index following the base objects (`len(entries) + 1`) [darter/data/base_objects.py:47]().
6. Resets `snapshot.base_clusters` to an empty list [darter/data/base_objects.py:48]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["init_base_objects"] --> B["make_base_entries"]
        B --> C["get_data"]
        C --> D["Ref Constructor"]
        D --> E["snapshot.refs"]
        E --> F["snapshot.refs['next']"]
        E --> G["snapshot.base_clusters"]
    end
```
Sources: [darter/data/base_objects.py:40-48]()

---

# Page: Runtime Offsets and Type Data

# Runtime Offsets and Type Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/data/runtime_offsets.json](darter/data/runtime_offsets.json)
- [darter/data/runtime_offsets_parse.py](darter/data/runtime_offsets_parse.py)
- [darter/data/type_data.py](darter/data/type_data.py)
- [darter/data/type_data_parsing.ipynb](darter/data/type_data_parsing.ipynb)

</details>



## Purpose and Scope
This page details the metadata layer of `darter`, which bridges the gap between raw Dart VM binary layouts and Python object abstractions. It covers the `runtime_offsets_parse.py` pipeline that extracts C++ word sizes and field offsets into `runtime_offsets.json`, the object heap schema definitions in `type_data.py`, and the parsing utilities found in `type_data_parsing.ipynb`.

---

## 1. Runtime Offsets Parsing Pipeline (`runtime_offsets_parse.py`)

The script `darter/data/runtime_offsets_parse.py` processes Dart VM source code headers (`runtime/vm/compiler/runtime_offsets_extracted.h`) to extract target architecture-specific compile-time constants and field offsets `[darter/data/runtime_offsets_parse.py:1-3]`. 

It reads from standard input, matches preprocessor condition blocks using a mapping dictionary for target architectures (`arm`, `x64`, `ia32`, `arm64`, `dbc-64`, and `dbc-32`), and uses regular expressions to capture `static constexpr dart::compiler::target::word` definitions `[darter/data/runtime_offsets_parse.py:10-40]`. Both scalar integer values and array declarations are parsed into an ordered dictionary structure and serialized as JSON to standard output `[darter/data/runtime_offsets_parse.py:33-46]`.

```mermaid
graph TD
    A["runtime_offsets_extracted.h"] -->|stdin| B["darter/data/runtime_offsets_parse.py"]
    B -->|mappings| C["Regex Parser"]
    C -->|OrderedDict| D["darter/data/runtime_offsets.json"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram: Runtime Offsets Parsing Data Flow*

Sources: `[darter/data/runtime_offsets_parse.py:1-46]()`

---

## 2. Runtime Offsets Data Layout (`runtime_offsets.json`)

The generated file `darter/data/runtime_offsets.json` provides architectural layout constants required when parsing VM heaps and threads `[darter/data/runtime_offsets.json:1-148]`. For each supported architecture (e.g., `arm`, `x64`), it supplies offsets such as:
* Object header and pool indices: `ObjectPool_elements_start_offset`, `ObjectPool_element_size` `[darter/data/runtime_offsets.json:3-4]`
* Array and container bounds: `Array_length_offset`, `Array_data_offset`, `Array_tags_offset` `[darter/data/runtime_offsets.json:31-33]`
* Thread-local storage structures: `Thread_global_object_pool_offset`, `Thread_active_exception_offset` `[darter/data/runtime_offsets.json:118-147]`
* Subtype testing and method invocation parameters `[darter/data/runtime_offsets.json:15-22]`

Sources: `[darter/data/runtime_offsets.json:1-148]()`

---

## 3. Type Data and Object Layout Definitions (`type_data.py`)

The module `darter/data/type_data.py` defines `make_type_data(is_precompiled, is_product)` which returns comprehensive dictionary definitions of VM objects, their fields, reference relationships, and descriptive metadata `[darter/data/type_data.py:1-5]`. 

It maps structural layouts for core VM components such as:
* `ObjectStore`: Specifies foundational classes, types, libraries, preallocated exceptions, and stubs (e.g., `object_class`, `int_type`, `global_object_pool`, `ffi_pointer_class`) `[darter/data/type_data.py:7-121]`
* Manual type definitions for complex entities like `Function` (mapping `name`, `owner`, `result_type`, `parameter_types`, etc.) and `Field` `[darter/data/type_data.py:124-134]`

```mermaid
graph TD
    A["darter/data/type_data.py"] -->|make_type_data| B["ObjectStore Fields"]
    A -->|make_type_data| C["Function Fields"]
    A -->|make_type_data| D["Field & Class Fields"]
    B --> E["darter Snapshot Graph"]
    C --> E
    D --> E

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram: Type Metadata Schema Architecture*

Sources: `[darter/data/type_data.py:1-134]()`

---

## 4. Type Data Parsing Notebook (`type_data_parsing.ipynb`)

The exploratory notebook `darter/data/type_data_parsing.ipynb` serves as a prototype tool for extracting raw C++ header layout data (`raw_header.h`) automatically `[darter/data/type_data_parsing.ipynb:1-17]`. It executes programmatic regex sweeps across C++ class declarations to identify visitor methods, reference fields, and pointer offsets, printing diagnostic logs for object types like `RawClass`, `RawFunction`, `RawLibrary`, `RawCode`, and `RawInstance` `[darter/data/type_data_parsing.ipynb:27-220]`.

Sources: `[darter/data/type_data_parsing.ipynb:1-224]()`

---

# Page: Disassembly and Code Analysis (darter.asm)

# Disassembly and Code Analysis (darter.asm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/asm/base.py](darter/asm/base.py)

</details>



The `darter.asm` module provides utilities for disassembling native compiled instructions inside Dart AOT snapshots (specifically targeting `Code` objects) and analyzing native references (`nref`). By utilizing the Capstone disassembly engine alongside architecture-specific backends, `darter` extracts instruction streams, identifies function calls, and traces object loads from global object pools.

For detailed information on the specific APIs and backend implementations, refer to the child pages:
- [Common ASM API](#4.1)
- [Architecture Backends](#4.2)

---

## Overview of Disassembly and Native References

The disassembly subsystem bridges raw binary instruction streams found in Dart AOT compiled binaries (such as `libapp.so`) with the high-level VM heap graph. It resolves architectural differences, iterates over instructions using Capstone, and extracts pattern-matched references back to global object pools or code targets [darter/asm/base.py:43-80]().

The analysis pipeline processes `Code` objects, disassembles their instruction blocks, and populates bidirectional links (`nrefs` on code objects and `nsrc` on target heap objects) [darter/asm/base.py:82-137]().

```mermaid
graph TD
    Snapshot["Snapshot Object"] -->|getrefs('Code')| CodeObj["Code Objects"]
    CodeObj -->|darter/asm/base.py:disasm_code| CapstoneEngine["Capstone Engine (make_engine)"]
    CapstoneEngine -->|Instruction Ops| PatternMatching["Pattern Matching (match_nref)"]
    PatternMatching -->|analyze_native_references| RawResults["Raw Native References"]
    RawResults -->|populate_native_references| BidirectionalLinks["Bidirectional Links (nrefs / nsrc)"]

    subcode1["darter/asm/base.py"]
    subcode2["darter/asm/_arm.py / _arm64.py"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [darter/asm/base.py:43-137]() [darter/asm/base.py:6-9]() *

---

## 4.1 Common ASM API

The common ASM API layer (`darter/asm/base.py`) defines architecture-agnostic entry points for engine creation, instruction disassembly, and native reference population. It dispatches architecture queries to the appropriate backend module based on the target snapshot's settings [darter/asm/base.py:11-21]().

For a complete breakdown of `make_engine`, `disasm_code`, `analyze_native_references`, and `populate_native_references`, see [Common ASM API](#4.1).

```mermaid
graph TD
    BaseAPI["darter/asm/base.py"] --> FindArch["_find_arch_module()"]
    BaseAPI --> MakeEngine["make_engine()"]
    BaseAPI --> DisasmCode["disasm_code()"]
    BaseAPI --> AnalyzeNRef["analyze_native_references()"]
    BaseAPI --> PopulateNRef["populate_native_references()"]

    FindArch --> ArchMods["_arm, _arm64, _ia32, _x64"]
    AnalyzeNRef --> MatchNRef["match_nref()"]
```
*Sources: [darter/asm/base.py:1-137]() *

---

## 4.2 Architecture Backends

Architecture-specific modules under `darter/asm/` handle the low-level details of CPU instruction decoding and pattern matching. Each backend implements support checks, Capstone engine initialization parameters (such as thumb mode configuration), and instruction pattern matching rules (`match_nref`) to detect registry loads and function calls [darter/asm/base.py:61-79]().

For detailed information on individual architecture implementations (`_arm`, `_arm64`, `_ia32`, and `_x64`), see [Architecture Backends](#4.2).

```mermaid
graph TD
    ArchDispatcher["darter/asm/base.py:_find_arch_module"] --> ARM["darter/asm/_arm.py"]
    ArchDispatcher --> ARM64["darter/asm/_arm64.py"]
    ArchDispatcher --> IA32["darter/asm/_ia32.py"]
    ArchDispatcher --> X64["darter/asm/_x64.py"]

    ARM --> SupportsARM["supports() & make_engine() & match_nref()"]
    ARM64 --> SupportsARM64["supports() & make_engine() & match_nref()"]
    IA32 --> SupportsIA32["supports() & make_engine()"]
    X64 --> SupportsX64["supports() & make_engine()"]
```
*Sources: [darter/asm/base.py:9-27]() [darter/asm/base.py:61-72]()*

---

# Page: Common ASM API

# Common ASM API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/asm/base.py](darter/asm/base.py)

</details>



The `darter/asm/base.py` module provides the unified assembly and native reference analysis layer for `darter`. It abstracts architecture-specific Capstone disassembly backends and implements pattern matching logic to extract cross-references between compiled Dart native code (`Code` objects) and the Dart heap (such as global object pool entries and direct function calls).

---

## Architecture Resolution and Engine Initialization

Before instructions can be inspected or disassembled, `darter` must determine the target processor architecture of the snapshot and initialize the appropriate Capstone disassembly engine. 

The function `_find_arch_module(snapshot)` inspects the `snapshot.arch` string and checks supported backend modules (`_arm`, `_arm64`, `_ia32`, `_x64`) [darter/asm/base.py:11-20](). Once a matching module is identified, `make_engine(snapshot)` instantiates and returns the architecture-specific Capstone handle [darter/asm/base.py:22-27]().

```mermaid
graph TD
    A["make_engine(snapshot)"] --> B["_find_arch_module(snapshot)"]
    B --> C["_arm.supports()"]
    B --> D["_arm64.supports()"]
    B --> E["_ia32.supports()"]
    B --> F["_x64.supports()"]
    B -->|Match Found| G["ARCH_MODULE.make_engine(snapshot)"]
    G --> H["Capstone Engine Instance (md)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [darter/asm/base.py:11-28]()

---

## Code Disassembly

The `disasm_code(md, code, lite=False, detail=False)` function serves as a wrapper around Capstone's disassembly functions, specialized for Dart VM `Code` objects [darter/asm/base.py:29-41](). 

It extracts the raw binary instruction stream and load address from the `Code` object's internal dictionary (`code.x['instructions']`) [darter/asm/base.py:34-35](). It supports lightweight iteration via `md.disasm_lite` (essential for architectures like ARM Thumb mode) or full instruction objects via `md.disasm` [darter/asm/base.py:37](). It performs a structural bounds check, raising an exception if any bytes in the buffer fail to disassemble into valid instructions [darter/asm/base.py:39-40]().

Sources: [darter/asm/base.py:29-41]()

---

## Native Reference Analysis Pipeline

Native reference analysis bridges raw machine code execution and heap objects by scanning instruction sequences for loads from the global object pool and direct branch/call targets. 

### Low-Level Analysis: `analyze_native_references`

The `analyze_native_references(snapshot)` function iterates over all `Code` objects present in the snapshot heap [darter/asm/base.py:66]() and performs the following sequence:
1. Disassembles the code instructions using `disasm_code(md, code, lite=True)` [darter/asm/base.py:68]().
2. Invokes architecture-specific pattern matching (`arch.match_nref(ops, i)`) over sequential instructions [darter/asm/base.py:72]().
3. Collects matched references categorized as `"load"` (loading a global object pool entry into a register, with an optional immediate call flag) or `"call"` (direct target address) [darter/asm/base.py:56-60, 74-75]().

Sources: [darter/asm/base.py:43-80]()

### High-Level Population: `populate_native_references`

The `populate_native_references(snapshot)` function wraps `analyze_native_references`, resolving raw numerical offsets and pool indices into actual heap object references (`Ref` instances) and establishing bidirectional links [darter/asm/base.py:82-137]().

```mermaid
graph TD
    A["populate_native_references(snapshot)"] --> B["analyze_native_references(snapshot)"]
    B --> C["Iterate Code Objects & Match nrefs"]
    C --> D["Resolve 'load' via GlobalObjectPool"]
    C --> E["Resolve 'call' via snapshot.search_address()"]
    D --> F["Attach Target Ref to code.x['nrefs']"]
    E --> F
    F --> G["Attach Back-reference Code to target.nsrc"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```

For every resolved native reference:
* **Forward Reference (`nrefs`)**: Appended to `code.x['nrefs']` as `(target, address, kind, *rest)`, where `target` is the referenced heap object [darter/asm/base.py:88-90, 136]().
* **Backward Reference (`nsrc`)**: Appended to `target.nsrc` as `(code, address, kind, *rest)`, enabling reverse queries to discover all functions referencing a given heap object [darter/asm/base.py:92-95, 137]().

Sources: [darter/asm/base.py:82-137]()

---

# Page: Architecture Backends

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/asm/_arm.py](darter/asm/_arm.py)
- [darter/asm/_arm64.py](darter/asm/_arm64.py)
- [darter/asm/_ia32.py](darter/asm/_ia32.py)
- [darter/asm/_x64.py](darter/asm/_x64.py)

</details>



This page details the architecture-specific backend modules under `darter/asm/` (`_arm`, `_arm64`, `_ia32`, and `_x64`). These modules interface with Capstone to provide disassembly engines, target architecture checking, and native reference (`nref`) pattern matching to resolve object pool loads and native calls within Dart AOT compiled code.

---

## 1. Overview of Architecture Backends

Each architecture backend implements a standardized interface used by the disassembly and analysis pipelines in `darter.asm`. Specifically, they provide:
- `supports(snapshot, arch)`: Determines if the backend supports a given architecture string or snapshot configuration.
- `make_engine(snapshot)`: Instantiates and returns a configured Capstone disassembly engine (`cs.Cs`) for the target architecture.
- `match_nref(ops, i)`: Scans instruction streams for native object references (such as loads from the object pool register) and function calls (`bl`/`blr`).

The following table summarizes the four backend implementations provided in the codebase:

| Module | Architecture | Capstone Arch / Mode | Status / Features |
| :--- | :--- | :--- | :--- |
| `darter/asm/_arm.py` | `arm` | `cs.CS_ARCH_ARM`, `cs.CS_MODE_ARM` [darter/asm/_arm.py:5-6]() | Full support: `r5` object pool tracking, `match_loadobj`, `bl` calls. |
| `darter/asm/_arm64.py` | `arm64` | `cs.CS_ARCH_ARM64`, `cs.CS_MODE_ARM` [darter/asm/_arm64.py:5-6]() | Full support: `x27` object pool tracking, complex immediate/movk/movz patterns, `blr` calls. |
| `darter/asm/_ia32.py` | `ia32` | `cs.CS_ARCH_X86`, `cs.CS_MODE_32` [darter/asm/_ia32.py:4-5]() | Stubbed (`TODO`). |
| `darter/asm/_x64.py` | `x64` | `cs.CS_ARCH_X86`, `cs.CS_MODE_64` [darter/asm/_x64.py:4-5]() | Stubbed (`TODO`). |

Sources: [darter/asm/_arm.py](), [darter/asm/_arm64.py](), [darter/asm/_ia32.py](), [darter/asm/_x64.py]()

---

## 2. ARM Backend Implementation (`_arm`)

The ARM backend (`darter/asm/_arm.py`) handles 32-bit ARM Dart snapshots. It tracks the object pool pointer register `r5` and decodes instruction sequences that load objects or constants from the object pool [darter/asm/_arm.py:11-42]().

### Key Functions
- `supports(snapshot, arch)`: Returns `True` if `arch == 'arm'` [darter/asm/_arm.py:5]().
- `make_engine(snapshot)`: Initializes `cs.Cs(cs.CS_ARCH_ARM, cs.CS_MODE_ARM)` [darter/asm/_arm.py:6]().
- `match_nref(ops, i)`: Inspects instruction `ops[i]`. If `r5` is involved, delegates to `match_loadobj` to calculate object pool offsets; if the instruction is a branch-with-link (`bl`), extracts the target address [darter/asm/_arm.py:11-23]().
- `match_loadobj(ops, i)`: Parses sequences of `add` and `ldr` instructions relative to base register `r5` to resolve the final offset into the object pool [darter/asm/_arm.py:24-42]().

```mermaid
graph TD
    A["match_nref(ops, i)"] --> B{"Register r5 in ops[i]?"}
    B -- Yes --> C["match_loadobj(ops, i)"]
    C --> D["Calculate offset: div, mod = divmod(offset + 1, 4)"]
    D --> E["Return i, 'load', div - 2, reg"]
    B -- No --> F{"ops[i][2] == 'bl'?"}
    F -- Yes --> G["Return i + 1, 'call', target_addr"]
    F -- No --> H["Return None"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: ARM `match_nref` data flow.*

Sources: [darter/asm/_arm.py:1-42]()

---

## 3. ARM64 Backend Implementation (`_arm64`)

The ARM64 backend (`darter/asm/_arm64.py`) handles 64-bit ARM Dart snapshots. It tracks the object pool register `x27` and handles wider immediate loads using `movz`, `movk`, and `orr` alongside standard `add` and `ldr`/`ldp` chains [darter/asm/_arm64.py:11-60]().

### Key Functions
- `supports(snapshot, arch)`: Returns `True` if `arch == 'arm64'` [darter/asm/_arm64.py:5]().
- `make_engine(snapshot)`: Initializes `cs.Cs(cs.CS_ARCH_ARM64, cs.CS_MODE_ARM)` [darter/asm/_arm64.py:6]().
- `match_nref(ops, i)`: Checks for references to register `x27` or `bl` instructions. For `x27` loads, it invokes `match_loadobj` to retrieve the object pool index and target register, verifying 8-byte alignment (`divmod(offset, 8)`) [darter/asm/_arm64.py:11-23]().
- `match_loadobj(ops, i)`: Implements comprehensive instruction pattern matching for ARM64 constant generation (`movz`/`movk`/`orr` combined with `add` and `ldr`/`ldp`) to recover object pool references and indirect register calls via `blr x30` [darter/asm/_arm64.py:24-60]().

```mermaid
graph TD
    A["match_nref(ops, i)"] --> B{"Register x27 in ops[i]?"}
    B -- Yes --> C["match_loadobj(ops, i)"]
    C --> D["Verify 8-byte alignment: div, mod = divmod(offset, 8)"]
    D --> E["Return i, 'load', div - 2, reg"]
    B -- No --> F{"ops[i][2] == 'bl'?"}
    F -- Yes --> G["Return i + 1, 'call', target_addr"]
    F -- No --> H["Return None"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: ARM64 `match_nref` data flow.*

Sources: [darter/asm/_arm64.py:1-60]()

---

## 4. x86 and x64 Stubs (`_ia32`, `_x64`)

The `_ia32` and `_x64` modules serve as placeholder backends for Intel architectures:
- `darter/asm/_ia32.py`: Sets up `cs.CS_ARCH_X86` with `cs.CS_MODE_32` [darter/asm/_ia32.py:4-5]().
- `darter/asm/_x64.py`: Sets up `cs.CS_ARCH_X86` with `cs.CS_MODE_64` [darter/asm/_x64.py:4-5]().

Both modules currently stub out pattern matching (`# TODO`), providing foundational `supports` and `make_engine` hooks for future expansion [darter/asm/_ia32.py:4-7](), [darter/asm/_x64.py:4-7]().

Sources: [darter/asm/_ia32.py:1-7](), [darter/asm/_x64.py:1-7]()

---

# Page: Tooling, Notebooks and Version Tracking

# Tooling, Notebooks and Version Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/generate_metadata.py](utils/generate_metadata.py)

</details>



This page provides a high-level overview of the auxiliary utilities, interactive documentation, Jupyter notebooks, and version tracking mechanisms associated with the `darter` parser. These tools facilitate snapshot exploration, reverse-engineering workflow integration (such as radare2 metadata generation), and Dart/Flutter version compatibility tracking.

For technical deep dives into specific tooling subsets, refer to the child pages:
- [Notebooks](#5.1)
- [Utility Scripts](#5.2)
- [Snapshot Versions and Compatibility](#5.3)

---

## 5.1 Notebooks

The repository includes interactive Jupyter notebooks that serve as both executable documentation and hands-on environments for analyzing Dart VM snapshots. These notebooks guide users through loading ELF or AOT binaries, querying heap objects, and traversing the reference graph.

For details on interactive exploration workflows, see [Notebooks](#5.1).

Sources: `utils/generate_metadata.py:1-42`

---

## 5.2 Utility Scripts

`darter` provides external helper scripts located in the `utils/` directory to bridge parser outputs with external reverse-engineering tools like radare2, manage module imports, and handle assets. For instance, `utils/generate_metadata.py` loads an ELF snapshot via `parse_elf_snapshot`, resolves native assembly references using `populate_native_references`, and emits a radare2-compatible metadata script (`.meta.r2`) containing function bounds and instruction comments [utils/generate_metadata.py:1-41]().

```mermaid
---
title: "Metadata Generation Pipeline"
---
graph TD
    A["snapshot_file"] --> B["parse_elf_snapshot"]
    B --> C["s [Snapshot]"]
    C --> D["populate_native_references"]
    D --> E["produce_metadata"]
    E --> F["metadata_out [.meta.r2]"]
```
*Sources: `utils/generate_metadata.py:1-42`*

For details on script options and auxiliary asset helpers, see [Utility Scripts](#5.2).

Sources: `utils/generate_metadata.py:1-42`

---

## 5.3 Snapshot Versions and Compatibility

Because Dart VM internal structures, class IDs, and heap layouts change across Flutter and Dart SDK releases, `darter` maintains explicit version mappings and detection scripts. These components map specific binary signatures and build hashes to internal parsing configurations.

```mermaid
---
title: "Version Tracking and Compatibility Architecture"
---
graph TD
    A["ReleaseBinary"] --> B["list_versions.ipynb"]
    B --> C["SNAPSHOT_HASH"]
    C --> D["versions.md"]
    D --> E["darter.file.parse_elf_snapshot"]
```
*Sources: `utils/generate_metadata.py:1-42`*

For details on the version mapping specification and version derivation pipelines, see [Snapshot Versions and Compatibility](#5.3).

Sources: `utils/generate_metadata.py:1-42`

---

# Page: Notebooks

# Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-introduction.ipynb](1-introduction.ipynb)
- [2-playground.ipynb](2-playground.ipynb)

</details>



This page documents the interactive exploration workflows provided by `1-introduction.ipynb` and `2-playground.ipynb`. These Jupyter notebooks serve as both documentation and interactive workbenches for loading Dart VM snapshots (such as Flutter `libapp.so` binaries or AppJIT files), inspecting heap graphs, navigating reference trees, analyzing native references via Capstone disassembly, and exporting analysis metadata for reverse engineering tools like Radare2.

---

## 1. Introduction Workflow (`1-introduction.ipynb`)

The introduction notebook demonstrates how to initialize the parser against sample binary files and access object properties using Darter's reference numbering system.

### Loading Snapshots
Darter supports parsing both ELF-embedded AOT snapshots (typical for release Flutter applications) and standalone AppJIT snapshots. The notebook illustrates two entry points:
- `parse_elf_snapshot` from `darter.file` for ELF files containing concatenated VM and isolate snapshot blobs [1-introduction.ipynb:9-82]().
- `parse_appjit_snapshot` from `darter.file` for raw AppJIT snapshot files [1-introduction.ipynb:9-133]().

When processing an ELF binary like `samples/arm-app.so`, the parser extracts the dual blob structure (base VM snapshot and user isolate snapshot), displays version hashes, feature sets, cluster allocation metrics, and returns the fully populated isolate snapshot instance [1-introduction.ipynb:39-83]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ELF["parse_elf_snapshot('samples/arm-app.so')"] --> VM[("VM Snapshot Blob")]
    ELF --> ISO[("Isolate Snapshot Blob")]
    VM --> HDR1["Header & Feature Parsing"]
    ISO --> HDR2["Header & Feature Parsing"]
    HDR2 --> CLUSTERS["Cluster Allocation & Fill Phases"]
    CLUSTERS --> ROOT["Root Object Resolution"]
    ROOT --> D[("Snapshot Object")]
  
    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Snapshot Loading Pipeline (`parse_elf_snapshot`)*

### Accessing Objects and Fields
Once loaded, a snapshot object maintains a flat indexed collection of references (`s.refs`), where each object is assigned a unique reference integer starting from `1` (`0` is reserved as invalid) [1-introduction.ipynb:147-171](). 

Objects like `Class` instances can be queried directly (e.g., `s.refs[2436]`) [1-introduction.ipynb:161-171](). Inspecting these objects reveals their internal metadata dictionaries, exposing properties such as `name`, `functions`, `fields`, `script`, `library`, supertypes, and allocation stubs [1-introduction.ipynb:190-208]().

Sources: [1-introduction.ipynb:1-208]()

---

## 2. Playground and Advanced Analysis (`2-playground.ipynb`)

The playground notebook extends the introductory concepts into deep analysis, native code referencing, custom heap graph traversal, and Radare2 integration.

### Native Reference Analysis
To correlate Dart heap objects with compiled native instructions, the playground workflow invokes `populate_native_references` from `darter.asm.base` [2-playground.ipynb:70-74](). This routine processes assembly structures and links native machine code regions back to the corresponding Dart `Code` objects and embedded object pool entries.

### Graph Traversal and Back-References
The notebook implements custom helper functions like `show_rev_tree` to traverse back-references (`src` and `nsrc`) [2-playground.ipynb:99-115](). This allows engineers to track down what objects reference a given target, filtering out irrelevant globals such as the global object pool or symbol table to isolate specific code paths or data structures [2-playground.ipynb:95-115]().

### Radare2 Metadata Export
To assist with manual binary auditing, `2-playground.ipynb` provides a `produce_metadata` utility function [2-playground.ipynb:139-153](). This function iterates over all `Code` objects in the snapshot, extracts instruction bounds (`data_addr` and `data length`), generates distinct flags (`c_{ref}`), and encodes descriptive comments for native references (`nrefs`) using base64 formatting compatible with Radare2 scripts (`metadata.r2`) [2-playground.ipynb:143-156]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Snapshot["Snapshot Object s"] --> GetRefs["snapshot.getrefs('Code')"]
    GetRefs --> CodeObj["Code Object"]
    CodeObj --> Instr["code.x['instructions']"]
    CodeObj --> NRefs["code.x.get('nrefs', [])"]
    Instr --> FlagGen["Generate R2 Flag 'c_{ref}'"]
    NRefs --> CommentGen["Generate Base64 Comments 'CCu'"]
    FlagGen --> R2["metadata.r2 File Output"]
    CommentGen --> R2
  
    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Radare2 Metadata Export Pipeline (`produce_metadata`)*

Sources: [2-playground.ipynb:1-180]()

---

# Page: Utility Scripts

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/files/ca.crt](utils/files/ca.crt)
- [utils/generate_imports.py](utils/generate_imports.py)
- [utils/generate_metadata.py](utils/generate_metadata.py)
- [utils/timemachine_pub.js](utils/timemachine_pub.js)

</details>



## Purpose and Scope

The `utils/` directory houses auxiliary command-line tools and assets designed to aid in snapshot analysis, dependency management, and historical package resolution (`pub get` emulation). These scripts bridge raw Dart VM artifacts with external reverse engineering platforms (like `radare2`), automate Dart source composition, and facilitate time-travel debugging of package dependencies.

Sources: [utils/generate_metadata.py:1-41](), [utils/generate_imports.py:1-37](), [utils/timemachine_pub.js:1-128]()

---

## Radare2 Metadata Generator (`generate_metadata.py`)

The script `utils/generate_metadata.py` processes an ELF snapshot (e.g., a Flutter `libapp.so` binary) and produces a radare2 script file (`.meta.r2`). This metadata file defines function boundaries (`f`) for every Dart `Code` object found in the snapshot and attaches native reference comments (`CCu`) detailing constant loads and register targets.

### Implementation and Data Flow

1. **Snapshot Loading**: The script takes a target snapshot path via `sys.argv[1]` [utils/generate_metadata.py:13]() and invokes `parse_elf_snapshot(snapshot_file)` [utils/generate_metadata.py:17]() from `darter.file`.
2. **Native Reference Analysis**: It calls `populate_native_references(s)` [utils/generate_metadata.py:20]() from `darter.asm.base` to resolve relative offsets, instruction pools, and cross-references within native code blocks.
3. **Metadata Emission**: It iterates over all `Code` objects retrieved via `snapshot.getrefs('Code')` [utils/generate_metadata.py:29](). For each code block, it extracts instruction binary data and base addresses (`instr['data']`, `instr['data_addr']`), emitting radare2 `f` (function define) commands with base64-encoded comments [utils/generate_metadata.py:30-33]().
4. **Native Reference Comments**: For each native reference (`nrefs`) of kind `'load'`, it formats target descriptions and target registers into comment blocks (`CCu`) mapped to specific program counters (`pc`) [utils/generate_metadata.py:34-38]().

```mermaid
graph TD
    A["CLI Argument <snapshot.so>"] -->|sys.argv[1]| B["parse_elf_snapshot(snapshot_file)"]
    B --> C["Snapshot Object s"]
    C -->|populate_native_references(s)| D["Native Reference Resolver"]
    D --> E["snapshot.getrefs('Code')"]
    E --> F["produce_metadata(f, snapshot)"]
    F -->|Radare2 Commands| G["Output File <snapshot.so>.meta.r2"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [utils/generate_metadata.py:1-41]()

---

## Dart Import Generator (`generate_imports.py`)

The script `utils/generate_imports.py` parses the local `.packages` configuration file and automatically generates a synthetic Dart main file (`.dart`) that imports every available source file across all dependent packages. This is typically used for whole-program static analysis or type-checking across package boundaries.

### Implementation Details

* **Configuration & Blacklisting**: The script defines `BLACKLISTS` (such as `sky_engine` or specific problematic files like `('intl', 'intl_browser.dart')`) and `SKIP_DIRS` (such as `src`) to omit unstable or circular imports [utils/generate_imports.py:9-15]().
* **Package Parsing**: It reads `.packages`, strips comments, parses package names and target file URIs (supporting `file://` schemes), and skips its own library folder (`lib/`) [utils/generate_imports.py:17-24]().
* **Recursive Walk**: Using `os.walk()`, it traverses package target paths, discards directories matching `SKIP_DIRS`, filters out non-Dart files, checks against `BLACKLISTS`, and prints `import 'package:<package>/<file>';` statements followed by a boilerplate `void main() {}` block [utils/generate_imports.py:27-37]().

```mermaid
graph TD
    A[".packages file"] -->|Read lines| B["Regex Package Matcher"]
    B -->|Filter BLACKLISTS & SKIP_DIRS| C["os.walk(target)"]
    C -->|Find .dart files| D["Generate import statements"]
    D --> E["Emit 'void main() {}'"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [utils/generate_imports.py:1-37]()

---

## Time Machine Pub Proxy (`timemachine_pub.js` and Assets)

The script `utils/timemachine_pub.js` is a Node.js utility designed to simulate historical package resolution (`pub get` in the past). It acts as an HTTPS Man-in-the-Middle (MITM) proxy that intercepts requests to `pub.dev` and `pub.dartlang.org`, dynamically filtering package versions so that only packages published *before* a specified target date are returned [utils/timemachine_pub.js:3-15]().

### Certificate Assets

The proxy relies on local SSL certificates stored under `utils/files/` [utils/generate_imports.py] — specifically a self-signed key/cert pair (`timemachine.key`, `timemachine.crt`) used by the local HTTPS server, and a Certificate Authority certificate (`utils/files/ca.crt`) which must be registered in the system or OpenSSL trust store [utils/timemachine_pub.js:13-14,40-42](). The CA certificate asset is structured as a standard PEM-encoded X.509 certificate:

```
-----BEGIN CERTIFICATE-----
MIIDSzCCAjOgAwIBAgIIOxYV4AuQqsYwDQYJKoZIhvcNAQELBQAwIDEeMBwGA1UE
...
-----END CERTIFICATE-----
```

Sources: [utils/timemachine_pub.js:1-128](), [utils/files/ca.crt:1-20]()

### Proxy Architecture and Data Flow

1. **CLI Initialization**: Parses command-line arguments to extract the target `DATE` and the subsequent `COMMAND` (e.g., `flutter pub get`) [utils/generate_imports.py, utils/timemachine_pub.js:28-34]().
2. **HTTPS CONNECT Handling**: Spawns an HTTP proxy (`httpsProxy`) listening on an ephemeral port. When a `CONNECT` request targets `pub.dev` or `pub.dartlang.org` on port `443`, it responds with `200 Connection Established` and pipes the socket into a local HTTPS server (`fakeServer`) [utils/timemachine_pub.js:79-90]().
3. **Upstream Request Interception**: The `fakeServer` proxies incoming requests to the real `pub.dev` via `https.request` [utils/generate_imports.py, utils/timemachine_pub.js:40-51]().
4. **Version Filtering**: If the request path matches `/api/packages/` and returns status `200`, the body is parsed as JSON. The `versions` array is filtered to retain only versions where `v.published < DATE`, and the `latest` version pointer is adjusted accordingly before returning the modified payload to the client [utils/generate_imports.py, utils/timemachine_pub.js:67-73]().
5. **Command Spawning**: The proxy initializes the subprocess specified in `COMMAND` with the `https_proxy` environment variable pointing to the local proxy address [utils/generate_imports.py, utils/timemachine_pub.js:103-107]().

```mermaid
graph TD
    A["CLI: timemachine_pub.js <DATE> flutter pub get"] -->|Spawn Proxy| B["http.createServer (httpsProxy)"]
    B -->|CONNECT pub.dev:443| C["https.createServer (fakeServer)"]
    C -->|Upstream Request| D["https.request('pub.dev')"]
    D -->|Response JSON| E{Is /api/packages/ GET?}
    E -->|Yes| F["Filter versions: v.published < DATE"]
    E -->|No| G["Pass-through Response"]
    F --> H["Return Modified JSON to Client"]
    G --> H
    H --> I["Child Process (flutter pub get)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [utils/timemachine_pub.js:1-128]()

---

# Page: Snapshot Versions and Compatibility

# Snapshot Versions and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [info/versions.md](info/versions.md)
- [utils/list_versions.ipynb](utils/list_versions.ipynb)

</details>



## Purpose and Scope

This page documents how `darter` tracks snapshot format compatibility across different Flutter and Dart SDK releases, detailed in `info/versions.md` [info/versions.md:1-4](), and the automated data collection pipeline implemented in `utils/list_versions.ipynb` [utils/list_versions.ipynb:1-80](). Because Dart VM internal structures (such as clustered snapshots, class structures, and object serialization layouts) evolve between releases, understanding version hashes (`SNAPSHOT_HASH`) is essential for determining whether a given binary blob can be correctly parsed.

---

## 1. Snapshot Hash Generation Mechanics in Dart SDK

Snapshots are prepended with a binary header containing a version hash (`SNAPSHOT_HASH`) [info/versions.md:1-3](). This hash is derived directly from the Dart VM source code files that govern serialization and snapshot formatting [info/versions.md:14-27]().

According to Dart's `runtime/BUILD.gn` build configuration, the version header is generated using the `tools/make_version.py` script [info/versions.md:14-21](). The script performs the following operations:
1. Gathers a list of source and header files defined in the `VM_SNAPSHOT_FILES` variable (located under `runtime/vm`) [info/versions.md:23-26](). These files include clustered snapshotters, image serializers, and core VM definitions.
2. Reads and concatenates these files [info/versions.md:25-26](). Historically read in text mode, modern Dart SDKs read them in binary mode to match an exact `cat [files] | md5sum` byte stream [info/versions.md:37-39]().
3. Computes the MD5 checksum of the concatenated content, producing the `SNAPSHOT_HASH` stored in the snapshot header [info/versions.md:10-26]().

```mermaid
graph TD
    sub5[""VM_SNAPSHOT_FILES (runtime/vm)""] -->|Concatenation| script[""tools/make_version.py""]
    template["""{{SNAPSHOT_HASH}} Template""] --> script
    script -->|MD5 Checksum| hash[""SNAPSHOT_HASH Header""]
    hash -->|Verified by| darter[""darter Parser (info/versions.md)""]

    sub5 -.->|"clustered_snapshot.cc/h"| script
    sub5 -.->|"image_snapshot.cc/h"| script
```
*Sources: [info/versions.md:1-43]()*

---

## 2. The Version Tracking Pipeline (`utils/list_versions.ipynb`)

To map Flutter releases to their corresponding Dart SDK revisions and snapshot hashes, `darter` includes a Jupyter notebook pipeline in `utils/list_versions.ipynb` [utils/list_versions.ipynb:1-80](). 

### Pipeline Data Flow and Execution Steps

1. **Fetch Release Manifests**: The notebook retrieves the official Flutter release metadata JSON from Google Cloud Storage (`releases_linux.json`), extracting the list of all historical releases [utils/list_versions.ipynb:24-26]().
2. **Resolve Engine Versions**: For each Flutter commit, the pipeline checks `bin/internal/engine.version` (or `engine/README.md` for newer repository layouts) to determine the corresponding Flutter Engine commit [utils/list_versions.ipynb:47-55](). *(Note: Starting with Flutter 3.29.0, the engine code was integrated directly into the main Flutter repository, utilizing root-level `DEPS` files).*
3. **Extract Dart Revision**: The pipeline inspects the `DEPS` file of the engine repository (or Flutter repository) to parse the `dart_revision` entry, which points to the exact commit hash of the `dart-sdk` repository [utils/list_versions.ipynb:56-61]().
4. **Compute Snapshot Hash**: The notebook checks out the target `dart_revision` commit in a local clone of the Dart SDK (`dart_repo_path`), populates a temporary template with `{{SNAPSHOT_HASH}}`, and executes `tools/make_version.py` to extract the calculated version hash [utils/list_versions.ipynb:62-72]().

```mermaid
graph TD
    json[""releases_linux.json""] -->|Extract releases| notebook[""utils/list_versions.ipynb""]
    notebook -->|Query commit| flutter[""flutter_repo_path""]
    flutter -->|Read engine.version or DEPS| engine[""engine_repo_path""]
    engine -->|Parse dart_revision| deps[""DEPS file""]
    deps -->|Checkout commit| dart[""dart_repo_path""]
    dart -->|Execute python3 tools/make_version.py| output[""SNAPSHOT_HASH Result""]
```
*Sources: [utils/list_versions.ipynb:24-72]()*

---

## 3. Version Compatibility and Mapping Table (`info/versions.md`)

The `info/versions.md` file maintains a compatibility reference table [info/versions.md:71-90]() linking:
* **Release Date**: The date the Flutter version was published [info/versions.md:73]().
* **Channel**: Release stream (`stable`, `beta`, etc.) [info/versions.md:73]().
* **Version**: Flutter SDK version string [info/versions.md:73]().
* **Commit**: Flutter repository commit hash [info/versions.md:73]().
* **Engine Commit**: Corresponding flutter/engine revision [info/versions.md:73]().
* **Dart SDK Commit**: Underlying `dart-sdk` commit from `DEPS` [info/versions.md:73]().
* **Snapshot Version**: The derived `SNAPSHOT_HASH` [info/versions.md:73]().

Currently, `darter` validates and guarantees parsing functionality for snapshot version `c8562f0ee0ebc38ba217c7955956d1cb`, while providing tracking data for modern stable and pre-release builds extending into recent Flutter 3.x releases [info/versions.md:3-90]().

*Sources: [info/versions.md:1-90]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/clusters.py](darter/clusters.py)
- [darter/constants.py](darter/constants.py)
- [darter/core.py](darter/core.py)
- [darter/data/class_ids.json](darter/data/class_ids.json)
- [darter/other.py](darter/other.py)

</details>



## Purpose and Scope

This page provides precise technical definitions of core Dart VM snapshot concepts and `darter`-specific internal data structures. Each term includes code pointers, architectural roles, and implementation details corresponding to the parsing pipeline.

---

## Snapshot Kinds

Snapshots in the Dart VM are classified by their intended runtime environment and contents. These are defined in `darter/constants.py:41-48` using the `kKind` array:

* `kFull`: Full snapshot of core libraries or an application (`darter/constants.py:42-42`).
* `kFullJIT`: Full snapshot combined with Just-In-Time (JIT) compiled code (`darter/constants.py:43-43`).
* `kFullAOT`: Full snapshot combined with Ahead-Of-Time (AOT) compiled code (`darter/constants.py:44-44`).
* `kMessage`: A partial snapshot used exclusively for isolate messaging (`darter/constants.py:45-45`).
* `kNone`: Generated by `gen_snapshot` utilities (`darter/constants.py:46-46`).
* `kInvalid`: Unrecognized or corrupted snapshot kind (`darter/constants.py:47-47`).

```mermaid
graph TD
    A["SnapshotKind"] --> B["kFull"]
    A --> C["kFullJIT"]
    A --> D["kFullAOT"]
    A --> E["kMessage"]
    A --> F["kNone"]
    C --> G["IncludesInstructions"]
    D --> G
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `darter/constants.py:41-48`

---

## Heap Clusters and Handlers

A **Cluster** represents a homogenous group of heap objects serialized together in a snapshot blob. Clusters separate deserialization into two phases: allocation (`alloc`) and reference filling (`fill`).

* **`Handler`**: The base class for all cluster deserialization handlers (`darter/clusters.py:37-40`).
* **`SimpleHandler`**: Allocates a sequence of simple objects without inline payload sizes (`darter/clusters.py:43-45`).
* **`RODataHandler`**: Handles read-only data sections, parsing objects directly from the `rodata` stream (`darter/clusters.py:50-63`).

```mermaid
graph TD
    H["Handler"] --> SH["SimpleHandler"]
    H --> LH["LengthHandler"]
    H --> RH["RODataHandler"]
    H --> TD["TypedData"]
    H --> CL["Class"]
    H --> IN["Instance"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `darter/clusters.py:37-64`

---

## Class IDs (CIDs) and Object Representation

A **Class ID (CID)** is a numeric identifier assigned to every Dart class type. Predefined CIDs are loaded from static definitions and mapped bidirectionally via `kClassId` and `kkClassId` (`darter/constants.py:16-18`).

* **`VMObject`**: The primary wrapper for a deserialized Dart heap object, tracking its reference ID, cluster assignment, and underlying properties (`darter/core.py:42-48`).
* **`is_cid`**: Helper method on `VMObject` to check against specific class names (`darter/core.py:53-54`).
* **`kNumPredefinedCids`**: The total count of built-in VM classes (`darter/constants.py:21-21`).

| Term / Class | Role | Code Pointer |
| :--- | :--- | :--- |
| `kClassId` | Array of predefined class names loaded from JSON | `darter/constants.py:16-17` |
| `VMObject` | Deserialized heap object representation | `darter/core.py:42-48` |
| `format_cid` | Converts numeric CIDs to readable strings | `darter/core.py:31-32` |

Sources: `darter/constants.py:16-21`, `darter/core.py:31-54`

---

## Read-Only Data (`rodata`) and Object Pools (`ObjectPool`)

* **`rodata`**: The read-only data segment extracted from ELF binaries or AppJIT blobs, parsed via `RODataHandler` (`darter/clusters.py:50-63`).
* **`ObjectPool`**: A pool of constants, function references, and embedded objects accessed by compiled machine code. Handled in cluster allocations to resolve runtime constants.

Sources: `darter/clusters.py:50-63`, `darter/core.py:1-12`

---

## Inline Caches (`ICData`) and Native References (`nref`)

* **`ICData` (Inline Cache Data):** Stores polymorphic and monomorphic call site feedback gathered by the Dart VM to optimize method dispatches.
* **`nref` (Native Reference):** References to native symbols, functions, or external pointers analyzed during Capstone-based disassembly (`darter.asm`).

```mermaid
graph TD
    CP["SnapshotCore"] --> CL["make_cluster_handlers"]
    CL --> RH["RODataHandler"]
    CL --> IC["ICDataHandler"]
    RH --> RO["rodata Stream"]
    IC --> VO["VMObject"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `darter/clusters.py:10-64`, `darter/core.py:42-159`