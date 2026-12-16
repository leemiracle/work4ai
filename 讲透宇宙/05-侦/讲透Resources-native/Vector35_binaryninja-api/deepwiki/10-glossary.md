<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [docs/dev/batch.md](docs/dev/batch.md)
- [docs/dev/concepts.md](docs/dev/concepts.md)
- [docs/dev/cookbook.md](docs/dev/cookbook.md)
- [docs/dev/workflows.md](docs/dev/workflows.md)
- [docs/docs.css](docs/docs.css)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guide/binexport.md](docs/guide/binexport.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/guide/settings.md](docs/guide/settings.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/img/binexport-bdviewer.png](docs/img/binexport-bdviewer.png)
- [docs/img/binexport-success.png](docs/img/binexport-success.png)
- [docs/index.md](docs/index.md)
- [exceptions.cpp](exceptions.cpp)
- [function.cpp](function.cpp)
- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [mkdocs.yml](mkdocs.yml)
- [platform.cpp](platform.cpp)
- [plugins/warp/CMakeLists.txt](plugins/warp/CMakeLists.txt)
- [plugins/warp/Cargo.toml](plugins/warp/Cargo.toml)
- [plugins/warp/build.rs](plugins/warp/build.rs)
- [plugins/warp/src/cache.rs](plugins/warp/src/cache.rs)
- [plugins/warp/src/convert.rs](plugins/warp/src/convert.rs)
- [plugins/warp/src/lib.rs](plugins/warp/src/lib.rs)
- [plugins/warp/src/matcher.rs](plugins/warp/src/matcher.rs)
- [plugins/warp/src/plugin.rs](plugins/warp/src/plugin.rs)
- [plugins/warp/src/plugin/workflow.rs](plugins/warp/src/plugin/workflow.rs)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/examples/mappedview.py](python/examples/mappedview.py)
- [python/function.py](python/function.py)
- [python/highlevelil.py](python/highlevelil.py)
- [python/log.py](python/log.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)
- [python/platform.py](python/platform.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [python/types.py](python/types.py)
- [rust/src/architecture.rs](rust/src/architecture.rs)
- [rust/src/binary_view.rs](rust/src/binary_view.rs)
- [rust/src/debuginfo.rs](rust/src/debuginfo.rs)
- [rust/src/function.rs](rust/src/function.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/metadata.rs](rust/src/metadata.rs)
- [rust/src/platform.rs](rust/src/platform.rs)
- [rust/src/rc.rs](rust/src/rc.rs)
- [rust/src/section.rs](rust/src/section.rs)
- [rust/src/segment.rs](rust/src/segment.rs)
- [rust/src/string.rs](rust/src/string.rs)
- [rust/src/symbol.rs](rust/src/symbol.rs)
- [rust/src/types.rs](rust/src/types.rs)
- [type.cpp](type.cpp)
- [view/elf/elfview.cpp](view/elf/elfview.cpp)
- [view/elf/elfview.h](view/elf/elfview.h)
- [view/kernelcache/core/KernelCacheView.h](view/kernelcache/core/KernelCacheView.h)
- [view/macho/chained_fixups.cpp](view/macho/chained_fixups.cpp)
- [view/macho/chained_fixups.h](view/macho/chained_fixups.h)
- [view/macho/machoview.cpp](view/macho/machoview.cpp)
- [view/macho/machoview.h](view/macho/machoview.h)
- [view/md1rom/md1rom.cpp](view/md1rom/md1rom.cpp)
- [view/pe/coffview.cpp](view/pe/coffview.cpp)
- [view/pe/coffview.h](view/pe/coffview.h)
- [view/pe/peview.cpp](view/pe/peview.cpp)
- [view/pe/teview.cpp](view/pe/teview.cpp)
- [view/pe/teview.h](view/pe/teview.h)
- [view/sharedcache/api/python/sharedcache.py](view/sharedcache/api/python/sharedcache.py)
- [view/sharedcache/api/python/sharedcache_enums.py](view/sharedcache/api/python/sharedcache_enums.py)
- [view/sharedcache/api/sharedcache.cpp](view/sharedcache/api/sharedcache.cpp)
- [view/sharedcache/api/sharedcacheapi.h](view/sharedcache/api/sharedcacheapi.h)
- [view/sharedcache/api/sharedcachecore.h](view/sharedcache/api/sharedcachecore.h)
- [view/sharedcache/core/MachO.cpp](view/sharedcache/core/MachO.cpp)
- [view/sharedcache/core/MachO.h](view/sharedcache/core/MachO.h)
- [view/sharedcache/core/MachOProcessor.cpp](view/sharedcache/core/MachOProcessor.cpp)
- [view/sharedcache/core/MachOProcessor.h](view/sharedcache/core/MachOProcessor.h)
- [view/sharedcache/core/SharedCache.cpp](view/sharedcache/core/SharedCache.cpp)
- [view/sharedcache/core/SharedCache.h](view/sharedcache/core/SharedCache.h)
- [view/sharedcache/core/SharedCacheController.cpp](view/sharedcache/core/SharedCacheController.cpp)
- [view/sharedcache/core/SharedCacheController.h](view/sharedcache/core/SharedCacheController.h)
- [view/sharedcache/core/SharedCacheView.cpp](view/sharedcache/core/SharedCacheView.cpp)
- [view/sharedcache/core/SharedCacheView.h](view/sharedcache/core/SharedCacheView.h)
- [view/sharedcache/core/ffi.cpp](view/sharedcache/core/ffi.cpp)
- [view/sharedcache/workflow/SharedCacheWorkflow.cpp](view/sharedcache/workflow/SharedCacheWorkflow.cpp)
- [view/sharedcache/workflow/SharedCacheWorkflow.h](view/sharedcache/workflow/SharedCacheWorkflow.h)

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Binary Ninja codebase. It serves as a reference for engineers to map conceptual understanding to specific code entities.

## Core Architectural Concepts

### Reference Counting and Handles
Binary Ninja uses a custom reference counting system to manage the lifetime of objects across the C++ core and its various language bindings (Python, Rust).

*   **Ref<T>**: A smart pointer template used in C++ to manage `RefCountObject` types. It automatically calls `AddRef` and `Release`.
    *   [binaryninjaapi.h:243-250]()
*   **CoreRefCountObject**: A template for objects that wrap a core C handle (e.g., `BNBinaryView*`) and manage its lifecycle.
    *   [binaryninjaapi.h:133-151]()
*   **Handle Pattern**: Most high-level objects (like `BinaryView`, `Function`, `Type`) are thin wrappers around an underlying C handle (prefixed with `BN`).
    *   [binaryninjaapi.h:150-150]()

### Confidence System
Unlike many reverse engineering tools that use boolean "certainty," Binary Ninja uses a 0-255 scale for metadata. This allows the analysis engine to prioritize user-provided information over heuristic guesses.

*   **BN_FULL_CONFIDENCE (255)**: Represents absolute certainty (usually user-defined).
    *   [binaryninjacore.h:165-165]()
*   **BN_DEFAULT_CONFIDENCE (96)**: The baseline for automated analysis.
    *   [binaryninjacore.h:167-167]()
*   **Confidence<T>**: A C++ template wrapping a value and its associated confidence level.
    *   [binaryninjaapi.h:512-512]() (Implicit in `binaryninjaapi.h` usage)

---

## Analysis Engine Terms

### BinaryView (BV)
The primary data structure representing a loaded binary. It handles memory mapping (Segments/Sections), data notifications, and acts as the entry point for analysis.

*   **BinaryView Class**: The C++ and Python interface for interacting with the binary data.
    *   [binaryview.cpp:44-45]()
    *   [python/binaryview.py:96-120]()
*   **Notification System**: Objects can register as a `BinaryDataNotification` to receive callbacks when data is written, functions are added, or types are defined.
    *   [binaryview.cpp:41-100]()
    *   [python/binaryview.py:165-204]()

### Function and BasicBlock
*   **Function**: Represents a sequence of code. It contains multiple IL levels and metadata like calling conventions and stack frames.
    *   [python/function.py:88-120]()
*   **BasicBlock**: A sequence of instructions with exactly one entry and one exit point.
    *   [python/basicblock.py:30-30]() (Reference)

### Data Entities Relationship
The following diagram bridges the conceptual "Program Model" to the "Code Entity Space."

**Program Model to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "The Binary File"
        "Memory Region"
        "Code Logic"
        "Variables"
    end

    subgraph "Code Entity Space"
        "The Binary File" --> BVT["BinaryViewType"]
        BVT --> BV["BinaryView"]
        "Memory Region" --> SEG["Segment"]
        "Memory Region" --> SEC["Section"]
        BV --> SEG
        BV --> SEC
        "Code Logic" --> FUNC["Function"]
        FUNC --> BB["BasicBlock"]
        "Variables" --> DV["DataVariable"]
        "Variables" --> VAR["Variable"]
    end

    BV -- "manages" --> FUNC
    FUNC -- "contains" --> BB
    BV -- "contains" --> DV
```
**Sources:** [python/binaryview.py:96-204](), [python/function.py:88-150](), [binaryview.cpp:73-136]()

---

## Intermediate Language (IL) System

Binary Ninja uses a multi-tiered IL system to transform raw machine code into a representation suitable for decompilation.

| IL Level | Full Name | Purpose |
| :--- | :--- | :--- |
| **LLIL** | Low Level IL | Architecture-neutral representation of machine instructions (e.g., `SET_REG`, `LOAD`). |
| **MLIL** | Medium Level IL | Introduces variables, function calls, and removes architecture-specific flags. |
| **HLIL** | High Level IL | Structural representation including loops (`while`, `for`), `if` statements, and high-level types. |

### IL Components
*   **Lifting**: The process of translating machine code to LLIL, performed by an `Architecture` plugin.
    *   [python/architecture.py:34-42]()
*   **SSA (Static Single Assignment)**: A form of IL where every variable is assigned exactly once. Versions are denoted with an index (e.g., `var_8#1`).
    *   [python/mediumlevelil.py:92-135]()
*   **Expression Index**: A unique identifier for a specific operation within an IL function.
    *   [python/lowlevelil.py:47-47]()

**IL Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Architecture Plugin"
        MC["Machine Code"] -->|"Lifting"| LLIL["LowLevelIL"]
    end

    subgraph "Core Analysis"
        LLIL -->|"SSA Conversion"| LLIL_SSA["LLIL SSA"]
        LLIL_SSA -->|"Variable Discovery"| MLIL["MediumLevelIL"]
        MLIL -->|"Dataflow Analysis"| MLIL_SSA["MLIL SSA"]
        MLIL_SSA -->|"Structuring"| HLIL["HighLevelIL"]
    end

    subgraph "UI / Output"
        HLIL -->|"Linearizer"| PC["Pseudo-C / Pseudo-Rust"]
    end
```
**Sources:** [python/lowlevelil.py:28-63](), [python/mediumlevelil.py:178-185](), [python/highlevelil.py:1-44]()

---

## Type System Jargon

*   **QualifiedName**: A list of strings representing a namespaced type (e.g., `std::vector<int>` is `["std", "vector<int>"]`).
    *   [python/types.py:91-106]()
*   **TypeBuilder**: A mutable class used to construct complex types before committing them to the `BinaryView`.
    *   [python/types.py:70-70]()
*   **NamedTypeReference (NTR)**: A reference to a type by its name rather than its definition, used to handle recursive structures or external types.
    *   [python/types.py:30-36]() (Enums reference)

---

## Plugin and Scripting Terms

*   **PluginCommand**: A registered action that appears in the UI (right-click menu or command palette).
    *   [python/plugin.py:1-49]() (Reference)
*   **ScriptingProvider**: An interface that allows different languages (like Python) to provide a terminal/console within Binary Ninja.
    *   [python/scriptingprovider.py:136-160]()
*   **Workflow**: A configurable pipeline of `Activity` objects that defines how analysis is performed.
    *   [python/workflow.py:1-66]() (Reference)

**Sources:**
*   `binaryninjaapi.h`: [107-250]()
*   `binaryninjacore.h`: [37-48](), [119-182]()
*   `python/binaryview.py`: [42-204]()
*   `python/function.py`: [88-150]()
*   `python/types.py`: [91-204]()
*   `python/lowlevelil.py`: [28-63](), [95-182]()
*   `python/mediumlevelil.py`: [92-185]()
*   `python/scriptingprovider.py`: [136-160]()