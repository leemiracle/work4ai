# Page: Binary Ninja Overview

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

# Page: Core Architecture

# Core Architecture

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
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [ffi.cpp](ffi.cpp)
- [ffi.h](ffi.h)
- [function.cpp](function.cpp)
- [mainthread.cpp](mainthread.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/function.py](python/function.py)
- [python/mainthread.py](python/mainthread.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [type.cpp](type.cpp)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



## Purpose and Scope

This page documents Binary Ninja's multi-layered architecture, focusing on how the C core, C++ API, and language bindings work together to provide a stable and extensible binary analysis platform. It covers the architectural layers, memory management patterns, ABI versioning, and the communication mechanisms between layers.

For details on specific subsystems, see:
- Binary analysis components: [Core Analysis Engine](#2)
- IL representations: [Intermediate Language System](#3)
- File format support: [Binary Format Support](#4)
- Python/Rust/C++ API patterns: [Language Bindings Overview](#1.3)
- Plugin development: [Plugin and Extension System](#6)

---

## Three-Layer Architecture

Binary Ninja is built on a stable three-layer architecture that separates concerns and provides multiple entry points for different use cases:

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        PythonAPI["Python API<br/>(binaryninja module)"]
        RustAPI["Rust API<br/>(binaryninja crate)"]
        CppAPI["C++ API<br/>(binaryninjaapi.h)"]
    end
    
    subgraph "C API Layer - Stable ABI"
        CoreAPI["C API<br/>(binaryninjacore.h)<br/>BN_CURRENT_CORE_ABI_VERSION: 172"]
        CoreFunctions["Core Functions<br/>BNCreateBinaryView<br/>BNGetFunction<br/>BNGetLowLevelILForInstruction"]
    end
    
    subgraph "Core Implementation"
        CoreEngine["libbinaryninjacore.so/.dll<br/>Proprietary Analysis Engine"]
        Analysis["Analysis Pipeline"]
        ILEngine["IL Generation & Optimization"]
        TypeEngine["Type Inference Engine"]
    end
    
    PythonAPI -->|ctypes FFI| CoreAPI
    RustAPI -->|bindgen FFI| CoreAPI
    CppAPI -->|Direct calls| CoreAPI
    
    CoreAPI --> CoreFunctions
    CoreFunctions --> CoreEngine
    CoreEngine --> Analysis
    CoreEngine --> ILEngine
    CoreEngine --> TypeEngine
    
    style CoreAPI stroke-width:3px
    style CoreEngine stroke-width:2px
```

**Sources:** [binaryninjacore.h:37-47](), [binaryninjaapi.h:30-33](), [python/__init__.py:30-31]()

### Layer 1: The C Core (`binaryninjacore`)

The C core provides a stable ABI through a C API defined in `binaryninjacore.h`. This layer enforces strict versioning to ensure binary compatibility:

| Constant | Value | Purpose |
|----------|-------|---------|
| `BN_CURRENT_CORE_ABI_VERSION` | 172 | Current API version for new plugins |
| `BN_MINIMUM_CORE_ABI_VERSION` | 172 | Minimum version plugins must target |

Key characteristics:
- **Stable C ABI**: All functions use C linkage (`extern "C"`) [binaryninjacore.h:216-218]()
- **Opaque Handles**: Core types like `BNBinaryView*`, `BNFunction*`, `BNLowLevelILFunction*` are opaque pointers [binaryview.cpp:41-44](), [function.cpp:186-190]()
- **Manual Memory Management**: Explicit reference counting via `BNNewXReference()` / `BNFreeX()` functions [binaryview.cpp:44-44](), [function.cpp:286-286]()
- **No C++ Dependencies**: All public APIs use C types (structs, enums, function pointers) [binaryninjacore.h:24-35]()

```mermaid
graph LR
    subgraph "Core Type System"
        BNBinaryView["BNBinaryView*<br/>Opaque Handle"]
        BNFunction["BNFunction*<br/>Opaque Handle"]
        BNType["BNType*<br/>Opaque Handle"]
        BNLLIL["BNLowLevelILFunction*<br/>Opaque Handle"]
    end
    
    subgraph "Reference Management"
        NewRef["BNNewXReference()"]
        FreeRef["BNFreeX()"]
    end
    
    BNBinaryView --> BNFunction
    BNFunction --> BNLLIL
    
    NewRef -.->|"Increment refcount"| BNBinaryView
    FreeRef -.->|"Decrement refcount"| BNBinaryView
```

**Sources:** [binaryninjacore.h:37-48](), [binaryview.cpp:41-46](), [function.cpp:186-203]()

### Layer 2: The C++ API (`binaryninjaapi`)

The C++ API wraps the C core with RAII semantics, smart pointers, and modern C++ idioms. This layer is defined in `binaryninjaapi.h` and provides:

**Reference Counting Templates:**

The C++ API implements three reference counting patterns:

| Template Class | Purpose | Use Case |
|----------------|---------|----------|
| `RefCountObject` | Standard reference counting | Custom API objects [binaryninjaapi.h:110-127]() |
| `CoreRefCountObject<T, AddRef, FreeRef>` | Wraps core handles | All core wrapper classes [binaryninjaapi.h:133-199]() |
| `StaticCoreRefCountObject<T>` | Static lifetime objects | Singletons, caches [binaryninjaapi.h:204-237]() |

The `Ref<T>` smart pointer template provides automatic lifetime management [binaryninjaapi.h:243-249]().

```mermaid
graph TB
    subgraph "C++ Wrapper Pattern"
        RefT["Ref&lt;BinaryView&gt;<br/>Smart Pointer"]
        BVClass["class BinaryView : CoreRefCountObject<br/>m_object: BNBinaryView*"]
        CoreHandle["BNBinaryView*<br/>Core Handle"]
    end
    
    subgraph "Reference Counting"
        AddRef["BNNewViewReference()<br/>Increment"]
        FreeRef["BNFreeBinaryView()<br/>Decrement"]
    end
    
    RefT -->|"owns"| BVClass
    BVClass -->|"wraps"| CoreHandle
    BVClass -.->|"constructor calls"| AddRef
    BVClass -.->|"destructor calls"| FreeRef
```

**Sources:** [binaryninjaapi.h:133-199](), [binaryview.cpp:44-45]()

**Key C++ Wrapper Classes:**

```mermaid
graph TB
    subgraph "Core Wrappers"
        BinaryView["class BinaryView<br/>m_object: BNBinaryView*"]
        Function["class Function<br/>m_object: BNFunction*"]
        Architecture["class Architecture<br/>m_object: BNArchitecture*"]
        Platform["class Platform<br/>m_object: BNPlatform*"]
        Type["class Type<br/>m_object: BNType*"]
    end
    
    BinaryView --> Function
    Function --> Architecture
    Function --> Platform
    Function --> Type
```

**Sources:** [binaryview.cpp:44-45](), [function.cpp:186-215](), [type.cpp:301-313]()

### Layer 3: Language Bindings

Language bindings provide idiomatic interfaces for Python and Rust:

**Python Bindings (`binaryninja` module):**
- Uses `ctypes` for FFI to call C API functions directly [python/binaryview.py:43]()
- Wraps core handles in Python classes with `__del__` for cleanup [python/function.py:108-110]()
- Provides Pythonic properties and iterators [python/binaryview.py:121-163]()

**Rust Bindings:**
- Implements `RefCountable` traits similar to C++ for lifetime management.
- Provides safe Rust abstractions over unsafe FFI calls.

```mermaid
graph LR
    subgraph "Python Layer"
        PyBV["class BinaryView<br/>handle: BNBinaryView*<br/>ctypes pointer"]
        PyFunc["class Function<br/>handle: BNFunction*"]
    end
    
    subgraph "C Core"
        CoreBV["BNBinaryView*"]
        CoreFunc["BNFunction*"]
    end
    
    PyBV -.->|"ctypes FFI"| CoreBV
    PyFunc -.->|"ctypes FFI"| CoreFunc
```

**Sources:** [python/binaryview.py:41-43](), [python/function.py:28-33]()

---

## Memory Management and Reference Counting

Binary Ninja uses reference counting throughout the architecture to manage object lifetimes across language boundaries.

### Core Reference Counting Model

The C core implements internal reference counting for all core objects.

| Pattern | Example Functions |
|---------|-------------------|
| Creation | `BNCreateBinaryView()` - Returns handle with refcount=1 |
| Add Reference | `BNNewViewReference()` - Increments refcount [binaryview.cpp:44]() |
| Release | `BNFreeBinaryView()` - Decrements refcount, frees at 0 |

### C++ RAII Wrappers

The `CoreRefCountObject` template manages both C++ object lifetime and core handle lifetime:

```mermaid
graph TB
    subgraph "Dual Reference Counting"
        CppObj["C++ Object<br/>m_refs: atomic&lt;int&gt;<br/>C++ side refcount"]
        CoreHandle["BNBinaryView*<br/>Internal refcount<br/>Core side refcount"]
        RegFlag["m_registeredRef: bool<br/>Registration state"]
    end
    
    subgraph "Lifetime Events"
        Construct["Constructor<br/>m_refs = 0"]
        AddRef["AddRef()<br/>++m_refs<br/>BNNewViewReference()"]
        Release["Release()<br/>--m_refs<br/>BNFreeBinaryView()"]
    end
    
    Construct --> CppObj
    CppObj --> AddRef
    AddRef --> Release
    
    AddRef -.->|"increments"| CoreHandle
    Release -.->|"decrements"| CoreHandle
```

**Sources:** [binaryninjaapi.h:133-199](), [binaryview.cpp:44-45]()

---

## ABI Versioning and Binary Compatibility

Binary Ninja maintains strict ABI versioning to ensure plugins compiled against one version can work with newer core versions:

### Version Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `BN_CURRENT_CORE_ABI_VERSION` | 172 | Version of the current core [binaryninjacore.h:40]() |
| `BN_MINIMUM_CORE_ABI_VERSION` | 172 | Minimum version required for plugins [binaryninjacore.h:47]() |

### Plugin Declaration Macro

Native plugins must declare their ABI version using `BN_DECLARE_CORE_ABI_VERSION` [binaryninjacore.h:183-198]():

```cpp
#define BN_DECLARE_CORE_ABI_VERSION \
    extern "C" { \
        BINARYNINJAPLUGIN uint32_t CorePluginABIVersion() { return BN_CURRENT_CORE_ABI_VERSION; } \
    }
```

**Sources:** [binaryninjacore.h:40-47](), [binaryninjacore.h:183-198]()

---

## Confidence System

Binary Ninja uses a confidence system (0-255) to represent the certainty of analysis results (types, names, return values, etc.).

| Constant | Value | Description |
|----------|-------|-------------|
| `BN_FULL_CONFIDENCE` | 255 | Manually defined or absolute certainty [binaryninjacore.h:165]() |
| `BN_DEBUGINFO_CONFIDENCE` | 200 | Results from debug symbols [binaryninjacore.h:169]() |
| `BN_HEURISTIC_CONFIDENCE` | 192 | Results from analysis heuristics [binaryninjacore.h:168]() |
| `BN_DEFAULT_CONFIDENCE` | 96 | Default certainty for inferred data [binaryninjacore.h:167]() |
| `BN_MINIMUM_CONFIDENCE` | 1 | Lowest non-zero certainty [binaryninjacore.h:166]() |

**Sources:** [binaryninjacore.h:165-170](), [binaryview.cpp:113-115]()

---

## Inter-Layer Communication Patterns

### Callbacks Across Language Boundaries

The core supports callbacks from plugins written in any language using function pointers and opaque context pointers. For example, `BinaryDataNotification` maps core C callbacks to C++ virtual methods:

```cpp
void BinaryDataNotification::FunctionAddedCallback(void* ctxt, BNBinaryView* object, BNFunction* func)
{
    BinaryDataNotification* notify = (BinaryDataNotification*)ctxt;
    Ref<BinaryView> view = new BinaryView(BNNewViewReference(object));
    Ref<Function> funcObj = new Function(BNNewFunctionReference(func));
    notify->OnAnalysisFunctionAdded(view, funcObj);
}
```

**Sources:** [binaryview.cpp:73-80](), [python/binaryview.py:165-204]()

### Instruction Tokens and Data Flow

The architecture uses a tokenized system for representing instructions and IL, allowing the UI to render code with semantic highlighting while maintaining links to underlying data.

```mermaid
graph TB
    subgraph "Instruction Representation"
        Tokens["InstructionTextToken<br/>BNInstructionTextToken"]
        Type["TokenType<br/>Register, Instruction, Address"]
        Value["Value<br/>Raw integer value"]
        Text["Text<br/>String representation"]
    end
    
    Tokens --> Type
    Tokens --> Value
    Tokens --> Text
```

**Sources:** [architecture.cpp:54-100](), [python/function.py:61-64]()

---

## Summary

Binary Ninja's architecture provides:

1. **Stability**: C ABI ensures binary compatibility across versions.
2. **Safety**: C++ RAII and language binding lifetime management prevent leaks.
3. **Certainty**: A robust confidence system allows the engine to prioritize reliable data.
4. **Extensibility**: Plugin system allows extending core functionality via a stable interface.

**Sources:** [binaryninjacore.h:37-47](), [binaryninjaapi.h:133-199](), [binaryninjacore.h:165-170]()

---

# Page: Open Source Components

# Open Source Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [arch/msp430/Cargo.lock](arch/msp430/Cargo.lock)
- [arch/riscv/Cargo.lock](arch/riscv/Cargo.lock)
- [docs/about/license.md](docs/about/license.md)
- [docs/about/license/commercial-computer.md](docs/about/license/commercial-computer.md)
- [docs/about/license/commercial-named.md](docs/about/license/commercial-named.md)
- [docs/about/license/enterprise-server.md](docs/about/license/enterprise-server.md)
- [docs/about/license/free.md](docs/about/license/free.md)
- [docs/about/license/noncommercial-computer.md](docs/about/license/noncommercial-computer.md)
- [docs/about/license/noncommercial-named.md](docs/about/license/noncommercial-named.md)
- [docs/about/license/ultimate-floating.md](docs/about/license/ultimate-floating.md)
- [docs/about/license/ultimate.md](docs/about/license/ultimate.md)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [rust/CMakeLists.txt](rust/CMakeLists.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/binaryninjacore-sys/Cargo.toml](rust/binaryninjacore-sys/Cargo.toml)
- [rust/binaryninjacore-sys/build.rs](rust/binaryninjacore-sys/build.rs)
- [rust/examples/simple.rs](rust/examples/simple.rs)
- [rust/plugin_examples/README.md](rust/plugin_examples/README.md)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



This page documents the third-party open source libraries, tools, and dependencies used by Binary Ninja. It provides information about their licenses, purposes, and how they integrate into the Binary Ninja platform. This information is essential for understanding the Binary Ninja technology stack, managing dependencies, and ensuring license compliance.

For information about building the Binary Ninja API itself, see [Build System](#8.1). For contributing to first-party open source components, see [Plugin Architecture](#6.1).

## Overview

Binary Ninja uses numerous open source components across its stack:

- **Documentation Tools**: Generate and format API documentation.
- **UI Components**: Provide fonts, widgets, and the Qt framework.
- **Core Libraries**: Supply fundamental functionality for compression, parsing, cryptography, and analysis.
- **Build Tools**: Enable cross-platform compilation and assembly.
- **Rust Dependencies**: Support Rust-based architecture modules and plugins.

All third-party components are used under permissive or LGPL licenses. Binary Ninja's own API and many plugins are released under open source licenses (MIT or Apache 2.0).

**Sources**: [docs/about/open-source.md:1-81]()

## Third-Party Components by Category

### Documentation Generation Tools

Binary Ninja's documentation system relies on several open source tools that transform source code and markdown into online documentation.

| Component | License | Purpose |
|-----------|---------|---------|
| doxygen | GPLv2 | Parses C++ headers to extract API documentation |
| breathe | BSD | Bridges Doxygen output to Sphinx |
| sphinx | BSD + others | Generates HTML documentation from reStructuredText |
| mkdocs-material | BSD | Material Design theme for MkDocs |
| properdocs | BSD | Documentation build system |
| breathe-rtd-theme | MIT | ReadTheDocs theme for Sphinx |

These tools are used in the generation of documentation but are not distributed with the product.

**Sources**: [docs/about/open-source.md:7-15](), [docs/dev/documentation.md:9-13]()

### UI Components

The Binary Ninja UI is built on Qt 6.10 and includes several open source fonts and widgets.

```mermaid
graph LR
    subgraph "Qt Framework"
        QtCore["Qt6Core<br/>LGPLv3"]
        QtGui["Qt6Gui<br/>LGPLv3"]
        QtWidgets["Qt6Widgets<br/>LGPLv3"]
        QtNetwork["Qt6Network<br/>LGPLv3"]
        QtDBus["Qt6DBus<br/>LGPLv3<br/>Linux only"]
        QtXcb["Qt6XcbQpa<br/>LGPLv3<br/>Linux only"]
    end
    
    subgraph "Fonts"
        DejaVu["DejaVu Sans Code<br/>Multiple Open Licenses"]
        OpenSans["Open Sans<br/>Apache 2.0"]
        SourceCode["Source Code Pro<br/>SIL OFL"]
        NotoEmoji["Noto Color Emoji<br/>SIL OFL"]
    end
    
    subgraph "UI Extensions"
        QCheckbox["QCheckboxCombo<br/>MIT"]
        RLCompleter["rlcompleter<br/>PSF License 2"]
    end
    
    QtCore --> BNUICore["Binary Ninja UI Core"]
    QtGui --> BNUICore
    QtWidgets --> BNUICore
    QtNetwork --> BNUICore
    
    DejaVu --> BNUICore
    OpenSans --> BNUICore
    SourceCode --> BNUICore
    NotoEmoji --> BNUICore
    
    QCheckbox --> BNUICore
    RLCompleter --> BNUICore
```

**UI Component Details**:

| Component | License | Purpose |
|-----------|---------|---------|
| qt | LGPLv3 | Cross-platform UI framework (Qt 6.10) |
| dejavusanscode | Multiple | Monospace font family |
| opensans | Apache 2.0 | UI text font |
| sourcecodepro | SIL OFL | Code display font |
| NotoColorEmoji | SIL OFL | Emoji support |
| QCheckboxCombo | MIT | Checkbox combo widget |
| rlcompleter | PSF License 2 | Python console completion |

**Sources**: [docs/about/open-source.md:17-25](), [docs/about/open-source.md:84-86]()

### Core Analysis Libraries

The Binary Ninja core engine links against numerous open source libraries for data handling, compression, and analysis.

| Component | License | Purpose |
|-----------|---------|---------|
| abseil-cpp | Apache 2.0 | C++ common libraries |
| BinExport | Apache 2.0 | Google project (Vector 35 fork) for exporting analysis |
| jsoncpp | Public Domain/MIT | JSON parsing |
| llvm | BSD-style | IR and compiler framework |
| lzf | BSD | Fast compression |
| sqlite | Public Domain | Database storage for `.bndb` files |
| zlib | zlib license | General compression |
| rapidjson | MIT | Fast JSON parsing |
| jemalloc | 2-clause BSD | Memory allocator |
| curl | MIT | Network transfers |
| xxHash | 2-clause BSD | Fast hashing |
| botan | 2-clause BSD | Cryptography |
| fmt | MIT | String formatting (linked in `binaryninjaapi`) |
| zstd | BSD | Modern compression |
| openssl | Apache 2.0 | TLS and cryptography |
| sentry-native | MIT | Crash reporting |

**Sources**: [docs/about/open-source.md:27-46](), [CMakeLists.txt:74-76]()

### Build and Analysis Tools

| Component | License | Purpose |
|-----------|---------|---------|
| yasm | 2-clause BSD | Assembling x86 and x64 |
| xed | Apache 2.0 | Disassembling x86, x64, and x16 |
| capstone | 3-clause BSD | PPC architecture module disassembler example |
| flatbuffer | Apache 2.0 | Serialization for function fingerprint libraries |
| deprecation | Apache 2.0 | Marking deprecated functions in Python API |
| GraalVM CE | GPLv2 + Classpath | Building Ghidra DB FFI for the Ghidra plugin |

**Sources**: [docs/about/open-source.md:48-54]()

## Rust Dependencies

Binary Ninja uses a significant number of Rust crates for its Rust API and architecture modules. Due to the volume, these are categorized by component.

| Component | License Documentation |
|-----------|----------------------|
| Binary Ninja Core Rust | [rust-binaryninjacore.html]() |
| Binary Ninja API Rust | [rust-binaryninja-api.html]() |
| Tricore Rust | [rust-tricore.html]() |
| C-SKY Rust | [rust-csky.html]() |
| Ghidra Import Rust | [rust-ghidra-import.html]() |
| Hexagon Rust | [rust-hexagon.html]() |
| NDS32 Rust | [rust-nds32.html]() |

The Rust API (`binaryninja` crate) itself is licensed under **Apache-2.0**.

**Sources**: [docs/about/open-source.md:56-67](), [rust/Cargo.toml:7-7]()

## First-Party Open Source Components

Vector 35 releases several components of Binary Ninja under open source licenses.

```mermaid
graph TB
    subgraph "Vector 35 Repositories"
        API_REPO["binaryninja-api"]
        VIEWS_REPO["binaryninja-views"]
        ARCH_REPO["binaryninja-architectures"]
    end

    subgraph "First-Party Components"
        CPP_API["C++ API (MIT)"]
        PY_API["Python API (MIT)"]
        RUST_API["Rust API (Apache 2.0)"]
        VIEWS["Binary Views (Apache 2.0)"]
        ARCHS["Architectures (Apache 2.0)"]
        DWARF["DWARF Import/Export (MIT)"]
        IDB["IDB Import (MIT)"]
    end

    API_REPO --> CPP_API
    API_REPO --> PY_API
    API_REPO --> RUST_API
    API_REPO --> DWARF
    API_REPO --> IDB
    
    VIEWS_REPO --> VIEWS
    ARCH_REPO --> ARCHS
```

**First-Party Component Details**:

| Component | License | Description |
|-----------|---------|-------------|
| API / Documentation | MIT | Python, C, and C++ APIs |
| Rust API | Apache 2.0 | Official Rust bindings |
| LIB Files | MIT | Native Windows .lib files |
| Views | Apache 2.0 | Binary format loaders (ELF, Mach-O, PE, etc.) |
| Architectures | Apache 2.0 | Architecture support (ARM, x86, MIPS, etc.) |
| DWARF Import/Export | MIT | DWARF debug information support |
| IDB Import | MIT | IDA Pro database migration |
| SCC | MIT | Strongly Connected Components library |
| Ghidra DB FFI | Apache 2.0 | Ghidra database interface |

**Sources**: [docs/about/open-source.md:68-80](), [README.md:70-76]()

## Building Qt

Binary Ninja uses a slightly modified version of **Qt 6.10** under LGPLv3.

### Qt Replacement Steps
To comply with LGPLv3, users can replace the shipped Qt libraries:
1. Download the Qt 6.10.1 source [tarball] from binary.ninja.
2. Apply the provided [patch] (ABI compatible).
3. Build using the [qt-build] repository scripts.
4. Replace libraries in the installation path:
   - **macOS**: `/Applications/Binary Ninja.app/Contents/Frameworks/` (requires disabling code-signing).
   - **Windows**: `C:\Program Files\Vector35\BinaryNinja\` (`Qt6Core.dll`, etc.).
   - **Linux**: The extraction directory (`libQt6Core.so.6`, etc.).

**Sources**: [docs/about/open-source.md:82-98](), [README.md:39-39]()

## Build Toolchain Requirements

Native plugin development requires specific toolchains to maintain compatibility with the core.

| Platform | Required Toolchain |
|----------|-------------------|
| Windows | Visual Studio 2022 (v143) |
| macOS | Xcode 15 / Apple Clang |
| Linux | GCC 11.4+ |

**Sources**: [docs/dev/plugins.md:96-105]()

## Repository Structure

The `binaryninja-api` repository serves as the primary hub for open source integration.

| Path | Purpose |
|------|---------|
| `rust/` | Rust API bindings and `binaryninjacore-sys` [rust/Cargo.toml:1-22]() |
| `python/` | Python API bindings and examples [docs/dev/plugins.md:4-9]() |
| `ui/` | UI API headers and types [ui/pane.h:1-20]() |
| `vendor/` | Third-party source (e.g., `fmt`) [CMakeLists.txt:74-74]() |
| `stubs/` | Core stubs for building without a local BN install [CMakeLists.txt:56-61]() |

**Sources**: [CMakeLists.txt:20-76](), [rust/Cargo.toml:1-30](), [README.md:81-95]()

---

# Page: Language Bindings Overview

# Language Bindings Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [cmake/PythonBindings.cmake](cmake/PythonBindings.cmake)
- [demangle.cpp](demangle.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/warp/api/CMakeLists.txt](plugins/warp/api/CMakeLists.txt)
- [plugins/warp/api/python/CMakeLists.txt](plugins/warp/api/python/CMakeLists.txt)
- [plugins/warp/ui/CMakeLists.txt](plugins/warp/ui/CMakeLists.txt)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/demangle.py](python/demangle.py)
- [python/function.py](python/function.py)
- [python/generator.cpp](python/generator.cpp)
- [python/platform.py](python/platform.py)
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
- [view/kernelcache/api/python/CMakeLists.txt](view/kernelcache/api/python/CMakeLists.txt)
- [view/sharedcache/api/python/CMakeLists.txt](view/sharedcache/api/python/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Binary Ninja's language binding architecture and how the Python, Rust, and C++ APIs interface with the core analysis engine. It covers the fundamental patterns used across all language bindings, including reference counting, object lifetime management, and FFI (Foreign Function Interface) conventions.

For information about developing plugins using these APIs, see [Plugin Architecture](6.1). For UI-specific API usage, see [User Interface System](5). For the core analysis components these bindings expose, see [Core Analysis Engine](2).

## Multi-Layer Architecture

Binary Ninja employs a layered architecture where a stable C ABI (`binaryninjacore`) provides the foundation for higher-level language bindings. This design allows the core analysis engine to be implemented in C++ while providing safe, idiomatic APIs for Python, Rust, and C++ consumers.

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        PythonAPI["Python API<br/>binaryninja module<br/>ctypes-based"]
        CppAPI["C++ API<br/>binaryninjaapi.h<br/>RAII wrappers"]
        RustAPI["Rust API<br/>binaryninja crate<br/>bindgen + safe wrappers"]
    end
    
    subgraph "Core C API Layer"
        CoreAPI["Core C API<br/>binaryninjacore.h<br/>Stable ABI"]
        CoreFunctions["Core Functions<br/>BN* prefix<br/>Manual ref counting"]
        CoreTypes["Core Types<br/>BN* structs<br/>Opaque handles"]
    end
    
    subgraph "Analysis Engine"
        BinaryViewCore["BinaryView Engine"]
        FunctionAnalysis["Function Analysis"]
        TypeSystem["Type System"]
        ILEngine["IL Stack<br/>LLIL/MLIL/HLIL"]
    end
    
    PythonAPI --> CoreAPI
    CppAPI --> CoreAPI
    RustAPI --> CoreAPI
    
    CoreAPI --> CoreFunctions
    CoreAPI --> CoreTypes
    
    CoreFunctions --> BinaryViewCore
    CoreFunctions --> FunctionAnalysis
    CoreFunctions --> TypeSystem
    CoreFunctions --> ILEngine
```

**Architecture Layers**: Binary Ninja separates concerns through three distinct layers. The Analysis Engine implements core functionality in optimized C++. The Core C API layer provides a stable, version-controlled interface. Language-specific bindings translate between idiomatic language patterns and the C API.

Sources: [binaryninjacore.h:40-47](), [binaryninjaapi.h:31](), [python/__init__.py:30-31](), [rust/src/lib.rs:95-97]()

## Core C API (`binaryninjacore`)

The Core C API defines the contract between the analysis engine and language bindings. All functions use the `BN` prefix, and all types use opaque pointer handles for encapsulation.

### ABI Versioning

```mermaid
graph LR
    subgraph "Version Control"
        CurrentABI["BN_CURRENT_CORE_ABI_VERSION<br/>Version 172"]
        MinimumABI["BN_MINIMUM_CORE_ABI_VERSION<br/>Version 172"]
        PluginVersion["Plugin ABI Declaration<br/>BN_DECLARE_CORE_ABI_VERSION"]
    end
    
    subgraph "Version Check"
        LoadPlugin["Plugin Load Request"]
        CheckVersion["Check CorePluginABIVersion"]
        LoadSuccess["Load Success"]
        LoadFail["Load Failure"]
    end
    
    PluginVersion --> CheckVersion
    LoadPlugin --> CheckVersion
    CheckVersion -->|">= MIN_ABI"| LoadSuccess
    CheckVersion -->|"< MIN_ABI"| LoadFail
    
    CurrentABI -.defines.-> CheckVersion
    MinimumABI -.defines.-> CheckVersion
```

**ABI Stability**: The core maintains strict ABI versioning to ensure binary compatibility. Plugins declare their ABI version using `BN_DECLARE_CORE_ABI_VERSION` [binaryninjacore.h:189-197](), and the core validates this during load. The current and minimum versions are incremented when breaking changes occur.

Sources: [binaryninjacore.h:37-47](), [binaryninjacore.h:185-198]()

### Reference Counting Pattern

All core objects use manual reference counting through paired functions:

| Object Type | Add Reference | Release Reference |
|------------|---------------|-------------------|
| BinaryView | `BNNewViewReference` | `BNFreeView` |
| Function | `BNNewFunctionReference` | `BNFreeFunction` |
| Type | `BNNewTypeReference` | `BNFreeType` |
| Architecture | `BNNewArchitectureReference` | `BNFreeArchitecture` |

The core maintains an internal reference count for each object. When the count reaches zero, the object is destroyed. Language bindings must carefully balance reference acquisitions and releases to prevent leaks or use-after-free errors.

Sources: [binaryview.cpp:44](), [binaryview.cpp:77](), [function.cpp:202](), [function.cpp:214]()

### Core Type Conventions

```mermaid
graph TB
    subgraph "Opaque Handle Pattern"
        OpaqueType["typedef struct BNBinaryView BNBinaryView"]
        HandlePtr["BNBinaryView* handle"]
        CoreImpl["Internal C++ Implementation"]
    end
    
    subgraph "Data Structure Pattern"
        CoreStruct["typedef struct { ... } BNDataVariable"]
        FieldAccess["Direct field access"]
        CopySemantics["Value semantics"]
    end
    
    subgraph "Enumeration Pattern"
        EnumDef["BN_ENUM uint8_t TypeClass"]
        EnumValues["VoidTypeClass = 0<br/>IntegerTypeClass = 2<br/>..."]
    end
    
    OpaqueType --> HandlePtr
    HandlePtr -.maps to.-> CoreImpl
    
    CoreStruct --> FieldAccess
    CoreStruct --> CopySemantics
    
    EnumDef --> EnumValues
```

**Type System**: The C API uses three patterns for types: (1) Opaque handles for complex objects requiring memory management, (2) Plain structs for simple data aggregates like `BNDataVariable` [binaryview.cpp:109](), and (3) Explicitly-sized enums for cross-language compatibility via `BN_ENUM` [binaryninjacore.h:103-107]().

Sources: [binaryninjacore.h:103-116](), [binaryview.cpp:109-116]()

## C++ API (`binaryninjaapi`)

The C++ API wraps the core C API with RAII (Resource Acquisition Is Initialization) semantics and modern C++ idioms.

### Reference Counting Integration

```mermaid
graph TB
    subgraph "Ref Template Pattern"
        RefTemplate["template class Ref"]
        RefPtr["T* m_obj"]
        AddRefCall["m_obj->AddRef"]
        ReleaseCall["m_obj->Release"]
    end
    
    subgraph "CoreRefCountObject Pattern"
        CoreRefCount["template class CoreRefCountObject"]
        CorePtr["T* m_object"]
        RefCounter["atomic int m_refs"]
        RegisteredRef["bool m_registeredRef"]
    end
    
    subgraph "Reference Lifecycle"
        Constructor["Ref constructor"]
        Destructor["Ref destructor"]
        Assignment["Ref operator="]
    end
    
    RefTemplate --> RefPtr
    RefPtr --> AddRefCall
    RefPtr --> ReleaseCall
    
    CoreRefCount --> CorePtr
    CoreRefCount --> RefCounter
    CoreRefCount --> RegisteredRef
    
    Constructor --> AddRefCall
    Destructor --> ReleaseCall
    Assignment --> AddRefCall
    Assignment --> ReleaseCall
    
    AddRefCall -.calls.-> CoreRefCount
    ReleaseCall -.calls.-> CoreRefCount
```

**Smart Pointer Architecture**: The `Ref<T>` template [binaryninjaapi.h:243]() provides automatic reference counting through RAII. The `CoreRefCountObject` [binaryninjaapi.h:133-134]() base class coordinates between C++ reference counts and core API reference counts using `m_refs` [binaryninjaapi.h:148]().

Sources: [binaryninjaapi.h:130-196](), [binaryninjaapi.h:243-250]()

### Object Wrapper Example

The following diagram maps the `BinaryView` abstraction across layers:

```mermaid
graph LR
    subgraph "C++ API Usage"
        UserCode["Ref BinaryView bv = ..."]
        ViewMethod["bv->GetStart"]
        TypeQuery["bv->GetTypeByName"]
    end
    
    subgraph "C++ BinaryView Class"
        BVClass["class BinaryView : CoreRefCountObject"]
        BVHandle["BNBinaryView* m_object"]
        BVGetStart["uint64_t GetStart"]
        BVGetType["Ref Type GetTypeByName"]
    end
    
    subgraph "Core C API Calls"
        CoreGetStart["BNGetStartOffset"]
        CoreGetType["BNGetAnalysisTypeByName"]
        CoreNewRef["BNNewViewReference"]
        CoreFreeRef["BNFreeView"]
    end
    
    UserCode --> ViewMethod
    UserCode --> TypeQuery
    
    ViewMethod --> BVGetStart
    TypeQuery --> BVGetType
    
    BVClass --> BVHandle
    BVGetStart --> CoreGetStart
    BVGetType --> CoreGetType
    BVGetType --> CoreNewRef
    
    BVHandle -.stored in.-> BVClass
```

**Wrapper Pattern**: C++ classes like `BinaryView` store the core handle as `m_object` [binaryninjaapi.h:150]() and inherit from `CoreRefCountObject` to manage its lifetime. Methods translate between C++ types (like `Ref<Type>`) and core types, handling reference counting via `BNNewViewReference` [binaryview.cpp:44]().

Sources: [binaryview.cpp:41-54](), [binaryninjaapi.h:133-150]()

## Python API

The Python API uses `ctypes` to interface with the core C API, providing a Pythonic interface with automatic memory management.

### ctypes FFI Layer

```mermaid
graph TB
    subgraph "Python Space"
        PyBinaryView["class BinaryView"]
        PyHandle["self.handle"]
        PyMethod["def get_functions_at"]
        PyResult["List[Function]"]
    end
    
    subgraph "ctypes Bridge"
        CoreModule["import _binaryninjacore as core"]
        CFunc["core.BNGetAnalysisFunctionsForAddress"]
        CTypes["ctypes.POINTER"]
        Marshal["result marshalling"]
    end
    
    subgraph "Core C API"
        BNGetFuncs["BNGetAnalysisFunctionsForAddress"]
        BNNewFuncRef["BNNewFunctionReference"]
        BNFreeList["BNFreeFunctionList"]
    end
    
    PyMethod --> CFunc
    PyHandle -.passed to.-> CFunc
    CFunc --> BNGetFuncs
    
    BNGetFuncs --> BNNewFuncRef
    BNGetFuncs --> Marshal
    Marshal --> PyResult
    Marshal --> BNFreeList
```

**ctypes Integration**: The Python API imports `_binaryninjacore` [python/binaryview.py:43]() and uses `ctypes` [python/binaryview.py:26]() to call C functions. Python wrapper classes like `ReferenceSource` [python/binaryview.py:109-119]() convert core structs into Python objects.

Sources: [python/binaryview.py:43](), [python/binaryview.py:109-119](), [python/__init__.py:30-31]()

### Automatic Reference Management

Python wrappers manage core references during construction and destruction:

```python
class DisassemblySettings:
    def __init__(self, handle: Optional[core.BNDisassemblySettingsHandle] = None):
        if handle is None:
            self.handle = core.BNCreateDisassemblySettings()
        else:
            self.handle = handle

    def __del__(self):
        if core is not None:
            core.BNFreeDisassemblySettings(self.handle)
```

**Garbage Collection Integration**: The `__del__` method [python/function.py:108-110]() ensures that core references are released when the Python object is collected, preventing memory leaks in the core engine.

Sources: [python/function.py:102-110]()

## Rust API

The Rust API provides safe abstractions over the core C API using FFI bindings generated by `bindgen` and wrapped with safe Rust types.

### FFI and Safety Boundaries

```mermaid
graph TB
    subgraph "Safe Rust API"
        BinaryView["pub struct BinaryView"]
        BVHandle["handle: *mut BNBinaryView"]
        SafeMethod["pub fn load"]
    end
    
    subgraph "Unsafe FFI Wrapper"
        UnsafeCall["unsafe { BNLoadFilename }"]
        HandleValidation["handle.is_null check"]
    end
    
    subgraph "binaryninjacore-sys"
        SysBinding["pub unsafe extern C fn BNLoadFilename"]
    end
    
    SafeMethod --> UnsafeCall
    UnsafeCall --> SysBinding
    
    BVHandle -.stored in.-> BinaryView
```

**Safety Architecture**: The Rust API encapsulates `unsafe` core calls within safe methods like `load` [rust/src/lib.rs:116-118](). It uses `binaryninjacore-sys` [rust/src/lib.rs:96]() for raw C bindings.

Sources: [rust/src/lib.rs:96](), [rust/src/lib.rs:116-144]()

### Reference Counting with Ref

The Rust API uses a custom `Ref<T>` [rust/src/lib.rs:97]() smart pointer to manage reference counts of core objects.

```rust
pub fn load(file_path: impl AsRef<Path>) -> Option<Ref<BinaryView>> {
    // ...
    if handle.is_null() {
        None
    } else {
        Some(unsafe { BinaryView::ref_from_raw(handle) })
    }
}
```

**Ownership Model**: The `ref_from_raw` pattern [rust/src/lib.rs:142]() ensures that the Rust wrapper takes ownership of a core reference, delegating cleanup to Rust's `Drop` implementation (similar to `Ref` in C++).

Sources: [rust/src/lib.rs:116-144](), [rust/src/types.rs:98-100]()

### Type System Integration

The Rust API provides builders like `TypeBuilder` [rust/src/types.rs:83]() to construct complex types safely.

```rust
impl TypeBuilder {
    pub fn new(t: &Type) -> Self {
        unsafe { Self::from_raw(BNCreateTypeBuilderFromType(t.handle)) }
    }

    pub fn finalize(&self) -> Ref<Type> {
        unsafe { Type::ref_from_raw(BNFinalizeTypeBuilder(self.handle)) }
    }
}
```

**Builder Pattern**: Rust's `TypeBuilder` allows setting properties like `const` [rust/src/types.rs:114]() or `volatile` [rust/src/types.rs:120]() before finalizing into an immutable `Type` object [rust/src/types.rs:98-100]().

Sources: [rust/src/types.rs:83-100](), [rust/src/types.rs:114-124]()

## Cross-Language Integration Patterns

### Callback Mechanisms

Callbacks allow the core to invoke binding-specific code, such as analysis notifications.

```mermaid
graph LR
    subgraph "C++ Callback Dispatch"
        Notify["BinaryDataNotification"]
        StaticCB["FunctionAddedCallback"]
        Invoke["notify->OnAnalysisFunctionAdded"]
    end
    
    subgraph "Core C API"
        BNNotify["BNBinaryDataNotification struct"]
        CoreTrigger["Core event: function added"]
    end
    
    subgraph "Python/Rust Implementation"
        LangNotify["Language-specific listener"]
    end
    
    CoreTrigger --> StaticCB
    StaticCB --> Invoke
    Invoke --> LangNotify
```

**Callback Architecture**: C++ static methods like `FunctionAddedCallback` [binaryview.cpp:73]() act as the entry point for the core. They wrap the core `BNFunction*` into a high-level `Ref<Function>` [binaryview.cpp:77]() before dispatching to the actual notification object.

Sources: [binaryview.cpp:41-106](), [python/binaryview.py:165-204]()

### String and Identifier Conversions

Each binding provides utilities for mapping between language-specific types and core identifiers.

| Pattern | C++ | Python | Rust |
|---------|-----|--------|------|
| Variable ID | `Variable::ToIdentifier` [function.cpp:32]() | `BNToVariableIdentifier` | `Variable` struct |
| Qualified Name | `QualifiedName` [type.cpp:298]() | `QualifiedName` [python/types.py:91]() | `QualifiedName` [rust/src/types.rs:71]() |
| String | `BNAllocString` | `ctypes.c_char_p` | `BnString` [rust/src/string.rs:103]() |

Sources: [function.cpp:32-41](), [python/types.py:91-107](), [rust/src/string.rs:103]()

## Version Compatibility

All language bindings track the core ABI version to ensure compatibility:

| Binding | Version Mechanism |
|---------|------------------|
| C++ | `BN_CURRENT_CORE_ABI_VERSION` (172) [binaryninjacore.h:40]() |
| Python | `core.BNGetVersionString()` [python/__init__.py:31]() |
| Rust | `binaryninjacore-sys` crate [rust/src/lib.rs:96]() |

Sources: [binaryninjacore.h:40-47](), [python/__init__.py:31](), [rust/src/lib.rs:96]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [binaryviewtype.cpp](binaryviewtype.cpp)
- [database.cpp](database.cpp)
- [filemetadata.cpp](filemetadata.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/database.py](python/database.py)
- [python/filemetadata.py](python/filemetadata.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [python/undo.py](python/undo.py)
- [transform.cpp](transform.cpp)
- [type.cpp](type.cpp)
- [ui/filecontext.h](ui/filecontext.h)
- [ui/historyview.h](ui/historyview.h)
- [ui/notificationsdispatcher.h](ui/notificationsdispatcher.h)
- [undoaction.cpp](undoaction.cpp)
- [user.cpp](user.cpp)

</details>



The Core Analysis Engine is Binary Ninja's central analysis subsystem responsible for loading binary files, discovering and analyzing functions, managing types and symbols, and providing multi-level intermediate language (IL) representations. This engine orchestrates the transformation of raw binary data into semantically meaningful program structures through progressive abstraction and analysis phases.

For information about binary format parsing and BinaryView creation, see [Binary Format Support](#4). For UI presentation of analysis results, see [User Interface System](#5). For workflow customization and analysis pipeline extension, see [Plugin and Extension System](#6).

## Architecture Overview

The Core Analysis Engine is structured around several interconnected subsystems that work together to perform binary analysis:

```mermaid
graph TB
    subgraph "Data Layer"
        BinaryView["BinaryView"]
        FileMetadata["FileMetadata"]
        Segment["Segment"]
        Section["Section"]
    end
    
    subgraph "Function Analysis"
        Function["Function"]
        BasicBlock["BasicBlock"]
        FunctionGraph["Function Graph Types"]
    end
    
    subgraph "IL Stack"
        LLIL["LowLevelILFunction"]
        MLIL["MediumLevelILFunction"]
        HLIL["HighLevelILFunction"]
    end
    
    subgraph "Type System"
        Type["Type"]
        TypeBuilder["TypeBuilder"]
        Structure["Structure"]
        Enumeration["Enumeration"]
        NamedTypeReference["NamedTypeReference"]
    end
    
    subgraph "Symbol Management"
        Symbol["Symbol"]
        SymbolQueue["Symbol Queue"]
        DataVariable["DataVariable"]
    end
    
    subgraph "Architecture Integration"
        Architecture["Architecture"]
        Platform["Platform"]
        CallingConvention["CallingConvention"]
    end
    
    subgraph "Notification System"
        BinaryDataNotification["BinaryDataNotification"]
        AnalysisCompletionEvent["AnalysisCompletionEvent"]
    end
    
    BinaryView --> Segment
    BinaryView --> Section
    BinaryView --> Function
    BinaryView --> Symbol
    BinaryView --> DataVariable
    BinaryView --> Type
    
    Function --> BasicBlock
    Function --> LLIL
    Function --> FunctionGraph
    LLIL --> MLIL
    MLIL --> HLIL
    
    Function --> Architecture
    Function --> Platform
    Platform --> CallingConvention
    
    Type --> Structure
    Type --> Enumeration
    Type --> NamedTypeReference
    
    BinaryView --> BinaryDataNotification
    Function --> AnalysisCompletionEvent
```

**Sources:** [binaryninjaapi.h:8082-8233](), [python/binaryview.py:95-665](), [python/function.py:28-83]()

## BinaryView: The Core Abstraction

`BinaryView` is the foundational abstraction representing a view of binary data with associated analysis information. Multiple views can be layered on the same underlying data, with each view providing different interpretations (e.g., Raw, ELF, PE, Mach-O).

### Key Components

| Component | Purpose | Core Class |
|-----------|---------|------------|
| Raw Data Access | Read/write binary content | `BinaryView::Read()`, `BinaryView::Write()` |
| Segments | Virtual memory regions with permissions | `Segment` |
| Sections | Named regions within segments | `Section` |
| Functions | Discovered executable code | `Function` collection |
| Data Variables | Typed data locations | `DataVariable` |
| Symbols | Named addresses | `Symbol` |
| Type Container | Type definitions and references | `TypeContainer` |

```mermaid
graph LR
    subgraph "BinaryView Hierarchy"
        RawView["Raw BinaryView<br/>Direct file data"]
        ELFView["ELF BinaryView<br/>ELF-specific analysis"]
        TypedView["Typed Data View<br/>Architecture-specific"]
    end
    
    subgraph "Data Organization"
        FileMetadata["FileMetadata<br/>file context"]
        Segments["Segments<br/>virtual address ranges"]
        Sections["Sections<br/>named regions"]
    end
    
    subgraph "Analysis Results"
        Functions["Functions<br/>discovered code"]
        DataVars["DataVariables<br/>typed data"]
        Symbols["Symbols<br/>named locations"]
        Types["Type Definitions"]
    end
    
    RawView --> ELFView
    ELFView --> TypedView
    
    TypedView --> FileMetadata
    TypedView --> Segments
    TypedView --> Sections
    TypedView --> Functions
    TypedView --> DataVars
    TypedView --> Symbols
    TypedView --> Types
```

The `BinaryView` class provides methods for:
- **Data Access**: `read()`, `write()`, `insert()`, `remove()` for manipulating binary content [python/binaryview.py:1010-1120]()
- **Analysis Management**: `update_analysis()`, `update_analysis_and_wait()`, `abort_analysis()` [python/binaryview.py:2900-2950]()
- **Query Operations**: `get_functions_at()`, `get_data_var_at()`, `get_symbol_at()` [python/binaryview.py:1400-1550]()
- **Metadata Access**: `start`, `end`, `length`, `entry_point`, `arch`, `platform` [python/binaryview.py:700-850]()

**Sources:** [python/binaryview.py:667-2700](), [binaryview.cpp:1-424](), [binaryninjaapi.h:8234-9943]()

## Function Discovery and Analysis

Function analysis is performed in multiple phases, progressively building understanding of the function's behavior:

### Three-Phase Analysis

```mermaid
graph TB
    subgraph "Phase 1: Basic Discovery"
        Entry["Entry Point<br/>or Call Target"]
        Disassemble["Disassemble Instructions"]
        BuildCFG["Build Control Flow Graph"]
        BasicIL["Generate Basic LLIL"]
    end
    
    subgraph "Phase 2: Data Flow"
        StackAnalysis["Stack Variable Analysis"]
        RegisterAnalysis["Register Value Tracking"]
        LiftMLIL["Lift to MLIL"]
        SSAForm["Convert to SSA"]
    end
    
    subgraph "Phase 3: High-Level"
        TypeInference["Type Inference"]
        VariableRecovery["Variable Recovery"]
        DecompileHLIL["Decompile to HLIL"]
        PseudoC["Generate Pseudo C"]
    end
    
    Entry --> Disassemble
    Disassemble --> BuildCFG
    BuildCFG --> BasicIL
    
    BasicIL --> StackAnalysis
    StackAnalysis --> RegisterAnalysis
    RegisterAnalysis --> LiftMLIL
    LiftMLIL --> SSAForm
    
    SSAForm --> TypeInference
    TypeInference --> VariableRecovery
    VariableRecovery --> DecompileHLIL
    DecompileHLIL --> PseudoC
```

The `Function` class tracks analysis state through:
- **Analysis State**: `analysis_state` property returning `AnalysisState` enum [python/binaryview.py:45-49]()
- **Analysis Skip Reason**: `analysis_skip_reason` for functions not analyzed [python/function.py:29-33]()
- **Update Requests**: `request_advanced_analysis_data()` for on-demand deeper analysis [function.cpp:189-191]()

### Key Function Properties

| Property | Type | Purpose |
|----------|------|---------|
| `start` | `int` | Function entry address [function.cpp:218-221]() |
| `symbol` | `Symbol` | Associated symbol [function.cpp:224-227]() |
| `arch` | `Architecture` | Target architecture [function.cpp:212-215]() |
| `platform` | `Platform` | Target platform [function.cpp:206-209]() |
| `function_type` | `Type` | Function signature with calling convention [python/function.py:36-46]() |
| `basic_blocks` | `BasicBlockList` | Control flow graph nodes [function.cpp:278-288]() |
| `llil` | `LowLevelILFunction` | Low-level IL representation [python/function.py:38-40]() |
| `mlil` | `MediumLevelILFunction` | Medium-level IL representation [python/function.py:39-41]() |
| `hlil` | `HighLevelILFunction` | High-level IL representation [python/function.py:40-42]() |

**Sources:** [python/function.py:28-83](), [function.cpp:186-288](), [binaryninjaapi.h:8082-8233]()

## Multi-Level IL Stack

Binary Ninja's IL system provides progressive abstraction through four levels, each suitable for different analysis tasks.

### IL Level Characteristics

```mermaid
graph TB
    subgraph "Assembly"
        Disasm["Disassembly<br/>Architecture-specific instructions"]
    end
    
    subgraph "LLIL - Low-Level IL"
        LLILBase["Register-based operations<br/>Lifted from assembly"]
        LLILLifted["Lifted IL<br/>Flag semantics resolved"]
        LLILSSA["LLIL SSA<br/>Single static assignment form"]
    end
    
    subgraph "MLIL - Medium-Level IL"
        MLILBase["Variable-based operations<br/>Stack variables recovered"]
        MLILSSA["MLIL SSA<br/>Data flow optimized"]
    end
    
    subgraph "HLIL - High-Level IL"
        HLILBase["Structured control flow<br/>if/while/for loops"]
        HLILSSA["HLIL SSA<br/>Complete data flow"]
    end
    
    Disasm --> LLILBase
    LLILBase --> LLILLifted
    LLILLifted --> LLILSSA
    
    LLILSSA --> MLILBase
    MLILBase --> MLILSSA
    
    MLILSSA --> HLILBase
    HLILBase --> HLILSSA
```

### IL Instruction Access Patterns

Each IL level provides instruction access through indexed properties. For example, `ReferenceSource` allows navigating from a binary address to specific IL instructions [python/binaryview.py:122-163]().

### IL Operations

| IL Level | Header Definition | Example Operations |
|----------|-------------------|-------------------|
| LLIL | `lowlevelil.h` | `LLIL_SET_REG`, `LLIL_LOAD`, `LLIL_ADD` [binaryninjacore.h:131-133]() |
| MLIL | `mediumlevelil.h` | `MLIL_SET_VAR`, `MLIL_LOAD`, `MLIL_CALL` |
| HLIL | `highlevelil.h` | `HLIL_ASSIGN`, `HLIL_DEREF`, `HLIL_WHILE` |

**Sources:** [python/binaryview.py:122-163](), [binaryninjacore.h:131-140](), [python/function.py:151-182]()

## Type System Integration

The type system provides semantic information about data structures and function signatures throughout the analysis process.

### Type Classes and Structures

| Type Class | Purpose | Core Definition |
|------------|---------|----------------|
| `QualifiedName` | Scoped names (e.g. `std::string`) | [python/types.py:91-204]() |
| `Type` | Immutable type definition | [python/types.py:45-55]() |
| `Structure` | struct/union definitions | [python/types.py:52-53]() |
| `Enumeration` | enum definitions | [python/types.py:53-54]() |
| `NamedTypeReference` | Forward references/Typedefs | [python/types.py:30-32]() |

### Type Confidence

All type assignments carry confidence values [binaryninjacore.h:165-170]():
- `BN_FULL_CONFIDENCE` (255): Explicitly user-defined
- `BN_DEFAULT_CONFIDENCE` (96): Default confidence level
- `BN_HEURISTIC_CONFIDENCE` (192): Analysis heuristics
- `BN_DEBUGINFO_CONFIDENCE` (200): From debug information

**Sources:** [python/types.py:28-60](), [type.cpp:298-320](), [binaryninjacore.h:165-170]()

## Symbol Management

Symbols provide named references to addresses throughout the binary.

### Symbol Types and Binding

Symbols are categorized by `SymbolType` (e.g., `FunctionSymbol`, `DataSymbol`, `ImportAddressSymbol`) [python/binaryview.py:46-48](). They also carry binding information (`LocalBinding`, `GlobalBinding`, `WeakBinding`) [function.cpp:235-236]().

### Symbol API Operations

The `BinaryView` class provides symbol management through methods like `define_auto_symbol` and `define_user_symbol` [python/binaryview.py:1500-1800](). Symbols are often processed in batches using a `SymbolQueue` for efficiency [binaryview.cpp:30-39]().

**Sources:** [python/binaryview.py:45-50](), [function.cpp:224-237](), [binaryview.cpp:30-39]()

## Notification System

The notification system enables reactive updates to analysis changes through `BinaryDataNotification` [binaryview.cpp:41-180]().

### Notification Types

| Category | Callback Examples |
|----------|-------------------|
| Data | `OnBinaryDataWritten`, `OnBinaryDataInserted` [binaryview.cpp:49-62]() |
| Functions | `OnAnalysisFunctionAdded`, `OnAnalysisFunctionUpdated` [binaryview.cpp:73-98]() |
| Variables | `OnDataVariableAdded`, `OnDataVariableUpdated` [binaryview.cpp:109-136]() |
| Tags | `OnTagAdded`, `OnTagUpdated` [binaryview.cpp:156-178]() |

**Sources:** [python/binaryview.py:165-204](), [binaryview.cpp:41-180](), [binaryninjaapi.h:1955-2054]()

## Core Reference Counting

All core analysis objects use reference counting for memory management to ensure safety across C++, Python, and Rust boundaries.

### Reference Counting Classes

| Class | Purpose | Usage |
|-------|---------|-------|
| `RefCountObject` | Pure C++ objects | [binaryninjaapi.h:110-127]() |
| `CoreRefCountObject<T>` | Core objects with API wrappers | [binaryninjaapi.h:133-199]() |
| `Ref<T>` | Smart pointer template | [binaryninjaapi.h:243-255]() |

**Sources:** [binaryninjaapi.h:107-427](), [python/binaryview.py:667-700]()

## Integration with Architecture Layer

The Core Analysis Engine integrates tightly with architecture plugins to perform disassembly and lifting.

### Basic Block Analysis Context

The engine passes a `BasicBlockAnalysisContext` to architecture plugins during function discovery [python/architecture.py:72-100](). This context contains:
- `indirect_branches`: List of resolved indirect branch targets [python/architecture.py:105-114]()
- `direct_code_references`: Mapping of targets to their source locations [python/architecture.py:132-139]()
- `halted_disassembly_addresses`: Locations where disassembly should stop [python/architecture.py:148-154]()

**Sources:** [python/architecture.py:72-165](), [architecture.cpp:207-220](), [python/basicblock.py:35-78]()

---

# Page: BinaryView and Data Model

# BinaryView and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basedetection.py](python/basedetection.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/examples/raw_binary_base_detection.py](python/examples/raw_binary_base_detection.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [rust/src/architecture.rs](rust/src/architecture.rs)
- [rust/src/binary_view.rs](rust/src/binary_view.rs)
- [rust/src/binary_view/memory_map.rs](rust/src/binary_view/memory_map.rs)
- [rust/src/debuginfo.rs](rust/src/debuginfo.rs)
- [rust/src/file_accessor.rs](rust/src/file_accessor.rs)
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
- [rust/tests/file_accessor.rs](rust/tests/file_accessor.rs)
- [type.cpp](type.cpp)

</details>



This document describes the `BinaryView` class, which serves as the central data model in Binary Ninja. It provides the interface for accessing and manipulating binary data, managing memory organization through segments and sections, maintaining symbols and data variables, and propagating changes through a notification system.

For information about binary file format parsing and view creation, see [Binary View Types](#4.1). For function analysis built on top of BinaryView, see [Function Analysis](#2.2). For type system integration, see [Type System](#2.3).

## BinaryView Core Architecture

The `BinaryView` class is the primary abstraction for representing binary files and their analysis data. Every binary opened in Binary Ninja is accessed through one or more `BinaryView` objects organized in a parent-child hierarchy.

### Class Hierarchy and View Relationships

```mermaid
graph TB
    FileMetadata["FileMetadata<br/>(file ownership)"]
    RawView["Raw BinaryView<br/>(direct file access)"]
    MappedView["Mapped BinaryView<br/>(segments/sections)"]
    ELFView["ELF BinaryView"]
    PEView["PE BinaryView"]
    MachOView["Mach-O BinaryView"]
    
    FileMetadata -->|"owns"| RawView
    RawView -->|"parent of"| MappedView
    MappedView -->|"parent of"| ELFView
    MappedView -->|"parent of"| PEView
    MappedView -->|"parent of"| MachOView
    
    RawView -.->|"read/write"| FileData["Raw File Data"]
    MappedView -.->|"virtual addressing"| VirtualMemory["Virtual Memory Space"]
    ELFView -.->|"format-specific"| ELFStructures["ELF Structures"]
    PEView -.->|"format-specific"| PEStructures["PE Structures"]
    MachOView -.->|"format-specific"| MachOStructures["MachO Structures"]
```

**BinaryView Parent-Child Relationships**

Sources: [python/binaryview.py:851-1042](), [binaryview.cpp:1-50]()

Each `BinaryView` can have a parent view from which it inherits data. This hierarchy allows specialized views to layer analysis on top of simpler representations:

- **Raw view**: Direct byte-level access to the file.
- **Mapped view**: Adds segment/section mapping and virtual addressing.
- **Format-specific views** (ELF, PE, Mach-O): Add format-specific parsing and metadata.

The `BinaryView` class manages several critical data structures:

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| Segments | Virtual memory regions | `add_auto_segment()`, `get_segments()` |
| Sections | Organizational/semantic regions | `add_auto_section()`, `get_sections()` |
| Symbols | Named addresses | `define_auto_symbol()`, `get_symbols()` |
| Functions | Code analysis units | `add_function()`, `get_functions()` |
| Data Variables | Typed data locations | `define_data_var()`, `get_data_vars()` |
| Types | Type definitions | `define_type()`, `get_types()` |

Sources: [python/binaryview.py:1043-1400](), [binaryninjacore.h:216-240]()

### Data Access Model

```mermaid
graph LR
    Client["API Client<br/>(Python/Rust/C++)"]
    
    subgraph "BinaryView Read/Write Operations"
        Read["BNReadViewBuffer<br/>read(addr, len)"]
        Write["BNWriteViewBuffer<br/>write(addr, data)"]
    end
    
    subgraph "Address Translation"
        Virtual["Virtual Address"]
        FileOffset["File Offset"]
        SegmentMap["BNSegment"]
    end
    
    subgraph "Parent Chain"
        CurrentView["BNBinaryView"]
        ParentView["BNGetParentView"]
        RawData["Raw File Data"]
    end
    
    Client --> Read
    Client --> Write
    
    Read --> Virtual
    Write --> Virtual
    
    Virtual --> SegmentMap
    SegmentMap --> FileOffset
    
    FileOffset --> CurrentView
    CurrentView -->|"delegates"| ParentView
    ParentView --> RawData
```

**BinaryView Data Access Path**

Sources: [python/binaryview.py:2143-2270](), [binaryview.cpp:600-750]()

The `BinaryView` class provides fundamental data access operations:

- `read(addr: int, length: int) -> bytes`: Read data at virtual address.
- `write(addr: int, data: bytes) -> int`: Write data at virtual address.
- `read_pointer(addr: int) -> int`: Read architecture-sized pointer.
- `get_modification(addr: int) -> ModificationStatus`: Check if address was modified.

Each read/write operation involves address translation via segment mapping and potential parent delegation.

Sources: [python/binaryview.py:2143-2270](), [binaryview.cpp:600-750]()

## Memory Organization

Binary Ninja organizes binary data using two overlapping abstractions: segments and sections.

### Segments

Segments define contiguous regions of virtual memory with associated permissions and backing data. They are the primary mechanism for mapping file contents to virtual address space.

```mermaid
graph TB
    subgraph "Segment Structure"
        SegmentStart["start: uint64"]
        SegmentLength["length: uint64"]
        DataOffset["data_offset: uint64"]
        DataLength["data_length: uint64"]
        Flags["flags: BNSegmentFlag"]
    end
    
    subgraph "Virtual Memory"
        VirtAddr["Virtual Address Space"]
        TextSeg["Text Segment<br/>0x400000-0x401000"]
    end
    
    subgraph "File Layout"
        FileData["Raw File Bytes"]
        TextFile["File 0x1000-0x2000"]
    end
    
    SegmentStart --> VirtAddr
    DataOffset --> TextFile
    TextFile --> TextSeg
```

**Segment Memory Mapping**

Sources: [python/binaryview.py:5131-5300](), [binaryninjacore.h:3200-3250]()

The `Segment` class defines a memory region with attributes including `start`, `length`, `data_offset`, `data_length`, and `flags`.

Key segment operations:
- `add_auto_segment(start, length, data_offset, data_length, flags)`: Adds a segment.
- `get_segment_at(addr)`: Retrieves the segment containing the specified address.

Sources: [python/binaryview.py:5131-5300](), [binaryview.cpp:1800-1950]()

### Sections

Sections provide semantic and organizational grouping of memory regions, often corresponding to sections in the binary file format (e.g., `.text`, `.data`).

The `Section` class attributes:
- `name`: Section name.
- `semantics`: Semantic meaning (e.g., `ReadOnlyCodeSectionSemantics`).

Sources: [python/binaryview.py:5302-5450](), [binaryninjacore.h:3250-3300]()

## Symbols and Names

Symbols associate human-readable names with addresses. Binary Ninja maintains both automatically discovered symbols and user-defined symbols.

### Symbol Types and Organization

```mermaid
graph TB
    subgraph "Symbol Types"
        FuncSym["FunctionSymbol"]
        DataSym["DataSymbol"]
        ImportSym["ImportAddressSymbol"]
    end
    
    subgraph "Symbol Properties"
        Address["BNGetSymbolAddress"]
        Name["BNGetSymbolRawName"]
        Namespace["BNGetSymbolNamespace"]
        Type["BNGetSymbolType"]
    end
    
    FuncSym --> Address
    DataSym --> Address
    ImportSym --> Address
```

**Symbol Organization**

Sources: [python/types.py:91-205](), [python/binaryview.py:4200-4600]()

The `Symbol` class represents a named location with properties like `address`, `name`, `type`, and `namespace`.

Sources: [python/binaryview.py:4200-4600](), [binaryview.cpp:180-220]()

## Data Variables

Data variables associate type information with data addresses.

### DataVariable Structure

The `DataVariable` class represents typed data at an address.
- `address`: Virtual address.
- `type`: The `Type` object associated with the variable.

Sources: [python/binaryview.py:831-920](), [binaryview.cpp:109-136]()

## Notification System

The notification system enables decoupled communication between the core and UI/plugin components.

### Notification Architecture

```mermaid
graph TB
    subgraph "Event Sources"
        AnalysisEngine["Analysis Engine"]
        UserEdit["User Edits"]
    end
    
    subgraph "Notification Dispatcher"
        NotifHandle["BNBinaryDataNotification"]
        CallbackQueue["Callback Queue"]
    end
    
    subgraph "Listeners"
        UIListener["UI Components"]
        PluginListener["Plugin Listeners"]
    end
    
    AnalysisEngine --> NotifHandle
    UserEdit --> NotifHandle
    NotifHandle --> CallbackQueue
    CallbackQueue --> UIListener
    CallbackQueue --> PluginListener
```

**Notification Flow**

Sources: [python/binaryview.py:244-469](), [binaryview.cpp:41-580]()

### BinaryDataNotification Interface

The `BinaryDataNotification` class defines callback methods like `function_added`, `symbol_added`, and `data_written`.

Sources: [python/binaryview.py:244-469](), [binaryview.cpp:41-580]()

## Key API Classes Summary

| Class | File | Purpose |
|-------|------|---------|
| `BinaryView` | [python/binaryview.py:851-5600]() | Main binary data interface |
| `Segment` | [python/binaryview.py:5131-5300]() | Virtual memory region |
| `Section` | [python/binaryview.py:5302-5450]() | Semantic memory region |
| `Symbol` | [python/types.py:5800-6100]() | Named address |
| `DataVariable` | [python/binaryview.py:831-920]() | Typed data location |
| `BinaryDataNotification` | [python/binaryview.py:244-469]() | Event listener interface |

Sources: [python/binaryview.py:1-6000](), [binaryninjacore.h:216-3500]()

---

# Page: Function Analysis

# Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/msp430/src/architecture.rs](arch/msp430/src/architecture.rs)
- [arch/msp430/src/lift.rs](arch/msp430/src/lift.rs)
- [arch/riscv/disasm/src/lib.rs](arch/riscv/disasm/src/lib.rs)
- [arch/riscv/src/lib.rs](arch/riscv/src/lib.rs)
- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [callingconvention.cpp](callingconvention.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/pdb-ng/src/parser.rs](plugins/pdb-ng/src/parser.rs)
- [plugins/pdb-ng/src/struct_grouper.rs](plugins/pdb-ng/src/struct_grouper.rs)
- [plugins/pdb-ng/src/symbol_parser.rs](plugins/pdb-ng/src/symbol_parser.rs)
- [plugins/pdb-ng/src/type_parser.rs](plugins/pdb-ng/src/type_parser.rs)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/callingconvention.py](python/callingconvention.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [python/variable.py](python/variable.py)
- [rust/src/architecture.rs](rust/src/architecture.rs)
- [rust/src/binary_view.rs](rust/src/binary_view.rs)
- [rust/src/calling_convention.rs](rust/src/calling_convention.rs)
- [rust/src/debuginfo.rs](rust/src/debuginfo.rs)
- [rust/src/ffi.rs](rust/src/ffi.rs)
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
- [rust/tests/debug_info.rs](rust/tests/debug_info.rs)
- [type.cpp](type.cpp)

</details>



## Purpose and Scope

This document describes the function analysis subsystem in Binary Ninja, covering function discovery mechanisms, control flow graph construction, and basic block structures. Functions represent executable code units within a binary and serve as the primary organizational construct for analysis.

For information about the data model containing functions, see [BinaryView and Data Model](2.1). For details about the intermediate language representations generated during function analysis, see [IL Architecture](3.1). For type inference and function signatures, see [Type System](2.3).

## Function Discovery

Binary Ninja discovers functions through multiple mechanisms, creating both auto-defined and user-defined function objects. The discovery process is integrated with the `BinaryView` analysis workflow system.

### Entry Point Analysis

Functions are discovered starting from defined entry points. The `BinaryView` maintains entry points that seed the function discovery process.

**Entry Point Flow Diagram**

```mermaid
graph TD
    BV["BinaryView (python/binaryview.py)"]
    EP["add_entry_point_for_analysis (BNAddEntryPointForAnalysis)"]
    Queue["Analysis Queue"]
    AFD["Auto Function Discovery"]
    AF["add_function (BNAddFunctionForAnalysis)"]
    UF["create_user_function (BNCreateUserFunction)"]
    FuncObj["Function object (python/function.py)"]
    
    BV --> EP
    BV --> UF
    EP --> Queue
    Queue --> AFD
    AFD --> AF
    AF --> FuncObj
    UF --> FuncObj
```

**Entry Point Sources:**
- Binary format loaders (ELF `e_entry`, PE `AddressOfEntryPoint`, Mach-O `LC_MAIN`)
- Export symbols with `FunctionSymbol` type
- User-defined via `add_entry_point_for_analysis(arch, addr)`
- Indirect calls and jump table targets discovered during analysis

Sources: [python/binaryview.py:2460-2519](), [binaryview.cpp:1750-1850]()

### Function Creation Methods

The `BinaryView` provides several methods for creating functions:

| Method | API Path | Confidence | Purpose |
|--------|----------|-----------|---------|
| `add_function(arch, addr)` | `BNAddFunctionForAnalysis` | Variable | Auto-discovered functions |
| `create_user_function(arch, addr)` | `BNCreateUserFunction` | Full | User-defined functions |
| `add_entry_point_for_analysis(arch, addr)` | `BNAddEntryPointForAnalysis` | Variable | Seed function discovery |

**Function Creation Flow**

```mermaid
graph LR
    subgraph "Python API"
        BV["BinaryView"]
        Method["add_function / create_user_function"]
    end
    
    subgraph "Core API"
        Core["BNAddFunctionForAnalysis / BNCreateUserFunction"]
        Analysis["Analysis System"]
    end
    
    subgraph "Function Object"
        Handle["BNFunction*"]
        PyFunc["Function(BNFunctionHandle)"]
        Store["view._view.functions cache"]
    end
    
    BV --> Method
    Method --> Core
    Core --> Analysis
    Analysis --> Handle
    Handle --> PyFunc
    PyFunc --> Store
```

The distinction between auto and user functions affects analysis behavior:
- **Auto functions** can be removed by subsequent analysis if determined invalid.
- **User functions** persist and override auto-analysis decisions.
- User functions have `was_automatically_discovered() == False`.

Sources: [python/binaryview.py:4463-4550](), [python/function.py:216-220](), [function.cpp:162-180]()

### Three-Phase Function Analysis

Binary Ninja performs function analysis in three distinct phases, controlled by the `Workflow` system:

**Phase 1: Basic Block Analysis**
- Disassemble instructions starting from entry point.
- Identify branch targets via `Architecture.get_instruction_info`.
- Build control flow graph (CFG) with `BasicBlock` objects.
- Detect indirect branches and unresolved calls.

**Phase 2: Low-Level IL Generation**
- Lift each instruction to LLIL via `Architecture.get_instruction_low_level_il`.
- Perform LLIL optimizations and SSA conversion.
- Identify call sites and stack adjustment.

**Phase 3: Higher-Level IL Translation**
- Translate LLIL to MLIL (variable-based representation).
- Generate HLIL (decompiled representation).
- Perform type analysis and propagation.

Sources: [python/function.py:1730-1850](), [python/workflow.py:100-400]()

## Function Representation

### Core Function Object

The `Function` class (defined in [python/function.py:415-500]()) wraps a core `BNFunction*` handle and provides access to all function analysis data. It inherits from no base class but uses the `_FunctionAssociatedDataStore` mixin for session data.

**Function Class Structure**

```mermaid
graph TB
    subgraph "Function Class (python/function.py)"
        F["Function"]
        Init["__init__(view, handle)"]
        Handle["handle: BNFunctionHandle"]
        View["_view: BinaryView"]
        Cache["_arch, _platform: cached"]
        Counter["_advanced_analysis_requests: int"]
    end
    
    subgraph "Core Properties"
        Start["start: core.BNGetFunctionStart"]
        Arch["arch: core.BNGetFunctionArchitecture"]
        Platform["platform: core.BNGetFunctionPlatform"]
        Symbol["symbol: core.BNGetFunctionSymbol"]
    end
    
    subgraph "IL Access"
        LLIL["low_level_il: LowLevelILFunction"]
        MLIL["medium_level_il: MediumLevelILFunction"]
        HLIL["high_level_il: HighLevelILFunction"]
        Lifted["lifted_il: LowLevelILFunction"]
    end
    
    subgraph "Control Flow"
        BB["basic_blocks: BasicBlockList"]
        BBMethod["_basic_block_list()"]
        BBCore["core.BNGetFunctionBasicBlockList"]
    end
    
    F --> Init
    Init --> Handle
    Init --> View
    F --> Start & Arch & Platform & Symbol
    F --> LLIL & MLIL & HLIL & Lifted
    F --> BB
    BB --> BBMethod
    BBMethod --> BBCore
```

**Key Function Properties:**

| Property | Implementation | Type | Mutability |
|----------|---------------|------|------------|
| `start` | `BNGetFunctionStart(handle)` | int | Read-only |
| `arch` | `BNGetFunctionArchitecture(handle)` | `Architecture` | Read-only |
| `platform` | `BNGetFunctionPlatform(handle)` | `Platform` | Read-only |
| `symbol` | `BNGetFunctionSymbol(handle)` | `Symbol` | Read-only |
| `name` | `symbol.name` | str | Writable via symbol |
| `view` | Stored in `_view` | `BinaryView` | Read-only |
| `basic_blocks` | `BasicBlockList(self)` | List[`BasicBlock`] | Read-only |
| `low_level_il` | `LowLevelILFunction(...)` | `LowLevelILFunction` | Read-only |
| `medium_level_il` | `MediumLevelILFunction(...)` | `MediumLevelILFunction` | Read-only |
| `high_level_il` | `HighLevelILFunction(...)` | `HighLevelILFunction` | Read-only |

Sources: [python/function.py:415-565](), [function.cpp:162-250](), [binaryninjaapi.h:2500-2800]()

### Function Lifecycle and Analysis States

Functions progress through distinct analysis states tracked by the `AnalysisState` enum. The workflow system coordinates state transitions.

**AnalysisState Values** (from `enums.AnalysisState`):

| State | Value | Meaning |
|-------|-------|---------|
| `InitialState` | 0 | Function just created, not yet queued |
| `HoldState` | 1 | Analysis paused by user or system |
| `DisassembleState` | 2 | Disassembling instructions, building CFG |
| `AnalyzeState` | 3 | Performing IL generation and type analysis |
| `UpdateState` | 4 | Function modified, needs re-analysis |
| `IdleState` | 5 | Analysis complete and up-to-date |

Sources: [python/function.py:1550-1620](), [python/enums.py:45-60](), [binaryninjacore.h:1100-1150]()

## Control Flow Analysis

### Basic Block Structure

Functions are decomposed into basic blocks - sequences of instructions with single entry and exit points. The `BasicBlock` class represents these fundamental units of control flow.

```mermaid
graph TD
    subgraph "BasicBlock Components"
        BB["BasicBlock (python/basicblock.py)"]
        Props["Properties"]
        Edges["Edge Information"]
        Instr["Instructions"]
        Dom["Dominance"]
        
        BB --> Props
        BB --> Edges
        BB --> Instr
        BB --> Dom
    end
    
    subgraph "Block Properties"
        Props --> start["start: address"]
        Props --> end["end: address"]
        Props --> length["length: size"]
        Props --> idx["index: int"]
        Props --> func["function: Function"]
    end
    
    subgraph "Edge Types"
        Edges --> out["outgoing_edges"]
        Edges --> inc["incoming_edges"]
        Edges --> types["BranchType (enums.py)"]
    end
    
    subgraph "Dominance Analysis"
        Dom --> idom["immediate_dominator"]
        Dom --> dfront["dominance_frontier"]
        Dom --> doms["dominators"]
    end
```

**Branch Types** define edge semantics:

| BranchType | Description |
|------------|-------------|
| `UnconditionalBranch` | Always taken; single successor |
| `TrueBranch` | Conditional taken; two successors |
| `FalseBranch` | Conditional not taken; two successors |
| `CallDestination` | Function call; falls through + target |
| `FunctionReturn` | Return from function; no successors |
| `IndirectBranch` | Computed jump; multiple potential targets |

Sources: [python/basicblock.py:35-200](), [basicblock.cpp:1-300]()

### Dominance Analysis

Binary Ninja computes dominator trees and dominance frontiers to support SSA form generation and optimization.

**Dominance Properties:**
- `dominators`: Set of blocks that dominate this block.
- `immediate_dominator`: Closest dominator in dominator tree.
- `dominance_frontier`: Blocks where dominance ends.

Sources: [python/basicblock.py:150-180](), [basicblock.cpp:150-250]()

## Function Analysis Pipeline

### Analysis Workflow Integration

Functions participate in the `Workflow` analysis system, which orchestrates multiple analysis activities through registered `Activity` objects. The default workflow is named `"core.function.metaAnalysis"`.

**Workflow Activities:**

| Activity Name | Purpose |
|---------------|---------|
| `core.function.basicBlockAnalysis` | Build CFG; disassemble and identify branches |
| `core.function.generateLowLevelIL` | Generate LLIL via `Architecture.get_instruction_low_level_il` |
| `core.function.lowLevelSSAGeneration` | Convert LLIL to SSA form for dataflow analysis |
| `core.function.variableTypeAnalysis` | Propagate types through variables and calls |
| `core.function.generateHighLevelIL` | Decompile MLIL into structured HLIL |

Sources: [python/function.py:1730-1850](), [python/workflow.py:200-500](), [function.cpp:400-550]()

### Advanced Analysis Control

The `Function` class provides methods to control analysis behavior and optimize performance for plugins that need sustained access to IL data. The `request_advanced_analysis_data()` method pins the full IL in memory.

```python
# From python/function.py
def request_advanced_analysis_data(self) -> None:
    """Pin IL data in memory, call before intensive IL access"""
    core.BNRequestAdvancedFunctionAnalysisData(self.handle)
    self._advanced_analysis_requests += 1

def release_advanced_analysis_data(self) -> None:
    """Release pinned IL data"""
    if self._advanced_analysis_requests > 0:
        core.BNReleaseAdvancedFunctionAnalysisData(self.handle)
        self._advanced_analysis_requests -= 1
```

Sources: [python/function.py:1850-1900](), [function.cpp:191-197]()

## Implementation Details

### Function Handle Management

The Python `Function` class manages a reference-counted core `BNFunction*` handle. The core uses reference counting to track object lifetime across the Python/C++ boundary.

```python
# From python/function.py:425-442
def __init__(self, view: Optional['binaryview.BinaryView'] = None, 
             handle: Optional[core.BNFunctionHandle] = None):
    self._advanced_analysis_requests = 0
    assert handle is not None
    FunctionHandle = ctypes.POINTER(core.BNFunction)
    self.handle = ctypes.cast(handle, FunctionHandle)
    if view is None:
        self._view = binaryview.BinaryView(handle=core.BNGetFunctionData(self.handle))
    else:
        self._view = view
```

Sources: [python/function.py:425-442](), [function.cpp:162-173](), [binaryninjaapi.h:130-150]()

### Multi-Architecture Support

Functions can span multiple architectures for thumb/ARM switching or architecture transitions. The `InstructionInfo.branch_arch` field allows architectures to specify transitions at branch points, enabling mixed-mode disassembly.

Sources: [python/architecture.py:700-800](), [architecture.cpp:34-50]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [activity.cpp](activity.cpp)
- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [debuginfo.cpp](debuginfo.cpp)
- [docs/dev/annotation.md](docs/dev/annotation.md)
- [docs/guide/warp.md](docs/guide/warp.md)
- [docs/img/warp/commit_dialog.png](docs/img/warp/commit_dialog.png)
- [docs/img/warp/fetch_dialog.png](docs/img/warp/fetch_dialog.png)
- [docs/img/warp/processor_dialog.png](docs/img/warp/processor_dialog.png)
- [docs/img/warp/report_dialog.png](docs/img/warp/report_dialog.png)
- [externallibrary.cpp](externallibrary.cpp)
- [firmwareninja.cpp](firmwareninja.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/warp/examples/create_signatures.py](plugins/warp/examples/create_signatures.py)
- [plugins/warp/examples/create_signatures_advanced.py](plugins/warp/examples/create_signatures_advanced.py)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/debuginfo.py](python/debuginfo.py)
- [python/exceptions.py](python/exceptions.py)
- [python/externallibrary.py](python/externallibrary.py)
- [python/firmwareninja.py](python/firmwareninja.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/typearchive.py](python/typearchive.py)
- [python/typecontainer.py](python/typecontainer.py)
- [python/typelibrary.py](python/typelibrary.py)
- [python/typeparser.py](python/typeparser.py)
- [python/typeprinter.py](python/typeprinter.py)
- [python/types.py](python/types.py)
- [python/workflow.py](python/workflow.py)
- [rust/src/types/library.rs](rust/src/types/library.rs)
- [rust/src/workflow.rs](rust/src/workflow.rs)
- [rust/tests/type_library.rs](rust/tests/type_library.rs)
- [type.cpp](type.cpp)
- [typecontainer.cpp](typecontainer.cpp)
- [typelibrary.cpp](typelibrary.cpp)
- [typeparser.cpp](typeparser.cpp)
- [typeprinter.cpp](typeprinter.cpp)
- [ui/externallocationdialog.h](ui/externallocationdialog.h)
- [workflow.cpp](workflow.cpp)

</details>



The Type System provides the fundamental infrastructure for representing and manipulating type information in Binary Ninja. Types are essential for analysis, influencing decompilation output, data interpretation, and enabling semantic understanding of binaries. This system includes immutable type representations, mutable type builders, structured type definitions (structs, enums), type storage containers, and integration with the broader analysis pipeline.

For information about debug information that provides type data, see [Debug Information](#2.4). For how types integrate with IL analysis, see [IL Architecture](#3.1) and [Function Analysis](#2.2).

## Core Type Architecture

The Type System distinguishes between immutable type representations (`Type`) and mutable type builders (`TypeBuilder`). Types are reference-counted and shared across the analysis system, while builders provide a construction interface before finalizing to an immutable type.

```mermaid
graph TB
    subgraph "Type Creation"
        TB["TypeBuilder<br/>(Mutable)"]
        ConvFunc["Convenience Functions<br/>integer(), pointer(), etc."]
        TypeParser["TypeParser<br/>parse C strings"]
    end
    
    subgraph "Core Type Classes"
        Type["Type<br/>(Immutable, RefCounted)"]
        VoidType["VoidTypeClass"]
        IntType["IntegerTypeClass"]
        FloatType["FloatTypeClass"]
        PtrType["PointerTypeClass"]
        ArrayType["ArrayTypeClass"]
        FuncType["FunctionTypeClass"]
        StructType["StructureTypeClass"]
        EnumType["EnumerationTypeClass"]
        NamedRef["NamedTypeReferenceClass"]
    end
    
    subgraph "Structured Types"
        Structure["Structure<br/>StructureBuilder"]
        Enumeration["Enumeration<br/>EnumerationBuilder"]
        Members["StructureMember[]"]
        EnumMembers["EnumerationMember[]"]
    end
    
    subgraph "Type Storage"
        TypeContainer["TypeContainer<br/>Interface"]
        BinaryView["BinaryView"]
        TypeLibrary["TypeLibrary"]
        TypeArchive["TypeArchive"]
    end
    
    TB -->|"Finalize()"| Type
    ConvFunc --> Type
    TypeParser --> Type
    
    Type --> VoidType
    Type --> IntType
    Type --> FloatType
    Type --> PtrType
    Type --> ArrayType
    Type --> FuncType
    Type --> StructType
    Type --> EnumType
    Type --> NamedRef
    
    StructType --> Structure
    EnumType --> Enumeration
    Structure --> Members
    Enumeration --> EnumMembers
    
    TypeContainer --> BinaryView
    TypeContainer --> TypeLibrary
    TypeContainer --> TypeArchive
    
    Type -.stored in.-> TypeContainer
    NamedRef -.resolves via.-> TypeContainer
```

**Diagram: Type System Core Architecture**

Sources: [binaryninjaapi.h:110-244](), [python/types.py:1-47](), [type.cpp:1-26]()

## Type and TypeBuilder

The `Type` class represents an immutable type definition. All modifications require creating a `TypeBuilder`, making changes, and finalizing to a new `Type`. This design ensures type identity and thread safety throughout the analysis system.

| Class | Mutability | Purpose | Key Methods |
|-------|-----------|---------|-------------|
| `Type` | Immutable | Represents finalized type | `GetTypeClass()`, `GetWidth()`, `GetString()` |
| `TypeBuilder` | Mutable | Constructs types | `SetWidth()`, `Finalize()`, modification methods |

### Type Classes

Binary Ninja supports multiple type classes, each representing a different category of type:

```mermaid
graph TB
    TypeClass["BNTypeClass enum"]
    
    TypeClass --> Void["VoidTypeClass<br/>void, size=0"]
    TypeClass --> Bool["BoolTypeClass<br/>boolean"]
    TypeClass --> Int["IntegerTypeClass<br/>signed/unsigned"]
    TypeClass --> Float["FloatTypeClass<br/>float/double"]
    TypeClass --> Struct["StructureTypeClass<br/>struct/class/union"]
    TypeClass --> Enum["EnumerationTypeClass<br/>enumeration"]
    TypeClass --> Pointer["PointerTypeClass<br/>pointer with child"]
    TypeClass --> Array["ArrayTypeClass<br/>fixed-size array"]
    TypeClass --> Function["FunctionTypeClass<br/>function signature"]
    TypeClass --> VarArgs["VarArgsTypeClass<br/>variadic ..."]
    TypeClass --> Value["ValueTypeClass<br/>pass-by-value"]
    TypeClass --> Named["NamedTypeReferenceClass<br/>named reference"]
    TypeClass --> WideChar["WideCharTypeClass<br/>wide character"]
    
    Pointer -->|"child"| AnyType["Type*"]
    Array -->|"element_type"| AnyType
    Function -->|"return & params"| AnyType
    Named -->|"resolves to"| AnyType
```

**Diagram: Type Class Hierarchy**

Sources: [binaryninjacore.h:103-107](), [python/types.py:29-36](), [python/binaryview.py:45-49]()

### Type Creation Examples

Types can be created through several interfaces:

**C++ API:**
`TypeBuilder` objects are used to construct types. For example, `Type::IntegerType(4, true)` creates a signed 32-bit integer builder.

**Python API:**
```python
# Via TypeBuilder
int_type = Type.int(4, True)  # int32_t
ptr_type = Type.pointer(arch, int_type)
array_type = Type.array(int_type, 10)
```

Sources: [python/types.py:72-90](), [binaryninjaapi.h:133-199]()

## Confidence System

Types in Binary Ninja carry confidence values indicating the reliability of type information. This allows the system to distinguish between user-defined types (high confidence) and automatically inferred types (variable confidence).

```mermaid
graph LR
    ConfType["Confidence<Type>"]
    
    ConfType --> Value["Type value"]
    ConfType --> Conf["uint8_t confidence"]
    
    Conf --> Min["BN_MINIMUM_CONFIDENCE = 1"]
    Conf --> Default["BN_DEFAULT_CONFIDENCE = 96"]
    Conf --> Heuristic["BN_HEURISTIC_CONFIDENCE = 192"]
    Conf --> Debug["BN_DEBUGINFO_CONFIDENCE = 200"]
    Conf --> Full["BN_FULL_CONFIDENCE = 255"]
    
    UserType["User-defined type"] --> Full
    AnalysisType["Analysis-inferred"] --> Default
    DebugType["Debug info type"] --> Debug
```

**Diagram: Type Confidence Levels**

The confidence system combines multiple confidence values during analysis. When types from different sources conflict, higher confidence values take precedence.

Sources: [binaryninjacore.h:165-170](), [python/types.py:49-50](), [binaryview.cpp:113-115]()

## Structured Types: Structure

The `Structure` class represents struct, class, and union types. Structures contain ordered members, each with a type, offset, and optional name. The `StructureBuilder` provides the mutable interface for constructing structures.

```mermaid
graph TB
    subgraph "Structure Definition"
        Struct["Structure<br/>(Immutable)"]
        StructBuilder["StructureBuilder<br/>(Mutable)"]
        Variant["BNStructureVariant"]
        
        Variant --> ClassVar["ClassStructureType"]
        Variant --> StructVar["StructStructureType"]
        Variant --> UnionVar["UnionStructureType"]
    end
    
    subgraph "Structure Members"
        Member["StructureMember"]
        MemberType["Type type"]
        MemberName["string name"]
        MemberOffset["uint64_t offset"]
        MemberAccess["BNMemberAccess"]
        MemberScope["BNMemberScope"]
        
        Member --> MemberType
        Member --> MemberName
        Member --> MemberOffset
        Member --> MemberAccess
        Member --> MemberScope
    end
    
    subgraph "Advanced Features"
        BaseStruct["BaseStructure<br/>inheritance"]
        PackedAttr["Packed attribute"]
        Width["Structure width"]
        Alignment["Alignment"]
    end
    
    StructBuilder -->|"Finalize()"| Struct
    Struct --> Variant
    Struct --> Member
    Struct --> BaseStruct
    Struct --> Width
    Struct --> Alignment
    
    StructBuilder -->|"AddMember()"| Member
    StructBuilder -->|"SetPacked()"| PackedAttr
```

**Diagram: Structure Type Components**

### Structure Member Properties

| Property | Type | Description |
|----------|------|-------------|
| `type` | `Type` | Member data type |
| `name` | `string` | Member name (optional) |
| `offset` | `uint64_t` | Byte offset in structure |
| `access` | `BNMemberAccess` | Public/Private/Protected |
| `scope` | `BNMemberScope` | Static/Virtual/Thunk |

Sources: [python/types.py:30-33](), [python/types.py:52-60]()

## Structured Types: Enumeration

The `Enumeration` class represents enumeration types with named integer constants. Like structures, enumerations use a builder pattern for construction.

```mermaid
graph TB
    subgraph "Enumeration Definition"
        Enum["Enumeration<br/>(Immutable)"]
        EnumBuilder["EnumerationBuilder<br/>(Mutable)"]
    end
    
    subgraph "Enumeration Members"
        EnumMember["EnumerationMember"]
        MemberName["string name"]
        MemberValue["uint64_t value"]
        
        EnumMember --> MemberName
        EnumMember --> MemberValue
    end
    
    subgraph "Properties"
        Width["Width<br/>(1,2,4,8 bytes)"]
        Signed["Signed flag"]
    end
    
    EnumBuilder -->|"Finalize()"| Enum
    Enum --> EnumMember
    Enum --> Width
    Enum --> Signed
    
    EnumBuilder -->|"AddMember()"| EnumMember
```

**Diagram: Enumeration Type Structure**

Sources: [python/types.py:53-54](), [python/types.py:72-89]()

## Named Type References

Named Type References provide indirection for types that may not be immediately available or that participate in recursive definitions. They reference types by qualified name, resolving through a `TypeContainer`.

```mermaid
graph TB
    subgraph "Named Reference"
        NamedRef["NamedTypeReference"]
        QName["QualifiedName<br/>namespace::type"]
        RefClass["NamedTypeReferenceClass"]
        TypeId["string type_id"]
    end
    
    subgraph "Reference Classes"
        RefClass --> Unknown["UnknownNamedTypeClass"]
        RefClass --> Typedef["TypedefNamedTypeClass"]
        RefClass --> Class["ClassNamedTypeClass"]
        RefClass --> Struct["StructNamedTypeClass"]
        RefClass --> Union["UnionNamedTypeClass"]
        RefClass --> Enum["EnumNamedTypeClass"]
    end
    
    subgraph "Resolution"
        Container["TypeContainer"]
        Resolve["GetTypeByName()"]
        Type["Type"]
    end
    
    NamedRef --> QName
    NamedRef --> RefClass
    NamedRef --> TypeId
    
    NamedRef -->|"resolve"| Container
    Container --> Resolve
    Resolve --> Type
```

**Diagram: Named Type Reference Resolution**

### QualifiedName

Qualified names represent hierarchical type names with namespace support. A `QualifiedName` internally stores a list of name components and joins them with `"::"`.

Sources: [python/types.py:91-183](), [type.cpp:298-313]()

## Type Containers

Type containers provide a unified interface for querying types by name or ID. The primary implementations are `BinaryView`, `TypeLibrary`, and `TypeArchive`.

```mermaid
graph TB
    subgraph "TypeContainer Interface"
        TC["TypeContainer"]
        Methods["GetTypeByName()<br/>GetTypeById()<br/>GetTypes()<br/>DefineType()<br/>UndefineType()"]
    end
    
    subgraph "Implementations"
        BV["BinaryView<br/>Analysis types"]
        TL["TypeLibrary<br/>Reusable collections"]
        TA["TypeArchive<br/>Versioned storage"]
    end
    
    subgraph "Type Storage"
        TypeMap["map<QualifiedName, Type>"]
        TypeIdMap["map<string, Type>"]
        NameSpaceMap["Namespace organization"]
    end
    
    TC --> Methods
    TC --> BV
    TC --> TL
    TC --> TA
    
    BV --> TypeMap
    TL --> TypeMap
    TA --> TypeIdMap
    
    TypeMap --> NameSpaceMap
```

**Diagram: Type Container Architecture**

Sources: [python/types.py:56-57](), [python/binaryview.py:187-190]()

## Type Libraries

Type Libraries are collections of reusable type definitions that can be imported into a `BinaryView`. They are typically used for platform APIs and common data structures.

```mermaid
graph TB
    subgraph "Type Library"
        TL["TypeLibrary"]
        TLName["name"]
        TLArch["Architecture"]
        TLGuid["GUID"]
        TLPlatforms["Platform list"]
    end
    
    subgraph "Library Contents"
        Types["Type definitions"]
        Objects["Named objects<br/>functions/data"]
        Metadata["Metadata"]
    end
    
    subgraph "Library Management"
        LookupPath["Library paths"]
        LoadLib["Load from .bntl file"]
        WriteLib["Write to .bntl file"]
        ImportLib["Import into BinaryView"]
    end
    
    TL --> TLName
    TL --> TLArch
    TL --> TLGuid
    TL --> TLPlatforms
    TL --> Types
    TL --> Objects
    TL --> Metadata
    
    TL --> LoadLib
    TL --> WriteLib
    TL --> ImportLib
    
    ImportLib --> BV["BinaryView.add_type_library()"]
```

**Diagram: Type Library System**

Sources: [python/binaryview.py:54](), [python/types.py:45]()

## Type Parsing and Printing

The Type System integrates with parsers and printers for converting between type representations and string formats.

```mermaid
graph LR
    subgraph "Input"
        CString["C type string<br/>'int*'"]
        CHeader["C header files"]
    end
    
    subgraph "Type Parser"
        Parser["TypeParser"]
        ParseType["parse_type_string()"]
        ParseTypes["parse_types_from_source()"]
    end
    
    subgraph "Core Types"
        Type["Type objects"]
        TypeContainer["TypeContainer"]
    end
    
    subgraph "Type Printer"
        Printer["TypePrinter"]
        GetTokens["get_type_tokens()"]
        GetString["get_type_string()"]
    end
    
    subgraph "Output"
        Tokens["InstructionTextToken[]"]
        OutString["Formatted string<br/>'int32_t*'"]
    end
    
    CString --> Parser
    CHeader --> Parser
    Parser --> ParseType
    Parser --> ParseTypes
    ParseType --> Type
    ParseTypes --> TypeContainer
    
    Type --> Printer
    Printer --> GetTokens
    Printer --> GetString
    GetTokens --> Tokens
    GetString --> OutString
```

**Diagram: Type Parsing and Printing Pipeline**

Sources: [python/types.py:46-47](), [python/types.py:58-59]()

## Type System Integration

Types integrate deeply with Binary Ninja's analysis system, influencing function signatures, variable tracking, and data representation.

```mermaid
graph TB
    subgraph "Analysis Context"
        BV["BinaryView"]
        Func["Function"]
        Var["Variable"]
        DataVar["DataVariable"]
    end
    
    subgraph "Type Sources"
        UserTypes["User-defined types"]
        DebugInfo["Debug information<br/>DWARF/PDB"]
        Analysis["Analysis inference"]
        TypeLibs["Type libraries"]
    end
    
    subgraph "Type Application"
        FuncSig["Function.function_type<br/>return + parameters"]
        VarType["Variable.type"]
        DataVarType["DataVariable.type"]
        StructLayout["struct layout at address"]
    end
    
    subgraph "Analysis Effects"
        IL["IL generation<br/>LLIL/MLIL/HLIL"]
        Decompiler["Decompiler output"]
        DataDisplay["Data rendering"]
        XRefs["Cross-references"]
    end
    
    UserTypes --> BV
    DebugInfo --> BV
    Analysis --> BV
    TypeLibs --> BV
    
    BV --> Func
    BV --> DataVar
    Func --> Var
    
    Func --> FuncSig
    Var --> VarType
    DataVar --> DataVarType
    DataVarType --> StructLayout
    
    FuncSig --> IL
    VarType --> IL
    StructLayout --> IL
    
    IL --> Decompiler
    IL --> DataDisplay
    IL --> XRefs
```

**Diagram: Type System Integration with Analysis**

Sources: [python/function.py:36](), [python/binaryview.py:109-116](), [function.cpp:252-269]()

## Memory Management

Types use reference counting for memory management. The C++ API uses `Ref<T>` wrappers around `CoreRefCountObject` to manage lifetimes of core objects.

Sources: [binaryninjaapi.h:133-199](), [binaryninjaapi.h:243-250]()

## Summary

The Type System provides comprehensive facilities for representing, constructing, storing, and manipulating type information in Binary Ninja:

1. **Immutable Types** with `Type` class for thread-safe sharing.
2. **Mutable Builders** with `TypeBuilder`, `StructureBuilder`, and `EnumerationBuilder`.
3. **Type Classes** covering void, integers, floats, pointers, arrays, functions, structures, and enumerations.
4. **Named References** for indirection and recursive types via `NamedTypeReference`.
5. **Type Containers** providing unified storage interfaces like `BinaryView` and `TypeLibrary`.
6. **Parsing and Printing** for conversion between string and object representations.
7. **Deep Integration** with function analysis, variables, and IL generation.

Sources: [binaryninjaapi.h:110-244](), [python/types.py:1-60]()

---

# Page: Debug Information

# Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [activity.cpp](activity.cpp)
- [arch/msp430/src/architecture.rs](arch/msp430/src/architecture.rs)
- [arch/msp430/src/lift.rs](arch/msp430/src/lift.rs)
- [arch/riscv/disasm/src/lib.rs](arch/riscv/disasm/src/lib.rs)
- [arch/riscv/src/lib.rs](arch/riscv/src/lib.rs)
- [callingconvention.cpp](callingconvention.cpp)
- [debuginfo.cpp](debuginfo.cpp)
- [externallibrary.cpp](externallibrary.cpp)
- [firmwareninja.cpp](firmwareninja.cpp)
- [plugins/dwarf/dwarf_export/src/lib.rs](plugins/dwarf/dwarf_export/src/lib.rs)
- [plugins/dwarf/dwarf_import/src/die_handlers.rs](plugins/dwarf/dwarf_import/src/die_handlers.rs)
- [plugins/dwarf/dwarf_import/src/dwarfdebuginfo.rs](plugins/dwarf/dwarf_import/src/dwarfdebuginfo.rs)
- [plugins/dwarf/dwarf_import/src/functions.rs](plugins/dwarf/dwarf_import/src/functions.rs)
- [plugins/dwarf/dwarf_import/src/helpers.rs](plugins/dwarf/dwarf_import/src/helpers.rs)
- [plugins/dwarf/dwarf_import/src/lib.rs](plugins/dwarf/dwarf_import/src/lib.rs)
- [plugins/dwarf/dwarf_import/src/types.rs](plugins/dwarf/dwarf_import/src/types.rs)
- [plugins/dwarf/shared/src/lib.rs](plugins/dwarf/shared/src/lib.rs)
- [plugins/pdb-ng/src/lib.rs](plugins/pdb-ng/src/lib.rs)
- [plugins/pdb-ng/src/parser.rs](plugins/pdb-ng/src/parser.rs)
- [plugins/pdb-ng/src/struct_grouper.rs](plugins/pdb-ng/src/struct_grouper.rs)
- [plugins/pdb-ng/src/symbol_parser.rs](plugins/pdb-ng/src/symbol_parser.rs)
- [plugins/pdb-ng/src/type_parser.rs](plugins/pdb-ng/src/type_parser.rs)
- [plugins/warp/src/convert/types.rs](plugins/warp/src/convert/types.rs)
- [python/callingconvention.py](python/callingconvention.py)
- [python/debuginfo.py](python/debuginfo.py)
- [python/firmwareninja.py](python/firmwareninja.py)
- [python/typeparser.py](python/typeparser.py)
- [python/typeprinter.py](python/typeprinter.py)
- [python/workflow.py](python/workflow.py)
- [rust/src/calling_convention.rs](rust/src/calling_convention.rs)
- [rust/src/ffi.rs](rust/src/ffi.rs)
- [rust/src/interaction/form.rs](rust/src/interaction/form.rs)
- [rust/src/interaction/handler.rs](rust/src/interaction/handler.rs)
- [rust/src/interaction/report.rs](rust/src/interaction/report.rs)
- [rust/src/workflow.rs](rust/src/workflow.rs)
- [rust/tests/debug_info.rs](rust/tests/debug_info.rs)
- [rust/tests/interaction.rs](rust/tests/interaction.rs)
- [typecontainer.cpp](typecontainer.cpp)
- [typeparser.cpp](typeparser.cpp)
- [typeprinter.cpp](typeprinter.cpp)
- [workflow.cpp](workflow.cpp)

</details>



Debug information parsing and application provides ground-truth data about functions, types, and variables to Binary Ninja's analysis engine. This subsystem reads debug formats like DWARF and PDB, extracting metadata that would otherwise need to be deduced through analysis, resulting in faster, more accurate, and more complete decompilation output.

For information about the Type System that debug information populates, see [Type System](#2.3).

## System Architecture

The debug information system consists of three primary components: parsers that extract debug data from binaries, a container that collates the extracted information, and integration points that apply this information to binary views during analysis.

Title: Debug Information Data Flow
```mermaid
graph TB
    subgraph "Input Sources"
        BinaryFile["Binary File<br/>(ELF, PE, Mach-O)"]
        ExternalDebug["External Debug File<br/>(dSYM, PDB, etc)"]
    end
    
    subgraph "Parser Layer"
        ParserRegistry["DebugInfoParser Registry"]
        DWARF["DWARF Parser<br/>plugins/dwarf/dwarf_import"]
        PDB["PDB-NG Parser<br/>plugins/pdb-ng"]
        CustomParser["Custom Parsers<br/>(User-Implemented)"]
    end
    
    subgraph "Data Container"
        DebugInfo["BNDebugInfo Container"]
        FunctionInfo["BNDebugFunctionInfo<br/>name, address, type,<br/>local variables"]
        TypeInfo["Type Definitions"]
        DataVarInfo["BNDataVariableAndName"]
    end
    
    subgraph "Application Layer"
        BinaryView["BinaryView"]
        TypeSystem["Type System"]
        FunctionAnalysis["Function Analysis"]
        Symbols["Symbol Management"]
    end
    
    BinaryFile --> ParserRegistry
    ExternalDebug --> ParserRegistry
    
    ParserRegistry --> DWARF
    ParserRegistry --> PDB
    ParserRegistry --> CustomParser
    
    DWARF --> DebugInfo
    PDB --> DebugInfo
    CustomParser --> DebugInfo
    
    DebugInfo --> FunctionInfo
    DebugInfo --> TypeInfo
    DebugInfo --> DataVarInfo
    
    DebugInfo --> BinaryView
    BinaryView --> TypeSystem
    BinaryView --> FunctionAnalysis
    BinaryView --> Symbols
```
Sources: [python/debuginfo.py:41-80](), [debuginfo.cpp:35-55](), [debuginfo.cpp:86-128]()

## Core Components

### DebugInfoParser API

The `DebugInfoParser` represents registered parsers that extract debug information from binary views. Parsers are registered globally and queried based on their validity for specific binary formats.

Title: DebugInfoParser Registration and Discovery
```mermaid
graph LR
    subgraph "Parser Registration"
        Register["BNRegisterDebugInfoParser"]
        PyRegister["DebugInfoParser.register"]
        Callbacks["BNNewDebugInfoParserReference"]
    end
    
    subgraph "Parser Discovery"
        ListAll["BNGetDebugInfoParsers"]
        ForView["BNGetDebugInfoParsersForView"]
        ByName["BNGetDebugInfoParserByName"]
    end
    
    subgraph "Parser Execution"
        IsValid["is_valid callback"]
        ParseDebug["parse_info callback"]
        Progress["ProgressFuncType"]
    end
    
    PyRegister --> Register
    Register --> ListAll
    
    ListAll --> ForView
    ForView --> IsValid
    IsValid --> ParseDebug
    ParseDebug --> Progress
```
Sources: [python/debuginfo.py:144-164](), [python/debuginfo.py:43-55](), [python/debuginfo.py:99-114]()

**Parser Interface:**

The registration requires two primary callbacks:

| Callback | Purpose | Parameters |
|--------|---------|------------|
| `is_valid` | Determines if parser can handle this binary | `BinaryView` → `bool` |
| `parse_info` | Extracts debug info and populates container | `DebugInfo`, `BinaryView` (view), `BinaryView` (debug file), progress callback → `bool` |

Sources: [python/debuginfo.py:151-158]()

### DebugInfo Container

`DebugInfo` acts as a mutable container that accumulates debug information from one or more parsers. It is independent of any specific binary view and can aggregate data from multiple sources and formats.

Title: DebugInfo Data Retrieval
```mermaid
graph TB
    subgraph "DebugInfo Queries"
        Types["BNGetDebugTypes"]
        Funcs["BNGetDebugFunctions"]
        DataVars["BNGetDebugDataVariables"]
        TypesByName["BNGetDebugTypesByName"]
    end
    
    subgraph "Data Objects"
        NameAndType["BNNameAndType"]
        DebugFuncInfo["BNDebugFunctionInfo"]
        DataVarName["BNDataVariableAndName"]
    end
    
    Types --> NameAndType
    Funcs --> DebugFuncInfo
    DataVars --> DataVarName
    TypesByName --> NameAndType
```
Sources: [debuginfo.cpp:64-83](), [debuginfo.cpp:86-128](), [debuginfo.cpp:131-151]()

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_types` | Retrieves types added by specific parser | `List[NameAndType]` |
| `get_functions` | Retrieves function metadata | `List[DebugFunctionInfo]` |
| `get_data_variables` | Retrieves global/static variable info | `List[DataVariableAndName]` |
| `get_type_container` | Gets a type container for the parser | `TypeContainer` |

Sources: [python/debuginfo.py:335-343](), [python/debuginfo.py:354-362](), [python/debuginfo.py:372-380](), [debuginfo.cpp:58-61]()

### DebugFunctionInfo

`DebugFunctionInfo` encapsulates ground-truth function attributes extracted from debug information. The analysis engine uses these attributes to bypass heuristic deduction.

Title: DebugFunctionInfo Components
```mermaid
graph LR
    subgraph "BNDebugFunctionInfo"
        ShortName["shortName: char*"]
        FullName["fullName: char*"]
        RawName["rawName: char*"]
        Type["type: BNType*"]
        Address["address: uint64_t"]
        Platform["platform: BNPlatform*"]
        LocalVars["localVariables: BNVariableNameAndType*"]
    end
    
    subgraph "Function Application"
        CreateFunc["BNApplyDebugInfo"]
    end
    
    ShortName --> CreateFunc
    Type --> CreateFunc
    Address --> CreateFunc
    LocalVars --> CreateFunc
```
Sources: [debuginfo.cpp:98-123](), [python/debuginfo.py:255-273]()

**Critical Fields:**

- **address**: Virtual address where function starts.
- **type**: Complete function signature including parameters and return type.
- **local_variables**: List of `VariableNameAndType` representing stack/register variables.
- **components**: Namespace or module path components.

Sources: [debuginfo.cpp:118-123](), [python/debuginfo.py:270-273]()

## DWARF and PDB Implementations

### DWARF Import Plugin
The DWARF importer uses the `gimli` crate to parse DWARF sections. It traverses the Debugging Information Entry (DIE) tree to reconstruct types and function signatures.

Title: DWARF Parsing Pipeline
```mermaid
graph TB
    subgraph "DWARF Extraction"
        Units["dwarf.units()"]
        Entries["unit.entries()"]
        DFS["next_dfs()"]
    end
    
    subgraph "Type Recovery"
        DieHandlers["die_handlers.rs"]
        Namespace["DW_TAG_namespace"]
        Subprogram["DW_TAG_subprogram"]
    end
    
    subgraph "Builder Layer"
        InfoBuilder["DebugInfoBuilder"]
        FuncBuilder["FunctionInfoBuilder"]
    end
    
    Units --> Entries
    Entries --> DFS
    DFS --> DieHandlers
    DieHandlers --> Namespace
    DieHandlers --> Subprogram
    Subprogram --> FuncBuilder
    FuncBuilder --> InfoBuilder
```
Sources: [plugins/dwarf/dwarf_import/src/lib.rs:93-115](), [plugins/dwarf/dwarf_import/src/lib.rs:149-171](), [plugins/dwarf/dwarf_import/src/dwarfdebuginfo.rs:214-220]()

### PDB-NG Implementation
The PDB-NG (Next Generation) parser is a Rust-based implementation for processing Program Database files. It handles symbol parsing, type reconstruction, and structure grouping.

Title: PDB-NG Component Mapping
```mermaid
graph LR
    subgraph "PDB Parsing"
        Parser["parser.rs"]
        SymParser["symbol_parser.rs"]
        TypeParser["type_parser.rs"]
    end
    
    subgraph "Structure Processing"
        Grouper["struct_grouper.rs"]
    end
    
    Parser --> SymParser
    Parser --> TypeParser
    TypeParser --> Grouper
```
Sources: [plugins/pdb-ng/src/lib.rs:1-20](), [plugins/pdb-ng/src/parser.rs:1-10]() (Referencing file presence in cluster)

## Debug Information Lifecycle

### Discovery and Parsing
When a binary is opened, Binary Ninja checks settings like `analysis.debugInfo.internal` and `analysis.debugInfo.external`. If enabled, it iterates through registered `DebugInfoParser` objects.

Title: Debug Application Sequence
```mermaid
sequenceDiagram
    participant BV as BinaryView
    participant Core as BNCore
    participant Parser as DebugInfoParser
    participant DI as BNDebugInfo
    
    BV->>Core: Open Binary
    Core->>Parser: is_valid(view)
    Parser-->>Core: true
    Core->>Parser: parse_info(debug_info, view, ...)
    Parser->>DI: add_type / add_function
    Core->>BV: BNApplyDebugInfo(debug_info)
```
Sources: [python/debuginfo.py:117-124](), [python/debuginfo.py:127-141](), [python/debuginfo.py:465-472]()

### Manual Application
Users can manually parse and apply debug info via the API:
1. Obtain a parser: `parser = DebugInfoParser['dwarf']`
2. Parse a view: `debug_info = parser.parse_debug_info(bv)`
3. Apply results: `bv.apply_debug_info(debug_info)`

Sources: [python/debuginfo.py:71-79](), [python/debuginfo.py:465-472]()

## API Reference Summary

### Python `DebugInfo` Class
| Method | Description |
| --- | --- |
| `get_types(parser)` | Returns list of types from a specific parser. |
| `get_functions(parser)` | Returns list of function metadata. |
| `get_data_variables(parser)` | Returns list of data variables. |
| `add_type(name, type)` | Manually add a type to the container. |
| `add_function(info)` | Manually add function info to the container. |

Sources: [python/debuginfo.py:335-343](), [python/debuginfo.py:354-362](), [python/debuginfo.py:372-380](), [python/debuginfo.py:418-425](), [python/debuginfo.py:431-438]()

### C++ `DebugInfo` Class
| Method | Description |
| --- | --- |
| `GetParsers()` | Returns names of parsers that contributed data. |
| `GetTypes(parserName)` | Retrieves types for a parser. |
| `GetFunctions(parserName)` | Retrieves function info. |
| `GetDataVariables(parserName)` | Retrieves data variables. |

Sources: [debuginfo.cpp:41-55](), [debuginfo.cpp:64-83](), [debuginfo.cpp:86-128](), [debuginfo.cpp:131-151]()

---

# Page: Symbol and Relocation Management

# Symbol and Relocation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [demangler/gnu3/CMakeLists.txt](demangler/gnu3/CMakeLists.txt)
- [demangler/gnu3/demangle_gnu3.cpp](demangler/gnu3/demangle_gnu3.cpp)
- [demangler/gnu3/demangle_gnu3.h](demangler/gnu3/demangle_gnu3.h)
- [demangler/gnu3/demangled_type_node.cpp](demangler/gnu3/demangled_type_node.cpp)
- [demangler/gnu3/demangled_type_node.h](demangler/gnu3/demangled_type_node.h)
- [demangler/msvc/CMakeLists.txt](demangler/msvc/CMakeLists.txt)
- [demangler/msvc/demangle_msvc.cpp](demangler/msvc/demangle_msvc.cpp)
- [demangler/msvc/demangle_msvc.h](demangler/msvc/demangle_msvc.h)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/rtti/CMakeLists.txt](plugins/rtti/CMakeLists.txt)
- [plugins/rtti/README.md](plugins/rtti/README.md)
- [plugins/rtti/itanium.cpp](plugins/rtti/itanium.cpp)
- [plugins/rtti/itanium.h](plugins/rtti/itanium.h)
- [plugins/rtti/microsoft.cpp](plugins/rtti/microsoft.cpp)
- [plugins/rtti/microsoft.h](plugins/rtti/microsoft.h)
- [plugins/rtti/plugin.cpp](plugins/rtti/plugin.cpp)
- [plugins/rtti/rtti.cpp](plugins/rtti/rtti.cpp)
- [plugins/rtti/rtti.h](plugins/rtti/rtti.h)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [rust/src/function_recognizer.rs](rust/src/function_recognizer.rs)
- [rust/src/references.rs](rust/src/references.rs)
- [rust/src/relocation.rs](rust/src/relocation.rs)
- [type.cpp](type.cpp)

</details>



This document describes Binary Ninja's symbol table management and relocation processing systems. Symbols provide human-readable names for addresses and enable cross-reference tracking throughout the binary. Relocations handle address fixups required when loading binaries at different base addresses or linking against external libraries.

For information about binary format-specific relocation handling (such as chained fixups and rebasing), see [Relocation and Fixup Processing](#4.4). For debug symbol import, see [Debug Information](#2.4).

---

## Symbol Management Overview

Binary Ninja maintains a unified symbol table that tracks all named entities in a binary, including functions, data variables, imports, exports, and local labels. The symbol system integrates with analysis to provide automatic symbol discovery while supporting user-defined annotations.

### Symbol Architecture

```mermaid
graph TB
    subgraph "Symbol Sources"
        AutoDiscovery["Automatic Discovery<br/>Function Analysis"]
        UserAnnotations["User Annotations<br/>define_user_symbol"]
        DebugInfo["Debug Information<br/>Debug Info Parsers"]
        FormatParsers["Format Parsers<br/>ELF/PE/Mach-O"]
        ExternalLibs["External Libraries<br/>Type Libraries"]
    end
    
    subgraph "Symbol Table Core"
        SymbolDB["Symbol Database<br/>BinaryView Symbol Storage"]
        SymbolQueue["BNSymbolQueue<br/>Batch Operations"]
        NameIndex["Name Index<br/>Fast Lookup by Name"]
        AddressIndex["Address Index<br/>Fast Lookup by Address"]
    end
    
    subgraph "Symbol Types"
        FunctionSym["FunctionSymbol"]
        DataSym["DataSymbol"]
        ImportSym["ImportAddressSymbol<br/>ImportedFunctionSymbol<br/>ImportedDataSymbol"]
        ExternalSym["ExternalSymbol<br/>LibraryFunctionSymbol"]
        LocalLabel["LocalLabelSymbol"]
    end
    
    subgraph "Symbol Consumers"
        XRefs["Cross-Reference System"]
        TypeSystem["Type System<br/>Function Signatures"]
        UI["UI Display<br/>Symbol Names"]
        Disassembly["Disassembly<br/>Code/Data Labels"]
    end
    
    AutoDiscovery --> SymbolDB
    UserAnnotations --> SymbolDB
    DebugInfo --> SymbolDB
    FormatParsers --> SymbolDB
    ExternalLibs --> SymbolDB
    
    SymbolDB --> NameIndex
    SymbolDB --> AddressIndex
    SymbolDB --> SymbolQueue
    
    SymbolDB --> FunctionSym
    SymbolDB --> DataSym
    SymbolDB --> ImportSym
    SymbolDB --> ExternalSym
    SymbolDB --> LocalLabel
    
    NameIndex --> XRefs
    AddressIndex --> TypeSystem
    SymbolDB --> UI
    SymbolDB --> Disassembly
```

**Sources:** `[binaryninjacore.h:557-568]()`, `[python/binaryview.py:3600-4000]()`, `[binaryview.cpp:180-204]()`

### Symbol Types and Bindings

Binary Ninja defines multiple symbol types to represent different categories of named entities:

| Symbol Type | Purpose | Enum Value |
|-------------|---------|------------|
| `FunctionSymbol` | Standard function definition | `SymbolType.FunctionSymbol` |
| `ImportAddressSymbol` | Import table entry address | `SymbolType.ImportAddressSymbol` |
| `ImportedFunctionSymbol` | Imported function from external library | `SymbolType.ImportedFunctionSymbol` |
| `DataSymbol` | Named data variable | `SymbolType.DataSymbol` |
| `ImportedDataSymbol` | Imported data from external library | `SymbolType.ImportedDataSymbol` |
| `ExternalSymbol` | Unresolved external reference | `SymbolType.ExternalSymbol` |
| `LibraryFunctionSymbol` | Library function with type information | `SymbolType.LibraryFunctionSymbol` |
| `LocalLabelSymbol` | Local branch target or label | `SymbolType.LocalLabelSymbol` |

Symbol bindings control visibility and linking behavior:

| Binding | Meaning | Enum Value |
|---------|---------|------------|
| `NoBinding` | No binding specified | `SymbolBinding.NoBinding` |
| `LocalBinding` | Local to current binary | `SymbolBinding.LocalBinding` |
| `GlobalBinding` | Globally visible (Exported) | `SymbolBinding.GlobalBinding` |
| `WeakBinding` | Weak global symbol | `SymbolBinding.WeakBinding` |

**Sources:** `[binaryninjacore.h:557-576]()`, `[python/types.py:30-32]()`, `[python/function.py:229-237]()`

---

## Symbol Table Operations

### Symbol Creation and Definition

Symbols can be created through automatic discovery or explicit user definition. The core API distinguishes between auto-defined and user-defined symbols. User symbols have higher precedence and will persist even if analysis determines a different symbol should exist at that address.

```mermaid
graph LR
    subgraph "Symbol Definition Flow"
        AutoDefine["BNDefineAutoSymbol<br/>Automatic Discovery"]
        UserDefine["BNDefineUserSymbol<br/>User Annotation"]
        SymbolObj["BNSymbol Object<br/>Type + Name + Address + Binding"]
    end
    
    subgraph "Symbol Storage"
        ViewSymbols["BinaryView Symbol Table"]
        SymbolNotify["Symbol Notifications<br/>SymbolAdded/Updated/Removed"]
    end
    
    subgraph "Symbol Resolution"
        NameLookup["GetSymbolByRawName"]
        AddrLookup["GetSymbolAt"]
        TypeFilter["GetSymbolsByName<br/>Filter by Type"]
    end
    
    AutoDefine --> SymbolObj
    UserDefine --> SymbolObj
    SymbolObj --> ViewSymbols
    ViewSymbols --> SymbolNotify
    
    ViewSymbols --> NameLookup
    ViewSymbols --> AddrLookup
    ViewSymbols --> TypeFilter
```

**Key Methods:**

- **`BNDefineAutoSymbol`** / **`define_auto_symbol()`**: Creates an automatically discovered symbol. Auto symbols are replaced when user symbols are defined at the same address.
- **`BNDefineUserSymbol`** / **`define_user_symbol()`**: Creates a user-defined symbol with higher priority.
- **`BNUndefineAutoSymbol`** / **`undefine_auto_symbol()`**: Removes an auto-defined symbol.
- **`BNUndefineUserSymbol`** / **`undefine_user_symbol()`**: Removes a user-defined symbol.

**Sources:** `[binaryninjacore.h:557-576]()`, `[python/binaryview.py:3600-4000]()`

### Symbol Lookup Methods

The symbol table provides multiple lookup strategies optimized for different use cases:

**By Address:**
- **`get_symbol_at(addr)`**: Returns the symbol exactly at the specified address.
- **`get_symbols_at(addr)`**: Returns all symbols at the address (useful for aliases).
- **`get_symbol_by_address(addr, namespace)`**: Lookup with namespace filtering.

**By Name:**
- **`get_symbol_by_raw_name(name)`**: Fast lookup by exact name match.
- **`get_symbols_by_name(name)`**: Returns all symbols with matching name.
- **`get_symbols_of_type(type)`**: Filters symbols by type (e.g., all function symbols).

**Sources:** `[python/binaryview.py:3600-4000]()`

### Symbol Queue for Batch Operations

For performance-critical operations involving many symbols, `BNSymbolQueue` provides batched symbol resolution and addition. This is used primarily by format parsers to efficiently import large symbol tables.

```mermaid
graph TB
    subgraph "Batch Symbol Processing"
        CreateQueue["BNCreateSymbolQueue"]
        AddSymbols["SymbolQueueAddContext<br/>Batch Add Symbols"]
        ResolveQueue["SymbolQueueResolveContext<br/>Batch Resolve Symbols"]
        Apply["Apply Queue to BinaryView"]
    end
    
    subgraph "Resolution Context"
        TypeInfo["Confidence&lt;Ref&lt;Type&gt;&gt;"]
        SymRef["Ref&lt;Symbol&gt;"]
    end
    
    CreateQueue --> AddSymbols
    CreateQueue --> ResolveQueue
    AddSymbols --> TypeInfo
    ResolveQueue --> SymRef
    TypeInfo --> Apply
    SymRef --> Apply
```

**Sources:** `[binaryview.cpp:30-39]()`, `[binaryninjacore.h:319]()`

---

## Relocation Processing

Relocations are address fixups that adjust references when a binary is loaded at a different base address or when linking against external libraries.

### Relocation Types

Binary Ninja classifies relocations into standard types for analysis, while preserving the original native relocation type.

| Relocation Type | Purpose | Enum Value |
|------|---------|-------------------------|
| Absolute | Direct address reference | `RelocationType.StandardRelocationType` |
| PC-Relative | Relative to instruction pointer | `RelocationType.PCRelativeRelocationType` |
| PLT | Procedure Linkage Table entry | `RelocationType.PLTRelocationType` |
| GOT | Global Offset Table entry | `RelocationType.GOTRelocationType` |

**Sources:** `[python/binaryview.py:48-49]()`, `[binaryninjacore.h:1850-1900]()`

---

## Demangling and RTTI

Binary Ninja includes built-in support for demangling C++ symbols and recovering class hierarchies through Run-Time Type Information (RTTI).

### Demangling Support
The core provides demanglers for common ABIs:
- **GNU3 (Itanium)**: Used by GCC and Clang on Linux/macOS.
- **MSVC**: Used by Visual Studio on Windows.

The demangling process converts mangled strings into `QualifiedName` objects and `Type` objects, allowing Binary Ninja to automatically apply function signatures and namespaces.

**Sources:** `[demangler/gnu3/demangle_gnu3.h:1-30]()`, `[demangler/msvc/demangle_msvc.h:1-30]()`, `[python/types.py:91-107]()`

### RTTI Plugin
The RTTI plugin recovers C++ class hierarchies by parsing metadata structures.
- **Itanium RTTI**: Parses `type_info` and `vtable` structures to determine inheritance.
- **Microsoft RTTI**: Parses `RTTICompleteObjectLocator`, `RTTIClassHierarchyDescriptor`, and `RTTIBaseClassDescriptor`.

```mermaid
graph TD
    subgraph "RTTI Recovery Pipeline"
        Scan["Scan for VTables<br/>RTTI::FindVTables"]
        Parse["Parse RTTI Structures<br/>RTTI::ParseRTTI"]
        Resolve["Resolve Hierarchy<br/>RTTI::BuildClassGraph"]
        Apply["Apply Types & Names<br/>RTTI::ApplyToView"]
    end

    Scan --> Parse
    Parse --> Resolve
    Resolve --> Apply
```

**Sources:** `[plugins/rtti/rtti.h:1-100]()`, `[plugins/rtti/itanium.h:1-50]()`, `[plugins/rtti/microsoft.h:1-50]()`

---

## Notification System

Symbol changes trigger notifications to update dependent systems like the UI and Cross-Reference engine.

| Notification Callback | Trigger |
| :--- | :--- |
| `OnSymbolAdded` | `SymbolAddedCallback` |
| `OnSymbolRemoved` | `SymbolRemovedCallback` |
| `OnSymbolUpdated` | `SymbolUpdatedCallback` |

**Sources:** `[binaryview.cpp:180-204]()`, `[python/binaryview.py:182-184]()`

---

# Page: State Management and Persistence

# State Management and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binaryviewtype.cpp](binaryviewtype.cpp)
- [collaboration.cpp](collaboration.cpp)
- [database.cpp](database.cpp)
- [filemetadata.cpp](filemetadata.cpp)
- [project.cpp](project.cpp)
- [python/collaboration/examples/custom_conflict_splitter.py](python/collaboration/examples/custom_conflict_splitter.py)
- [python/collaboration/examples/download_everything.py](python/collaboration/examples/download_everything.py)
- [python/collaboration/examples/multitool.py](python/collaboration/examples/multitool.py)
- [python/collaboration/examples/sync_test.py](python/collaboration/examples/sync_test.py)
- [python/collaboration/examples/upload_everything.py](python/collaboration/examples/upload_everything.py)
- [python/collaboration/file.py](python/collaboration/file.py)
- [python/collaboration/group.py](python/collaboration/group.py)
- [python/collaboration/merge.py](python/collaboration/merge.py)
- [python/collaboration/project.py](python/collaboration/project.py)
- [python/collaboration/remote.py](python/collaboration/remote.py)
- [python/database.py](python/database.py)
- [python/filemetadata.py](python/filemetadata.py)
- [python/project.py](python/project.py)
- [python/undo.py](python/undo.py)
- [rust/src/background_task.rs](rust/src/background_task.rs)
- [rust/src/collaboration/file.rs](rust/src/collaboration/file.rs)
- [rust/src/collaboration/group.rs](rust/src/collaboration/group.rs)
- [rust/src/collaboration/project.rs](rust/src/collaboration/project.rs)
- [rust/src/collaboration/remote.rs](rust/src/collaboration/remote.rs)
- [rust/src/collaboration/sync.rs](rust/src/collaboration/sync.rs)
- [rust/src/component.rs](rust/src/component.rs)
- [rust/src/database.rs](rust/src/database.rs)
- [rust/src/file_metadata.rs](rust/src/file_metadata.rs)
- [rust/src/project.rs](rust/src/project.rs)
- [rust/src/project/file.rs](rust/src/project/file.rs)
- [rust/src/project/folder.rs](rust/src/project/folder.rs)
- [rust/tests/project.rs](rust/tests/project.rs)
- [transform.cpp](transform.cpp)
- [ui/filecontext.h](ui/filecontext.h)
- [ui/historyview.h](ui/historyview.h)
- [ui/notificationsdispatcher.h](ui/notificationsdispatcher.h)
- [undoaction.cpp](undoaction.cpp)
- [user.cpp](user.cpp)

</details>



## Purpose and Scope

This document describes Binary Ninja's state management and persistence architecture, which handles file context, database operations, undo/redo functionality, and session state. The system ensures that analysis data, user annotations, and navigation history are reliably stored and can be recovered.

For information about the underlying Binary View data model, see [BinaryView and Data Model](2.1). For settings management, see [Settings and Configuration](8.4). For project-level organization, see the Project system documentation.

## Overview

Binary Ninja's state management centers around the `FileMetadata` class, which serves as the context for an opened file. State is persisted to `.bndb` database files using a snapshot-based system that captures point-in-time states and enables branching analysis histories. The undo/redo system operates at a granular level, recording individual actions that modify analysis state.

### State Management Architecture

```mermaid
graph TB
    FileMetadata["FileMetadata<br/>(File Context Hub)"]
    BinaryView["BinaryView<br/>(Analysis Data)"]
    Database["Database<br/>(.bndb File)"]
    Snapshot["Snapshot<br/>(Point-in-Time State)"]
    KeyValueStore["KeyValueStore<br/>(Serialized Data)"]
    UndoSystem["Undo/Redo System<br/>(Transaction Management)"]
    NavigationState["Navigation State<br/>(View & Offset)"]
    SessionData["Session Data<br/>(Associated Data Store)"]
    Project["Project<br/>(.bnpr Container)"]
    
    FileMetadata --> BinaryView
    FileMetadata --> Database
    FileMetadata --> UndoSystem
    FileMetadata --> NavigationState
    FileMetadata --> SessionData
    FileMetadata --> Project
    
    Database --> Snapshot
    Snapshot --> KeyValueStore
    
    BinaryView -.analysis data.-> Snapshot
    UndoSystem -.transactions.-> Snapshot
```

**Sources:** [python/filemetadata.py:120-143](), [filemetadata.cpp:60-84](), [python/database.py:239-367](), [rust/src/project.rs:22-24]()

## FileMetadata: The State Hub

The `FileMetadata` class is the central object for managing file-level state. It coordinates access to the database, undo/redo system, navigation state, and BinaryViews.

### Core Responsibilities

| Responsibility | API Methods | Description |
|---------------|-------------|-------------|
| **File Identity** | `filename`, `original_filename`, `virtual_path` | Track file paths and virtual locations [python/filemetadata.py:190-218]() |
| **Modification State** | `modified`, `analysis_changed` | Monitor unsaved changes [filemetadata.cpp:162-171]() |
| **Database Access** | `database`, `create_database`, `open_existing_database` | Manage persistent storage [filemetadata.cpp:186-226]() |
| **Navigation** | `nav`, `navigate()` | Current UI position and handler [python/filemetadata.py:167-173]() |
| **Undo/Redo** | `begin_undo_actions()`, `commit_undo_actions()`, `undo()`, `redo()` | Transaction management [python/filemetadata.py:372-540]() |
| **Session State** | `session_id`, `set_default_session_data` | Transient per-session data [python/filemetadata.py:176-188]() |

### Key Properties and Methods

The `FileMetadata` object exposes several critical properties:

- **`filename`**: Current filename, either the `.bndb` path or the binary path [python/filemetadata.py:203-205]().
- **`original_filename`**: Original binary filename, preserved when using a database [python/filemetadata.py:190-196]().
- **`virtual_path`**: Path including container nesting (e.g., `archive.zip:folder/file.bin`) [filemetadata.cpp:132-138]().
- **`modified`**: Whether unsaved analysis changes exist [filemetadata.cpp:162-165]().
- **`session_id`**: Unique identifier for this file session [python/filemetadata.py:176-178]().

**Sources:** [python/filemetadata.py:166-257](), [filemetadata.cpp:102-175]()

### Navigation State

`FileMetadata` maintains the current view type and offset via a `NavigationHandler`. The UI uses this to synchronize across different view panes.

```mermaid
classDiagram
    class NavigationHandler {
        +GetCurrentView() string
        +GetCurrentOffset() uint64
        +Navigate(view, offset) bool
    }
    class FileMetadata {
        +SetNavigationHandler(handler)
        +GetCurrentView() string
        +GetCurrentOffset() uint64
    }
    class FileContext {
        +GetCurrentView() string
        +GetCurrentOffset() uint64
        +Navigate(view, offset) bool
    }
    NavigationHandler <|-- FileContext
    FileMetadata o-- NavigationHandler
```

**Sources:** [filemetadata.cpp:29-57](), [ui/filecontext.h:35-119]()

## Database System

The Binary Ninja Database (`.bndb`) format provides persistent storage for analysis data using a snapshot-based architecture.

### Database Components

```mermaid
graph TB
    subgraph "BNDB File"
        Database["Database<br/>(BNDatabase)"]
        GlobalKV["Global Key-Value<br/>(BNGetDatabaseGlobal)"]
        AnalysisCache["Analysis Cache<br/>(BNGetDatabaseAnalysisCache)"]
    end
    
    subgraph "Snapshot Tree"
        Snapshot1["Snapshot 1<br/>(Root)"]
        Snapshot2["Snapshot 2<br/>(Child)"]
        
        Snapshot1 --> Snapshot2
    end
    
    subgraph "Snapshot Contents"
        KVStore["KeyValueStore<br/>(BNGetSnapshotData)"]
        FileContents["File Contents<br/>(BNGetSnapshotFileContents)"]
        UndoData["Undo Data<br/>(BNGetSnapshotUndoEntries)"]
    end
    
    Database --> GlobalKV
    Database --> AnalysisCache
    Database --> Snapshot1
    
    Snapshot2 --> KVStore
    Snapshot2 --> FileContents
    Snapshot2 --> UndoData
```

**Sources:** [python/database.py:121-367](), [database.cpp:180-575]()

### Snapshot and KeyValueStore

Each `Snapshot` represents a point-in-time capture of analysis state [python/database.py:121](). Data is stored in a `KeyValueStore`, which manages serialized analysis data [python/database.py:30]().

- **`Snapshot.id`**: Unique numeric identifier [database.cpp:192-195]().
- **`Snapshot.data`**: Returns the `KeyValueStore` containing analysis data [python/database.py:227-233]().
- **`KeyValueStore.set_value(key, value)`**: Stores a value (as `DataBuffer`) in the store [python/database.py:76-78]().
- **`KeyValueStore.begin_namespace(name)`**: Enter a logical namespace for keys [database.cpp:138-141]().

**Sources:** [python/database.py:30-238](), [database.cpp:28-375]()

## Projects and Collaboration

Projects organize multiple files and folders into a `.bnpr` container. Collaboration features extend this to remote servers.

### Project Structure

```mermaid
graph LR
    Project["Project<br/>(BNProject)"]
    Folder["ProjectFolder<br/>(BNProjectFolder)"]
    File["ProjectFile<br/>(BNProjectFile)"]
    
    Project --> Folder
    Project --> File
    Folder --> Folder
    Folder --> File
```

- **`Project.create(path, name)`**: Creates a new project directory [rust/src/project.rs:47-52]().
- **`ProjectFile.path_on_disk`**: Path to the actual data (often a `.bndb` within the project) [python/project.py:100-106]().
- **`Project.push_folder(folder)`**: Synchronizes local folder changes to the project [rust/src/project.rs:142-144]().

**Sources:** [python/project.py:58-250](), [rust/src/project.rs:22-210](), [project.cpp:27-164]()

### Collaboration API

Enterprise users can push/pull databases to a remote server.

- **`PullDatabase(database, file, ...)`**: Fetches updates from a remote file into a local database [collaboration.cpp:71-91]().
- **`PushDatabase(database, file, ...)`**: Pushes local changes to the remote [collaboration.cpp:107-117]().
- **`IsCollaborationDatabase(database)`**: Checks if a database is linked to a remote [collaboration.cpp:31-34]().

**Sources:** [collaboration.cpp:31-213]()

## Undo/Redo System

The undo system manages transactions of analysis changes.

### Undoable Transaction Pattern

```python
# Python API: Transaction usage
with bv.undoable_transaction():
    bv.set_comment_at(0x401000, "Automated Comment")
    # Changes are committed on exit, or reverted on exception
```

- **`FileMetadata.begin_undo_actions()`**: Starts a new undoable transaction [python/filemetadata.py:372-383]().
- **`FileMetadata.commit_undo_actions(id)`**: Finalizes the transaction [python/filemetadata.py:408-417]().
- **`FileMetadata.revert_undo_actions(id)`**: Discards changes made since `begin_undo_actions` [python/filemetadata.py:431-440]().

**Sources:** [python/filemetadata.py:333-477](), [filemetadata.cpp:297-346](), [undoaction.cpp:28-88]()

## Persistence Workflows

### Database Creation and Saving

1. **Create Database**: `FileMetadata::CreateDatabase` initializes a `.bndb` from a `BinaryView` [filemetadata.cpp:192-195]().
2. **Auto-Snapshot**: `FileMetadata::SaveAutoSnapshot` creates a recovery point without a full user-initiated save [filemetadata.cpp:238-241]().
3. **Apply Snapshot**: `FileMetadata::ApplySnapshotData` restores analysis state from a `KeyValueStore` into a `BinaryView` [filemetadata.cpp:263-268]().

**Sources:** [filemetadata.cpp:192-268](), [python/filemetadata.py:579-631]()

### Summary Table: Persistence Entities

| Entity | Core Handle | Purpose |
|--------|-------------|---------|
| `FileMetadata` | `BNFileMetadata` | Session context and state hub [filemetadata.cpp:60]() |
| `Database` | `BNDatabase` | Manager for `.bndb` storage [database.cpp:377]() |
| `Snapshot` | `BNSnapshot` | Point-in-time analysis state [database.cpp:180]() |
| `KeyValueStore`| `BNKeyValueStore`| Low-level serialized data [database.cpp:28]() |
| `Project` | `BNProject` | Multi-file organization container [project.cpp:30]() |

**Sources:** [filemetadata.cpp](), [database.cpp](), [project.cpp]()

---

# Page: Intermediate Language System

# Intermediate Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/index.md](docs/about/index.md)
- [docs/about/privacy.md](docs/about/privacy.md)
- [docs/dev/archplatform-disassembly.md](docs/dev/archplatform-disassembly.md)
- [docs/dev/archplatform-lifting.md](docs/dev/archplatform-lifting.md)
- [docs/dev/archplatform-platform.md](docs/dev/archplatform-platform.md)
- [docs/dev/bnil-hlil.md](docs/dev/bnil-hlil.md)
- [docs/dev/bnil-llil.md](docs/dev/bnil-llil.md)
- [docs/dev/bnil-mlil.md](docs/dev/bnil-mlil.md)
- [docs/dev/bnil-modifying.md](docs/dev/bnil-modifying.md)
- [docs/dev/bnil-overview.md](docs/dev/bnil-overview.md)
- [docs/dev/flags.md](docs/dev/flags.md)
- [docs/dev/typelibraries.md](docs/dev/typelibraries.md)
- [docs/guide/types/attributes.md](docs/guide/types/attributes.md)
- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [python/highlevelil.py](python/highlevelil.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)

</details>



The Intermediate Language (IL) system is Binary Ninja's core analysis framework that represents program behavior through multiple levels of abstraction. This document covers the three IL levels (LLIL, MLIL, HLIL), their instruction structures, SSA forms, and how they integrate with the analysis pipeline.

For information about architecture plugins that perform IL lifting, see [Architecture Integration](#3.4). For details about the Function object that provides access to IL, see [Function Analysis](#2.2).

## IL Architecture Overview

Binary Ninja uses a multi-level IL architecture where each level provides progressively higher abstraction of program behavior. All three levels maintain bidirectional mappings, enabling analysis at any level while preserving precise relationships to assembly instructions.

```mermaid
graph TD
    Assembly["Assembly Instructions<br/>(Architecture-specific)"]
    LLIL["Low-Level IL (LLIL)<br/>Register-based operations"]
    LiftedIL["Lifted IL<br/>(LLIL with flag semantics)"]
    LLIL_SSA["LLIL SSA Form"]
    MLIL["Medium-Level IL (MLIL)<br/>Variable-based operations"]
    MLIL_SSA["MLIL SSA Form"]
    HLIL["High-Level IL (HLIL)<br/>Structured control flow"]
    HLIL_SSA["HLIL SSA Form"]
    PseudoC["Pseudo C<br/>(Text representation)"]
    
    Assembly -->|"Architecture::GetInstructionLowLevelIL"| LLIL
    LLIL -->|"Apply flag semantics"| LiftedIL
    LiftedIL -->|"BNGetLowLevelILSSAForm"| LLIL_SSA
    LLIL_SSA -->|"BNGetMediumLevelIL"| MLIL
    MLIL -->|"BNGetMediumLevelILSSAForm"| MLIL_SSA
    MLIL_SSA -->|"BNGetHighLevelIL"| HLIL
    HLIL -->|"BNGetHighLevelILSSAForm"| HLIL_SSA
    HLIL -->|"Render"| PseudoC
```

**IL Transformation Pipeline**: Assembly instructions are lifted to LLIL by architecture plugins, then progressively transformed to higher levels. Each level can be converted to SSA form for data flow analysis.

Sources: [python/lowlevelil.py:32-37](), [python/mediumlevelil.py:34-35](), [python/highlevelil.py:36-37](), [lowlevelil.cpp:40-43]()

### IL Level Characteristics

| Level | Representation | Key Characteristics | Primary Use Cases |
|-------|----------------|---------------------|-------------------|
| **LLIL** | Register operations | Architecture-independent register transfers, explicit stack operations | Architecture analysis, register tracking |
| **Lifted IL** | LLIL with flag semantics | Flag conditions resolved to boolean expressions | Conditional branch analysis |
| **MLIL** | Variable operations | Registers and stack slots unified into variables, implicit memory operations | Data flow analysis, type propagation |
| **HLIL** | Structured control flow | `if`, `while`, `for` constructs, decompiled expressions | Source code recovery, high-level analysis |

Sources: [python/lowlevelil.py:28-45](), [python/mediumlevelil.py:30-47](), [python/highlevelil.py:29-51]()

## IL Instruction Structure

All IL instructions share a common structure based on tree-based expressions. Each instruction consists of an operation type, operands, and metadata.

```mermaid
graph LR
    subgraph "IL Instruction Components"
        Instr["LowLevelILInstruction<br/>MediumLevelILInstruction<br/>HighLevelILInstruction"]
        Operation["operation: enum"]
        Size["size: int"]
        Address["address: uint64"]
        Operands["operands: array[ExpressionIndex]"]
        Attributes["attributes: int"]
        SourceOp["sourceOperand: int"]
    end
    
    Instr --> Operation
    Instr --> Size
    Instr --> Address
    Instr --> Operands
    Instr --> Attributes
    Instr --> SourceOp
```

**Core IL Instruction Structure**: All IL levels use similar structures with operation type, size, address, and operand indices.

Sources: [python/lowlevelil.py:294-312](), [python/mediumlevelil.py:178-185](), [python/highlevelil.py:124-131]()

### Instruction Representation

IL instructions are stored as two types of entities:

1. **Expressions** (`ExpressionIndex`): Tree nodes representing operations and their operands.
2. **Instructions** (`InstructionIndex`): Top-level statements that can have side effects.

```mermaid
graph TB
    subgraph "Expression vs Instruction"
        I0["Instruction 0: LLIL_SET_REG<br/>ExpressionIndex: 0"]
        E0["Expression 0: LLIL_SET_REG<br/>reg=eax, src=expr(1)"]
        E1["Expression 1: LLIL_ADD<br/>left=expr(2), right=expr(3)"]
        E2["Expression 2: LLIL_REG<br/>reg=ebx"]
        E3["Expression 3: LLIL_CONST<br/>value=5"]
        
        I0 -.maps to.-> E0
        E0 --> E1
        E1 --> E2
        E1 --> E3
    end
    
    subgraph "Core Structure"
        CS["CoreLowLevelILInstruction"]
        CSFields["operation: LowLevelILOperation<br/>attributes: int<br/>size: int<br/>operands: (index, index, index, index)<br/>address: uint64"]
        CS --> CSFields
    end
```

**Expression Tree Structure**: Instructions reference expressions which form trees. Each expression has an index and operation-specific operands.

Sources: [python/lowlevelil.py:47-51](), [python/mediumlevelil.py:50-53](), [python/highlevelil.py:56-59]()

### Accessing Instruction Operands

The IL API provides type-safe property accessors for instruction operands based on operation type:

```mermaid
graph LR
    subgraph "Python IL Instruction Properties"
        Inst["LowLevelILInstruction"]
        Props["Operation-specific properties"]
        
        SetReg["operation: LLIL_SET_REG"]
        DestProp["inst.dest → ILRegister"]
        SrcProp["inst.src → LowLevelILInstruction"]
        
        Add["operation: LLIL_ADD"]
        LeftProp["inst.left → LowLevelILInstruction"]
        RightProp["inst.right → LowLevelILInstruction"]
    end
    
    Inst --> Props
    Props --> SetReg
    Props --> Add
    SetReg --> DestProp
    SetReg --> SrcProp
    Add --> LeftProp
    Add --> RightProp
```

**Property-Based Operand Access**: Each operation type exposes specific properties that decode operands into appropriate types (registers, expressions, constants, etc.).

Sources: [lowlevelilinstruction.cpp:57-112](), [mediumlevelilinstruction.cpp:56-99](), [highlevelilinstruction.cpp:57-95]()

## Low-Level IL (LLIL)

LLIL is the first IL level generated by architecture plugins. It represents assembly instructions in an architecture-independent form while maintaining register-level granularity.

### LLIL Operations

LLIL defines operations for register manipulation, memory access, control flow, and arithmetic:

```mermaid
graph TB
    subgraph "LLIL Operation Categories"
        RegOps["Register Operations<br/>LLIL_SET_REG<br/>LLIL_REG<br/>LLIL_SET_REG_SPLIT<br/>LLIL_REG_SPLIT"]
        
        MemOps["Memory Operations<br/>LLIL_LOAD<br/>LLIL_STORE<br/>LLIL_PUSH<br/>LLIL_POP"]
        
        ArithOps["Arithmetic Operations<br/>LLIL_ADD, LLIL_SUB<br/>LLIL_MUL, LLIL_DIV<br/>LLIL_AND, LLIL_OR, LLIL_XOR<br/>LLIL_LSL, LLIL_LSR, LLIL_ASR"]
        
        FlagOps["Flag Operations<br/>LLIL_SET_FLAG<br/>LLIL_FLAG<br/>LLIL_FLAG_COND<br/>LLIL_FLAG_GROUP"]
        
        ControlOps["Control Flow<br/>LLIL_JUMP<br/>LLIL_JUMP_TO<br/>LLIL_CALL<br/>LLIL_RET<br/>LLIL_IF<br/>LLIL_GOTO"]
    end
```

**LLIL Operation Types**: LLIL provides operations organized into categories for different instruction behaviors.

Sources: [python/lowlevelil.py:28-45](), [lowlevelilinstruction.h:197-240]()

### LLIL Register and Flag Representation

LLIL uses architecture-specific register and flag indices wrapped in type-safe objects:

```mermaid
graph LR
    subgraph "LLIL Register Types"
        ILReg["ILRegister"]
        RegArch["arch: Architecture"]
        RegIdx["index: RegisterIndex"]
        RegName["name: RegisterName"]
        
        ILReg --> RegArch
        ILReg --> RegIdx
        ILReg --> RegName
    end
    
    subgraph "LLIL Flag Types"
        ILFlag["ILFlag"]
        FlagArch["arch: Architecture"]
        FlagIdx["index: FlagIndex"]
        FlagName["name: FlagName"]
        
        ILFlag --> FlagArch
        ILFlag --> FlagIdx
        ILFlag --> FlagName
    end
```

**Register and Flag Representation**: LLIL uses index-based references with architecture context, supporting both architectural and temporary registers/flags.

Sources: [python/lowlevelil.py:96-132](), [python/lowlevelil.py:158-181]()

## Medium-Level IL (MLIL)

MLIL transforms LLIL's register-based operations into variable-based operations, providing a more abstract view of program behavior.

### MLIL Key Transformations

MLIL applies several transformations to LLIL:

1. **Register to Variable Mapping**: Multiple registers and stack locations unified into variables.
2. **Stack Frame Analysis**: Stack offset calculations resolved to variables.
3. **Memory Operations**: Implicit loads/stores for variable access.
4. **Call Argument Recognition**: Parameters identified from calling convention.

Sources: [python/mediumlevelil.py:69-85](), [mediumlevelil.cpp:69-114]()

### MLIL Variables

MLIL introduces the `Variable` concept that unifies storage locations:

```mermaid
graph LR
    subgraph "Variable Types"
        Var["Variable"]
        Type["type: VariableSourceType"]
        Storage["storage: int"]
    end
    
    subgraph "SSA Form"
        SSAVar["SSAVariable"]
        SVar["var: Variable"]
        SVer["version: int"]
        SSAVar --> SVar
        SSAVar --> SVer
    end
```

**MLIL Variable Structure**: Variables abstract storage locations and can represent registers, stack offsets, or flags. SSA variables add a versioning layer.

Sources: [python/mediumlevelil.py:92-136](), [mediumlevelilinstruction.h:67-89]()

## High-Level IL (HLIL)

HLIL represents the highest level of abstraction, producing structured control flow similar to source code.

### HLIL Control Flow Structures

HLIL transforms unstructured control flow (gotos, conditional branches) into structured constructs:

```mermaid
graph TB
    subgraph "Control Flow Constructs"
        If["HLIL_IF<br/>(condition, true_expr, false_expr)"]
        While["HLIL_WHILE<br/>(condition, body)"]
        DoWhile["HLIL_DO_WHILE<br/>(body, condition)"]
        For["HLIL_FOR<br/>(init, condition, update, body)"]
        Switch["HLIL_SWITCH<br/>(condition, cases, default)"]
    end
```

**Structured Control Flow**: HLIL provides high-level control flow constructs that closely match source code patterns.

Sources: [python/highlevelil.py:155-166](), [highlevelilinstruction.cpp:134-141]()

## SSA Forms

All three IL levels support Static Single Assignment (SSA) form, which is essential for data flow analysis. In SSA form, each variable is assigned exactly once, and phi functions merge values from different control flow paths.

### SSA Variable Representation

SSA variables pair a base variable with a version number:

```mermaid
graph LR
    subgraph "SSA Variable Structure"
        SSAVar["SSAVariable"]
        BaseVar["var: Variable"]
        Version["version: int"]
        
        SSAVar --> BaseVar
        SSAVar --> Version
    end
```

**SSA Variable Components**: Each SSA variable combines a base variable with a version number and provides access to definition and use sites.

Sources: [python/mediumlevelil.py:92-136](), [lowlevelilinstruction.h:93-106]()

## IL Mappings and Navigation

Binary Ninja maintains precise mappings between IL levels, enabling navigation from assembly to high-level representations and vice versa.

### Instruction Mappings

Each IL level provides methods to map to other levels:

```mermaid
graph TB
    subgraph "IL Level Mappings"
        LLIL_Inst["LLIL Instruction"]
        MLIL_Inst["MLIL Instruction"]
        
        LLIL_Inst -->|"llil_instr.mlil"| MLIL_Inst
        MLIL_Inst -->|"mlil_instr.llil"| LLIL_Inst
    end
```

**Bidirectional IL Mappings**: Instructions can be mapped upward (to higher abstraction) or downward (to lower abstraction) using core mapping structures.

Sources: [python/mediumlevelil.py:69-88](), [mediumlevelil.cpp:119-181]()

### Expression Index vs Instruction Index

IL uses two index types for different purposes:

- **ExpressionIndex**: Identifies tree nodes representing operations.
- **InstructionIndex**: Identifies top-level statements that can be navigated sequentially.

Sources: [python/lowlevelil.py:47-49](), [python/mediumlevelil.py:50-52](), [python/highlevelil.py:56-58]()

## Accessing IL from the API

IL is accessed primarily through the `Function` object, which provides methods for each IL level.

### Python IL Access

IL functions are iterable and provide indexing access to instructions:

```mermaid
graph LR
    subgraph "IL Iteration Methods"
        DirectIter["for instr in func.llil:"]
        IndexAccess["instr = func.llil[index]"]
    end
```

Sources: [python/lowlevelil.py:54](), [python/mediumlevelil.py:54-55](), [python/highlevelil.py:60-61]()

### C++ IL Access

C++ IL functions are obtained through reference-counted pointers:

Sources: [lowlevelil.cpp:40-43](), [mediumlevelil.cpp:184-187](), [highlevelil.cpp:35-38]()

---

## Summary

The IL system is Binary Ninja's core analysis framework providing three levels of abstraction:

- **LLIL**: Architecture-independent register operations.
- **MLIL**: Variable-based operations with implicit memory access.
- **HLIL**: Structured control flow with high-level programming constructs.

Each level supports SSA form for data flow analysis and maintains precise bidirectional mappings to other levels.

Sources: [python/lowlevelil.py:1-45](), [python/mediumlevelil.py:1-47](), [python/highlevelil.py:1-51](), [lowlevelil.cpp:1-50]()

---

# Page: IL Architecture

# IL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/index.md](docs/about/index.md)
- [docs/about/privacy.md](docs/about/privacy.md)
- [docs/dev/archplatform-disassembly.md](docs/dev/archplatform-disassembly.md)
- [docs/dev/archplatform-lifting.md](docs/dev/archplatform-lifting.md)
- [docs/dev/archplatform-platform.md](docs/dev/archplatform-platform.md)
- [docs/dev/bnil-hlil.md](docs/dev/bnil-hlil.md)
- [docs/dev/bnil-llil.md](docs/dev/bnil-llil.md)
- [docs/dev/bnil-mlil.md](docs/dev/bnil-mlil.md)
- [docs/dev/bnil-modifying.md](docs/dev/bnil-modifying.md)
- [docs/dev/bnil-overview.md](docs/dev/bnil-overview.md)
- [docs/dev/flags.md](docs/dev/flags.md)
- [docs/dev/typelibraries.md](docs/dev/typelibraries.md)
- [docs/guide/types/attributes.md](docs/guide/types/attributes.md)
- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [python/commonil.py](python/commonil.py)
- [python/examples/wf_test_copy_expr.py](python/examples/wf_test_copy_expr.py)
- [python/highlevelil.py](python/highlevelil.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)

</details>



This document describes Binary Ninja's multi-level Intermediate Language (IL) architecture, including the three primary IL representations (LLIL, MLIL, HLIL), their relationships, and how they integrate with the analysis system. For details about specific IL instruction types and their operands, see [IL Instruction Classes](#3.2). For information about SSA transformations and mappings between IL levels, see [IL Transformations and SSA](#3.3). For how architecture plugins lift disassembly to IL, see [Architecture Integration](#3.4).

## Overview

Binary Ninja uses a three-tier IL system to progressively abstract machine code into higher-level representations suitable for analysis and decompilation. Each level serves a distinct purpose:

| IL Level | Abbreviation | Primary Abstraction | Register Model | Control Flow |
|----------|--------------|---------------------|----------------|--------------|
| Low Level IL | LLIL | Architecture-independent operations | Register-based | Basic branching |
| Medium Level IL | MLIL | Variables and expressions | Variable-based | Basic branching |
| High Level IL | HLIL | Structured programming constructs | Variable-based | Structured (if/while/for) |

Each IL level is accessible in both a non-SSA form and an SSA form, providing six total representations for analysis. The `Function` object serves as the primary entry point for accessing all IL representations.

**IL Level Progression**

```mermaid
graph LR
    ASM["Assembly<br/>(Architecture-specific)"]
    LLIL["LLIL<br/>BNLowLevelILFunction"]
    MLIL["MLIL<br/>BNMediumLevelILFunction"]
    HLIL["HLIL<br/>BNHighLevelILFunction"]
    PseudoC["Pseudo C<br/>(Language Representation)"]
    
    ASM -->|Lifting| LLIL
    LLIL -->|Expression Building| MLIL
    MLIL -->|AST Construction| HLIL
    HLIL -->|Text Generation| PseudoC
    
    LLIL -.->|Bidirectional Mapping| MLIL
    MLIL -.->|Bidirectional Mapping| HLIL
```

Sources: [python/lowlevelil.py:32-34](), [python/mediumlevelil.py:34-35](), [python/highlevelil.py:36-37]()

## Low Level IL (LLIL)

Low Level IL is the first IL representation after architecture-specific disassembly. It provides an architecture-independent view of machine operations while maintaining low-level semantics.

### Core Characteristics

- **Register-based**: Operations work directly with registers, stacks, and flags ([python/lowlevelil.py:96-181]()).
- **Architecture-independent**: Generic operations replace architecture-specific instructions.
- **Size-explicit**: Operations include explicit size information in the `CoreLowLevelILInstruction` structure ([python/lowlevelil.py:283-300]()).
- **Flag-aware**: Models flag register behavior explicitly using `ILFlag`, `ILSemanticFlagClass`, and `ILSemanticFlagGroup` ([python/lowlevelil.py:158-212]()).

The `LowLevelILFunction` class ([python/lowlevelil.py:1079-1371]()) manages LLIL representations. Each instruction is represented by a `LowLevelILInstruction` object ([python/lowlevelil.py:315-624]()) containing operation type, operands, and metadata.

### LLIL Forms

LLIL is available in two forms:

1. **Non-SSA LLIL**: Direct translation from assembly with register aliasing.
2. **SSA LLIL**: Static Single Assignment form where each register write creates a new version, accessible via `LowLevelILFunction.ssa_form` ([python/lowlevelil.py:1181-1184]()).

LLIL operations are defined in the `LowLevelILOperation` enum ([python/enums.py:1-100]()), which includes operations for:
- Register operations (`LLIL_SET_REG`, `LLIL_REG`)
- Memory operations (`LLIL_LOAD`, `LLIL_STORE`)
- Arithmetic and Control flow (`LLIL_JUMP`, `LLIL_CALL`, `LLIL_RET`)
- SSA-specific operations (`LLIL_REG_SSA`, `LLIL_REG_PHI`)

### LLIL Example Structure

```mermaid
graph TB
    LLILFunc["LowLevelILFunction<br/>BNLowLevelILFunction"]
    InstrList["Instruction Array<br/>LowLevelILInstruction"]
    BasicBlocks["Basic Blocks<br/>LowLevelILBasicBlock"]
    
    Instr1["LLIL_SET_REG<br/>rax = LLIL_LOAD(rbp - 8)"]
    Instr2["LLIL_SET_REG<br/>rbx = LLIL_ADD(rax, 1)"]
    Instr3["LLIL_CALL<br/>printf"]
    
    LLILFunc --> InstrList
    LLILFunc --> BasicBlocks
    InstrList --> Instr1
    InstrList --> Instr2
    InstrList --> Instr3
```

Sources: [python/lowlevelil.py:1079-1371](), [lowlevelil.cpp:40-50](), [python/lowlevelil.py:283-300]()

## Medium Level IL (MLIL)

Medium Level IL abstracts away register-level details, introducing variables and higher-level expressions. MLIL is the preferred representation for most program analysis tasks.

### Core Characteristics

- **Variable-based**: Replaces registers with logical `Variable` objects ([python/variable.py:40-180]()).
- **Expression trees**: Complex operations represented as expression trees.
- **Type-aware**: Integrates type information into operations.
- **Memory simplification**: Coalesces register operations into variable accesses.

The `MediumLevelILFunction` class ([python/mediumlevelil.py:848-1114]()) manages MLIL representations. Each instruction is a `MediumLevelILInstruction` ([python/mediumlevelil.py:192-595]()) that may contain nested expression trees.

### Variable Model

MLIL introduces the `Variable` abstraction, which represents stack, register, or flag storage. In SSA form, variables become `SSAVariable` objects ([python/mediumlevelil.py:92-136]()) that include version numbers.

### MLIL Forms

1. **Non-SSA MLIL**: Variable-based with potential aliasing.
2. **SSA MLIL**: SSA form with variable versioning and phi nodes ([python/mediumlevelil.py:954-957]()).
3. **Mapped MLIL**: Maps to source function addresses for improved navigation.

MLIL operations are defined in `MediumLevelILOperation` ([python/enums.py:1-100]()), including operations for:
- Variable operations (`MLIL_SET_VAR`, `MLIL_VAR`)
- Memory operations (`MLIL_LOAD`, `MLIL_STORE`)
- Control flow (`MLIL_IF`, `MLIL_GOTO`)

### MLIL Variable Transformation

```mermaid
graph LR
    subgraph "LLIL Level"
        L1["LLIL_SET_REG<br/>rax = LLIL_LOAD(rbp - 8)"]
        L2["LLIL_SET_REG<br/>rbx = LLIL_ADD(rax, 1)"]
    end
    
    subgraph "MLIL Level"
        M1["MLIL_SET_VAR<br/>var_10 = MLIL_VAR(arg1)"]
        M2["MLIL_SET_VAR<br/>var_8 = MLIL_ADD(var_10, 1)"]
    end
    
    L1 -.->|"Lifting"| M1
    L2 -.->|"Lifting"| M2
```

Sources: [python/mediumlevelil.py:848-1114](), [mediumlevelil.cpp:184-210](), [python/mediumlevelil.py:92-136]()

## High Level IL (HLIL)

High Level IL is the highest-level representation, featuring structured control flow and high-level programming constructs suitable for decompilation.

### Core Characteristics

- **Structured control flow**: `if`, `while`, `for`, `switch` statements replace gotos ([python/highlevelil.py:156-166]()).
- **AST-based**: Represents code as an abstract syntax tree.
- **Decompiler output**: Source for pseudo-C text generation.
- **Type-rich**: Full integration of type information and type propagation.

The `HighLevelILFunction` class ([python/highlevelil.py:1143-1391]()) manages HLIL representations. Each instruction is a `HighLevelILInstruction` ([python/highlevelil.py:143-152]()) that forms part of an AST structure.

### HLIL Forms

1. **Non-SSA HLIL**: Structured representation.
2. **SSA HLIL**: SSA form with structured control flow ([python/highlevelil.py:1255-1258]()).

HLIL operations are defined in `HighLevelILOperation` ([python/enums.py:1-100]()), including:
- Variable operations (`HLIL_VAR`, `HLIL_VAR_INIT`, `HLIL_ASSIGN`)
- Control flow structures (`HLIL_IF`, `HLIL_WHILE`, `HLIL_FOR`, `HLIL_SWITCH`)
- Expressions (`HLIL_CALL`, `HLIL_DEREF`)

### HLIL Control Flow Structuring

```mermaid
graph TB
    subgraph "MLIL Level"
        M1["MLIL_IF<br/>condition"]
        M2["MLIL_GOTO<br/>label_1"]
        M3["MLIL_GOTO<br/>label_2"]
    end
    
    subgraph "HLIL Level"
        H1["HLIL_IF<br/>condition"]
        H2["HLIL_BLOCK<br/>then branch"]
        H3["HLIL_BLOCK<br/>else branch"]
    end
    
    M1 --> M2
    M1 --> M3
    M1 -.->|"Structure Analysis"| H1
    H1 --> H2
    H1 --> H3
```

Sources: [python/highlevelil.py:1143-1391](), [highlevelil.cpp:35-45](), [python/highlevelil.py:156-166]()

## SSA Forms

Static Single Assignment (SSA) form ensures each variable is assigned exactly once. This is available for all three IL levels.

### SSA Concepts

**Register/Variable Versioning**: Each write creates a new version:
- `SSARegister` ([python/lowlevelil.py:246-252]()): Register + version.
- `SSAVariable` ([python/mediumlevelil.py:92-136]()): Variable + version.

**Phi Functions**: Merge different versions at control flow join points:
- `HLIL_WHILE_SSA` includes `condition_phi` ([python/highlevelil.py:160]()).
- `MLIL_VAR_PHI` and `LLIL_REG_PHI` handle merges for variables and registers respectively.

**SSA Form Availability**

```mermaid
graph TB
    LLIL["LLIL<br/>LowLevelILFunction"]
    LLIL_SSA["LLIL SSA<br/>ssa_form"]
    
    MLIL["MLIL<br/>MediumLevelILFunction"]
    MLIL_SSA["MLIL SSA<br/>ssa_form"]
    
    HLIL["HLIL<br/>HighLevelILFunction"]
    HLIL_SSA["HLIL SSA<br/>ssa_form"]
    
    LLIL <-->|"LowLevelILFunction.ssa_form"| LLIL_SSA
    MLIL <-->|"MediumLevelILFunction.ssa_form"| MLIL_SSA
    HLIL <-->|"HighLevelILFunction.ssa_form"| HLIL_SSA
```

Sources: [python/lowlevelil.py:1181-1184](), [python/mediumlevelil.py:954-957](), [python/highlevelil.py:1255-1258]()

## IL Level Relationships and Mappings

The IL levels maintain bidirectional mappings. `MediumLevelILFunction` provides specific methods to retrieve these maps:
- `GetLLILSSAToMLILInstrMap`: Maps LLIL SSA instructions to MLIL instructions ([mediumlevelil.cpp:69-114]()).
- `GetLLILSSAToMLILExprMap`: Maps LLIL SSA expressions to MLIL expressions ([mediumlevelil.cpp:117-181]()).

### Instruction Mapping Architecture

```mermaid
graph TB
    subgraph "Function Object"
        Func["BNFunction"]
    end
    
    subgraph "IL Functions"
        LLIL_F["LowLevelILFunction<br/>BNLowLevelILFunction"]
        MLIL_F["MediumLevelILFunction<br/>BNMediumLevelILFunction"]
        HLIL_F["HighLevelILFunction<br/>BNHighLevelILFunction"]
    end
    
    subgraph "Mapping Logic"
        L2M["LLIL->MLIL Map<br/>GetLLILSSAToMLILInstrMap"]
        M2L["MLIL->LLIL Map<br/>GetLowLevelILInstructionIndex"]
    end
    
    Func --> LLIL_F
    Func --> MLIL_F
    Func --> HLIL_F
    
    LLIL_F -.-> L2M
    L2M -.-> MLIL_F
    MLIL_F -.-> M2L
    M2L -.-> LLIL_F
```

Sources: [mediumlevelil.cpp:69-114](), [mediumlevelil.cpp:117-181](), [python/mediumlevelil.py:848-860]()

## IL Instruction Structure

All IL instructions share a common base structure through `BaseILInstruction` ([python/commonil.py:42-51]()), providing:
- Virtual address of the original instruction.
- Operation type and size.
- Expression index within the IL function.

### Common Instruction Fields

Each IL instruction contains:

```mermaid
graph TB
    ILInstr["IL Instruction Object"]
    
    Core["Core Fields"]
    OpType["operation: ILOperation"]
    ExprIdx["expr_index: ExpressionIndex"]
    InstrIdx["instr_index: InstructionIndex"]
    Size["size: int"]
    
    Meta["Metadata"]
    Addr["address: int"]
    SrcOp["source_operand: int"]
    
    Operands["Operands"]
    Op["operands: tuple"]
    
    ILInstr --> Core
    ILInstr --> Meta
    ILInstr --> Operands
    
    Core --> OpType
    Core --> ExprIdx
    Core --> InstrIdx
    Core --> Size
    
    Meta --> Addr
    Meta --> SrcOp
    
    Operands --> Op
```

Sources: [python/lowlevelil.py:283-300](), [python/mediumlevelil.py:178-190](), [python/highlevelil.py:124-141]()

---

# Page: IL Instruction Classes

# IL Instruction Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [python/highlevelil.py](python/highlevelil.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)
- [rust/src/data_buffer.rs](rust/src/data_buffer.rs)
- [rust/src/high_level_il.rs](rust/src/high_level_il.rs)
- [rust/src/high_level_il/function.rs](rust/src/high_level_il/function.rs)
- [rust/src/high_level_il/instruction.rs](rust/src/high_level_il/instruction.rs)
- [rust/src/high_level_il/lift.rs](rust/src/high_level_il/lift.rs)
- [rust/src/high_level_il/operation.rs](rust/src/high_level_il/operation.rs)
- [rust/src/high_level_il/token_emitter.rs](rust/src/high_level_il/token_emitter.rs)
- [rust/src/interaction.rs](rust/src/interaction.rs)
- [rust/src/language_representation.rs](rust/src/language_representation.rs)
- [rust/src/line_formatter.rs](rust/src/line_formatter.rs)
- [rust/src/logger.rs](rust/src/logger.rs)
- [rust/src/low_level_il.rs](rust/src/low_level_il.rs)
- [rust/src/low_level_il/block.rs](rust/src/low_level_il/block.rs)
- [rust/src/low_level_il/expression.rs](rust/src/low_level_il/expression.rs)
- [rust/src/low_level_il/function.rs](rust/src/low_level_il/function.rs)
- [rust/src/low_level_il/instruction.rs](rust/src/low_level_il/instruction.rs)
- [rust/src/low_level_il/lifting.rs](rust/src/low_level_il/lifting.rs)
- [rust/src/low_level_il/operation.rs](rust/src/low_level_il/operation.rs)
- [rust/src/medium_level_il/block.rs](rust/src/medium_level_il/block.rs)
- [rust/src/medium_level_il/function.rs](rust/src/medium_level_il/function.rs)
- [rust/src/medium_level_il/instruction.rs](rust/src/medium_level_il/instruction.rs)
- [rust/src/medium_level_il/lift.rs](rust/src/medium_level_il/lift.rs)
- [rust/src/medium_level_il/operation.rs](rust/src/medium_level_il/operation.rs)
- [rust/src/render_layer.rs](rust/src/render_layer.rs)
- [rust/src/variable.rs](rust/src/variable.rs)
- [rust/tests/high_level_il.rs](rust/tests/high_level_il.rs)
- [rust/tests/language_representation.rs](rust/tests/language_representation.rs)
- [rust/tests/low_level_il.rs](rust/tests/low_level_il.rs)
- [rust/tests/medium_level_il.rs](rust/tests/medium_level_il.rs)
- [rust/tests/platform.rs](rust/tests/platform.rs)
- [rust/tests/render_layer.rs](rust/tests/render_layer.rs)

</details>



This page documents the instruction class hierarchies and operand handling mechanisms used across Binary Ninja's three-tier Intermediate Language (IL) system. Each IL level (LLIL, MLIL, HLIL) has its own instruction class hierarchy that provides type-safe access to instruction operands and metadata.

For information about the overall IL architecture and transformations between IL levels, see [IL Architecture](#3.1). For details on SSA form generation and transformations, see [IL Transformations and SSA](#3.3).

## Instruction Class Hierarchy

Each IL level defines a parallel class hierarchy for representing instructions. The hierarchy follows a consistent pattern across all three levels:

### Class Structure Diagram

```mermaid
graph TB
    subgraph "Low Level IL"
        LLILBase["LowLevelILInstructionBase<br/>(BNLowLevelILInstruction)"]
        LLILInstr["LowLevelILInstruction"]
        LLILConst["LowLevelILConstantInstruction"]
        LLILOneOp["LowLevelILOneOperandInstruction"]
        LLILTwoOp["LowLevelILTwoOperandInstruction"]
        LLILAccessor["LowLevelILInstructionAccessor&lt;N&gt;"]
        
        LLILBase --> LLILInstr
        LLILBase --> LLILConst
        LLILBase --> LLILOneOp
        LLILBase --> LLILTwoOp
        LLILBase --> LLILAccessor
    end
    
    subgraph "Medium Level IL"
        MLILBase["MediumLevelILInstructionBase<br/>(BNMediumLevelILInstruction)"]
        MLILInstr["MediumLevelILInstruction"]
        MLILConst["MediumLevelILConstantInstruction"]
        MLILOneOp["MediumLevelILOneOperandInstruction"]
        MLILTwoOp["MediumLevelILTwoOperandInstruction"]
        MLILAccessor["MediumLevelILInstructionAccessor&lt;N&gt;"]
        
        MLILBase --> MLILInstr
        MLILBase --> MLILConst
        MLILBase --> MLILOneOp
        MLILBase --> MLILTwoOp
        MLILBase --> MLILAccessor
    end
    
    subgraph "High Level IL"
        HLILBase["HighLevelILInstructionBase<br/>(BNHighLevelILInstruction)"]
        HLILInstr["HighLevelILInstruction"]
        HLILConst["HighLevelILConstantInstruction"]
        HLILOneOp["HighLevelILOneOperandInstruction"]
        HLILTwoOp["HighLevelILTwoOperandInstruction"]
        HLILAccessor["HighLevelILInstructionAccessor&lt;N&gt;"]
        
        HLILBase --> HLILInstr
        HLILBase --> HLILConst
        HLILBase --> HLILOneOp
        HLILBase --> HLILTwoOp
        HLILBase --> HLILAccessor
    end
```

**Sources:**
- [lowlevelilinstruction.h:48-55]()
- [mediumlevelilinstruction.h:49-62]()
- [highlevelilinstruction.h:51-63]()

### Base Instruction Classes

Each IL level has a base class that wraps the C API structure and provides common functionality. These classes are typically defined in `*ilinstruction.h` and implemented in `*ilinstruction.cpp`.

| IL Level | Base Class | C Structure | Header Location |
|----------|------------|-------------|-----------------|
| LLIL | `LowLevelILInstruction` | `BNLowLevelILInstruction` | [lowlevelilinstruction.h:51]() |
| MLIL | `MediumLevelILInstruction` | `BNMediumLevelILInstruction` | [mediumlevelilinstruction.h:52]() |
| HLIL | `HighLevelILInstruction` | `BNHighLevelILInstruction` | [highlevelilinstruction.h:54]() |

The base classes include core metadata such as the `operation`, `address`, `size`, and the `operands` array.

**Sources:**
- [lowlevelil.py:236-242]()
- [mediumlevelil.py:177-185]()
- [highlevelil.py:124-132]()

## Operand Type System

IL instructions use a sophisticated operand system that provides type-safe access to instruction parameters. Each IL level defines its own set of operand types and usages.

### Operand Types and Usage Mappings

```mermaid
graph LR
    subgraph "Natural Language / Semantic Space"
        SourceExpr["SourceExprLowLevelOperandUsage"]
        DestExpr["DestExprLowLevelOperandUsage"]
        LeftExpr["LeftExprLowLevelOperandUsage"]
        RightExpr["RightExprLowLevelOperandUsage"]
        SourceReg["SourceRegisterLowLevelOperandUsage"]
        DestReg["DestRegisterLowLevelOperandUsage"]
        ConstOp["ConstantLowLevelOperandUsage"]
    end
    
    subgraph "Code Entity Space (Storage Types)"
        ExprType["ExprLowLevelOperand"]
        RegType["RegisterLowLevelOperand"]
        IntType["IntegerLowLevelOperand"]
        IndexType["IndexLowLevelOperand"]
        ListType["ExprListLowLevelOperand"]
    end
    
    SourceExpr --> ExprType
    DestExpr --> ExprType
    LeftExpr --> ExprType
    RightExpr --> ExprType
    SourceReg --> RegType
    DestReg --> RegType
    ConstOp --> IntType
```

Each IL level maintains static `constexpr` sorted arrays that associate operand usages with their types. These arrays enable efficient lookup of operand types:

**Type-for-Usage Mapping Structure** ([mediumlevelilinstruction.cpp:45-54]()):
```cpp
struct OperandUsageType
{
    MediumLevelILOperandUsage usage;
    MediumLevelILOperandType type;

    constexpr auto operator<=>(const OperandUsageType& other) const
    {
        return usage <=> other.usage;
    }
};
```

**Medium Level IL Type Mappings** ([mediumlevelilinstruction.cpp:56-99]()):
```cpp
static constexpr std::array s_operandTypeForUsage = {
    OperandUsageType{SourceExprMediumLevelOperandUsage, ExprMediumLevelOperand},
    OperandUsageType{SourceVariableMediumLevelOperandUsage, VariableMediumLevelOperand},
    OperandUsageType{SourceSSAVariableMediumLevelOperandUsage, SSAVariableMediumLevelOperand},
    // ... sorted by usage value
};
```

**Sources:**
- [mediumlevelilinstruction.cpp:45-102]()
- [lowlevelilinstruction.cpp:46-116]()
- [highlevelilinstruction.cpp:46-97]()

### Low Level IL Operand Types

LLIL defines operand types specific to register-level operations:

| Operand Type | Description |
|--------------|-------------|
| `ExprLowLevelOperand` | Expression index (nested IL) |
| `RegisterLowLevelOperand` | Architecture register index |
| `RegisterStackLowLevelOperand` | Register stack index |
| `FlagLowLevelOperand` | Architecture flag index |
| `SSARegisterLowLevelOperand` | SSA register (index + version) |
| `SSAFlagLowLevelOperand` | SSA flag (index + version) |
| `IntrinsicLowLevelOperand` | Architecture-defined intrinsic |

**Sources:**
- [lowlevelilinstruction.h:167-192]()
- [lowlevelilinstruction.cpp:57-112]()

### Medium Level IL Operand Types

MLIL uses variable-based operand types, abstracting away architecture-specific registers:

| Operand Type | Description |
|--------------|-------------|
| `VariableMediumLevelOperand` | High-level variable identifier |
| `SSAVariableMediumLevelOperand` | SSA variable (Variable + version) |
| `ConstantDataMediumLevelOperand` | Buffer of constant data |
| `IndexListMediumLevelOperand` | List of indices (e.g., memory versions) |
| `VariableListMediumLevelOperand` | List of variables (e.g., call parameters) |

**Sources:**
- [mediumlevelilinstruction.h:94-109]()
- [mediumlevelilinstruction.cpp:57-99]()

## List and Collection Classes

IL instructions often have operands that are lists of values (expressions, registers, variables, etc.). Each IL level provides specialized list classes for efficient iteration.

### List Class Implementation

Lists are implemented using a linked-instruction pattern. Instructions have an `operands` array with a fixed size (e.g., 5 or 6). When a list requires more slots, the last slot contains an index to another instruction that continues the list.

**Medium Level IL Integer List Iterator** ([mediumlevelilinstruction.cpp:320-333]()):
```cpp
MediumLevelILIntegerList::ListIterator& MediumLevelILIntegerList::ListIterator::operator++()
{
    count--;
    if (count == 0)
        return *this;

    operand++;
    if (operand >= 4) // MLIL continuation slot is at index 4
    {
        operand = 0;
        instr = function->GetRawExpr((size_t)instr.operands[4]);
    }
    return *this;
}
```

**Sources:**
- [mediumlevelilinstruction.cpp:320-333]()
- [lowlevelilinstruction.cpp:597-614]()
- [highlevelilinstruction.h:184-208]()

## SSA-Specific Types

SSA (Static Single Assignment) form requires types to represent versioned entities.

### SSA Variable Mapping

```mermaid
graph TB
    subgraph "Natural Language Concept"
        VerReg["Versioned Register"]
        VerVar["Versioned Variable"]
    end

    subgraph "Code Entities (LLIL)"
        SSAReg["SSARegister {reg, version}"]
        SSAFlag["SSAFlag {flag, version}"]
    end

    subgraph "Code Entities (MLIL/HLIL)"
        SSAVar["SSAVariable {var, version}"]
        CoreVar["variable.Variable"]
    end

    VerReg --> SSAReg
    VerVar --> SSAVar
    SSAVar --> CoreVar
```

**SSAVariable (MLIL/HLIL)** ([mediumlevelilinstruction.h:67-89]()):
```cpp
struct SSAVariable
{
    Variable var;
    size_t version = 0;
    // ... operators for comparison and hashing
};
```

**SSARegister (LLIL)** ([lowlevelilinstruction.h:93-106]()):
```cpp
struct SSARegister
{
    uint32_t reg;
    size_t version;
};
```

**Sources:**
- [mediumlevelilinstruction.h:67-89]()
- [lowlevelilinstruction.h:93-106]()
- [mediumlevelil.py:92-97]()

## Instruction Access Patterns

The Binary Ninja API provides several ways to access instruction data, from raw index-based access to high-level Pythonic attributes.

### Accessor Specializations

Each IL operation has a specialized accessor class. For example, an `HLIL_CALL` instruction has a specific accessor that knows operand 0 is the target and operand 1 is the parameter list.

**HLIL_CALL Accessor** ([highlevelilinstruction.h:1241-1245]()):
```cpp
template <>
struct HighLevelILInstructionAccessor<HLIL_CALL> : public HighLevelILInstructionBase
{
    HighLevelILInstruction GetDestExpr() const { return GetRawOperandAsExpr(0); }
    HighLevelILInstructionList GetParameterExprs() const { return GetRawOperandAsExprList(1); }
};
```

**Sources:**
- [highlevelilinstruction.h:1241-1245]()
- [mediumlevelilinstruction.h:1361-1372]()
- [lowlevelilinstruction.h:1223-1234]()

### Detailed Operands API (Python)

In Python, instructions are dynamically populated with attributes based on their operation. The `ILOperations` mapping defines these relationships.

**HLIL Operation Mapping** ([highlevelil.py:155-161]()):
```python
ILOperations: ClassVar[Mapping[HighLevelILOperation, List[Tuple[str, str]]]] = {
    HighLevelILOperation.HLIL_BLOCK: [("body", "expr_list")],
    HighLevelILOperation.HLIL_IF: [("condition", "expr"), ("true", "expr"), ("false", "expr")],
    HighLevelILOperation.HLIL_CALL: [("dest", "expr"), ("params", "expr_list")],
    # ...
}
```

This mapping is used by the `BaseILInstruction` to provide property-based access (e.g., `instr.condition` or `instr.dest`).

**Sources:**
- [highlevelil.py:155-166]()
- [lowlevelil.py:246-260]()
- [mediumlevelil.py:188-202]()

## IL Source Locations

Source locations bridge IL instructions back to the original machine code address or parent IL expressions.

**ILSourceLocation Structure** ([lowlevelil.cpp:28-31]()):
```cpp
ILSourceLocation::ILSourceLocation(const struct LowLevelILInstruction& instr):
    address(instr.address), sourceOperand(instr.sourceOperand), valid(true),
    ilBased(true), ilDirect(true), ilExprIndex(instr.exprIndex)
{}
```

**Sources:**
- [lowlevelil.cpp:28-31]()
- [mediumlevelil.cpp:28-31]()
- [lowlevelilinstruction.h:24-25]()

## Cross-Level Mappings

Binary Ninja maintains mappings between LLIL SSA, MLIL, and HLIL to facilitate cross-level analysis.

**LLIL SSA to MLIL Expression Map** ([mediumlevelil.py:69-76]()):
```python
@dataclass(frozen=True)
class LLILSSAToMLILExpressionMap:
    lower_index: 'lowlevelil.ExpressionIndex'
    higher_index: ExpressionIndex
    map_lower_to_higher: bool
    map_higher_to_lower: bool
    # ...
```

**Sources:**
- [mediumlevelil.py:69-76]()
- [mediumlevelil.cpp:69-114]()
- [mediumlevelil.cpp:117-181]()

---

# Page: IL Transformations and SSA

# IL Transformations and SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datarenderer.cpp](datarenderer.cpp)
- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [linearviewcursor.cpp](linearviewcursor.cpp)
- [linearviewobject.cpp](linearviewobject.cpp)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [python/datarender.py](python/datarender.py)
- [python/highlevelil.py](python/highlevelil.py)
- [python/lineardisassembly.py](python/lineardisassembly.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)

</details>



## Purpose and Scope

This document describes the IL transformation pipeline in Binary Ninja, which progressively abstracts machine code through multiple intermediate representations (LLIL → MLIL → HLIL), and the generation of Static Single Assignment (SSA) forms at each level. SSA form enables sophisticated data flow analysis and optimization.

For information about the overall IL architecture and instruction hierarchy, see [IL Architecture](#3.1). For details on individual IL instruction types and their operands, see [IL Instruction Classes](#3.2). For information on how architectures lift machine code to LLIL, see [Architecture Integration](#3.4).

---

## Transformation Pipeline Overview

Binary Ninja's IL transformation pipeline consists of multiple stages, each producing progressively higher-level representations. At each major level (LLIL, MLIL, HLIL), an SSA form can be generated for advanced analysis.

#### IL Transformation Flow

```mermaid
graph TD
    MachineCode["Machine Code<br/>(Architecture-specific)"]
    
    LLIL["LowLevelILFunction<br/>BNLowLevelILFunction*"]
    LLILOpt["LLIL Optimized<br/>Eliminates dead stores"]
    LLILSSA["LLIL SSA Form<br/>LowLevelILFunction::ssa_form"]
    
    MLIL["MediumLevelILFunction<br/>BNMediumLevelILFunction*"]
    MLILSSA["MLIL SSA Form<br/>MediumLevelILFunction::ssa_form"]
    
    HLIL["HighLevelILFunction<br/>BNHighLevelILFunction*"]
    HLILSSA["HLIL SSA Form<br/>HighLevelILFunction::ssa_form"]
    
    MachineCode -->|"Architecture::GetInstructionLowLevelIL()<br/>BNGetInstructionLowLevelIL()"| LLIL
    LLIL -->|"Optimization pass"| LLILOpt
    LLILOpt -->|"BNGetLowLevelILSSAForm()"| LLILSSA
    
    LLILSSA -->|"BNGetMediumLevelILFromLowLevelIL()<br/>Register->Variable mapping"| MLIL
    MLIL -->|"BNGetMediumLevelILSSAForm()"| MLILSSA
    
    MLILSSA -->|"BNGetHighLevelILFromMediumLevelIL()<br/>AST structuring"| HLIL
    HLIL -->|"BNGetHighLevelILSSAForm()"| HLILSSA
```

Sources: [python/lowlevelil.py:28-38](), [python/mediumlevelil.py:29-39](), [python/highlevelil.py:28-42](), [lowlevelil.cpp:40-50](), [mediumlevelil.cpp:184-200]()

---

## SSA Form Fundamentals

### What is SSA?

Static Single Assignment (SSA) form is an intermediate representation where each variable is assigned exactly once, and every variable is defined before it is used. When a variable would be assigned multiple times in non-SSA form, SSA creates separate versions distinguished by a version number.

For example, the non-SSA code:
```
x = 5
x = x + 10
```

Becomes in SSA form:
```
x#0 = 5
x#1 = x#0 + 10
```

### Why SSA?

SSA form provides several critical benefits:
- **Simplified data flow analysis**: Each use of a variable has exactly one definition.
- **Efficient def-use chains**: Easy to find all uses of a definition via `get_ssa_var_uses`.
- **Optimization enablement**: Many compiler optimizations are simpler in SSA form.
- **Type propagation**: Type information flows naturally through SSA variables.
- **Dead code elimination**: Unused definitions are easily identified.

### SSA in Binary Ninja

Binary Ninja generates SSA forms at three levels:

1. **LLIL SSA**: Tracks individual registers and flags with version numbers.
2. **MLIL SSA**: Tracks logical variables with version numbers.
3. **HLIL SSA**: Tracks high-level variables in decompiled output.

Each level maintains its own SSA representation, allowing analysis at the appropriate abstraction level.

Sources: [python/lowlevelil.py:247-279](), [python/mediumlevelil.py:91-136](), [python/highlevelil.py:124-140]()

---

## LLIL SSA Form

### SSA Register and Flag Types

LLIL SSA introduces versioned representations of architecture registers and flags:

#### LLIL SSA Type Structures

```mermaid
graph TB
    subgraph "C++ API Classes"
        SSAReg["SSARegister<br/>lowlevelilinstruction.h"]
        SSAFlag["SSAFlag<br/>lowlevelilinstruction.h"]
        SSARegStack["SSARegisterStack<br/>lowlevelilinstruction.h"]
        SSARegOrFlag["SSARegisterOrFlag<br/>lowlevelilinstruction.h"]
    end
    
    subgraph "Python API Classes"
        PySSAReg["SSARegister<br/>python/lowlevelil.py"]
        PySSAFlag["SSAFlag<br/>python/lowlevelil.py"]
        PySSARegStack["SSARegisterStack<br/>python/lowlevelil.py"]
    end
    
    subgraph "Core API Structures"
        BNSSAReg["BNLLILSSARegister"]
        BNSSAFlag["BNLLILSSAFlag"]
        BNSSARegStack["BNLLILSSARegisterStack"]
    end
    
    SSAReg --> BNSSAReg
    SSAFlag --> BNSSAFlag
    SSARegStack --> BNSSARegStack
    PySSAReg --> BNSSAReg
    PySSAFlag --> BNSSAFlag
    PySSARegStack --> BNSSARegStack
```

#### C++ SSA Structure Definitions

- **`SSARegister`** [lowlevelilinstruction.h:93-106](): Represents a versioned register.
  - Members: `uint32_t reg`, `size_t version`.
- **`SSAFlag`** [lowlevelilinstruction.h:129-142](): Represents a versioned flag.
  - Members: `uint32_t flag`, `size_t version`.
- **`SSARegisterStack`** [lowlevelilinstruction.h:111-124](): Represents a versioned register stack (x87 FPU).
  - Members: `uint32_t regStack`, `size_t version`.
- **`SSARegisterOrFlag`** [lowlevelilinstruction.h:147-162](): Union type for either register or flag.
  - Members: `RegisterOrFlag regOrFlag`, `size_t version`.

#### Python SSA Structure Definitions

- **`SSARegister`** [python/lowlevelil.py:247-253](): Frozen dataclass with `reg: ILRegister` and `version: int`.
- **`SSAFlag`** [python/lowlevelil.py:264-270](): Frozen dataclass with `flag: ILFlag` and `version: int`.
- **`SSARegisterStack`** [python/lowlevelil.py:256-261](): Frozen dataclass with `reg_stack: ILRegisterStack` and `version: int`.

Sources: [lowlevelilinstruction.h:93-162](), [python/lowlevelil.py:247-270]()

### LLIL SSA Instructions

LLIL SSA form uses specialized instruction operations that explicitly reference version numbers. The mapping is defined via `LowLevelILOperandUsage` in [lowlevelilinstruction.cpp:57-112]():

| Non-SSA Operation | SSA Operation | Purpose |
|------------------|---------------|---------|
| `LLIL_SET_REG` | `LLIL_SET_REG_SSA` | Register assignment with destination version |
| `LLIL_REG` | `LLIL_REG_SSA` | Register read with source version |
| `LLIL_SET_FLAG` | `LLIL_SET_FLAG_SSA` | Flag assignment with version |
| `LLIL_FLAG` | `LLIL_FLAG_SSA` | Flag read with version |
| `LLIL_LOAD` | `LLIL_LOAD_SSA` | Memory load with memory version |
| `LLIL_STORE` | `LLIL_STORE_SSA` | Memory store with versions |
| N/A | `LLIL_REG_PHI` | Phi node for registers |
| N/A | `LLIL_MEM_PHI` | Phi node for memory state |

Sources: [lowlevelilinstruction.cpp:57-112](), [python/lowlevelil.py:42-45]()

---

## MLIL Translation and SSA

### LLIL to MLIL Transformation

The transformation from LLIL to MLIL performs register-to-variable mapping and stack variable recognition.

```mermaid
graph TD
    subgraph "LLIL Operations"
        LLIL_LOAD["LLIL_LOAD<br/>[rsp + 0x10]"]
        LLIL_SET_REG["LLIL_SET_REG<br/>eax = ..."]
    end
    
    subgraph "MLIL Operations"
        MLIL_VAR["MLIL_VAR<br/>var_18"]
        MLIL_SET_VAR["MLIL_SET_VAR<br/>var_0 = ..."]
    end
    
    LLIL_LOAD -->|"Stack frame analysis"| MLIL_VAR
    LLIL_SET_REG -->|"Register mapping"| MLIL_SET_VAR
```

Sources: [mediumlevelil.cpp:69-114](), [python/mediumlevelil.py:42-47]()

### SSAVariable Structure

MLIL SSA uses the `SSAVariable` structure to represent versioned variables.

#### C++ Structure Definition [mediumlevelilinstruction.h:67-89]()
```cpp
struct SSAVariable {
    Variable var;     // The underlying variable
    size_t version;   // SSA version number
};
```

#### Python Structure Definition [python/mediumlevelil.py:92-136]()
The Python `SSAVariable` is a frozen dataclass:
```python
@dataclass(frozen=True, repr=False, order=True)
class SSAVariable:
    var: 'variable.Variable'
    version: int
    
    @property
    def def_site(self) -> Optional[Union['MediumLevelILInstruction', 'highlevelil.HighLevelILInstruction']]:
        return self.il_function.get_ssa_var_definition(self)
```

Sources: [mediumlevelilinstruction.h:67-89](), [python/mediumlevelil.py:92-136]()

### MLIL SSA Instructions

MLIL SSA operations mirror their non-SSA counterparts but use `SSAVariable`. The mapping is defined in [mediumlevelilinstruction.cpp:56-99]():

| Non-SSA Operation | SSA Operation | Purpose |
|------------------|---------------|---------|
| `MLIL_SET_VAR` | `MLIL_SET_VAR_SSA` | Variable assignment with version |
| `MLIL_VAR` | `MLIL_VAR_SSA` | Variable read with version |
| `MLIL_LOAD` | `MLIL_LOAD_SSA` | Memory load with version |
| `MLIL_STORE` | `MLIL_STORE_SSA` | Memory store with versions |
| `MLIL_CALL` | `MLIL_CALL_SSA` | Call with output versions |
| N/A | `MLIL_VAR_PHI` | Phi node for variables |

Sources: [mediumlevelilinstruction.cpp:56-99](), [python/mediumlevelil.py:42-47]()

---

## HLIL Decompilation and SSA

### MLIL to HLIL Transformation

HLIL decompilation transforms MLIL into an Abstract Syntax Tree (AST) representation:

1. **Control Flow Structuring**: Identifies loops and if-statements.
2. **Expression Combining**: Merges multiple MLIL operations into complex expressions.

Sources: [python/highlevelil.py:143-166](), [highlevelilinstruction.cpp:134-152]()

---

## Phi Nodes

### Purpose of Phi Nodes

Phi nodes reconcile different versions of the same variable at control flow merge points.

### Phi Node Types in Binary Ninja

- **LLIL**: `LLIL_REG_PHI`, `LLIL_FLAG_PHI`, `LLIL_MEM_PHI` [lowlevelilinstruction.h:47-56]()
- **MLIL**: `MLIL_VAR_PHI`, `MLIL_MEM_PHI` [mediumlevelilinstruction.h:48-60]()
- **HLIL**: `HLIL_VAR_PHI`, `HLIL_MEM_PHI` [highlevelilinstruction.h:50-63]()

Sources: [lowlevelilinstruction.h:47-56](), [mediumlevelilinstruction.h:48-60](), [highlevelilinstruction.h:50-63]()

---

## Data Flow Analysis Using SSA

### Def-Use Chains

SSA form makes it trivial to find definition-use relationships via the following properties:

- **`def_site`**: The IL instruction where an SSA variable is defined [python/mediumlevelil.py:123-128]().
- **`use_sites`**: The list of IL instructions where an SSA variable is used [python/mediumlevelil.py:130-135]().

### Use-Informed Data Flow (UIDF)

Binary Ninja allows users to inform data flow analysis (UIDF) by setting values or types on variables, which then propagate through the SSA graph.

Sources: [python/mediumlevelil.py:123-135](), [python/lowlevelil.py:160-177]()

---

## Mapping Between IL Levels

Binary Ninja maintains mappings between different IL levels to allow cross-layer analysis.

- **`LLILSSAToMLILInstructionMapping`**: Maps LLIL SSA instructions to MLIL [python/mediumlevelil.py:64-64]().
- **`LLILSSAToMLILExpressionMap`**: Maps LLIL SSA expressions to MLIL expressions [python/mediumlevelil.py:69-85]().
- **`GetLLILSSAToMLILInstrMap`**: Retrieves the mapping between LLIL SSA and MLIL [mediumlevelil.cpp:69-114]().

Sources: [python/mediumlevelil.py:64-85](), [mediumlevelil.cpp:69-114](), [mediumlevelil.cpp:117-181]()

---

# Page: Architecture Integration

# Architecture Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/armv7/armv7_disasm/armv7.c](arch/armv7/armv7_disasm/armv7.c)
- [arch/armv7/armv7_disasm/armv7.h](arch/armv7/armv7_disasm/armv7.h)
- [arch/armv7/il.h](arch/armv7/il.h)
- [arch/armv7/thumb2_disasm/arch_thumb2.cpp](arch/armv7/thumb2_disasm/arch_thumb2.cpp)
- [arch/armv7/thumb2_disasm/disassembler.cpp](arch/armv7/thumb2_disasm/disassembler.cpp)
- [arch/armv7/thumb2_disasm/il_thumb2.cpp](arch/armv7/thumb2_disasm/il_thumb2.cpp)
- [arch/armv7/thumb2_disasm/test.py](arch/armv7/thumb2_disasm/test.py)
- [arch/msp430/src/architecture.rs](arch/msp430/src/architecture.rs)
- [arch/msp430/src/lift.rs](arch/msp430/src/lift.rs)
- [arch/riscv/disasm/src/lib.rs](arch/riscv/disasm/src/lib.rs)
- [arch/riscv/src/lib.rs](arch/riscv/src/lib.rs)
- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [callingconvention.cpp](callingconvention.cpp)
- [defaultarch.cpp](defaultarch.cpp)
- [defaultarch/CMakeLists.txt](defaultarch/CMakeLists.txt)
- [defaultarch/plugin.cpp](defaultarch/plugin.cpp)
- [docs/about/index.md](docs/about/index.md)
- [docs/about/privacy.md](docs/about/privacy.md)
- [docs/dev/archplatform-disassembly.md](docs/dev/archplatform-disassembly.md)
- [docs/dev/archplatform-lifting.md](docs/dev/archplatform-lifting.md)
- [docs/dev/archplatform-platform.md](docs/dev/archplatform-platform.md)
- [docs/dev/bnil-hlil.md](docs/dev/bnil-hlil.md)
- [docs/dev/bnil-llil.md](docs/dev/bnil-llil.md)
- [docs/dev/bnil-mlil.md](docs/dev/bnil-mlil.md)
- [docs/dev/bnil-modifying.md](docs/dev/bnil-modifying.md)
- [docs/dev/bnil-overview.md](docs/dev/bnil-overview.md)
- [docs/dev/flags.md](docs/dev/flags.md)
- [docs/dev/typelibraries.md](docs/dev/typelibraries.md)
- [docs/guide/types/attributes.md](docs/guide/types/attributes.md)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/pdb-ng/src/parser.rs](plugins/pdb-ng/src/parser.rs)
- [plugins/pdb-ng/src/struct_grouper.rs](plugins/pdb-ng/src/struct_grouper.rs)
- [plugins/pdb-ng/src/symbol_parser.rs](plugins/pdb-ng/src/symbol_parser.rs)
- [plugins/pdb-ng/src/type_parser.rs](plugins/pdb-ng/src/type_parser.rs)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/callingconvention.py](python/callingconvention.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [rust/src/calling_convention.rs](rust/src/calling_convention.rs)
- [rust/src/ffi.rs](rust/src/ffi.rs)
- [rust/tests/debug_info.rs](rust/tests/debug_info.rs)
- [type.cpp](type.cpp)

</details>



This page describes how architecture plugins integrate with Binary Ninja's Intermediate Language (IL) system to provide disassembly and IL lifting capabilities. Architecture plugins are responsible for translating raw machine code bytes into human-readable disassembly and lifting native instructions into Low Level IL (LLIL) expressions.

For information about the IL architecture itself and the structure of IL levels, see [IL Architecture](#3.1). For details on IL instruction classes and operations, see [IL Instruction Classes](#3.2). For information on IL transformations and SSA form, see [IL Transformations and SSA](#3.3).

## Architecture Plugin Responsibilities

Architecture plugins serve as the bridge between raw binary data and Binary Ninja's analysis system. An architecture plugin must implement three core responsibilities:

1.  **Instruction Information** - Determine instruction length, branching behavior, and delay slots.
2.  **Disassembly** - Generate human-readable text representation of instructions.
3.  **IL Lifting** - Translate native instructions into LLIL expressions.

### Data Flow Overview

The following diagram illustrates how raw bytes are transformed into higher-level representations through the `Architecture` class.

**Architecture Translation Pipeline**
```mermaid
graph TB
    RawBytes["Raw Binary Bytes"]
    
    subgraph Architecture_Class ["Architecture Class Interface"]
        InstrInfo["get_instruction_info()"]
        InstrText["get_instruction_text()"]
        InstrLLIL["get_instruction_low_level_il()"]
    end
    
    Info["InstructionInfo<br/>length, branches, delay slots"]
    Tokens["InstructionTextToken[]<br/>disassembly tokens"]
    LLIL["LowLevelILFunction<br/>IL expressions"]
    
    Analysis["Core Analysis Engine"]
    UI["User Interface"]
    
    RawBytes --> InstrInfo
    RawBytes --> InstrText
    RawBytes --> InstrLLIL
    
    InstrInfo --> Info
    InstrText --> Tokens
    InstrLLIL --> LLIL
    
    Info --> Analysis
    Tokens --> UI
    LLIL --> Analysis
```
Sources: [python/architecture.py:71-100](), [architecture.cpp:34-40](), [binaryninjacore.h:123-127]()

## Architecture Plugin Interface

Architecture plugins implement the `Architecture` interface (or `CoreArchitecture` when wrapping core-provided ones), which defines callback methods invoked by the core during analysis. The plugin must register itself and provide implementations for the core methods.

### Core Architecture Methods

| Method | Return Type | Purpose |
| :--- | :--- | :--- |
| `get_instruction_info` | `InstructionInfo` | Returns length and control flow branches [architecture.cpp:34-40](). |
| `get_instruction_text` | `List[InstructionTextToken]` | Returns tokens for disassembly display [architecture.cpp:54-62](). |
| `get_instruction_low_level_il` | `int` (length) | Appends LLIL expressions to the provided function [python/architecture.py:1612-1614](). |

Sources: [python/architecture.py:1600-1650](), [architecture.cpp:54-136](), [binaryninjacore.h:2500-2800]()

## Instruction Information

The `get_instruction_info` method analyzes raw bytes and returns an `InstructionInfo` object. This information is critical for control flow analysis and function discovery.

### InstructionInfo Structure
The `InstructionInfo` structure contains the following key fields:
*   `length`: Number of bytes consumed [architecture.cpp:36]().
*   `branchCount`: Number of branches (max 3) [architecture.cpp:38](), [binaryninjacore.h:127]().
*   `delaySlots`: Number of delay slots (e.g., for MIPS/SPARC) [architecture.cpp:39]().

### Branch Information
Instructions specify branches using `AddBranch`. Branch types include `UnconditionalBranch`, `TrueBranch`, `FalseBranch`, `CallDestination`, and `FunctionReturn` [python/basicblock.py:49-53]().

**Branch Resolution Logic**
```mermaid
graph LR
    subgraph "Branch Types (BNBranchType)"
        Uncond["UnconditionalBranch"]
        True["TrueBranch"]
        False["FalseBranch"]
        Call["CallDestination"]
        Ret["FunctionReturn"]
    end
    
    subgraph "InstructionInfo Object"
        B1["branchTarget[0]"]
        B2["branchTarget[1]"]
        B3["branchTarget[2]"]
    end
    
    Uncond --> B1
    True --> B1
    False --> B2
    Call --> B1
    Ret --> B1
```
Sources: [architecture.cpp:43-51](), [python/basicblock.py:36-54](), [binaryninjacore.h:127]()

## Disassembly Generation

The `get_instruction_text` method generates a representation of an instruction as a list of `InstructionTextToken` objects. Each token has a type that controls syntax highlighting and enables clickable navigation.

### InstructionTextToken Types
Common token types defined in `BNInstructionTextTokenType`:
*   `InstructionToken`: The mnemonic (e.g., `mov`).
*   `RegisterToken`: Hardware registers.
*   `PossibleAddressToken`: Potential memory addresses.
*   `OperandSeparatorToken`: Usually a comma.

**Token Composition**
```mermaid
graph LR
    subgraph "mov eax, [0x401000]"
        T1["InstructionToken: 'mov'"]
        T2["RegisterToken: 'eax'"]
        T3["OperandSeparatorToken: ','"]
        T4["BeginMemoryOperandToken: '['"]
        T5["PossibleAddressToken: '0x401000'"]
        T6["EndMemoryOperandToken: ']'"]
    end
```
Sources: [architecture.cpp:54-100](), [python/architecture.py:62-64](), [binaryninjacore.h:123-125]()

## IL Lifting

The `get_instruction_low_level_il` method translates native instructions into LLIL expressions using the `LowLevelILFunction` interface.

### Lifting Flow
1.  **Decode**: Parse the native instruction operands.
2.  **Expression Building**: Use `il.reg()`, `il.add()`, `il.load()`, etc., to build expression trees [python/lowlevelil.py:1200-1500]().
3.  **Append**: Use `il.append()` to add the final instruction to the IL stream.

Sources: [python/lowlevelil.py:1200-1500](), [python/architecture.py:1612-1614](), [binaryninjacore.h:131-133]()

## Architecture Metadata

### Register Definitions
Architecture plugins define registers by providing `RegisterInfo`. This includes:
*   `name`: The string name.
*   `size`: Width in bytes.
*   `offset`: Offset into a base register (for sub-registers like `al` in `rax`).
*   `extend`: How sub-register writes affect the parent (`NoExtend`, `ZeroExtendToFullWidth`, etc.).

Sources: [python/architecture.py:61-64](), [architecture.cpp:102-114](), [binaryninjacore.h:134]()

### Flag Handling
Flags (like `Zero`, `Carry`) are defined and managed through:
*   `flags`: List of flag names.
*   `flag_roles`: Mapping flags to semantic roles (e.g., `ZeroFlagRole`).
*   `flag_write_types`: Semantic groups for instructions that write flags (e.g., `*`, `z`, `nz`).

Sources: [python/architecture.py:29-32](), [binaryninjacore.h:165-170]()

## DefaultArch and Plugin Registration

Binary Ninja uses a `DefaultArch` system for handling raw data when no specific architecture is detected. Custom architectures must be registered with the core to be recognized during binary loading.

### Registration Pattern
Architecture plugins are typically registered during `CorePluginInit`.

**Plugin Registration**
```mermaid
graph TD
    Init["CorePluginInit()"]
    Create["new MyArchitecture()"]
    Reg["Architecture::Register()"]
    Core["BNRegisterArchitecture()"]
    
    Init --> Create
    Create --> Reg
    Reg --> Core
```
Sources: [defaultarch/plugin.cpp:1-50](), [binaryninjacore.h:183-198](), [binaryninjaapi.h:133-145]()

## Architecture Integration Summary

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Instruction Info** | `BNInstructionInfo` | Stores branch and length data [architecture.cpp:34-40](). |
| **Tokens** | `BNInstructionTextToken` | Represents disassembly elements [architecture.cpp:143-160](). |
| **IL Function** | `BNLowLevelILFunction` | Container for lifted IL instructions [python/lowlevelil.py:1200-1210](). |
| **Registers** | `BNRegisterInfo` | Metadata for hardware registers [python/architecture.py:61-64](). |

Sources: [architecture.cpp:34-160](), [python/architecture.py:61-64](), [python/lowlevelil.py:1200-1210]()

---

# Page: Binary Format Support

# Binary Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/mappedview.py](python/examples/mappedview.py)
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



This document covers Binary Ninja's binary format loader system, which provides the foundation for parsing and loading executable files. The system uses a factory pattern to detect file formats, create appropriate `BinaryView` instances, and populate memory segments, sections, and symbols. Built-in loaders support common formats (Mach-O, ELF, PE, COFF, TE) and specialized subsystems handle advanced features like Apple's shared cache and Objective-C metadata extraction.

For information about the `BinaryView` data model and memory access patterns, see [BinaryView and Data Model](#2.1). For details on the plugin system that enables custom loaders, see [Plugin Architecture](#6.1).

## BinaryViewType Factory Pattern

Binary Ninja uses the `BinaryViewType` class as a factory for creating format-specific `BinaryView` instances. Each loader registers a `BinaryViewType` subclass that implements format detection, parsing, and initialization.

### Registration and Detection Flow

Title: Binary Format Detection and View Initialization
```mermaid
graph TB
    FileOpen["File Open Request"]
    RawView["Raw BinaryView Created"]
    
    subgraph "Format Detection"
        DetectLoop["Iterate Registered BinaryViewTypes<br/>(Priority Order)"]
        IsValid["BinaryViewType::IsTypeValidForData()"]
        CheckMagic["Check Magic Bytes<br/>Validate Headers"]
    end
    
    subgraph "View Creation"
        GetSettings["GetLoadSettingsForData()"]
        UserOptions["User Provides Load Options<br/>(Optional)"]
        Parse["Parse()"]
        Create["Create()"]
        Init["BinaryView::Init()"]
    end
    
    subgraph "Result"
        FinalView["Typed BinaryView<br/>(ELF/PE/Mach-O)"]
        Analysis["Analysis Pipeline Begins"]
    end
    
    FileOpen --> RawView
    RawView --> DetectLoop
    DetectLoop --> IsValid
    IsValid --> CheckMagic
    CheckMagic -->|"Valid"| GetSettings
    CheckMagic -->|"Invalid"| DetectLoop
    
    GetSettings --> UserOptions
    UserOptions --> Parse
    Parse -->|"parseOnly=true"| Create
    Create --> Init
    Init --> FinalView
    FinalView --> Analysis
```

**Format Detection Process**: Binary Ninja iterates through registered `BinaryViewType` instances in priority order, calling `IsTypeValidForData()` on each until a valid loader is found. The loader then creates a `BinaryView` instance which initializes memory layout, segments, and sections.

Sources: [view/macho/machoview.cpp:25-26](), [view/elf/elfview.cpp:15-22](), [view/pe/peview.cpp:22-71](), [view/sharedcache/core/SharedCacheView.cpp:172-186]()

### BinaryViewType Implementation Pattern

Each format loader follows a consistent implementation pattern:

| Method | Purpose | When Called |
|--------|---------|-------------|
| `IsTypeValidForData()` | Validate file format by checking magic bytes and headers | During format detection |
| `GetLoadSettingsForData()` | Generate customizable load settings (image base, platform, etc.) | Before creating view with options |
| `Parse()` | Create lightweight view for header extraction (parseOnly=true) | When generating default load settings |
| `Create()` | Create full view and call `Init()` for complete initialization | After format detection and settings |

**Key Classes and Methods**:
- `MachoViewType` - [view/macho/machoview.cpp:25]()
- `ElfViewType` - [view/elf/elfview.cpp:15]()
- `PEViewType` - [view/pe/peview.cpp:22]()
- `TEViewType` - [view/pe/teview.cpp:12]()
- `SharedCacheViewType` - [view/sharedcache/core/SharedCacheView.cpp:45]()

For details, see [Binary View Types](#4.1).

Sources: [view/elf/elfview.cpp:18-54](), [view/pe/teview.cpp:14-19](), [view/sharedcache/core/SharedCacheView.cpp:45-55]()

## Format Loaders

Binary Ninja includes robust parsers for major executable formats. These loaders are responsible for mapping file contents to virtual memory and populating the analysis engine with symbols and relocations.

### Supported Formats
- **ELF**: Supports 32/64-bit, multiple architectures, and complex relocation types (REL/RELA). [view/elf/elfview.cpp:57-144]()
- **Mach-O**: Handles Fat/Universal binaries, modern load commands, and chained fixups. [view/macho/machoview.cpp:1-200]()
- **PE/COFF**: Supports Rich headers, resource directories, and various import/export schemes. [view/pe/peview.cpp:1-221]()
- **TE**: Support for EFI Terse Executables. [view/pe/teview.cpp:1-144]()

For details, see [Format Loaders](#4.2).

Sources: [view/elf/elfview.cpp:57-144](), [view/pe/teview.cpp:1-144](), [view/pe/peview.cpp:1-221]()

## Shared Cache System

Apple's dyld shared cache (DSC) is a specialized format that consolidates hundreds of system dylibs into massive multi-gigabyte files. Binary Ninja provides a high-performance triage and analysis system for these files.

### DSC Architecture Components

Title: Shared Cache Virtual Memory and Controller Model
```mermaid
graph TD
    subgraph "DSC Physical Files"
        Primary["Primary Cache File"]
        Secondary["Secondary/Sub-caches"]
        Symbols["Symbol Cache (.symbols)"]
    end

    subgraph "Core Entity Space"
        SC["SharedCache Class"]
        SCV["SharedCacheView"]
        SCC["SharedCacheController"]
        VM["VirtualMemory Class"]
    end

    Primary --> SC
    Secondary --> SC
    Symbols --> SC
    
    SC --> VM
    VM -->|"Maps file offsets to VA"| SC
    
    SCV --> SCC
    SCC -->|"Manages"| SC
    SCC -->|"Applies Images to"| BinaryView["Target BinaryView"]
```

**Workflow and UI**: The system uses a specialized workflow to identify stubs and resolve calls across image boundaries within the cache. [view/sharedcache/workflow/SharedCacheWorkflow.cpp:115-154]()

For details, see [Shared Cache System](#4.3).

Sources: [view/sharedcache/core/SharedCache.cpp:163-175](), [view/sharedcache/core/SharedCacheController.cpp:57-98](), [view/sharedcache/core/SharedCacheView.cpp:188-196]()

## Relocation and Fixup Processing

Relocations patch addresses in binaries to account for loading at different base addresses or linking with external symbols.

### Chained Fixups
Modern Apple binaries use `LC_DYLD_CHAINED_FIXUPS`. Binary Ninja implements a `ChainedFixupProcessor` to walk these chains and resolve pointers, supporting formats like `DYLD_CHAINED_PTR_ARM64E`. [view/macho/machoview.cpp:92]()

### Relocation Types
- **ELF**: Handles `SHT_REL` and `SHT_RELA` entries. [view/elf/elfview.cpp:79-81]()
- **PE**: Processes base relocation tables for address rebasing. [view/pe/peview.cpp:23]()
- **Mach-O**: Supports traditional `LC_DYLD_INFO` and modern chained fixups. [view/macho/machoview.cpp:73-74]()

For details, see [Relocation and Fixup Processing](#4.4).

Sources: [view/macho/machoview.cpp:35-100](), [view/elf/elfview.cpp:79-81](), [view/macho/chained_fixups.cpp:1-100]()

---

# Page: Binary View Types

# Binary View Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binaryviewtype.cpp](binaryviewtype.cpp)
- [database.cpp](database.cpp)
- [filemetadata.cpp](filemetadata.cpp)
- [python/database.py](python/database.py)
- [python/examples/mappedview.py](python/examples/mappedview.py)
- [python/filemetadata.py](python/filemetadata.py)
- [python/undo.py](python/undo.py)
- [transform.cpp](transform.cpp)
- [transformcontext.cpp](transformcontext.cpp)
- [transformsession.cpp](transformsession.cpp)
- [ui/containerbrowser.h](ui/containerbrowser.h)
- [ui/containeropenrequest.h](ui/containeropenrequest.h)
- [ui/filecontext.h](ui/filecontext.h)
- [ui/historyview.h](ui/historyview.h)
- [ui/notificationsdispatcher.h](ui/notificationsdispatcher.h)
- [ui/options.h](ui/options.h)
- [ui/passworddialog.h](ui/passworddialog.h)
- [ui/passwordedit.h](ui/passwordedit.h)
- [ui/quicksettings.h](ui/quicksettings.h)
- [ui/settingsview.h](ui/settingsview.h)
- [undoaction.cpp](undoaction.cpp)
- [user.cpp](user.cpp)
- [view/elf/elfview.cpp](view/elf/elfview.cpp)
- [view/elf/elfview.h](view/elf/elfview.h)
- [view/kernelcache/core/transformers/KernelCacheTransforms.cpp](view/kernelcache/core/transformers/KernelCacheTransforms.cpp)
- [view/macho/chained_fixups.cpp](view/macho/chained_fixups.cpp)
- [view/macho/chained_fixups.h](view/macho/chained_fixups.h)
- [view/macho/machoview.cpp](view/macho/machoview.cpp)
- [view/macho/machoview.h](view/macho/machoview.h)
- [view/macho/universaltransform.cpp](view/macho/universaltransform.cpp)
- [view/macho/universaltransform.h](view/macho/universaltransform.h)
- [view/macho/universalview.cpp](view/macho/universalview.cpp)
- [view/macho/universalview.h](view/macho/universalview.h)
- [view/md1rom/md1rom.cpp](view/md1rom/md1rom.cpp)
- [view/pe/coffview.cpp](view/pe/coffview.cpp)
- [view/pe/coffview.h](view/pe/coffview.h)
- [view/pe/peview.cpp](view/pe/peview.cpp)
- [view/pe/teview.cpp](view/pe/teview.cpp)
- [view/pe/teview.h](view/pe/teview.h)

</details>



This page documents the BinaryViewType system, which provides the registration and factory mechanism for format-specific binary parsers in Binary Ninja. A `BinaryViewType` represents a specific binary format (such as Mach-O, ELF, PE) and is responsible for determining whether it can parse a given file and creating `BinaryView` instances that represent parsed binaries.

For information about the implementation details of specific format loaders (Mach-O, ELF, PE, COFF), see [Format Loaders](#4.2). For information about specialized binary structures like dyld shared caches, see [Shared Cache System](#4.3).

## System Architecture

The BinaryViewType system consists of two primary components that work together to provide format-specific binary parsing:

1.  **BinaryViewType Classes**: Factory classes that register format support, validate whether they can parse a given file, and create `BinaryView` instances. Each format (Mach-O, ELF, PE, etc.) implements its own `BinaryViewType` subclass.
2.  **BinaryView Classes**: Instances that represent a parsed binary file. A `BinaryView` manages segments, sections, symbols, and serves as the data model for analysis. Multiple `BinaryView`s can layer on top of each other (e.g., a Mach-O view on top of a Raw view).

### Architecture Overview
The following diagram illustrates the relationship between the C++ classes used in the BinaryViewType system.

```mermaid
graph TB
    subgraph "BinaryViewType System"
        BVTBase["BinaryViewType<br/>(Base Class)"]
        
        MachoVT["MachoViewType"]
        ElfVT["ElfViewType"]
        PEVT["PEViewType"]
        COFFVT["COFFViewType"]
        TEVT["TEViewType"]
        
        BVTBase --> MachoVT
        BVTBase --> ElfVT
        BVTBase --> PEVT
        BVTBase --> COFFVT
        BVTBase --> TEVT
    end
    
    subgraph "Registration"
        Registry["BinaryViewType::Register()"]
        InitMacho["InitMachoViewType()"]
        InitElf["InitElfViewType()"]
        InitPE["InitPEViewType()"]
        InitCOFF["InitCOFFViewType()"]
        InitTE["InitTEViewType()"]
        
        InitMacho --> Registry
        InitElf --> Registry
        InitPE --> Registry
        InitCOFF --> Registry
        InitTE --> Registry
    end
    
    subgraph "BinaryView Instances"
        MachoView["MachOView"]
        ElfView["ElfView"]
        PEView["PEView"]
        COFFView["CoffView"]
        TEView["TEView"]
    end
    
    MachoVT -.creates.-> MachoView
    ElfVT -.creates.-> ElfView
    PEVT -.creates.-> PEView
    COFFVT -.creates.-> COFFView
    TEVT -.creates.-> TEView
    
    MachoVT --> InitMacho
    ElfVT --> InitElf
    PEVT --> InitPE
    COFFVT --> InitCOFF
    TEVT --> InitTE
```
Sources: [view/macho/machoview.cpp:25-144](), [view/elf/elfview.cpp:15-22](), [view/pe/peview.cpp:22-71](), [view/pe/teview.cpp:12-19](), [binaryviewtype.cpp:102-117]()

## Registration Pattern

All `BinaryViewType` implementations follow a consistent registration pattern. Each format defines a global pointer to its ViewType instance, an initialization function that creates and registers the type, and uses `BinaryViewType::Register()` to make the format available to the core.

### Format Registration Details

| Format | Global Pointer | Init Function | Registration Source |
|--------|---------------|---------------|--------|
| Mach-O | `g_machoViewType` | `InitMachoViewType()` | [view/macho/machoview.cpp:25]() |
| ELF | `g_elfViewType` | `InitElfViewType()` | [view/elf/elfview.cpp:15,18-22]() |
| PE | `g_peViewType` | `InitPEViewType()` | [view/pe/peview.cpp:22,66-71]() |
| TE | `g_teViewType` | `InitTEViewType()` | [view/pe/teview.cpp:12,14-19]() |

The `BinaryViewType::Register` function takes a pointer to the subclass and populates a `BNCustomBinaryViewType` structure with C-style callbacks (`CreateCallback`, `ParseCallback`, `IsValidCallback`, etc.) before passing it to the core via `BNRegisterBinaryViewType` [binaryviewtype.cpp:102-117]().

Sources: [view/elf/elfview.cpp:15-22](), [view/pe/peview.cpp:22,66-71](), [view/pe/teview.cpp:12,14-19](), [binaryviewtype.cpp:102-117]()

## View Instantiation Flow

When Binary Ninja opens a file, it queries all registered `BinaryViewType`s to determine which can parse the data. This flow moves from raw data validation to the creation of a specialized view.

```mermaid
graph TD
    RawData["Raw Binary Data<br/>(BinaryView)"]
    
    subgraph "Type Validation"
        Query["Query Registered Types<br/>BNGetBinaryViewTypesForData()"]
        IsValid["IsTypeValidForData()"]
        ValidTypes["List of Valid Types"]
        
        Query --> IsValid
        IsValid --> ValidTypes
    end
    
    subgraph "Settings & Options"
        GetSettings["GetLoadSettingsForData()"]
        UserOptions["User Configuration<br/>(imageBase, platform, etc.)"]
        
        ValidTypes --> GetSettings
        GetSettings --> UserOptions
    end
    
    subgraph "View Creation"
        ParseMode{"Parse Mode?"}
        ParseCall["BinaryViewType::Parse()"]
        CreateCall["BinaryViewType::Create()"]
        
        UserOptions --> ParseMode
        ParseMode -->|Parse Only| ParseCall
        ParseMode -->|Full Analysis| CreateCall
    end
    
    subgraph "Initialization"
        Constructor["FormatView Constructor"]
        InitMethod["BinaryView::Init()"]
        FinalView["Initialized BinaryView"]
        
        ParseCall --> Constructor
        CreateCall --> Constructor
        Constructor --> InitMethod
        InitMethod --> FinalView
    end
    
    RawData --> Query
```
Sources: [binaryviewtype.cpp:27-86,145-158](), [view/elf/elfview.cpp:57-66](), [view/pe/teview.cpp:21-63]()

## BinaryViewType Interface

Each `BinaryViewType` must implement key virtual methods that control format detection, settings, and view creation:

*   **`IsTypeValidForData(BinaryView* data)`**: Examines the raw data to determine if this format type can parse it. Typically checks magic bytes or header signatures.
*   **`GetLoadSettingsForData(BinaryView* data)`**: Returns a `Settings` object containing configurable options for loading the binary (e.g., image base address, platform selection).
*   **`Parse(BinaryView* data)`**: Creates a `BinaryView` in parse-only mode for quick metadata extraction without full analysis.
*   **`Create(BinaryView* data)`**: Creates a `BinaryView` in full analysis mode, triggering function discovery and type analysis.

The parse/create distinction allows users to quickly inspect file metadata without committing to a full analysis. Both methods typically call the same `BinaryView` constructor with different parameters.

Sources: [binaryviewtype.cpp:27-86](), [view/pe/teview.h:21-63]()

## BinaryView Implementation

Each `BinaryView` class represents a parsed binary file and defines format-specific behavior by overriding core virtual methods and performing setup in `Init()`.

### Initialization Process

The `Init()` method (or constructor logic) performs the actual parsing. Common operations include:

1.  **Header Parsing**: Reading format-specific headers (e.g., `Elf64Header` [view/elf/elfview.cpp:62](), `TEImageHeader` [view/pe/teview.cpp:21]()).
2.  **Segment Creation**: Calling `AddAutoSegment()` for memory regions.
3.  **Section Creation**: Calling `AddAutoSection()` for named regions.
4.  **Architecture/Platform Setup**: Determining the target `Architecture` and `Platform` from header flags.
5.  **Symbol Definition**: Calling `DefineAutoSymbol()` for known symbols.

### Implementation Example: TEView
The `TEView` implementation demonstrates the standard flow of reading headers, mapping sections to segments, and defining types for the header structures.

```mermaid
graph TD
    TEInit["TEView::Init()"]
    ReadHdr["ReadTEImageHeader()"]
    ReadSect["ReadTEImageSectionHeaders()"]
    CreateSegs["CreateSections()"]
    AddAutoSeg["AddAutoSegment()"]
    AddAutoSect["AddAutoSection()"]
    AssignTypes["AssignHeaderTypes()"]
    DefineVar["DefineDataVariable()"]

    TEInit --> ReadHdr
    ReadHdr --> ReadSect
    ReadSect --> CreateSegs
    CreateSegs --> AddAutoSeg
    AddAutoSeg --> AddAutoSect
    AddAutoSect --> AssignTypes
    AssignTypes --> DefineVar
```
Sources: [view/pe/teview.cpp:21-143,145-186](), [view/elf/elfview.cpp:57-190]()

## Parent-Child View Relationships

`BinaryView`s form a parent-child hierarchy. A format-specific view (child) is created on top of a "Raw" view (parent) that provides direct file access. The child view references the parent through `m_data` (in C++ core) or `GetParentView()` and performs file I/O using a `BinaryReader` on that parent.

| Entity | Role | Source |
|--------|------|--------|
| `BinaryView` | The base class for all views, providing segment/section management. | [view/elf/elfview.cpp:57]() |
| `BinaryReader` | Used to read structured data from the parent view. | [view/elf/elfview.cpp:146-147]() |
| `FileMetadata` | Manages the underlying file and database state for the view. | [filemetadata.cpp:60-70]() |

Sources: [view/elf/elfview.cpp:57,146-147](), [filemetadata.cpp:60-70](), [binaryviewtype.cpp:27-35]()

## Load Settings and Configuration

`BinaryViewType`s provide configurable settings through `GetLoadSettingsForData()`. These settings allow users to override default behaviors during the load process.

*   **Registration**: Settings are registered using the `Settings::RegisterSetting` API [view/elf/elfview.cpp:24-54]().
*   **Examples**:
    *   `files.elf.maxSectionHeaderCount`: Limits the number of ELF sections parsed [view/elf/elfview.cpp:25-34]().
    *   `files.elf.detectARMBE8Binary`: Enables detection of ARM BE8 mixed-endian binaries [view/elf/elfview.cpp:36-43]().
    *   `files.elf.overrideX86Endianness`: Forces little-endian for x86 ELF files [view/elf/elfview.cpp:45-52]().

Sources: [view/elf/elfview.cpp:24-54](), [binaryviewtype.cpp:78-86]()

## UI Integration

The `BinaryViewType` system is exposed to the user through various UI components:

*   **`OptionsDialog`**: Allows users to select the "Load As" (BinaryViewType) and configure settings before opening a file [ui/options.h:28-50]().
*   **`SettingsEditor`**: A widget used within the options dialog to modify specific loader settings [ui/settingsview.h:151-244]().
*   **`ContainerBrowser`**: Used when a file contains multiple possible views (e.g., universal binaries or archives) to let the user select which to extract/open [ui/containerbrowser.h:78-129]().

Sources: [ui/options.h:28-50](), [ui/settingsview.h:151-244](), [ui/containerbrowser.h:78-129]()

---

# Page: Format Loaders

# Format Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [objectivec/objc.cpp](objectivec/objc.cpp)
- [objectivec/objc.h](objectivec/objc.h)
- [plugins/idb_import/Cargo.toml](plugins/idb_import/Cargo.toml)
- [plugins/idb_import/src/lib.rs](plugins/idb_import/src/lib.rs)
- [plugins/idb_import/src/types.rs](plugins/idb_import/src/types.rs)
- [python/examples/mappedview.py](python/examples/mappedview.py)
- [view/elf/elfview.cpp](view/elf/elfview.cpp)
- [view/elf/elfview.h](view/elf/elfview.h)
- [view/macho/chained_fixups.cpp](view/macho/chained_fixups.cpp)
- [view/macho/chained_fixups.h](view/macho/chained_fixups.h)
- [view/macho/machoview.cpp](view/macho/machoview.cpp)
- [view/macho/machoview.h](view/macho/machoview.h)
- [view/macho/objc.cpp](view/macho/objc.cpp)
- [view/macho/objc.h](view/macho/objc.h)
- [view/md1rom/md1rom.cpp](view/md1rom/md1rom.cpp)
- [view/pe/coffview.cpp](view/pe/coffview.cpp)
- [view/pe/coffview.h](view/pe/coffview.h)
- [view/pe/peview.cpp](view/pe/peview.cpp)
- [view/pe/teview.cpp](view/pe/teview.cpp)
- [view/pe/teview.h](view/pe/teview.h)
- [view/sharedcache/core/ObjC.cpp](view/sharedcache/core/ObjC.cpp)
- [view/sharedcache/core/ObjC.h](view/sharedcache/core/ObjC.h)

</details>



Format loaders are specialized `BinaryView` implementations that parse binary file formats (Mach-O, ELF, PE/COFF, TE, etc.) and create structured representations of executables. Each loader reads format-specific headers, creates segments and sections, extracts symbols, applies relocations, and prepares the binary for analysis.

For information about the `BinaryViewType` registration and format detection system, see [Binary View Types](#4.1). For relocation and fixup processing details, see [Relocation and Fixup Processing](#4.4).

## Format Loader Architecture

All format loaders inherit from `BinaryView` and follow a common initialization pattern. The loader is constructed with a parent view (typically `Raw`), parses headers during construction, then completes initialization in the `Init()` method.

### Code Entity Relationship: Loader Lifecycle
The following diagram bridges the conceptual loading phases to the specific C++ classes and methods used in the implementation.

Title: Format Loader Initialization Flow
```mermaid
flowchart TB
    BVType["BinaryViewType::Register()"]
    Constructor["ElfView::ElfView() / MachoView::MachoView()"]
    ParseHeaders["ParseHeaders() / HeaderForAddress()"]
    InitMethod["BinaryView::Init()"]
    
    subgraph "Data Mapping"
        CreateSegs["AddAutoSegment()"]
        CreateSects["AddAutoSection()"]
    end

    subgraph "Analysis Preparation"
        ParseSyms["DefineAutoSymbol()"]
        ApplyRelocs["ApplyRelocation()"]
        EntryPoint["AddEntryPointForAnalysis()"]
    end

    BVType --> Constructor
    Constructor --> ParseHeaders
    ParseHeaders --> InitMethod
    InitMethod --> CreateSegs
    CreateSegs --> CreateSects
    CreateSects --> ParseSyms
    ParseSyms --> ApplyRelocs
    ApplyRelocs --> EntryPoint
```
Sources: [view/elf/elfview.cpp:18-21](), [view/elf/elfview.cpp:57-127](), [view/macho/machoview.cpp:25-26](), [view/pe/peview.cpp:66-71]()

### Common Implementation Pattern

All loaders implement these core methods to satisfy the `BinaryView` interface:

| Method | Purpose | Implementation Example |
|--------|---------|------------------------|
| `Constructor` | Parse file headers, determine format validity | [view/elf/elfview.cpp:57-127]() |
| `PerformGetEntryPoint` | Return the entry point address | [view/pe/peview.cpp:1115-1118]() |
| `PerformGetDefaultEndianness` | Return byte order | [view/elf/elfview.cpp:71]() |
| `PerformIsRelocatable` | Indicate if image is position-independent | [view/elf/elfview.cpp:72]() |
| `PerformGetAddressSize` | Return pointer size (4 or 8 bytes) | [view/elf/elfview.cpp:69-70]() |

## Mach-O Format Loader

The `MachoView` class parses Apple Mach-O executables, handling both 32-bit and 64-bit variants, as well as various Apple-specific features like chained fixups and Objective-C metadata.

Title: Mach-O Load Command Dispatch
```mermaid
flowchart LR
    Header["mach_header / mach_header_64"]
    CmdLoop["Load Command Loop"]
    
    subgraph "Command Handlers"
        LC_SEG["LC_SEGMENT_64<br/>segment_command_64"]
        LC_SYM["LC_SYMTAB<br/>symtab_command"]
        LC_DYSYM["LC_DYSYMTAB<br/>dysymtab_command"]
        LC_DYLD_FIX["LC_DYLD_CHAINED_FIXUPS<br/>linkedit_data_command"]
        LC_MAIN["LC_MAIN<br/>entry_point_command"]
    end
    
    Header --> CmdLoop
    CmdLoop --> LC_SEG
    CmdLoop --> LC_SYM
    CmdLoop --> LC_DYSYM
    CmdLoop --> LC_DYLD_FIX
    CmdLoop --> LC_MAIN
```
Sources: [view/macho/machoview.cpp:35-100](), [view/macho/machoview.cpp:378-865]()

### Mach-O Load Commands
Key load commands and their identifiers in the codebase:

| Load Command | Code Identifier | Purpose |
|--------------|-----------------|---------|
| `LC_SEGMENT_64` | `LC_SEGMENT_64` | 64-bit memory segment definition [view/macho/machoview.h:64]() |
| `LC_SYMTAB` | `LC_SYMTAB` | Static symbol table location [view/macho/machoview.h:152]() |
| `LC_DYLD_INFO_ONLY` | `LC_DYLD_INFO_ONLY` | Compressed dyld export/bind info [view/macho/machoview.h:17]() |
| `LC_DYLD_CHAINED_FIXUPS` | `LC_DYLD_CHAINED_FIXUPS` | Modern Apple fixup format [view/macho/machoview.h:192]() |

### Objective-C Metadata Parsing
Binary Ninja provides deep integration for Objective-C metadata through `ObjCProcessor`. For Mach-O, this is implemented in `MachoObjCProcessor`.

*   **Detection**: Checks for sections like `__objc_classlist`, `__objc_catlist`, and `__objc_protolist` [view/macho/objc.cpp:84-88]().
*   **Data Structures**: Parses `class_t`, `method_t`, and `category_t` [objectivec/objc.h:14-101]().
*   **Method Handling**: Supports relative method selectors found in modern shared caches [view/sharedcache/core/ObjC.cpp:95-111]().

Sources: [objectivec/objc.cpp:124-214](), [view/macho/objc.cpp:79-93]()

## ELF Format Loader

The `ElfView` class parses ELF (Executable and Linkable Format) binaries. It supports a wide range of architectures and OS-specific extensions (GNU, Android, etc.).

### ELF Structures and Types
The implementation relies on standard ELF structures mapped to C++ types:

| ELF Structure | C++ Implementation | Source |
|---------------|--------------------|--------|
| ELF Header | `Elf64Header` | [view/elf/elfview.cpp:62]() |
| Program Header | `Elf64ProgramHeader` | [view/elf/elfview.cpp:153]() |
| Section Header | `Elf64SectionHeader` | [view/elf/elfview.cpp:101]() |
| Dynamic Entry | `Elf64DynamicEntry` | [view/elf/elfview.h:58-93]() |

### Dynamic Table Processing
The loader parses the `PT_DYNAMIC` segment to resolve dependencies and relocation tables:
*   `DT_NEEDED`: Shared library dependencies [view/elf/elfview.h:59]().
*   `DT_RELA` / `DT_REL`: Relocation table addresses [view/elf/elfview.h:65-78]().
*   `DT_INIT_ARRAY`: Initialization function pointers [view/elf/elfview.h:84]().

Sources: [view/elf/elfview.cpp:149-175](), [view/elf/elfview.h:6-53]()

## PE/COFF and TE Loaders

### PE Format Loader (`PEView`)
The PE loader handles Windows executables and DLLs. It processes the DOS header, COFF header, and Optional Header to map the binary into memory.
*   **Data Directories**: Processes `IMAGE_DATA_DIRECTORY` entries including Export Table, Import Table, and Resource Table [view/pe/peview.cpp:23]().
*   **Rich Header**: Parses the undocumented Microsoft "Rich" header to extract build tool telemetry [view/pe/peview.cpp:152-221]().
*   **Resources**: Recursively parses the `RT_RESOURCE` directory [view/pe/peview.cpp:26-64]().

### Terse Executable (`TEView`)
Used primarily in UEFI environments, the `TEView` parses the `TEImageHeader`.
*   **Header**: `TEImageHeader` contains basic machine info and two data directories (Relocations and Debug) [view/pe/teview.cpp:21-63]().
*   **Section Mapping**: Maps `TEImageSectionHeader` entries to auto-segments and sections [view/pe/teview.cpp:65-143]().

Sources: [view/pe/peview.cpp:22-53](), [view/pe/teview.cpp:21-143]()

## Specialized Loaders and Imports

### MD1ROM Loader
The `Md1romView` handles MediaTek MD1ROM firmware. It is notable for its handling of multiple segments and LZMA-compressed debug information.
*   **Segment Parsing**: Reads segment headers with magic values `MAGIC_1` and `MAGIC_2` [view/md1rom/md1rom.cpp:17-40]().
*   **Debug Info**: Extracts `md1_dbginfo` and `md1_mddb` segments for symbol recovery [view/md1rom/md1rom.cpp:120-150]().

### IDB Import
The IDB import plugin allows migrating analysis from IDA Pro databases.
*   **Implementation**: Written in Rust, it parses the `.idb` or `.i64` file format [plugins/idb_import/Cargo.toml:1-10]().
*   **Data Flow**: Maps IDA's internal representation of functions, types, and comments to Binary Ninja's core entities [plugins/idb_import/src/lib.rs:1-20]().

Sources: [view/md1rom/md1rom.cpp:17-209](), [plugins/idb_import/src/lib.rs:1-20]()

## Format Loader Utilities

### BinaryReader
Format loaders extensively use `BinaryReader` for architecture-agnostic data access.
*   **Endianness**: `SetEndianness` is used to handle cross-endian parsing (e.g., MIPS or PowerPC) [view/elf/elfview.cpp:147]().
*   **Pointer Sizes**: `ReadPointer` automatically respects the `BinaryView` address size [view/macho/objc.cpp:59-62]().

### Segment Flags
Loaders map format-specific permissions to Binary Ninja `SegmentFlag` values:
*   `SegmentReadable` [view/pe/teview.cpp:120]()
*   `SegmentWritable` [view/pe/teview.cpp:118]()
*   `SegmentExecutable` [view/pe/teview.cpp:122]()

Sources: [view/macho/machoview.h:100-105](), [view/pe/teview.cpp:112-130]()

---

# Page: Shared Cache System

# Shared Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/kernelcache.md](docs/guide/kernelcache.md)
- [docs/guide/sharedcache.md](docs/guide/sharedcache.md)
- [docs/img/dsc/triage-images.png](docs/img/dsc/triage-images.png)
- [docs/img/dsc/triage-mappings-and-regions.png](docs/img/dsc/triage-mappings-and-regions.png)
- [docs/img/dsc/triage-symbols.png](docs/img/dsc/triage-symbols.png)
- [docs/img/kc/triage-images.png](docs/img/kc/triage-images.png)
- [docs/img/kc/triage-symbols.png](docs/img/kc/triage-symbols.png)
- [examples/triage/files.cpp](examples/triage/files.cpp)
- [examples/triage/triage.cpp](examples/triage/triage.cpp)
- [plugins/warp/ui/matched.h](plugins/warp/ui/matched.h)
- [plugins/warp/ui/shared/constraint.cpp](plugins/warp/ui/shared/constraint.cpp)
- [plugins/warp/ui/shared/function.cpp](plugins/warp/ui/shared/function.cpp)
- [view/kernelcache/core/KernelCache.cpp](view/kernelcache/core/KernelCache.cpp)
- [view/kernelcache/core/KernelCacheController.cpp](view/kernelcache/core/KernelCacheController.cpp)
- [view/kernelcache/core/KernelCacheView.cpp](view/kernelcache/core/KernelCacheView.cpp)
- [view/kernelcache/core/KernelCacheView.h](view/kernelcache/core/KernelCacheView.h)
- [view/kernelcache/core/MachO.cpp](view/kernelcache/core/MachO.cpp)
- [view/kernelcache/core/MachOProcessor.cpp](view/kernelcache/core/MachOProcessor.cpp)
- [view/kernelcache/core/Utility.cpp](view/kernelcache/core/Utility.cpp)
- [view/kernelcache/core/Utility.h](view/kernelcache/core/Utility.h)
- [view/kernelcache/core/transformers/libDER/oids.c](view/kernelcache/core/transformers/libDER/oids.c)
- [view/kernelcache/ui/kctriage.cpp](view/kernelcache/ui/kctriage.cpp)
- [view/kernelcache/ui/kctriage.h](view/kernelcache/ui/kctriage.h)
- [view/kernelcache/ui/symboltable.cpp](view/kernelcache/ui/symboltable.cpp)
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
- [view/sharedcache/core/SlideInfo.cpp](view/sharedcache/core/SlideInfo.cpp)
- [view/sharedcache/core/VirtualMemory.cpp](view/sharedcache/core/VirtualMemory.cpp)
- [view/sharedcache/core/VirtualMemory.h](view/sharedcache/core/VirtualMemory.h)
- [view/sharedcache/core/ffi.cpp](view/sharedcache/core/ffi.cpp)
- [view/sharedcache/ui/dsctriage.cpp](view/sharedcache/ui/dsctriage.cpp)
- [view/sharedcache/ui/dsctriage.h](view/sharedcache/ui/dsctriage.h)
- [view/sharedcache/ui/symboltable.cpp](view/sharedcache/ui/symboltable.cpp)
- [view/sharedcache/ui/symboltable.h](view/sharedcache/ui/symboltable.h)
- [view/sharedcache/workflow/SharedCacheWorkflow.cpp](view/sharedcache/workflow/SharedCacheWorkflow.cpp)
- [view/sharedcache/workflow/SharedCacheWorkflow.h](view/sharedcache/workflow/SharedCacheWorkflow.h)

</details>



This page documents Binary Ninja's support for Apple's dyld shared cache format (`dyld_shared_cache`), a specialized container format that consolidates system libraries and frameworks into a single optimized cache file for performance and memory efficiency on iOS, macOS, watchOS, and tvOS.

## Overview

Apple's dyld shared cache combines hundreds of system libraries (dylibs) into a single file with a unified virtual address space. This enables:
- **Shared memory pages** across processes using the same libraries
- **Pre-linked libraries** to eliminate runtime linking overhead
- **Optimized layout** for improved cache locality and reduced memory footprint

Binary Ninja's shared cache system provides:
- **Multi-file cache support** - handles split caches (primary, secondary, symbols, dylddata, stubs) [view/sharedcache/core/SharedCache.cpp:88-108]()
- **Virtual memory abstraction** - unified address space across multiple files via `VirtualMemory` class [view/sharedcache/core/SharedCache.cpp:163-167]()
- **Selective loading** - load individual images or regions on demand via `SharedCacheController` [view/sharedcache/core/SharedCacheController.cpp:112-118]()
- **Slide information processing** - handles ASLR fixups for all supported slide versions (v2, v3, v5) [view/sharedcache/core/SlideInfo.cpp:151-281]()
- **Complete Mach-O processing** - extracts symbols, segments, sections, and metadata from embedded dylibs [view/sharedcache/core/MachOProcessor.cpp:20-90]()

Sources: [view/sharedcache/core/SharedCache.h:166-262](), [view/sharedcache/core/SharedCacheView.cpp:11-165]()

## System Architecture

The shared cache system processes Apple's complex multi-file format through a layered architecture that separates core data management, virtual memory abstraction, and user interface concerns.

**Core Processing Pipeline**

```mermaid
flowchart TB
    subgraph "Input Files"
        DSC["dyld_shared_cache_arm64e"]
        SymFile[".symbols"]
        DyldData[".dylddata"]
        StubFile["stub files"]
    end

    subgraph "View Layer"
        SCVT["SharedCacheViewType"]
        SCV["SharedCacheView"]
    end

    subgraph "Core Management"
        SCC["SharedCacheController"]
        SC["SharedCache"]
        CE["CacheEntry"]
    end

    subgraph "Virtual Memory System"
        VM["VirtualMemory"]
        VMR["VirtualMemoryRegion"]
    end

    subgraph "Processing Components"
        SCB["SharedCacheBuilder"]
        MP["SharedCacheMachOProcessor"]
        SIP["SlideInfoProcessor"]
    end

    DSC --> SCVT
    SymFile --> SCVT
    DyldData --> SCVT
    StubFile --> SCVT
    
    SCVT --> SCV
    SCV --> SCB
    SCB --> SC
    SCV --> SCC
    SCC --> SC
    
    SC --> VM
    VM --> VMR
    
    SCC --> MP
    SC --> SIP
    SC --> CE
```

Sources: [view/sharedcache/core/SharedCacheView.cpp:45-170](), [view/sharedcache/core/SharedCache.h:166-255](), [view/sharedcache/core/SharedCacheController.cpp:68-110](), [view/sharedcache/core/VirtualMemory.h:22-95]()

## Core Data Structures

The `SharedCache` class serves as the central data repository, managing entries, regions, images, and symbols from multiple shared cache files.

**SharedCache Core Components**

```mermaid
classDiagram
    class SharedCache {
        -uint64_t m_baseAddress
        -std::shared_ptr~VirtualMemory~ m_vm
        -std::vector~CacheEntry~ m_entries
        -AddressRangeMap~CacheRegion~ m_regions
        -std::unordered_map~uint64_t, CacheImage~ m_images
        -std::unordered_map~uint64_t, CacheSymbol~ m_symbols
        -std::unordered_map~std::string, uint64_t~ m_namedSymbols
        +AddEntry(CacheEntry entry)
        +AddRegion(CacheRegion&& region)
        +AddImage(CacheImage&& image)
        +AddSymbol(CacheSymbol symbol)
        +ProcessEntryImages(const CacheEntry& entry)
        +ProcessEntryRegions(const CacheEntry& entry)
        +ProcessEntrySlideInfo(const CacheEntry& entry)
        +GetImageWithName(const std::string& name)
        +GetSymbolWithName(const std::string& name)
    }

    class CacheEntry {
        -CacheEntryType m_type
        -std::string m_filePath
        -std::string m_fileName
        -dyld_cache_header m_header
        -std::vector~dyld_cache_mapping_info~ m_mappings
        -std::vector~std::pair~ m_images
        +FromFile(const std::string& filePath, const std::string& fileName, CacheEntryType type)
        +GetMappedAddress(uint64_t fileOffset)
    }

    class CacheRegion {
        +CacheRegionType type
        +std::string name
        +uint64_t start
        +uint64_t size
        +std::optional~uint64_t~ imageStart
        +BNSegmentFlag flags
        +AsAddressRange()
        +SectionSemanticsForRegion()
    }

    class CacheImage {
        +uint64_t headerAddress
        +std::string path
        +std::vector~uint64_t~ regionStarts
        +std::shared_ptr~SharedCacheMachOHeader~ header
        +GetName()
        +GetDependencies()
    }

    class CacheSymbol {
        +BNSymbolType type
        +uint64_t address
        +std::string name
        +DemangledName(BinaryView& view)
        +GetBNSymbolAndType(BinaryView& view)
    }

    SharedCache "1" *-- "*" CacheEntry : "m_entries"
    SharedCache "1" *-- "*" CacheRegion : "m_regions"
    SharedCache "1" *-- "*" CacheImage : "m_images"
    SharedCache "1" *-- "*" CacheSymbol : "m_symbols"
    CacheEntry ..> CacheImage : "processes into"
    CacheImage --> CacheRegion : "references via regionStarts"
```

Sources: [view/sharedcache/core/SharedCache.h:11-165](), [view/sharedcache/core/SharedCache.cpp:11-161]()

### Cache Entry Processing

The system processes different entry types with specialized handling:

| Entry Type | File Pattern | Processing |
|------------|--------------|------------|
| `Primary` | `dyld_shared_cache_*` | Main cache file with images and mappings [view/sharedcache/core/SharedCache.h:108]() |
| `Secondary` | Split cache segments | Additional cache segments [view/sharedcache/core/SharedCache.h:109]() |
| `Symbols` | `*.symbols` | Symbol table data, adjusted mappings [view/sharedcache/core/SharedCache.cpp:94-100]() |
| `DyldData` | `*.dylddata` | Dynamic loader data regions [view/sharedcache/core/SharedCache.cpp:89-93]() |
| `Stub` | Stub files | Branch island stub code [view/sharedcache/core/SharedCache.cpp:101-108]() |

Sources: [view/sharedcache/core/SharedCache.h:106-116](), [view/sharedcache/core/SharedCache.cpp:48-147]()

### Region Classification System

The system classifies memory regions into distinct types for proper analysis and memory mapping:

| Region Type | Purpose | Flag Assignment | Processing |
|-------------|---------|-----------------|------------|
| `CacheRegionType::Image` | Dylib segments (__TEXT, __DATA) | From Mach-O segment protections [view/sharedcache/core/SharedCache.h:38]() | Created from Mach-O segments |
| `CacheRegionType::StubIsland` | Branch islands, stub code | `SegmentReadable \| SegmentExecutable` | Created from `branchPoolsCount` entries [view/sharedcache/core/SharedCache.cpp:134-144]() |
| `CacheRegionType::DyldData` | Dyld loader data | `SegmentReadable \| SegmentDenyWrite` | From `.dylddata` file mappings [view/sharedcache/core/SharedCache.h:40]() |
| `CacheRegionType::NonImage` | Unmapped gaps | `SegmentReadable \| SegmentWritable` | Default for unclassified mappings [view/sharedcache/core/SharedCache.h:41]() |

Sources: [view/sharedcache/core/SharedCache.h:36-78](), [view/sharedcache/core/SharedCache.cpp:170-184]()

## Virtual Memory Abstraction

The `VirtualMemory` system provides a unified address space across multiple shared cache files, enabling transparent access to data regardless of the underlying file structure.

**Virtual Memory Architecture**

```mermaid
classDiagram
    class VirtualMemory {
        -std::shared_mutex m_regionMutex
        -AddressRangeMap~VirtualMemoryRegion~ m_regions
        -uint64_t m_addressSize
        +MapRegion(std::shared_ptr~MappedFileRegion~ file, AddressRange mappedRange, uint64_t fileOffset)
        +IsAddressMapped(uint64_t address)
        +ReadPointer(uint64_t address)
        +ReadBuffer(uint64_t address, size_t length)
    }

    class VirtualMemoryRegion {
        +uint64_t fileOffset
        +std::shared_ptr~MappedFileRegion~ file
    }

    VirtualMemory "1" *-- "*" VirtualMemoryRegion
```

Sources: [view/sharedcache/core/VirtualMemory.h:22-95](), [view/sharedcache/core/VirtualMemory.cpp:3-100]()

## SharedCacheController Management

The `SharedCacheController` manages the interface between the core shared cache data and Binary Ninja's analysis engine, handling selective loading of regions and images with proper state tracking.

**Controller Architecture**

```mermaid
classDiagram
    class SharedCacheController {
        -SharedCache m_cache
        -std::unordered_set~uint64_t~ m_loadedRegions
        -std::unordered_set~uint64_t~ m_loadedImages
        -std::regex m_regionFilter
        -bool m_processObjC
        -bool m_processCFStrings
        -std::shared_mutex m_loadMutex
        +Initialize(BinaryView& view, SharedCache&& cache)
        +FromView(const BinaryView& view)
        +ApplyRegion(BinaryView& view, const CacheRegion& region)
        +ApplyImage(BinaryView& view, const CacheImage& image)
    }

    class GlobalControllers {
        +std::map~ViewId, DSCRef~SharedCacheController~~
        +DeleteController(const FileMetadata& file)
        +RegisterSharedCacheControllerDestructor()
    }

    SharedCacheController --> SharedCache : "manages m_cache"
    GlobalControllers "1" *-- "*" SharedCacheController
```

Sources: [view/sharedcache/core/SharedCacheController.cpp:57-110](), [view/sharedcache/core/SharedCacheController.h:35-71]()

## View Integration and Processing Pipeline

The `SharedCacheView` integrates with Binary Ninja's view system, providing format detection, initialization, and settings management for shared cache analysis.

**Settings Integration**

The view supports comprehensive configuration through Binary Ninja's settings system [view/sharedcache/core/SharedCacheView.cpp:82-146]():

| Setting Key | Type | Default | Purpose |
|-------------|------|---------|---------|
| `loader.dsc.processCFStrings` | bool | true | Process CoreFoundation string metadata [view/sharedcache/core/SharedCacheView.cpp:82-88]() |
| `loader.dsc.processObjC` | bool | true | Process Objective-C class/method metadata [view/sharedcache/core/SharedCacheView.cpp:98-104]() |
| `loader.dsc.regionFilter` | string | `".*LINKEDIT.*"` | Regex to skip loading specific regions [view/sharedcache/core/SharedCacheView.cpp:106-112]() |
| `loader.dsc.autoLoadStubsAndDyldData` | bool | true | Auto-load stub islands and dyld data [view/sharedcache/core/SharedCacheView.cpp:122-128]() |
| `loader.dsc.autoLoadPattern` | string | `".*libsystem_c.dylib"` | Auto-load matching images [view/sharedcache/core/SharedCacheView.cpp:90-96]() |
| `loader.dsc.processFunctionStarts` | bool | true | Add function starts from Mach-O tables [view/sharedcache/core/SharedCacheView.cpp:130-136]() |

Sources: [view/sharedcache/core/SharedCacheView.cpp:45-165]()

## Image Processing and Mach-O Integration

The system processes individual dylib images within the shared cache, extracting Mach-O structure, symbols, and metadata for analysis integration.

**Image Processing Architecture**

```mermaid
classDiagram
    class SharedCacheMachOHeader {
        +uint64_t textBase
        +std::string identifierPrefix
        +std::string installName
        +mach_header_64 ident
        +symtab_command symtab
        +linkedit_data_command exportTrie
        +ReadSymbolTable(VirtualMemory& vm, TableInfo symbolInfo, TableInfo stringInfo)
        +ReadExportSymbolTrie(VirtualMemory& vm)
        +ReadFunctionTable(VirtualMemory& vm)
    }

    class SharedCacheMachOProcessor {
        -Ref~BinaryView~ m_view
        -std::shared_ptr~VirtualMemory~ m_vm
        -bool m_applyFunctions
        +ApplyHeader(const SharedCache& cache, SharedCacheMachOHeader& header)
        +ApplyHeaderSections(SharedCacheMachOHeader& header)
    }

    SharedCacheMachOProcessor ..> SharedCacheMachOHeader : "processes"
```

Sources: [view/sharedcache/core/MachOProcessor.cpp:6-18](), [view/sharedcache/core/MachO.h:19-85]()

## Slide Information Processing

The shared cache uses slide information to support ASLR (Address Space Layout Randomization). The `SlideInfoProcessor` handles different slide info versions and applies pointer fixups during cache loading.

| Version | Pointer Type | Processing Function |
|---------|--------------|-------------------|
| v2 | `dyld_cache_slide_pointer2` | `ApplySlideInfoV2()` [view/sharedcache/core/SlideInfo.cpp:151]() |
| v3 | `dyld_cache_slide_pointer3` | `ApplySlideInfoV3()` [view/sharedcache/core/SlideInfo.cpp:202]() |
| v5 | `dyld_cache_slide_pointer5` | `ApplySlideInfoV5()` [view/sharedcache/core/SlideInfo.cpp:241]() |

Sources: [view/sharedcache/core/SlideInfo.cpp:151-281](), [view/sharedcache/core/SharedCache.cpp:413-449]()

## Workflow-Driven Auto-Loading

The shared cache system includes a specialized workflow to improve analysis by automatically identifying and resolving stubs.

**Stub Analysis Workflow**

```mermaid
flowchart TD
    subgraph "Function Analysis"
        FA["AnalyzeStubFunction()"]
        MLIL["Get Medium Level IL"]
    end

    subgraph "Stub Identification"
        PJE["processJumpExpr()"]
        LSIR["loadStubIslandRegion()"]
        IS["IdentifyStub()"]
    end

    subgraph "BinaryView Update"
        DAS["DefineAutoSymbol()"]
        AADT["ApplyAutoDiscoveredType()"]
    end

    FA --> MLIL
    MLIL --> PJE
    PJE --> LSIR
    PJE --> IS
    IS --> DAS
    IS --> AADT
```

Sources: [view/sharedcache/workflow/SharedCacheWorkflow.cpp:115-200](), [view/sharedcache/workflow/SharedCacheWorkflow.cpp:70-113]()

## Triage UI (DSCTriage)

The `DSCTriageView` is the primary entry point for users, providing a searchable interface for images, symbols, and mappings.

- **Images Tab**: Lists all images, allowing batch loading and dependency resolution [view/sharedcache/ui/dsctriage.cpp:182-191]().
- **Symbols Tab**: Global symbol search across the entire cache [view/sharedcache/ui/dsctriage.cpp:54]().
- **Mappings & Regions**: Detailed view of the cache layout and entry structure [view/sharedcache/ui/dsctriage.cpp:55]().

Sources: [view/sharedcache/ui/dsctriage.cpp:40-67](), [view/sharedcache/ui/dsctriage.h:182-221]()

---

# Page: Relocation and Fixup Processing

# Relocation and Fixup Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/mappedview.py](python/examples/mappedview.py)
- [rust/src/function_recognizer.rs](rust/src/function_recognizer.rs)
- [rust/src/references.rs](rust/src/references.rs)
- [rust/src/relocation.rs](rust/src/relocation.rs)
- [view/elf/elfview.cpp](view/elf/elfview.cpp)
- [view/elf/elfview.h](view/elf/elfview.h)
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

</details>



This document describes how Binary Ninja processes relocations and fixups in different binary file formats. Relocations are metadata entries that describe how to adjust addresses and references in a binary when it is loaded at a different base address than expected, or to resolve external symbol references. Fixups are a more general term encompassing both traditional relocations and modern pointer authentication schemes.

For information about binary format loaders and how they create BinaryView instances, see [4.2 Format Loaders](). For information about symbol processing, see [2.5 Symbol and Relocation Management]().

## Overview

Relocations serve two primary purposes:

1.  **Position-Independent Code**: Allow binaries to be loaded at any address by adjusting internal pointers relative to a base address.
2.  **External Symbol Resolution**: Patch locations that reference symbols from shared libraries or other modules.

Binary Ninja represents relocations using the `BNRelocationInfo` structure and provides the `DefineRelocation` API to apply them to the `BinaryView`. Each binary format (ELF, PE, Mach-O) has its own relocation encoding and processing pipeline.

**Sources:** [view/macho/machoview.cpp:1016-1033](), [view/elf/elfview.cpp:1016-1090]()

## Core Relocation Representation

```mermaid
graph TB
    subgraph "BNRelocationInfo Structure"
        RelInfo["BNRelocationInfo"]
        Type["type: BNRelocationType"]
        PCRel["pcRelative: bool"]
        BaseRel["baseRelative: bool"]
        Size["size: size_t"]
        TruncSize["truncateSize: size_t"]
        Native["nativeType: uint64_t"]
        Addend["addend: size_t"]
        HasSign["hasSign: bool"]
        Implicit["implicitAddend: bool"]
        External["external: bool"]
        SymIdx["symbolIndex: size_t"]
        SecIdx["sectionIndex: size_t"]
        Addr["address: uint64_t"]
    end
    
    subgraph "Processing Pipeline"
        ParseEntry["Parse Format-Specific Entry"]
        FillInfo["Populate BNRelocationInfo"]
        ResolveTarget["Resolve Target Value"]
        DefineRel["DefineRelocation()"]
    end
    
    subgraph "Binary Format Parsers"
        ELFParser["ElfView::ParseRelocationEntry()"]
        PEParser["PEView::ApplyBaseRelocations()"]
        MachoParser["MachoView::ParseRelocationEntry()"]
        ChainedParser["ChainedFixupProcessor"]
    end
    
    ParseEntry --> FillInfo
    FillInfo --> ResolveTarget
    ResolveTarget --> DefineRel
    
    ELFParser --> ParseEntry
    PEParser --> ParseEntry
    MachoParser --> ParseEntry
    ChainedParser --> ParseEntry
    
    RelInfo --> Type
    RelInfo --> PCRel
    RelInfo --> BaseRel
    RelInfo --> Size
```

**Diagram: Relocation Processing Architecture**

The `BNRelocationInfo` structure (and its Rust counterpart `RelocationInfo`) contains all information needed to apply a relocation:

| Field | Purpose |
| :--- | :--- |
| `type` | Standard or format-specific relocation type |
| `pcRelative` | Whether the relocation is PC-relative |
| `baseRelative` | Whether to add the module base address |
| `size` | Size of the data to be written |
| `truncateSize` | Size to truncate result to after computation |
| `nativeType` | Original format-specific relocation type |
| `addend` | Value to add to the target |
| `implicitAddend` | Whether to read addend from the binary |
| `external` | Whether this references an external symbol |
| `symbolIndex` | Index into symbol table (if external) |
| `sectionIndex` | Index into section table |
| `address` | Address where relocation should be applied |

**Sources:** [rust/src/relocation.rs:87-105](), [view/elf/elfview.cpp:1016-1090]()

## ELF Relocation Processing

ELF binaries use two relocation formats: `REL` (implicit addend) and `RELA` (explicit addend). Relocations are stored in dedicated sections (`.rel*` or `.rela*`) and in the dynamic segment for runtime relocations.

```mermaid
graph TB
    subgraph "ELF Relocation Sources"
        SectionRel[".rel.* sections"]
        SectionRela[".rela.* sections"]
        DynamicRel["DT_REL dynamic entry"]
        DynamicRela["DT_RELA dynamic entry"]
        PLTREL["DT_JMPREL (PLT relocations)"]
    end
    
    subgraph "Processing Flow"
        GetRelocEntries["GetRelocEntries()"]
        ParseEntry["ParseRelocationEntry()"]
        CheckType["Check Architecture Type"]
        FillStruct["Fill BNRelocationInfo"]
        DefineReloc["DefineRelocation()"]
    end
    
    subgraph "Relocation Types by Arch"
        x86Types["R_386_* types"]
        x64Types["R_X86_64_* types"]
        ARMTypes["R_ARM_* types"]
        AARCH64Types["R_AARCH64_* types"]
    end
    
    SectionRel --> GetRelocEntries
    SectionRela --> GetRelocEntries
    DynamicRel --> GetRelocEntries
    DynamicRela --> GetRelocEntries
    PLTREL --> GetRelocEntries
    
    GetRelocEntries --> ParseEntry
    ParseEntry --> CheckType
    CheckType --> FillStruct
    FillStruct --> DefineReloc
    
    CheckType --> x86Types
    CheckType --> x64Types
    CheckType --> ARMTypes
    CheckType --> AARCH64Types
```

**Diagram: ELF Relocation Discovery and Processing Pipeline**

### ELF Relocation Entry Format

ELF uses different entry structures based on whether addends are explicit. The `ElfView` constructor initializes trackers for these sections at [view/elf/elfview.cpp:80-81]().

The `ParseRelocationEntry` function at [view/elf/elfview.cpp:1016-1090]() handles architecture-specific relocation types:

*   **x86-64 relocations**:
    *   `R_X86_64_64`: Absolute 64-bit reference.
    *   `R_X86_64_PC32`: PC-relative 32-bit reference.
    *   `R_X86_64_GLOB_DAT`: GOT entry for symbol.
    *   `R_X86_64_JUMP_SLOT`: PLT entry for function.
*   **ARM/AARCH64 relocations**:
    *   `R_AARCH64_ABS64`: Absolute 64-bit address.
    *   `R_AARCH64_CALL26`: 26-bit PC-relative call.
    *   `R_ARM_JUMP_SLOT`: PLT entry.

**Sources:** [view/elf/elfview.cpp:80-81](), [view/elf/elfview.cpp:1016-1090](), [view/elf/elfview.h:171-173]()

## PE and TE Base Relocations

PE binaries use a base relocation table to adjust pointers when the image is loaded at a different address than the preferred image base. Terse Executables (TE), used in EFI, follow a simplified version of this logic.

```mermaid
graph TB
    subgraph "PE/TE Relocation Discovery"
        DataDir["IMAGE_DIRECTORY_ENTRY_BASERELOC"]
        RelocDir["Base Relocation Directory"]
        RelocTable["Relocation Blocks"]
    end
    
    subgraph "Relocation Block Structure"
        BlockHeader["Block Header"]
        PageRVA["virtualAddress: uint32_t"]
        BlockSize["sizeOfBlock: uint32_t"]
        Entries["Relocation Entries[]"]
    end
    
    subgraph "Processing"
        ApplyBase["ApplyBaseRelocations()"]
        ReadBlock["Read Block Header"]
        ProcessEntries["Process Entries"]
        CalcAddr["address = pageRVA + offset"]
        DefineRel["DefineRelocation()"]
    end
    
    DataDir --> RelocDir
    RelocDir --> RelocTable
    RelocTable --> BlockHeader
    BlockHeader --> PageRVA
    BlockHeader --> BlockSize
    
    ApplyBase --> ReadBlock
    ReadBlock --> ProcessEntries
    ProcessEntries --> CalcAddr
    CalcAddr --> DefineRel
```

**Diagram: PE/TE Base Relocation Structure and Processing**

### PE/TE Relocation Format

PE relocations are organized in blocks, each covering a 4KB page. The `TEView` specifically parses data directories for relocations at [view/pe/teview.cpp:31-32]().

**Common PE types:**
| Type | Value | Description |
| :--- | :--- | :--- |
| `IMAGE_REL_BASED_ABSOLUTE` | 0 | Padding, skip |
| `IMAGE_REL_BASED_HIGHLOW` | 3 | 32-bit address |
| `IMAGE_REL_BASED_DIR64` | 10 | 64-bit address |

**Sources:** [view/pe/peview.cpp:23](), [view/pe/teview.cpp:31-32](), [view/pe/teview.h:35]()

## Mach-O Traditional Relocations

Mach-O binaries support several relocation mechanisms. Traditional relocations are stored in section headers or the `dysymtab` load command.

### Mach-O Relocation Entry Format

At [view/macho/machoview.cpp](), the relocation entry structure is parsed based on `r_address` and `r_symbolnum`. The architecture-specific logic is handled in `ParseRelocationEntry`.

**x86-64**:
*   `X86_64_RELOC_UNSIGNED`: Absolute reference.
*   `X86_64_RELOC_SIGNED`: Signed PC-relative.
*   `X86_64_RELOC_BRANCH`: Branch displacement.

**ARM64**:
*   `ARM64_RELOC_UNSIGNED`: Absolute reference.
*   `ARM64_RELOC_BRANCH26`: 26-bit branch.

**Sources:** [view/macho/machoview.cpp:1016-1297](), [view/macho/machoview.h:150-161]()

## Mach-O Chained Fixups

Modern Mach-O binaries (especially ARM64e) use chained fixups for more efficient relocation and to support pointer authentication (PAC).

### Chained Fixup Architecture

The `ChainedFixupProcessor` class at [view/macho/chained_fixups.cpp]() implements modern fixup processing. Fixups are organized as linked lists (chains) starting at specific page offsets.

**Key components:**

1.  **`dyld_chained_fixups_header`**:
    *   `imports_offset`: Location of import entries.
    *   `symbols_offset`: Location of symbol strings.
    *   `starts_offset`: Location of chain start descriptors.
2.  **`dyld_chained_starts_in_segment`**: Describes chains in one segment.
    *   `pointer_format`: Encoding format for pointers (e.g., `DYLD_CHAINED_PTR_ARM64E`).

### Fixup Entry Formats

The `FixupInfo` structure represents a decoded fixup. It handles both `Bind` and `Rebase` types, including PAC metadata for authenticated pointers.

```cpp
// From view/macho/chained_fixups.h
struct FixupInfo {
    union {
        struct { uint32_t ordinal; int32_t addend; } bind;
        struct { uint64_t target; } rebase;
    };
    FixupType type;
    bool isAuthenticated;
    AuthKeyType authKeyType; // IA, IB, DA, DB
    // ... next pointer
};
```

**Sources:** [view/macho/chained_fixups.cpp:40-68](), [view/macho/chained_fixups.cpp:78-105](), [view/macho/machoview.cpp:92]()

## Integration with BinaryView

All relocation processing ultimately calls `DefineRelocation()` to register the relocation with the `BinaryView`. This API:

1.  Stores relocation metadata for the address.
2.  Potentially patches the binary data with the computed value (rebasing).
3.  Makes the relocation information available to the analysis engine and UI.

The `Relocation` class in the Rust API provides access to these properties via `BNRelocationGetInfo` at [rust/src/relocation.rs:195]().

**Sources:** [rust/src/relocation.rs:187-212](), [view/macho/machoview.cpp:1016-1033](), [view/elf/elfview.cpp:1016-1090]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/more.png](docs/img/more.png)
- [ui/action.h](ui/action.h)
- [ui/commands.h](ui/commands.h)
- [ui/disassemblyview.h](ui/disassemblyview.h)
- [ui/flowgraphwidget.h](ui/flowgraphwidget.h)
- [ui/globalarea.h](ui/globalarea.h)
- [ui/linearview.h](ui/linearview.h)
- [ui/qfileaccessor.h](ui/qfileaccessor.h)
- [ui/searchresult.h](ui/searchresult.h)
- [ui/sidebar.h](ui/sidebar.h)
- [ui/sidebarcontainer.h](ui/sidebarcontainer.h)
- [ui/sidebaricons.h](ui/sidebaricons.h)
- [ui/sidebarwidget.h](ui/sidebarwidget.h)
- [ui/stackview.h](ui/stackview.h)
- [ui/tabwidget.h](ui/tabwidget.h)
- [ui/theme.h](ui/theme.h)
- [ui/tokenizedtextview.h](ui/tokenizedtextview.h)
- [ui/uitypes.h](ui/uitypes.h)
- [ui/util.h](ui/util.h)
- [ui/variablelist.h](ui/variablelist.h)
- [ui/viewframe.h](ui/viewframe.h)

</details>



The User Interface System provides the Qt-based graphical framework for Binary Ninja, including views for displaying binary data, action handling for commands, layout management for flexible workspaces, and rendering infrastructure for consistent visual presentation. This system is implemented entirely in C++ using Qt 6 and provides extension points for plugins to add custom views, sidebars, and UI actions.

For information about:
- The core analysis engine that powers these views, see [Core Analysis Engine](#2)
- Plugin development for extending the UI, see [Plugin and Extension System](#6)
- Python and C++ API details for UI development, see [Language API Reference](#7)

## Architecture Overview

The UI system is organized into several major subsystems that work together to provide the Binary Ninja user experience. At the foundation is Qt 6, which provides windowing, event handling, and widget primitives. On top of this, Binary Ninja implements a view system, action handling framework, layout management, and rendering infrastructure.

### Core UI Components and Relationships

```mermaid
graph TB
    subgraph "Window Layer"
        MainWindow["MainWindow<br/>QMainWindow"]
        UIContext["UIContext<br/>Context Management"]
    end
    
    subgraph "View Management"
        ViewFrame["ViewFrame<br/>QWidget"]
        ViewType["ViewType<br/>Factory Pattern"]
        View["View<br/>Base Interface"]
    end
    
    subgraph "Concrete Views"
        LinearView["LinearView<br/>QAbstractScrollArea"]
        FlowGraphWidget["FlowGraphWidget<br/>QAbstractScrollArea"]
        HexEditor["HexEditor<br/>QAbstractScrollArea"]
        DisassemblyView["DisassemblyView<br/>extends FlowGraphWidget"]
        TokenizedTextView["TokenizedTextView<br/>QAbstractScrollArea"]
    end
    
    subgraph "Layout System"
        Pane["Pane<br/>QWidget"]
        ViewPane["ViewPane<br/>extends Pane"]
        SplitPaneContainer["SplitPaneContainer<br/>QWidget"]
        Splitter["Splitter<br/>Custom Layout"]
    end
    
    subgraph "Action System"
        UIAction["UIAction<br/>Command Definition"]
        UIActionHandler["UIActionHandler<br/>Command Dispatcher"]
        Menu["Menu<br/>Menu Builder"]
        MenuInstance["MenuInstance<br/>QMenu Wrapper"]
    end
    
    subgraph "Rendering"
        RenderContext["RenderContext<br/>Font & Theme"]
        BinaryDataNotification["BinaryDataNotification<br/>Update Events"]
    end
    
    MainWindow --> UIContext
    UIContext --> ViewFrame
    ViewFrame --> View
    ViewFrame --> UIActionHandler
    
    ViewType --> LinearView
    ViewType --> FlowGraphWidget
    ViewType --> HexEditor
    
    LinearView -.implements.-> View
    FlowGraphWidget -.implements.-> View
    HexEditor -.implements.-> View
    DisassemblyView --> FlowGraphWidget
    TokenizedTextView -.implements.-> View
    
    ViewPane --> ViewFrame
    Pane --> SplitPaneContainer
    SplitPaneContainer --> Splitter
    
    UIActionHandler --> UIAction
    UIActionHandler --> Menu
    Menu --> MenuInstance
    
    View --> RenderContext
    View -.implements.-> BinaryDataNotification
    
    style View fill:#f9f9f9
    style ViewFrame fill:#f9f9f9
    style UIActionHandler fill:#f9f9f9
```

**Key Components:**

- **ViewFrame**: Container that manages view instances, history navigation, and coordinates with sidebars. [ui/viewframe.h:361-538]()
- **View**: Abstract interface that all view types implement, providing navigation and data access APIs. [ui/viewframe.h:119-261]()
- **ViewType**: Factory pattern for creating view instances based on priority scores. [ui/viewframe.h:608-617]()
- **Pane**: Widget container that wraps views and provides split/close functionality. [ui/pane.h:30-83]()
- **UIActionHandler**: Dispatches commands to views and manages keyboard shortcuts. [ui/action.h:211-305]()
- **RenderContext**: Manages fonts, colors, and drawing primitives for consistent rendering. [ui/render.h:1-200]()

**Sources:** [ui/viewframe.h:361-538](), [ui/linearview.h:159-262](), [ui/flowgraphwidget.h:71-413](), [ui/action.h:211-305](), [ui/pane.h:30-83]()

## View Framework

The view framework provides the foundation for all visual components in Binary Ninja. Views are registered through a factory pattern, instantiated on demand, and managed by `ViewFrame` containers.

For details, see [View Framework](#5.1).

### View Base Class and Interface

The `View` class ([ui/viewframe.h:119-261]()) defines the core interface that all views must implement:

**Essential Methods:**
- `getData()`: Returns the `BinaryViewRef` being displayed. [ui/viewframe.h:168]()
- `getCurrentOffset()`: Returns the current address or offset. [ui/viewframe.h:169]()
- `getSelectionOffsets()`: Returns the selected address range. [ui/viewframe.h:170]()
- `setSelectionOffsets()`: Sets the selected address range. [ui/viewframe.h:172]()
- `navigate(uint64_t offset)`: Navigates to a specific address. [ui/viewframe.h:173]()
- `getHistoryEntry()`: Serializes current view state for history. [ui/viewframe.h:203]()
- `navigateToHistoryEntry()`: Restores view state from history. [ui/viewframe.h:204]()

**Optional Capabilities:**
- `canAssemble()` / `canCompile()`: Indicates support for assembly/compilation. [ui/viewframe.h:145-146]()
- `canCut()` / `canCopy()` / `canPaste()`: Clipboard operation support. [ui/viewframe.h:194-199]()
- `getCurrentFunction()`: Returns function at current location. [ui/viewframe.h:215]()
- `getILViewType()`: Returns current IL representation being displayed. [ui/viewframe.h:225]()

### ViewFrame Management

```mermaid
graph LR
    FileContext["FileContext<br/>File Metadata"] --> ViewFrame
    ViewFrame["ViewFrame<br/>Tab Container"] --> ViewCache["m_viewCache<br/>Map<QString, QWidget*>"]
    ViewFrame --> History["Navigation History<br/>m_back/m_forward"]
    ViewFrame --> CurrentView["m_view<br/>QWidget*"]
    
    CurrentView --> ViewWidget["Concrete View<br/>LinearView/FlowGraph/etc"]
    ViewWidget -.implements.-> ViewInterface["View Interface"]
    
    ViewFrame --> Sidebar["Sidebar<br/>Cross-refs, Symbols"]
    ViewFrame --> ActionHandler["UIActionHandler<br/>Commands"]
    
    History --> HistoryEntry["HistoryEntry<br/>Serializable State"]
    
    ViewCache --> CachedViews["Cached View Instances<br/>for Fast Switching"]
```

**ViewFrame Responsibilities:**
- **View Caching**: Maintains instances of different view types for the same binary to enable fast switching. [ui/viewframe.h:376]()
- **History Management**: Tracks navigation history with back/forward stacks. [ui/viewframe.h:377]()
- **View Type Selection**: Chooses appropriate view based on user preference and priority scores. [ui/viewframe.h:378-379]()
- **Sidebar Coordination**: Manages sidebar widget visibility and updates. [ui/viewframe.h:433]()
- **Action Context**: Provides context for command execution. [ui/viewframe.h:507]()

**Sources:** [ui/viewframe.h:119-538](), [ui/linearview.h:608-617](), [ui/hexeditor.h:263-274]()

## View Components

Binary Ninja includes several built-in view types that display binary data in different formats. Each view specializes in a particular representation and interaction model.

For details, see [View Components](#5.2).

### LinearView - Disassembly View

`LinearView` ([ui/linearview.h:159-602]()) provides a linear, scrollable disassembly view that displays the binary in address order.

**Key Features:**
- **Linear Display**: Uses `LinearViewCursor` to traverse the binary sequentially. [ui/linearview.h:241]()
- **Multiple IL Levels**: Supports switching between disassembly, LLIL, MLIL, and HLIL. [ui/linearview.h:232-233]()
- **Sticky Header**: Shows function header at top when scrolling. [ui/linearview.h:125-152]()

### FlowGraphWidget - Graph View

`FlowGraphWidget` ([ui/flowgraphwidget.h:71-413]()) displays functions as control flow graphs with interactive nodes and edges.

**Key Features:**
- **Graph Layout**: Uses `FlowGraphLayoutRequest` for automatic layout. [ui/flowgraphwidget.h:98-100]()
- **Node Selection**: Interactive node and edge selection. [ui/flowgraphwidget.h:124-127]()
- **Block Highlighting**: Visual highlighting of related blocks. [ui/flowgraphwidget.h:131-132]()

### HexEditor - Raw Data View

`HexEditor` ([ui/hexeditor.h:24-274]()) provides direct access to the raw bytes of the binary with hex and ASCII display.

**Key Features:**
- **Dual Display**: Shows hex bytes and ASCII/Unicode representation. [ui/hexeditor.h:110-115]()
- **Direct Editing**: Allows typing hex digits or ASCII characters. [ui/hexeditor.h:152-153]()

**Sources:** [ui/linearview.h:159-602](), [ui/flowgraphwidget.h:71-413](), [ui/hexeditor.h:24-274](), [ui/disassemblyview.h:49-271]()

## Sidebar Widgets

The sidebar system provides secondary views that complement the primary data display, such as symbol lists, cross-references, and the feature map.

For details, see [Sidebar Widgets](#5.3).

**Key Sidebar Components:**
- **VariableList**: Displays local and data variables for the current function. [ui/variablelist.h:182-240]()
- **StackView**: Visualizes the stack frame and local variables. [ui/stackview.h:185-255]()
- **SidebarWidget**: Base class for all sidebar components. [ui/sidebarwidget.h:1-100]()

**Sources:** [ui/variablelist.h:182-240](), [ui/stackview.h:185-255](), [ui/sidebar.h:1-100]()

## Action and Menu System

The action system provides a flexible framework for defining commands, binding them to keyboard shortcuts, and organizing them into menus.

For details, see [Action and Menu System](#5.4).

### UIAction and Registration

```mermaid
graph TB
    subgraph "Action Registration"
        RegisterAction["UIAction::registerAction()<br/>name + default keybinding"]
        ActionRegistry["Global Action Registry<br/>name -> keybinding mapping"]
    end
    
    subgraph "Action Binding"
        UIActionHandler1["UIActionHandler<br/>View/Widget Scope"]
        BindAction["bindAction(name, UIAction)<br/>Associate handler"]
    end
    
    subgraph "Action Execution"
        UserInput["Keyboard/Menu Input"]
        ExecuteAction["executeAction(name, context)"]
        IsValid["isValid() check"]
        Activate["activate() callback"]
    end
    
    RegisterAction --> ActionRegistry
    BindAction --> UIActionHandler1
    UserInput --> ExecuteAction
    ExecuteAction --> UIActionHandler1
    ExecuteAction --> IsValid
    IsValid -->|valid| Activate
```

**Action Definition** ([ui/action.h:82-127]()):
- **UIAction**: Struct containing `activate` and `isValid` callbacks. [ui/action.h:82-96]()
- **UIActionContext**: Context object passed to actions containing current view, address, and function. [ui/action.h:58-77]()

**Sources:** [ui/action.h:58-391](), [ui/commands.h:14-117]()

## User Interaction and Forms

The UI system includes specialized handlers for user interaction, including dialogs for renaming symbols, defining types, and editing instructions.

For details, see [User Interaction and Forms](#5.5).

**Common Interactions:**
- **Renaming**: `inputNameForAddress` and `inputNameForLocalVariable`. [ui/commands.h:18-20]()
- **Type Definition**: `askForNewType` and `inputNewType`. [ui/commands.h:25-28]()
- **Instruction Editing**: `InstructionEdit` widget for assembly modification. [ui/instructionedit.h:1-100]()

**Sources:** [ui/commands.h:14-117](), [ui/commentdialog.h:1-50]()

## FlowGraph Rendering

Binary Ninja uses a custom asynchronous layout and rendering engine for flow graphs, supporting multiple architectures and IL levels.

For details, see [FlowGraph Rendering](#5.6).

**Core Rendering Classes:**
- **FlowGraphLayoutRequest**: Handles asynchronous calculation of node positions. [ui/flowgraphwidget.h:99-100]()
- **GraphLayoutCompleteEvent**: Signal sent when layout finishes. [ui/flowgraphwidget.h:24-31]()
- **RenderContext**: Used for drawing tokens and nodes. [ui/render.h:1-200]()

**Sources:** [ui/flowgraphwidget.h:24-413](), [ui/render.h:1-200]()

## Pane and Layout Management

The pane system enables flexible workspace layouts with splits, tabs, and independent view instances.

For details, see [Pane and Layout Management](#5.7).

### Pane Hierarchy

```mermaid
graph TB
    subgraph "Pane Container Structure"
        SplitPaneWidget["SplitPaneWidget<br/>Top-level container"]
        SplitPaneContainer["SplitPaneContainer<br/>Recursive split container"]
        Pane1["Pane<br/>Widget wrapper"]
        ViewPane1["ViewPane<br/>ViewFrame wrapper"]
        Splitter["Splitter<br/>Draggable divider"]
    end
    
    SplitPaneWidget --> SplitPaneContainer
    SplitPaneContainer --> Splitter
    SplitPaneContainer --> Pane1
    Pane1 -.implements.-> ViewPane1
```

**Key Layout Classes:**
- **SplitPaneContainer**: Manages recursive splits. [ui/pane.h:323-403]()
- **Splitter**: Custom widget for draggable dividers. [ui/splitter.h:57-143]()
- **ViewPane**: Integrates `ViewFrame` into the split system. [ui/pane.h:195-223]()

**Sources:** [ui/pane.h:30-403](), [ui/splitter.h:57-143](), [ui/theme.h:1-86]()

---

# Page: View Framework

# View Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binaryviewtype.cpp](binaryviewtype.cpp)
- [database.cpp](database.cpp)
- [examples/breakpoint/src/breakpoint.cpp](examples/breakpoint/src/breakpoint.cpp)
- [examples/uinotification/uinotification.cpp](examples/uinotification/uinotification.cpp)
- [examples/uinotification/uinotification.h](examples/uinotification/uinotification.h)
- [examples/x86_extension/src/x86_extension.cpp](examples/x86_extension/src/x86_extension.cpp)
- [filemetadata.cpp](filemetadata.cpp)
- [python/database.py](python/database.py)
- [python/examples/ui_notifications.py](python/examples/ui_notifications.py)
- [python/filemetadata.py](python/filemetadata.py)
- [python/undo.py](python/undo.py)
- [transform.cpp](transform.cpp)
- [ui/action.h](ui/action.h)
- [ui/commands.h](ui/commands.h)
- [ui/disassemblyview.h](ui/disassemblyview.h)
- [ui/filecontext.h](ui/filecontext.h)
- [ui/flowgraphwidget.h](ui/flowgraphwidget.h)
- [ui/historyview.h](ui/historyview.h)
- [ui/linearview.h](ui/linearview.h)
- [ui/notificationsdispatcher.h](ui/notificationsdispatcher.h)
- [ui/tokenizedtextview.h](ui/tokenizedtextview.h)
- [ui/uicontext.h](ui/uicontext.h)
- [ui/uitypes.h](ui/uitypes.h)
- [ui/util.h](ui/util.h)
- [ui/viewframe.h](ui/viewframe.h)
- [undoaction.cpp](undoaction.cpp)
- [user.cpp](user.cpp)

</details>



The View Framework is Binary Ninja's architecture for managing, displaying, and coordinating multiple synchronized views of binary data. It provides a pluggable system where different view types (disassembly, graph, hex editor, etc.) can be registered, instantiated, and kept in sync while maintaining independent navigation histories.

## Core Architecture

The View Framework centers on three primary abstractions: **ViewFrame** manages view lifecycle and orchestration, **View** provides the common interface all views must implement, and **ViewType** enables pluggable registration of new view types.

### Code Entity Space to System Architecture

This diagram maps the high-level system components to their corresponding C++ classes and member variables in the codebase.

```mermaid
graph TB
    subgraph "View Management"
        ViewFrame["ViewFrame<br/>ui/viewframe.h"]
        ViewType["ViewType<br/>ui/viewtype.h"]
        ViewCache["m_viewCache<br/>std::map&lt;QString, QWidget*&gt;"]
    end
    
    subgraph "View Interface"
        View["View Base Class<br/>ui/viewframe.h"]
        UIActionHandler["UIActionHandler<br/>ui/action.h"]
        HistoryEntry["HistoryEntry<br/>ui/viewframe.h"]
    end
    
    subgraph "View Implementations"
        LinearView["LinearView<br/>ui/linearview.h"]
        FlowGraphWidget["FlowGraphWidget<br/>ui/flowgraphwidget.h"]
        HexEditor["HexEditor<br/>ui/hexeditor.h"]
        DisassemblyContainer["DisassemblyContainer<br/>ui/disassemblyview.h"]
    end
    
    subgraph "Navigation State"
        BackStack["m_back<br/>std::vector&lt;HistoryEntry*&gt;"]
        ForwardStack["m_forward<br/>std::vector&lt;HistoryEntry*&gt;"]
        ViewLocation["ViewLocation<br/>ui/viewframe.h"]
    end
    
    ViewFrame --> ViewType
    ViewFrame --> ViewCache
    ViewFrame --> BackStack
    ViewFrame --> ForwardStack
    
    ViewType -.creates.-> LinearView
    ViewType -.creates.-> DisassemblyContainer
    
    DisassemblyContainer --> FlowGraphWidget
    
    LinearView -.implements.-> View
    FlowGraphWidget -.implements.-> View
    
    View --> UIActionHandler
    View -.creates.-> HistoryEntry
    
    HistoryEntry --> ViewLocation
```

Sources: [ui/viewframe.h:363-541](), [ui/linearview.h:159-170](), [ui/flowgraphwidget.h:71-80](), [ui/action.h:195-200]()

## ViewFrame: The Central Orchestrator

`ViewFrame` ([ui/viewframe.h:363-541]()) is the primary class responsible for managing views within a tab. It handles view creation, switching, caching, and navigation history.

### Key Responsibilities

| Responsibility | Implementation | Methods |
|---------------|----------------|---------|
| View Lifecycle | Creates and caches view widgets | `setViewType()`, `createView()` |
| Navigation History | Maintains back/forward stacks | `back()`, `forward()`, `addHistoryEntry()` |
| View Switching | Switches between cached views | `setViewType()`, `getCurrentView()` |
| Location Management | Tracks and restores locations | `getViewLocation()`, `setViewLocation()` |
| Synchronization | Coordinates with other panes | `syncToOtherViews()`, `syncGroup()` |

### View Cache and Widget Management

`ViewFrame` maintains a cache (`m_viewCache`) that stores created view widgets by type name. This allows instant switching between views without recreation.

```mermaid
graph LR
    ViewFrame["ViewFrame"]
    Cache["m_viewCache<br/>map&lt;QString, QWidget*&gt;"]
    Linear["LinearView Widget"]
    Graph["DisassemblyContainer Widget"]
    
    ViewFrame --> Cache
    Cache --> Linear
    Cache --> Graph
    
    Current["m_view<br/>Current Active Widget"]
    ViewFrame --> Current
    Current -.references.-> Graph
```

Sources: [ui/viewframe.h:378-379](), [ui/viewframe.h:425-427]()

## View Base Class

The `View` abstract base class ([ui/viewframe.h:119-263]()) defines the interface that all view implementations must provide. It bridges the gap between the raw `BinaryView` data and the UI representation.

### Essential Interface Methods

| Category | Methods | Purpose |
|----------|---------|---------|
| Data Access | `getData()`, `getCurrentOffset()` | Retrieve current binary view and position |
| Navigation | `navigate()`, `navigateToFunction()` | Change current location |
| Selection | `getSelectionOffsets()`, `setSelectionOffsets()` | Manage selection ranges |
| Context | `getCurrentFunction()`, `getCurrentArchitecture()` | Retrieve contextual information |
| History | `getHistoryEntry()`, `navigateToHistoryEntry()` | Serialize/restore navigation state |
| IL Context | `getCurrentLowLevelILFunction()`, `getILViewType()` | IL-specific context |

### UIActionHandler Integration

Every view contains a `UIActionHandler` ([ui/viewframe.h:123]()) that manages keyboard shortcuts and menu actions. This is often initialized during `setupView(QWidget* widget)` ([ui/viewframe.h:143]()).

Sources: [ui/viewframe.h:119-143](), [ui/action.h:195-210]()

## Navigation and History System

Binary Ninja uses a robust history system to allow users to navigate back and forth between addresses and view types.

### HistoryEntry Serialization

`HistoryEntry` ([ui/viewframe.h:78-102]()) is an abstract base class for serializing view-specific navigation state. Each view type implements its own history entry subclass to store specific UI state like scroll positions or zoom levels.

| View Type | History Class | Key State |
|-----------|---------------|-----------|
| `LinearView` | `LinearViewHistoryEntry` | `m_topPath`, `m_cursorPath`, `m_highlight` |
| `FlowGraphWidget` | `FlowGraphHistoryEntry` | `m_scrollX`, `m_scrollY`, `m_scale`, `m_addr` |
| `DisassemblyView` | `DisassemblyHistoryEntry` | `m_graphType` (inherited from FlowGraph) |
| `TokenizedTextView`| `TokenizedTextViewHistoryEntry` | `m_topLine`, `m_cursorLine`, `m_highlight` |

Sources: [ui/linearview.h:78-117](), [ui/flowgraphwidget.h:37-69](), [ui/disassemblyview.h:32-42](), [ui/tokenizedtextview.h:22-39]()

### Navigation Flow

When a navigation event occurs (e.g., clicking a branch), the following flow is executed:

```mermaid
sequenceDiagram
    participant V as View (e.g. DisassemblyView)
    participant VF as ViewFrame
    participant HE as HistoryEntry
    
    V->>VF: addHistoryEntry()
    VF->>V: getHistoryEntry()
    V->>HE: Create (e.g. DisassemblyHistoryEntry)
    HE-->>V: entry
    V-->>VF: entry
    VF->>VF: Push to m_back stack
    VF->>V: navigate(newAddress)
```

Sources: [ui/viewframe.h:471-487](), [ui/disassemblyview.h:67-68]()

## View Context and Action Execution

When an action is triggered (via menu or shortcut), the system creates a `UIActionContext` ([ui/action.h:58-77]()) to provide the handler with the current state of the UI.

### UIActionContext Data Flow

This diagram shows how `UIActionContext` aggregates data from the active `View` and `ViewFrame` to provide context to a `UIAction`.

```mermaid
graph LR
    VF["ViewFrame"]
    V["View Implementation"]
    AC["UIActionContext"]
    
    VF -- "context" --> AC
    V -- "view" --> AC
    V -- "getCurrentOffset()" --> AC
    V -- "getCurrentFunction()" --> AC
    V -- "getHighlightTokenState()" --> AC
    
    AC --> Action["UIAction::activate(context)"]
```

Sources: [ui/action.h:58-77](), [ui/viewframe.h:511]()

## View Synchronization

`ViewFrame` supports synchronizing navigation across multiple panes through sync groups. This is coordinated via the `syncToOtherViews()` method ([ui/viewframe.h:525]()).

- **Sync Groups**: ViewFrames with the same `m_preferredSyncGroup` ID will navigate together.
- **Implementation**: When one frame navigates, it calls `syncToOtherViews()`, which iterates through other frames in the `UIContext` and calls `navigateToViewLocation()` on those in the same group.

Sources: [ui/viewframe.h:519-531](), [ui/uicontext.h:202-208]()

## Selection and Cross-Reference Coordination

Views coordinate selection state for cross-reference displays through `SelectionInfoForXref` ([ui/viewframe.h:30-72]()).

- **Address Range**: `addrValid`, `start`, `end`.
- **Type Selection**: `typeValid`, `type` (QualifiedName).
- **Variable Selection**: `localVarValid`, `var`.

Views implement `getSelectionForXref()` ([ui/viewframe.h:171]()) to provide this data to the sidebar widgets when the selection changes.

Sources: [ui/viewframe.h:30-72](), [ui/viewframe.h:171](), [ui/uicontext.h:28]()

---

# Page: View Components

# View Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/triage/byte.cpp](examples/triage/byte.cpp)
- [examples/triage/byte.h](examples/triage/byte.h)
- [examples/triage/entropy.cpp](examples/triage/entropy.cpp)
- [examples/triage/entropy.h](examples/triage/entropy.h)
- [examples/triage/view.cpp](examples/triage/view.cpp)
- [examples/triage/view.h](examples/triage/view.h)
- [linearviewcursor.cpp](linearviewcursor.cpp)
- [linearviewobject.cpp](linearviewobject.cpp)
- [python/examples/triage/file_info.py](python/examples/triage/file_info.py)
- [python/lineardisassembly.py](python/lineardisassembly.py)
- [ui/action.h](ui/action.h)
- [ui/commands.h](ui/commands.h)
- [ui/disassemblyview.h](ui/disassemblyview.h)
- [ui/flowgraphwidget.h](ui/flowgraphwidget.h)
- [ui/hexeditor.h](ui/hexeditor.h)
- [ui/linearview.h](ui/linearview.h)
- [ui/tokenizedtextview.h](ui/tokenizedtextview.h)
- [ui/uitypes.h](ui/uitypes.h)
- [ui/util.h](ui/util.h)
- [ui/viewframe.h](ui/viewframe.h)

</details>



This document describes the primary view implementations in Binary Ninja's UI layer. These components are responsible for displaying binary analysis data to users through various representations including linear disassembly, control flow graphs, and hexadecimal data.

For information about the view management system and navigation framework, see [View Framework](#5.1). For sidebar widgets like cross-reference viewers and the scripting console, see [Sidebar Widgets](#5.3). For the action system and menu integration, see [Action and Menu System](#5.4).

## View Architecture

All view implementations in Binary Ninja share a common architecture built on Qt widgets and the core `View` abstract base class.

### View Class Hierarchy

Title: UI View Component Hierarchy
```mermaid
graph TB
    QAbstractScrollArea["QAbstractScrollArea<br/>(Qt Base)"]
    View["View<br/>Abstract Base"]
    BinaryDataNotification["BinaryDataNotification<br/>Observer"]
    
    LinearView["LinearView"]
    FlowGraphWidget["FlowGraphWidget"]
    HexEditor["HexEditor"]
    TokenizedTextView["TokenizedTextView"]
    DisassemblyView["DisassemblyView"]
    
    QAbstractScrollArea --> LinearView
    QAbstractScrollArea --> FlowGraphWidget
    QAbstractScrollArea --> HexEditor
    QAbstractScrollArea --> TokenizedTextView
    
    View --> LinearView
    View --> FlowGraphWidget
    View --> HexEditor
    View --> TokenizedTextView
    
    BinaryDataNotification --> LinearView
    BinaryDataNotification --> FlowGraphWidget
    BinaryDataNotification --> HexEditor
    BinaryDataNotification --> TokenizedTextView
    
    FlowGraphWidget --> DisassemblyView
    
    DisassemblyContainer["DisassemblyContainer<br/>ViewContainer"] --> DisassemblyView
    DisassemblyContainer --> DisassemblyFunctionHeader
```

**Sources:** [ui/viewframe.h:119-120](), [ui/linearview.h:159-160](), [ui/flowgraphwidget.h:71-76](), [ui/hexeditor.h:24-29](), [ui/tokenizedtextview.h:45-49](), [ui/disassemblyview.h:49-50]()

### View Base Class

The `View` class defines the common interface for all view types:

| Method | Purpose |
|--------|---------|
| `getData()` | Returns the `BinaryViewRef` being displayed [ui/viewframe.h:168]() |
| `getCurrentOffset()` | Returns current address/offset in view [ui/viewframe.h:169]() |
| `navigate(uint64_t)` | Navigate to a specific address [ui/viewframe.h:173]() |
| `getSelectionOffsets()` | Get current selection range [ui/viewframe.h:170]() |
| `setSelectionOffsets()` | Set selection programmatically [ui/viewframe.h:172]() |
| `getCurrentFunction()` | Get currently displayed function [ui/viewframe.h:231]() |
| `getHistoryEntry()` | Create serializable history state [ui/viewframe.h:241]() |
| `navigateToHistoryEntry()` | Restore view state [ui/viewframe.h:242]() |
| `copy()` / `paste()` | Clipboard operations [ui/viewframe.h:195-198]() |
| `updateFonts()` / `updateTheme()` | UI refresh [ui/viewframe.h:186-187]() |

Views also implement `BinaryDataNotification` callbacks to respond to analysis updates:
- `OnBinaryDataWritten` / `OnBinaryDataInserted` / `OnBinaryDataRemoved` [ui/tokenizedtextview.h:155-157]()
- `OnAnalysisFunctionAdded` / `OnAnalysisFunctionRemoved` / `OnAnalysisFunctionUpdated` [ui/tokenizedtextview.h:158-160]()
- `OnDataVariableAdded` / `OnDataVariableRemoved` / `OnDataVariableUpdated` [ui/tokenizedtextview.h:161-163]()

**Sources:** [ui/viewframe.h:119-263]()

## LinearView

`LinearView` displays disassembly as a continuous scrollable list, similar to a text editor. It supports all IL levels (assembly, LLIL, MLIL, HLIL) and provides extensive keyboard-driven navigation.

Title: LinearView Internal Architecture
```mermaid
graph TB
    LinearView["LinearView"]
    
    subgraph "Rendering System"
        RenderContext["RenderContext m_render"]
        StickyHeader["StickyHeader<br/>Function Header"]
    end
    
    subgraph "Navigation State"
        Cursor["LinearViewCursorPosition<br/>m_cursorPos"]
        Selection["m_selectionStartPos"]
        Highlight["HighlightTokenState<br/>m_highlight"]
        LinearViewCursor["LinearViewCursor<br/>Core Position Tracking"]
    end
    
    subgraph "Line Cache"
        Lines["vector&lt;LinearViewLine&gt;<br/>m_lines"]
        CachedRegions["vector&lt;BNAddressRange&gt;<br/>m_cachedRegions"]
    end
    
    subgraph "IL Support"
        ILViewType["FunctionViewType<br/>m_ilViewType"]
        ILChooser["ILChooserWidget"]
        DisassemblySettings["DisassemblySettingsRef<br/>m_options"]
    end
    
    LinearView --> RenderContext
    LinearView --> Cursor
    LinearView --> Lines
    LinearView --> ILViewType
    
    Cursor --> LinearViewCursor
    LinearView --> StickyHeader
```

**Sources:** [ui/linearview.h:159-246]()

### LinearView Key Features

**Cursor and Selection:**
The `LinearViewCursorPosition` structure tracks the cursor state:
- `function` - Current function reference [ui/linearview.h:47]()
- `block` - Current basic block reference [ui/linearview.h:48]()
- `address` - Current address [ui/linearview.h:49]()
- `instrIndex` - Instruction index within function [ui/linearview.h:50]()
- `cursor` - Reference to core `LinearViewCursor` object [ui/linearview.h:51]()
- `lineIndex` - Line within the view [ui/linearview.h:52]()
- `tokenIndex` - Token within the line [ui/linearview.h:53]()

**Sources:** [ui/linearview.h:45-72]()

**Line Caching:**
LinearView maintains a cache of rendered lines for efficient scrolling:
- `m_lines` - Vector of `LinearViewLine` objects containing rendered text and metadata [ui/linearview.h:244]()
- `m_cacheBounds` - Current bounds of the cached region [ui/linearview.h:239]()
- `m_cachedRegions` - Set of address ranges currently in cache [ui/linearview.h:240]()

**Sources:** [ui/linearview.h:239-246]()

**Sticky Header:**
The `StickyHeader` widget displays the current function header at the top when scrolling:
- Appears when scrolling past function header [ui/linearview.h:229]()
- Shows function signature and attributes [ui/linearview.h:133]()
- Updates with IL view type changes [ui/linearview.h:146]()

**Sources:** [ui/linearview.h:125-152]()

### LinearView History

`LinearViewHistoryEntry` captures complete view state for navigation history:

| Field | Description |
|-------|-------------|
| `m_topPath` / `m_topLineIndex` | Top visible line position [ui/linearview.h:80-81]() |
| `m_cursorPath` / `m_cursorLineIndex` | Cursor position [ui/linearview.h:83-84]() |
| `m_platform` / `m_func` | Function context [ui/linearview.h:86-87]() |
| `m_highlight` | Token highlight state [ui/linearview.h:89]() |

**Sources:** [ui/linearview.h:78-117]()

## FlowGraphWidget and DisassemblyView

`FlowGraphWidget` displays functions as control flow graphs with nodes and edges. `DisassemblyView` wraps `FlowGraphWidget` with a function header.

Title: FlowGraph Rendering Pipeline
```mermaid
graph TB
    subgraph "DisassemblyContainer"
        DisassemblyView["DisassemblyView<br/>Extends FlowGraphWidget"]
        FunctionHeader["DisassemblyFunctionHeader"]
    end
    
    subgraph "FlowGraphWidget Core"
        Graph["FlowGraphRef m_graph"]
        LayoutRequest["FlowGraphLayoutRequestRef<br/>m_graphLayoutRequest"]
        RenderContext["RenderContext m_render"]
    end
    
    subgraph "Interaction"
        SelectedNode["FlowGraphNodeRef<br/>m_selectedNode"]
        CursorPos["CursorPosition<br/>Line/Token in Node"]
    end
    
    DisassemblyView --> Graph
    FlowGraphWidget --> Graph
    Graph --> LayoutRequest
    FlowGraphWidget --> RenderContext
    FlowGraphWidget --> SelectedNode
```

**Sources:** [ui/flowgraphwidget.h:71-144](), [ui/disassemblyview.h:49-50](), [ui/disassemblyview.h:226-232]()

### FlowGraph Interaction

**Cursor Position:**
```cpp
struct CursorPosition {
    size_t lineInNode;        // Line within selected node
    uint64_t address;         // Address of current instruction
    size_t instrIndex;        // Instruction index in function
    size_t lineIndexForAddress; // Line for this address
    size_t tokenIndex;        // Token in line
    size_t characterIndex;    // Character in token
};
```
**Sources:** [ui/flowgraphwidget.h:79-94]()

### DisassemblyView Features

`DisassemblyView` adds:
- **Function Header:** `DisassemblyFunctionHeader` widget showing function signature [ui/disassemblyview.h:184-220]()
- **IL Selection:** `ILChooserWidget` in the status bar to switch IL levels [ui/disassemblyview.h:135]()
- **Options Menu:** Display options (addresses, call hints, etc.) [ui/disassemblyview.h:144-147]()

The `DisassemblyContainer` manages layout of header and view [ui/disassemblyview.h:226-244]().

**Sources:** [ui/disassemblyview.h:49-157](), [ui/disassemblyview.h:226-256]()

## HexEditor

`HexEditor` provides a traditional hexadecimal view of binary data with ASCII representation.

Title: HexEditor Data and Layout Model
```mermaid
graph TB
    HexEditor["HexEditor"]
    
    subgraph "Display State"
        Lines["vector&lt;HexEditorLine&gt;<br/>m_lines"]
        TopAddr["uint64_t m_topAddr"]
        CursorAddr["uint64_t m_cursorAddr"]
    end
    
    subgraph "Layout"
        Cols["int m_cols"]
        Ranges["vector&lt;BNAddressRange&gt;<br/>m_ranges"]
    end
    
    subgraph "Highlighting"
        HighlightState["HexEditorHighlightState"]
    end
    
    HexEditor --> Lines
    HexEditor --> CursorAddr
    HexEditor --> Cols
    HexEditor --> HighlightState
    Ranges --> Lines
```

**Sources:** [ui/hexeditor.h:110-231]()

### HexEditor Layout

The hex editor uses a line-based layout:

**HexEditorLine Structure:**
```cpp
struct HexEditorLine {
    bool separator;    // True for non-contiguous gaps [ui/hexeditor.h:112]()
    uint64_t addr;     // Start address [ui/hexeditor.h:113]()
    size_t len;        // Bytes in line [ui/hexeditor.h:114]()
};
```

**Address Calculation:**
- `getContiguousOffsetForAddress()` - Converts address to linear offset (skipping gaps) [ui/hexeditor.h:125]()
- `getAddressForContiguousOffset()` - Reverse conversion for scrollbar [ui/hexeditor.h:126]()
- `m_ranges` - Vector of contiguous address ranges in binary [ui/hexeditor.h:203]()

**Sources:** [ui/hexeditor.h:110-127]()

## TokenizedTextView

`TokenizedTextView` is a simpler view for displaying tokenized text without the complexity of LinearView's cursor-based navigation.

### TokenizedTextView Usage

Unlike LinearView, TokenizedTextView:
- Uses simple line-based scrolling [ui/tokenizedtextview.h:77]()
- Primarily used for displaying read-only content or simple reports [ui/tokenizedtextview.h:135-137]()
- Repositions based on line indices [ui/tokenizedtextview.h:62]()

**Common Use Cases:**
- Type information display
- String reference lists
- Tag content display

**Sources:** [ui/tokenizedtextview.h:45-193]()

## Common View Features

### Rendering System

All views use `RenderContext` for consistent text rendering:
- `m_render.getFont()` - Font metrics [ui/hexeditor.h:69]()
- Theme color and highlight support [ui/linearview.h:234]()

**Sources:** [ui/linearview.h:205](), [ui/flowgraphwidget.h:114](), [ui/hexeditor.h:229](), [ui/tokenizedtextview.h:55]()

### Selection Model

All views track selection as address ranges:
- `getSelectionOffsets()` - Returns `BNAddressRange` with start/end [ui/viewframe.h:170]()
- `setSelectionOffsets()` - Programmatically set selection [ui/viewframe.h:172]()
- `getSelectionForXref()` - Returns `SelectionInfoForXref` with rich context [ui/viewframe.h:171]()

The `SelectionInfoForXref` structure includes:
- `addrValid` - Selection is an address range [ui/viewframe.h:35]()
- `typeValid` - Selection is a type [ui/viewframe.h:35]()
- `localVarValid` - Selection is a local variable [ui/viewframe.h:35]()

**Sources:** [ui/viewframe.h:30-72]()

---

# Page: Sidebar Widgets

# Sidebar Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/more.png](docs/img/more.png)
- [downloadprovider.cpp](downloadprovider.cpp)
- [log.cpp](log.cpp)
- [python/bncompleter.py](python/bncompleter.py)
- [python/downloadprovider.py](python/downloadprovider.py)
- [python/websocketprovider.py](python/websocketprovider.py)
- [scriptingprovider.cpp](scriptingprovider.cpp)
- [ui/addressindicator.h](ui/addressindicator.h)
- [ui/featuremap.h](ui/featuremap.h)
- [ui/filter.h](ui/filter.h)
- [ui/globalarea.h](ui/globalarea.h)
- [ui/logview.h](ui/logview.h)
- [ui/memorymap.h](ui/memorymap.h)
- [ui/minigraph.h](ui/minigraph.h)
- [ui/qfileaccessor.h](ui/qfileaccessor.h)
- [ui/render.h](ui/render.h)
- [ui/scriptingconsole.h](ui/scriptingconsole.h)
- [ui/searchresult.h](ui/searchresult.h)
- [ui/sidebar.h](ui/sidebar.h)
- [ui/sidebarcontainer.h](ui/sidebarcontainer.h)
- [ui/sidebaricons.h](ui/sidebaricons.h)
- [ui/sidebarwidget.h](ui/sidebarwidget.h)
- [ui/stackview.h](ui/stackview.h)
- [ui/stringsview.h](ui/stringsview.h)
- [ui/symbollist.h](ui/symbollist.h)
- [ui/symbolsview.h](ui/symbolsview.h)
- [ui/tabwidget.h](ui/tabwidget.h)
- [ui/taglist.h](ui/taglist.h)
- [ui/tagtypelist.h](ui/tagtypelist.h)
- [ui/theme.h](ui/theme.h)
- [ui/typebrowser.h](ui/typebrowser.h)
- [ui/typeeditor.h](ui/typeeditor.h)
- [ui/variablelist.h](ui/variablelist.h)
- [ui/workflowmonitor.h](ui/workflowmonitor.h)
- [ui/xreflist.h](ui/xreflist.h)
- [ui/xrefstate.h](ui/xrefstate.h)
- [websocketprovider.cpp](websocketprovider.cpp)

</details>



Sidebar widgets are supplementary UI components that display contextual information alongside the main binary analysis views in Binary Ninja. They provide quick access to cross-references, symbols, strings, logs, type information, and other data that augments the primary disassembly or decompilation view.

For information about main view components (Linear View, Graph View, Hex Editor), see [View Components](5.2). For information about the underlying view management, see [View Framework](5.1).

## Architecture Overview

Sidebar widgets follow a factory pattern where each widget type implements a `SidebarWidgetType` that creates instances of `SidebarWidget` on demand. The system supports multiple widget locations, context sensitivity modes, and automatic lifecycle management.

### Class Hierarchy

```mermaid
graph TB
    SidebarWidget["SidebarWidget<br/>(Base Class)"]
    SidebarWidgetType["SidebarWidgetType<br/>(Factory Base)"]
    
    subgraph "Built-in Widget Implementations"
        CrossReferenceWidget["CrossReferenceWidget"]
        LogView["LogView"]
        StringsViewSidebarWidget["StringsViewSidebarWidget"]
        SymbolsView["SymbolsView"]
        TagListWidget["TagListWidget"]
        TypeBrowserSidebarWidget["TypeBrowserSidebarWidget"]
        ScriptingConsole["ScriptingConsole"]
        MemoryMapSidebarWidget["MemoryMapSidebarWidget"]
        MiniGraph["MiniGraph"]
        SearchResultWidget["SearchResultWidget"]
    end
    
    subgraph "Built-in Widget Type Factories"
        CrossReferenceSidebarWidgetType["CrossReferenceSidebarWidgetType"]
        LogViewSidebarWidgetType["LogViewSidebarWidgetType"]
        StringsViewSidebarWidgetType["StringsViewSidebarWidgetType"]
        SymbolsViewSidebarWidgetType["SymbolsViewSidebarWidgetType"]
        TagListSidebarWidgetType["TagListSidebarWidgetType"]
        TypeBrowserSidebarWidgetType["TypeBrowserSidebarWidgetType"]
        ScriptingConsoleSidebarWidgetType["ScriptingConsoleSidebarWidgetType"]
        MemoryMapSidebarWidgetType["MemoryMapSidebarWidgetType"]
        MiniGraphSidebarWidgetType["MiniGraphSidebarWidgetType"]
    end
    
    SidebarWidget --> CrossReferenceWidget
    SidebarWidget --> LogView
    SidebarWidget --> StringsViewSidebarWidget
    SidebarWidget --> SymbolsView
    SidebarWidget --> TagListWidget
    SidebarWidget --> TypeBrowserSidebarWidget
    SidebarWidget --> ScriptingConsole
    SidebarWidget --> MemoryMapSidebarWidget
    SidebarWidget --> MiniGraph
    SidebarWidget --> SearchResultWidget
    
    SidebarWidgetType --> CrossReferenceSidebarWidgetType
    SidebarWidgetType --> LogViewSidebarWidgetType
    SidebarWidgetType --> StringsViewSidebarWidgetType
    SidebarWidgetType --> SymbolsViewSidebarWidgetType
    SidebarWidgetType --> TagListSidebarWidgetType
    SidebarWidgetType --> TypeBrowserSidebarWidgetType
    SidebarWidgetType --> ScriptingConsoleSidebarWidgetType
    SidebarWidgetType --> MemoryMapSidebarWidgetType
    SidebarWidgetType --> MiniGraphSidebarWidgetType
    
    CrossReferenceSidebarWidgetType -.creates.-> CrossReferenceWidget
    LogViewSidebarWidgetType -.creates.-> LogView
    StringsViewSidebarWidgetType -.creates.-> StringsViewSidebarWidget
    SymbolsViewSidebarWidgetType -.creates.-> SymbolsView
    TagListSidebarWidgetType -.creates.-> TagListWidget
    TypeBrowserSidebarWidgetType -.creates.-> TypeBrowserSidebarWidget
    ScriptingConsoleSidebarWidgetType -.creates.-> ScriptingConsole
    MemoryMapSidebarWidgetType -.creates.-> MemoryMapSidebarWidget
    MiniGraphSidebarWidgetType -.creates.-> MiniGraph
```

**Sources:** [ui/xreflist.h:656-780](), [ui/logview.h:229-354](), [ui/stringsview.h:286-321](), [ui/symbolsview.h:22-82](), [ui/taglist.h:206-286](), [ui/typebrowser.h:631-655](), [ui/scriptingconsole.h:150-243](), [ui/memorymap.h:368-394](), [ui/minigraph.h:26-74](), [ui/searchresult.h:242-282]()

### Widget Location and Context Sensitivity

Sidebar widgets can be placed in different locations and respond to different levels of context. The `SidebarWidgetLocation` enum determines where the widget resides within the `Sidebar` layout [ui/sidebar.h:1-100]().

| Location Enum | Description |
|--------------|-------------|
| `SidebarWidgetLocation::LeftContent` | Left sidebar, content area (e.g., Tags, Memory Map) |
| `SidebarWidgetLocation::LeftReference` | Left sidebar, reference area (e.g., Mini-Graph) |
| `SidebarWidgetLocation::LeftBottom` | Left sidebar, bottom area (e.g., Scripting Console) |
| `SidebarWidgetLocation::RightBottom` | Right sidebar, bottom area (e.g., Cross-References, Logs, Strings) |

**Sources:** [ui/xreflist.h:759-780](), [ui/logview.h:348-354](), [ui/stringsview.h:312-321](), [ui/scriptingconsole.h:233-243]()

## Base Classes

### SidebarWidget

The `SidebarWidget` base class provides common functionality for all sidebar widgets. It inherits from `UIContextNotification` to stay synchronized with the user's navigation state [ui/sidebarwidget.h:1-50]().

Key virtual methods that subclasses can override:
- `focus()`: Called when the widget receives focus.
- `notifyViewChanged(ViewFrame* frame)`: Called when the active view changes [ui/logview.h:262-262]().
- `notifyFontChanged()`: Called when font settings change [ui/taglist.h:228-228]().
- `notifyRefresh()`: Called when the widget should refresh its data.
- `headerWidget()`: Returns an optional widget to display in the sidebar header [ui/logview.h:275-275]().
- `setPrimaryOrientation(Qt::Orientation)`: Called when the sidebar orientation changes.

**Sources:** [ui/xreflist.h:656-753](), [ui/logview.h:229-308](), [ui/scriptingconsole.h:150-228]()

### SidebarWidgetType

The `SidebarWidgetType` factory class defines how sidebar widgets are created and positioned.

Key virtual methods:
- `createWidget(ViewFrame*, BinaryViewRef)`: Creates a new widget instance.
- `defaultLocation()`: Returns the preferred sidebar location.
- `contextSensitivity()`: Returns the context sensitivity mode (Global vs Per-View).
- `canUseAsPane()`: Whether the widget can be used as a standalone pane [ui/xreflist.h:774-774]().

**Sources:** [ui/xreflist.h:759-780](), [ui/logview.h:348-354](), [ui/stringsview.h:312-321]()

## Built-in Sidebar Widgets

### Cross-Reference Widget

The cross-reference widget displays references to/from addresses, functions, types, and variables. It uses `XrefItem` to represent individual references [ui/xreflist.h:43-128]().

```mermaid
graph TB
    XrefItem["XrefItem<br/>addr, func, arch, type"]
    XrefHeader["XrefHeader<br/>(Base Header)"]
    XrefFunctionHeader["XrefFunctionHeader"]
    XrefTypeHeader["XrefTypeHeader"]
    
    XrefHeader --|> XrefItem
    XrefFunctionHeader --|> XrefHeader
    XrefTypeHeader --|> XrefHeader
    
    subgraph "Xref Types"
        DataXrefType["DataXrefType"]
        CodeXrefType["CodeXrefType"]
        VariableXrefType["VariableXrefType"]
        TypeXrefType["TypeXrefType"]
    end
```

Key features:
- **XrefItem**: Encapsulates a single reference source, including `instrId` and `ilType` [ui/xreflist.h:75-76]().
- **Direction**: Supports `Forward` and `Backward` references [ui/xreflist.h:46-50]().
- **Caching**: Uses `m_cachedTokens` to store instruction text for display without re-analyzing [ui/xreflist.h:80-81]().

**Sources:** [ui/xreflist.h:43-228]()

### Symbol List Widget

Displays all symbols (functions and data variables) in the binary. The `SymbolListModel` manages the data, utilizing `NamedObject` for efficient storage and sorting [ui/symbollist.h:61-185]().

The model implements `BinaryNinja::BinaryDataNotification` to react to analysis changes:
- `OnAnalysisFunctionAdded()` / `OnAnalysisFunctionRemoved()` [ui/symbollist.h:270-271]().
- `OnSymbolAdded()` / `OnSymbolUpdated()` / `OnSymbolRemoved()` [ui/symbollist.h:272-274]().

**Sources:** [ui/symbollist.h:1-401](), [ui/symbolsview.h:1-83]()

### Strings View Widget

Lists all strings detected in the binary. It handles both `BNStringReference` (static strings) and `BinaryNinja::DerivedString` (constructed at runtime) [ui/stringsview.h:21-49]().

Key Columns:
- `COL_ADDRESS`, `COL_TYPE`, `COL_LENGTH`, `COL_REFERENCES`, `COL_VALUE` [ui/stringsview.h:91-97]().

**Sources:** [ui/stringsview.h:1-322]()

### Log View Widget

Displays log messages. `LogListModel` inherits from `BinaryNinja::LogListener` to receive global log events [ui/logview.h:100-100]().

- **Filtering**: `LogListFilterProxyModel` allows filtering by `LoggingScope` (Global vs Tab-specific) [ui/logview.h:65-94]().
- **Delegate**: `LogItemDelegate` handles custom rendering and makes addresses in logs navigable [ui/logview.h:172-205]().

**Sources:** [ui/logview.h:1-354](), [log.cpp:30-80]()

### Tag List Widget

Displays user-created tags. `TagListModel` organizes tags by `TagTypeRef` [ui/taglist.h:27-92]().

- **TagReference**: Represents a tag's location in the binary, including architecture and address [ui/taglist.h:31-31]().
- **Tabs**: `TagListWidget` provides a `QTabWidget` to switch between notifications and tag types [ui/taglist.h:209-243]().

**Sources:** [ui/taglist.h:1-286](), [ui/tagtypelist.h:1-186]()

### Type Browser Widget

Browses types from multiple sources. It uses a tree-based structure where `TypeBrowserTreeNode` is the abstract base for all nodes [ui/typebrowser.h:24-70]().

Node Types:
- `RootTreeNode`: The top-level node [ui/typebrowser.h:89-104]().
- `TypeContainerTreeNode`: Represents a source like a Type Archive or Library [ui/typebrowser.h:158-180]().
- `TypeTreeNode`: Represents an actual type definition [ui/typebrowser.h:107-155]().

**Sources:** [ui/typebrowser.h:1-655]()

### Memory Map Widget

Displays segments and sections. It uses `SegmentModel` and `SectionModel` to present the memory layout of the `BinaryView` [ui/memorymap.h:140-165, 220-245]().

- **Dialogs**: Provides `MemoryRegionDialog`, `SegmentDialog`, and `SectionDialog` for modifying the memory map [ui/memorymap.h:42-124]().
- **Columns**: Segments show `START`, `END`, `FLAGS`, and `REGION` [ui/memorymap.h:127-137]().

**Sources:** [ui/memorymap.h:1-394]()

### Scripting Console Widget

Interactive REPL for executing scripts. `ScriptingConsole` implements `BinaryNinja::ScriptingOutputListener` [ui/scriptingconsole.h:212-212]().

- **Completion**: `ScriptingCompletionPopup` and `ScriptingCompletionModel` provide auto-completion suggestions [ui/scriptingconsole.h:40-82]().
- **Argument Assist**: `ScriptingArgumentAssistPopup` displays function signatures while typing [ui/scriptingconsole.h:89-109]().

**Sources:** [ui/scriptingconsole.h:1-243](), [scriptingprovider.cpp:1-450]()

### Mini-Graph Widget

Displays a miniature version of the current flow graph. `MiniGraph` renders a scaled version of the `FlowGraph` and provides a viewport rectangle for navigation [ui/minigraph.h:26-74]().

**Sources:** [ui/minigraph.h:1-74]()

## Theme and Rendering

Sidebar widgets use the global theme system to ensure visual consistency.

- `getThemeColor(BNThemeColor color)`: Retrieves colors defined in the current theme [ui/theme.h:72-72]().
- `getTokenColor()`: Used by delegates to colorize assembly or IL tokens in widgets [ui/theme.h:73-73]().
- `pixmapForBWMaskIcon()`: Helper for rendering sidebar icons that adapt to theme colors [ui/theme.h:50-51]().

**Sources:** [ui/theme.h:1-86](), [ui/render.h:1-100]()

## Filter Integration

Widgets like the Symbol List and Strings View implement the `FilterTarget` interface to integrate with the standard Binary Ninja filter bar [ui/filter.h:22-42]().

```mermaid
graph LR
    FilterTarget["FilterTarget<br/>(Interface)"]
    FilteredView["FilteredView<br/>(UI Component)"]
    
    subgraph "Implementations"
        LogView["LogView"]
        StringsView["StringsView"]
        TagList["TagList"]
        SymbolList["SymbolList"]
    end
    
    FilterTarget -.implemented by.-> LogView
    FilterTarget -.implemented by.-> StringsView
    FilterTarget -.implemented by.-> TagList
    FilterTarget -.implemented by.-> SymbolList
    
    FilteredView --> FilterTarget
```

- `setFilter(const std::string& filter, FilterOptions options)`: Primary entry point for updating widget content based on user input [ui/filter.h:29-29]().
- `scrollToFirstItem()`: Standardizes behavior when a filter is applied [ui/filter.h:30-30]().

**Sources:** [ui/filter.h:1-84](), [ui/logview.h:229-229](), [ui/stringsview.h:172-172](), [ui/taglist.h:122-122]()

---

# Page: Action and Menu System

# Action and Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/triage/files.h](examples/triage/files.h)
- [ui/action.h](ui/action.h)
- [ui/assembledialog.h](ui/assembledialog.h)
- [ui/commandpalette.h](ui/commandpalette.h)
- [ui/commands.h](ui/commands.h)
- [ui/commentdialog.h](ui/commentdialog.h)
- [ui/compiledialog.h](ui/compiledialog.h)
- [ui/compileoptions.h](ui/compileoptions.h)
- [ui/dialogtextedit.h](ui/dialogtextedit.h)
- [ui/disassemblyview.h](ui/disassemblyview.h)
- [ui/flowgraphwidget.h](ui/flowgraphwidget.h)
- [ui/linearview.h](ui/linearview.h)
- [ui/menus.h](ui/menus.h)
- [ui/progressindicator.h](ui/progressindicator.h)
- [ui/reportcollectionwidget.h](ui/reportcollectionwidget.h)
- [ui/reportwidget.h](ui/reportwidget.h)
- [ui/tokenizedtextview.h](ui/tokenizedtextview.h)
- [ui/uicomment.h](ui/uicomment.h)
- [ui/uitypes.h](ui/uitypes.h)
- [ui/util.h](ui/util.h)
- [ui/viewframe.h](ui/viewframe.h)

</details>



## Purpose and Scope

This document describes Binary Ninja's action and menu system, which provides a centralized mechanism for registering user-triggered commands, binding them to keyboard shortcuts, organizing them into menus, and executing them with appropriate context. The system enables views and plugins to define actions that are automatically integrated into the UI's menu bar, context menus, and keyboard shortcut system.

The system is primarily built around `UIAction`, `UIActionHandler`, and the `UIActionContext`, which bridges the gap between the UI state and analysis logic.

## System Architecture

The action and menu system consists of several interconnected components that manage action registration, context evaluation, menu construction, and execution.

```mermaid
graph TB
    subgraph "Action Registration Layer"
        UIAction["UIAction<br/>activate: function<br/>isValid: function"]
        ActionRegistry["Global Action Registry<br/>(static storage)"]
        KeyBindings["Key Binding Storage<br/>default + user bindings"]
    end
    
    subgraph "Action Handler Layer"
        GlobalHandler["UIActionHandler::globalActions()"]
        WidgetHandler["Per-Widget UIActionHandler<br/>inherits from parent"]
        ActionContext["UIActionContext<br/>view, binaryView, address,<br/>function, token, etc."]
    end
    
    subgraph "Menu Organization Layer"
        MainMenus["Menu::mainMenu()<br/>File, Edit, View, etc."]
        ContextMenus["View::m_contextMenu"]
        MenuStructure["Menu internal structure<br/>actions, groups, order"]
    end
    
    subgraph "Menu Runtime Layer"
        MainMenuInstance["MainMenuInstance<br/>QMenuBar integration"]
        MenuInstance["MenuInstance<br/>QMenu integration"]
        QAction["Qt QAction objects<br/>with shortcuts"]
    end
    
    subgraph "View Integration"
        View["View base class<br/>m_actionHandler"]
        LinearView["LinearView::bindActions()"]
        FlowGraphWidget["FlowGraphWidget::bindActions()"]
        TokenizedTextView["TokenizedTextView::bindActions()"]
    end
    
    UIAction -->|"registerAction(name)"| ActionRegistry
    UIAction --> KeyBindings
    
    ActionRegistry -->|"lookup"| GlobalHandler
    ActionRegistry -->|"lookup"| WidgetHandler
    
    WidgetHandler -->|"bindAction(name, UIAction)"| WidgetHandler
    WidgetHandler -->|"actionContext()"| ActionContext
    
    MenuStructure -->|"addAction(name, group)"| MainMenus
    MenuStructure -->|"addAction(name, group)"| ContextMenus
    
    MainMenus -->|"create(handler)"| MainMenuInstance
    ContextMenus -->|"create(handler, context)"| MenuInstance
    
    MenuInstance -->|"creates"| QAction
    MainMenuInstance -->|"creates"| QAction
    
    QAction -->|"triggered"| WidgetHandler
    WidgetHandler -->|"executeAction()"| UIAction
    
    View --> WidgetHandler
    LinearView -->|"inherits"| View
    FlowGraphWidget -->|"inherits"| View
    TokenizedTextView -->|"inherits"| View
    
    LinearView -->|"calls"| WidgetHandler
    FlowGraphWidget -->|"calls"| WidgetHandler
    TokenizedTextView -->|"calls"| WidgetHandler
```

**Sources:** [ui/action.h:1-306](), [ui/viewframe.h:119-143]()

## Core Components

### UIAction

The `UIAction` struct is the fundamental unit of user-triggered functionality. It contains function pointers that define the action's behavior and availability.

| Member | Type | Purpose |
|--------|------|---------|
| `activate` | `std::function<void(const UIActionContext&)>` | Executes the action with given context |
| `isValid` | `std::function<bool(const UIActionContext&)>` | Determines if action is available in current context |

Actions must be registered globally before they can be bound to handlers or added to menus:

```cpp
// Registration creates a named action slot with default keybindings
UIAction::registerAction("Copy", QKeySequence::Copy);
UIAction::registerAction("Go to Address", {"G", "Ctrl+G"});
```

**Sources:** [ui/action.h:82-127]()

### UIActionContext

The `UIActionContext` struct provides comprehensive context information to actions when they execute or validate. It captures the state of the analysis (BinaryView, Function, IL) and the UI (View, Token, Cursor).

```mermaid
graph LR
    subgraph "UIActionContext Structure"
        Context["UIActionContext"]
        
        BasicInfo["context: UIContext*<br/>view: View*<br/>widget: QWidget*"]
        
        BinaryInfo["binaryView: BinaryViewRef<br/>address: uint64_t<br/>length: uint64_t"]
        
        FunctionInfo["function: FunctionRef<br/>lowLevelILFunction<br/>mediumLevelILFunction<br/>highLevelILFunction<br/>instrIndex: size_t"]
        
        TokenInfo["token: HighlightTokenState<br/>valid, type, addr,<br/>localVar, tokenIndex"]
        
        CursorInfo["cursorPosition:<br/>LinearViewCursorPosition*"]
    end
    
    Context --> BasicInfo
    Context --> BinaryInfo
    Context --> FunctionInfo
    Context --> TokenInfo
    Context --> CursorInfo
```

**Sources:** [ui/action.h:58-77](), [ui/action.h:33-52]()

### UIActionHandler

The `UIActionHandler` class manages action bindings for a specific widget and provides hierarchical action resolution. Each widget in the UI can have its own handler that inherits bindings from its parent.

| Function | Purpose |
|----------|---------|
| `bindAction` | Associates a registered action name with a `UIAction` implementation |
| `executeAction` | Triggers the execution of a named action |
| `isValid` | Checks if an action can be executed in the current context |
| `globalActions` | Static access to the top-level handler for global commands |

**Sources:** [ui/action.h:195-305]()

## Command Palette System

The Command Palette (`CommandPalette`) provides a searchable interface for all registered `UIAction` items, symbols, and functions. It uses a worker-thread pattern to maintain UI responsiveness while searching large datasets.

```mermaid
graph TB
    subgraph "Command Palette Architecture"
        Palette["CommandPalette (QFrame)"]
        Model["CommandListModel (QAbstractItemModel)"]
        WorkerGen["CommandListGenerateWorker (QThread)"]
        WorkerScore["CommandListScoreWorker (QThread)"]
    end

    subgraph "Data Entities"
        ListItem["CommandListItem<br/>type: Help, UIAction, Symbol, Function..."]
        SearchInfo["CommandListItemSearchInfo"]
    end

    Palette --> Model
    Model --> WorkerGen
    Model --> WorkerScore
    WorkerGen -->|"Fetches"| ListItem
    WorkerScore -->|"Scores"| ListItem
```

**Sources:** [ui/commandpalette.h:23-56](), [ui/commandpalette.h:78-152](), [ui/commandpalette.h:175-249]()

## Menu and Context Management

### ContextMenuManager

The `ContextMenuManager` is responsible for creating and showing context menus (`QMenu`) based on a `Menu` structure and a `UIActionHandler`.

| Function | Purpose |
|----------|---------|
| `show(View* view)` | Displays the context menu for the given view |
| `show(QPoint pos, View* view)` | Displays the menu at a specific screen position |
| `isActive()` | Returns true if a menu is currently open |

**Sources:** [ui/menus.h:24-47]()

### MenuHelper

`MenuHelper` is a specialized widget (inheriting from `QLabel`) used to trigger menus from UI elements like buttons or status bar icons. It is used in `LinearViewOptionsWidget` and `DisassemblyViewOptionsWidget`.

**Sources:** [ui/menus.h:53-98](), [ui/linearview.h:163-173](), [ui/disassemblyview.h:101-112]()

## Common View Commands

The `commands.h` interface defines high-level UI commands that bridge views and analysis operations. These functions often involve user interaction via dialogs.

| Function | File | Purpose |
|----------|------|---------|
| `inputNameForAddress` | `commands.h` | Opens a dialog to rename a symbol at an address |
| `inputNewType` | `commands.h` | Prompts for a type string to apply to the current selection |
| `askForNewType` | `commands.h` | Opens the type selection/creation dialog |
| `inputPossibleValueSet` | `commands.h` | UI for manually setting dataflow values on variables |
| `overwriteCode` | `commands.h` | Replaces binary data at an address with a buffer |

**Sources:** [ui/commands.h:14-35](), [ui/commands.h:64-68]()

## Implementation in Views

Views must register their actions globally and then bind them to their local `UIActionHandler`.

### LinearView Integration
`LinearView` manages a complex action system including navigation by address and token selection.
- **Registration:** `LinearView::registerActions()`
- **Context:** Overrides `actionContext()` to include `LinearViewCursorPosition`.
- **Status Bar:** Uses `LinearViewStatusBarWidget` to host the `ILChooserWidget` and `LinearViewOptionsWidget`.

**Sources:** [ui/linearview.h:159-198](), [ui/linearview.h:215-226]()

### FlowGraphWidget Integration
`FlowGraphWidget` handles actions related to graph navigation and IL representation.
- **Registration:** `FlowGraphWidget::registerActions()` (typically in derived `DisassemblyView`).
- **Dynamic Actions:** Implements `bindDynamicActions()` to handle field resolution and context-sensitive IL transformations.
- **Layout:** Uses `GraphLayoutCompleteEvent` to update UI state after asynchronous graph rendering.

**Sources:** [ui/flowgraphwidget.h:71-157](), [ui/flowgraphwidget.h:197-202]()

### TokenizedTextView Integration
`TokenizedTextView` provides a generic interface for linear token-based displays.
- **Registration:** `TokenizedTextView::registerActions()`
- **Implementation:** Handles standard analysis actions like `makeInt8`, `makePtr`, and `createFunc`.

**Sources:** [ui/tokenizedtextview.h:45-128](), [ui/tokenizedtextview.h:181]()

## Key Binding Management

The `UIAction` class handles both default and user-defined keyboard shortcuts.
- **Default Bindings:** Passed during `registerAction`.
- **User Bindings:** Loaded via `readKeyBindingsFile()` and saved via `writeKeyBindingsFile()`.
- **Resolution:** Shortcuts are bound to widgets via `QShortcut` when `UIActionHandler::setupActionHandler(widget)` is called.

**Sources:** [ui/action.h:98-101](), [ui/action.h:123-127]()

---

# Page: User Interaction and Forms

# User Interaction and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-docs/source/_static/css/other.css](api-docs/source/_static/css/other.css)
- [api-docs/source/conf.py](api-docs/source/conf.py)
- [downloadprovider.cpp](downloadprovider.cpp)
- [flowgraph.cpp](flowgraph.cpp)
- [flowgraphnode.cpp](flowgraphnode.cpp)
- [interaction.cpp](interaction.cpp)
- [log.cpp](log.cpp)
- [python/bncompleter.py](python/bncompleter.py)
- [python/downloadprovider.py](python/downloadprovider.py)
- [python/flowgraph.py](python/flowgraph.py)
- [python/interaction.py](python/interaction.py)
- [python/plugin.py](python/plugin.py)
- [python/transform.py](python/transform.py)
- [python/update.py](python/update.py)
- [python/websocketprovider.py](python/websocketprovider.py)
- [scriptingprovider.cpp](scriptingprovider.cpp)
- [ui/addressdialog.h](ui/addressdialog.h)
- [ui/addressindicator.h](ui/addressindicator.h)
- [ui/completioncombobox.h](ui/completioncombobox.h)
- [ui/createstructdialog.h](ui/createstructdialog.h)
- [ui/createtypedialog.h](ui/createtypedialog.h)
- [ui/expandablegroup.h](ui/expandablegroup.h)
- [ui/featuremap.h](ui/featuremap.h)
- [ui/getsymbolslistthread.h](ui/getsymbolslistthread.h)
- [ui/logview.h](ui/logview.h)
- [ui/minigraph.h](ui/minigraph.h)
- [ui/scriptingconsole.h](ui/scriptingconsole.h)
- [ui/typecompletioncombobox.h](ui/typecompletioncombobox.h)
- [ui/typedialog.h](ui/typedialog.h)
- [ui/xreflist.h](ui/xreflist.h)
- [ui/xrefstate.h](ui/xrefstate.h)
- [websocketprovider.cpp](websocketprovider.cpp)

</details>



This page documents Binary Ninja's user interaction and form system, which provides a unified API for collecting user input and displaying information across UI and headless environments. The `InteractionHandler` class and associated form field types enable plugins and scripts to request input from users, display reports, show message boxes, and present progress dialogs in a platform-agnostic manner.

For information about menu actions and keyboard shortcuts, see [Action and Menu System](#5.4). For information about custom view creation, see [View Components](#5.2).

## System Architecture

The interaction system is built around the `InteractionHandler` class, which provides a callback-based interface that adapts to different execution environments (UI vs. command-line). When running in the UI, the default handler displays Qt-based dialogs. In headless mode, a console-based handler provides text-only interaction.

**Interaction Handler Architecture**

```mermaid
graph TB
    subgraph "Plugin/Script Layer"
        Plugin["Plugin Code"]
        Script["Python Script"]
    end
    
    subgraph "API Layer"
        ShowReport["show_*_report()"]
        GetInput["get_*_input()"]
        GetForm["get_form_input()"]
        ShowMsg["show_message_box()"]
        Progress["run_progress_dialog()"]
    end
    
    subgraph "InteractionHandler Core"
        Handler["InteractionHandler"]
        RegisterFunc["BNRegisterInteractionHandler()"]
        Callbacks["BNInteractionHandlerCallbacks"]
    end
    
    subgraph "Implementation Layer"
        UIHandler["UI Handler (Qt)"]
        HeadlessHandler["Headless Handler (Console)"]
    end
    
    subgraph "Core C API"
        CoreShow["BNShowPlainTextReport()"]
        CoreGet["BNGetTextLineInput()"]
        CoreForm["BNGetFormInput()"]
        CoreMsg["BNShowMessageBox()"]
        CoreProg["BNRunProgressDialog()"]
    end
    
    Plugin --> ShowReport
    Script --> GetInput
    Plugin --> GetForm
    Script --> ShowMsg
    Plugin --> Progress
    
    ShowReport --> Handler
    GetInput --> Handler
    GetForm --> Handler
    ShowMsg --> Handler
    Progress --> Handler
    
    Handler --> Callbacks
    Callbacks --> RegisterFunc
    
    RegisterFunc --> UIHandler
    RegisterFunc --> HeadlessHandler
    
    UIHandler --> CoreShow
    UIHandler --> CoreGet
    HeadlessHandler --> CoreForm
    HeadlessHandler --> CoreMsg
    UIHandler --> CoreProg
```

Sources: [python/interaction.py:539-882](), [interaction.cpp:477-500]()

The system operates through a registration mechanism where an `InteractionHandler` instance registers callbacks with the core. All API calls route through this handler, allowing different environments to provide appropriate implementations.

## Form Input System

Binary Ninja's form system allows creation of complex multi-field input dialogs through a declarative field-based API. Forms are composed of field objects that specify the type of input required, along with prompts and default values.

### Form Field Types

The following table summarizes all available form field types:

| Field Class | Purpose | Result Type | Key Parameters |
|------------|---------|-------------|----------------|
| `LabelField` | Display text | N/A | `text` |
| `SeparatorField` | Visual separator | N/A | None |
| `TextLineField` | Single-line text input | `str` | `prompt`, `default` |
| `MultilineTextField` | Multi-line text input | `str` | `prompt`, `default` |
| `IntegerField` | Integer input | `int` | `prompt`, `default` |
| `AddressField` | Address input with context | `int` | `prompt`, `view`, `current_address`, `default` |
| `ChoiceField` | Selection from list | `int` (index) | `prompt`, `choices`, `default` |
| `OpenFileNameField` | File open dialog | `str` (path) | `prompt`, `ext`, `default` |
| `SaveFileNameField` | File save dialog | `str` (path) | `prompt`, `ext`, `default_name`, `default` |
| `DirectoryNameField` | Directory selection | `str` (path) | `prompt`, `default_name`, `default` |
| `CheckboxField` | Boolean checkbox | `bool` | `prompt`, `default` |

Sources: [python/interaction.py:35-537](), [interaction.cpp:9-123]()

### Creating Forms

Forms are created by instantiating field objects and passing them to `get_form_input()`. Each field's `result` property contains the user's input after successful submission:

**Form Field Structure**

```mermaid
graph LR
    subgraph "Field Definition"
        FieldType["FormInputFieldType enum"]
        Prompt["prompt: str"]
        Default["hasDefault: bool"]
        DefaultVal["*Default value"]
    end
    
    subgraph "Field Classes"
        TextLine["TextLineField"]
        Integer["IntegerField"]
        Address["AddressField"]
        Choice["ChoiceField"]
        File["OpenFileNameField"]
        Checkbox["CheckboxField"]
    end
    
    subgraph "Core Structure"
        CoreField["BNFormInputField"]
        CorePrompt["char* prompt"]
        CoreType["BNFormInputFieldType type"]
        CoreDefault["union defaults"]
        CoreResult["union results"]
    end
    
    TextLine --> FieldType
    Integer --> FieldType
    Address --> FieldType
    Choice --> FieldType
    File --> FieldType
    Checkbox --> FieldType
    
    FieldType --> CoreType
    Prompt --> CorePrompt
    Default --> CoreDefault
    
    CoreField --> CoreType
    CoreField --> CorePrompt
    CoreField --> CoreDefault
    CoreField --> CoreResult
```

Sources: [python/interaction.py:35-537](), [interaction.cpp:339-447]()

**Example: Multi-field Form**

```python
# Create form fields
fields = [
    LabelField("Configure Export Settings"),
    SeparatorField(),
    TextLineField("Output Prefix", default="export_"),
    IntegerField("Maximum Size (bytes)", default=1024),
    ChoiceField("Format", ["Binary", "Hex", "Base64"], default=0),
    CheckboxField("Include Debug Info", default=False),
    SaveFileNameField("Output File", ext="bin")
]

# Display form and collect results
if get_form_input(fields, "Export Configuration"):
    prefix = fields[2].result
    max_size = fields[3].result
    format_idx = fields[4].result
    include_debug = fields[5].result
    output_path = fields[6].result
    # Process with collected values...
```

Sources: [python/interaction.py:714-793]()

### Address Field Context

The `AddressField` is unique in supporting context-aware input through optional `view` and `current_address` parameters. When provided, the UI can resolve relative addresses and display address-specific context:

```python
# Address field with context
addr_field = AddressField(
    "Jump Target", 
    view=bv,              # BinaryView for address resolution
    current_address=here,  # Base address for relative calculations
    default=0x401000
)
```

**Note:** In headless mode, the `view` and `current_address` parameters are currently ignored, and addresses must be entered as absolute values with explicit `0x` prefix.

Sources: [python/interaction.py:195-263](), [interaction.cpp:58-67]()

## Report Display System

Binary Ninja supports multiple report formats for displaying information to users. Reports can be associated with a `BinaryView` to enable hyperlinking back into the analysis.

### Report Types

**Report Type Hierarchy**

```mermaid
graph TB
    subgraph "Report Classes"
        Plain["PlainTextReport"]
        Markdown["MarkdownReport"]
        HTML["HTMLReport"]
        Graph["FlowGraphReport"]
        Collection["ReportCollection"]
    end
    
    subgraph "Display Methods"
        ShowPlain["show_plain_text_report()"]
        ShowMD["show_markdown_report()"]
        ShowHTML["show_html_report()"]
        ShowGraph["show_graph_report()"]
        ShowColl["show_report_collection()"]
    end
    
    subgraph "InteractionHandler Methods"
        HandlerPlain["ShowPlainTextReport()"]
        HandlerMD["ShowMarkdownReport()"]
        HandlerHTML["ShowHTMLReport()"]
        HandlerGraph["ShowGraphReport()"]
        HandlerColl["ShowReportCollection()"]
    end
    
    subgraph "Core API"
        CorePlain["BNShowPlainTextReport()"]
        CoreMD["BNShowMarkdownReport()"]
        CoreHTML["BNShowHTMLReport()"]
        CoreGraph["BNShowGraphReport()"]
        CoreColl["BNShowReportCollection()"]
    end
    
    Plain --> ShowPlain --> HandlerPlain --> CorePlain
    Markdown --> ShowMD --> HandlerMD --> CoreMD
    HTML --> ShowHTML --> HandlerHTML --> CoreHTML
    Graph --> ShowGraph --> HandlerGraph --> CoreGraph
    Collection --> ShowColl --> HandlerColl --> CoreColl
```

Sources: [python/interaction.py:884-1124](), [interaction.cpp:209-243]()

### Report Class Descriptions

**PlainTextReport**: Simple text display without formatting. Supported in both UI and headless modes.

**MarkdownReport**: Markdown-formatted content that renders as HTML in the UI. Falls back to plaintext in headless mode. Use `markdown_to_html()` to convert markdown to HTML if needed.

**HTMLReport**: Full HTML content rendering. Falls back to plaintext in headless mode. Supports embedded CSS and JavaScript in UI environments.

**FlowGraphReport**: Displays a `FlowGraph` object as an interactive graph. Only functional in UI mode; no effect in headless environments.

**ReportCollection**: Container for multiple reports, allowing related reports to be displayed together in a tabbed interface.

Sources: [python/interaction.py:884-1124](), [python/interaction.py:1125-1135]()

### Displaying Reports

Reports can be displayed using standalone functions or by creating report objects and adding them to a collection:

**Example: Basic Report Display**

```python
# Simple text report
show_plain_text_report("Analysis Results", "Found 42 functions\nIdentified 15 vulnerabilities")

# Markdown report with fallback plaintext
markdown_content = """
## Summary
- Total Functions: 42
- Suspicious Calls: 15
"""
show_markdown_report("Analysis Summary", markdown_content, "Total Functions: 42\nSuspicious Calls: 15")

# Graph report
graph = FlowGraph()
# ... populate graph nodes and edges ...
show_graph_report("Custom Control Flow", graph)
```

**Example: Report Collection**

```python
# Create collection
collection = ReportCollection()

# Add multiple reports
collection.append(PlainTextReport("Overview", summary_text, view=bv))
collection.append(HTMLReport("Details", html_content, plaintext=fallback, view=bv))
collection.append(FlowGraphReport("Flow", custom_graph, view=bv))

# Display collection
show_report_collection("Analysis Results", collection)
```

Sources: [python/interaction.py:1138-1249](), [python/interaction.py:1047-1123]()

## User Input Methods

The interaction system provides specialized methods for different types of user input beyond forms.

### Single-Value Input Methods

**Input Method Call Flow**

```mermaid
graph TB
    subgraph "Python API Functions"
        GetText["get_text_line_input()"]
        GetInt["get_int_input()"]
        GetAddr["get_address_input()"]
        GetChoice["get_choice_input()"]
        GetLarge["get_large_choice_input()"]
    end
    
    subgraph "InteractionHandler Methods"
        HandlerText["GetTextLineInput()"]
        HandlerInt["GetIntegerInput()"]
        HandlerAddr["GetAddressInput()"]
        HandlerChoice["GetChoiceInput()"]
        HandlerLarge["GetLargeChoiceInput()"]
    end
    
    subgraph "Core C Callbacks"
        CoreText["BNGetTextLineInput()"]
        CoreInt["BNGetIntegerInput()"]
        CoreAddr["BNGetAddressInput()"]
        CoreChoice["BNGetChoiceInput()"]
        CoreLarge["BNGetLargeChoiceInput()"]
    end
    
    GetText --> HandlerText --> CoreText
    GetInt --> HandlerInt --> CoreInt
    GetAddr --> HandlerAddr --> CoreAddr
    GetChoice --> HandlerChoice --> CoreChoice
    GetLarge --> HandlerLarge --> CoreLarge
```

Sources: [python/interaction.py:1251-1308](), [interaction.cpp:546-588]()

| Method | Purpose | Return Type | Parameters |
|--------|---------|-------------|------------|
| `get_text_line_input()` | Single line of text | `str` or `None` | `prompt`, `title` |
| `get_int_input()` | Integer value | `int` or `None` | `prompt`, `title` |
| `get_address_input()` | Address value | `int` or `None` | `prompt`, `title` |
| `get_choice_input()` | Selection from list | `int` (index) or `None` | `prompt`, `title`, `choices` |
| `get_large_choice_input()` | Selection from large list | `int` (index) or `None` | `prompt`, `title`, `choices` |

The `get_large_choice_input()` method is optimized for lists with many choices, providing a searchable/filterable interface in the UI.

**Example: Input Method Usage**

```python
# Get text input
filename = get_text_line_input("Enter filename:", "Save Analysis")
if filename:
    save_analysis(filename)

# Get integer input  
count = get_int_input("Number of iterations:", "Configure")
if count is not None:
    process_iterations(count)

# Get choice from list
options = ["Option A", "Option B", "Option C"]
idx = get_choice_input("Select mode:", "Configuration", options)
if idx is not None:
    selected_option = options[idx]
```

Sources: [python/interaction.py:1251-1308]()

### File and Directory Selection

Specialized methods for file system interaction:

```python
# Open existing file
path = get_open_filename_input("Select input file:", "*.bin")
if path:
    process_file(path)

# Save new file
path = get_save_filename_input("Save output:", "*.dat", "output.dat")
if path:
    save_data(path)

# Select directory
dir_path = get_directory_name_input("Choose output directory:", "/tmp")
if dir_path:
    export_to_directory(dir_path)
```

Sources: [python/interaction.py:1310-1351]()

### Message Boxes

Message boxes display simple dialogs with buttons for user confirmation:

```python
from binaryninja import MessageBoxButtonSet, MessageBoxIcon, MessageBoxButtonResult

# Simple information message
result = show_message_box(
    "Analysis Complete",
    "Found 42 potential issues. Continue with detailed scan?",
    MessageBoxButtonSet.YesNoButtonSet,
    MessageBoxIcon.InformationIcon
)

if result == MessageBoxButtonResult.YesButton:
    perform_detailed_scan()
```

Available button sets:
- `OKButtonSet` - Single OK button
- `YesNoButtonSet` - Yes and No buttons  
- `YesNoCancelButtonSet` - Yes, No, and Cancel buttons

Available icons:
- `InformationIcon`, `QuestionIcon`, `WarningIcon`, `ErrorIcon`

Sources: [python/interaction.py:1353-1397]()

### Checkbox Input

Single checkbox for boolean choices:

```python
# Get boolean preference
include_debug = get_checkbox_input("Include debug symbols?", "Export Options", default=True)
if include_debug:
    add_debug_symbols()
```

Sources: [python/interaction.py:1399-1418]()

## Progress Dialogs

Progress dialogs provide feedback for long-running operations with optional cancellation support.

**Progress Dialog Architecture**

```mermaid
graph TB
    subgraph "API Layer"
        RunProgress["run_progress_dialog()"]
        Task["task: Callable"]
        Progress["progress: Callable"]
    end
    
    subgraph "InteractionHandler"
        Handler["InteractionHandler.run_progress_dialog()"]
        ProgressFunc["ProgressFunction callback"]
    end
    
    subgraph "Core Layer"
        CoreRun["BNRunProgressDialog()"]
        CoreCallback["Progress C callback"]
        CoreTask["Task C callback"]
    end
    
    subgraph "Task Execution"
        TaskImpl["Task implementation"]
        UpdateProgress["Update progress values"]
        CheckCancel["Check for cancellation"]
    end
    
    RunProgress --> Task
    Task --> ProgressFunc
    ProgressFunc --> Handler
    Handler --> CoreRun
    CoreRun --> CoreCallback
    CoreCallback --> CoreTask
    CoreTask --> TaskImpl
    TaskImpl --> UpdateProgress
    UpdateProgress --> CheckCancel
```

Sources: [python/interaction.py:1420-1445](), [interaction.cpp:465-474]()

The task function receives a progress callback that takes `(current, total)` parameters and returns `True` to continue or `False` to cancel:

**Example: Progress Dialog Usage**

```python
def analyze_function(progress_callback):
    """
    Task function that reports progress.
    
    Args:
        progress_callback: Function(current, total) -> bool
            Returns False if user cancelled
    """
    total_steps = 100
    for i in range(total_steps):
        # Check if user cancelled
        if not progress_callback(i, total_steps):
            log_info("Analysis cancelled by user")
            return False
            
        # Perform work
        perform_analysis_step(i)
        
    progress_callback(total_steps, total_steps)
    return True

# Run with progress dialog
success = run_progress_dialog(
    "Analyzing Function",
    can_cancel=True,
    task=analyze_function
)
```

**Important:** The task function executes on a background thread. Ensure thread-safe access to Binary Ninja objects or use `execute_on_main_thread_and_wait()` for operations requiring the main thread.

Sources: [python/interaction.py:808-817](), [python/interaction.py:879-881]()

## InteractionHandler Registration

Custom interaction handlers can be registered to provide specialized behavior. This is primarily used for:

1. Testing frameworks that need to simulate user input
2. Headless automation scripts with predefined responses
3. Alternative UI implementations

**Example: Custom InteractionHandler**

```python
class AutomatedHandler(InteractionHandler):
    """Handler that provides automated responses for testing."""
    
    def __init__(self, responses):
        super().__init__()
        self.responses = responses
        
    def get_text_line_input(self, prompt, title):
        # Return predefined response
        return self.responses.get(prompt, "default_response")
        
    def get_choice_input(self, prompt, title, choices):
        # Always select first option
        return 0
        
    def show_plain_text_report(self, view, title, contents):
        # Log instead of displaying
        log_info(f"Report: {title}\n{contents}")

# Register custom handler
handler = AutomatedHandler({"Enter name:": "test_output"})
handler.register()
```

Sources: [python/interaction.py:539-882]()

The handler must implement all methods defined in `InteractionHandler`. The `register()` method installs the handler globally, routing all subsequent interaction calls through it.

**Default Handler Methods**

The base `InteractionHandler` class provides default implementations:
- `get_int_input()` - Calls `get_text_line_input()` and parses as integer
- `get_address_input()` - Delegates to `get_int_input()`
- `get_open_filename_input()` - Delegates to `get_text_line_input()`
- `get_save_filename_input()` - Delegates to `get_text_line_input()`
- `get_directory_name_input()` - Delegates to `get_text_line_input()`
- `show_markdown_report()` - Converts to HTML and calls `show_html_report()`
- `show_html_report()` - Falls back to `show_plain_text_report()` with plaintext
- `run_progress_dialog()` - Executes task on main thread without UI

Sources: [python/interaction.py:819-881]()

## Headless and Command-Line Behavior

In headless mode (scripts run from command line without UI), the interaction system provides console-based alternatives:

| Method | UI Behavior | Headless Behavior |
|--------|-------------|-------------------|
| `show_plain_text_report()` | Opens report tab | Prints to console |
| `show_markdown_report()` | Renders as HTML | Prints plaintext fallback |
| `show_html_report()` | Renders in browser widget | Prints plaintext fallback |
| `show_graph_report()` | Shows interactive graph | No effect |
| `get_text_line_input()` | Qt dialog | `input()` prompt |
| `get_int_input()` | Qt dialog | `input()` with parsing |
| `get_choice_input()` | Qt combo box | Numbered list prompt |
| `show_message_box()` | Qt message box | Returns `CancelButton` |
| `run_progress_dialog()` | Qt progress bar | Executes without display |

**Note:** When implementing automated scripts, consider both execution modes and provide appropriate plaintext fallbacks for reports.

Sources: [python/interaction.py:819-881](), [interaction.cpp:126-206]()

## Integration with Scripting Console

The Scripting Console provides a specialized UI for direct user interaction with the Python interpreter. It utilizes `ScriptingConsoleEdit` for input and `ScriptingConsoleOutput` for displaying results.

**Scripting Console Entity Map**

```mermaid
graph TD
    subgraph "UI Entities"
        Console["ScriptingConsole"]
        InputEdit["ScriptingConsoleEdit"]
        OutputText["ScriptingConsoleOutput"]
        Popup["ScriptingCompletionPopup"]
        Assist["ScriptingArgumentAssistPopup"]
    end

    subgraph "Core Entities"
        Instance["ScriptingInstance"]
        Provider["ScriptingProvider"]
        Completer["Completer (bncompleter.py)"]
    end

    Console --> InputEdit
    Console --> OutputText
    Console --> Instance
    InputEdit --> Popup
    InputEdit --> Assist
    InputEdit --> Completer
    Instance --> Provider
```

Sources: [ui/scriptingconsole.h:114-245](), [python/bncompleter.py:86-113]()

The `ScriptingConsoleEdit` handles complex input features like:
- **Tab Completion**: Powered by `Completer` in `bncompleter.py`, which provides fuzzy matching and attribute discovery [python/bncompleter.py:58-65]().
- **Argument Assist**: Displays function signatures via `ScriptingArgumentAssistPopup` while the user types [ui/scriptingconsole.h:89-109]().
- **History Management**: Tracks previously executed commands for recall [ui/scriptingconsole.h:241-243]().

The `ScriptingConsoleOutput` implements `IsNavigable`, allowing users to click on addresses or tokens in the console output to navigate the main view [ui/scriptingconsole.h:197-198]().

## Specialized UI Dialogs

Binary Ninja includes several specialized dialogs for specific analysis tasks that extend beyond the basic `InteractionHandler` forms.

### Address and Type Dialogs
- **AddressDialog**: A specialized dialog for entering memory addresses, often used for navigation or defining data [ui/addressdialog.h:35]().
- **TypeDialog**: Used for defining or editing complex C/C++ type strings [ui/typedialog.h:34]().
- **CreateStructDialog**: A dedicated interface for defining new structures and their members [ui/createstructdialog.h:33]().

### UI Completion Components
Many dialogs use `CompletionComboBox` or `TypeCompletionComboBox` to provide auto-completion for symbols and types [ui/completioncombobox.h:32](), [ui/typecompletioncombobox.h:34](). These components often utilize `GetSymbolsListThread` to fetch symbol data asynchronously from the `BinaryView` without blocking the UI thread [ui/getsymbolslistthread.h:28]().

Sources: [ui/addressdialog.h:35](), [ui/typedialog.h:34](), [ui/createstructdialog.h:33](), [ui/completioncombobox.h:32](), [ui/getsymbolslistthread.h:28]()

---

# Page: FlowGraph Rendering

# FlowGraph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flowgraph.cpp](flowgraph.cpp)
- [flowgraphnode.cpp](flowgraphnode.cpp)
- [interaction.cpp](interaction.cpp)
- [python/flowgraph.py](python/flowgraph.py)
- [python/interaction.py](python/interaction.py)
- [python/plugin.py](python/plugin.py)
- [python/transform.py](python/transform.py)
- [python/update.py](python/update.py)
- [rust/examples/flowgraph.rs](rust/examples/flowgraph.rs)
- [rust/src/disassembly.rs](rust/src/disassembly.rs)
- [rust/src/flowgraph.rs](rust/src/flowgraph.rs)
- [rust/src/flowgraph/edge.rs](rust/src/flowgraph/edge.rs)
- [rust/src/flowgraph/node.rs](rust/src/flowgraph/node.rs)

</details>



The FlowGraph rendering API provides classes for creating custom directed graphs and rendering them in Binary Ninja's UI. This API enables plugins to create arbitrary graph visualizations that use the same rendering and layout engine as the built-in control flow graphs and IL graphs.

For information about the built-in function flow graphs generated during analysis, see [Function Analysis](#2.2). For details on the UI widget that displays rendered graphs, see [View Components](#5.2).

## Purpose and Scope

The FlowGraph rendering API allows developers to:
- Create custom directed graph structures with nodes and edges.
- Trigger automatic layout computation on background threads.
- Render graphs in the UI using the flow graph report system.
- Control node content, positioning, highlighting, and edge styling.
- Handle asynchronous layout and rendering operations.

This API is primarily used by plugins that need to visualize custom analysis results, relationships between code elements, call graphs, dependency trees, or other graph-structured data.

**Sources:** [python/flowgraph.py:379-409](), [python/interaction.py:1192-1209]()

## Core Architecture

The FlowGraph rendering system consists of several classes that work together to define graph structure, compute layout, and render the result.

**Architecture Diagram: FlowGraph Rendering Pipeline**

```mermaid
graph TB
    subgraph "Graph Definition"
        FlowGraph["FlowGraph<br/>BNFlowGraph*"]
        FlowGraphNode["FlowGraphNode<br/>BNFlowGraphNode*"]
        FlowGraphEdge["FlowGraphEdge<br/>struct with type/target/points"]
        EdgeStyle["EdgeStyle<br/>BNEdgeStyle"]
    end
    
    subgraph "Layout System"
        PrepareForLayout["prepare_for_layout()<br/>Pre-layout hook"]
        PopulateNodes["populate_nodes()<br/>Create nodes/edges"]
        LayoutEngine["Core Layout Engine<br/>BNStartFlowGraphLayout"]
        CompleteLayout["complete_layout()<br/>Post-layout hook"]
        FlowGraphLayoutRequest["FlowGraphLayoutRequest<br/>BNFlowGraphLayoutRequest*"]
    end
    
    subgraph "Rendering Integration"
        ShowGraphReport["show_graph_report()<br/>python/interaction.py:1192"]
        BNShowGraphReport["BNShowGraphReport()<br/>Core API"]
        InteractionHandler["InteractionHandler._show_graph_report<br/>python/interaction.py:598"]
        FlowGraphWidget["FlowGraphWidget<br/>UI renderer"]
    end
    
    FlowGraph -->|"contains"| FlowGraphNode
    FlowGraphNode -->|"outgoing_edges"| FlowGraphEdge
    FlowGraphEdge -->|"style"| EdgeStyle
    FlowGraphEdge -->|"target"| FlowGraphNode
    
    FlowGraph --> PrepareForLayout
    PrepareForLayout --> PopulateNodes
    PopulateNodes --> LayoutEngine
    LayoutEngine --> CompleteLayout
    LayoutEngine -.->|"async via"| FlowGraphLayoutRequest
    
    FlowGraph --> ShowGraphReport
    ShowGraphReport --> BNShowGraphReport
    BNShowGraphReport --> InteractionHandler
    InteractionHandler --> FlowGraphWidget
```

**Sources:** [python/flowgraph.py:379-824](), [python/interaction.py:598-606](), [python/interaction.py:1192-1209](), [flowgraph.cpp:27-71]()

### Class Hierarchy

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| `FlowGraph` | Container for the entire graph | `nodes`, `width`, `height`, `function`, `view` |
| `FlowGraphNode` | Individual node with content and position | `lines`, `x`, `y`, `width`, `height`, `highlight` |
| `FlowGraphEdge` | Directed connection between nodes | `type`, `source`, `target`, `points`, `style` |
| `EdgeStyle` | Visual appearance of edges | `style`, `width`, `color` |
| `FlowGraphLayoutRequest` | Asynchronous layout operation | `complete`, `graph` |

**Sources:** [python/flowgraph.py:43-824](), [rust/src/flowgraph.rs:40-42](), [rust/src/flowgraph/node.rs:12-14]()

## Creating Custom Flow Graphs

### Basic Workflow

The standard workflow for creating a custom flow graph follows this sequence:

```mermaid
sequenceDiagram
    participant Plugin
    participant FlowGraph
    participant FlowGraphNode
    participant Report as show_graph_report
    participant UI
    
    Plugin->>FlowGraph: FlowGraph()
    Plugin->>FlowGraphNode: FlowGraphNode(graph)
    Plugin->>FlowGraphNode: set lines property
    Plugin->>FlowGraph: append(node)
    Plugin->>FlowGraphNode: add_outgoing_edge(type, target, style)
    Plugin->>Report: show_graph_report(title, graph)
    Report->>UI: Display in UI tab
```

**Sources:** [python/flowgraph.py:379-409](), [python/interaction.py:1192-1209](), [rust/examples/flowgraph.rs:82-116]()

### Example: Creating a Simple Graph

The basic pattern demonstrated in the API documentation:

```python
# Create graph container
graph = FlowGraph()

# Create nodes
node_a = FlowGraphNode(graph)
node_a.lines = ["Node A"]

node_b = FlowGraphNode(graph) 
node_b.lines = ["Node B"]

node_c = FlowGraphNode(graph)
node_c.lines = ["Node C"]

# Add nodes to graph
graph.append(node_a)  # Returns 0
graph.append(node_b)  # Returns 1
graph.append(node_c)  # Returns 2

# Create edges with styling
edge_style = EdgeStyle(EdgePenStyle.DashDotDotLine, 2, ThemeColor.AddressColor)
node_a.add_outgoing_edge(BranchType.UserDefinedBranch, node_b, edge_style)
node_a.add_outgoing_edge(BranchType.UnconditionalBranch, node_c)

# Display in UI
show_graph_report("Custom Graph", graph)
```

**Sources:** [python/flowgraph.py:384-402](), [rust/examples/flowgraph.rs:82-116]()

### Graph Limitations

The current implementation has rendering constraints:
- Graphs must have a single start node (entry point).
- All nodes must be reachable from the start node via outgoing edges.
- Disjoint subgraphs or nodes only reachable via incoming edges do not render correctly.

This matches the natural structure of control flow graphs but limits certain graph types.

**Sources:** [python/flowgraph.py:404-408]()

## Node Content and Styling

### DisassemblyTextLine Format

Node content is specified via the `lines` property, which accepts multiple formats:

```mermaid
graph LR
    Input["Node.lines setter"]
    
    Input -->|"str"| Split["Split on newline"]
    Input -->|"list[str]"| Convert["Convert to DisassemblyTextLine"]
    Input -->|"DisassemblyTextLine"| Use["Use directly"]
    
    Split --> TokenCreate["Create TextToken"]
    Convert --> TokenCreate
    
    TokenCreate --> Core["BNSetFlowGraphNodeLines"]
    Use --> Core
```

**Sources:** [python/flowgraph.py:216-249](), [rust/src/flowgraph/node.rs:51-63]()

### Node Properties

The `FlowGraphNode` class provides these key properties:

| Property | Type | Access | Description |
|----------|------|--------|-------------|
| `lines` | `List[DisassemblyTextLine]` | Read/Write | Text content with tokens and highlighting |
| `x`, `y` | `int` | Read/Write | Node position coordinates |
| `width`, `height` | `int` | Read-only | Computed dimensions after layout |
| `highlight` | `HighlightColor` | Read/Write | Background color for the node |
| `outgoing_edges` | `List[FlowGraphEdge]` | Read-only | Edges leaving this node |
| `incoming_edges` | `List[FlowGraphEdge]` | Read-only | Edges entering this node |
| `basic_block` | `BasicBlock` | Read/Write | Optional associated basic block |

**Sources:** [python/flowgraph.py:87-343](), [rust/src/flowgraph/node.rs:29-112]()

### Highlighting Nodes

Nodes support background highlighting using `HighlightStandardColor` or `HighlightColor`:

```python
node.highlight = HighlightStandardColor.BlueHighlightColor
# or
node.highlight = HighlightColor(HighlightStandardColor.RedHighlightColor)
```

**Sources:** [python/flowgraph.py:293-311](), [rust/src/flowgraph/node.rs:78-85]()

## Edge Creation and Routing

### Edge Types and Styling

Edges connect nodes and are created using `FlowGraphNode.add_outgoing_edge()`:

```mermaid
graph TB
    subgraph "Edge Components"
        Type["BranchType<br/>Semantic meaning"]
        Target["Target Node<br/>Destination"]
        Style["EdgeStyle<br/>Visual properties"]
    end
    
    subgraph "EdgeStyle Properties"
        PenStyle["EdgePenStyle<br/>SolidLine, DashLine, etc"]
        Width["width: int<br/>Line thickness"]
        Color["ThemeColor<br/>Color from theme"]
    end
    
    Type -.-> Edge["FlowGraphEdge"]
    Target -.-> Edge
    Style -.-> Edge
    
    PenStyle --> Style
    Width --> Style
    Color --> Style
```

**Sources:** [python/flowgraph.py:43-85](), [python/flowgraph.py:313-329](), [rust/src/flowgraph/node.rs:102-111]()

### BranchType Values

Edges use `BranchType` to indicate semantic meaning:

- `UnconditionalBranch` - Always taken.
- `TrueBranch` - Conditional true path.
- `FalseBranch` - Conditional false path.
- `UserDefinedBranch` - Custom edge requiring explicit style.

**Sources:** [python/flowgraph.py:313-329](), [rust/examples/flowgraph.rs:108-113]()

### Edge Point Routing

Edges can have explicit routing points:

```python
node.set_outgoing_edge_points(edge_num, [(x1, y1), (x2, y2), ...])
```

The `points` list in `FlowGraphEdge` contains `(x, y)` tuples defining the edge path.

**Sources:** [python/flowgraph.py:337-342](), [python/flowgraph.py:43-61](), [flowgraphnode.cpp:149-149]()

## Layout and Rendering Pipeline

### Layout Process

FlowGraph layout is a multi-phase process that can execute asynchronously on background threads. The core layout engine computes node positions and edge routing automatically.

**Layout Phase Diagram: Callback Sequence**

```mermaid
stateDiagram-v2
    [*] --> PrepareForLayout
    
    state PrepareForLayout {
        [*] --> CustomPrep: "prepare_for_layout() called"
        CustomPrep --> FinishPrep: "User preparation code"
        FinishPrep --> [*]: "finish_prepare_for_layout()"
    }
    
    PrepareForLayout --> PopulateNodes: "BNFinishPrepareForLayout"
    
    state PopulateNodes {
        [*] --> CreateNodes: "populate_nodes() called"
        CreateNodes --> AddToGraph: "graph.append(node)"
        AddToGraph --> AddEdges: "node.add_outgoing_edge()"
        AddEdges --> [*]
    }
    
    PopulateNodes --> LayoutComputation: "Worker thread"
    
    state LayoutComputation {
        [*] --> ComputePositions: "Core layout algorithm"
        ComputePositions --> RouteEdges: "Compute node.x, node.y"
        RouteEdges --> [*]: "Compute edge.points"
    }
    
    LayoutComputation --> CompleteLayout
    
    state CompleteLayout {
        [*] --> CustomComplete: "complete_layout() called"
        CustomComplete --> [*]: "User cleanup code"
    }
    
    CompleteLayout --> [*]: "Layout complete"
```

**Sources:** [python/flowgraph.py:516-543](), [flowgraph.cpp:95-148]()

### Layout Callback API

Subclasses of `FlowGraph` can override three methods to control the layout process:

| Method | Thread Context | Purpose | Required Action |
|--------|----------------|---------|-----------------|
| `prepare_for_layout()` | Main thread | Async preparation (e.g., wait for function analysis) | Must call `finish_prepare_for_layout()` |
| `populate_nodes()` | Worker thread | Create nodes and add to graph | Append nodes, add edges |
| `complete_layout()` | Main thread | Post-layout operations | Perform any cleanup |

The default `prepare_for_layout()` implementation immediately calls `finish_prepare_for_layout()`. Override for async operations:

```python
class CustomFlowGraph(FlowGraph):
    def prepare_for_layout(self):
        # Wait for analysis to complete
        self.function.request_advanced_analysis_data()
        # Must call when ready
        self.finish_prepare_for_layout()
    
    def populate_nodes(self):
        # Runs on worker thread
        for block in self.function.basic_blocks:
            node = FlowGraphNode(self)
            node.lines = block.get_disassembly_text()
            self.append(node)
```

**Sources:** [python/flowgraph.py:516-543](), [python/flowgraph.py:474-514](), [flowgraph.cpp:133-149]()

### Asynchronous Layout

Layout computation is performed on a background worker thread to avoid blocking the UI. The `FlowGraphLayoutRequest` class manages this asynchronous operation:

**Layout Request Workflow**

```mermaid
sequenceDiagram
    participant Caller
    participant FlowGraph
    participant LayoutRequest as FlowGraphLayoutRequest
    participant WorkerThread as Worker Thread
    participant Callback
    
    Caller->>FlowGraph: start_layout(callback)
    FlowGraph->>LayoutRequest: new FlowGraphLayoutRequest
    LayoutRequest->>WorkerThread: BNStartFlowGraphLayout
    LayoutRequest-->>Caller: return request object
    
    Caller->>LayoutRequest: request.complete?
    LayoutRequest-->>Caller: False (in progress)
    
    Note over WorkerThread: Layout computation...
    WorkerThread->>WorkerThread: prepare_for_layout()
    WorkerThread->>WorkerThread: populate_nodes()
    WorkerThread->>WorkerThread: Compute positions
    WorkerThread->>WorkerThread: complete_layout()
    
    WorkerThread->>Callback: Invoke completion callback
    
    Caller->>LayoutRequest: request.complete?
    LayoutRequest-->>Caller: True (finished)
```

**Example: Managing Async Layout**

```python
def on_complete():
    print("Layout finished")

# Start async layout
request = graph.start_layout(on_complete)

# Poll for completion
while not request.complete:
    time.sleep(0.1)

# Or cancel if needed
request.abort()  # Prevents callback invocation

# Access the computed graph
final_graph = request.graph
```

The `FlowGraphLayoutRequest` class tracks the layout operation and ensures the completion callback is only invoked once. Calling `abort()` clears the callback reference and prevents it from being called.

**Sources:** [python/flowgraph.py:345-377](), [flowgraph.cpp:27-71]()

### Layout Algorithm

The core layout engine (implemented in C++) computes node positions and edge routing using a hierarchical layout algorithm optimized for control flow graphs:

1. **Layer Assignment**: Nodes are assigned to horizontal layers based on topological ordering from the entry node.
2. **Crossing Minimization**: Nodes within layers are reordered to minimize edge crossings.
3. **Position Assignment**: X and Y coordinates are computed for each node.
4. **Edge Routing**: Control points (`edge.points`) are calculated for edge paths.

After layout completes, the computed positions are available:
- `node.x`, `node.y` - Top-left corner of node.
- `node.width`, `node.height` - Dimensions based on content.
- `edge.points` - List of `(x, y)` tuples defining the edge path.

**Sources:** [python/flowgraph.py:169-221](), [flowgraphnode.cpp:82-103](), [rust/src/flowgraph/node.rs:66-70]()

## Rendering Graphs in the UI

### Report System Integration

Flow graphs are rendered in the UI through the reporting system, which bridges between the core API and the UI layer.

**Rendering Pipeline: API to UI**

```mermaid
graph TB
    subgraph "Python API Layer"
        ShowGraphReport["show_graph_report(title, graph)<br/>python/interaction.py:1192"]
        FlowGraphReport["FlowGraphReport(title, graph, view)<br/>python/interaction.py:1013"]
        BVShowGraphReport["BinaryView.show_graph_report()<br/>With hyperlink support"]
    end
    
    subgraph "Core API Layer"
        BNShowGraphReport["BNShowGraphReport(view, title, graph)<br/>C API function"]
        BNInteractionHandlerCallbacks["BNInteractionHandlerCallbacks.showGraphReport<br/>Registered callback"]
    end
    
    subgraph "Handler Dispatch"
        InteractionHandlerCB["InteractionHandler._show_graph_report<br/>python/interaction.py:598"]
        ShowGraphReportCallback["ShowGraphReportCallback()<br/>interaction.cpp:232"]
    end
    
    subgraph "UI Rendering"
        FlowGraphWidget["FlowGraphWidget<br/>Qt-based renderer"]
        GraphicsScene["QGraphicsScene<br/>Node/edge drawing"]
        NodeRenderer["Render FlowGraphNode.lines<br/>DisassemblyTextLine tokens"]
    end
    
    ShowGraphReport --> BNShowGraphReport
    BVShowGraphReport --> BNShowGraphReport
    FlowGraphReport --> BNShowGraphReport
    
    BNShowGraphReport --> BNInteractionHandlerCallbacks
    BNInteractionHandlerCallbacks --> InteractionHandlerCB
    BNInteractionHandlerCallbacks --> ShowGraphReportCallback
    
    InteractionHandlerCB --> FlowGraphWidget
    ShowGraphReportCallback --> FlowGraphWidget
    
    FlowGraphWidget --> GraphicsScene
    GraphicsScene --> NodeRenderer
```

**Sources:** [python/interaction.py:598-606](), [python/interaction.py:1192-1209](), [interaction.cpp:232-237](), [rust/src/flowgraph.rs:73-83]()

### Display API Methods

Three primary methods for rendering graphs in the UI:

**1. Module-level function (no context):**
```python
from binaryninja import show_graph_report

show_graph_report("Title", graph)
```

**2. BinaryView method (with hyperlinking support):**
```python
# Enables clicking addresses in graph to navigate to code
bv.show_graph_report("Title", graph)
```

**3. FlowGraphReport object (programmatic):**
```python
from binaryninja import FlowGraphReport

report = FlowGraphReport(
    title="My Graph",
    graph=my_graph,
    view=bv  # Optional, enables hyperlinking
)
# Report can be added to ReportCollection or displayed directly
```

The `BinaryView` method passes the view context to enable address hyperlinking. When a node contains `InstructionTextToken` objects with addresses, clicking them in the UI navigates to that location in the binary.

**Sources:** [python/interaction.py:1192-1209](), [python/interaction.py:1013-1045](), [rust/src/flowgraph.rs:73-83]()

## CoreFlowGraph Integration

### Built-in Graph Access

The `CoreFlowGraph` class wraps graphs created by the analysis engine:

```mermaid
graph TB
    subgraph "Analysis-Generated Graphs"
        FunctionGraph["Function.graph<br/>Control flow graph"]
        FunctionLLIL["Function.llil.graph"]
        FunctionMLIL["Function.mlil.graph"]
        FunctionHLIL["Function.hlil.graph"]
    end
    
    subgraph "CoreFlowGraph"
        Update["update() -> FlowGraph<br/>Get updated graph"]
        HasUpdates["has_updates -> bool<br/>Check if changed"]
        Properties["function, view, nodes<br/>Read graph data"]
    end
    
    FunctionGraph -.->|"returns"| CoreFlowGraph
    FunctionLLIL -.->|"returns"| CoreFlowGraph
    FunctionMLIL -.->|"returns"| CoreFlowGraph
    FunctionHLIL -.->|"returns"| CoreFlowGraph
    
    CoreFlowGraph --> Update
    CoreFlowGraph --> HasUpdates
    CoreFlowGraph --> Properties
```

**Sources:** [python/flowgraph.py:803-824](), [flowgraph.cpp:466-486](), [rust/src/flowgraph.rs:57-71]()

### Update Mechanism

`CoreFlowGraph` supports incremental updates:

```python
graph = func.graph  # Get current graph

if graph.has_updates:
    updated_graph = graph.update()
    # updated_graph is a new CoreFlowGraph instance
```

This is used internally by the UI to refresh graphs when analysis changes.

**Sources:** [python/flowgraph.py:803-824](), [flowgraph.cpp:472-486](), [rust/src/flowgraph.rs:57-71]()

## Graph Options

### FlowGraphOption Flags

Graphs support configuration flags:

```python
# Enable standard block highlighting
graph.uses_block_highlights = True

# Enable instruction highlighting  
graph.uses_instruction_highlights = True

# Include user comments
graph.includes_user_comments = True

# Show addresses
graph.shows_addresses = True
```

Internally these use `set_option()` and `is_option_set()` with `FlowGraphOption` enum values.

**Sources:** [python/flowgraph.py:702-734](), [rust/src/flowgraph.rs:208-210]()

## Technical Implementation Details

### API Layering and FFI Bridge

The FlowGraph rendering system spans three layers with a ctypes FFI boundary.

**API Layers Diagram: Python to C++ Core**

```mermaid
graph TB
    subgraph "Python API Layer"
        PyFlowGraph["FlowGraph<br/>python/flowgraph.py:379"]
        PyFlowGraphNode["FlowGraphNode<br/>python/flowgraph.py:87"]
        PyFlowGraphEdge["FlowGraphEdge<br/>python/flowgraph.py:43"]
        PyLayoutRequest["FlowGraphLayoutRequest<br/>python/flowgraph.py:345"]
    end
    
    subgraph "C FFI Boundary<br/>(ctypes)"
        BNFlowGraph["BNFlowGraph*<br/>Opaque handle"]
        BNFlowGraphNode["BNFlowGraphNode*<br/>Opaque handle"]
        BNCustomFlowGraph["BNCustomFlowGraph<br/>Callback struct"]
        BNDisassemblyTextLine["BNDisassemblyTextLine[]<br/>Token arrays"]
        BNFlowGraphEdge["BNFlowGraphEdge<br/>Edge struct"]
    end
    
    subgraph "C++ Core Implementation"
        CppFlowGraph["FlowGraph<br/>flowgraph.cpp:73"]
        CppCoreFlowGraph["CoreFlowGraph<br/>flowgraph.cpp:467"]
        CppFlowGraphNode["FlowGraphNode<br/>flowgraphnode.cpp:28"]
        LayoutEngine["Layout Algorithm<br/>Core implementation"]
    end
    
    PyFlowGraph -->|"core.BNCreateCustomFlowGraph"| BNCustomFlowGraph
    PyFlowGraphNode -->|"core.BNCreateFlowGraphNode"| BNFlowGraphNode
    PyFlowGraph -->|"holds"| BNFlowGraph
    PyFlowGraphNode -->|"holds"| BNFlowGraphNode
    
    BNCustomFlowGraph -->|"callbacks"| CppFlowGraph
    BNFlowGraph --> CppFlowGraph
    BNFlowGraph --> CppCoreFlowGraph
    BNFlowGraphNode --> CppFlowGraphNode
    
    CppFlowGraph -.->|"used by"| LayoutEngine
    
    PyFlowGraphNode -->|"lines setter"| BNDisassemblyTextLine
    BNDisassemblyTextLine --> CppFlowGraphNode
```

**Sources:** [python/flowgraph.py:379-824](), [flowgraph.cpp:73-86](), [flowgraphnode.cpp:28-44](), [rust/src/flowgraph.rs:40-42]()

### Custom Graph Callback Registration

When creating custom `FlowGraph` instances, Python registers callback functions with the core that are invoked during layout:

```python
# From FlowGraph.__init__ (python/flowgraph.py:412-424)
if _handle is None:
    self._ext_cb = core.BNCustomFlowGraph()
    self._ext_cb.context = 0
    self._ext_cb.prepareForLayout = self._prepare_for_layout
    self._ext_cb.populateNodes = self._populate_nodes
    self._ext_cb.completeLayout = self._complete_layout
    self._ext_cb.update = self._update
    self._ext_cb.externalRefTaken = self._external_ref_taken
    self._ext_cb.externalRefReleased = self._external_ref_released
    _handle = core.BNCreateCustomFlowGraph(self._ext_cb)
```

The C++ core invokes these callbacks at appropriate points:

| Callback | C++ Invocation Point | Purpose |
|----------|---------------------|---------|
| `prepareForLayout` | `FlowGraph::PrepareForLayoutCallback` | Called before layout starts |
| `populateNodes` | `FlowGraph::PopulateNodesCallback` | Called to create graph structure |
| `completeLayout` | `FlowGraph::CompleteLayoutCallback` | Called after layout finishes |
| `update` | `FlowGraph::UpdateCallback` | Called when graph needs refresh |

**Sources:** [python/flowgraph.py:412-424](), [flowgraph.cpp:95-130]()

### Reference Counting

Flow graphs use reference counting for memory management:

- Python objects hold C++ handles.
- `BNNewFlowGraphReference()` increments refcount.
- `BNFreeFlowGraph()` decrements on Python `__del__`.
- Rust uses the `RefCountable` trait to manage `BNFlowGraphNode` handles.

**Sources:** [python/flowgraph.py:427-429](), [python/flowgraph.py:504-514](), [rust/src/flowgraph/node.rs:122-132]()

---

# Page: Pane and Layout Management

# Pane and Layout Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/dev/themes.md](docs/dev/themes.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [transformcontext.cpp](transformcontext.cpp)
- [transformsession.cpp](transformsession.cpp)
- [ui/containerbrowser.h](ui/containerbrowser.h)
- [ui/containeropenrequest.h](ui/containeropenrequest.h)
- [ui/options.h](ui/options.h)
- [ui/pane.h](ui/pane.h)
- [ui/passworddialog.h](ui/passworddialog.h)
- [ui/passwordedit.h](ui/passwordedit.h)
- [ui/quicksettings.h](ui/quicksettings.h)
- [ui/settingsview.h](ui/settingsview.h)
- [ui/splitter.h](ui/splitter.h)
- [view/kernelcache/core/transformers/KernelCacheTransforms.cpp](view/kernelcache/core/transformers/KernelCacheTransforms.cpp)
- [view/macho/universaltransform.cpp](view/macho/universaltransform.cpp)
- [view/macho/universaltransform.h](view/macho/universaltransform.h)
- [view/macho/universalview.cpp](view/macho/universalview.cpp)
- [view/macho/universalview.h](view/macho/universalview.h)

</details>



The pane and layout management system provides Binary Ninja's flexible workspace organization, allowing users to split views, arrange multiple panes, and customize their analysis environment. This system manages the hierarchical tree structure of panes, handles splitting and closing operations, and provides persistence for workspace layouts.

## Overview

Binary Ninja's workspace is organized as a tree of panes managed by containers and splitters. Users can split any pane horizontally or vertically to create multiple views, move panes by dragging, and close panes to simplify their workspace. The system maintains focus tracking, handles layout persistence, and provides keyboard shortcuts for pane navigation.

The core components are:
- **Pane**: Base class representing a single workspace pane [ui/pane.h:30-83]()
- **SplitPaneContainer**: Manages the hierarchical tree of panes and splitters [ui/pane.h:323-403]()
- **SplitPaneWidget**: Top-level widget coordinating containers and feature maps [ui/pane.h:409-496]()
- **Splitter**: Custom widget for resizable layout divisions [ui/splitter.h:57-143]()
- **PaneHeader**: UI element providing pane controls and status [ui/pane.h:122-150]()

## Pane Types

The pane system uses an inheritance hierarchy to support different content types while sharing common layout management functionality.

### Pane Class Hierarchy

```mermaid
graph TB
    QWidget["QWidget<br/>(Qt Base)"]
    Pane["Pane<br/>Base class for workspace panes"]
    ViewPane["ViewPane<br/>Contains ViewFrame with analysis views"]
    WidgetPane["WidgetPane<br/>Contains generic QWidget"]
    
    QWidget --> Pane
    Pane --> ViewPane
    Pane --> WidgetPane
    
    PaneHeader["PaneHeader<br/>Provides pane controls"]
    ViewPaneHeader["ViewPaneHeader<br/>Adds view/datatype selectors"]
    WidgetPaneHeader["WidgetPaneHeader<br/>Simple title display"]
    
    QWidget --> PaneHeader
    PaneHeader --> ViewPaneHeader
    PaneHeader --> WidgetPaneHeader
    
    ViewPane -.uses.-> ViewPaneHeader
    WidgetPane -.uses.-> WidgetPaneHeader
```
Sources: [ui/pane.h:30-83](), [ui/pane.h:195-223](), [ui/pane.h:285-298]()

### Pane Base Class

The `Pane` class [ui/pane.h:30-83]() provides the foundation for all pane types. Each pane contains:

| Member | Purpose |
|--------|---------|
| `m_widget` | The content widget displayed in the pane [ui/pane.h:34]() |
| `m_header` | `PaneHeader` providing controls and status [ui/pane.h:37]() |
| `m_active` | Whether this pane has focus [ui/pane.h:39]() |
| `m_containerFocused` | Whether the containing window has focus [ui/pane.h:40]() |

Key methods include:
- `canSplitPane()`: Returns whether this pane type supports splitting [ui/pane.h:47]()
- `createSplitPane()`: Creates a new instance for split operations [ui/pane.h:48]()
- `splitPane()`: Initiates splitting in the specified orientation or edge [ui/pane.h:53-54]()
- `closePane()`: Closes the pane and removes it from the container [ui/pane.h:52]()
- `updateStatus()`: Updates the pane header with current state [ui/pane.h:49]()

### ViewPane

`ViewPane` [ui/pane.h:195-223]() is the primary pane type, containing a `ViewFrame` that displays analysis views (disassembly, graph, hex, etc.). It supports splitting to create multiple synchronized views:

```cpp
ViewPane(ViewFrame* frame);
virtual bool canSplitPane() const override { return true; }
virtual Pane* createSplitPane() override;
```

The `ViewPaneHeader` [ui/pane.h:246-279]() provides additional UI elements:
- `DataTypeList`: For switching between views of structures, enums, etc [ui/pane.h:251]().
- `ViewList`: For choosing Linear, Graph, Hex views, etc [ui/pane.h:252]().
- `SyncGroupWidget`: For synchronizing navigation across panes [ui/pane.h:253]().
- `SplitButton`: With orientation control [ui/pane.h:261]().

Sources: [ui/pane.h:195-223](), [ui/pane.h:246-279]()

## Settings and Options Views

Layout management also encompasses specialized views for configuration and file opening.

### SettingsView
The `SettingsView` (defined via `SettingsTreeModel`, `SettingsFilterProxyModel`, and `SettingsEditor`) provides the interface for modifying Binary Ninja settings [ui/settingsview.h:34-244]().

- **SettingsTreeModel**: Represents the settings schema as a hierarchical model [ui/settingsview.h:59-86]().
- **SettingsEditor**: A widget capable of rendering different input types (checkboxes, spinboxes, combos) based on the setting's JSON definition [ui/settingsview.h:151-244]().
- **Scopes**: Settings can be applied at different levels (User, Project, Resource) via `BNSettingsScope` [ui/settingsview.h:171]().

### OptionsDialog
The `OptionsDialog` [ui/options.h:28-71]() is used when opening files to configure load settings.
- It allows selecting the `BinaryViewType` (Load As) [ui/options.h:34]().
- It dynamically adds settings views for the selected type [ui/options.h:63]().

Sources: [ui/settingsview.h:59-244](), [ui/options.h:28-71]()

## Theme System

Binary Ninja uses a JSON-based theme system (`.bntheme`) to customize the UI appearance.

### Theme File Structure
Themes are loaded from the `themes` or `community-themes` subdirectories in the user folder [docs/dev/themes.md:1-5]().

| Key | Description |
|-----|-------------|
| `name` | Unique display name for the theme [docs/dev/themes.md:25-26]() |
| `style` | Qt style to use (typically "Fusion") [docs/dev/themes.md:28-29]() |
| `styleSheet` | Custom Qt CSS for fine-grained styling [docs/dev/themes.md:31-38]() |
| `colors` | Color aliases and blending functions (+ for average, ~ for mix) [docs/dev/themes.md:42-74]() |
| `palette` | Mapping for standard `QPalette` color roles [docs/dev/themes.md:76-98]() |
| `theme-colors` | Binary Ninja specific colors (tokens, UI elements) [docs/dev/themes.md:106-110]() |

### Token Coloring
The `theme-colors` section defines how analysis tokens are rendered:
- `addressColor`: Memory addresses [docs/dev/themes.md:115]()
- `registerColor`: CPU registers [docs/dev/themes.md:116]()
- `numberColor`: Integer literals [docs/dev/themes.md:117]()
- `codeSymbolColor`: Local function names [docs/dev/themes.md:118]()
- `instructionHighlightColor`: Background for the current instruction [docs/dev/themes.md:138]()

Sources: [docs/dev/themes.md:1-138]()

## Container and Transform Browser

For files containing nested data (like ZIPs, Mach-O universals, or KernelCaches), Binary Ninja provides the `ContainerBrowser`.

### Container Architecture
```mermaid
graph TD
    ContainerBrowser["ContainerBrowser<br/>QDialog"]
    ContainerTreeModel["ContainerTreeModel<br/>Hierarchical view of contexts"]
    TransformSession["TransformSession<br/>Manages data extraction"]
    TransformContext["TransformContext<br/>Represents a node in the container"]
    
    ContainerBrowser --> ContainerTreeModel
    ContainerBrowser --> TransformSession
    ContainerTreeModel --> TransformContext
    TransformSession --> TransformContext
```
Sources: [ui/containerbrowser.h:78-129](), [ui/containerbrowser.h:20-63]()

### Functionality
- **Extraction**: The browser uses `TransformSession` to recursively identify nested layers [ui/containerbrowser.h:36]().
- **Preview**: Provides a hex dump preview of the selected context [ui/containerbrowser.h:110]().
- **Universal Binaries**: Handles architecture selection for multi-arch files via `ContainerOpenRequest` [ui/containeropenrequest.h:12-47]().

Sources: [ui/containerbrowser.h:78-129](), [ui/containeropenrequest.h:12-47]()

## Splitter Widget

The `Splitter` class [ui/splitter.h:57-143]() provides a custom resizable divider widget with advanced sizing capabilities beyond Qt's standard `QSplitter`.

### Sizing Modes
The `SplitterWidgetSizing` struct [ui/splitter.h:27-40]() supports two sizing styles:
- `RelativeWidgetSize`: Widget size as proportion of available space [ui/splitter.h:31]().
- `WidgetSizeInPoints`: Widget size as fixed pixel count [ui/splitter.h:32]().

The `group` parameter allows multiple widgets to share a combined size allocation, useful for sidebars [ui/splitter.h:33]().

### Handle Interaction
The splitter tracks mouse interaction with resize handles:
- `m_handleHover`: Index of handle under cursor [ui/splitter.h:83]().
- `m_handleDrag`: Active drag operation with offset information [ui/splitter.h:84]().

Sources: [ui/splitter.h:27-143]()

---

# Page: Plugin and Extension System

# Plugin and Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



The Plugin and Extension System provides Binary Ninja's extensibility mechanism, allowing users to add support for new architectures, binary formats, UI components, analysis workflows, and other functionality. The system manages plugin discovery, loading, dependencies, and lifecycle across multiple source locations (bundled, user-installed, and repository-based plugins).

For information about specific plugin types and their implementation patterns, see [Plugin Architecture](#6.1). For details on creating and registering plugin commands, see [Plugin Commands and UI Actions](#6.3). For extending the analysis pipeline, see [Workflow System](#6.4). For Python scripting integration, see [Scripting Integration](#6.5).

## System Overview

The plugin system operates at multiple layers: a core C API manages plugin loading and lifecycle, while language-specific APIs (C++, Python, Rust) provide convenient wrappers. The `RepositoryManager` tracks installed plugins and their states, while individual `Extension` (or `RepoPlugin`) objects represent plugin entries.

### Plugin Discovery Sources

Binary Ninja discovers plugins from three primary locations, loaded in a specific order:

| Source Type | Location | Purpose | Initialization Function |
|------------|----------|---------|------------------------|
| Bundled | Installation directory | Officially shipped plugins (architectures, views, platforms) | `BNInitCorePlugins()` |
| User | `~/.binaryninja/plugins/` | User-developed or manually installed plugins | `BNInitUserPlugins()` |
| Repository | `~/.binaryninja/repositories/` | Community and official plugins from plugin manager | `BNInitRepoPlugins()` |

**Plugin Initialization Flow**

```mermaid
graph TB
    Start["Application Start"]
    CheckEnabled{"BNIsPluginsEnabled()"}
    DisableCheck["Plugins Disabled"]
    
    InitPlugins["BNInitPlugins(allowUserPlugins)"]
    InitCore["BNInitCorePlugins()"]
    LoadBundled["Load Bundled Plugins"]
    
    CheckUserPlugins{"allowUserPlugins?"}
    InitUser["BNInitUserPlugins()"]
    LoadUser["Load User Plugins"]
    
    InitRepo["BNInitRepoPlugins()"]
    LoadRepo["Load Repository Plugins"]
    
    ProcessDeps["Process Plugin Dependencies"]
    RegisterTypes["Register Plugin Types"]
    Complete["Plugin System Ready"]
    
    Start --> CheckEnabled
    CheckEnabled -->|false| DisableCheck
    CheckEnabled -->|true| InitPlugins
    
    InitPlugins --> InitCore
    InitCore --> LoadBundled
    LoadBundled --> CheckUserPlugins
    
    CheckUserPlugins -->|true| InitUser
    CheckUserPlugins -->|false| InitRepo
    InitUser --> LoadUser
    LoadUser --> InitRepo
    
    InitRepo --> LoadRepo
    LoadRepo --> ProcessDeps
    ProcessDeps --> RegisterTypes
    RegisterTypes --> Complete
```

Sources: [binaryninjaapi.cpp:34-67](), [rust/src/headless.rs:177-236]()

## Plugin Types and Categories

The plugin system supports multiple plugin categories, each extending different aspects of Binary Ninja:

```mermaid
graph LR
    PluginTypes["Plugin Types"]
    
    PluginTypes --> ArchPlugin["Architecture Plugin"]
    PluginTypes --> BinaryViewPlugin["BinaryView Plugin"]
    PluginTypes --> CorePlugin["Core Plugin"]
    PluginTypes --> UIPlugin["UI Plugin"]
    PluginTypes --> HelperPlugin["Helper Plugin"]
    
    ArchPlugin --> ArchExample["x86, ARM, MIPS, PPC"]
    BinaryViewPlugin --> BVExample["ELF, PE, Mach-O"]
    CorePlugin --> CoreExample["Analysis Extensions"]
    UIPlugin --> UIExample["Sidebar Widgets, Views"]
    HelperPlugin --> HelperExample["Utilities, Scripts"]
    
    subgraph "Implementation Requirements"
        ArchPlugin -.->|"Implements"| ILLifting["IL Lifting Interface"]
        BinaryViewPlugin -.->|"Implements"| BVInterface["BinaryView Interface"]
        CorePlugin -.->|"Exports"| CoreInit["CorePluginInit()"]
        UIPlugin -.->|"Exports"| UIInit["UIPluginInit()"]
    end
```

Sources: [python/pluginmanager.py:201-213](), [docs/dev/plugins.md:1-177]()

### Plugin Type Characteristics

| Plugin Type | Language Support | Load Time | Can Hot Reload | Primary Use Case |
|------------|-----------------|-----------|----------------|------------------|
| Architecture | C++, Rust | Startup | No | CPU architecture support |
| BinaryView | C++, Python, Rust | Startup | No | Binary format parsing |
| Core | C++, Python, Rust | Startup | Partial (Python) | Analysis extensions |
| UI | C++, Python | Startup | Partial (Python) | UI components |
| Helper | Python | Runtime | Yes | Scripts and utilities |

## Repository System Architecture

The repository system manages plugin discovery, installation, and updates through a multi-tier architecture involving repositories and extension metadata.

**Repository System Components**

```mermaid
graph TB
    subgraph "Repository Management"
        RM["RepositoryManager"]
        DefaultRepo["Default Repository<br/>(Official Plugins)"]
        CustomRepo["Custom Repositories<br/>(Third-Party)"]
    end
    
    subgraph "Repository Structure"
        Repo["Repository"]
        RepoURL["url: String"]
        RepoPath["path: String"]
        PluginsJSON["plugins.json"]
    end
    
    subgraph "Extension Metadata"
        RP["Extension"]
        PluginAttrs["name, version, author<br/>description, dependencies"]
        PluginState["installed, enabled<br/>update_available"]
        PluginMeta["minimum_version_info<br/>install_platforms, apis"]
    end
    
    subgraph "Plugin States"
        NotInstalled["Not Installed"]
        Installed["Installed"]
        Enabled["Enabled"]
        UpdatePending["Update Pending"]
        DisablePending["Disable Pending"]
        DeletePending["Delete Pending"]
    end
    
    RM -->|"manages"| DefaultRepo
    RM -->|"manages"| CustomRepo
    RM -->|"BNRepositoryManagerGetRepositories()"| Repo
    
    Repo -->|"contains"| PluginsJSON
    Repo -->|"BNRepositoryGetPlugins()"| RP
    
    RP -->|"has"| PluginAttrs
    RP -->|"tracks"| PluginState
    RP -->|"validates"| PluginMeta
    
    NotInstalled -->|"BNPluginInstall()"| Installed
    Installed -->|"BNPluginEnable()"| Enabled
    Enabled -->|"BNPluginUpdate()"| UpdatePending
    Enabled -->|"BNPluginDisable()"| DisablePending
    Installed -->|"BNPluginUninstall()"| DeletePending
```

Sources: [python/pluginmanager.py:51-133](), [pluginmanager.cpp:15-191](), [rust/src/repository/manager.rs:14-113]()

### RepositoryManager API

The `RepositoryManager` is the primary interface for plugin management:

**Key Methods (Python API):**
```python
RepositoryManager.check_for_updates() -> bool
RepositoryManager.repositories -> List[Repository]
RepositoryManager.plugins -> Dict[str, List[Extension]]
RepositoryManager.default_repository -> Repository
RepositoryManager.add_repository(url: str, repopath: str) -> bool
```

**Key Methods (C++ API):**
```cpp
BNGetRepositoryManager() -> BNRepositoryManager*
BNRepositoryManagerCheckForUpdates(mgr) -> bool
BNRepositoryManagerGetRepositories(mgr, count) -> BNRepository**
BNRepositoryManagerAddRepository(mgr, url, repoPath) -> bool
```

Sources: [python/pluginmanager.py:333-410](), [pluginmanager.cpp:315-362](), [rust/src/repository/manager.rs:17-84]()

## Plugin Lifecycle and State Management

Plugins transition through multiple states during their lifecycle. The system tracks these states to coordinate operations that require restart (installation, deletion, updates).

### Plugin State Transitions

```mermaid
stateDiagram-v2
    [*] --> NotInstalled: Plugin Discovered
    
    NotInstalled --> Installing: BNPluginInstall()
    Installing --> Installed: Install Complete
    Installing --> NotInstalled: Install Failed
    
    Installed --> Enabling: BNPluginEnable()
    Enabling --> Enabled: Enable Complete
    Enabling --> Installed: Enable Failed
    
    Enabled --> Running: Plugin Loaded
    Running --> Enabled: Plugin Unloaded
    
    Enabled --> DisablePending: BNPluginDisable()
    DisablePending --> Installed: Restart
    
    Installed --> DeletePending: BNPluginUninstall()
    Enabled --> DeletePending: BNPluginUninstall()
    DeletePending --> [*]: Restart
    
    Enabled --> UpdatePending: BNPluginUpdate()
    UpdatePending --> Enabled: Restart
    
    state "Update Available" as UpdateAvail
    Enabled --> UpdateAvail: Repository Check
    UpdateAvail --> Enabled: No Action
```

### Plugin State Properties

The `Extension` (Python) or `BNPlugin` (C) class tracks multiple boolean state properties:

| Property | Description | Query Function |
|----------|-------------|----------------|
| `installed` | Plugin files are on disk | `BNPluginIsInstalled()` |
| `enabled` | Plugin will load on startup | `BNPluginIsEnabled()` |
| `running` | Plugin is currently active | `BNPluginIsRunning()` |
| `being_deleted` | Deletion in progress | `BNPluginIsBeingDeleted()` |
| `being_updated` | Update in progress | `BNPluginIsBeingUpdated()` |
| `update_pending` | Update on next restart | `BNPluginIsUpdatePending()` |
| `disable_pending` | Disable on next restart | `BNPluginIsDisablePending()` |
| `delete_pending` | Delete on next restart | `BNPluginIsDeletePending()` |
| `update_available` | Newer version available | `BNPluginIsUpdateAvailable()` |

Sources: [python/pluginmanager.py:88-133](), [pluginmanager.cpp:35-48](), [rust/src/repository/plugin.rs:205-254]()

## Plugin Installation and Dependencies

The plugin system manages dependencies between plugins to ensure correct load order and availability of required functionality.

### Dependency Management Flow

```mermaid
graph TB
    PluginInstall["Plugin Installation Request<br/>BNPluginInstall()"]
    
    CheckDeps{"Has Dependencies?"}
    InstallDeps["Install Dependencies<br/>BNPluginInstallDependencies()"]
    
    CheckVersions{"Version Compatible?"}
    CheckPlatform{"Platform Compatible?"}
    
    DownloadPlugin["Download Plugin Package"]
    ExtractFiles["Extract to Plugin Directory"]
    UpdateManifest["Update enabled_plugins.json"]
    
    MarkPending["Mark for Enable on Restart"]
    Complete["Installation Complete"]
    
    Fail["Installation Failed"]
    
    PluginInstall --> CheckDeps
    CheckDeps -->|Yes| InstallDeps
    CheckDeps -->|No| CheckVersions
    
    InstallDeps --> CheckVersions
    CheckVersions -->|No| Fail
    CheckVersions -->|Yes| CheckPlatform
    
    CheckPlatform -->|No| Fail
    CheckPlatform -->|Yes| DownloadPlugin
    
    DownloadPlugin --> ExtractFiles
    ExtractFiles --> UpdateManifest
    UpdateManifest --> MarkPending
    MarkPending --> Complete
```

### Declaring Plugin Dependencies

Plugins declare dependencies during initialization:

**Native Plugin Dependencies (C++):**
```cpp
BINARYNINJAPLUGIN void CorePluginDependencies()
{
    // Required dependency - plugin load fails if missing
    BNAddRequiredPluginDependency("arch_x86");
    
    // Optional dependency - plugin loads even if missing
    BNAddOptionalPluginDependency("helper_plugin");
}
```

**Load Order Control:**
```cpp
// Set plugin load order
BNSetCurrentPluginLoadOrder(EarlyPluginLoadOrder);  // Load before most plugins
BNSetCurrentPluginLoadOrder(NormalPluginLoadOrder); // Default load order
BNSetCurrentPluginLoadOrder(LatePluginLoadOrder);   // Load after most plugins
```

Sources: [binaryninjaapi.cpp:293-308](), [docs/dev/plugins.md:186-198]()

## Plugin Metadata and Versioning

Each plugin includes comprehensive metadata that controls installation, compatibility, and discoverability.

### Plugin Metadata Structure

| Field | Type | Purpose | Required |
|-------|------|---------|----------|
| `name` | String | Display name | Yes |
| `version` | String | Semantic version | Yes |
| `author` | String | Plugin author | Yes |
| `description` | String | Short description | Yes |
| `long_description` | String | Detailed description | No |
| `license_text` | String | Full license text | Yes |
| `path` | String | Repository relative path | Yes |
| `subdir` | String | Code subdirectory | No |
| `dependencies` | String | Dependency list | No |
| `api` | List[String] | API languages (python, cpp, rust) | Yes |
| `plugin_types` | List[PluginType] | Plugin categories | Yes |
| `minimum_version_info`| VersionInfo | Minimum BN version | Yes |
| `maximum_version_info`| VersionInfo | Maximum BN version | No |
| `install_platforms` | List[String] | Supported platforms | Yes |

### Version Compatibility

The plugin system validates version compatibility before installation:

```mermaid
graph LR
    Plugin["Plugin"]
    MinVer["minimum_version_info"]
    MaxVer["maximum_version_info"]
    CurrentVer["Current BN Version"]
    
    Plugin -->|"has"| MinVer
    Plugin -->|"has"| MaxVer
    
    Check{"Version Check"}
    Compatible["Compatible"]
    Incompatible["Incompatible"]
    
    MinVer --> Check
    MaxVer --> Check
    CurrentVer --> Check
    
    Check -->|"MinVer ≤ Current ≤ MaxVer"| Compatible
    Check -->|"otherwise"| Incompatible
```

**Version Info Structure:**
```
VersionInfo {
    major: int
    minor: int
    build: int
    channel: string (stable, dev, etc.)
}
```

Sources: [python/pluginmanager.py:172-191](), [rust/src/repository/plugin.rs:114-123]()

## Directory Structure and File Locations

The plugin system uses specific directory structures for plugin storage and management:

### Plugin Directory Hierarchy

```
Binary Ninja Installation/
├── plugins/                          # Bundled plugins (read-only)
│   ├── arch_x86/
│   ├── arch_arm64/
│   ├── view_elf/
│   └── view_pe/

User Directory (~/.binaryninja/ or %APPDATA%/Binary Ninja/)
├── plugins/                          # User plugins (writable)
│   ├── my_plugin/
│   │   ├── __init__.py
│   │   ├── plugin.json
│   │   └── requirements.txt
│   └── another_plugin.py
│
├── repositories/                     # Plugin repositories
│   ├── default/                      # Official repository
│   │   ├── plugins.json
│   │   └── plugins/
│   │       ├── plugin1/
│   │       └── plugin2/
│   └── custom_repo/                  # Custom repositories
│
└── enabled_plugins.json              # Plugin state tracking
```

### Directory Access Functions

**C++ API:**
```cpp
string BNGetBundledPluginDirectory()
void BNSetBundledPluginDirectory(const char* path)
string BNGetUserPluginDirectory()
string BNGetUserDirectory()
string BNGetRepositoriesDirectory()

string BNGetPathRelativeToBundledPluginDirectory(const char* rel)
string BNGetPathRelativeToUserPluginDirectory(const char* rel)
string BNGetPathRelativeToUserDirectory(const char* rel)
```

Sources: [binaryninjaapi.cpp:52-176]()

## Plugin Manager Integration

The plugin manager provides a UI and API for browsing, installing, and managing plugins from repositories.

### Repository Operations

**Adding a Custom Repository:**

```python
from binaryninja.pluginmanager import RepositoryManager

mgr = RepositoryManager()

# Add a custom repository
mgr.add_repository(
    url="https://example.com/plugins.json",
    repopath="custom_repo"
)

# Check for updates across all repositories
mgr.check_for_updates()

# Access plugins
for repo in mgr.repositories:
    print(f"Repository: {repo.url}")
    for plugin in repo.plugins:
        print(f"  - {plugin.name}")
```

Sources: [python/pluginmanager.py:333-410](), [docs/dev/plugins.md:28-33]()

## Native vs Script Plugin Differences

Plugins can be written in different languages, each with distinct characteristics:

### Implementation Comparison

| Aspect | Python Plugins | Native (C++/Rust) Plugins |
|--------|---------------|---------------------------|
| Build Required | No | Yes (CMake/Cargo) |
| Hot Reload | Yes | No (requires restart) |
| Performance | Moderate | High |
| API Access | Full Python API | Full C++/Rust API |
| UI Integration | Via `binaryninjaui` | Via Qt directly |
| Distribution | Source or `.pyc` | Compiled binaries per platform |

Sources: [docs/dev/plugins.md:91-133]()

## Initialization Options and Headless Operation

For headless scripts and automation, the plugin system provides flexible initialization:

### Headless Initialization (Rust)

```rust
use binaryninja::headless::{init_with_opts, InitializationOptions};

let options = InitializationOptions::new()
    .with_license("[license json]")
    .with_user_plugins(false)
    .with_repo_plugins(false);
    
init_with_opts(options)?;
```

Sources: [rust/src/headless.rs:86-175]()

### Plugin Control Functions

```cpp
// Disable all plugin loading
void BNDisablePlugins()

// Check if plugins enabled
bool BNIsPluginsEnabled()

// Initialize with control over user plugins
bool BNInitPlugins(bool allowUserPlugins)
```

Sources: [binaryninjaapi.cpp:34-49]()

## Error Handling and Validation

The plugin system performs validation at multiple stages:

1. **Platform Compatibility**: Verify plugin lists current platform in `install_platforms`.
2. **API Compatibility**: Check plugin's `api` field matches available APIs.
3. **Version Compatibility**: Validate `minimum_version_info` ≤ current ≤ `maximum_version_info`.
4. **ABI Version**: Native plugins must match `BN_DECLARE_CORE_ABI_VERSION`.

Sources: [python/pluginmanager.py:135-147](), [pluginmanager.cpp:209-212](), [rust/src/repository/plugin.rs:85-90]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [plugin.cpp](plugin.cpp)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



This document describes Binary Ninja's plugin system, including plugin types, discovery mechanisms, lifecycle management, and integration points. Plugins extend core functionality by implementing specific interfaces and registering with subsystems during initialization.

## Plugin Types

Binary Ninja supports multiple plugin types, each extending different aspects of the system. Plugins are categorized by the interfaces they implement and the subsystems they integrate with.

### Core Plugin Types

| Plugin Type | Purpose | Registration Point | Examples |
|------------|---------|-------------------|----------|
| **Architecture** | Disassembly, IL lifting, register definitions | `Architecture` class | x86, ARM64, MIPS, RISC-V |
| **BinaryView** | File format parsing, section/segment creation | `BinaryViewType` class | ELF, PE, Mach-O, Raw |
| **PluginCommand** | UI actions, menu items, context commands | `PluginCommand.register()` | Custom analysis actions |
| **WorkflowActivity** | Analysis pipeline steps | Workflow registration | Function discovery, type propagation |
| **Transform** | Data encoding/decoding, extraction | Transform registration | Base64, ZIP extraction |
| **DebugInfo** | Debug symbol parsing | DebugInfo parsers | DWARF, PDB |

**Plugin Type Enumeration**

The `PluginType` enumeration defines categories for repository plugins, including `CorePluginType`, `UIPluginType`, `ArchitecturePluginType`, `BinaryViewPluginType`, and `HelperPluginType`.

Sources: [python/pluginmanager.py:30-30](), [python/pluginmanager.py:201-206](), [pluginmanager.cpp:118-130]()

### Architecture Plugins

Architecture plugins provide instruction disassembly and IL lifting (Assembly → LLIL → MLIL → HLIL). They define registers, flags, and calling conventions. These plugins are loaded early and cannot be hot-reloaded.

Sources: [docs/dev/plugins.md:38-38](), [docs/dev/plugins.md:92-95](), [README.md:94-105]()

### BinaryView Plugins

BinaryView plugins implement the `BinaryViewType` system to detect file format compatibility via `IsTypeValidForData` and parse headers, sections, and segments. Like Architectures, they are only loaded at launch.

Sources: [README.md:107-117](), [docs/dev/plugins.md:38-38]()

### Plugin Commands

PluginCommand plugins register UI actions that appear in menus and the command palette. They can operate on specific contexts such as addresses, functions, or IL instructions.

Sources: [plugin.cpp:37-179](), [docs/dev/plugins.md:1-46]()

## Plugin Discovery

Plugins are discovered from three primary locations during initialization:

Title: Plugin Discovery Paths
```mermaid
graph TB
    Init["Plugin Initialization"]
    
    Init --> Bundled["Bundled Plugins<br/>BNGetBundledPluginDirectory()"]
    Init --> User["User Plugins<br/>BNGetUserPluginDirectory()"]
    Init --> Repo["Repository Plugins<br/>BNGetRepositoriesDirectory()"]
    
    Bundled --> BundledPath["Shipped with product<br/>Cannot be modified"]
    User --> UserPath["~/.binaryninja/plugins/<br/>User-installed"]
    Repo --> RepoPath["Community/Official<br/>Managed by RepositoryManager"]
    
    BundledPath --> Load["Plugin Loading"]
    UserPath --> Load
    RepoPath --> Load
```

Sources: [binaryninjaapi.cpp:52-143](), [rust/src/headless.rs:169-173]()

### Discovery Directories

The core provides functions to locate plugin directories:

- **Bundled Plugin Directory**: `BNGetBundledPluginDirectory()` / `GetBundledPluginDirectory()`. Shipped with the installation.
- **User Plugin Directory**: `BNGetUserPluginDirectory()` / `GetUserPluginDirectory()`. Typically located in the user's application data folder.
- **Repositories Directory**: `BNGetRepositoriesDirectory()` / `GetRepositoriesDirectory()`. Stores plugins installed via the Repository Manager.

Sources: [binaryninjaapi.cpp:52-121](), [binaryninjaapi.cpp:135-143]()

## Plugin Lifecycle

Plugins proceed through distinct phases during Binary Ninja initialization. The lifecycle varies between UI and headless operation.

### Initialization Sequence

Title: Plugin Initialization Lifecycle
```mermaid
graph TD
    Start["Application Start"]
    
    Start --> DisableCheck{"Plugins Enabled?<br/>BNIsPluginsEnabled()"}
    DisableCheck -->|No| Skip["Skip Plugin Init"]
    DisableCheck -->|Yes| SetLoadOrder["Set Load Order<br/>BNSetCurrentPluginLoadOrder()"]
    
    SetLoadOrder --> InitCore["Core Plugin Init<br/>BNInitPlugins(allowUser)"]
    InitCore --> CoreArch["Load Architectures"]
    CoreArch --> CoreBV["Load BinaryViews"]
    CoreBV --> CorePlatform["Load Platforms"]
    
    CorePlatform --> Complete["Initialization Complete"]
```

Sources: [binaryninjaapi.cpp:34-49](), [binaryninjaapi.cpp:293-296](), [rust/src/headless.rs:29-29](), [rust/src/headless.rs:178-236]()

### Load Order and Dependencies

Plugins can declare dependencies to ensure correct load order:

- **Required Dependencies**: `BNAddRequiredPluginDependency()` / `AddRequiredPluginDependency()`. Plugin will not load if the dependency is missing.
- **Optional Dependencies**: `BNAddOptionalPluginDependency()` / `AddOptionalPluginDependency()`. Loads after the dependency if it is present.

Sources: [binaryninjaapi.cpp:299-308]()

### Plugin Entry Points

Native plugins must export specific functions. Native plugins are built against a specific version of the API and cannot be hot-reloaded.

**Core Plugins**:
Native plugins typically export `CorePluginInit` to register components. They must also define the core ABI version using `BN_DECLARE_CORE_ABI_VERSION`.

**UI Plugins**:
UI plugins export `UIPluginInit`. They should `import binaryninjaui` before `PySide6` to ensure the correct Qt environment is loaded and to prevent headless execution.

Sources: [docs/dev/plugins.md:82-82](), [docs/dev/plugins.md:92-94](), [docs/dev/plugins.md:179-199]()

## Plugin Registration Mechanisms

### Plugin Command Registration

PluginCommand registration occurs during plugin initialization. Commands specify display names, descriptions, and action callbacks.

Title: Plugin Command Callback Dispatch
```mermaid
graph TD
    subgraph "Core Entity Space"
        BNPC["BNPluginCommand struct"]
        GPCB["GlobalPluginCommandActionCallback"]
        DPCB["DefaultPluginCommandActionCallback"]
        APCB["AddressPluginCommandActionCallback"]
    end

    subgraph "Natural Language Space"
        UserAction["User triggers Menu Item"]
        BV["BinaryView Context"]
        Addr["Address Context"]
    end

    UserAction --> BNPC
    BNPC --> GPCB
    BNPC --> DPCB
    BNPC --> APCB
    DPCB --> BV
    APCB --> Addr
```

Sources: [plugin.cpp:37-108]()

## Cross-Language Plugin Support

Binary Ninja's plugin system supports Python, C++, and Rust plugins through a common C ABI layer (`binaryninjacore`).

Title: Multi-Language API Bridge
```mermaid
graph TB
    subgraph "Language Bindings"
        Python["Python API<br/>python/pluginmanager.py"]
        Cpp["C++ API<br/>binaryninjaapi.cpp"]
        Rust["Rust API<br/>rust/src/headless.rs"]
    end

    subgraph "Core ABI Layer"
        CoreC["binaryninjacore-sys / BNInitPlugins"]
    end

    Python --> CoreC
    Cpp --> CoreC
    Rust --> CoreC
```

Sources: [python/pluginmanager.py:28-28](), [binaryninjaapi.cpp:46-49](), [rust/src/headless.rs:29-29]()

## Plugin Metadata and Distribution

### Plugin Manifest (plugin.json)

Python plugins use a `plugin.json` manifest for metadata. It includes the plugin name, type, version, and minimum Binary Ninja version required.

Sources: [docs/dev/plugins.md:12-15]()

### Repository Plugin Metadata

Plugins in repositories are tracked via `Extension` (Python/C++) or `Extension` (Rust) objects.

| Property | Description |
|----------|-------------|
| `path` | Relative path from repository base to plugin |
| `installed` | Boolean status of installation |
| `enabled` | Boolean status of whether the plugin is active |
| `api` | List of APIs used by the plugin |
| `minimum_version_info` | Minimum Binary Ninja version required |

Sources: [python/pluginmanager.py:67-147](), [pluginmanager.cpp:20-130](), [rust/src/repository/plugin.rs:85-185]()

## Plugin Installation States

Repository plugins track multiple state flags to manage lifecycle. These are exposed through the `Extension` class.

- `is_installed()` / `BNPluginIsInstalled()`
- `is_enabled()` / `BNPluginIsEnabled()`
- `is_being_deleted()` / `BNPluginIsBeingDeleted()`
- `is_update_pending()` / `BNPluginIsUpdatePending()`
- `is_running()` / `BNPluginIsRunning()`

Sources: [python/pluginmanager.py:88-115](), [pluginmanager.cpp:35-43](), [pluginmanager.cpp:252-271](), [rust/src/repository/plugin.rs:252-265]()

## Headless Plugin Initialization

Headless operation requires explicit plugin initialization via `init()` or `init_with_opts()`.

### Initialization Options

The `InitializationOptions` structure (Rust) or equivalent parameters control plugin loading:

- `user_plugins`: Whether to initialize user-installed plugins.
- `repo_plugins`: Whether to initialize repository-installed plugins.
- `bundled_plugin_directory`: Path to the bundled plugins.

Sources: [rust/src/headless.rs:85-109](), [rust/src/headless.rs:178-236]()

### Plugin Disabling

Plugins can be disabled programmatically to prevent loading during specific tasks.

- `DisablePlugins()` / `BNDisablePlugins()`
- `IsPluginsEnabled()` / `BNIsPluginsEnabled()`

Sources: [binaryninjaapi.cpp:34-43]()

---

# Page: Plugin Management

# Plugin Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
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
- [mkdocs.yml](mkdocs.yml)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/log.py](python/log.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)

</details>



This document covers Binary Ninja's plugin management system, which handles discovery, installation, updating, and lifecycle management of plugins through the Repository Manager and Plugin Manager UI. For information on plugin architecture and types, see [Plugin Architecture](#6.1). For writing plugins and using plugin commands, see [Plugin Commands and UI Actions](#6.3).

## Overview

Binary Ninja's plugin management system provides both programmatic and GUI-based approaches to installing, updating, and managing plugins from remote repositories. The system centers around three core classes: `RepositoryManager`, `Repository`, and `Extension` (referred to as `RepoPlugin` in older documentation), which handle tracking repositories, checking for updates, and managing individual plugin lifecycles.

Plugins can be installed through three mechanisms:
1. **Plugin Manager UI** - GUI-based installation from repositories. [docs/guide/plugins.md:13-29]()
2. **RepositoryManager API** - Programmatic installation via Python, C++, or Rust APIs. [python/pluginmanager.py:333-410]()
3. **Manual installation** - Direct placement in the user plugins folder. [docs/guide/plugins.md:5-11]()

Sources: [python/pluginmanager.py:1-410](), [docs/guide/plugins.md:1-118]()

## Plugin Management Architecture

The plugin management system follows a hierarchical structure where the `RepositoryManager` singleton tracks multiple `Repository` objects, each containing multiple `Extension` instances.

### Code Entity Space to System Name Mapping

The following diagram maps high-level system concepts to the specific classes and files implementing them.

**System Entity Mapping**
```mermaid
graph TB
    subgraph "Plugin Management System"
        RM["RepositoryManager Class<br/>(python/pluginmanager.py:333)"]
        
        subgraph "Repository Objects"
            DefRepo["Repository Instance<br/>(python/pluginmanager.py:274)"]
            CustomRepo["Repository Instance<br/>(custom)"]
        end
        
        subgraph "Plugin Objects"
            RP1["Extension Class<br/>(python/pluginmanager.py:51)"]
            RP2["Extension Class<br/>(installed state)"]
        end
        
        subgraph "Storage Locations"
            RepoDir["repositories/<br/>BN_USER_DIRECTORY/repositories"]
            PluginDir["plugins/<br/>BN_USER_DIRECTORY/plugins"]
            EnabledJSON["enabled_plugins.json"]
        end
    end
    
    RM -->|BNGetRepositoryManager| DefRepo
    RM -->|BNCreateRepositoryManager| CustomRepo
    RM -->|Config File| EnabledJSON
    
    DefRepo -->|BNRepositoryGetPlugins| RP1
    DefRepo -->|BNRepositoryGetPlugins| RP2
    
    RP1 -->|BNPluginGetPath| RepoDir
    RP2 -->|BNPluginGetPath| RepoDir
    PluginDir -.manual.-> PluginDir
```

The `RepositoryManager` maintains coherence between installed plugins and the `enabled_plugins.json` configuration file, ensuring plugin states persist across sessions. [python/pluginmanager.py:333-337]()

Sources: [python/pluginmanager.py:333-410](), [rust/src/repository/manager.rs:1-92](), [docs/guide/index.md:36-38]()

## RepositoryManager Class

The `RepositoryManager` is the central class for plugin management, providing access to all tracked repositories and their plugins.

### Initialization

**Python API:**
```python
from binaryninja import RepositoryManager

# Get the default singleton instance
mgr = RepositoryManager() # Calls core.BNGetRepositoryManager()

# Access repositories
for repo in mgr.repositories:
    print(f"Repository: {repo.path}")
    
# Check for updates across all repositories
mgr.check_for_updates() # Calls core.BNRepositoryManagerCheckForUpdates()
```
[python/pluginmanager.py:333-410]()

**Rust API:**
```rust
use binaryninja::repository::RepositoryManager;

let manager = RepositoryManager::default(); // Calls binaryninjacore_sys::BNGetRepositoryManager()
let repositories = manager.repositories();
```
[rust/src/repository/manager.rs:17-92]()

### Key Methods and Properties

| Property/Method | Description | Return Type |
|----------------|-------------|-------------|
| `repositories` | List of all tracked Repository objects | `List[Repository]` |
| `plugins` | Dictionary mapping repository paths to plugin lists | `Dict[str, List[Extension]]` |
| `default_repository` | The default community repository | `Repository` |
| `check_for_updates()` | Check all repositories for plugin updates | `bool` |
| `add_repository(url, repopath)` | Add a new repository to track | `bool` |
| `[repo_path]` | Get repository by path using subscript notation | `Repository` |

Sources: [python/pluginmanager.py:333-410]()

## Extension Class

The `Extension` class (implemented as `BNPlugin` in the core) represents an individual plugin with comprehensive metadata and lifecycle management capabilities.

### Lifecycle Management

The following diagram bridges the natural language "Plugin States" to the underlying API functions used to transition between them.

**Plugin Lifecycle Mapping**
```mermaid
graph LR
    subgraph "API Transition Functions"
        F_Install["Extension.install()<br/>(BNPluginInstall)"]
        F_Uninstall["Extension.uninstall()<br/>(BNPluginUninstall)"]
        F_Enable["Extension.enable()<br/>(BNPluginEnable)"]
        F_Disable["Extension.enabled = False<br/>(BNPluginDisable)"]
        F_Update["Extension.update()<br/>(BNPluginUpdate)"]
    end

    subgraph "State Properties"
        S_Installed["Extension.installed"]
        S_Enabled["Extension.enabled"]
        S_Pending["Extension.update_pending"]
    end

    F_Install --> S_Installed
    F_Uninstall -->|Reset| S_Installed
    F_Enable --> S_Enabled
    F_Disable -->|Reset| S_Enabled
    F_Update --> S_Pending
```

### Core Metadata Properties

| Property | Description | Source |
|----------|-------------|--------|
| `name` | Plugin name | [python/pluginmanager.py:194-198]() |
| `path` | Relative path from repository base | [python/pluginmanager.py:67-71]() |
| `installed` | Boolean True if the plugin is installed | [python/pluginmanager.py:88-90]() |
| `enabled` | Boolean True if the plugin is currently enabled | [python/pluginmanager.py:114-116]() |
| `api` | List of supported API names (e.g., "python3") | [python/pluginmanager.py:135-146]() |
| `minimum_version_info` | Minimum Binary Ninja version required | [python/pluginmanager.py:171-180]() |
| `plugin_types` | List of PluginType enums (Core, UI, etc.) | [python/pluginmanager.py:201-207]() |

Sources: [python/pluginmanager.py:32-272](), [rust/src/repository/plugin.rs:1-299]()

## Plugin Installation and Lifecycle

### Installation Methods

**Basic Installation:**
Plugins can be installed via the `install()` method, which optionally takes a `version_id`. If omitted, it defaults to the latest available version. [python/pluginmanager.py:92-97]()

```python
plugin = repo["author/plugin-name"]
if not plugin.installed:
    # Automatically installs dependencies first
    plugin.install() 
```

**Dependency Management:**
Binary Ninja handles Python dependencies via `requirements.txt`. The `Extension.install_dependencies()` method can be called independently to prepare the environment. [python/pluginmanager.py:110-111]()

**Force Enable:**
If a plugin fails platform or API constraints, it can be forced enabled using `enable(force=True)`. [python/pluginmanager.py:125-132]()

### Updating and Uninstalling

Updates are handled via the `update()` method, which marks the plugin for update on the next restart. [python/pluginmanager.py:237-241]()

```python
if plugin.update_available:
    plugin.update() # Marks update_pending = True
```

Uninstalling a plugin removes it from the local repository storage. [python/pluginmanager.py:99-101]()

Sources: [python/pluginmanager.py:73-113](), [docs/guide/plugins.md:31-32]()

## Troubleshooting and Configuration

### Disabling Plugins

For troubleshooting purposes, plugins can be disabled via command-line or environment variables to determine if a plugin is causing a crash or performance issue. [docs/guide/troubleshooting.md:18-21]()

- **Command-line:** `binaryninja -p` (Disables user plugins) [docs/guide/troubleshooting.md:20-21]()
- **Environment Variable:** `BN_DISABLE_USER_PLUGINS` [docs/guide/troubleshooting.md:22-24]()

### Directory Layout

Binary Ninja uses a specific directory structure for plugin management:
- **User Folder:** Defined by `BN_USER_DIRECTORY`. [docs/guide/index.md:26-31]()
- **Manual Plugins:** `<USER_FOLDER>/plugins/`. [docs/guide/index.md:36-36]()
- **Repository Plugins:** `<USER_FOLDER>/repositories/`. [docs/guide/index.md:37-37]()
- **Python Dependencies:** `<USER_FOLDER>/pythonVER/` (e.g., `python311`). [docs/guide/index.md:45-45]()

Sources: [docs/guide/index.md:32-53](), [docs/guide/troubleshooting.md:18-54]()

---

# Page: Plugin Commands and UI Actions

# Plugin Commands and UI Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flowgraph.cpp](flowgraph.cpp)
- [flowgraphnode.cpp](flowgraphnode.cpp)
- [interaction.cpp](interaction.cpp)
- [python/flowgraph.py](python/flowgraph.py)
- [python/interaction.py](python/interaction.py)
- [python/plugin.py](python/plugin.py)
- [python/transform.py](python/transform.py)
- [python/update.py](python/update.py)
- [rust/src/command.rs](rust/src/command.rs)
- [rust/src/settings.rs](rust/src/settings.rs)
- [rust/src/tags.rs](rust/src/tags.rs)

</details>



This document explains how to register plugin commands and UI actions in Binary Ninja. Plugin commands are user-invocable operations that appear in menus, can be triggered via the command palette, and can be bound to keyboard shortcuts. The document covers both the core API (Python/C++/Rust) for registering commands and the UI-specific action system for handling keyboard bindings and context-sensitive behavior.

For information about the broader plugin architecture and initialization, see [Plugin Architecture](#6.1). For details on workflow activities that integrate with the analysis pipeline, see [Workflow System](#6.4).

## Purpose and Scope

Binary Ninja provides two complementary systems for plugin-triggered operations:

1.  **Plugin Commands** (Core API) - Cross-platform command registration available in Python, Rust, and C++. These are managed by the core and exposed to all interfaces.
2.  **UI Actions** (UI API) - Qt-based action system with keyboard binding support, available in the GUI. These allow for deeper integration with the view framework and custom widgets.

Both systems allow plugins to add interactive functionality. Plugin commands are the primary mechanism for most analysis plugins, while UI actions provide finer control over keyboard shortcuts and UI integration.

## Plugin Command System

### Registration Overview

The `PluginCommand` class provides static methods for registering commands with different context requirements. Commands can operate on a `BinaryView`, an address, a range of bytes, a function, or IL instructions at various levels.

**Core Registration Pattern:**
The registration functions typically take a name, a description, an action callback, and an optional validation callback.

Sources: [python/plugin.py:126-133](), [rust/src/command.rs:50-79]()

### Command Context Types

#### Basic View Command

Registers a command that operates on a `BinaryView`. In Python, this is done via `PluginCommand.register`.

```python
def my_plugin(bv: BinaryView):
    log_info(f"Operating on {bv}")

PluginCommand.register(
    "My Plugin\\Submenu Item",
    "Description shown in UI",
    my_plugin
)
```

The `name` parameter supports backslash-separated paths to create nested menu structures [python/plugin.py:411-446]().

**Basic Plugin Command Registration**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Name["'My Plugin\\Action'"]
        Desc["'Does something'"]
    end

    subgraph "Code Entity Space"
        PC["PluginCommand (Class)"]
        Reg["BNRegisterPluginCommand (C-API)"]
        CB["_default_action (Python Wrapper)"]
        Action["User Callback"]
        
        PC -->|"register()"| CB
        CB -->|"wraps"| Action
        CB --> Reg
    end

    Name -.-> PC
    Desc -.-> PC
```
Sources: [python/plugin.py:152-159](), [python/plugin.py:411-446](), [rust/src/command.rs:130-165]()

#### Address Context Command

Registers a command that operates on a specific address. These are enabled when the user has selected or is viewing a specific address.

```python
def analyze_address(bv: BinaryView, addr: int):
    log_info(f"Analyzing address {hex(addr)}")

PluginCommand.register_for_address(
    "Analyze\\Address",
    "Analyze this address",
    analyze_address
)
```
Sources: [python/plugin.py:447-482](), [rust/src/command.rs:216-250]()

#### Range Context Command

Registers a command that operates on a byte range. Range commands are enabled when the user has a selection in a view that supports byte ranges (Linear View, Hex Editor).

Sources: [python/plugin.py:483-518](), [rust/src/command.rs:252-286]()

#### Function Context Command

Registers a command that operates on a function.

```python
def analyze_function(bv: BinaryView, func: Function):
    log_info(f"Analyzing {func.name}")

PluginCommand.register_for_function(
    "Function\\Analyze",
    "Analyze this function",
    analyze_function
)
```
Sources: [python/plugin.py:519-558](), [rust/src/command.rs:288-322]()

#### IL Context Commands

Commands can target specific IL levels (LLIL, MLIL, HLIL). These receive the specific IL instruction object at the cursor position.

```python
# High Level IL Registration
PluginCommand.register_for_high_level_il_instruction(
    "HLIL\\Analyze Instruction",
    "Analyze HLIL instruction",
    lambda bv, instr: process_hlil(instr)
)
```
Sources: [python/plugin.py:559-684](), [rust/src/command.rs:432-501]()

### Command Context Handling

When a command is invoked, the core prepares a `PluginCommandContext` (or the internal equivalent) to wrap the necessary objects for the specific language binding.

**Command Context Validation Flow**
```mermaid
graph TD
    UI["UI Interaction"] -->|"Triggers Action"| BNCore["Binary Ninja Core"]
    BNCore -->|"Check is_valid"| ValidCB["Validation Callback"]
    ValidCB -->|"Returns True"| ExecCB["Action Callback"]
    
    subgraph "PluginCommandContext Mapping"
        PCC["PluginCommandContext (Python)"]
        BV["view (BinaryView)"]
        ADDR["address (int)"]
        FUNC["function (Function)"]
        INSTR["instruction (IL)"]
    end

    ExecCB -.->|"Populates"| PCC
    PCC --> BV
    PCC --> ADDR
    PCC --> FUNC
    PCC --> INSTR
```
Sources: [python/plugin.py:41-111](), [python/plugin.py:152-256]()

## UI Integration and Interaction

### Interaction Handler

Plugins often need to request input from the user during command execution. The `InteractionHandler` and `FormInputField` systems provide a way to create modal dialogs and reports.

Common input types include:
*   `TextLineField`: Single line text [python/interaction.py:77-115]().
*   `IntegerField`: Integer input [python/interaction.py:156-194]().
*   `AddressField`: Address input, supporting relative offsets [python/interaction.py:195-251]().
*   `ChoiceField`: Selection from a list [python/interaction.py:302-340]().

Sources: [python/interaction.py:35-340](), [interaction.cpp:9-123]()

### UI Action Context

In the C++ UI API, the `UIActionContext` is used to gather all relevant UI state. It includes pointers to the active `View`, the focused `QWidget`, and specific analysis objects like the current `Function` or `HighLevelILFunction`.

Sources: [ui/action.h:58-77]() (Referenced via documentation context)

## Registration Examples by Language

### Python Example

Python plugins use the `PluginCommand` class methods.

```python
from binaryninja import PluginCommand

def my_action(bv):
    print(f"Executing on {bv.file.filename}")

PluginCommand.register("My Plugin\\Do Action", "A simple action", my_action)
```
Sources: [python/plugin.py:411-446]()

### Rust Example

Rust plugins implement traits like `Command` or `AddressCommand` and register them during `CorePluginInit`.

```rust
use binaryninja::command::{Command, register_command};
use binaryninja::binary_view::BinaryView;

struct MyCommand;
impl Command for MyCommand {
    fn action(&self, view: &BinaryView) { /* ... */ }
    fn valid(&self, _view: &BinaryView) -> bool { true }
}

#[no_mangle]
pub extern "C" fn CorePluginInit() -> bool {
    register_command("Rust Plugin\\Action", "Description", MyCommand);
    true
}
```
Sources: [rust/src/command.rs:82-165]()

## Summary of Context Types

| Registration Type | Python Method | Rust Function |
| :--- | :--- | :--- |
| Global | `register` | `register_global_command` |
| BinaryView | `register` | `register_command` |
| Address | `register_for_address` | `register_command_for_address` |
| Range | `register_for_range` | `register_command_for_range` |
| Function | `register_for_function` | `register_command_for_function` |
| LLIL | `register_for_low_level_il_instruction` | `register_command_for_llil_instruction` |
| MLIL | `register_for_medium_level_il_instruction` | `register_command_for_mlil_instruction` |
| HLIL | `register_for_high_level_il_instruction` | `register_command_for_hlil_instruction` |

Sources: [python/plugin.py:411-684](), [rust/src/command.rs:50-501]()

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [activity.cpp](activity.cpp)
- [debuginfo.cpp](debuginfo.cpp)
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
- [externallibrary.cpp](externallibrary.cpp)
- [firmwareninja.cpp](firmwareninja.cpp)
- [mkdocs.yml](mkdocs.yml)
- [plugins/warp/CMakeLists.txt](plugins/warp/CMakeLists.txt)
- [plugins/warp/Cargo.toml](plugins/warp/Cargo.toml)
- [plugins/warp/build.rs](plugins/warp/build.rs)
- [plugins/warp/src/cache.rs](plugins/warp/src/cache.rs)
- [plugins/warp/src/convert.rs](plugins/warp/src/convert.rs)
- [plugins/warp/src/lib.rs](plugins/warp/src/lib.rs)
- [plugins/warp/src/matcher.rs](plugins/warp/src/matcher.rs)
- [plugins/warp/src/plugin.rs](plugins/warp/src/plugin.rs)
- [plugins/warp/src/plugin/workflow.rs](plugins/warp/src/plugin/workflow.rs)
- [plugins/workflow_objc/src/activities/alloc_init.rs](plugins/workflow_objc/src/activities/alloc_init.rs)
- [plugins/workflow_objc/src/activities/mod.rs](plugins/workflow_objc/src/activities/mod.rs)
- [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs](plugins/workflow_objc/src/activities/objc_msg_send_calls.rs)
- [plugins/workflow_objc/src/activities/objc_msg_send_calls/adjust_call_type.rs](plugins/workflow_objc/src/activities/objc_msg_send_calls/adjust_call_type.rs)
- [plugins/workflow_objc/src/activities/remove_memory_management.rs](plugins/workflow_objc/src/activities/remove_memory_management.rs)
- [plugins/workflow_objc/src/activities/super_init.rs](plugins/workflow_objc/src/activities/super_init.rs)
- [plugins/workflow_objc/src/activities/util.rs](plugins/workflow_objc/src/activities/util.rs)
- [plugins/workflow_objc/src/error.rs](plugins/workflow_objc/src/error.rs)
- [plugins/workflow_objc/src/metadata/selector.rs](plugins/workflow_objc/src/metadata/selector.rs)
- [plugins/workflow_objc/src/workflow.rs](plugins/workflow_objc/src/workflow.rs)
- [python/debuginfo.py](python/debuginfo.py)
- [python/firmwareninja.py](python/firmwareninja.py)
- [python/log.py](python/log.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [python/typeparser.py](python/typeparser.py)
- [python/typeprinter.py](python/typeprinter.py)
- [python/workflow.py](python/workflow.py)
- [rust/src/workflow.rs](rust/src/workflow.rs)
- [typecontainer.cpp](typecontainer.cpp)
- [typeparser.cpp](typeparser.cpp)
- [typeprinter.cpp](typeprinter.cpp)
- [workflow.cpp](workflow.cpp)

</details>



## Purpose and Scope

The Workflow System is Binary Ninja's framework for orchestrating and customizing the analysis pipeline. It organizes analysis into a Directed Acyclic Graph (DAG) of discrete **Activities**, allowing developers to insert custom analysis steps, modify execution order, or disable specific stages. This system powers core features like Objective-C/Swift type recovery, FirmwareNinja's entropy analysis, and the WARP signature matching system.

## Core Concepts

### Workflow
A **Workflow** defines the blueprint of analysis. It manages the execution flow and dependencies between activities. There are two primary types of workflows:
*   **Module Workflows**: Applied to `BinaryView` objects for binary-wide analysis (e.g., initial header parsing, batch function discovery). [docs/dev/workflows.md:37-42]()
*   **Function Workflows**: Applied to `Function` objects for granular analysis (e.g., IL lifting, variable tracking, decompilation). [docs/dev/workflows.md:43-48]()

### Activity
An **Activity** is the fundamental unit of work. It performs a specific task via a callback and manages its own eligibility. Activities can serve different roles:
*   `action`: Executes a callback immediately. [docs/dev/workflows.md:66-66]()
*   `selector`: Dynamically chooses child activities based on eligibility. [docs/dev/workflows.md:67-67]()
*   `subflow`: Asynchronously processes a subgraph in a new task. [docs/dev/workflows.md:68-68]()
*   `task`: Enqueues a subgraph for concurrent execution. [docs/dev/workflows.md:69-69]()

### AnalysisContext
The `AnalysisContext` is a proxy object passed to Activities. It provides a stable interface to the current state of analysis, including the `BinaryView`, the current `Function`, and the various IL representations (`lifted_il`, `llil`, `mlil`, `hlil`). [python/workflow.py:43-49](), [python/workflow.py:55-176]()

## Architecture and Data Flow

The following diagram illustrates how the Workflow System bridges high-level analysis requests to specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Analyze this function with WARP'"]
        UIAction["Edit Function Properties -> Workflow"]
    end

    subgraph "Code Entity Space (Workflow Machine)"
        BV["BinaryView"] -- "owns" --> WFM["WorkflowMachine"]
        WFM -- "executes" --> WF["Workflow (e.g. core.function.metaAnalysis)"]
        WF -- "contains" --> ACT["Activity (e.g. analysis.warp.guid)"]
        ACT -- "receives" --> ACX["AnalysisContext"]
        ACX -- "modifies" --> IL["IL Functions (LowLevelILFunction, etc)"]
    end

    UserRequest --> UIAction
    UIAction --> WF
    ACX -.-> |"BNAnalysisContextGetBinaryView"| BV
    ACT -.-> |"BNAnalysisContextInform"| ACX
```
**Sources:** [python/workflow.py:43-189](), [docs/dev/workflows.md:89-94](), [docs/dev/workflows.md:110-113]()

## Analysis Pipeline Integration

Binary Ninja uses standard workflows that plugins typically clone and modify. The most common integration point is the `core.function.metaAnalysis` workflow.

### Standard Function Pipeline
The default function analysis pipeline follows a specific sequence. Plugins like WARP or EFI Resolver insert their activities relative to these core steps.

| Activity Name | Role | Purpose |
| :--- | :--- | :--- |
| `core.function.init` | Start | Initializes function analysis state. |
| `core.function.earlyFunction` | Action | Early heuristics and stack frame setup. |
| `core.function.basicBlockAnalysis` | Action | Discovers basic blocks and control flow. |
| `core.function.llilGeneration` | Action | Lifts machine code to Low Level IL. |
| `core.function.generateMediumLevelIL` | Action | Transforms LLIL to MLIL for data flow. |

**Sources:** [plugins/warp/src/plugin/workflow.rs:398-412](), [docs/dev/workflows.md:21-34]()

### Workflow Modification Example (Rust)
In the WARP plugin, the workflow is modified to insert GUID generation and signature matching application.

```rust
// Clone the standard function meta-analysis workflow
let workflow = Workflow::cloned("core.function.metaAnalysis")?;

// Insert GUID generation after basic recognizers
workflow.activity_after(&guid_activity, "core.function.runFunctionRecognizers")?;

// Insert signature application after MLIL is available
workflow.activity_after(&apply_activity, "core.function.generateMediumLevelIL")?;

workflow.register()?;
```
**Sources:** [plugins/warp/src/plugin/workflow.rs:398-412]()

## Workflow Machine and Execution

The **Workflow Machine** (or Pipeline) is the engine that executes the DAG. It manages state transitions and activity eligibility. [docs/dev/workflows.md:89-94]()

### Activity Eligibility and Continuation
Eligibility determines if an activity should run. Activities can also be configured as "continuations," allowing them to remain on the execution stack and run repeatedly until a condition is met (e.g., iterative data flow resolution). [docs/dev/workflows.md:79-88]()

```mermaid
graph LR
    subgraph "WorkflowMachine Execution Loop"
        Check["Check Eligibility"]
        Exec["Execute Activity Callback"]
        Cont["Is Continuation?"]
        Work["Work Available?"]
        
        Check -- "Eligible" --> Exec
        Exec --> Cont
        Cont -- "Yes" --> Work
        Work -- "Yes" --> Exec
        Work -- "No" --> Check
    end
```
**Sources:** [docs/dev/workflows.md:81-91]()

## Specialized Workflow Plugins

### WARP Signature System
WARP uses the workflow system to automate function identification. It registers activities in both Module and Function workflows:
1.  `analysis.warp.fetcher`: Downloads signatures (Module workflow). [plugins/warp/src/plugin/workflow.rs:414-420]()
2.  `analysis.warp.matcher`: Matches functions against the database (Module workflow). [plugins/warp/src/plugin/workflow.rs:422-430]()
3.  `analysis.warp.guid`: Generates function GUIDs (Function workflow). [plugins/warp/src/plugin/workflow.rs:377-388]()
4.  `analysis.warp.apply`: Applies matched metadata (Function workflow). [plugins/warp/src/plugin/workflow.rs:306-365]()

### Objective-C and Swift
These plugins use specialized workflows to handle language-specific patterns:
*   **Selector Recovery**: Identifying `objc_msgSend` targets and adjusting call types. [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs:1-50]()
*   **Memory Management**: Removing redundant retain/release calls in HLIL. [plugins/workflow_objc/src/activities/remove_memory_management.rs:1-30]()

### Firmware and EFI
The EFI Resolver uses workflows to identify EFI protocols and service table calls, automatically applying types to global pointers discovered during initial analysis. [docs/guide/efiresolver.md:1-20]()

## User and Programmatic Control

### Settings Integration
Workflows are selected via settings:
*   `analysis.workflows.functionWorkflow`: Default workflow for functions. [docs/dev/workflows.md:103-103]()
*   `analysis.workflows.moduleWorkflow`: Default workflow for the module. [docs/dev/workflows.md:104-104]()

Users can override these settings at the **Resource** (BinaryView) or **Function** level. [docs/guide/settings.md:11-15](), [docs/dev/workflows.md:110-113]()

### Manual Triggering
Activities can be triggered manually via `PluginCommand` if they are not set to run automatically. The WARP plugin, for example, registers a command to "Run Matcher" manually. [plugins/warp/src/plugin.rs:153-157]()

**Sources:**
*   [python/workflow.py:1-200]()
*   [docs/dev/workflows.md:1-150]()
*   [plugins/warp/src/plugin/workflow.rs:1-439]()
*   [docs/guide/settings.md:43-70]()
*   [python/scriptingprovider.py:136-160]()

---

# Page: Scripting Integration

# Scripting Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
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
- [downloadprovider.cpp](downloadprovider.cpp)
- [exceptions.cpp](exceptions.cpp)
- [log.cpp](log.cpp)
- [mkdocs.yml](mkdocs.yml)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/bncompleter.py](python/bncompleter.py)
- [python/downloadprovider.py](python/downloadprovider.py)
- [python/log.py](python/log.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [python/websocketprovider.py](python/websocketprovider.py)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)
- [scriptingprovider.cpp](scriptingprovider.cpp)
- [ui/addressindicator.h](ui/addressindicator.h)
- [ui/featuremap.h](ui/featuremap.h)
- [ui/logview.h](ui/logview.h)
- [ui/minigraph.h](ui/minigraph.h)
- [ui/scriptingconsole.h](ui/scriptingconsole.h)
- [ui/xreflist.h](ui/xreflist.h)
- [ui/xrefstate.h](ui/xrefstate.h)
- [websocketprovider.cpp](websocketprovider.cpp)

</details>



This document describes Binary Ninja's scripting provider system, which enables interactive script execution through the scripting console and supports multiple programming languages. It covers the architecture for pluggable scripting providers, the Python scripting provider implementation, the scripting console UI, and the execution environment.

For information about writing plugins that extend Binary Ninja functionality, see [Plugin Architecture](#6.1). For details on managing and installing plugins, see [Plugin Management](#6.2).

## Scripting Provider Architecture

Binary Ninja implements scripting integration through an abstract provider system that allows multiple programming languages to be used interactively. The core architecture consists of two main components: `ScriptingProvider` and `ScriptingInstance`.

### Provider and Instance Model

Title: Scripting Provider System Architecture
```mermaid
graph TB
    subgraph "Provider Layer"
        SP["ScriptingProvider"]
        PSP["PythonScriptingProvider<br/>(name: 'Python')"]
        
        SP --> PSP
    end
    
    subgraph "Instance Layer"
        SI["ScriptingInstance"]
        PSI["PythonScriptingInstance"]
        IT["InterpreterThread"]
        
        SI --> PSI
        PSI --> IT
    end
    
    subgraph "Core API"
        BNProvider["BNScriptingProvider"]
        BNInstance["BNScriptingInstance"]
        Callbacks["BNScriptingInstanceCallbacks<br/>- executeScriptInput<br/>- cancelScriptInput<br/>- setCurrentBinaryView<br/>- setCurrentFunction<br/>- completeInput<br/>- stop"]
    end
    
    SP -.creates.-> SI
    PSP -.creates.-> PSI
    
    SP --> BNProvider
    SI --> BNInstance
    SI --> Callbacks
```

The `ScriptingProvider` class [python/scriptingprovider.py:403-451]() acts as a factory that creates scripting instances. Each provider is registered with a unique name and API version identifier. The `ScriptingInstance` class [python/scriptingprovider.py:136-381]() represents an active interpreter session that can execute code, manage state, and communicate with the UI.

Sources: [python/scriptingprovider.py:136-451](), [binaryninjaapi.cpp:281-284]()

### Callback Interface

Title: ScriptingInstance Callback Flow
```mermaid
graph LR
    subgraph "ScriptingInstance Callbacks"
        ESI["executeScriptInput"]
        CSI["cancelScriptInput"]
        SCBV["setCurrentBinaryView"]
        SCF["setCurrentFunction"]
        SCBB["setCurrentBasicBlock"]
        SCA["setCurrentAddress"]
        SCS["setCurrentSelection"]
        CI["completeInput"]
        Stop["stop"]
    end
    
    subgraph "Core Invocation"
        CoreAPI["Core API<br/>BNExecuteScriptInput<br/>BNCancelScriptInput<br/>etc."]
    end
    
    subgraph "Instance Implementation"
        Perform["perform_* methods<br/>in Python/C++"]
    end
    
    CoreAPI --> ESI
    CoreAPI --> CSI
    CoreAPI --> SCBV
    CoreAPI --> SCF
    CoreAPI --> SCBB
    CoreAPI --> SCA
    CoreAPI --> SCS
    CoreAPI --> CI
    CoreAPI --> Stop
    
    ESI --> Perform
    CSI --> Perform
    SCBV --> Perform
    SCF --> Perform
    SCBB --> Perform
    SCA --> Perform
    SCS --> Perform
    CI --> Perform
    Stop --> Perform
```

The `ScriptingInstance` exposes several callbacks [python/scriptingprovider.py:141-157]() that the core uses to communicate with the interpreter:

| Callback | Purpose |
|----------|---------|
| `executeScriptInput` | Execute code submitted by the user |
| `cancelScriptInput` | Interrupt running script execution |
| `setCurrentBinaryView` | Update the active binary view context |
| `setCurrentFunction` | Update the current function context |
| `setCurrentBasicBlock` | Update the current basic block context |
| `setCurrentAddress` | Update the current address context |
| `setCurrentSelection` | Update the current selection range |
| `completeInput` | Provide autocomplete suggestions |
| `stop` | Shutdown the scripting instance |

Sources: [python/scriptingprovider.py:141-157](), [python/scriptingprovider.py:181-310]()

## Python Scripting Provider Implementation

The `PythonScriptingProvider` [python/scriptingprovider.py:1036-1039]() is the default scripting provider in Binary Ninja, implementing a full Python interpreter with enhanced Binary Ninja-specific features.

### Interpreter Thread Model

Title: Python Interpreter Thread Execution Model
```mermaid
graph TB
    subgraph "Main UI Thread"
        Console["ScriptingConsole"]
        InputWidget["ScriptingConsoleEdit"]
    end
    
    subgraph "Interpreter Thread"
        IT["InterpreterThread"]
        Interp["code.InteractiveConsole"]
        Locals["BlacklistedDict locals"]
        MagicVars["Magic Variables<br/>- bv, current_view<br/>- current_function<br/>- current_addr<br/>- etc."]
        
        IT --> Interp
        IT --> Locals
        Locals --> MagicVars
    end
    
    subgraph "Execution Flow"
        EventWait["event.wait()"]
        UpdateLocals["update_locals()"]
        Execute["interpreter.push(code)"]
        ApplyLocals["apply_locals()"]
        UpdateAnalysis["bv.update_analysis()"]
    end
    
    InputWidget -.submits code.-> IT
    IT --> EventWait
    EventWait --> UpdateLocals
    UpdateLocals --> Execute
    Execute --> ApplyLocals
    ApplyLocals --> UpdateAnalysis
    UpdateAnalysis -.notifies.-> Console
```

The `PythonScriptingInstance` creates an `InterpreterThread` [python/scriptingprovider.py:669-892]() that runs Python code in a separate thread. This design prevents the UI from freezing during long-running scripts while maintaining responsive interaction.

Sources: [python/scriptingprovider.py:666-950]()

### Magic Variables System

Title: Magic Variable Update Mechanism
```mermaid
graph TB
    subgraph "Magic Variable Registration"
        PythonProvider["PythonScriptingProvider.magic_variables<br/>(class dict)"]
        MagicVarDef["MagicVariable dataclass<br/>- get_value: Callable<br/>- set_value: Optional[Callable]<br/>- depends_on: List[str]"]
    end
    
    subgraph "Variable Update Cycle"
        UpdateLocals["InterpreterThread.update_locals()"]
        ClearOld["Delete old magic variable values"]
        GetValue["var.get_value(self.instance)"]
        CacheValue["cached_locals[name] = value"]
        SetLocal["locals[name] = value"]
        ApplyLocals["InterpreterThread.apply_locals()"]
        CompareValues["Compare old vs new value"]
        SetValue["var.set_value(instance, old, new)"]
    end
    
    subgraph "Built-in Helper Functions"
        GetSelectedData["get_selected_data()"]
        WriteAtCursor["write_at_cursor(data)"]
    end
    
    subgraph "Common Magic Variables"
        BV["bv / current_view"]
        Func["current_function"]
        Block["current_block"]
        Addr["current_addr"]
        Selection["current_selection_begin<br/>current_selection_end"]
    end
    
    PythonProvider --> MagicVarDef
    
    UpdateLocals --> ClearOld
    ClearOld --> GetValue
    GetValue --> CacheValue
    GetValue --> SetLocal
    SetLocal --> ApplyLocals
    ApplyLocals --> CompareValues
    CompareValues --> SetValue
    
    MagicVarDef -.defines.-> BV
    MagicVarDef -.defines.-> Func
    MagicVarDef -.defines.-> Block
    MagicVarDef -.defines.-> Addr
    MagicVarDef -.defines.-> Selection
    
    UpdateLocals -.adds to locals.-> GetSelectedData
    UpdateLocals -.adds to locals.-> WriteAtCursor
```

Magic variables are automatically-populated variables that reflect the current UI state. The system uses a `MagicVariable` dataclass [python/scriptingprovider.py:1048-1071]() to define each variable.

The `InterpreterThread.update_locals()` method [python/scriptingprovider.py:828-870]() refreshes all magic variables before code execution. The `InterpreterThread.apply_locals()` method [python/scriptingprovider.py:872-889]() runs after execution to synchronize any changes back to the UI.

In addition to magic variables, the interpreter provides helper functions [python/scriptingprovider.py:724-727]():
- `get_selected_data()`: Returns bytes from current selection.
- `write_at_cursor(data)`: Writes data at current address/selection.

Sources: [python/scriptingprovider.py:747-870](), [python/scriptingprovider.py:1048-1071](), [python/scriptingprovider.py:891-906]()

### Input and Output Handling

Title: Python Output Redirection System
```mermaid
graph TB
    subgraph "Output Redirection"
        SysStdout["sys.stdout"]
        SysStderr["sys.stderr"]
        OutputClass["_PythonScriptingInstanceOutput"]
        WriteMethod["write(data)"]
    end
    
    subgraph "Interpreter Context"
        ThreadLocal["PythonScriptingInstance._interpreter<br/>(threading.local)"]
        CurrentInterpreter["Current InterpreterThread"]
    end
    
    subgraph "Output Routing"
        CheckInterpreter["Has interpreter?"]
        ScriptOutput["instance.output(text)"]
        ScriptError["instance.error(text)"]
        LogOutput["logger.log_info(text)"]
        LogError["logger.log_error(text)"]
    end
    
    SysStdout --> OutputClass
    SysStderr --> OutputClass
    OutputClass --> WriteMethod
    WriteMethod --> ThreadLocal
    ThreadLocal --> CheckInterpreter
    
    CheckInterpreter -->|Yes| ScriptOutput
    CheckInterpreter -->|Yes| ScriptError
    CheckInterpreter -->|No| LogOutput
    CheckInterpreter -->|No| LogError
```

The `_PythonScriptingInstanceOutput` class [python/scriptingprovider.py:453-538]() redirects `sys.stdout` and `sys.stderr` to route output to the appropriate destination. When code runs in the interpreter thread, output goes to the `ScriptingOutputListener` [python/scriptingprovider.py:85-134]().

Sources: [python/scriptingprovider.py:453-577](), [python/scriptingprovider.py:85-134]()

## Execution State Machine

The scripting instance tracks its state using the `ScriptingProviderInputReadyState` enum [python/scriptingprovider.py:53]():

| State | Description |
|-------|-------------|
| `ReadyForScriptExecution` | Ready to accept new code for execution |
| `NotReadyForInput` | Currently executing code, cannot accept input |
| `ReadyForScriptProgramInput` | Script is waiting for user input (e.g., `input()`) |

The `PythonScriptingInstance.perform_execute_script_input()` method [python/scriptingprovider.py:936-961]() uses Python's `code.compile_command()` to determine if input is complete.

Sources: [python/scriptingprovider.py:936-961](), [python/scriptingprovider.py:781-826]()

## Execution Environment Features

### Startup Script

The Python scripting environment automatically executes a `startup.py` file from the user directory [python/scriptingprovider.py:735-746](). The `InterpreterThread.__init__()` method checks for this file and ensures the `binaryninja` module is imported by default.

Sources: [python/scriptingprovider.py:735-746](), [docs/guide/index.md:42-43]()

### Documentation Inspection ("?" Suffix)

The console supports a special documentation inspection feature via the `bninspect()` function [python/scriptingprovider.py:632-681](). When a user ends a single-line command with `?`, the interpreter strips the `?` and retrieves docstrings for the object using the Python `inspect` module.

Sources: [python/scriptingprovider.py:632-681](), [python/scriptingprovider.py:807-811]()

### Script Cancellation

Scripts can be cancelled using the `cancelScriptInput` mechanism. For Python, the `PythonScriptingInstance.perform_cancel_script_input()` method [python/scriptingprovider.py:987-995]() injects a `KeyboardInterrupt` exception into the interpreter thread using `ctypes.pythonapi.PyThreadState_SetAsyncExc()`.

Sources: [python/scriptingprovider.py:987-995]()

### Download and WebSocket Providers

Scripting integration extends to network capabilities via `DownloadProvider` [python/downloadprovider.py:215-243]() and `WebsocketProvider` [python/websocketprovider.py:100-117](). These allow plugins and scripts to perform HTTP requests or maintain socket connections through the core's network stack, which respects global settings for proxies and certificates.

Sources: [python/downloadprovider.py:44-143](), [python/websocketprovider.py:25-89]()

## Headless Scripting

Binary Ninja supports running analysis and scripts without the UI through "headless" mode. This is commonly used for automation and batch processing.

Title: Headless Scripting Data Flow
```mermaid
graph TB
    subgraph "External Script"
        ImportBN["import binaryninja"]
        LoadBV["binaryninja.load(path)"]
        Analyze["bv.update_analysis_and_wait()"]
    end
    
    subgraph "Core Initialization"
        BNInit["BNInitPlugins"]
        LicenseCheck["BNIsLicenseValidated"]
        SetWorkerCount["BNSetWorkerThreadCount"]
    end
    
    ImportBN --> BNInit
    BNInit --> LicenseCheck
    LoadBV --> Analyze
```

In headless mode, the `binaryninja` module must be initialized. Commercial and Ultimate editions support this functionality [docs/getting-started.md:13](). Users can control parallelization using `set_worker_thread_count` and manage licenses programmatically.

Sources: [rust/src/headless.rs:61-178](), [docs/guide/troubleshooting.md:52-53]()

---

# Page: Transform System

# Transform System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flowgraph.cpp](flowgraph.cpp)
- [flowgraphnode.cpp](flowgraphnode.cpp)
- [interaction.cpp](interaction.cpp)
- [python/flowgraph.py](python/flowgraph.py)
- [python/interaction.py](python/interaction.py)
- [python/plugin.py](python/plugin.py)
- [python/transform.py](python/transform.py)
- [python/update.py](python/update.py)
- [transformcontext.cpp](transformcontext.cpp)
- [transformsession.cpp](transformsession.cpp)
- [ui/containerbrowser.h](ui/containerbrowser.h)
- [ui/containeropenrequest.h](ui/containeropenrequest.h)
- [ui/options.h](ui/options.h)
- [ui/passworddialog.h](ui/passworddialog.h)
- [ui/passwordedit.h](ui/passwordedit.h)
- [ui/quicksettings.h](ui/quicksettings.h)
- [ui/settingsview.h](ui/settingsview.h)
- [view/kernelcache/core/transformers/KernelCacheTransforms.cpp](view/kernelcache/core/transformers/KernelCacheTransforms.cpp)
- [view/macho/universaltransform.cpp](view/macho/universaltransform.cpp)
- [view/macho/universaltransform.h](view/macho/universaltransform.h)
- [view/macho/universalview.cpp](view/macho/universalview.cpp)
- [view/macho/universalview.h](view/macho/universalview.h)

</details>



The Transform System provides a plugin architecture for encoding, decoding, and extracting data within Binary Ninja. It supports two primary use cases: **simple data transformations** (encoding/decoding operations like base64, hex, encryption) and **container extraction** (multi-file extraction from archives with hierarchical context management). Transforms can be registered by plugins to extend Binary Ninja's data processing capabilities.

## Architecture Overview

The Transform System consists of four major components: Transform registration and discovery, parameter management, context-aware extraction with tree structures, and session management for multi-file operations.

### Core Component Relationships
This diagram bridges the Natural Language concepts to the C++ and Python implementation entities.

```mermaid
graph TB
    subgraph "Registry & Discovery"
        TransformMeta["_TransformMetaClass<br/>(python/transform.py)"]
        BNGetTransformTypeList["BNGetTransformTypeList<br/>(core)"]
    end
    
    subgraph "Data Transformation"
        Transform["Transform Class<br/>(python/transform.py:108)"]
        TransformParam["TransformParameter<br/>(python/transform.py:80)"]
        BNTransform["BNTransform Handle<br/>(core)"]
    end
    
    subgraph "Container Extraction"
        TransformContext["TransformContext<br/>(python/transform.py:460)"]
        TransformSession["TransformSession<br/>(python/transform.py:673)"]
        ContainerBrowser["ContainerBrowser UI<br/>(ui/containerbrowser.h:78)"]
    end
    
    TransformMeta --> BNGetTransformTypeList
    TransformMeta --> Transform
    Transform --> BNTransform
    Transform --> TransformParam
    TransformSession --> TransformContext
    ContainerBrowser --> TransformSession
```
**Sources:** [python/transform.py:39-77](), [python/transform.py:80-107](), [python/transform.py:108-458](), [python/transform.py:460-671](), [python/transform.py:673-1220](), [ui/containerbrowser.h:78-129]()

## Transform Types and Capabilities

Transforms are categorized by type and capabilities that determine their behavior and integration points.

| Transform Type | Description | Capabilities |
|----------------|-------------|--------------|
| `InvertingTransform` | Reversible operations where decode inverts encode | `CanEncode`, `CanDecode` |
| `EncryptionTransform` | Encryption/decryption operations | `CanEncode`, `CanDecode` |
| `TextEncodingTransform` | Text format conversions | `CanEncode`, `CanDecode` |
| `HashingTransform` | One-way hash functions | `CanEncode` only |
| `ContainerTransform` | Container/archive extraction | `SupportsDetection`, `SupportsContext` |

The `TransformCapabilities` enum defines available capabilities:
* `TransformCanEncode`: Transform can encode data [python/transform.py:36]().
* `TransformCanDecode`: Transform can decode data [python/transform.py:36]().
* `TransformSupportsDetection`: Transform can automatically detect if it applies to data [python/transform.py:36]().
* `TransformSupportsContext`: Transform supports context-aware multi-file extraction [python/transform.py:36]().

**Sources:** [python/transform.py:35-37](), [python/transform.py:127-134]()

## Data Transformation Pipeline

Simple encode/decode operations process data through the `encode()` and `decode()` methods. The system handles parameter validation, ensuring that all input parameters match the defined `TransformParameter` list.

### Implementation Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Data["DataBuffer/bytes"]
        Params["Dict[str, DataBuffer]"]
    end

    subgraph "Execution"
        PerformEncode["perform_encode()<br/>(python/transform.py:283)"]
        PerformDecode["perform_decode()<br/>(python/transform.py:293)"]
    end

    subgraph "Core Callback Bridge"
        BNCustomTransform["BNCustomTransform Struct<br/>(python/transform.py:139)"]
        DecodeCB["_decode callback<br/>(python/transform.py:143)"]
    end

    Data --> PerformEncode
    Params --> PerformEncode
    PerformEncode --> BNCustomTransform
    BNCustomTransform --> DecodeCB
```

### Parameter Validation
Transform parameters must be `bytes`, `bytearray`, `str`, or `DataBuffer`. The Python API validates these types in `_convert_params` [python/transform.py:255-279](). If a parameter is provided that is not in the transform's registered list, a `ValueError` is raised [python/transform.py:262-263]().

**Sources:** [python/transform.py:137-172](), [python/transform.py:255-279](), [python/transform.py:283-294]()

## Container Extraction and Context Trees

Container transforms enable multi-file extraction from archives (like ZIP or IMG4) with support for nested containers and hierarchical state.

### TransformContext State Machine
A `TransformContext` represents a node in the extraction tree. It tracks:
* **Input Data**: The raw data to be transformed [python/transform.py:503]().
* **Available Files**: A list of files found within the container (Discovery phase) [python/transform.py:539]().
* **Requested Files**: The subset of files selected for extraction [python/transform.py:557]().

### Extraction Workflow
1. **Discovery**: The transform identifies the container format and populates `available_files` via `set_available_files()` [python/transform.py:548]().
2. **Selection**: The user or script selects files via `set_requested_files()` [python/transform.py:566]().
3. **Extraction**: The transform processes the requested files and creates child contexts using `create_child()` [python/transform.py:612]().

**Sources:** [python/transform.py:460-671](), [view/kernelcache/core/transformers/KernelCacheTransforms.cpp:16-94]()

## Transform Session Management

The `TransformSession` class manages the complete lifecycle of container extraction. It handles state transitions and provides access to the final `BinaryView` once extraction is complete.

### Session Lifecycle
* **Initialization**: Created with a path or `BinaryView` [python/transform.py:688]().
* **Processing**: The `process()` method runs the transformation pipeline [python/transform.py:734](). It returns `True` if extraction is finished and `False` if further input (like a password or file selection) is required [python/transform.py:741]().
* **View Access**: Once complete, the `current_view` property returns a `BinaryView` of the extracted data [python/transform.py:726]().

**Sources:** [python/transform.py:673-1220]()

## UI Integration: The Container Browser

The `ContainerBrowser` is a Qt-based dialog (`QDialog`) that provides a visual interface for navigating container hierarchies.

### Key UI Components
* **ContainerTreeModel**: A `QAbstractItemModel` that represents the `TransformContext` tree in the UI [ui/containerbrowser.h:20]().
* **Preview Pane**: Shows a hex dump or metadata preview of the selected item [ui/containerbrowser.h:88]().
* **Password Prompt**: Handles encrypted containers by prompting the user for credentials [ui/containerbrowser.h:108]().

### Extraction Interaction
The browser uses `TransformSession` to drive the extraction. When a user selects a node, `extractItem` is called, which may trigger further `TransformSession::process()` calls [ui/containerbrowser.h:107]().

**Sources:** [ui/containerbrowser.h:1-130](), [ui/options.h:28-71]()

## Example: IMG4 Container Transform
The `IMG4PayloadTransform` in the KernelCache plugin demonstrates a complex container transform. It supports detection and context-aware decoding.

* **Detection**: `CanDecode` checks for the "IM4P" or "IMG4" magic bytes [view/kernelcache/core/transformers/KernelCacheTransforms.cpp:165-170]().
* **Context Decoding**: `DecodeWithContext` extracts the payload and synthesizes a filename from the payload type and version [view/kernelcache/core/transformers/KernelCacheTransforms.cpp:61-94]().
* **Child Creation**: It uses `context->SetChild()` to pass the extracted buffer back to the system [view/kernelcache/core/transformers/KernelCacheTransforms.cpp:91]().

**Sources:** [view/kernelcache/core/transformers/KernelCacheTransforms.cpp:16-170]()

## Interaction and Input
Transforms often require user input (passwords, keys, or file paths). This is handled via the `InteractionHandler` system.

* **GetTextLineInput**: Used for passwords or simple keys [python/interaction.py:77-115]().
* **GetOpenFileNameInput**: Used if a transform requires an external file (e.g., a detached signature) [interaction.cpp:185-189]().
* **FormInputField**: Defines the schema for these inputs [interaction.cpp:9-123]().

**Sources:** [python/interaction.py:77-115](), [interaction.cpp:9-206]()

---

# Page: Example: WARP Signature System

# Example: WARP Signature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev/annotation.md](docs/dev/annotation.md)
- [docs/guide/warp.md](docs/guide/warp.md)
- [docs/img/warp/commit_dialog.png](docs/img/warp/commit_dialog.png)
- [docs/img/warp/fetch_dialog.png](docs/img/warp/fetch_dialog.png)
- [docs/img/warp/processor_dialog.png](docs/img/warp/processor_dialog.png)
- [docs/img/warp/report_dialog.png](docs/img/warp/report_dialog.png)
- [plugins/warp/CMakeLists.txt](plugins/warp/CMakeLists.txt)
- [plugins/warp/Cargo.toml](plugins/warp/Cargo.toml)
- [plugins/warp/api/python/warp.py](plugins/warp/api/python/warp.py)
- [plugins/warp/api/warp.cpp](plugins/warp/api/warp.cpp)
- [plugins/warp/api/warp.h](plugins/warp/api/warp.h)
- [plugins/warp/api/warpcore.h](plugins/warp/api/warpcore.h)
- [plugins/warp/benches/convert.rs](plugins/warp/benches/convert.rs)
- [plugins/warp/benches/function.rs](plugins/warp/benches/function.rs)
- [plugins/warp/benches/guid.rs](plugins/warp/benches/guid.rs)
- [plugins/warp/build.rs](plugins/warp/build.rs)
- [plugins/warp/examples/create_signatures.py](plugins/warp/examples/create_signatures.py)
- [plugins/warp/examples/create_signatures_advanced.py](plugins/warp/examples/create_signatures_advanced.py)
- [plugins/warp/src/cache.rs](plugins/warp/src/cache.rs)
- [plugins/warp/src/cache/function.rs](plugins/warp/src/cache/function.rs)
- [plugins/warp/src/cache/guid.rs](plugins/warp/src/cache/guid.rs)
- [plugins/warp/src/container.rs](plugins/warp/src/container.rs)
- [plugins/warp/src/container/network.rs](plugins/warp/src/container/network.rs)
- [plugins/warp/src/container/network/client.rs](plugins/warp/src/container/network/client.rs)
- [plugins/warp/src/convert.rs](plugins/warp/src/convert.rs)
- [plugins/warp/src/lib.rs](plugins/warp/src/lib.rs)
- [plugins/warp/src/matcher.rs](plugins/warp/src/matcher.rs)
- [plugins/warp/src/plugin.rs](plugins/warp/src/plugin.rs)
- [plugins/warp/src/plugin/ffi.rs](plugins/warp/src/plugin/ffi.rs)
- [plugins/warp/src/plugin/ffi/container.rs](plugins/warp/src/plugin/ffi/container.rs)
- [plugins/warp/src/plugin/ffi/function.rs](plugins/warp/src/plugin/ffi/function.rs)
- [plugins/warp/src/plugin/function.rs](plugins/warp/src/plugin/function.rs)
- [plugins/warp/src/plugin/render_layer.rs](plugins/warp/src/plugin/render_layer.rs)
- [plugins/warp/src/plugin/settings.rs](plugins/warp/src/plugin/settings.rs)
- [plugins/warp/src/plugin/workflow.rs](plugins/warp/src/plugin/workflow.rs)
- [plugins/warp/src/processor.rs](plugins/warp/src/processor.rs)
- [plugins/warp/ui/containers.cpp](plugins/warp/ui/containers.cpp)
- [plugins/warp/ui/containers.h](plugins/warp/ui/containers.h)
- [plugins/warp/ui/matched.cpp](plugins/warp/ui/matched.cpp)
- [plugins/warp/ui/matches.cpp](plugins/warp/ui/matches.cpp)
- [plugins/warp/ui/matches.h](plugins/warp/ui/matches.h)
- [plugins/warp/ui/plugin.cpp](plugins/warp/ui/plugin.cpp)
- [plugins/warp/ui/plugin.h](plugins/warp/ui/plugin.h)
- [plugins/warp/ui/shared/fetchdialog.cpp](plugins/warp/ui/shared/fetchdialog.cpp)
- [plugins/warp/ui/shared/fetchdialog.h](plugins/warp/ui/shared/fetchdialog.h)
- [plugins/warp/ui/shared/fetcher.cpp](plugins/warp/ui/shared/fetcher.cpp)
- [plugins/warp/ui/shared/fetcher.h](plugins/warp/ui/shared/fetcher.h)
- [plugins/warp/ui/shared/function.h](plugins/warp/ui/shared/function.h)
- [plugins/warp/ui/shared/misc.cpp](plugins/warp/ui/shared/misc.cpp)
- [plugins/warp/ui/shared/misc.h](plugins/warp/ui/shared/misc.h)

</details>



The WARP (Wide-ranging Architecture Pattern Recognition) signature system is a comprehensive plugin that demonstrates Binary Ninja's workflow integration, caching mechanisms, and multi-language API usage. WARP identifies functions across different binaries by computing stable function signatures (GUIDs) and matching them against signature databases. This page provides an in-depth technical walkthrough of WARP's implementation as a reference for plugin developers.

For information about the general workflow system that WARP extends, see [Workflow System](6.4). For plugin architecture concepts, see [Plugin Architecture](6.1).

## System Overview

WARP operates through three main subsystems:

1.  **GUID Generation**: Computes stable function identifiers based on instruction bytes with relocatable address masking.
2.  **Function Matching**: Matches analyzed functions against signature containers using GUIDs and constraints.
3.  **Metadata Application**: Applies matched function information (types, symbols, comments, variables) to Binary Ninja functions.

The system is implemented primarily in Rust using Binary Ninja's Rust API bindings, with FFI exports for C++ integration. The plugin integrates directly into Binary Ninja's analysis pipeline through workflow activities.

**Sources:** [plugins/warp/src/lib.rs:1-180](), [plugins/warp/src/plugin.rs:1-184]()

## Core Data Structures

### Function Signatures

The `Function` type represents a complete function signature in WARP:

```rust
pub struct Function {
    pub guid: FunctionGUID,           // Stable function identifier
    pub symbol: Symbol,                // Function symbol information
    pub constraints: HashSet<Constraint>, // Relationships to other functions
    pub ty: Option<Type>,             // Function type (if user-defined)
    pub comments: Vec<FunctionComment>, // Function comments
    pub variables: Vec<FunctionVariable>, // Variable annotations
}
```

**Sources:** [plugins/warp/src/lib.rs:125-162]()

### GUIDs and Constraints

**GUID Types**:
*   `FunctionGUID`: UUID derived from all basic block GUIDs in a function. [plugins/warp/src/lib.rs:176-187]()
*   `BasicBlockGUID`: UUID derived from masked instruction bytes in a basic block. [plugins/warp/src/lib.rs:189-252]()
*   `ConstraintGUID`: UUID identifying a constraint relationship (function, symbol, or type). [plugins/warp/src/lib.rs:27-28]()

**Constraint Types**:
Constraints represent relationships between functions, such as call sites or adjacency in memory. They are computed and cached to improve matching accuracy.

**Sources:** [plugins/warp/src/cache/guid.rs:1-81](), [plugins/warp/src/lib.rs:135-135]()

### Container Abstraction

The `Container` trait provides a storage abstraction for signature data. Implementations include:
*   `DiskContainer`: Loads `.warp` files from disk directories. [plugins/warp/src/plugin.rs:31-41]()
*   `NetworkContainer`: Fetches signatures from a remote WARP server with local caching. [plugins/warp/src/container/network.rs:30-55]()

**Sources:** [plugins/warp/src/container/network.rs:1-255](), [plugins/warp/src/plugin.rs:47-108]()

## Architecture Overview

Title: WARP System Architecture
```mermaid
graph TB
    subgraph "Analysis Pipeline Integration"
        BNAnalysis["Binary Ninja Analysis"]
        GUIDActivity["GUID Activity<br/>analysis.warp.guid"]
        ApplyActivity["Apply Activity<br/>analysis.warp.apply"]
        MatcherActivity["Matcher Activity<br/>analysis.warp.matcher"]
    end
    
    subgraph "GUID Generation"
        FuncGUID["function_guid()<br/>lib.rs:176-187"]
        BBGUID["basic_block_guid()<br/>lib.rs:189-252"]
        RelocRegions["relocatable_regions()<br/>lib.rs:420-444"]
    end
    
    subgraph "Matching System"
        Matcher["Matcher<br/>matcher.rs:24-31"]
        FunctionSet["FunctionSet<br/>workflow.rs:69-125"]
        MatchAlgo["match_function_from_constraints()<br/>matcher.rs:33-99"]
    end
    
    subgraph "Container System"
        DiskContainer["DiskContainer<br/>plugin.rs:31-41"]
        NetworkContainer["NetworkContainer<br/>container/network.rs"]
    end
    
    subgraph "Caching Layer"
        GUIDCache["GUID Cache<br/>cache/guid.rs"]
        ViewID["ViewID<br/>cache.rs:23-33"]
        FunctionID["FunctionID<br/>cache.rs:48-59"]
    end
    
    subgraph "Plugin Commands"
        RunMatcherCmd["RunMatcher<br/>workflow.rs:33-63"]
        LoadCmd["LoadSignatureFile"]
    end
    
    BNAnalysis --> GUIDActivity
    GUIDActivity --> FuncGUID
    FuncGUID --> BBGUID
    BBGUID --> RelocRegions
    
    BNAnalysis --> MatcherActivity
    MatcherActivity --> FunctionSet
    FunctionSet --> Matcher
    Matcher --> MatchAlgo
    
    MatcherActivity --> DiskContainer
    MatcherActivity --> NetworkContainer
    
    GUIDActivity --> GUIDCache
    GUIDCache -.uses.-> ViewID
    GUIDCache -.uses.-> FunctionID
    
    BNAnalysis --> ApplyActivity
    
    RunMatcherCmd --> MatcherActivity
```

**Sources:** [plugins/warp/src/plugin/workflow.rs:31-125](), [plugins/warp/src/matcher.rs:24-99](), [plugins/warp/src/lib.rs:176-252](), [plugins/warp/src/cache.rs:23-59]()

## GUID Generation Process

### Instruction-Level Masking

WARP computes stable GUIDs by masking instructions that contain relocatable addresses. This allows the same function to have identical GUIDs across different load addresses or binaries.

Title: GUID Generation Algorithm
```mermaid
graph TD
    Start["Function Analysis"] --> GetBBs["Get Basic Blocks<br/>sorted_basic_blocks()"]
    GetBBs --> IterBB["For Each Basic Block"]
    IterBB --> ReadInstr["Read Instruction Bytes"]
    
    ReadInstr --> CheckReloc{"Is Relocatable?<br/>relocatable_regions()"}
    CheckReloc -->|Yes| MaskInstr["Mask Instruction<br/>fill with 0x00"]
    CheckReloc -->|No| KeepInstr["Keep Original Bytes"]
    
    MaskInstr --> AddBytes["Add to BB Bytes"]
    KeepInstr --> AddBytes
    AddBytes --> NextInstr{"More Instructions?"}
    
    NextInstr -->|Yes| ReadInstr
    NextInstr -->|No| HashBB["Hash BB Bytes<br/>BasicBlockGUID"]
    
    HashBB --> NextBB{"More Basic Blocks?"}
    NextBB -->|Yes| IterBB
    NextBB -->|No| CombineGUIDs["Combine BB GUIDs<br/>FunctionGUID"]
    
    CombineGUIDs --> End["Return FunctionGUID"]
```

**Sources:** [plugins/warp/src/lib.rs:176-252](), [plugins/warp/src/lib.rs:420-444]()

### Relocatable Region Detection

The `relocatable_regions()` function determines which address ranges contain relocatable code/data. Instructions containing addresses within these regions (or within `ADDRESS_RELOCATION_THRESHOLD` = 0x10000 bytes) are considered variant and masked.

**Sources:** [plugins/warp/src/lib.rs:43-44](), [plugins/warp/src/lib.rs:420-444]()

## Workflow Integration

WARP integrates into Binary Ninja's analysis pipeline through specific workflow activities. The `GUID_ACTIVITY_NAME` ("analysis.warp.guid") is responsible for generating and caching GUIDs for every function during analysis.

**Sources:** [plugins/warp/src/plugin/workflow.rs:31-31](), [plugins/warp/src/plugin/workflow.rs:96-112]()

### Matcher Implementation

The `RunMatcher` command triggers the signature matching process. It initializes a `FunctionSet` from the current view and uses a `Matcher` to identify corresponding functions in the containers.

```rust
pub fn run_matcher(view: &BinaryView) {
    let _ = get_warp_tag_type(view);
    let matcher_settings = MatcherSettings::from_settings(&view_settings, &mut query_opts);
    let matcher = Matcher::new(matcher_settings);

    let Some(function_set) = FunctionSet::from_view(view) else {
        return;
    };
    // ... matching logic ...
}
```

**Sources:** [plugins/warp/src/plugin/workflow.rs:127-164](), [plugins/warp/src/matcher.rs:24-32]()

### Disambiguation Strategy

When multiple signature matches exist for a single GUID, the matcher uses `match_function_from_constraints` to select the best candidate by intersecting the observed constraints with the signature's constraints.

**Sources:** [plugins/warp/src/matcher.rs:33-99]()

## Container System

### Network Container and Fetching

The `NetworkContainer` manages interaction with remote WARP servers. It handles authentication via API keys and maintains a local `DiskContainer` as a cache.

```rust
pub struct NetworkContainer {
    client: NetworkClient,
    cache: RwLock<DiskContainer>,
    cache_path: PathBuf,
    known_targets: DashMap<Target, Option<NetworkTargetId>>,
    // ...
}
```

**Sources:** [plugins/warp/src/container/network.rs:30-55](), [plugins/warp/src/plugin.rs:47-108]()

## Caching Strategy

WARP employs a multi-layer caching strategy to avoid redundant IL generation and network requests.

| Cache Entity | Key | Purpose |
| :--- | :--- | :--- |
| `ViewID` | `original_image_base` + `session_id` | Unique identifier for a BinaryView session. |
| `FunctionID` | `start` + `lowest_address` + `highest_address` | Unique identifier for a function within a view. |
| `FunctionGUID` | Metadata `warp_function_guid` | Persistent stable identifier for a function. |

**Sources:** [plugins/warp/src/cache.rs:23-59](), [plugins/warp/src/lib.rs:131-131]()

## UI Integration

The WARP UI is implemented in C++ and provides a sidebar widget with three primary panes:
1.  **Current Function**: Shows information and potential matches for the currently selected function.
2.  **Matched Functions**: Lists all functions in the binary that have been successfully identified.
3.  **Containers**: Manages active signature sources (Disk and Network).

**Sources:** [plugins/warp/ui/plugin.cpp:68-171]()

### Render Layer

The `HighlightRenderLayer` provides visual feedback in the disassembly view by highlighting instructions that are variant or blacklisted, indicating how they contribute to the GUID.

**Sources:** [plugins/warp/src/plugin.rs:8-8](), [plugins/warp/src/plugin.rs:129-130]()

## Key Takeaways for Plugin Developers

*   **Workflow Integration**: Use `Activity` and `WorkflowBuilder` to insert analysis steps into the core pipeline. [plugins/warp/src/plugin/workflow.rs:18-18]()
*   **Stable Identifiers**: Implement masking of relocatable addresses to create signatures that are invariant across rebases. [plugins/warp/src/lib.rs:189-252]()
*   **Caching**: Leverage `ObjectDestructor` to manage the lifecycle of in-memory caches associated with `BinaryView` objects. [plugins/warp/src/cache.rs:17-80]()
*   **Cross-Language Patterns**: Use Rust for heavy analysis logic and C++ for UI components, bridged by FFI. [plugins/warp/src/plugin/ffi.rs:1-16]()

---

# Page: Language API Reference

# Language API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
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

</details>



This document provides a detailed reference for Binary Ninja's multi-language API architecture and the specific patterns used in Python, Rust, and C++ bindings. It serves as a guide for developers working with Binary Ninja's API in any of these languages, explaining common concepts, language-specific idioms, and how the different layers interact with the core engine.

For information about creating plugins and extending Binary Ninja, see [Plugin and Extension System](#6). For details about specific analysis components, see [Core Analysis Engine](#2) and [Intermediate Language System](#3).

## Multi-Language Architecture

Binary Ninja provides three language bindings that all interface with the same C++ core engine through a stable C FFI boundary. This architecture enables consistent functionality across languages while allowing each to provide idiomatic APIs.

### Language Binding Layers

```mermaid
graph TB
    subgraph "Python Layer"
        PyModule["binaryninja module"]
        PyBV["binaryview.py: BinaryView"]
        PyFunc["function.py: Function"]
        PyTypes["types.py: Type, Structure, etc"]
        PyLLIL["lowlevelil.py: LowLevelILFunction"]
        PyMLIL["mediumlevelil.py: MediumLevelILFunction"]
        PyHLIL["highlevelil.py: HighLevelILFunction"]
    end
    
    subgraph "Rust Layer"
        RustCrate["binaryninja crate"]
        RustBV["binary_view.rs: BinaryView"]
        RustFunc["function.rs: Function"]
        RustTypes["types.rs: Type, Structure, etc"]
        RustSys["binaryninjacore-sys"]
    end
    
    subgraph "C++ Layer"
        CppAPI["BinaryNinja namespace"]
        CppBV["binaryview.cpp: BinaryView class"]
        CppFunc["function.cpp: Function class"]
        CppTypes["type.cpp: Type, Structure, etc"]
        CppRef["binaryninjaapi.h: Ref<T> template"]
    end
    
    subgraph "C FFI Boundary"
        CoreHeader["binaryninjacore.h"]
        BNBinaryView["BNBinaryView*"]
        BNFunction["BNFunction*"]
        BNType["BNType*"]
        Callbacks["Callback structs"]
    end
    
    subgraph "Core Engine"
        CoreLib["binaryninjacore.so/dll"]
        CoreImpl["C++ Implementation"]
    end
    
    PyModule --> PyBV
    PyModule --> PyFunc
    PyModule --> PyTypes
    PyFunc --> PyLLIL
    PyFunc --> PyMLIL
    PyFunc --> PyHLIL
    
    RustCrate --> RustBV
    RustCrate --> RustFunc
    RustCrate --> RustTypes
    RustSys --> RustCrate
    
    CppAPI --> CppBV
    CppAPI --> CppFunc
    CppAPI --> CppTypes
    CppRef -.manages lifetime.-> CppBV
    CppRef -.manages lifetime.-> CppFunc
    
    PyBV -.ctypes.-> CoreHeader
    PyFunc -.ctypes.-> CoreHeader
    PyTypes -.ctypes.-> CoreHeader
    
    RustSys -.bindgen.-> CoreHeader
    RustBV --> RustSys
    
    CppBV --> CoreHeader
    CppFunc --> CoreHeader
    CppTypes --> CoreHeader
    
    CoreHeader --> BNBinaryView
    CoreHeader --> BNFunction
    CoreHeader --> BNType
    CoreHeader --> Callbacks
    
    BNBinaryView --> CoreLib
    BNFunction --> CoreLib
    BNType --> CoreLib
    Callbacks --> CoreLib
    
    CoreLib --> CoreImpl
```

**Sources:** [binaryninjaapi.h:1-100](), [binaryninjacore.h:1-100](), [python/__init__.py:1-100](), [rust/src/lib.rs:1-100]()

## Common Concepts

### Reference Counting

All three language bindings use reference counting to manage object lifetimes. The core engine maintains counts for objects exposed through the FFI boundary.

- **C++**: Implements reference counting via `Ref<T>` [binaryninjaapi.h:243-260]() and `CoreRefCountObject` [binaryninjaapi.h:133-150]().
- **Python**: Wraps handles and calls `BNFree...` functions (e.g., `BNFreeBinaryView`) during garbage collection [python/binaryview.py:1000-1050]().
- **Rust**: Uses the `Ref<T>` wrapper and `RefCountable` trait to interface with `BNNew...Reference` and `BNFree...` functions [rust/src/rc.rs:1-100]().

**Sources:** [binaryninjaapi.h:107-196](), [binaryninjacore.h:37-48](), [python/binaryview.py:1000-1050]()

### Opaque Handle Pattern

The C FFI boundary uses opaque pointers (handles) to hide implementation details. For example, `BNBinaryView` [binaryninjacore.h:237-355]() and `BNFunction` are used across all bindings to refer to core analysis objects.

### Callback Mechanisms

Bidirectional communication is handled via callback structures. For instance, `BNBinaryDataNotification` [binaryview.cpp:41-480]() allows the core to notify language wrappers of data changes or analysis events.

**Sources:** [binaryninjacore.h:365-500](), [binaryview.cpp:41-100]()

## Python API

The Python API uses `ctypes` to interface with `_binaryninjacore`. It provides a high-level, "Pythonic" interface to the analysis engine. For details, see [Python API](#7.1).

### Module Structure
The `binaryninja` package exports major analysis classes:
- `BinaryView`: Data access and view management [python/binaryview.py:667-800]().
- `Function`: Function-level analysis and IL access [python/function.py:186-250]().
- `Type`: The type system representation [python/types.py:1-100]().

### Handle Lifecycle Management
Python wrappers store core handles (e.g., `self.handle`) and decrement reference counts in `__del__` methods [python/function.py:108-110]().

**Sources:** [python/__init__.py:29-86](), [python/binaryview.py:667-800](), [python/function.py:186-250]()

## Rust API

The Rust API provides safe abstractions using the `binaryninja` crate and low-level bindings in `binaryninjacore-sys`. For details, see [Rust API](#7.2).

### RefCountable Trait
Rust objects implement `RefCountable` to manage `BN*` handles. This ensures that `Ref<T>` correctly increments and decrements core reference counts [rust/src/rc.rs:1-100]().

### Safety and Types
The Rust API maps core types like `BNType` to safe `Type` structs [rust/src/types.rs:83-100](). It uses `Conf<T>` to represent `BNConfidence` [rust/src/types.rs:45]().

**Sources:** [rust/src/lib.rs:1-100](), [rust/src/rc.rs:1-100](), [rust/src/types.rs:1-100]()

## C++ API

The C++ API is a thin, performant wrapper around the C core. For details, see [C++ API](#7.3).

### Ref<T> Smart Pointer
The `Ref<T>` template [binaryninjaapi.h:243-367]() is the primary way to manage lifetimes in C++. It automatically calls `AddRef` and `Release` on objects inheriting from `RefCountObject` [binaryninjaapi.h:110-127]().

### API Classes
- `BinaryView`: Defined in `binaryninjaapi.h` and implemented in `binaryview.cpp`.
- `Function`: Defined in `binaryninjaapi.h` and implemented in `function.cpp`.
- `Type`: Defined in `binaryninjaapi.h` and implemented in `type.cpp`.

**Sources:** [binaryninjaapi.h:243-367](), [binaryview.cpp:1-100](), [function.cpp:1-100](), [type.cpp:1-100]()

## API Correspondence Table

| Operation | Python | Rust | C++ |
|-----------|--------|------|-----|
| Load binary | `binaryninja.load(path)` [python/__init__.py:106]() | `binaryninja::load(path)` [rust/src/lib.rs:116]() | `BinaryView::Load(path)` |
| Get function | `bv.get_function_at(addr)` | `bv.function_at(addr)` | `bv->GetFunctionAt(addr)` |
| Reference counting | `BNFree...` in `__del__` | `RefCountable` / `Drop` | `Ref<T>` template |
| Handle type | `ctypes.POINTER(core.BNBinaryView)` | `*mut BNBinaryView` | `BNBinaryView*` |

## Language Selection Guidelines

- **Python**: Best for scripting, rapid prototyping, and UI plugins.
- **Rust**: Best for high-performance, memory-safe plugins and analysis tools.
- **C++**: Best for core extensions, architecture plugins, and performance-critical tasks.

## Cross-Language Interoperability

All bindings share the same underlying core objects. A `BNBinaryView*` handle created in Python is the same entity when passed to a C++ plugin.

```mermaid
graph LR
    subgraph "Language Entity Space"
        PyObj["Python: Function Object"]
        RustObj["Rust: Function Struct"]
        CppObj["C++: Function Class"]
    end

    subgraph "Code Entity Space"
        CoreHandle["binaryninjacore.h: BNFunction*"]
        CoreImpl["function.cpp: BinaryNinja::Function"]
    end

    PyObj -- "self.handle" --> CoreHandle
    RustObj -- "self.handle" --> CoreHandle
    CppObj -- "m_object" --> CoreHandle
    CoreHandle -- "Internal Pointer" --> CoreImpl
```

**Sources:** [binaryninjaapi.h:186-190](), [python/function.py:111](), [rust/src/function.rs:1-100]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [cmake/PythonBindings.cmake](cmake/PythonBindings.cmake)
- [demangle.cpp](demangle.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [plugins/warp/api/CMakeLists.txt](plugins/warp/api/CMakeLists.txt)
- [plugins/warp/api/python/CMakeLists.txt](plugins/warp/api/python/CMakeLists.txt)
- [plugins/warp/ui/CMakeLists.txt](plugins/warp/ui/CMakeLists.txt)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/databuffer.py](python/databuffer.py)
- [python/demangle.py](python/demangle.py)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/angr_plugin.py](python/examples/angr_plugin.py)
- [python/examples/arch_hook.py](python/examples/arch_hook.py)
- [python/examples/bin_info.py](python/examples/bin_info.py)
- [python/examples/breakpoint.py](python/examples/breakpoint.py)
- [python/examples/export_svg.py](python/examples/export_svg.py)
- [python/examples/instruction_iterator.py](python/examples/instruction_iterator.py)
- [python/examples/jump_table.py](python/examples/jump_table.py)
- [python/examples/nds.py](python/examples/nds.py)
- [python/examples/nsf.py](python/examples/nsf.py)
- [python/examples/print_syscalls.py](python/examples/print_syscalls.py)
- [python/examples/version_switcher.py](python/examples/version_switcher.py)
- [python/function.py](python/function.py)
- [python/generator.cpp](python/generator.cpp)
- [python/metadata.py](python/metadata.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [scripts/install_api.py](scripts/install_api.py)
- [scripts/linux-setup.sh](scripts/linux-setup.sh)
- [type.cpp](type.cpp)
- [view/kernelcache/api/python/CMakeLists.txt](view/kernelcache/api/python/CMakeLists.txt)
- [view/sharedcache/api/python/CMakeLists.txt](view/sharedcache/api/python/CMakeLists.txt)

</details>



The Python API provides the primary scripting and plugin development interface for Binary Ninja. It wraps the core C API through `ctypes` bindings, exposing analysis functionality, binary manipulation, and UI integration capabilities. This API serves both interactive scripting in the console and standalone headless automation.

## Architecture Overview

```mermaid
graph TB
    subgraph "Python API Layer"
        PyModule["binaryninja Module<br/>python/__init__.py"]
        PyBinaryView["binaryview.py<br/>BinaryView class"]
        PyFunction["function.py<br/>Function class"]
        PyTypes["types.py<br/>Type System"]
        PyIL["IL Modules<br/>lowlevelil.py, mediumlevelil.py, highlevelil.py"]
        PyArch["architecture.py<br/>Architecture class"]
    end
    
    subgraph "Binding Layer"
        CoreModule["_binaryninjacore<br/>ctypes bindings"]
        RefCounting["Reference Management<br/>BNNew*Reference / BNFree*"]
    end
    
    subgraph "Core C API"
        BNCoreAPI["binaryninjacore.h<br/>BN* functions"]
        BNStructs["BN* structs"]
    end
    
    PyModule --> PyBinaryView & PyFunction & PyTypes & PyIL & PyArch
    PyBinaryView --> CoreModule
    PyFunction --> CoreModule
    PyIL --> CoreModule
    
    CoreModule --> BNCoreAPI
    BNCoreAPI --> BNStructs
    
    style CoreModule fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PyModule fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Python API Architecture**: The Python API consists of high-level Python classes that wrap core C API functionality. The `_binaryninjacore` module provides direct bindings to C functions via `ctypes`, while Python classes manage object lifecycles and provide Pythonic interfaces.

Sources: [python/__init__.py:30-86](), [python/binaryview.py:42-84](), [binaryninjacore.h:37-48]()

## Core Module Structure

The Python API is organized into specialized modules, each wrapping a major subsystem:

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `binaryview` | `BinaryView`, `BinaryReader`, `ReferenceSource` | Data access, segments, and cross-references |
| `function` | `Function`, `DisassemblySettings` | Function analysis and metadata |
| `basicblock` | `BasicBlock`, `BasicBlockEdge` | Control flow graph navigation |
| `types` | `Type`, `TypeBuilder`, `QualifiedName` | Type system and definition |
| `architecture` | `Architecture`, `InstructionInfo` | CPU instruction set abstraction |
| `lowlevelil` | `LowLevelILFunction`, `LowLevelILInstruction` | Low-level IL representation |
| `mediumlevelil` | `MediumLevelILFunction`, `MediumLevelILInstruction` | Medium-level IL representation |
| `highlevelil` | `HighLevelILFunction`, `HighLevelILInstruction` | High-level IL (Decompilation) |

Sources: [python/__init__.py:33-86](), [python/binaryview.py:45-85]()

## ctypes Binding Layer

The `_binaryninjacore` module contains the raw `ctypes` definitions for the Binary Ninja Core. Python classes maintain a `handle` attribute which is a pointer to the underlying C structure.

```mermaid
graph LR
    subgraph "Python Object"
        PyObj["BinaryView Instance"]
        PyHandle["self.handle<br/>(LP_BNBinaryView)"]
    end
    
    subgraph "Binding Layer"
        CoreFunc["core.BNGetViewLength"]
    end
    
    subgraph "C Core"
        CFunc["BNGetViewLength(BNBinaryView*)"]
    end
    
    PyObj --> PyHandle
    PyHandle --> CoreFunc
    CoreFunc --> CFunc
```

**Implementation Detail**: Every core object in Python inherits from or implements a pattern where `__init__` takes a handle and `__del__` releases it.

Sources: [python/binaryview.py:95-106](), [python/basicblock.py:95-106](), [binaryninjacore.h:21-48]()

## Reference Counting Pattern

Binary Ninja uses a manual reference counting system in the C core, which the Python API abstracts using `__init__` and `__del__`.

| Action | Core Function | Python Implementation |
|--------|---------------|-----------------------|
| Acquire | `BNNew*Reference` | Called in class constructors or factory methods |
| Release | `BNFree*` | Called in `__del__` to ensure cleanup when Python GC runs |

Example from `BasicBlock`:
- `BNNewBasicBlockReference` is used when creating a Python object from a core handle [python/basicblock.py:111-133]().
- `BNFreeBasicBlock` is called in `__del__` [python/basicblock.py:104-106]().

Sources: [python/basicblock.py:104-133](), [binaryninjaapi.h:133-199]()

## Common API Patterns

### Loading and Analysis
The `binaryninja.load()` function is the primary entry point for headless scripts. It initializes a `FileMetadata` object and attempts to open a `BinaryView`.

```python
import binaryninja
# Load a binary and wait for analysis to complete
with binaryninja.load("/path/to/binary") as bv:
    print(f"Loaded {bv.file.filename}")
```

Sources: [python/__init__.py:106-120](), [python/binaryview.py:1-40]()

### Accessing IL Representations
Functions provide properties to access different IL levels. Each IL level consists of an `ILFunction` containing `BasicBlock` objects, which in turn contain `ILInstruction` objects.

```mermaid
graph TD
    Func["Function Object"]
    LLIL["func.llil"]
    MLIL["func.mlil"]
    HLIL["func.hlil"]
    
    LLIL --> LLIL_Insn["LowLevelILInstruction"]
    MLIL --> MLIL_Insn["MediumLevelILInstruction"]
    HLIL --> HLIL_Insn["HighLevelILInstruction"]
```

Sources: [python/function.py:38-44](), [python/binaryview.py:122-163]()

### Working with Types
Types are represented by the `Type` class and constructed using `TypeBuilder`. Names are managed via `QualifiedName`.

- `QualifiedName` supports namespaces using a list of strings [python/types.py:91-106]().
- Types are applied to the `BinaryView` using `define_user_type` or to functions using `func.type`.

Sources: [python/types.py:91-180](), [python/types.py:1-47]()

## Python Generator
The Python API includes a generator component used during the build process to synchronize `ctypes` definitions with the C++ core headers. This ensures that ABI changes in `binaryninjacore.h` (defined by `BN_CURRENT_CORE_ABI_VERSION`) are reflected in the Python bindings.

Sources: [binaryninjacore.h:37-41](), [python/generator.cpp:1-30]()

## Example Scripts
The repository contains several example scripts demonstrating common usage patterns:
- `bin_info.py`: Basic binary metadata extraction.
- `instruction_iterator.py`: Traversing instructions in a function.
- `export_svg.py`: Exporting flow graphs to SVG format.

Sources: [python/examples/README.md:1-20](), [python/examples/bin_info.py:1-20]()

## Threading and Callbacks
The Python API handles cross-thread communication between the Python interpreter and the C core worker threads.
- `NotificationType` enums define events like `DataWritten`, `FunctionAdded`, and `TypeDefined` [python/binaryview.py:165-204]().
- `BinaryDataNotification` in C++ serves as the bridge for these callbacks [binaryview.cpp:41-106]().

Sources: [python/binaryview.py:165-204](), [binaryview.cpp:41-106]()

---

# Page: Rust API

# Rust API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [arch/msp430/Cargo.lock](arch/msp430/Cargo.lock)
- [arch/riscv/Cargo.lock](arch/riscv/Cargo.lock)
- [rust/CMakeLists.txt](rust/CMakeLists.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/binaryninjacore-sys/Cargo.toml](rust/binaryninjacore-sys/Cargo.toml)
- [rust/binaryninjacore-sys/build.rs](rust/binaryninjacore-sys/build.rs)
- [rust/examples/simple.rs](rust/examples/simple.rs)
- [rust/plugin_examples/README.md](rust/plugin_examples/README.md)
- [rust/src/architecture.rs](rust/src/architecture.rs)
- [rust/src/binary_view.rs](rust/src/binary_view.rs)
- [rust/src/collaboration.rs](rust/src/collaboration.rs)
- [rust/src/debuginfo.rs](rust/src/debuginfo.rs)
- [rust/src/function.rs](rust/src/function.rs)
- [rust/src/interaction.rs](rust/src/interaction.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/logger.rs](rust/src/logger.rs)
- [rust/src/low_level_il.rs](rust/src/low_level_il.rs)
- [rust/src/low_level_il/block.rs](rust/src/low_level_il/block.rs)
- [rust/src/low_level_il/expression.rs](rust/src/low_level_il/expression.rs)
- [rust/src/low_level_il/function.rs](rust/src/low_level_il/function.rs)
- [rust/src/low_level_il/instruction.rs](rust/src/low_level_il/instruction.rs)
- [rust/src/low_level_il/lifting.rs](rust/src/low_level_il/lifting.rs)
- [rust/src/low_level_il/operation.rs](rust/src/low_level_il/operation.rs)
- [rust/src/metadata.rs](rust/src/metadata.rs)
- [rust/src/platform.rs](rust/src/platform.rs)
- [rust/src/rc.rs](rust/src/rc.rs)
- [rust/src/section.rs](rust/src/section.rs)
- [rust/src/segment.rs](rust/src/segment.rs)
- [rust/src/string.rs](rust/src/string.rs)
- [rust/src/symbol.rs](rust/src/symbol.rs)
- [rust/src/types.rs](rust/src/types.rs)
- [rust/tests/binary_view.rs](rust/tests/binary_view.rs)
- [rust/tests/collaboration.rs](rust/tests/collaboration.rs)
- [rust/tests/initialization.rs](rust/tests/initialization.rs)
- [rust/tests/line_formatter.rs](rust/tests/line_formatter.rs)
- [rust/tests/low_level_il.rs](rust/tests/low_level_il.rs)
- [rust/tests/platform.rs](rust/tests/platform.rs)
- [rust/tests/snapshots/binary_view__atof.snap](rust/tests/snapshots/binary_view__atof.snap)
- [rust/tests/snapshots/binary_view__atox.snap](rust/tests/snapshots/binary_view__atox.snap)
- [rust/tests/type_container.rs](rust/tests/type_container.rs)
- [rust/tests/types.rs](rust/tests/types.rs)

</details>



## Purpose and Scope

The Rust API provides safe, idiomatic Rust bindings over Binary Ninja's C core API. This page documents the architecture, memory management patterns, FFI interactions, and plugin development patterns that enable safe Rust code to interact with the core analysis engine.

For information about the C++ API, see [C++ API](#7.3). For Python API patterns, see [Python API](#7.1). For core architecture concepts, see [Core Architecture](#1.1).

## Architecture Overview

The Rust API is structured in three layers that maintain safety boundaries while enabling efficient interaction with the C core:

### System Mapping: API Layers

```mermaid
graph TB
    subgraph "User Code Space"
        Plugin["Plugin Implementation"]
        Script["Analysis Script"]
    end
    
    subgraph "Safe Rust API (binaryninja crate)"
        BinaryView["BinaryView [rust/src/binary_view.rs]"]
        Function["Function [rust/src/function.rs]"]
        Type["Type / TypeBuilder [rust/src/types.rs]"]
        Architecture["Architecture trait [rust/src/architecture.rs]"]
        Ref["Ref<T> / Guard<T> [rust/src/rc.rs]"]
        BnString["BnString / IntoCStr [rust/src/string.rs]"]
    end
    
    subgraph "Unsafe FFI Layer"
        FromRaw["from_raw() / ref_from_raw()"]
        FFICalls["BNLoadFilename()<br/>BNGetFunctionName()<br/>BNCreateType()"]
    end
    
    subgraph "Core C API (binaryninjacore-sys)"
        Bindgen["Raw FFI Bindings<br/>Generated by bindgen"]
        CoreLib["libbinaryninjacore"]
    end
    
    Plugin --> BinaryView
    Script --> Function
    Plugin --> Architecture
    
    BinaryView --> Ref
    Function --> Ref
    Type --> BnString
    
    BinaryView --> FromRaw
    Function --> FromRaw
    Type --> FromRaw
    
    FromRaw --> FFICalls
    FFICalls --> Bindgen
    Bindgen --> CoreLib
```

**Module Organization**

The Rust API is organized into focused modules:

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `lib.rs` | Entry point, loading functions | `load()`, `load_with_options()` |
| `rc.rs` | Reference counting infrastructure | `Ref<T>`, `Guard<T>`, `Array<T>` |
| `string.rs` | String handling across FFI | `BnString`, `IntoCStr` |
| `binary_view.rs` | Binary data access and analysis | `BinaryView`, `CustomBinaryView` |
| `function.rs` | Function analysis API | `Function`, `Location` |
| `types.rs` | Type system | `Type`, `TypeBuilder` |
| `architecture.rs` | Architecture plugin trait | `Architecture`, `CoreArchitecture` |
| `debuginfo.rs` | Debug info parsers | `DebugInfoParser`, `CustomDebugInfoParser` |

**Sources**: [rust/src/lib.rs:1-92](), [rust/src/rc.rs:1-45]()

## Memory Management

### Reference Counting Architecture

Binary Ninja uses reference counting for core-allocated objects. The Rust API wraps this with safe abstractions that prevent memory leaks and use-after-free bugs:

### Entity Mapping: Reference Counting

```mermaid
graph TB
    subgraph "Rust Wrapper Layer"
        RefT["Ref&lt;T&gt; [rust/src/rc.rs]"]
        T["T (e.g. Type [rust/src/types.rs])"]
        RefCountable["RefCountable trait [rust/src/rc.rs]"]
    end
    
    subgraph "Core C API"
        BNType["Core Allocation<br/>BNType*"]
        BNNewTypeRef["BNNewTypeReference()"]
        BNFreeType["BNFreeType()"]
        RefCount["Internal ref count"]
    end
    
    RefT -->|"owns"| T
    T -->|"points to handle"| BNType
    T -.->|"implements"| RefCountable
    
    RefCountable -->|"inc_ref() calls"| BNNewTypeRef
    RefCountable -->|"dec_ref() calls"| BNFreeType
    
    BNNewTypeRef -->|"increments"| RefCount
    BNFreeType -->|"decrements"| RefCount
    
    RefT -->|"Drop impl calls"| RefCountable
    RefT -->|"Clone impl calls"| RefCountable
```

**Sources**: [rust/src/rc.rs:38-136]()

### The `Ref<T>` Type

`Ref<T>` is the primary smart pointer for core-allocated objects. It ensures proper cleanup through RAII:

[rust/src/rc.rs:47-63]()

**Automatic Reference Management**:
- **Drop**: Decrements reference count when `Ref<T>` goes out of scope [rust/src/rc.rs:121-125]()
- **Clone**: Increments reference count when duplicated [rust/src/rc.rs:97-109]()
- **Deref**: Provides transparent access to inner type [rust/src/rc.rs:111-119]()

**Sources**: [rust/src/rc.rs:47-136]()

### The `RefCountable` Trait

The `RefCountable` trait defines the interface for reference-counted types:

[rust/src/rc.rs:38-41]()

**Example Implementation** for `Type`:

[rust/src/types.rs:1025-1033]()

**Sources**: [rust/src/rc.rs:38-41](), [rust/src/types.rs:1025-1033]()

### The `Guard<'a, T>` Type

`Guard<'a, T>` provides borrowed access to objects in core-allocated arrays without taking ownership. This ensures borrowed references cannot outlive the owning array, preventing use-after-free.

[rust/src/rc.rs:146-158]()

**Sources**: [rust/src/rc.rs:146-204]()

### Array Handling

Core-allocated arrays (e.g., `*mut *mut BNType`) are wrapped by `Array<P>`:

[rust/src/rc.rs:221-267]()

**Array Provider Pattern**:

[rust/src/rc.rs:206-217]()

Each array type implements `CoreArrayProviderInner` to handle freeing the raw memory:

**Example**: Location list

[rust/src/function.rs:121-136]()

**Sources**: [rust/src/rc.rs:206-294](), [rust/src/function.rs:121-136]()

## String Handling

### Rust-to-C Conversion

The `IntoCStr` trait provides unified conversion to C strings:

[rust/src/string.rs:187-191]()

**Implementations for Common Types**:
- `&str` and `String` convert to `CString` [rust/src/string.rs:225-239]()
- `BnString` returns itself [rust/src/string.rs:201-207]()

**Sources**: [rust/src/string.rs:187-288]()

### C-to-Rust Conversion

`BnString` wraps core-allocated C strings with automatic cleanup using `BNFreeString`:

[rust/src/string.rs:65-107]()

**Ownership Transfer**:
- **`BnString::from_raw(ptr)`**: Takes ownership of core string [rust/src/string.rs:83-85]()
- **`BnString::into_string(ptr)`**: Consumes and converts to `String` [rust/src/string.rs:78-80]()
- **`BnString::into_raw(s)`**: Transfers ownership back to core [rust/src/string.rs:100-106]()

**Sources**: [rust/src/string.rs:64-186]()

## Type System Patterns

### Immutable Types with Builders

Binary Ninja types are immutable in the core. The Rust API enforces this with separate mutable `TypeBuilder` and immutable `Type`:

```mermaid
graph LR
    subgraph "Construction Phase"
        TB["TypeBuilder [rust/src/types.rs]"]
        SetConst["set_const()"]
        SetVolatile["set_volatile()"]
        SetChild["set_child_type()"]
    end
    
    subgraph "Finalization"
        Finalize["finalize()"]
        BNCreate["BNFinalizeTypeBuilder()"]
    end
    
    subgraph "Usage Phase"
        Type["Type [rust/src/types.rs]"]
        IsConst["is_const()"]
        IsVolatile["is_volatile()"]
        ChildType["child_type()"]
    end
    
    TB --> SetConst
    SetConst -->|"returns &self"| TB
    TB --> SetVolatile
    SetVolatile -->|"returns &self"| TB
    TB --> SetChild
    SetChild -->|"returns &self"| TB
    
    TB --> Finalize
    Finalize --> BNCreate
    BNCreate --> Type
    
    Type --> IsConst
    Type --> IsVolatile
    Type --> ChildType
```

**Sources**: [rust/src/types.rs:83-467]()

### TypeBuilder: Mutable Construction

[rust/src/types.rs:83-95]()

**Builder Methods** (return `&self` for chaining):

[rust/src/types.rs:102-150]()

**Finalization**:

[rust/src/types.rs:97-100]()

**Sources**: [rust/src/types.rs:83-467]()

### Type: Immutable Access

[rust/src/types.rs:518-533]()

**Read-only Methods**:

[rust/src/types.rs:538-688]()

**Sources**: [rust/src/types.rs:518-955]()

## Plugin Registration Patterns

### Custom Trait Implementation

Plugins implement custom traits (like `CustomDebugInfoParser` or `Architecture`) that the API registers with the core through C callbacks:

**Debug Info Parser Trait**:

[rust/src/debuginfo.rs:91-101]()

**Registration**:

[rust/src/debuginfo.rs:211-271]()

**Sources**: [rust/src/debuginfo.rs:91-284]()

### Architecture Plugin Pattern

Architecture plugins implement the `Architecture` trait to provide disassembly and lifting:

[rust/src/architecture.rs:87-149]()

**Required Metadata**:
- `endianness()` [rust/src/architecture.rs:150]()
- `address_size()` [rust/src/architecture.rs:151]()
- `max_instr_len()` [rust/src/architecture.rs:160]()

**Sources**: [rust/src/architecture.rs:81-551]()

## FFI Safety Patterns

### Unsafe Boundary Containment

The Rust API maintains clear boundaries between safe and unsafe code. Public API functions like `load` are safe, while internal construction uses `unsafe` to wrap raw pointers.

**Safe Load Function**:

[rust/src/lib.rs:116-144]()

**Internal Unsafe Construction**:

[rust/src/types.rs:524-532]()

**Sources**: [rust/src/lib.rs:116-144](), [rust/src/types.rs:524-532]()

### Callback Safety with `ffi_wrap!`

When core calls Rust code via callbacks, panics must not cross the FFI boundary. The `ffi_wrap!` macro catches panics and returns a safe default.

[rust/src/ffi.rs:15-50]()

**Sources**: [rust/src/ffi.rs:15-50]()

### Lifetime Safety

Rust's lifetime system prevents dangling references to core-allocated arrays using the `Guard` pattern.

**Array Iterator**:

[rust/src/rc.rs:282-292]()

**Sources**: [rust/src/rc.rs:146-158](), [rust/src/rc.rs:282-292]()

## Core API Integration

### Loading Binary Views

**Primary Entry Point**:

[rust/src/lib.rs:116-118]()

**With Options and Progress**:

[rust/src/lib.rs:182-217]()

### BinaryView Operations

**Reading Data**:

[rust/src/binary_view.rs:268-298]()

**Function Access**:

[rust/src/binary_view.rs:1173-1226]()

### Function Analysis

**IL Access** (LLIL, MLIL, HLIL):

[rust/src/function.rs:558-645]()

**Sources**: [rust/src/lib.rs:116-217](), [rust/src/binary_view.rs:268-1226](), [rust/src/function.rs:558-645]()

---

# Page: C++ API

# C++ API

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
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [type.cpp](type.cpp)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



The C++ API provides a comprehensive, idiomatic C++ interface to the Binary Ninja core engine. It is the primary API for native plugin development and serves as the foundation for Binary Ninja's built-in analysis components. This document covers the C++ API architecture, reference counting system, core classes, and plugin development patterns.

For information about the Python API, see [Python API](#7.1). For the Rust API, see [Rust API](#7.2). For general plugin architecture concepts, see [Plugin Architecture](#6.1).

## Architecture Overview

The C++ API wraps the stable C FFI boundary defined in `binaryninjacore.h`, providing RAII-style object management and modern C++ idioms. All Binary Ninja functionality flows through this layered architecture:

**C++ API Architecture Layers**
```mermaid
graph TB
    subgraph "C++ API Layer (binaryninjaapi.h)"
        BinaryView["BinaryView<br/>C++ wrapper class"]
        Function["Function<br/>C++ wrapper class"]
        Type["Type<br/>C++ wrapper class"]
        Architecture["Architecture<br/>C++ wrapper class"]
        RefT["Ref&lt;T&gt;<br/>Smart pointer"]
    end
    
    subgraph "C FFI Boundary (binaryninjacore.h)"
        BNBinaryView["BNBinaryView*<br/>Opaque handle"]
        BNFunction["BNFunction*<br/>Opaque handle"]
        BNType["BNType*<br/>Opaque handle"]
        BNArchitecture["BNArchitecture*<br/>Opaque handle"]
        FFIFunctions["C API functions<br/>BNNewViewReference<br/>BNFreeFunction<br/>etc."]
    end
    
    subgraph "Core Engine (binaryninjacore.so/dll)"
        CoreImpl["Core Implementation<br/>Proprietary C++ code"]
    end
    
    BinaryView --> RefT
    Function --> RefT
    Type --> RefT
    Architecture --> RefT
    
    RefT --> BNBinaryView
    RefT --> BNFunction
    RefT --> BNType
    RefT --> BNArchitecture
    
    BNBinaryView --> FFIFunctions
    BNFunction --> FFIFunctions
    BNType --> FFIFunctions
    BNArchitecture --> FFIFunctions
    
    FFIFunctions --> CoreImpl
```

**C++ Layer Responsibilities:**
- RAII-based lifetime management through `Ref<T>` smart pointer [binaryninjaapi.h:239-245]()
- Type-safe wrappers around opaque C handles [binaryninjaapi.h:150-152]()
- Automatic reference counting to prevent memory leaks [binaryninjaapi.h:280-289]()
- STL container integration (`std::vector`, `std::string`, etc.) [binaryninjaapi.h:38-43]()
- Exception handling and error propagation [binaryninjaapi.h:32-32]()

**C FFI Boundary:**
- Stable ABI versioning (`BN_CURRENT_CORE_ABI_VERSION`) [binaryninjacore.h:40-40]()
- Opaque handle types (`BN*` prefixed pointers) [binaryninjacore.h:216-220]()
- Manual reference counting functions (`BNNewXReference`, `BNFreeX`) [binaryview.cpp:44-44]()

Sources: [binaryninjaapi.h:21-68](), [binaryninjacore.h:37-47]()

## Reference Counting System

The C++ API implements a reference counting system to manage object lifetimes across the FFI boundary. Three template classes provide different ownership semantics:

### RefCountObject

Simple reference counting for pure C++ objects that don't interact with the core:

**RefCountObject Implementation**
```mermaid
graph LR
    RefCountObject["RefCountObject<br/>m_refs atomic counter"]
    AddRef["AddRef()<br/>Increment counter"]
    Release["Release()<br/>Decrement and delete"]
    
    RefCountObject --> AddRef
    RefCountObject --> Release
    
    Release -->|"if m_refs == 1"| Delete["delete this"]
```

**Key Methods:**
- `AddRef()` - Increments `m_refs` atomically via `fetch_add(1)` [binaryninjaapi.h:120-120]()
- `Release()` - Decrements `m_refs` via `fetch_sub(1)`, calls `delete this` when count reaches 1 [binaryninjaapi.h:122-126]()

Sources: [binaryninjaapi.h:107-127]()

### CoreRefCountObject

Reference counting for objects that wrap core handles, with dual lifetime management:

**CoreRefCountObject Internal State**
```mermaid
graph TB
    CppObject["C++ Wrapper Object<br/>CoreRefCountObject&lt;T&gt;"]
    CppRefs["m_refs<br/>C++ reference count"]
    CoreHandle["m_object<br/>Core handle T*"]
    RegFlag["m_registeredRef<br/>Registration flag"]
    
    CppObject --> CppRefs
    CppObject --> CoreHandle
    CppObject --> RegFlag
    
    AddRef["AddRef()<br/>1. Call core AddObjectReference<br/>2. Increment m_refs"]
    Release["Release()<br/>1. Decrement m_refs<br/>2. Call core FreeObjectReference"]
    
    CppRefs --> AddRef
    CppRefs --> Release
    
    AddRef --> CoreHandle
    Release --> CoreHandle
```

**Dual Reference Counting:**
- C++ wrapper maintains its own reference count [binaryninjaapi.h:148-148]()
- Core object has independent reference count [binaryninjaapi.h:174-175]()
- Both must be managed to prevent leaks or use-after-free [binaryninjaapi.h:179-185]()

**Registration Pattern:**
When a C++ object registers itself with the core, it calls `AddRefForRegistration()` to set `m_registeredRef = true`, preventing deletion while the core holds a reference [binaryninjaapi.h:187-187](). The object calls `ReleaseForRegistration()` when unregistered [binaryninjaapi.h:189-195]().

Sources: [binaryninjaapi.h:130-199]()

### Ref\<T\> Smart Pointer

The `Ref<T>` smart pointer template provides automatic lifetime management with copy and move semantics:

**Ref\<T\> Smart Pointer Logic**
```mermaid
graph TB
    RefT["Ref&lt;T&gt;<br/>Template class at line 243"]
    ObjPtr["m_obj<br/>T* member variable"]
    
    RefT --> ObjPtr
    
    Construct["Ref(T* obj)<br/>Calls obj-&gt;AddRef()"]
    CopyConst["Ref(const Ref&lt;T&gt;& obj)<br/>Increments reference"]
    MoveConst["Ref(Ref&lt;T&gt;&& other)<br/>Transfers ownership"]
    Destruct["~Ref()<br/>Calls obj-&gt;Release()"]
    
    ObjPtr --> Construct
    ObjPtr --> CopyConst
    ObjPtr --> MoveConst
    ObjPtr --> Destruct
```

**Key Features:**
- RAII-based lifetime management via constructor/destructor [binaryninjaapi.h:250-289]()
- Implicit conversion to raw pointer via `operator T*()` [binaryninjaapi.h:342-342]()
- Move constructor via `Ref<T>(Ref<T>&& other)` avoids reference count changes [binaryninjaapi.h:272-278]()

Sources: [binaryninjaapi.h:239-367]()

## Core Class Hierarchy

### BinaryView and Data Access

The `BinaryView` class is the central abstraction for accessing binary file data and managing analysis state.

**BinaryView Functional Components**
```mermaid
graph TB
    BinaryView["BinaryView<br/>binaryview.cpp:24+"]
    
    DataAccess["Data Access Methods<br/>Read(addr, len)<br/>Write(addr, data)<br/>Insert(addr, data)<br/>Remove(addr, len)"]
    
    Notifications["Notification System<br/>RegisterNotification(notify)<br/>BinaryDataNotification callbacks<br/>binaryview.cpp:41-180"]
    
    BinaryView --> DataAccess
    BinaryView --> Notifications
```

**Notification Pattern:**
The `BinaryDataNotification` class (and its C callbacks) bridges the core's C events to C++ virtual methods [binaryview.cpp:41-180](). For example, `FunctionAddedCallback` wraps the core `BNFunction*` into a `Ref<Function>` before calling the C++ `OnAnalysisFunctionAdded` [binaryview.cpp:73-79]().

Sources: [binaryview.cpp:24-180](), [binaryninjaapi.h:107-127]()

### Function and Variable Management

The `Function` class represents analyzed functions and provides access to metadata and IL levels [function.cpp:186-215]().

**Function Object Association**
```mermaid
graph TB
    Function["Function Object<br/>function.cpp:186"]
    m_object["m_object<br/>BNFunction* handle"]
    
    GetView["GetView()<br/>Returns Ref&lt;BinaryView&gt;"]
    GetArch["GetArchitecture()<br/>Returns Ref&lt;Architecture&gt;"]
    GetSym["GetSymbol()<br/>Returns Ref&lt;Symbol&gt;"]
    
    Function --> m_object
    Function --> GetView
    Function --> GetArch
    Function --> GetSym
```

**Variable Representation:**
The `Variable` class handles register, flag, and stack-based storage [function.cpp:32-60]().
- `Variable::Register(reg)` [function.cpp:44-47]()
- `Variable::StackOffset(offset)` [function.cpp:56-59]()

Sources: [function.cpp:32-288](), [binaryninjaapi.h:239-367]()

### Confidence System

Binary Ninja uses a confidence system (`Confidence<T>`) to track the certainty of analysis results [binaryninjacore.h:165-170]().

| Level | Value | Usage |
|-------|-------|-------|
| `BN_FULL_CONFIDENCE` | 255 | User-defined or certain data [binaryninjacore.h:165]() |
| `BN_DEBUGINFO_CONFIDENCE` | 200 | From debug symbols [binaryninjacore.h:169]() |
| `BN_HEURISTIC_CONFIDENCE` | 192 | Result of analysis heuristics [binaryninjacore.h:168]() |
| `BN_DEFAULT_CONFIDENCE` | 96 | Default initial value [binaryninjacore.h:167]() |

Sources: [binaryninjacore.h:165-170](), [function.cpp:252-263]()

## Plugin Development Patterns

### Plugin Initialization

Native C++ plugins must declare their ABI version and provide an entry point [binaryninjacore.h:183-198]().

**Plugin Entry Mechanism**
```mermaid
graph TB
    PluginInit["Plugin Initialization"]
    
    DeclareABI["BN_DECLARE_CORE_ABI_VERSION<br/>binaryninjacore.h:189"]
    
    CorePluginInit["CorePluginInit()<br/>User implementation"]
    
    DeclareABI --> CorePluginInit
```

The `BN_DECLARE_CORE_ABI_VERSION` macro ensures the core can verify the plugin was built against a compatible `BN_CURRENT_CORE_ABI_VERSION` [binaryninjacore.h:40-47]().

Sources: [binaryninjacore.h:37-47](), [binaryninjacore.h:183-198]()

### Callback Context Pattern

The C++ API uses a "context" pattern to pass state into core callbacks.

**Callback Context Data Flow**
```mermaid
graph TD
    UserCode["User C++ Code"]
    Resolve["resolve lambda/function"]
    Context["SymbolQueueResolveContext<br/>binaryview.cpp:30"]
    Core["Binary Ninja Core"]
    
    UserCode --> Resolve
    Resolve --> Context
    Context -->|"void*"| Core
    Core -->|"Callback(void* ctxt)"| Context
```

This pattern is visible in `SymbolQueueResolveContext`, where a `std::function` is wrapped in a struct and passed as a `void*` to the core [binaryview.cpp:30-33]().

Sources: [binaryview.cpp:30-39](), [binaryninjaapi.h:45-45]()

## Type System Integration

The C++ API provides structures for managing complex types like `QualifiedName` (used for namespaced types like `std::string`) [type.cpp:298-313]().

**QualifiedName and NameList**
- `NameList` manages a list of strings and a join character [type.cpp:28-31]().
- `QualifiedName` defaults the join character to `::` [type.cpp:298-298]().
- It provides `EscapeTypeName` and `UnescapeTypeName` to handle special characters in type names [type.cpp:250-265]().

Sources: [type.cpp:28-320](), [python/types.py:91-204]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [arch/msp430/Cargo.lock](arch/msp430/Cargo.lock)
- [arch/riscv/Cargo.lock](arch/riscv/Cargo.lock)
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
- [mkdocs.yml](mkdocs.yml)
- [python/log.py](python/log.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [rust/CMakeLists.txt](rust/CMakeLists.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/binaryninjacore-sys/Cargo.toml](rust/binaryninjacore-sys/Cargo.toml)
- [rust/binaryninjacore-sys/build.rs](rust/binaryninjacore-sys/build.rs)
- [rust/examples/simple.rs](rust/examples/simple.rs)
- [rust/plugin_examples/README.md](rust/plugin_examples/README.md)

</details>



This page covers practical topics for developers building on Binary Ninja, including installation paths, build system configuration, headless automation, and deployment strategies. For information about writing plugins, see [Plugin and Extension System](#6). For API-specific programming patterns, see [Language API Reference](#7).

## Installation and Directory Structure

Binary Ninja maintains a clear separation between the application installation directory (binary path) and user-specific content (user folder). Understanding this structure is essential for plugin development and deployment.

### Installation Locations

Binary Ninja installs to platform-specific default locations:

| Platform | Default Installation Path |
|----------|---------------------------|
| macOS | `/Applications/Binary Ninja.app` |
| Windows (Global) | `C:\Program Files\Vector35\BinaryNinja` |
| Windows (User) | `%LOCALAPPDATA%\Vector35\BinaryNinja` |
| Linux | User-specified location (no standard) |

The installation directory contains the core binaries including:
- `binaryninjacore.so/dll/dylib` - Core analysis engine
- `binaryninja` executable - Main application binary
- Bundled plugins and architectures
- Documentation and examples

**Important**: Never place user content in the installation directory. The auto-update process will remove any files in these locations [docs/guide/index.md:21-23]().

Sources: [docs/getting-started.md:7-22](), [docs/guide/index.md:9-23]()

### User Folder Structure

The user folder stores all user-specific configuration, plugins, and data. The default location can be overridden using the `BN_USER_DIRECTORY` environment variable [docs/guide/index.md:26-27]().

```mermaid
graph TB
    UserFolder["User Folder<br/>~/.binaryninja (Linux)<br/>~/Library/Application Support/Binary Ninja (macOS)<br/>%APPDATA%\Binary Ninja (Windows)"]
    
    UserFolder --> lastrun["lastrun<br/>Path to last Binary Ninja installation"]
    UserFolder --> license["license.dat<br/>License file"]
    UserFolder --> settings["settings.json<br/>User settings"]
    UserFolder --> keybindings["keybindings.json<br/>Custom key bindings"]
    UserFolder --> startup["startup.py<br/>Console startup script"]
    
    UserFolder --> plugins["plugins/<br/>User-installed plugins"]
    UserFolder --> repositories["repositories/<br/>Plugin Manager plugins"]
    UserFolder --> signatures["signatures/<br/>User signatures"]
    UserFolder --> symbols["symbols/<br/>Downloaded PDBs"]
    UserFolder --> typelib["typelib/<br/>Type libraries"]
    UserFolder --> themes["themes/<br/>Custom themes"]
    UserFolder --> python["pythonVER/<br/>pip dependencies"]
    
    plugins --> plugin1["my_plugin.py<br/>or"]
    plugins --> plugin2["my_plugin/<br/>__init__.py"]
```

**Key Files and Directories:**

- `lastrun` - A text file containing the directory of the last Binary Ninja binary path, useful for plugins to resolve installation locations [docs/guide/index.md:33-35]().
- `license.dat` - License file [docs/guide/index.md:36]().
- `plugins/` - Folder containing all manually installed user plugins [docs/guide/index.md:37]().
- `repositories/` - Folder containing files managed by the `RepositoryManager` [docs/guide/index.md:38-39]().
- `pythonVER/` - Organizes pip dependencies by version (e.g., `python311`) [docs/guide/index.md:46-47]().
- `settings.json` - User settings file [docs/guide/index.md:40]().

Sources: [docs/guide/index.md:24-53](), [CMakeLists.txt:37-44](), [python/scriptingprovider.py:52]()

## Build System

Binary Ninja supports CMake-based C++ plugin development and Cargo-based Rust plugin development. Both systems must link against `binaryninjacore` to access the analysis engine.

### CMake Configuration for C++ Plugins

The API repository provides CMake modules to locate and link against Binary Ninja's core library.

```mermaid
graph LR
    subgraph "Plugin CMakeLists.txt"
        ProjectDef["project(my_plugin)"]
        FindCore["find_package(BinaryNinjaCore)"]
        CreateLib["add_library(my_plugin SHARED)"]
        LinkAPI["target_link_libraries(my_plugin binaryninjaapi)"]
    end
    
    subgraph "binaryninja-api"
        APILib["binaryninjaapi<br/>(static library)"]
        FindScript["cmake/FindBinaryNinjaCore.cmake"]
    end
    
    subgraph "Binary Ninja Installation"
        CoreLib["binaryninjacore.so/dll/dylib"]
        CoreHeader["binaryninjacore.h"]
    end
    
    ProjectDef --> FindCore
    FindCore --> FindScript
    FindScript --> CoreLib
    FindScript --> CoreHeader
    
    CreateLib --> LinkAPI
    LinkAPI --> APILib
    APILib --> CoreLib
```

**Basic Plugin CMakeLists.txt:**

```cmake
cmake_minimum_required(VERSION 3.15 FATAL_ERROR)
project(my_plugin CXX)

# Locate Binary Ninja Core
find_package(BinaryNinjaCore REQUIRED)

# Create plugin library
add_library(my_plugin SHARED plugin.cpp)

# Link against API (which transitively links binaryninjacore)
target_link_libraries(my_plugin binaryninjaapi)

# Set C++20 and PIC
set_target_properties(my_plugin PROPERTIES
    CXX_STANDARD 20
    POSITION_INDEPENDENT_CODE ON)

# Optional: Install to user plugins directory
bn_install_plugin(my_plugin)
```

The `bn_install_plugin()` function automatically installs the plugin to the user plugins directory on `cmake --install` [CMakeLists.txt:114-135]().

Sources: [CMakeLists.txt:1-154](), [docs/guide/plugins.md:1-3]()

### Cargo Configuration for Rust Plugins

Rust plugins use the `binaryninja` crate and configure their build system to link `binaryninjacore`.

```mermaid
graph LR
    subgraph "Plugin Cargo.toml"
        PluginDep["[dependencies]<br/>binaryninja"]
        PluginBuildDep["[build-dependencies]<br/>binaryninjacore-sys"]
        PluginLib["[lib]<br/>crate-type = ['cdylib']"]
    end
    
    subgraph "build.rs"
        GetPath["DEP_BINARYNINJACORE_PATH"]
        LinkLib["rustc-link-lib=dylib=binaryninjacore"]
        LinkSearch["rustc-link-search=path"]
        RPath["rustc-link-arg=-Wl,-rpath"]
    end
    
    subgraph "binaryninjacore-sys"
        Bindgen["bindgen<br/>binaryninjacore.h"]
        FindCore["Locate binaryninjacore<br/>via lastrun or env"]
        StubGen["generate_stubs.py<br/>(if BN not found)"]
    end
    
    PluginBuildDep --> GetPath
    GetPath --> LinkLib
    GetPath --> LinkSearch
    GetPath --> RPath
    
    FindCore --> Bindgen
    FindCore --> StubGen
```

**Minimal Rust Plugin Configuration:**

`Cargo.toml`:
```toml
[package]
name = "my_plugin"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
binaryninja = { path = "path/to/binaryninja-api/rust" }
```

The `binaryninjacore-sys` crate handles locating the `binaryninjacore` library via the `lastrun` file or `BINARYNINJADIR` environment variable [rust/binaryninjacore-sys/build.rs:69-74]().

Sources: [rust/README.md:44-91](), [rust/Cargo.toml:1-38](), [rust/binaryninjacore-sys/build.rs:1-137]()

### Stub Generation for Development

When Binary Ninja is not installed, the API can generate stub implementations to satisfy the linker during development. This is controlled by the `BN_ALLOW_STUBS` CMake option [CMakeLists.txt:7]().

```mermaid
graph TB
    Header["binaryninjacore.h<br/>Function declarations"]
    
    subgraph "Stub Generation"
        ParseScript["generate_stubs.py<br/>Parse header"]
        GenStubs["stubs.cpp<br/>Generated stub functions"]
        CompileStubs["binaryninjacore_stubs<br/>Shared library"]
    end
    
    subgraph "Plugin Build"
        PluginCode["plugin.cpp/lib.rs"]
        LinkStubs["Link against stubs"]
        PluginLib["plugin.so/dll/dylib"]
    end
    
    Header --> ParseScript
    ParseScript --> GenStubs
    GenStubs --> CompileStubs
    
    PluginCode --> LinkStubs
    CompileStubs --> LinkStubs
    LinkStubs --> PluginLib
```

Stubs allow compilation without a full installation, but the resulting plugin will crash if executed without the real `binaryninjacore` library [CMakeLists.txt:52-60]().

Sources: [CMakeLists.txt:52-60](), [rust/Cargo.toml:16-18]()

## Headless Operation

Headless mode allows Binary Ninja to be used as a library for automation and batch processing. This requires a Commercial or Ultimate license [docs/dev/batch.md:3-4]().

### Session Management

The `binaryninja.load()` function is the primary entry point for headless analysis [docs/dev/batch.md:35-37]().

**Python Headless Example:**

```python
import binaryninja

# Load binary (analysis runs automatically)
with binaryninja.load("/bin/ls") as bv:
    print(f"Opening {bv.file.filename} which has {len(bv.functions)} functions")
```

If not using the `with` context manager, you **MUST** close the BinaryView manually via `bv.file.close()` to avoid memory leaks [docs/dev/batch.md:46-50]().

Sources: [docs/dev/batch.md:1-50](), [python/scriptingprovider.py:136-163]()

### Controlling Analysis

For fast scanning, automatic analysis can be deferred using the `update_analysis` parameter [docs/dev/batch.md:63-65]().

```python
# Load without full analysis for speed
with binaryninja.load(bin_path, update_analysis=False) as bv:
    print(f"Quickly parsed {bv.file.filename}")
```

To pause analysis and perform targeted operations, use `analysis.initialAnalysisHold` [docs/dev/batch.md:94-103]().

Sources: [docs/dev/batch.md:61-103]()

### In-Memory License

For environments where a license file cannot be stored on disk (e.g., Docker), the `core_set_license` API can be used to provide the license content as a string [docs/dev/batch.md:131-135]().

Sources: [docs/dev/batch.md:125-135]()

## Settings and Configuration

Binary Ninja's settings system supports hierarchical scopes (User, Project, Resource) [docs/guide/settings.md:9-16]().

### Settings Scopes

```mermaid
graph TB
    subgraph "Settings Hierarchy"
        Default["Default Settings<br/>Built-in"]
        User["User Settings<br/>settings.json"]
        Project["Project Settings<br/>.binaryninja/settings.json"]
        Resource["Resource Settings<br/>Stored in .bndb"]
    end
    
    subgraph "Resolution Order"
        Query["Setting Query"]
        CheckResource["Check Resource scope"]
        CheckProject["Check Project scope"]
        CheckUser["Check User scope"]
        UseDefault["Use Default"]
        Result["Return value"]
    end
    
    Default --> User
    User --> Project
    Project --> Resource
    
    Query --> CheckResource
    CheckResource -->|Not found| CheckProject
    CheckProject -->|Not found| CheckUser
    CheckUser -->|Not found| UseDefault
```

**Scope Descriptions:**
- **User Settings**: Global overrides stored in the user folder [docs/guide/settings.md:13]().
- **Project Settings**: Apply to files within a specific project folder [docs/guide/settings.md:14]().
- **Resource Settings**: Persist within a `.bndb` for a specific BinaryView or Function [docs/guide/settings.md:15]().

Sources: [docs/guide/settings.md:9-19](), [python/scriptingprovider.py:54-55]()

### Programmatic Settings Access

Settings are identified by unique identifier strings and can be accessed via the `Settings` class [docs/guide/settings.md:30-31]().

```python
from binaryninja.settings import Settings

# Read a setting
val = Settings().get_bool("analysis.autoNameVariables")

# Set a resource-scoped setting
Settings().set_bool("analysis.linearSweep.autorun", False, view=bv)
```

Sources: [docs/guide/settings.md:30-41](), [python/scriptingprovider.py:47]()

## Architecture Plugin Development

Architecture plugins implement the `Architecture` class interface to support new instruction sets [8.5].

### Core Architecture Interface

The architecture plugin must provide disassembly and lifting to LLIL [docs/dev/workflows.md:58]().

```mermaid
graph LR
    subgraph "Architecture Class"
        GetInstr["get_instruction_info()"]
        GetText["get_instruction_text()"]
        GetLLIL["get_instruction_low_level_il()"]
    end
    
    subgraph "Analysis Engine"
        Core["Binary Ninja Core"]
        LLIL["Low Level IL"]
    end
    
    GetInstr --> Core
    GetText --> Core
    GetLLIL --> LLIL
```

Sources: [docs/dev/workflows.md:21-23](), [docs/dev/concepts.md:45-46]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [arch/arm64/README.md](arch/arm64/README.md)
- [arch/arm64/arm64test.py](arch/arm64/arm64test.py)
- [arch/arm64/disassembler/disasm_test.py](arch/arm64/disassembler/disasm_test.py)
- [arch/arm64/disassembler/regs.c](arch/arm64/disassembler/regs.c)
- [arch/arm64/disassembler/test_cases.txt](arch/arm64/disassembler/test_cases.txt)
- [arch/arm64/il.cpp](arch/arm64/il.cpp)
- [arch/arm64/il.h](arch/arm64/il.h)
- [arch/arm64/il_macros.h](arch/arm64/il_macros.h)
- [arch/arm64/misc/neon_intrins.c](arch/arm64/misc/neon_intrins.c)
- [arch/arm64/neon_intrinsics.cpp](arch/arm64/neon_intrinsics.cpp)
- [arch/arm64/neon_intrinsics.h](arch/arm64/neon_intrinsics.h)
- [arch/arm64/test_gen.py](arch/arm64/test_gen.py)
- [arch/msp430/Cargo.lock](arch/msp430/Cargo.lock)
- [arch/riscv/Cargo.lock](arch/riscv/Cargo.lock)
- [cmake/FindBinaryNinjaCore.cmake](cmake/FindBinaryNinjaCore.cmake)
- [cmake/FindBinaryNinjaUI.cmake](cmake/FindBinaryNinjaUI.cmake)
- [cmake/PythonBindings.cmake](cmake/PythonBindings.cmake)
- [demangle.cpp](demangle.cpp)
- [examples/bin-info/CMakeLists.txt](examples/bin-info/CMakeLists.txt)
- [examples/breakpoint/CMakeLists.txt](examples/breakpoint/CMakeLists.txt)
- [examples/cmdline_disasm/CMakeLists.txt](examples/cmdline_disasm/CMakeLists.txt)
- [examples/llil_parser/CMakeLists.txt](examples/llil_parser/CMakeLists.txt)
- [examples/mlil_parser/CMakeLists.txt](examples/mlil_parser/CMakeLists.txt)
- [examples/print_syscalls/CMakeLists.txt](examples/print_syscalls/CMakeLists.txt)
- [examples/triage/CMakeLists.txt](examples/triage/CMakeLists.txt)
- [examples/uinotification/CMakeLists.txt](examples/uinotification/CMakeLists.txt)
- [examples/workflows/inliner/CMakeLists.txt](examples/workflows/inliner/CMakeLists.txt)
- [examples/workflows/tailcall/CMakeLists.txt](examples/workflows/tailcall/CMakeLists.txt)
- [examples/x86_extension/CMakeLists.txt](examples/x86_extension/CMakeLists.txt)
- [plugins/warp/api/CMakeLists.txt](plugins/warp/api/CMakeLists.txt)
- [plugins/warp/api/python/CMakeLists.txt](plugins/warp/api/python/CMakeLists.txt)
- [plugins/warp/ui/CMakeLists.txt](plugins/warp/ui/CMakeLists.txt)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/demangle.py](python/demangle.py)
- [python/generator.cpp](python/generator.cpp)
- [rust/CMakeLists.txt](rust/CMakeLists.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/binaryninjacore-sys/Cargo.toml](rust/binaryninjacore-sys/Cargo.toml)
- [rust/binaryninjacore-sys/build.rs](rust/binaryninjacore-sys/build.rs)
- [rust/build.rs](rust/build.rs)
- [rust/examples/simple.rs](rust/examples/simple.rs)
- [rust/plugin_examples/README.md](rust/plugin_examples/README.md)
- [scripts/test_build_extern.py](scripts/test_build_extern.py)
- [stubs/CMakeLists.txt](stubs/CMakeLists.txt)
- [stubs/generate_stubs.py](stubs/generate_stubs.py)
- [view/kernelcache/api/python/CMakeLists.txt](view/kernelcache/api/python/CMakeLists.txt)
- [view/sharedcache/api/python/CMakeLists.txt](view/sharedcache/api/python/CMakeLists.txt)

</details>



This document describes the build system for the Binary Ninja API repository, covering both the CMake-based C++ build and the Cargo-based Rust build. It explains how to configure builds, handle API version compatibility, and integrate plugins with the Binary Ninja installation.

For information about installing Binary Ninja itself or setting up the development environment, see [Installation and Setup](#8.2). For details on writing plugins that use this build system, see [Plugin Architecture](#6.1).

## Overview

The Binary Ninja API uses two complementary build systems:

- **CMake** (3.15+) for building the C++ API (`binaryninjaapi`) and C++ plugins [[CMakeLists.txt:1-3]]().
- **Cargo** (Rust 1.91.1+) for building the Rust API crate (`binaryninja`) [[rust/Cargo.toml:1-6]]().

Both systems must locate the Binary Ninja Core library (`binaryninjacore`) at build time. If the core is not available, a stub generation system can create empty implementations for development purposes [[CMakeLists.txt:56-64]]().

The build system produces:
- **binaryninjaapi**: A static library containing C++ API wrappers around the core [[CMakeLists.txt:33-34]]().
- **binaryninja** crate: Rust bindings that link to the core via FFI [[rust/Cargo.toml:22]]().
- **Plugin artifacts**: Shared libraries (`.dll`/`.so`/`.dylib`) that Binary Ninja loads at runtime [[CMakeLists.txt:118-140]]().

Sources: [CMakeLists.txt:1-154](), [rust/Cargo.toml:1-44](), [rust/binaryninjacore-sys/Cargo.toml:1-22]()

## CMake Build Configuration

### Main Build Target

The primary CMake configuration file defines the `binaryninjaapi` static library.

```mermaid
graph TB
    CMakeLists["CMakeLists.txt"]
    Sources["BN_API_SOURCES<br/>*.cpp, *.h"]
    BNCore["BinaryNinjaCore<br/>FindBinaryNinjaCore.cmake"]
    LibAPI["binaryninjaapi<br/>STATIC Library"]
    Plugins["Plugin Targets"]
    Examples["BN_API_BUILD_EXAMPLES"]
    
    CMakeLists --> Sources
    CMakeLists --> BNCore
    Sources --> LibAPI
    BNCore --> LibAPI
    LibAPI --> Plugins
    CMakeLists --> Examples
    Examples --> Plugins
```
**Diagram: CMake Build Structure**

The build collects all C++ API sources and compiles them into `binaryninjaapi`, which links against `binaryninjacore` [[CMakeLists.txt:20-34]](). Plugins then link against `binaryninjaapi` to access the API.

Sources: [CMakeLists.txt:20-85]()

### Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BN_API_BUILD_EXAMPLES` | `OFF` | Build example plugins in `examples/` directory [[CMakeLists.txt:6]]() |
| `BN_ALLOW_STUBS` | `OFF` | Generate stub library if Binary Ninja Core not found [[CMakeLists.txt:7]]() |
| `BN_REF_COUNT_DEBUG` | `OFF` | Enable extra debugging for RefCountObject leaks [[CMakeLists.txt:9]]() |
| `HEADLESS` | `OFF` | Build without UI components (no Qt dependency) [[CMakeLists.txt:91]]() |

Sources: [CMakeLists.txt:6-11](), [CMakeLists.txt:91-116]()

### User Plugin Directory

The build system determines the plugin installation directory based on platform:

| Platform | Directory |
|----------|-----------|
| Windows | `$ENV{APPDATA}\Binary Ninja\plugins` |
| macOS | `$ENV{HOME}/Library/Application Support/Binary Ninja/plugins` |
| Linux | `$ENV{HOME}/.binaryninja/plugins` |

This is stored in `BN_USER_PLUGINS_DIR` and used by the `bn_install_plugin` function [[CMakeLists.txt:40-49]]().

Sources: [CMakeLists.txt:40-49](), [CMakeLists.txt:118-140]()

## Cargo Build Configuration

### Rust Crate Structure

The Rust API consists of the `binaryninja` crate and the `binaryninjacore-sys` crate.

```mermaid
graph TB
    BNCrate["binaryninja<br/>High-level Rust API"]
    SysCrate["binaryninjacore-sys<br/>Low-level FFI Bindings"]
    BuildScript["build.rs<br/>Link Configuration"]
    CoreLib["binaryninjacore<br/>Library Search"]
    
    BNCrate --> SysCrate
    SysCrate --> BuildScript
    BuildScript --> CoreLib
    
    subgraph "Cargo Features"
        Core["core (default)<br/>Link to real core"]
        NoExports["no_exports<br/>Skip ABI exports"]
        Demo["demo<br/>Demo version support"]
    end
    
    BNCrate --> Core
    Core --> NoExports
    NoExports --> Demo
```
**Diagram: Rust Crate Dependency Structure**

The `binaryninja` crate provides safe Rust wrappers [[rust/Cargo.toml:2]](), while `binaryninjacore-sys` contains raw FFI bindings generated by `bindgen` [[rust/binaryninjacore-sys/Cargo.toml:2]]().

Sources: [rust/Cargo.toml:1-31](), [rust/binaryninjacore-sys/Cargo.toml:1-22]()

### Bindgen Code Generation

The `binaryninjacore-sys` build script generates Rust bindings from the C header `binaryninjacore.h` [[rust/binaryninjacore-sys/build.rs:110-137]]().

```mermaid
graph LR
    Header["binaryninjacore.h<br/>C API Header"]
    Bindgen["bindgen<br/>Binding Generator"]
    Bindings["bindings.rs<br/>Generated FFI"]
    UITypes["uitypes.h<br/>UI ABI Versions"]
    
    Header --> Bindgen
    UITypes --> Bindgen
    Bindgen --> Bindings
    
    Bindings --> RustCode["binaryninjacore-sys<br/>Rust Module"]
```
**Diagram: Bindgen Binding Generation**

The build script at [[rust/binaryninjacore-sys/build.rs:110-137]]() invokes `bindgen` with specific options:
- Parses `binaryninjacore.h` as C++20 [[rust/binaryninjacore-sys/build.rs:112-114]]().
- Allows all `BN.*` functions and specific ABI version variables [[rust/binaryninjacore-sys/build.rs:120-123]]().
- Reads UI ABI versions from `ui/uitypes.h` [[rust/binaryninjacore-sys/build.rs:100-108]]().

Sources: [rust/binaryninjacore-sys/build.rs:100-137]()

### Cargo Features

The `binaryninja` crate defines several features [[rust/Cargo.toml:9-18]]():
- `core` (default): Link to the real `binaryninjacore` library.
- `no_exports`: Prevents exporting `CorePluginABIVersion` and `UiPluginABIVersion` for static linking.
- `demo`: Disables functions not present in the demo build.

Sources: [rust/Cargo.toml:9-18]()

## API Version Compatibility

### Version Matching

Binary Ninja requires that plugins are built against a compatible core version. The installation directory contains an `api_REVISION.txt` file (referenced in the API documentation) specifying the Git commit hash required for the API repository.

### ABI Version Declarations

Native plugins must declare their ABI version. In C++, this is typically done via macros in the plugin entry points. In Rust, these are handled by the build system unless `no_exports` is specified [[rust/Cargo.toml:11-12]]().

Sources: [rust/Cargo.toml:9-18](), [rust/binaryninjacore-sys/build.rs:96-108]()

## Stub Generation System

### Purpose

The stub generation system allows building the API without a Binary Ninja installation [[CMakeLists.txt:7]](). It creates a shared library with empty implementations to satisfy the linker.

Sources: [CMakeLists.txt:56-64](), [rust/binaryninjacore-sys/build.rs:45-60]()

### Implementation

The `stubs` directory contains a CMake project that generates a `binaryninjacore_stubs` library [[CMakeLists.txt:57-61]]().

```mermaid
graph LR
    CoreHeader["binaryninjacore.h"]
    GenScript["generate_stubs.py"]
    StubsCpp["stubs.cpp<br/>Generated"]
    StubLib["binaryninjacore_stubs<br/>Shared Library"]
    
    CoreHeader --> GenScript
    GenScript --> StubsCpp
    StubsCpp --> StubLib
```
**Diagram: Stub Generation Process**

The Rust build system also supports this via `generate_stubs()` in its build script when the `core` feature is absent [[rust/binaryninjacore-sys/build.rs:45-60]]().

Sources: [rust/binaryninjacore-sys/build.rs:45-60](), [CMakeLists.txt:56-64]()

## Plugin Build Integration

### bn_install_plugin Function

The `bn_install_plugin()` CMake function simplifies plugin deployment to the user's plugin directory [[CMakeLists.txt:118-140]]().

```cmake
function(bn_install_plugin target)
    # ... platform detection ...
    if(NOT BN_INTERNAL_BUILD)
        if(WIN32)
            install(TARGETS ${target} RUNTIME DESTINATION ${BN_USER_PLUGINS_DIR})
            install(FILES $<TARGET_PDB_FILE:${target}> DESTINATION ${BN_USER_PLUGINS_DIR} OPTIONAL)
        else()
            install(TARGETS ${target} LIBRARY DESTINATION ${BN_USER_PLUGINS_DIR})
        endif()
    endif()
endfunction()
```
Sources: [CMakeLists.txt:118-140]()

### Linux Symlink Handling

On Linux, the core library is often named `libbinaryninjacore.so.1`. The Rust build script handles creating a `libbinaryninjacore.so` symlink to satisfy the linker [[rust/binaryninjacore-sys/build.rs:81-91]]().

Sources: [rust/binaryninjacore-sys/build.rs:81-91]()

## Build System Integration Patterns

### CMake + Rust Hybrid

The repository supports building Rust components as part of the CMake flow via the `RUST_API` option [[CMakeLists.txt:142-144]]().

```mermaid
graph TB
    RootCMake["Root CMakeLists.txt"]
    CPPAPI["binaryninjaapi<br/>Static Library"]
    RustSubdir["rust/ subdirectory"]
    RustCMake["rust/CMakeLists.txt"]
    Cargo["Cargo check/doc<br/>via rustup"]
    
    RootCMake --> CPPAPI
    RootCMake --> RustSubdir
    RustSubdir --> RustCMake
    RustCMake --> Cargo
```
**Diagram: CMake and Cargo Integration**

The `rust/CMakeLists.txt` file defines custom targets `rust_api` and `rust_docs` that invoke `cargo check` and `cargo doc` [[rust/CMakeLists.txt:32-35]]().

Sources: [CMakeLists.txt:142-144](), [rust/CMakeLists.txt:1-63]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/license.md](docs/about/license.md)
- [docs/about/license/commercial-computer.md](docs/about/license/commercial-computer.md)
- [docs/about/license/commercial-named.md](docs/about/license/commercial-named.md)
- [docs/about/license/enterprise-server.md](docs/about/license/enterprise-server.md)
- [docs/about/license/free.md](docs/about/license/free.md)
- [docs/about/license/noncommercial-computer.md](docs/about/license/noncommercial-computer.md)
- [docs/about/license/noncommercial-named.md](docs/about/license/noncommercial-named.md)
- [docs/about/license/ultimate-floating.md](docs/about/license/ultimate-floating.md)
- [docs/about/license/ultimate.md](docs/about/license/ultimate.md)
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
- [mkdocs.yml](mkdocs.yml)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/angr_plugin.py](python/examples/angr_plugin.py)
- [python/examples/arch_hook.py](python/examples/arch_hook.py)
- [python/examples/bin_info.py](python/examples/bin_info.py)
- [python/examples/breakpoint.py](python/examples/breakpoint.py)
- [python/examples/export_svg.py](python/examples/export_svg.py)
- [python/examples/instruction_iterator.py](python/examples/instruction_iterator.py)
- [python/examples/jump_table.py](python/examples/jump_table.py)
- [python/examples/nds.py](python/examples/nds.py)
- [python/examples/nsf.py](python/examples/nsf.py)
- [python/examples/print_syscalls.py](python/examples/print_syscalls.py)
- [python/examples/version_switcher.py](python/examples/version_switcher.py)
- [python/log.py](python/log.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [scripts/install_api.py](scripts/install_api.py)
- [scripts/linux-setup.sh](scripts/linux-setup.sh)

</details>



This page documents the installation procedures, licensing, initial configuration, and system integration for Binary Ninja. It covers platform-specific setups, license management, and the scripts used to configure the development environment.

## Overview

Binary Ninja provides a multi-platform experience (Windows, macOS, Linux) with distinct installation patterns. While the GUI application is the primary interface, the platform is designed to be fully integrated into a developer's workflow via its Python, Rust, and C++ APIs.

| Component | Installation Method | Purpose |
| :--- | :--- | :--- |
| **GUI Application** | Platform-specific installer/archive | Interactive reverse engineering |
| **Python API** | `install_api.py` script | Scripting, plugins, and headless analysis |
| **System Integration** | `linux-setup.sh` (Linux only) | File associations, icons, and URL handlers |
| **License** | `license.dat` file | Unlocks features based on edition |

## Platform-Specific Installation

### Windows
Binary Ninja is provided via an installer. Users can choose between a global installation (requiring administrative privileges) or a local user path installation [docs/getting-started.md:19-21]().
- **Global Path**: `C:\Program Files\Vector35\BinaryNinja` [docs/guide/index.md:15-15]()
- **User Path**: `%LOCALAPPDATA%\Vector35\BinaryNinja` [docs/guide/index.md:16-16]()
- **Silent Install**: Use the `/S` flag with the installer (NSIS-based) [docs/guide/index.md:18-19]().

### macOS
Installation is performed by dragging the app bundle from the DMG to the desired location, typically `/Applications/Binary Ninja.app` [docs/getting-started.md:15-17](), [docs/guide/index.md:13-13]().

### Linux
Binary Ninja is distributed as a ZIP archive. Because Linux installation locations vary, users unzip it to a preferred directory [docs/getting-started.md:11-13](). Post-extraction, the `linux-setup.sh` script should be run to configure the system environment [docs/guide/index.md:68-71]().

#### The linux-setup.sh Script
This script performs four primary integration tasks [scripts/linux-setup.sh:3-9]():
1. Creates a `.desktop` file for application launching.
2. Registers a MIME type for `.bndb` (Binary Ninja Database) files.
3. Registers the `binaryninja:` URL handler.
4. Configures the Python path using `install_api.py`.

```mermaid
graph TD
    subgraph "linux-setup.sh Execution"
        Start["Start Script"] --> SetVars["setvars(): Initialize Paths"]
        SetVars --> Choice{User Flags}
        
        Choice -->|"-d"| Desktop["createdesktopfile(): .desktop & MIME associations"]
        Choice -->|"-m"| Mime["createmime(): XML MIME info & Icons"]
        Choice -->|"-l"| LastRun["lastrun(): Write BNPATH to ~/.binaryninja/lastrun"]
        Choice -->|"-p"| PyPath["pythonpath(): Call install_api.py"]
        
        Desktop --> Trusted["settrusted(): Mark executable for GNOME"]
    end
```
**Sources:** [scripts/linux-setup.sh:12-243]()

## Licensing

Binary Ninja requires a license key upon first launch [docs/getting-started.md:23-25](). The license governs available features, such as headless operation (Commercial/Ultimate only) [docs/guide/troubleshooting.md:52-53]().

### License Types and Storage
- **File Location**: The license is stored as `license.dat` in the base of the **User Folder** [docs/guide/index.md:60-67]().
- **Editions**: Includes Non-Commercial (Named/Computer), Commercial (Named/Computer), Ultimate, and Enterprise [mkdocs.yml:158-167]().
- **Headless Licensing**: For automated environments, the license can be set in-memory using the `core_set_license` API to avoid leaving a file on disk [docs/dev/batch.md:131-135]().

## User Directories and Configuration

Binary Ninja distinguishes between the **Binary Path** (read-only application files) and the **User Folder** (writable configuration and plugins) [docs/guide/index.md:7-8]().

### User Folder Locations
- **macOS**: `~/Library/Application Support/Binary Ninja`
- **Linux**: `~/.binaryninja`
- **Windows**: `%APPDATA%\Binary Ninja`

The user folder contains critical state files [docs/guide/index.md:28-39]():
- `settings.json`: Global user preferences.
- `plugins/`: Manually installed plugins.
- `repositories/`: Plugins managed via the Plugin Manager.
- `lastrun`: A text file containing the path of the last used Binary Ninja binary [docs/guide/index.md:34-34]().

**Sources:** [docs/guide/index.md:24-53]()

## Python API Setup

The Python API allows Binary Ninja to be used as a library. The `install_api.py` script is the primary tool for linking a system Python interpreter to the Binary Ninja core.

### The install_api.py Script
This script creates a `binaryninja.pth` file in the Python `site-packages` directory. This `.pth` file points to the `python` and `python3` directories within the Binary Ninja installation [scripts/install_api.py:167-170]().

```mermaid
graph LR
    subgraph "Python Environment"
        Interpreter["Python Interpreter"]
        SitePkgs["site-packages/"]
    end

    subgraph "Binary Ninja Install"
        CorePath["/path/to/binaryninja/python"]
        UIPath["/path/to/binaryninja/python3"]
    end

    subgraph "Linkage"
        PTH["binaryninja.pth"]
    end

    Interpreter --> SitePkgs
    PTH -- "contains" --> CorePath
    PTH -- "contains" --> UIPath
    SitePkgs -- "loads" --> PTH
```
**Sources:** [scripts/install_api.py:102-172]()

### Installation Procedures
1. **Interactive (Default)**: The script attempts to find the Binary Ninja installation relative to its own location. If it fails, it prompts the user for the path [scripts/install_api.py:113-136]().
2. **User Site**: Installs to `getusersitepackages()`, which does not require root [scripts/install_api.py:155-162]().
3. **Root/System**: Using `--install-on-root` installs to the global `getsitepackages()` [scripts/install_api.py:138-145]().
4. **Virtual Environments**: Automatically detects if it is running in a `virtualenv` and installs to that environment's site-packages [scripts/install_api.py:150-153]().

### Validation
The script validates the path by attempting to import `binaryninja` and checking the `core_version()` [scripts/install_api.py:77-99]().

## Settings and Initial Configuration

Binary Ninja uses a hierarchical settings system [docs/guide/settings.md:9-16]():
1. **User Settings**: Global overrides stored in `settings.json`.
2. **Project Settings**: Folder-specific settings stored in `.binaryninja/settings.json`.
3. **Resource Settings**: Stored within a `.bndb` for a specific file or function.

### Setting Scopes in Code
Settings are managed via the `Settings` class, which interacts with various `SettingsScope` values (User, Project, Resource) [python/scriptingprovider.py:53-55]().

**Sources:** [docs/guide/settings.md:1-31]()

---

# Page: Headless Operation

# Headless Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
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
- [enterprise.cpp](enterprise.cpp)
- [enterprise.h](enterprise.h)
- [examples/enterprise_test/CMakeLists.txt](examples/enterprise_test/CMakeLists.txt)
- [examples/enterprise_test/src/enterprise_test.cpp](examples/enterprise_test/src/enterprise_test.cpp)
- [examples/triage/librariesinfo.cpp](examples/triage/librariesinfo.cpp)
- [examples/triage/librariesinfo.h](examples/triage/librariesinfo.h)
- [exceptions.cpp](exceptions.cpp)
- [mkdocs.yml](mkdocs.yml)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/collaboration/__init__.py](python/collaboration/__init__.py)
- [python/enterprise.py](python/enterprise.py)
- [python/log.py](python/log.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [rust/src/enterprise.rs](rust/src/enterprise.rs)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)
- [ui/metadatachoicedialog.h](ui/metadatachoicedialog.h)
- [ui/preview.h](ui/preview.h)

</details>



Headless operation enables Binary Ninja to run without a graphical user interface, making it suitable for automated analysis, scripting, continuous integration, and server-side deployment. This mode provides programmatic access to all core analysis capabilities through the Python, Rust, or C++ APIs.

For information about the UI-enabled mode and interactive features, see [User Interface System](#5). For plugin development that works in both modes, see [Plugin and Extension System](#6).

## Overview

Headless operation requires explicit initialization before any Binary Ninja functionality can be used. The initialization process handles:

- Core analysis engine setup
- License validation and acquisition
- Plugin loading (bundled, user, and repository plugins)
- Threading configuration (worker thread count and main thread handlers)
- Binary Ninja directory configuration

In Python, the primary entry point is `binaryninja.load()`, which implicitly initializes the core if it has not been done already. In Rust and C++, initialization is typically explicit.

**Sources**: [python/scriptingprovider.py:159-160](), [rust/src/headless.rs:1-85](), [binaryninjaapi.cpp:46-49]()

## Architecture

The following diagram illustrates the transition from a script execution to the core analysis engine in a headless environment.

```mermaid
graph TB
    subgraph "Headless Initialization Flow"
        Start["Script Start / binaryninja.load()"]
        CheckUI["Check BNIsUIEnabled()"]
        
        subgraph "Core Initialization"
            InitPlugins["BNInitPlugins(allowUserPlugins)"]
            SetLicense["core_set_license() / BNSetLicense()"]
            CheckEnt{"Enterprise?"}
            Checkout["BNInitializeEnterpriseServer()"]
        end

        subgraph "Worker Management"
            WorkerCount["set_worker_thread_count()"]
            ThreadAction["WorkerThreadActionContext"]
        end

        subgraph "Scripting Bridge"
            ScriptInstance["ScriptingInstance"]
            OutputListener["ScriptingOutputListener"]
        end
    end
    
    Start --> CheckUI
    CheckUI -->|"UI Disabled"| InitPlugins
    InitPlugins --> SetLicense
    SetLicense --> CheckEnt
    CheckEnt -->|"Yes"| Checkout
    CheckEnt -->|"No"| WorkerCount
    WorkerCount --> ScriptInstance
    ScriptInstance --> OutputListener
```

**Sources**: [binaryninjaapi.cpp:281-284](), [python/scriptingprovider.py:136-163](), [rust/src/headless.rs:54-236](), [python/enterprise.py:30-35]()

## Core Functions and Initialization

### Loading and Analysis
The most common way to start a headless session in Python is via `binaryninja.load()`. This function handles file format detection, architecture resolution, and triggers initial analysis.

| Function | Language | Description |
|----------|----------|-------------|
| `binaryninja.load()` | Python | Loads a binary and returns a `BinaryView`. Triggers `update_analysis_and_wait()` by default. |
| `BNInitPlugins` | C/C++ | Initializes the plugin system. [binaryninjaapi.cpp:46-49]() |
| `BNSetLicense` | C/C++ | Sets the license data for the current process. |
| `BNInitializeEnterpriseServer` | C/C++ | Initializes connection to Enterprise server for license checkout. [python/enterprise.py:30-35]() |

### Threading and Parallelization
In headless mode, Binary Ninja uses a pool of worker threads for analysis. Programmers can control the scale of parallelization to match their hardware.

- **`set_worker_thread_count(count)`**: Sets the number of background threads used for analysis. Increasing this can speed up batch processing on many-core systems.
- **`WorkerThreadActionContext`**: A structure used to wrap actions performed on background threads. [binaryninjaapi.cpp:28-31]()

### License Management
For automated environments (CI/CD), licenses can be set programmatically using `core_set_license`.

- **Commercial/Ultimate**: Supports full headless operation and batch processing. [docs/guide/troubleshooting.md:52-53]()
- **Non-Commercial**: Does not support headless processing; attempts to use it will result in license errors. [docs/guide/troubleshooting.md:67-68]()

**Sources**: [docs/guide/troubleshooting.md:52-53](), [docs/guide/troubleshooting.md:67-68](), [binaryninjaapi.cpp:28-31]()

## Scripting and Automation Bridge

Headless operation relies on the `ScriptingProvider` and `ScriptingInstance` classes to bridge the C++ core with high-level languages like Python.

```mermaid
graph LR
    subgraph "Code Entity Space"
        BNS["BNScriptingInstanceCallbacks"]
        SI["ScriptingInstance"]
        SOL["ScriptingOutputListener"]
        PI["PythonScriptingInstance"]
    end

    subgraph "Data Flow"
        Input["executeScriptInput"]
        Output["notify_output"]
        Error["notify_error"]
    end

    SI -->|wraps| BNS
    PI --|> SI
    SI -->|notifies| SOL
    Input --> PI
    PI --> Output
    PI --> Error
```

### Key Components
- **`ScriptingInstance`**: Manages the lifecycle of a scripting session, including input execution and current view state. [python/scriptingprovider.py:136-163]()
- **`ScriptingOutputListener`**: Captures output, warnings, and errors from the analysis engine to be redirected to logs or stdout. [python/scriptingprovider.py:85-93]()
- **`_ThreadActionContext`**: Ensures that Python callbacks from worker threads are executed within the correct interpreter context. [python/scriptingprovider.py:62-72]()

**Sources**: [python/scriptingprovider.py:62-72](), [python/scriptingprovider.py:85-93](), [python/scriptingprovider.py:136-163]()

## Enterprise and Floating Licenses

In high-scale headless environments (e.g., a cluster of analysis workers), the Ultimate edition provides floating license support via the Enterprise module.

1. **Initialization**: Call `enterprise.initialize()` to prepare the server connection. [python/enterprise.py:30-35]()
2. **Authentication**: Use `authenticate_with_credentials` or `authenticate_with_token`. [python/enterprise.py:57-83]()
3. **License Checkout**: Acquire a floating license for a specific duration using `update_license(duration)`. [python/enterprise.py:260-263]()
4. **Automatic Renewal**: The core handles license heartbeats while the process is active.

**Sources**: [python/enterprise.py:30-35](), [python/enterprise.py:57-83](), [python/enterprise.py:260-263]()

## Batch Processing Patterns

When processing thousands of binaries, the following pattern is recommended to ensure stability and performance:

1. **Initialize Core**: Call `BNInitPlugins(True)` once.
2. **Configure Threads**: Use `set_worker_thread_count` based on available CPU cores.
3. **Loop over Files**:
    - Load binary using `load(path, options=...)`.
    - Perform specific analysis tasks (e.g., extracting MLIL/HLIL).
    - **Explicit Cleanup**: Ensure the `BinaryView` is closed to release memory.
4. **Shutdown**: Call `BNShutdown()` (or allow process exit) to clean up all core resources.

**Sources**: [binaryninjaapi.cpp:46-49](), [docs/guide/troubleshooting.md:73-75]()

## Troubleshooting Headless Mode

| Issue | Cause | Resolution |
|-------|-------|------------|
| License invalid in command-line | Using Non-Commercial edition | Upgrade to Commercial or Ultimate. [docs/guide/troubleshooting.md:67-68]() |
| Plugins not loading | User plugins disabled | Set `allowUserPlugins=True` in `InitPlugins`. [binaryninjaapi.cpp:46-49]() |
| Database locked | Multiple headless instances | Ensure only one process opens a `.bndb` at a time. [docs/guide/troubleshooting.md:73-75]() |
| Python path issues | Incorrect interpreter | Use `linux-setup.sh` or check `BN_USER_DIRECTORY`. [docs/getting-started.md:13-14]() |

**Sources**: [docs/getting-started.md:13-14](), [docs/guide/troubleshooting.md:67-68](), [docs/guide/troubleshooting.md:73-75](), [binaryninjaapi.cpp:46-49]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [mkdocs.yml](mkdocs.yml)
- [python/log.py](python/log.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [python/settings.py](python/settings.py)
- [rust/src/command.rs](rust/src/command.rs)
- [rust/src/settings.rs](rust/src/settings.rs)
- [rust/src/tags.rs](rust/src/tags.rs)
- [settings.cpp](settings.cpp)

</details>



This page documents Binary Ninja's settings system architecture, hierarchy, and programmatic access for plugin developers. For user-facing settings documentation and the complete settings reference, see the [Settings User Guide](docs/guide/settings.md).

## Purpose and Scope

This document covers the technical aspects of Binary Ninja's settings and configuration system:

- Settings hierarchy and scope resolution
- Storage locations and file formats
- Programmatic API access for plugins
- Creating custom plugin settings
- Configuration through environment variables

For installation and setup procedures, see [Installation and Setup](docs/getting-started.md:7-22). For headless operation configuration, see [Headless Operation](docs/dev/batch.md:1-50).

## Settings Architecture

Binary Ninja implements a hierarchical settings system where configuration values can be defined at multiple scopes, with more specific scopes overriding more general ones. The `Settings` class (defined in [python/settings.py:31]()) manages these schemas and their values.

### Settings Hierarchy

**Settings Resolution Order**: Default → User → Project → Resource (most specific wins).

| Setting Level | Settings Scope | Preference | Storage |
| :--- | :--- | :--- | :--- |
| Default | `SettingsDefaultScope` | Lowest | Settings Schema |
| User | `SettingsUserScope` | - | `<User Directory>/settings.json` |
| Project | `SettingsProjectScope` | - | `<Project Directory>/settings.json` |
| Resource | `SettingsResourceScope` | Highest | Raw BinaryView (Storage in BNDB) |

Sources: [python/settings.py:51-58](), [docs/guide/settings.md:9-16]()

### Scope Resolution and Code Entities

The following diagram maps the natural language concept of "Settings Scopes" to the specific code entities in the `binaryninja` API.

**Settings Scope Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPref["User Preference"]
        ProjConfig["Project Configuration"]
        ResSpecific["Binary/Function Specific"]
    end

    subgraph "Code Entity Space"
        direction LR
        SettingsScope["enum SettingsScope"]
        SUser["SettingsUserScope"]
        SProject["SettingsProjectScope"]
        SResource["SettingsResourceScope"]
        
        SettingsClass["class Settings"]
        GetScope["get_bool_with_scope()"]
    end

    UserPref --> SUser
    ProjConfig --> SProject
    ResSpecific --> SResource
    
    SUser -- member of --> SettingsScope
    SProject -- member of --> SettingsScope
    SResource -- member of --> SettingsScope
    
    SettingsClass -- uses --> SettingsScope
    GetScope -- returns --> SettingsScope
```

Sources: [python/settings.py:25](), [python/scriptingprovider.py:55](), [python/scriptingprovider.py:819-821]()

## File Locations and Storage

### Settings Files

Binary Ninja stores settings in multiple locations depending on the scope:

| File | Scope | Location |
| :--- | :--- | :--- |
| `settings.json` | `SettingsUserScope` | [User Folder](docs/guide/index.md:24-38) |
| `.binaryninja/settings.json` | `SettingsProjectScope` | Project Folder (Anywhere except User Folder) |
| `*.bndb` | `SettingsResourceScope` | The analysis database itself |
| QSettings | UI State | Platform-specific (e.g., Registry on Windows, Plist on macOS) |

Sources: [docs/guide/settings.md:13-15](), [docs/guide/index.md:38](), [docs/guide/index.md:54-59]()

### Environment Variable Overrides

Several environment variables can override default behavior, useful for automation or troubleshooting:

| Variable | Purpose |
| :--- | :--- |
| `BN_USER_DIRECTORY` | Overrides the default [User Folder](docs/guide/index.md:26) location. |
| `BN_DISABLE_USER_SETTINGS` | Launches Binary Ninja without relying on any user settings. [docs/guide/troubleshooting.md:24]() |
| `BN_DISABLE_USER_PLUGINS` | Disables all user plugins at load time. [docs/guide/troubleshooting.md:24]() |
| `BN_QSETTINGS_POSTFIX` | Uses a different QSettings file for testing or profiles. [docs/guide/index.md:56]() |

Sources: [docs/guide/index.md:26-56](), [docs/guide/troubleshooting.md:22-30]()

## Programmatic Settings API

### The Settings Class

The `Settings` class provides the primary interface for interacting with the configuration system. Each instance is identified by an `instance_id` (default is `'default'`) which identifies a schema [python/settings.py:38-43]().

**Data Flow: Setting Retrieval**
```mermaid
graph LR
    API_Call["Settings.get_string(key)"] --> Core_Query["BNSettingsGetString()"]
    Core_Query --> Scope_Check{"Check Scopes"}
    Scope_Check -- 1st --> Resource["Resource Scope (BNDB)"]
    Scope_Check -- 2nd --> Project["Project Scope (JSON)"]
    Scope_Check -- 3rd --> User["User Scope (JSON)"]
    Scope_Check -- 4th --> Default["Default (Schema)"]
    Resource -- found --> Return["Return Value"]
    Project -- found --> Return
    User -- found --> Return
    Default -- found --> Return
```

Sources: [python/settings.py:31-60](), [settings.cpp:251-260]()

### Reading and Writing Settings

#### Python API Usage
```python
from binaryninja import Settings

settings = Settings()

# Basic retrieval (returns highest priority value)
val = settings.get_bool("analysis.autorun")

# Retrieval with scope info
value, scope = settings.get_string_with_scope("python.interpreter")

# Setting a value (must specify scope)
settings.set_bool("analysis.autorun", False, SettingsScope.SettingsUserScope)
```

Sources: [python/scriptingprovider.py:819-821](), [python/scriptingprovider.py:914-929]()

#### C++ API Usage
The C++ API uses template methods for type-safe access:
```cpp
#include "binaryninjaapi.h"
using namespace BinaryNinja;

Ref<Settings> settings = Settings::Instance();
bool autorun = settings->Get<bool>("analysis.autorun");
```

Sources: [settings.cpp:20-27](), [settings.cpp:223-230]()

## Resource Settings and Analysis Configuration

### BinaryView Resource Settings
To ensure reproducible analysis, when a file is opened, all analysis settings are serialized into the `BinaryView`'s `SettingsResourceScope` [docs/guide/settings.md:34](). This snapshot prevents future changes to global User settings from altering the analysis of an existing database.

### Function Settings and Context Menu
Binary Ninja supports function-level overrides. These use an inheritance-based model: functions inherit from the `BinaryView` unless explicitly overridden [docs/guide/settings.md:51]().

**Function Settings Hierarchy**
```mermaid
graph TD
    BV["BinaryView Resource Settings"]
    FN["Function Resource Settings"]
    Quick["Quick Settings (Boolean Toggles)"]
    Workflow["Workflow Eligibility"]

    BV --> FN
    FN --> Quick
    FN --> Workflow
```

Sources: [docs/guide/settings.md:43-69]()

## Creating Custom Settings for Plugins

Plugins can extend the default schema by registering new groups and settings. This allows plugin configurations to appear natively in the Binary Ninja Settings UI [python/settings.py:45]().

### Registration Format
Settings are defined using a JSON property string:

| Property | Description |
| :--- | :--- |
| `title` | Concise UI title. |
| `type` | `array`, `boolean`, `number`, `string`, or `object`. |
| `default` | Optimal default value. |
| `description` | Detailed help text. |
| `enum` | Array of valid string options. |

Sources: [python/settings.py:65-86](), [settings.cpp:48-51]()

### Example: Plugin Setting Registration
```python
settings = Settings()
settings.register_group("my_plugin", "My Plugin Settings")
settings.register_setting("my_plugin.enable_feature", '{"title": "Enable Feature", "type": "boolean", "default": true, "description": "Enables the custom analysis pass."}')
```

Sources: [python/settings.py:43](), [settings.cpp:42-51]()

## Analysis Configuration

Many analysis behaviors are controlled via settings in the `analysis` group. Key settings include:

- `analysis.mode`: Controls the depth of analysis (e.g., `full`, `basic`).
- `analysis.limits.workerThreadCount`: Sets the number of background threads for analysis [docs/dev/batch.md:3]().
- `analysis.initialAnalysisHold`: If true, prevents analysis from starting immediately on load [docs/dev/batch.md:94]().

Sources: [docs/guide/settings.md:99-105](), [docs/dev/batch.md:3-94]()

---

# Page: Architecture Plugin Development

# Architecture Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arm64/README.md](arch/arm64/README.md)
- [arch/arm64/arch_arm64.cpp](arch/arm64/arch_arm64.cpp)
- [arch/arm64/arm64test.py](arch/arm64/arm64test.py)
- [arch/arm64/disassembler/disasm_test.py](arch/arm64/disassembler/disasm_test.py)
- [arch/arm64/disassembler/format.c](arch/arm64/disassembler/format.c)
- [arch/arm64/disassembler/regs.c](arch/arm64/disassembler/regs.c)
- [arch/arm64/disassembler/test_cases.txt](arch/arm64/disassembler/test_cases.txt)
- [arch/arm64/il.cpp](arch/arm64/il.cpp)
- [arch/arm64/il.h](arch/arm64/il.h)
- [arch/arm64/il_macros.h](arch/arm64/il_macros.h)
- [arch/arm64/misc/neon_intrins.c](arch/arm64/misc/neon_intrins.c)
- [arch/arm64/neon_intrinsics.cpp](arch/arm64/neon_intrinsics.cpp)
- [arch/arm64/neon_intrinsics.h](arch/arm64/neon_intrinsics.h)
- [arch/arm64/test_gen.py](arch/arm64/test_gen.py)
- [arch/armv7/CMakeLists.txt](arch/armv7/CMakeLists.txt)
- [arch/armv7/arch_armv7.cpp](arch/armv7/arch_armv7.cpp)
- [arch/armv7/armv7_disasm/armv7.c](arch/armv7/armv7_disasm/armv7.c)
- [arch/armv7/armv7_disasm/armv7.h](arch/armv7/armv7_disasm/armv7.h)
- [arch/armv7/il.h](arch/armv7/il.h)
- [arch/armv7/thumb2_disasm/arch_thumb2.cpp](arch/armv7/thumb2_disasm/arch_thumb2.cpp)
- [arch/armv7/thumb2_disasm/disassembler.cpp](arch/armv7/thumb2_disasm/disassembler.cpp)
- [arch/armv7/thumb2_disasm/il_thumb2.cpp](arch/armv7/thumb2_disasm/il_thumb2.cpp)
- [arch/armv7/thumb2_disasm/test.py](arch/armv7/thumb2_disasm/test.py)
- [arch/mips/CMakeLists.txt](arch/mips/CMakeLists.txt)
- [arch/mips/arch_mips.cpp](arch/mips/arch_mips.cpp)
- [arch/mips/il.cpp](arch/mips/il.cpp)
- [arch/mips/il.h](arch/mips/il.h)
- [arch/mips/mips/mips.c](arch/mips/mips/mips.c)
- [arch/mips/mips/mips.h](arch/mips/mips/mips.h)
- [arch/mips/mips/test.c](arch/mips/mips/test.c)
- [arch/powerpc/CMakeLists.txt](arch/powerpc/CMakeLists.txt)
- [arch/powerpc/arch_ppc.cpp](arch/powerpc/arch_ppc.cpp)
- [arch/powerpc/disassembler.cpp](arch/powerpc/disassembler.cpp)
- [arch/powerpc/disassembler.h](arch/powerpc/disassembler.h)
- [arch/powerpc/il.cpp](arch/powerpc/il.cpp)
- [arch/powerpc/il.h](arch/powerpc/il.h)
- [arch/powerpc/test_disasm.cpp](arch/powerpc/test_disasm.cpp)
- [arch/powerpc/util.h](arch/powerpc/util.h)
- [arch/x86/arch_x86.cpp](arch/x86/arch_x86.cpp)
- [base/compiler.h](base/compiler.h)
- [cmake/FindBinaryNinjaCore.cmake](cmake/FindBinaryNinjaCore.cmake)
- [cmake/FindBinaryNinjaUI.cmake](cmake/FindBinaryNinjaUI.cmake)
- [defaultarch.cpp](defaultarch.cpp)
- [defaultarch/CMakeLists.txt](defaultarch/CMakeLists.txt)
- [defaultarch/plugin.cpp](defaultarch/plugin.cpp)
- [docs/about/index.md](docs/about/index.md)
- [docs/about/privacy.md](docs/about/privacy.md)
- [docs/dev/archplatform-disassembly.md](docs/dev/archplatform-disassembly.md)
- [docs/dev/archplatform-lifting.md](docs/dev/archplatform-lifting.md)
- [docs/dev/archplatform-platform.md](docs/dev/archplatform-platform.md)
- [docs/dev/bnil-hlil.md](docs/dev/bnil-hlil.md)
- [docs/dev/bnil-llil.md](docs/dev/bnil-llil.md)
- [docs/dev/bnil-mlil.md](docs/dev/bnil-mlil.md)
- [docs/dev/bnil-modifying.md](docs/dev/bnil-modifying.md)
- [docs/dev/bnil-overview.md](docs/dev/bnil-overview.md)
- [docs/dev/flags.md](docs/dev/flags.md)
- [docs/dev/typelibraries.md](docs/dev/typelibraries.md)
- [docs/guide/types/attributes.md](docs/guide/types/attributes.md)
- [lang/c/CMakeLists.txt](lang/c/CMakeLists.txt)
- [lang/rust/CMakeLists.txt](lang/rust/CMakeLists.txt)
- [platform/decree/CMakeLists.txt](platform/decree/CMakeLists.txt)
- [platform/efi/CMakeLists.txt](platform/efi/CMakeLists.txt)
- [platform/efi/LICENSE](platform/efi/LICENSE)
- [platform/efi/README.md](platform/efi/README.md)
- [platform/efi/platform_efi.cpp](platform/efi/platform_efi.cpp)
- [platform/freebsd/CMakeLists.txt](platform/freebsd/CMakeLists.txt)
- [platform/linux/CMakeLists.txt](platform/linux/CMakeLists.txt)
- [platform/linux/platform_linux.cpp](platform/linux/platform_linux.cpp)
- [platform/mac/CMakeLists.txt](platform/mac/CMakeLists.txt)
- [platform/windows/CMakeLists.txt](platform/windows/CMakeLists.txt)
- [rust/build.rs](rust/build.rs)
- [stubs/CMakeLists.txt](stubs/CMakeLists.txt)
- [stubs/generate_stubs.py](stubs/generate_stubs.py)

</details>



Architecture plugins are the foundation of Binary Ninja's analysis engine, providing the necessary logic to decode machine code, lift it to Intermediate Language (IL), and define the execution environment of a processor. This guide covers the implementation of custom architectures by subclassing the `Architecture` class and integrating with the Binary Ninja core.

## Architecture Implementation Overview

Implementing a new architecture involves providing several key components: disassembly, register definitions, flag handling, and lifting to Low Level IL (LLIL).

### Core Class: Architecture

Every architecture plugin must inherit from the `Architecture` class defined in `binaryninjaapi.h`. This class serves as the interface between the core analysis engine and the specific processor logic.

| Function | Purpose |
| :--- | :--- |
| `GetAddressSize` | Returns the size of a pointer in bytes (e.g., 4 for x86, 8 for ARM64). |
| `GetDefaultEndianness` | Returns `LittleEndian` or `BigEndian`. |
| `GetRegisters` | Returns a list of all registers available in the architecture. |
| `GetFullWidthRegisters` | Returns the set of registers that are not sub-registers of others. |
| `GetInstructionInfo` | Provides length and branch information for an instruction. |
| `GetInstructionText` | Disassembles a buffer into human-readable tokens. |
| `GetInstructionLowLevelIL` | Lifts a native instruction into LLIL expressions. |

**Sources:** `[arch/mips/arch_mips.cpp:183-204]()`, `[arch/x86/arch_x86.cpp:11-15]()`

### Data Flow: Native to HLIL

The transformation from raw bytes to decompiled code follows a strict pipeline. Architecture plugins are primarily responsible for the first two stages.

```mermaid
graph TD
    subgraph "Architecture Plugin Space"
        A["Raw Bytes"] -->|Disassemble| B["Instruction Tokens"]
        A -->|Lift| C["Lifted IL"]
    end
    subgraph "Core Analysis Space"
        C --> D["Low Level IL (LLIL)"]
        D --> E["Medium Level IL (MLIL)"]
        E --> F["High Level IL (HLIL)"]
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
```
**Sources:** `[docs/dev/bnil-overview.md:1-15]()`, `[docs/dev/bnil-llil.md:7-10]()`

## Disassembly and Instruction Info

The `GetInstructionInfo` function is critical for function discovery. It must populate an `InstructionInfo` object with the instruction's length and any branch targets.

### Branch Types
Architectures define control flow using `BranchType` constants:
* `UnconditionalBranch`: Direct jumps.
* `FalseBranch` / `TrueBranch`: Conditional jumps.
* `CallDestination`: Function calls.
* `FunctionReturn`: Return instructions.

**Sources:** `[arch/mips/arch_mips.cpp:205-230]()`, `[arch/armv7/arch_armv7.cpp:48-107]()`

## Lifting to Low Level IL (LLIL)

Lifting is the process of translating native semantics into `LowLevelILInstruction` objects. This allows Binary Ninja's dataflow and decompilation engines to work independently of the specific CPU.

### LLIL Instruction Structure
LLIL is an expression-tree-based IR. For example, a register-to-register add `add rax, rbx` is represented as a `LLIL_SET_REG` operation where the source is an `LLIL_ADD` operation.

```mermaid
graph TD
    subgraph "LLIL Expression Tree: rax = rax + rbx"
        ROOT["LLIL_SET_REG (dest: rax)"]
        ADD["LLIL_ADD"]
        RAX["LLIL_REG (rax)"]
        RBX["LLIL_REG (rbx)"]
        
        ROOT --> ADD
        ADD --> RAX
        ADD --> RBX
    end
```
**Sources:** `[docs/dev/bnil-llil.md:56-73]()`, `[arch/arm64/il.cpp:193-210]()`

### Implementation Example (MIPS)
In `arch/mips/il.cpp`, lifting is handled by mapping native opcodes to LLIL function calls:
* `il.Add(size, src, dest)`: Creates an addition expression.
* `il.SetRegister(size, reg, expr)`: Assigns an expression to a register.
* `il.LowPart(size, expr)`: Extracts sub-register bits.

**Sources:** `[arch/mips/il.cpp:21-46]()`, `[arch/arm64/il.cpp:133-166]()`

## Flag Handling

Binary Ninja uses a "Flag Role" system to manage status flags (like Zero, Carry, Negative). 

1. **Flag Groups**: Architectures define groups of flags that are updated together (e.g., `nzcv` on ARM64).
2. **Flag Write Types**: Instructions specify which flags they modify (e.g., `IL_FLAG_WRITE_ALL`).
3. **Flag Roles**: Mapping specific flags to semantic roles like `ZeroFlagRole` or `CarryFlagRole`.

**Sources:** `[arch/arm64/il.cpp:14-25]()`, `[docs/dev/flags.md:1-20]()`

## Calling Conventions and Platforms

An Architecture is not complete without a `Platform` and `CallingConvention`. 

### Calling Convention Registration
Calling conventions define which registers are used for arguments and return values.
```cpp
cc = arch->GetCallingConventionByName("sysv");
if (cc)
{
    RegisterDefaultCallingConvention(cc);
    RegisterCdeclCallingConvention(cc);
}
```
**Sources:** `[platform/linux/platform_linux.cpp:18-36]()`, `[docs/guide/types/attributes.md:100-115]()`

### Platform Association
The `Platform` class associates an `Architecture` with an operating system environment, enabling the core to resolve system calls and standard library types.

| Platform | Architecture | Common Calling Conventions |
| :--- | :--- | :--- |
| `linux-x86_64` | `x86_64` | `sysv`, `linux-syscall` |
| `linux-aarch64` | `arm64` | `cdecl`, `linux-syscall` |
| `linux-mips` | `mips32` | `o32`, `linux-syscall` |

**Sources:** `[platform/linux/platform_linux.cpp:82-107]()`, `[platform/linux/platform_linux.cpp:177-202]()`, `[platform/linux/platform_linux.cpp:249-274]()`

## Reference Implementations

The `binaryninja-api` repository includes full source code for several production-grade architectures. These serve as the primary reference for developers:

* **ARM64**: `arch/arm64/arch_arm64.cpp` and `arch/arm64/il.cpp`.
* **x86 / x86_64**: `arch/x86/arch_x86.cpp`.
* **ARMv7 / Thumb2**: `arch/armv7/arch_armv7.cpp` and `arch/armv7/thumb2_disasm/il_thumb2.cpp`.
* **MIPS**: `arch/mips/arch_mips.cpp` and `arch/mips/il.cpp`.
* **PowerPC**: `arch/powerpc/arch_ppc.cpp` and `arch/powerpc/il.cpp`.

**Sources:** `[arch/arm64/arch_arm64.cpp:1-50]()`, `[arch/x86/arch_x86.cpp:1-50]()`, `[arch/mips/arch_mips.cpp:183-200]()`, `[arch/armv7/thumb2_disasm/il_thumb2.cpp:1-40]()`

---

# Page: Specialized Analysis Features

# Specialized Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/c/pseudoc.cpp](lang/c/pseudoc.cpp)
- [lang/c/pseudoc.h](lang/c/pseudoc.h)
- [lang/rust/pseudorust.cpp](lang/rust/pseudorust.cpp)
- [lang/rust/pseudorust.h](lang/rust/pseudorust.h)
- [languagerepresentation.cpp](languagerepresentation.cpp)
- [objectivec/objc.cpp](objectivec/objc.cpp)
- [objectivec/objc.h](objectivec/objc.h)
- [python/examples/pseudo_python.py](python/examples/pseudo_python.py)
- [python/languagerepresentation.py](python/languagerepresentation.py)
- [python/lineformatter.py](python/lineformatter.py)
- [view/macho/objc.cpp](view/macho/objc.cpp)
- [view/macho/objc.h](view/macho/objc.h)
- [view/sharedcache/core/ObjC.cpp](view/sharedcache/core/ObjC.cpp)
- [view/sharedcache/core/ObjC.h](view/sharedcache/core/ObjC.h)

</details>



Binary Ninja provides advanced analysis capabilities that extend beyond standard disassembly and IL lifting. These features include high-level language decompilation, specialized support for Apple-ecosystem languages (Objective-C and Swift), and dedicated tools for firmware and embedded systems.

## Specialized Analysis Architecture

The following diagram illustrates how specialized analysis components interface with the core High Level IL (HLIL) and BinaryView systems to produce high-level representations.

### Analysis Pipeline Overview
```mermaid
graph TD
    subgraph "Code Entity Space"
        BV["BinaryView (Binary Data)"]
        HLIL["HighLevelILFunction"]
        LRF["LanguageRepresentationFunction"]
        TE["HighLevelILTokenEmitter"]
    end

    subgraph "Specialized Modules"
        OBJCP["ObjCProcessor"]
        MACHO_OBJCP["MachoObjCProcessor"]
        PS_C["PseudoCFunction"]
        PS_RUST["PseudoRustFunction"]
    end

    BV --> MACHO_OBJCP
    MACHO_OBJCP --> OBJCP
    OBJCP -->|Type Recovery| HLIL
    HLIL --> LRF
    LRF --> PS_C
    LRF --> PS_RUST
    PS_C --> TE
    PS_RUST --> TE
    TE -->|"Final Decompiled Output"| UI["User Interface"]
```
**Sources:** [objectivec/objc.cpp:124-156](), [lang/c/pseudoc.cpp:9-17](), [lang/rust/pseudorust.cpp:10-14](), [python/languagerepresentation.py:41-49]()

---

## Decompilation and Language Representation
The decompilation system transforms `HighLevelILFunction` objects into human-readable code. This is managed by the `LanguageRepresentationFunction` class, which uses a `HighLevelILTokenEmitter` to generate structured text tokens.

*   **Pseudo-C and Pseudo-Rust:** Core implementations that render HLIL as C or Rust syntax. For example, `PseudoCFunction` handles C-specific brace requirements [lang/c/pseudoc.cpp:20-30]() and pointer-to-string annotations [lang/c/pseudoc.cpp:59-84]().
*   **Token Emitter:** The `HighLevelILTokenEmitter` provides a high-level API for managing indentation, scopes, and collapsing regions [python/languagerepresentation.py:56-110]().

For details, see [Decompilation and Language Representation](#9.1).

**Sources:** [lang/c/pseudoc.h:6-93](), [lang/rust/pseudorust.h:5-69](), [python/languagerepresentation.py:41-175]()

---

## Objective-C and Swift Analysis
Binary Ninja includes deep integration for Apple's runtime environments. The `ObjCProcessor` and its specialized subclasses (like `MachoObjCProcessor` and `SharedCacheObjCProcessor`) automate the recovery of class hierarchies, methods, and properties.

*   **Metadata Recovery:** Automatically parses structures like `class_ro_t` and `category_t` to recover class names and method implementations [objectivec/objc.h:66-93]().
*   **Method Handling:** Specialized logic handles relative method selectors used in modern Mach-O binaries and the dyld shared cache [view/sharedcache/core/ObjC.cpp:95-111]().
*   **Symbol Recovery:** Translates internal Objective-C symbols (e.g., `_OBJC_CLASS_$_`) into clean class names [objectivec/objc.cpp:68-82]().

For details, see [Objective-C and Swift Analysis](#9.2).

**Sources:** [objectivec/objc.cpp:137-156](), [view/macho/objc.h:30-37](), [view/sharedcache/core/ObjC.h:74-91]()

---

## Firmware and Embedded Analysis
Analysis of raw binaries and embedded systems is supported through specialized views and plugins. This includes entropy analysis for identifying compressed or encrypted regions and SVD (System View Description) integration for peripheral mapping.

*   **EFI and Kernelcache:** Specialized processing for UEFI firmware and macOS/iOS kernelcaches, including symbol resolution and structure markup.
*   **Peripheral Mapping:** Support for mapping memory-mapped I/O (MMIO) using SVD files to provide context for hardware register access.

For details, see [Firmware and Embedded Analysis](#9.3).

---

## Enterprise and Collaboration
The Enterprise edition extends the analysis engine with server-side capabilities, allowing multiple researchers to work on the same `BNDB` (Binary Ninja Database) simultaneously.

*   **Remote Projects:** Management of analysis databases on a central server.
*   **Real-time Sync:** Synchronization of comments, types, and symbols across all connected clients.
*   **Collaboration API:** Programmatic access to the collaboration server for automated analysis pipelines.

For details, see [Enterprise and Collaboration](#9.4).

---

## Specialized Components Relationship

The following table summarizes the primary classes involved in specialized analysis.

| Class | Responsibility | Location |
| :--- | :--- | :--- |
| `LanguageRepresentationFunction` | Base class for all decompilation output languages. | [python/languagerepresentation.py:202-210]() |
| `ObjCProcessor` | Core logic for parsing Objective-C metadata and types. | [objectivec/objc.cpp:253-285]() |
| `MachoObjCProcessor` | Mach-O specific implementation of Objective-C analysis. | [view/macho/objc.h:30-37]() |
| `SharedCacheObjCProcessor` | Specialized processor for the Apple Shared Cache. | [view/sharedcache/core/ObjC.h:74-91]() |
| `HighLevelILTokenEmitter` | Interface for generating formatted text tokens from HLIL. | [python/languagerepresentation.py:41-50]() |

**Sources:** [objectivec/objc.h:253-285](), [python/languagerepresentation.py:41-50](), [view/macho/objc.h:30-37]()

---

# Page: Decompilation and Language Representation

# Decompilation and Language Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [formatter/generic/CMakeLists.txt](formatter/generic/CMakeLists.txt)
- [formatter/generic/genericformatter.cpp](formatter/generic/genericformatter.cpp)
- [formatter/generic/genericformatter.h](formatter/generic/genericformatter.h)
- [lang/c/objctypes.cpp](lang/c/objctypes.cpp)
- [lang/c/objctypes.h](lang/c/objctypes.h)
- [lang/c/plugin.cpp](lang/c/plugin.cpp)
- [lang/c/pseudoc.cpp](lang/c/pseudoc.cpp)
- [lang/c/pseudoc.h](lang/c/pseudoc.h)
- [lang/c/pseudoobjc.cpp](lang/c/pseudoobjc.cpp)
- [lang/c/pseudoobjc.h](lang/c/pseudoobjc.h)
- [lang/rust/pseudorust.cpp](lang/rust/pseudorust.cpp)
- [lang/rust/pseudorust.h](lang/rust/pseudorust.h)
- [languagerepresentation.cpp](languagerepresentation.cpp)
- [lineformatter.cpp](lineformatter.cpp)
- [python/examples/pseudo_python.py](python/examples/pseudo_python.py)
- [python/languagerepresentation.py](python/languagerepresentation.py)
- [python/lineformatter.py](python/lineformatter.py)
- [rust/src/data_buffer.rs](rust/src/data_buffer.rs)
- [rust/src/high_level_il.rs](rust/src/high_level_il.rs)
- [rust/src/high_level_il/function.rs](rust/src/high_level_il/function.rs)
- [rust/src/high_level_il/instruction.rs](rust/src/high_level_il/instruction.rs)
- [rust/src/high_level_il/lift.rs](rust/src/high_level_il/lift.rs)
- [rust/src/high_level_il/operation.rs](rust/src/high_level_il/operation.rs)
- [rust/src/high_level_il/token_emitter.rs](rust/src/high_level_il/token_emitter.rs)
- [rust/src/language_representation.rs](rust/src/language_representation.rs)
- [rust/src/line_formatter.rs](rust/src/line_formatter.rs)
- [rust/src/medium_level_il/block.rs](rust/src/medium_level_il/block.rs)
- [rust/src/medium_level_il/function.rs](rust/src/medium_level_il/function.rs)
- [rust/src/render_layer.rs](rust/src/render_layer.rs)
- [rust/src/variable.rs](rust/src/variable.rs)
- [rust/tests/high_level_il.rs](rust/tests/high_level_il.rs)
- [rust/tests/language_representation.rs](rust/tests/language_representation.rs)
- [rust/tests/medium_level_il.rs](rust/tests/medium_level_il.rs)
- [rust/tests/render_layer.rs](rust/tests/render_layer.rs)

</details>



The Decompilation and Language Representation system is responsible for transforming High Level IL (HLIL) into human-readable source code. Unlike traditional disassemblers that rely on static string templates, Binary Ninja uses a structured token emitter system and language-specific representation providers to generate Pseudo-C, Pseudo-Rust, and other high-level outputs.

## Language Representation Function API

The core of the decompilation rendering logic resides in the `LanguageRepresentationFunction` class. This class acts as a bridge between the abstract HLIL instruction tree and the final tokenized text output. Each supported language (e.g., C, Rust, Python) implements a subclass of `LanguageRepresentationFunction` to define its specific syntax, scoping rules, and operator precedence.

### Key Components

*   **`LanguageRepresentationFunctionType`**: A factory class used to register new languages and create instances of `LanguageRepresentationFunction` for specific functions [lang/c/pseudoc.h:95-104]().
*   **`LanguageRepresentationFunction`**: The base class providing virtual methods for emitting expression text and managing line starts/ends [lang/c/pseudoc.h:6-93]().
*   **`HighLevelILTokenEmitter`**: A specialized helper passed to representation functions to collect `InstructionTextToken` objects while managing indentation, scopes, and braces [python/languagerepresentation.py:41-54]().

### Implementation Flow

The rendering process follows a recursive descent through the HLIL instruction tree. For each instruction, the representation function determines how to translate that specific HLIL operation into language-specific tokens.

Title: Decompilation Rendering Pipeline
```mermaid
graph TD
    subgraph "IL Space"
        HLIL["HighLevelILFunction"] --> RootExpr["Root HLIL_BLOCK"]
    end

    subgraph "Representation Space"
        RootExpr --> LRF["LanguageRepresentationFunction::GetExprText"]
        LRF --> Emitter["HighLevelILTokenEmitter"]
    end

    subgraph "Output Space"
        Emitter --> Formatter["LineFormatter (GenericFormatter)"]
        Formatter --> Final["DisassemblyTextLine (Tokens)"]
    end

    LRF -- "C Implementation" --> PseudoC["PseudoCFunction"]
    LRF -- "Rust Implementation" --> PseudoRust["PseudoRustFunction"]
    
    PseudoC -- "SetBraceRequirement" --> Emitter
    PseudoRust -- "SetDefaultBracesOnSameLine" --> Emitter
```
Sources: [lang/c/pseudoc.cpp:9-17](), [lang/rust/pseudorust.cpp:10-14](), [python/languagerepresentation.py:41-50]()

## Pseudo-C Representation

The Pseudo-C implementation (`PseudoCFunction`) is the default decompilation view. It enforces standard C syntax rules, such as mandatory braces for function bodies and specific handling for switch-case scoping.

### Implementation Details
*   **Brace Management**: `InitTokenEmitter` sets `BracesAlwaysRequired` to ensure standard C block structure [lang/c/pseudoc.cpp:20-30]().
*   **Function Wrapping**: `BeginLines` and `EndLines` are used to wrap the root HLIL expression (the function body) in curly braces `{ }` [lang/c/pseudoc.cpp:33-56]().
*   **Pointer Rendering**: The `AppendPointerTextToken` method handles the conversion of constant pointers into string literals or `nullptr` based on type information and binary relocation status [lang/c/pseudoc.cpp:59-106]().

Sources: [lang/c/pseudoc.cpp:1-56](), [lang/c/pseudoc.h:6-40]()

## Pseudo-Rust Representation

The Pseudo-Rust representation (`PseudoRustFunction`) adapts the HLIL tree to Rust-specific idioms, such as `match` expressions and strict brace placement.

### Implementation Details
*   **Rust Style**: The emitter is configured to place braces on the same line (`SetDefaultBracesOnSameLine(true)`) and prohibits omitting braces for single-statement conditionals [lang/rust/pseudorust.cpp:17-32]().
*   **Type Naming**: Rust uses specific primitive names (e.g., `u32`, `i64`). `GetSizeToken` maps integer widths and signedness to these Rust keywords [lang/rust/pseudorust.cpp:185-209]().
*   **Mutability**: The system tracks variable mutability to determine when to emit `let` vs `let mut` (implemented via `IsMutable`) [lang/rust/pseudorust.h:49-50]().

Sources: [lang/rust/pseudorust.cpp:1-58](), [lang/rust/pseudorust.h:5-69]()

## Token Emitter System

The `HighLevelILTokenEmitter` is the primary interface for generating tokens. It abstracts the complexities of indentation and line management.

### Scope and Indentation
The emitter maintains an internal state for indentation levels. Language implementations call `increase_indent()` and `decrease_indent()` to manage vertical alignment [python/languagerepresentation.py:64-70](). 

### Collapsible Regions
Binary Ninja supports UI-side collapsing of code blocks (e.g., hiding the body of an `if` statement). The emitter provides `prepend_instr_collapse_indicator` which associates a token with a specific HLIL instruction hash, allowing the UI to toggle its visibility [python/languagerepresentation.py:106-135]().

### Token Types
The emitter generates a stream of `InstructionTextToken` objects, categorized by `InstructionTextTokenType`:
| Token Type | Usage |
| :--- | :--- |
| `KeywordToken` | `if`, `while`, `return`, `void` |
| `TypeNameToken` | `int`, `uint32_t`, `struct Foo` |
| `FieldNameToken` | Structure member access (e.g., `->member`) |
| `BraceToken` | `{`, `}`, `(`, `)` |
| `OperatorToken` | `+`, `*`, `==`, `&` |

Sources: [python/languagerepresentation.py:41-152](), [lang/c/pseudoc.cpp:75-82]()

## Line Formatter and Generic Formatter

Once tokens are emitted, they pass through a `LineFormatter`. The `GenericFormatter` is responsible for the final layout, including word wrapping and alignment of comments.

### Item Layout Stack
The formatter uses an internal stack (`ItemLayoutStackEntry`) to track nested items like arguments, statements, and containers [formatter/generic/genericformatter.cpp:210-218](). It calculates the width of tokens to determine where line breaks should occur based on the user's preferred window width.

### Operator Precedence
To minimize unnecessary parentheses, the formatter uses a precedence map. It compares the precedence of an HLIL operation against its parent to decide if wrapping is required [formatter/generic/genericformatter.cpp:92-142]().

Title: Token Emission to Formatted Line
```mermaid
graph LR
    subgraph "Emitter Logic"
        Emit["Emitter::Append"] --> TokenBuffer["Token Buffer"]
    end

    subgraph "GenericFormatter"
        TokenBuffer --> Itemize["Itemize (Atoms/Groups)"]
        Itemize --> WidthCalc["CalculateWidth"]
        WidthCalc --> Wrap["Apply Word Wrap"]
    end

    subgraph "UI Component"
        Wrap --> Render["TokenizedTextView"]
    end

    Itemize -- "Uses" --> PrecMap["g_operatorPrecedenceMap"]
```
Sources: [formatter/generic/genericformatter.cpp:9-29](), [formatter/generic/genericformatter.cpp:196-207](), [formatter/generic/genericformatter.cpp:220-244]()

## Specialized Language Extensions

### Pseudo Objective-C
The Objective-C representation (`PseudoObjCFunction`) extends the C representation to handle runtime-specific patterns. It recognizes calls to `objc_msgSend` and rewrites them into the standard Objective-C bracket syntax `[receiver selector:arg]` [lang/c/pseudoobjc.cpp:174-210]().

Key logic includes:
*   **Selector Recovery**: Extracting selector strings from constant pointers [lang/c/pseudoobjc.cpp:38-55]().
*   **Runtime Call Detection**: Mapping symbols like `_objc_alloc_init` to high-level constructs [lang/c/pseudoobjc.cpp:137-172]().

Sources: [lang/c/pseudoobjc.cpp:1-210](), [lang/c/pseudoobjc.h:7-45]()

---

# Page: Objective-C and Swift Analysis

# Objective-C and Swift Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [lang/c/objctypes.cpp](lang/c/objctypes.cpp)
- [lang/c/objctypes.h](lang/c/objctypes.h)
- [lang/c/plugin.cpp](lang/c/plugin.cpp)
- [lang/c/pseudoobjc.cpp](lang/c/pseudoobjc.cpp)
- [lang/c/pseudoobjc.h](lang/c/pseudoobjc.h)
- [objectivec/objc.cpp](objectivec/objc.cpp)
- [objectivec/objc.h](objectivec/objc.h)
- [plugins/workflow_objc/src/activities/alloc_init.rs](plugins/workflow_objc/src/activities/alloc_init.rs)
- [plugins/workflow_objc/src/activities/mod.rs](plugins/workflow_objc/src/activities/mod.rs)
- [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs](plugins/workflow_objc/src/activities/objc_msg_send_calls.rs)
- [plugins/workflow_objc/src/activities/objc_msg_send_calls/adjust_call_type.rs](plugins/workflow_objc/src/activities/objc_msg_send_calls/adjust_call_type.rs)
- [plugins/workflow_objc/src/activities/remove_memory_management.rs](plugins/workflow_objc/src/activities/remove_memory_management.rs)
- [plugins/workflow_objc/src/activities/super_init.rs](plugins/workflow_objc/src/activities/super_init.rs)
- [plugins/workflow_objc/src/activities/util.rs](plugins/workflow_objc/src/activities/util.rs)
- [plugins/workflow_objc/src/error.rs](plugins/workflow_objc/src/error.rs)
- [plugins/workflow_objc/src/metadata/selector.rs](plugins/workflow_objc/src/metadata/selector.rs)
- [plugins/workflow_objc/src/workflow.rs](plugins/workflow_objc/src/workflow.rs)
- [plugins/workflow_swift/CMakeLists.txt](plugins/workflow_swift/CMakeLists.txt)
- [plugins/workflow_swift/Cargo.toml](plugins/workflow_swift/Cargo.toml)
- [plugins/workflow_swift/build.rs](plugins/workflow_swift/build.rs)
- [plugins/workflow_swift/demo/Cargo.toml](plugins/workflow_swift/demo/Cargo.toml)
- [plugins/workflow_swift/demo/build.rs](plugins/workflow_swift/demo/build.rs)
- [plugins/workflow_swift/src/demangler/function_type.rs](plugins/workflow_swift/src/demangler/function_type.rs)
- [plugins/workflow_swift/src/demangler/mod.rs](plugins/workflow_swift/src/demangler/mod.rs)
- [plugins/workflow_swift/src/demangler/name.rs](plugins/workflow_swift/src/demangler/name.rs)
- [plugins/workflow_swift/src/demangler/type_reconstruction.rs](plugins/workflow_swift/src/demangler/type_reconstruction.rs)
- [plugins/workflow_swift/src/lib.rs](plugins/workflow_swift/src/lib.rs)
- [view/macho/objc.cpp](view/macho/objc.cpp)
- [view/macho/objc.h](view/macho/objc.h)
- [view/sharedcache/core/ObjC.cpp](view/sharedcache/core/ObjC.cpp)
- [view/sharedcache/core/ObjC.h](view/sharedcache/core/ObjC.h)

</details>



Binary Ninja provides comprehensive support for Apple-ecosystem languages through a combination of binary format metadata parsing, specialized intermediate language (IL) representations, and a workflow-driven analysis pipeline. This system recovers high-level constructs like classes, methods, and protocols from raw Mach-O data and the dyld Shared Cache.

## Core Objective-C Analysis Architecture

The analysis of Objective-C binaries is centered around the `ObjCProcessor` class, which serves as an abstract base for platform-specific metadata recovery.

### Metadata Recovery and Processing
The `ObjCProcessor` identifies and parses Objective-C structures defined in the `objc4` runtime, such as `class_t`, `method_t`, and `protocol_t` [objectivec/objc.h:14-85](). It handles the extraction of:
*   **Classes and Categories:** Parsing `__objc_classlist` and `__objc_catlist` sections [view/macho/objc.cpp:84-88]().
*   **Method Lists:** Recovery of method names, type encodings, and implementation (IMP) pointers [objectivec/objc.h:103-107]().
*   **Type Recovery:** Parsing Objective-C type encodings (e.g., `v16@0:8`) into Binary Ninja `Type` objects [objectivec/objc.cpp:216-217]().

### Data Flow for Objective-C Metadata
The following diagram illustrates how raw binary data is transformed into structured analysis metadata.

**Objective-C Metadata Extraction Pipeline**
```mermaid
graph TD
    subgraph "Binary View Space"
        BV["BinaryView (Mach-O/DSC)"]
        S_CL["__objc_classlist"]
        S_SEL["__objc_selrefs"]
    end

    subgraph "Code Entity Space"
        M_PROC["MachoObjCProcessor"]
        SC_PROC["SharedCacheObjCProcessor"]
        READER["ObjCReader (Macho/SharedCache)"]
        META["ObjCProcessor::m_classes"]
    end

    BV --> M_PROC
    BV --> SC_PROC
    M_PROC --> READER
    SC_PROC --> READER
    READER --> S_CL
    READER --> S_SEL
    READER --> META
    META -->|"SerializeMetadata()"| BN_META["BinaryNinja::Metadata"]
```
Sources: [view/macho/objc.cpp:5-37](), [view/sharedcache/core/ObjC.cpp:85-93](), [objectivec/objc.cpp:158-179]()

## Objective-C Workflow (workflow_objc)

The `workflow_objc` plugin extends the core analysis engine by injecting specific activities into the function analysis pipeline. These activities resolve dynamic behaviors that are otherwise opaque to standard data-flow analysis.

### Key Activities
*   **Analyze Message Sends:** Resolves `objc_msgSend` targets by looking up selectors at the call site [plugins/workflow_objc/src/workflow.rs:28-38]().
*   **Call Type Adjustment:** Adjusts the function signature of `objc_msgSend` calls based on the recovered selector's type encoding [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs:110-112]().
*   **Alloc/Init Optimization:** Tracks `objc_alloc` calls to propagate the specific class type to the subsequent `init` call, allowing for more accurate variable typing [plugins/workflow_objc/src/workflow.rs:54-65]().
*   **Super Init Resolution:** Handles `objc_msgSendSuper2` by identifying the superclass from the `objc_super` structure [plugins/workflow_objc/src/activities/super_init.rs:32-155]().

### Call Site Transformation
When the workflow identifies a call to `_objc_msgSend`, it attempts to extract the selector from the second argument (usually the `_cmd` register) [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs:144-175]().

**Workflow Logic for Message Sends**
```mermaid
graph LR
    subgraph "Instruction Analysis"
        INSTR["LLIL_CALL_SSA"]
        TARGET["Call Target == _objc_msgSend"]
        SEL_PARAM["Extract Selector (Param 1)"]
    end

    subgraph "Resolution"
        SEL_VAL["PossibleValueSet::Constant"]
        SEL_NAME["Selector::from_address"]
        TYPE_ADJ["adjust_call_type::process_call"]
    end

    INSTR --> TARGET
    TARGET --> SEL_PARAM
    SEL_PARAM --> SEL_VAL
    SEL_VAL --> SEL_NAME
    SEL_NAME --> TYPE_ADJ
```
Sources: [plugins/workflow_objc/src/activities/objc_msg_send_calls.rs:84-119](), [plugins/workflow_objc/src/activities/objc_msg_send_calls/adjust_call_type.rs:1-20]()

## Pseudo Objective-C Language

Binary Ninja provides a specialized language representation, `Pseudo Objective-C`, which renders High-Level IL (HLIL) using Objective-C syntax (e.g., `[receiver message:arg]`) instead of standard C-style function calls.

### Implementation Details
The `PseudoObjCFunction` class overrides the rendering of `HLIL_CALL` instructions [lang/c/pseudoobjc.h:14-16](). It detects calls to the Objective-C runtime (like `objc_msgSend`) and rewrites them into bracket notation [lang/c/pseudoobjc.cpp:174-190]().

*   **Selector Splitting:** The renderer splits multi-part selectors (e.g., `initWithNibName:bundle:`) and intersperses them with the call's arguments [lang/c/pseudoobjc.cpp:57-63]().
*   **Runtime Call Detection:** It recognizes a predefined list of runtime functions including `_objc_alloc`, `_objc_release`, and `_objc_msgSendSuper` [lang/c/pseudoobjc.cpp:137-172]().
*   **CFString Handling:** Constants identified as `NSConstantString` are rendered using the `@""` literal syntax [lang/c/pseudoobjc.h:42-44]().

Sources: [lang/c/pseudoobjc.h:7-45](), [lang/c/pseudoobjc.cpp:13-55]()

## Shared Cache Integration

Analysis of the macOS/iOS dyld Shared Cache (DSC) requires specialized handling because Objective-C metadata is often optimized or relocated into global hash tables.

### Shared Cache Processor
The `SharedCacheObjCProcessor` extends the standard processor to handle:
*   **Relative Method Selectors:** In modern shared caches, method names are stored as 32-bit relative offsets rather than absolute pointers. The processor calculates the base address using the `ObjCOptimizationHeader` [view/sharedcache/core/ObjC.cpp:95-111]().
*   **Optimization Headers:** Locates the `objc_opt_t` structures that provide offsets to class and protocol hash tables [view/sharedcache/core/ObjC.h:7-33]().
*   **Virtual Memory Reading:** Uses `VirtualMemoryReader` to access data across the massive DSC memory map [view/sharedcache/core/ObjC.cpp:8-19]().

Sources: [view/sharedcache/core/ObjC.h:35-92](), [view/sharedcache/core/ObjC.cpp:113-137]()

## Swift Analysis (workflow_swift)

Swift analysis is primarily handled by the `workflow_swift` plugin, which focuses on name demangling and type reconstruction.

### Swift Workflow Components
*   **Demangler:** Reconstructs complex Swift symbols into human-readable types and function signatures [plugins/workflow_swift/src/lib.rs:30-32]().
*   **Type Reconstruction:** Maps Swift mangled type strings back into the Binary Ninja type system, including support for generics and protocols [plugins/workflow_swift/src/demangler/type_reconstruction.rs:1-10]().
*   **Function Type Analysis:** Identifies Swift-specific calling conventions and error handling patterns (e.g., the `swiftself` and `swifterror` registers) [plugins/workflow_swift/src/demangler/function_type.rs:1-15]().

Sources: [Cargo.toml:30-32](), [plugins/workflow_swift/src/lib.rs:1-35]()

---

# Page: Firmware and Embedded Analysis

# Firmware and Embedded Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [activity.cpp](activity.cpp)
- [debuginfo.cpp](debuginfo.cpp)
- [externallibrary.cpp](externallibrary.cpp)
- [firmwareninja.cpp](firmwareninja.cpp)
- [plugins/svd/Cargo.toml](plugins/svd/Cargo.toml)
- [plugins/svd/fixtures/ARM_Sample.svd](plugins/svd/fixtures/ARM_Sample.svd)
- [plugins/svd/fixtures/README.md](plugins/svd/fixtures/README.md)
- [plugins/svd/fixtures/esp32c2.svd](plugins/svd/fixtures/esp32c2.svd)
- [plugins/svd/src/lib.rs](plugins/svd/src/lib.rs)
- [plugins/svd/src/mapper.rs](plugins/svd/src/mapper.rs)
- [plugins/svd/src/settings.rs](plugins/svd/src/settings.rs)
- [plugins/workflow_objc/Cargo.toml](plugins/workflow_objc/Cargo.toml)
- [python/basedetection.py](python/basedetection.py)
- [python/debuginfo.py](python/debuginfo.py)
- [python/examples/raw_binary_base_detection.py](python/examples/raw_binary_base_detection.py)
- [python/firmwareninja.py](python/firmwareninja.py)
- [python/typeparser.py](python/typeparser.py)
- [python/typeprinter.py](python/typeprinter.py)
- [python/workflow.py](python/workflow.py)
- [rust/examples/workflow.rs](rust/examples/workflow.rs)
- [rust/src/workflow.rs](rust/src/workflow.rs)
- [rust/tests/workflow.rs](rust/tests/workflow.rs)
- [typecontainer.cpp](typecontainer.cpp)
- [typeparser.cpp](typeparser.cpp)
- [typeprinter.cpp](typeprinter.cpp)
- [view/kernelcache/core/KernelCache.cpp](view/kernelcache/core/KernelCache.cpp)
- [view/kernelcache/core/KernelCacheController.cpp](view/kernelcache/core/KernelCacheController.cpp)
- [view/kernelcache/core/KernelCacheView.cpp](view/kernelcache/core/KernelCacheView.cpp)
- [view/kernelcache/core/MachO.cpp](view/kernelcache/core/MachO.cpp)
- [view/kernelcache/core/MachOProcessor.cpp](view/kernelcache/core/MachOProcessor.cpp)
- [view/kernelcache/core/Utility.cpp](view/kernelcache/core/Utility.cpp)
- [view/kernelcache/core/Utility.h](view/kernelcache/core/Utility.h)
- [view/kernelcache/core/transformers/libDER/oids.c](view/kernelcache/core/transformers/libDER/oids.c)
- [workflow.cpp](workflow.cpp)

</details>



Binary Ninja provides a specialized suite of tools for analyzing raw binaries, embedded firmware, and kernel images. These features address common challenges in embedded reverse engineering, such as identifying memory maps in position-dependent code, mapping hardware peripherals, and analyzing proprietary kernel formats.

## Base Address Detection

For raw binary blobs that lack header information (e.g., ROM dumps, bootloaders), determining the base load address is critical for correct cross-referencing. The `BaseAddressDetection` class implements a heuristic-based brute-force engine to identify candidate base addresses.

### Implementation and Heuristics
The detection engine scans the binary for "Points of Interest" (POIs) and correlates them with pointer-sized values found in the data.

*   **POI Types**: Strings, functions (via prologues), and data variables [python/basedetection.py:33-41]().
*   **Scoring**: A score is assigned to each candidate address based on how many pointers align with discovered POIs when that base is applied [python/basedetection.py:80-81]().
*   **Analysis Modes**:
    *   `basic`: Fast scan for strings and pointers.
    *   `controlFlow`: Includes basic function discovery.
    *   `full`: Performs deep analysis to maximize POI discovery [python/basedetection.py:165-172]().

### Data Flow: Base Address Detection
The following diagram illustrates the flow from a raw `BinaryView` to a list of scored candidate addresses.

**Base Address Detection Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Reverse Engineer"]
        Decision["Select Base Address"]
    end

    subgraph "Code Entity Space"
        BV["BinaryView (Raw)"]
        BAD["BaseAddressDetection Class"]
        CBAD["BNCreateBaseAddressDetection"]
        DBA["detect_base_address()"]
        Scores["scores property"]
    end

    User -->|Initializes| BAD
    BV --> CBAD
    CBAD --> BAD
    BAD -->|Triggers| DBA
    DBA -->|Iterates| Scores
    Scores -->|Provides| Decision
```
Sources: [python/basedetection.py:43-149](), [python/basedetection.py:162-182]()

## SVD Peripheral Mapping

System View Description (SVD) files are XML-based specifications used by microcontroller vendors to describe the memory-mapped I/O (MMIO) peripherals of a device. The SVD plugin integrates these definitions into the Binary Ninja analysis pipeline.

### Component Architecture
The SVD integration consists of a UI command for manual loading and a `Workflow` activity for automated analysis.

*   **DeviceMapper**: The core logic that translates SVD `Peripheral` and `Register` definitions into Binary Ninja `Type`, `Segment`, and `Symbol` objects [plugins/svd/src/mapper.rs:40-44]().
*   **Memory Mapping**: The plugin creates segments and sections for peripheral blocks, often marking them with `Semantics::ReadOnly` or `Semantics::ReadWrite` based on the SVD `access` field [plugins/svd/src/mapper.rs:167-170]().
*   **Type Reconstruction**: Registers are modeled as `StructureType` objects, and bitfields are represented as members or documented via comments [plugins/svd/src/mapper.rs:9-12]().

### Workflow Integration
The SVD loader is registered as a `Workflow` activity, allowing it to run automatically during initial analysis if an SVD file is associated with the project [plugins/svd/src/lib.rs:188-198]().

Sources: [plugins/svd/src/lib.rs:150-158](), [plugins/svd/src/mapper.rs:80-94](), [plugins/svd/src/mapper.rs:145-161]()

## FirmwareNinja and Memory Access Analysis

FirmwareNinja provides advanced analysis for embedded systems, specifically focusing on how functions interact with hardware and memory regions.

### Relationship Tracking
The `FirmwareNinjaRelationship` class tracks associations between different binary entities, such as a function and the specific MMIO register it manipulates [firmwareninja.cpp:61-67]().

*   **Primary/Secondary Entities**: Relationships can be established between addresses, functions, or data variables [firmwareninja.cpp:88-103]().
*   **External Links**: It supports linking to symbols or addresses in external project files, facilitating multi-binary analysis (e.g., a driver interacting with a kernel) [firmwareninja.cpp:159-168]().

### Memory Access Summaries
The system can aggregate memory access patterns across functions using `BNFirmwareNinjaFunctionMemoryAccesses`. This allows for high-level queries like "Which functions write to the UART Control Register?" [firmwareninja.cpp:27-42]().

Sources: [firmwareninja.cpp:70-85](), [firmwareninja.cpp:131-138](), [firmwareninja.cpp:201-208]()

## EFI and Kernelcache Analysis

Binary Ninja includes specialized loaders and views for high-end embedded targets like UEFI firmware and Apple's `kernelcache`.

### EFI Resolver
The EFI Resolver utilizes the `Workflow` system to identify UEFI protocols and service table calls. It automatically applies types to the `EFI_SYSTEM_TABLE` and resolves boot/runtime service calls (e.g., `GetVariable`, `AllocatePool`) by tracking the `rax`/`rcx` pointers.

### Kernelcache View
The `Kernelcache` view handles the complex multi-KEXT (Kernel Extension) Mach-O bundles found in iOS and macOS firmware.
*   **Segment Mapping**: It maps the physical and virtual memory layouts defined in the kernelcache header.
*   **KEXT Isolation**: Provides a way to view individual KEXTs as distinct entities while maintaining global cross-references.

## Entropy and Data Analysis

For raw binaries, entropy analysis helps identify compressed payloads, encrypted regions, or embedded file systems.

| Feature | Code Implementation | Description |
| :--- | :--- | :--- |
| **Entropy Mapping** | `BinaryView::GetEntropy` | Calculates Shannon entropy across the buffer to find high-entropy (encrypted/compressed) blocks. |
| **Type Parsing** | `TypeParser` | Allows importing C headers to define structures for hardware registers or firmware headers [python/typeparser.py:185-201]().
| **Debug Info** | `DebugInfoParser` | Interfaces with external tools to pull in symbols from proprietary formats or map files [python/debuginfo.py:41-55]().

### Analysis Pipeline Diagram
The following diagram shows how embedded-specific metadata is injected into the core analysis workflow.

**Embedded Analysis Pipeline**
```mermaid
graph LR
    subgraph "Data Input"
        Raw["Raw Binary"]
        SVD["SVD XML"]
        Hdr["C Headers"]
    end

    subgraph "Analysis Context"
        AC["AnalysisContext"]
        WF["Workflow (core.module.metaAnalysis)"]
    end

    subgraph "BinaryView Model"
        Segs["Segments/Sections"]
        Types["Type System"]
        Syms["Symbol Table"]
    end

    Raw -->|Base Detection| Segs
    SVD -->|SVD Loader Activity| Types
    SVD -->|SVD Loader Activity| Syms
    Hdr -->|TypeParser| Types
    WF --> AC
    AC -->|Modifies| Segs
```
Sources: [python/workflow.py:43-63](), [plugins/svd/src/lib.rs:188-198](), [python/typeparser.py:185-194]()

---

# Page: Enterprise and Collaboration

# Enterprise and Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collaboration.cpp](collaboration.cpp)
- [enterprise.cpp](enterprise.cpp)
- [enterprise.h](enterprise.h)
- [examples/enterprise_test/CMakeLists.txt](examples/enterprise_test/CMakeLists.txt)
- [examples/enterprise_test/src/enterprise_test.cpp](examples/enterprise_test/src/enterprise_test.cpp)
- [examples/triage/librariesinfo.cpp](examples/triage/librariesinfo.cpp)
- [examples/triage/librariesinfo.h](examples/triage/librariesinfo.h)
- [project.cpp](project.cpp)
- [python/collaboration/__init__.py](python/collaboration/__init__.py)
- [python/collaboration/examples/custom_conflict_splitter.py](python/collaboration/examples/custom_conflict_splitter.py)
- [python/collaboration/examples/download_everything.py](python/collaboration/examples/download_everything.py)
- [python/collaboration/examples/multitool.py](python/collaboration/examples/multitool.py)
- [python/collaboration/examples/sync_test.py](python/collaboration/examples/sync_test.py)
- [python/collaboration/examples/upload_everything.py](python/collaboration/examples/upload_everything.py)
- [python/collaboration/file.py](python/collaboration/file.py)
- [python/collaboration/group.py](python/collaboration/group.py)
- [python/collaboration/merge.py](python/collaboration/merge.py)
- [python/collaboration/project.py](python/collaboration/project.py)
- [python/collaboration/remote.py](python/collaboration/remote.py)
- [python/enterprise.py](python/enterprise.py)
- [python/project.py](python/project.py)
- [rust/src/background_task.rs](rust/src/background_task.rs)
- [rust/src/collaboration/file.rs](rust/src/collaboration/file.rs)
- [rust/src/collaboration/group.rs](rust/src/collaboration/group.rs)
- [rust/src/collaboration/project.rs](rust/src/collaboration/project.rs)
- [rust/src/collaboration/remote.rs](rust/src/collaboration/remote.rs)
- [rust/src/collaboration/sync.rs](rust/src/collaboration/sync.rs)
- [rust/src/component.rs](rust/src/component.rs)
- [rust/src/database.rs](rust/src/database.rs)
- [rust/src/enterprise.rs](rust/src/enterprise.rs)
- [rust/src/file_metadata.rs](rust/src/file_metadata.rs)
- [rust/src/project.rs](rust/src/project.rs)
- [rust/src/project/file.rs](rust/src/project/file.rs)
- [rust/src/project/folder.rs](rust/src/project/folder.rs)
- [rust/tests/project.rs](rust/tests/project.rs)
- [ui/metadatachoicedialog.h](ui/metadatachoicedialog.h)
- [ui/preview.h](ui/preview.h)

</details>



The Enterprise and Collaboration system provides the infrastructure for multi-user workflows, floating license management, and remote project synchronization. It bridges the gap between local analysis databases (`.bndb`) and a centralized Binary Ninja Enterprise server.

## Enterprise Client and Licensing

The Enterprise Client manages the connection to the Enterprise Server and handles floating license checkouts. This is essential for headless automation and large-scale deployments where licenses are shared across a pool of users.

### License Management Data Flow
When running headlessly, the `LicenseCheckout` RAII object (or the `checkout_license` function in Rust) ensures a valid license is active for the duration of the analysis.

1.  **Initialization**: The client checks `BNIsEnterpriseServerInitialized()` [python/enterprise.py:27-27](). If not, it calls `BNInitializeEnterpriseServer()` [python/enterprise.py:34-34]().
2.  **Authentication**: The client attempts authentication via several methods:
    *   `Keychain`: System-stored credentials.
    *   `Credentials`: Environment variables `BN_ENTERPRISE_USERNAME` and `BN_ENTERPRISE_PASSWORD` [rust/src/enterprise.rs:67-73]().
    *   `Token`: Environment variable `BN_ENTERPRISE_TOKEN` [rust/src/enterprise.rs:80-86]().
3.  **Checkout**: `BNUpdateEnterpriseServerLicense` is called with a requested duration [enterprise.cpp:95-98]().
4.  **Release**: Upon scope exit or explicit call, `BNReleaseEnterpriseServerLicense` is invoked to return the seat to the pool [enterprise.cpp:101-104]().

### Enterprise Entity Mapping
| System Concept | C++ Class / Function | Python Entity | Rust Entity |
| :--- | :--- | :--- | :--- |
| **Server Connection** | `Enterprise::Connect` | `enterprise.connect` | `enterprise::connect_server` |
| **License Scope** | `Enterprise::LicenseCheckout` | `enterprise.LicenseCheckout` | `enterprise::checkout_license` |
| **Auth Methods** | `GetAuthenticationMethods` | `authentication_methods` | `authenticate_server_with_method` |
| **Status Check** | `IsLicenseStillActivated` | `is_license_still_activated` | `is_server_license_still_activated` |

**Sources:** [python/enterprise.py:21-100](), [rust/src/enterprise.rs:31-108](), [enterprise.cpp:27-104](), [enterprise.h:43-109]().

---

## Collaboration API and Remote Projects

The Collaboration system extends the local `Project` model to include `RemoteProject`, `RemoteFile`, and `RemoteFolder`. These entities represent data stored on the Enterprise Server that can be synchronized with local databases.

### Remote Hierarchy Architecture
The collaboration API mirrors the local project structure but adds networking and permission layers.

```mermaid
graph TD
    subgraph "Remote Server Space"
        Remote["BNRemote"] -- "owns" --> RP["BNRemoteProject"]
        RP -- "contains" --> RF["BNRemoteFile"]
        RP -- "contains" --> RFO["BNRemoteFolder"]
    end

    subgraph "Local Client Space"
        DB["BNDatabase"] -- "tracks" --> P["BNProject"]
        P -- "associates" --> RP
        DB -- "syncs with" --> RF
    end

    RF -- "Pull/Push" --> DB
```
**Sources:** [collaboration.cpp:31-68](), [rust/src/collaboration/project.rs:23-105](), [python/project.py:85-97]().

### Push/Pull and Synchronization
Synchronization is the process of merging local analysis changes with the remote server. This is handled via the `Collaboration` namespace functions.

*   **Pulling**: `Collaboration::PullDatabase` retrieves snapshots from the `RemoteFile` and applies them to the local `Database` [collaboration.cpp:71-91](). It uses an `AnalysisConflictHandler` to resolve overlapping changes.
*   **Pushing**: `Collaboration::PushDatabase` uploads local snapshots to the server [collaboration.cpp:107-117]().
*   **Merging**: `Collaboration::MergeDatabase` integrates pulled changes into the current analysis session [collaboration.cpp:94-104]().

**Sources:** [collaboration.cpp:71-117](), [python/enterprise.py:270-300]().

---

## Real-time Collaboration and Snapshot Management

Collaboration is built on top of the Binary Ninja Database (BNDB) snapshot system. Each user's changes are captured as snapshots, which are then shared.

### Conflict Resolution
When multiple users modify the same function or type, a conflict occurs. The `AnalysisConflictHandler` (or `DatabaseConflictHandlerCallback` at the C level) is invoked during a pull operation [collaboration.cpp:84-87]().

### Implementation Entity Bridge
The following diagram maps the logical collaboration actions to the internal C API handles and functions.

```mermaid
sequenceDiagram
    participant User as "API User"
    participant DB as "BNDatabase (database.rs)"
    participant Collab as "Collaboration API (collaboration.cpp)"
    participant Remote as "BNRemoteFile (remote.rs)"

    User->>Collab: PullDatabase(database, remoteFile)
    Collab->>Remote: BNCollaborationPullDatabase(db_handle, file_handle, ...)
    Note over Collab, Remote: Network Transfer of BNDB Snapshots
    Remote-->>Collab: Success (count of snapshots)
    Collab->>DB: BNCollaborationMergeDatabase(db_handle, ...)
    Note over DB: Internal Merge of Snapshots
    DB-->>User: Updated Analysis State
```
**Sources:** [collaboration.cpp:71-104](), [rust/src/database.rs:18-30](), [rust/src/collaboration/file.rs:1-30]().

---

## Remote Project Management

`RemoteProject` objects manage the metadata and organization of remote files.

*   **Opening Projects**: A `RemoteProject` must be opened via `BNRemoteProjectOpen` before its file list can be accessed [rust/src/collaboration/project.rs:49-61]().
*   **Core Integration**: A `RemoteProject` can be linked to a standard `Project` object via `BNRemoteProjectGetCoreProject` [rust/src/collaboration/project.rs:89-97]().
*   **Permissions**: Access is governed by `CollaborationPermissionLevel`, which can be queried per project or file [rust/src/collaboration/project.rs:189-191]().

### Key Collaboration Classes

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `Remote` | Represents the Enterprise Server instance. | [rust/src/collaboration/remote.rs]() |
| `RemoteProject` | A collection of files/folders on the server. | [rust/src/collaboration/project.rs:23-25]() |
| `RemoteFile` | A specific binary or BNDB on the server. | [rust/src/collaboration/file.rs]() |
| `CollabSnapshot` | A remote version of a local BNDB snapshot. | [collaboration.cpp:138-146]() |

**Sources:** [rust/src/collaboration/project.rs:23-191](), [collaboration.cpp:31-68](), [python/project.py:58-84]().

---

# Page: Glossary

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