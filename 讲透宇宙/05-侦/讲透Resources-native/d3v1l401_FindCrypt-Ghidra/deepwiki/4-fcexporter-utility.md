<!-- source: DeepWiki mcp.deepwiki.com · repo d3v1l401/FindCrypt-Ghidra · page 4 FCExporter Utility · fetched 2026-11-16 -->

# FCExporter Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Utils/FCExporter/FCExporter/Main.cpp](Utils/FCExporter/FCExporter/Main.cpp)
- [Utils/FCExporter/README.txt](Utils/FCExporter/README.txt)

</details>



## Purpose and Scope

The `FCExporter` utility is a standalone C++ tool responsible for generating the binary signature database (`database.d3v`) utilized by the FindCrypt Ghidra script. By compiling raw cryptographic constant arrays (such as S-boxes, magic numbers, and IVs) directly into the binary database format, `FCExporter` eliminates manual database curation and ensures synchronization between known cryptographic constants and the Ghidra scanning engine.

This parent page provides a high-level summary of the tool's architecture, data pipeline, and build configuration. For in-depth technical breakdowns, refer to the child pages:
- [DbManager Serialization Pipeline](#4.1)
- [Constants and Compression Modules](#4.2)
- [Building FCExporter](#4.3)

Sources: [Utils/FCExporter/FCExporter/Main.cpp:1-163](), [Utils/FCExporter/README.txt:1-30]()

---

## High-Level Architecture

The utility initializes a database file stream, writes the file magic header (`0xD3010401`), iterates through both sparse and non-sparse constant arrays defined in header files, compresses large payloads using zlib (via Crypto++), and serializes the entries with proper endianness handling.

```mermaid
graph TD
    Start["Main.cpp:main()"] --> Init["Main.cpp:DbManager()"]
    Init --> WriteMagic["Write MAGIC 0xD3010401"]
    WriteMagic --> LoopSparse["Loop sparse_consts"]
    LoopSparse --> AddS["DbManager::AddEntry()"]
    AddS --> CheckComp{Size > 20?}
    CheckComp -- Yes --> Compress["compression.h:Compression::Compress()"]
    CheckComp -- No --> WriteRaw["Write Raw Buffer"]
    Compress --> WriteComp["Write Compressed Buffer"]
    LoopSparse --> LoopNonSparse["Loop non_sparse_consts"]
    LoopNonSparse --> AddNS["DbManager::AddEntry()"]
    AddNS --> WriteFile["database.d3v"]
```
Sources: [Utils/FCExporter/FCExporter/Main.cpp:10-163]()

---

## Sub-Topics and Child Pages

### DbManager Serialization Pipeline

The core serialization engine is managed by the `DbManager` class located in `Main.cpp`. It handles file stream opening, item counting, endianness swapping (`Swap`), and dynamic backpatching of the header item count upon destruction. 

For complete details on the serialization lifecycle, `AddEntry` data layout, header backpatching, and endian conversion helpers, see [DbManager Serialization Pipeline](#4.1).

Sources: [Utils/FCExporter/FCExporter/Main.cpp:12-122]()

### Constants and Compression Modules

The utility aggregates constants from `consts.h`, separating them into sparse and non-sparse categories. Buffers exceeding a specific size threshold (20 bytes) are compressed using a zlib wrapper (`compression.cpp`) backed by the Crypto++ library.

For details on sparse versus non-sparse array structures, size thresholds, and the Crypto++ license origin, see [Constants and Compression Modules](#4.2).

Sources: [Utils/FCExporter/FCExporter/Main.cpp:133-154](), [Utils/FCExporter/README.txt:1-3]()

### Building FCExporter

`FCExporter` is designed to be built using Microsoft Visual Studio. It relies on specific solution/project structures, configuration filters, and external library dependencies (Crypto++).

For instructions on project configurations, platform targets, and source file filtering, see [Building FCExporter](#4.3).

Sources: [Utils/FCExporter/README.txt:1-4]()

---

