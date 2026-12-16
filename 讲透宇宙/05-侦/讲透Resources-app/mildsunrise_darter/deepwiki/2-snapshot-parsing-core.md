<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · page 2 Snapshot Parsing Core · fetched 2026-11-16 -->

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

