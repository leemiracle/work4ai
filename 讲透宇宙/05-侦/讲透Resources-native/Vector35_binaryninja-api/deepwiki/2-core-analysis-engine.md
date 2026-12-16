<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 2 Core Analysis Engine · fetched 2026-11-16 -->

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

