<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Embedded Decompiler Engine · fetched 2026-11-16 -->

# Embedded Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/engine/ghidra_decompiler.cpp](cpp/src/engine/ghidra_decompiler.cpp)
- [cpp/src/engine/ghidra_decompiler.h](cpp/src/engine/ghidra_decompiler.h)
- [cpp/src/engine/ghidradb/ghidra_project.cpp](cpp/src/engine/ghidradb/ghidra_project.cpp)
- [cpp/src/engine/ghidradb/ghidra_project.h](cpp/src/engine/ghidradb/ghidra_project.h)

</details>



## Purpose and Scope
The embedded decompiler engine located in `cpp/src/engine` provides an offline, in-process C++ implementation of Ghidra's decompilation pipeline and project database reader. It allows clients to initialize Sleigh architectures, load binaries or packed Ghidra databases (`.ghidra` / `.gpr`), manage types and symbols, patch memory via Copy-on-Write (CoW) overlays, and decompile functions directly to C source code without requiring a running Java runtime or an external RPC server.

---

## 1. Engine Initialization and Thread Safety

Ghidra's underlying decompiler library (`libdecomp`) maintains process-wide global state across capability registries, attribute registries, Sleigh specification path lists, and language descriptions [cpp/src/engine/ghidra_decompiler.cpp:108-114](). Because multiple threads instantiating `Decompiler` instances concurrently can corrupt this global state or cause deadlocks, the engine serializes all setup and teardown steps using a static recursive mutex (`engine_setup_mutex`) [cpp/src/engine/ghidra_decompiler.cpp:117-121]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    ClientCall["Decompiler::Decompiler()"] --> MutexAcquire["engine_setup_mutex()"]
    MutexAcquire --> LibInit["startDecompilerLibrary()"]
    LibInit --> SpecLoad["Load Sleigh Specs (.sla/.pspec)"]
    SpecLoad --> MutexRelease["Release Mutex"]
    
    style ClientCall fill:#fff,stroke:#000,stroke-width:1px
    style MutexAcquire fill:#fff,stroke:#000,stroke-width:1px
    style LibInit fill:#fff,stroke:#000,stroke-width:1px
    style SpecLoad fill:#fff,stroke:#000,stroke-width:1px
    style MutexRelease fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [cpp/src/engine/ghidra_decompiler.cpp:108-121]()*

The public `Decompiler` class manages its internal state via a private implementation struct, `Decompiler::Impl`, which holds the underlying Ghidra `Architecture` pointer, project metadata, listing database, and type maps [cpp/src/engine/ghidra_decompiler.cpp:128-172]().

---

## 2. Load Image Overlays and Memory Architecture

To support binary patching, memory adjustments, and sparse virtual address mapping without modifying underlying raw images, the engine implements specialized `LoadImage` subclasses [cpp/src/engine/ghidra_decompiler.cpp:42-106]().

### OverlayLoadImage
`OverlayLoadImage` wraps an underlying `LoadImage` and provides a Copy-on-Write (CoW) memory patch layer [cpp/src/engine/ghidra_decompiler.cpp:42-75](). Reads fall through to the underlying image unless an override has been explicitly recorded via `writeByte()` or `writeBytes()` [cpp/src/engine/ghidra_decompiler.cpp:53-60, 65-70](). Upon destruction, it correctly frees the wrapped loader to prevent memory leaks [cpp/src/engine/ghidra_decompiler.cpp:47-51]().

### ProjectRunsLoadImage
`ProjectRunsLoadImage` handles memory segments residing outside the flattened scratch image (such as PE thread environment blocks or far-away mapped regions) [cpp/src/engine/ghidra_decompiler.cpp:83-106](). It checks specific memory runs (`ghidra_db::MemoryImage::Run`) before delegating to the underlying loader [cpp/src/engine/ghidra_decompiler.cpp:89-98]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    ReadReq["LoadImage::loadFill()"] --> CheckOverlay["OverlayLoadImage::loadFill()"]
    CheckOverlay --> PatchFound{"Byte Patched?"}
    PatchFound -- "Yes" --> ReturnPatch["Return Patched Byte"]
    PatchFound -- "No" --> CheckRuns["ProjectRunsLoadImage::loadFill()"]
    CheckRuns --> RunFound{"Matches Memory Run?"}
    RunFound -- "Yes" --> ReturnRun["Copy Run Bytes"]
    RunFound -- "No" --> Fallback["Underlying LoadImage::loadFill()"]
    
    style ReadReq fill:#fff,stroke:#000,stroke-width:1px
    style CheckOverlay fill:#fff,stroke:#000,stroke-width:1px
    style PatchFound fill:#fff,stroke:#000,stroke-width:1px
    style ReturnPatch fill:#fff,stroke:#000,stroke-width:1px
    style CheckRuns fill:#fff,stroke:#000,stroke-width:1px
    style RunFound fill:#fff,stroke:#000,stroke-width:1px
    style ReturnRun fill:#fff,stroke:#000,stroke-width:1px
    style Fallback fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [cpp/src/engine/ghidra_decompiler.cpp:42-106]()*

---

## 3. Ghidra Project Database Reader (`ghidradb`)

The `ghidra_db` namespace implements parsers for Ghidra project storage structures, extracting functions, symbols, signatures, namespaces, and data types directly from project databases [cpp/src/engine/ghidradb/ghidra_project.h:21-163]().

### Key Project Data Structures

| Struct Name | Code File | Role / Description |
| :--- | :--- | :--- |
| `FunctionEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:49-69` | Represents a stored function, including its name, address, symbol ID, call flags, body address ranges, and local variables. |
| `SignatureEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:93-110` | Represents a function signature (return type, calling convention, varargs, parameters, custom storage) resolved through thunk chains. |
| `LocalVariableEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:40-47` | Holds local variable names, type IDs, first-use offsets, and parsed storage varnodes. |
| `ExternalRefEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:116-120` | Maps import address table (IAT) slots to external functions and their signatures. |
| `DataEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:124-132` | Defines data items with explicit lengths, type IDs, and mutability settings. |
| `LabelEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:135-143` | Represents non-function symbol table labels with namespace links and source flags. |

*Sources: [cpp/src/engine/ghidradb/ghidra_project.h:21-163]()*

Variable storage strings are parsed via internal helper functions like `parseStorage()`, which converts serialized specifications (such as `Stack[-0x10]:4` or `ram:140008000:4`) into structured `VarnodeEntry` vectors [cpp/src/engine/ghidradb/ghidra_project.cpp:83-117]().

---

## 4. Program Listing, Types, and Decompilation Execution

### Program Listing and Declarations
The `ProgramListing` class (`cpp/src/engine/program_listing.h`) tracks addresses, comments, defined instructions, bookmarks, and data references. The decompiler supports parsing complex C-style declarations (`parseDeclarations()`) into Ghidra data types, handling structs, unions, enums, and typedefs while supporting atomic rollback on syntax errors (`kParse`) [cpp/src/engine/ghidra_decompiler.h:175-181]().

### Decompilation Pipeline
When `Decompiler::decompileAt(uint64_t address)` is invoked:
1. The engine looks up the target function boundaries and saved prototype states [cpp/src/engine/ghidra_decompiler.cpp:128-142]().
2. A `Funcdata` object is constructed and populated via Ghidra's analysis pipeline and `FunctionState` rehydration.
3. The decompiler transforms P-code operations into high-level syntax trees.
4. Output is formatted into C source text using `host_print.h` formatting rules.

---
Sources:
- [cpp/src/engine/ghidra_decompiler.cpp]()
- [cpp/src/engine/ghidra_decompiler.h]()
- [cpp/src/engine/ghidradb/ghidra_project.cpp]()
- [cpp/src/engine/ghidradb/ghidra_project.h]()

---

