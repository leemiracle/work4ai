<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 1 Binary Ninja Overview · fetched 2026-11-16 -->

# Binary Ninja Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/batch.md](docs/dev/batch.md)
- [docs/dev/concepts.md](docs/dev/concepts.md)
- [docs/dev/cookbook.md](docs/dev/cookbook.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/dev/workflows.md](docs/dev/workflows.md)
- [docs/docs.css](docs/docs.css)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guide/binexport.md](docs/guide/binexport.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/guide/settings.md](docs/guide/settings.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/binexport-bdviewer.png](docs/img/binexport-bdviewer.png)
- [docs/img/binexport-success.png](docs/img/binexport-success.png)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [docs/index.md](docs/index.md)
- [exceptions.cpp](exceptions.cpp)
- [function.cpp](function.cpp)
- [mkdocs.yml](mkdocs.yml)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/function.py](python/function.py)
- [python/log.py](python/log.py)
- [python/platform.py](python/platform.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [python/types.py](python/types.py)
- [type.cpp](type.cpp)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



## Purpose and Scope

This document provides a high-level introduction to Binary Ninja's architecture, major subsystems, and how they integrate to form a complete binary analysis platform. It serves as an entry point to understanding the codebase organization and key design patterns used throughout the system.

For detailed information about specific subsystems, see:
- Core architecture and layering: [Core Architecture](#1.1)
- Open source dependencies: [Open Source Components](#1.2)
- API language bindings: [Language Bindings Overview](#1.3)

## What is Binary Ninja?

Binary Ninja is a reverse engineering platform that analyzes executable binaries across multiple architectures and file formats. The system is built around a multi-layered intermediate language (IL) representation that progressively abstracts from raw machine code to high-level decompiled output.

The platform consists of:
- A C/C++ analysis core (`binaryninjacore`)
- Multiple language API bindings (C++, Python, Rust)
- A Qt-based graphical user interface
- An extensible plugin architecture
- Persistent analysis database (`.bndb` files)

Sources: [README.md:1-20](), [python/__init__.py:1-50](), [binaryninjacore.h:174-182]()

## High-Level Architecture

Binary Ninja uses a layered architecture where each layer provides increasing abstraction over the layer below it:

```mermaid
graph TB
    UI["User Interface Layer<br/>(Qt, Python Scripts)"]
    API["Language API Layer<br/>(C++, Python, Rust)"]
    Core["Core Analysis Engine<br/>(binaryninjacore)"]
    Plugins["Plugin System<br/>(Architecture, Format, Transform)"]
    
    UI --> API
    API --> Core
    Plugins --> Core
    Core --> API
    
    subgraph "Data Flow"
        Binary["Binary File"] --> Core
        Core --> BNDB["Analysis Database<br/>(.bndb)"]
    end
```

**Core Design Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Stable ABI** | All language bindings interface through the C ABI defined in `binaryninjacore.h` with versioning (`BN_CURRENT_CORE_ABI_VERSION`) |
| **Progressive Abstraction** | IL stack (Assembly → LLIL → MLIL → HLIL) with bidirectional mappings |
| **Extensibility** | Plugin architecture allows replacement of core components (architectures, formats, UI actions) |
| **Persistence** | All analysis state is serializable to `.bndb` files with snapshot support |
| **Cross-Language** | Reference counting and callback systems enable safe cross-language object sharing |

Sources: [binaryninjacore.h:36-47](), [binaryninjaapi.h:130-196](), [binaryninjacore.h:183-198]()

## Major Subsystems

### Core Analysis Engine

The core analysis engine is implemented in C++ and exposed through a stable C ABI. The central class is `BNBinaryView` (wrapped as `BinaryView` in language APIs), which represents a loaded binary with its analysis state.

```mermaid
graph LR
    BV["BinaryView<br/>(binaryview.py)"]
    FM["FileMetadata<br/>(filemetadata.py)"]
    Func["Function<br/>(function.py)"]
    Arch["Architecture<br/>(architecture.py)"]
    Types["Type System<br/>(types.py)"]
    
    FM --> BV
    BV --> Func
    BV --> Arch
    BV --> Types
    Func --> Arch
```

Key classes:
- `BinaryView` ([python/binaryview.py:667-1500]()): Main interface for binary data and analysis results.
- `Function` ([python/function.py:415-500]()): Represents an analyzed function with IL representations.
- `Architecture` ([python/architecture.py:100-400]()): Defines instruction semantics for a CPU architecture.
- `FileMetadata` ([python/filemetadata.py:1-100]()): Manages file context and database state.

Sources: [python/binaryview.py:42-85](), [binaryview.cpp:1-50](), [python/function.py:28-58]()

### Intermediate Language Stack

Binary Ninja's IL system consists of four levels, each serving a distinct purpose in the analysis pipeline:

```mermaid
graph TB
    ASM["Assembly<br/>(Architecture-specific)"]
    LLIL["Low Level IL<br/>LowLevelILFunction<br/>(lowlevelil.py)"]
    MLIL["Medium Level IL<br/>MediumLevelILFunction<br/>(mediumlevelil.py)"]
    HLIL["High Level IL<br/>HighLevelILFunction<br/>(highlevelil.py)"]
    
    ASM -->|"lift()"| LLIL
    LLIL -->|"SSA Transform"| LLIL_SSA["LLIL SSA Form"]
    LLIL -->|"lift()"| MLIL
    MLIL -->|"SSA Transform"| MLIL_SSA["MLIL SSA Form"]
    MLIL -->|"decompile()"| HLIL
    HLIL -->|"SSA Transform"| HLIL_SSA["HLIL SSA Form"]
```

**IL Level Characteristics:**

| IL Level | Purpose | Key Operations | Example |
|----------|---------|----------------|---------|
| **LLIL** | Register-based, architecture-dependent | `LLIL_SET_REG`, `LLIL_LOAD`, `LLIL_ADD` | `eax = [ebp - 0x4]` |
| **MLIL** | Variable-based, architecture-independent | `MLIL_SET_VAR`, `MLIL_VAR`, `MLIL_ADD` | `var_8 = var_4` |
| **HLIL** | Structured control flow, C-like | `HLIL_IF`, `HLIL_WHILE`, `HLIL_ASSIGN` | `if (x > 0)` |

Each IL level has an SSA (Static Single Assignment) form that facilitates data flow analysis. The `Function` class provides access to all IL representations.

Sources: [python/lowlevelil.py:1-100](), [python/mediumlevelil.py:1-100](), [python/highlevelil.py:1-100](), [python/function.py:38-44]()

### Binary Format Support

Binary Ninja supports multiple executable formats through the `BinaryViewType` plugin system:

```mermaid
graph LR
    File["Raw File Data"]
    BVTR["BinaryViewType<br/>Registry"]
    
    File --> BVTR
    BVTR --> PE["PE View<br/>(PE/COFF)"]
    BVTR --> ELF["ELF View"]
    BVTR --> MachO["Mach-O View"]
    BVTR --> Raw["Raw View"]
    
    PE --> BV["BinaryView<br/>Instance"]
    ELF --> BV
    MachO --> BV
    Raw --> BV
    
    BV --> Segments["Segments"]
    BV --> Sections["Sections"]
    BV --> Symbols["Symbols"]
```

Format loaders parse binary structures and create:
- **Segments**: Contiguous regions of memory with permissions (`SegmentFlag`).
- **Sections**: Named subdivisions of segments (e.g., `.text`, `.data`).
- **Symbols**: Named addresses (`Symbol` class with `SymbolType`).
- **Relocations**: Address fixups for position-independent code.

Sources: [python/binaryview.py:45-50](), [binaryview.cpp:180-200]()

### User Interface System

The UI is built on Qt and organized around the `ViewFrame` orchestrator pattern. It includes various widgets for different analysis perspectives.

```mermaid
graph TB
    MW["MainWindow"]
    SPW["SplitPaneWidget<br/>(Multi-pane Layout)"]
    VF["ViewFrame<br/>(View Orchestrator)"]
    
    MW --> SPW
    SPW --> VF
    
    VF --> Linear["LinearView<br/>(Disassembly)"]
    VF --> Graph["FlowGraphWidget<br/>(Control Flow)"]
    VF --> Hex["HexEditor"]
    VF --> Types["TypesView"]
    
    VF --> Sidebar["Sidebar Widgets"]
    Sidebar --> XRef["Cross References"]
    Sidebar --> Symbols["Symbol List"]
    Sidebar --> Strings["String List"]
```

Key UI interactions include the command palette and specialized views for intermediate languages.

Sources: [docs/getting-started.md:37-52](), [docs/getting-started.md:54-72]()

### Plugin System

Plugins extend Binary Ninja at multiple integration points. The `PluginCommand` class allows registering actions that appear in the UI and command palette.

```mermaid
graph TB
    PM["Plugin Discovery<br/>(plugin.py)"]
    
    PM --> Bundled["Bundled Plugins<br/>(Install Dir)"]
    PM --> User["User Plugins<br/>(~/.binaryninja/plugins)"]
    PM --> Repo["Repository Plugins<br/>(Plugin Manager)"]
    
    subgraph "Plugin Types"
        Arch["Architecture<br/>Register Architecture"]
        BVT["BinaryViewType<br/>Register Format"]
        Cmd["PluginCommand<br/>Register UI Action"]
        WF["Workflow Activity<br/>Inject Analysis Step"]
        Trans["Transform<br/>Data Transform"]
    end
    
    PM --> Arch & BVT & Cmd & WF & Trans
```

Sources: [python/plugin.py:49-50](), [python/pluginmanager.py:59-60](), [python/architecture.py:1-50]()

### Language API Bindings

All language APIs interface with the core through a stable C ABI defined in `binaryninjacore.h`.

```mermaid
graph TB
    Core["Core (C)<br/>binaryninjacore"]
    
    Core --> CppAPI["C++ API<br/>binaryninjaapi.h"]
    Core --> PyAPI["Python API<br/>binaryninja module"]
    Core --> RustAPI["Rust API<br/>binaryninja crate"]
    
    CppAPI --> CppPlugin["C++ Plugins"]
    PyAPI --> PyScript["Python Scripts"]
    RustAPI --> RustPlugin["Rust Plugins"]
```

**Reference Counting System:**

All objects that cross language boundaries use explicit reference counting to manage lifetimes across the ABI.

- **C++**: `Ref<T>` smart pointer template ([binaryninjaapi.h:243-367]()).
- **Python**: `ctypes` wrapper classes with explicit handle management.
- **C Core**: `CoreRefCountObject` base class ([binaryninjaapi.h:133-199]()).

Sources: [binaryninjaapi.h:1-100](), [python/__init__.py:1-50](), [binaryninjacore.h:37-48]()

## System Integration

### Data Flow: Loading and Analyzing a Binary

```mermaid
sequenceDiagram
    participant User
    participant BinaryView
    participant Architecture
    participant Function
    participant LLIL
    participant MLIL
    participant HLIL
    
    User->>BinaryView: load("/bin/ls")
    BinaryView->>BinaryView: Detect format (ELF)
    BinaryView->>BinaryView: Parse segments/sections
    BinaryView->>BinaryView: Discover functions
    
    loop For each function
        BinaryView->>Function: Create Function object
        Function->>Architecture: Disassemble instructions
        Architecture->>LLIL: Lift to LLIL
        LLIL->>MLIL: Transform to MLIL
        MLIL->>HLIL: Decompile to HLIL
    end
    
    BinaryView->>User: Return analyzed BinaryView
```

### Notification System

Binary Ninja uses an event notification system (`BNBinaryDataNotification`) to keep views and plugins synchronized with analysis changes.

```mermaid
graph LR
    Modify["Modification<br/>(e.g., function.name = 'foo')"]
    Queue["NotificationQueue"]
    Barrier["NotificationBarrier<br/>(Batching)"]
    
    Modify --> Queue
    Queue --> Barrier
    Barrier --> UI["UI Updates"]
    Barrier --> Plugins["Plugin Callbacks"]
    
    subgraph "Notification Types"
        FuncAdd["FunctionAdded"]
        FuncUpd["FunctionUpdated"]
        TypeDef["TypeDefined"]
        SymAdd["SymbolAdded"]
    end
    
    Queue --> FuncAdd & FuncUpd & TypeDef & SymAdd
```

Sources: [python/binaryview.py:165-204](), [binaryview.cpp:41-90]()

### State Persistence

Binary Ninja persists analysis state in `.bndb` (Binary Ninja Database) files, which support snapshots and undo/redo.

Sources: [binaryninjacore.h:174-175](), [python/filemetadata.py:35-40]()

## Getting Started

To begin working with Binary Ninja's API:

1. **Basic Script Example:**
   Use the `binaryninja` module to load files and access analysis results.
2. **Plugin Development:**
   Plugins can be installed via the Plugin Manager or manually in the user folder.
3. **Understanding IL:**
   Consult the [Intermediate Language System](#3) for details on the lifting pipeline.

Sources: [docs/getting-started.md:1-100](), [python/__init__.py:1-121]()

---

