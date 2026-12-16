<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · page 1 Overview · fetched 2026-11-16 -->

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

