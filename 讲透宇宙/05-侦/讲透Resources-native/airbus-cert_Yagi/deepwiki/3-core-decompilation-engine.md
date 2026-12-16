<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 3 Core Decompilation Engine · fetched 2026-11-16 -->

# Core Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/z80_payload_test.cc](tests/z80_payload_test.cc)
- [yagi/include/ghidradecompiler.hh](yagi/include/ghidradecompiler.hh)
- [yagi/include/print.hh](yagi/include/print.hh)
- [yagi/src/ghidradecompiler.cc](yagi/src/ghidradecompiler.cc)
- [yagi/src/yagiarchitecture.cc](yagi/src/yagiarchitecture.cc)

</details>



The core decompilation engine provides the fundamental infrastructure for converting binary code into readable C code using Ghidra's decompilation algorithms within the IDA Pro environment. This system is built around two primary classes: `GhidraDecompiler` and `YagiArchitecture`, which work together to manage the entire decompilation pipeline from binary analysis to C code generation.

For information about the plugin initialization and integration with IDA Pro, see [Plugin Initialization](#3.1). For details about the step-by-step decompilation process, see [Decompilation Process](#3.2).

## Architecture Overview

The core decompilation engine follows a layered architecture where `GhidraDecompiler` serves as the primary interface while `YagiArchitecture` provides the execution environment and manages the underlying Ghidra components.

**Core Decompilation Engine Architecture**
```mermaid
graph TB
    subgraph "Decompiler Interface"
        GhidraDecompiler["GhidraDecompiler"]
        DecompilerInterface["Decompiler::decompile()"]
        BuildFactory["GhidraDecompiler::build()"]
    end
    
    subgraph "Architecture Layer"
        YagiArchitecture["YagiArchitecture"]
        SleighArchitecture["Ghidra SleighArchitecture"]
        DocumentStorage["DocumentStorage"]
    end
    
    subgraph "Core Systems"
        TypeManager["TypeManager"]
        Database["Database (symboltab)"]
        YagiScope["YagiScope"]
        LoaderFactory["LoaderFactory"]
    end
    
    subgraph "Action System"
        ActionRenameVar["ActionRenameVar"]
        ActionSyncStackVar["ActionSyncStackVar"] 
        ActionLoadLocalScope["ActionLoadLocalScope"]
        ActionMIPST9["ActionMIPST9Optimization"]
    end
    
    subgraph "Output Generation"
        IdaPrint["IdaPrint"]
        IdaEmit["IdaEmit"]
        PrintLanguage["PrintLanguage"]
    end
    
    GhidraDecompiler --> YagiArchitecture
    DecompilerInterface --> GhidraDecompiler
    BuildFactory --> YagiArchitecture
    
    YagiArchitecture --> SleighArchitecture
    YagiArchitecture --> TypeManager
    YagiArchitecture --> Database
    YagiArchitecture --> LoaderFactory
    
    Database --> YagiScope
    
    YagiArchitecture --> ActionRenameVar
    YagiArchitecture --> ActionSyncStackVar
    YagiArchitecture --> ActionLoadLocalScope
    YagiArchitecture --> ActionMIPST9
    
    YagiArchitecture --> IdaPrint
    IdaPrint --> IdaEmit
    IdaPrint --> PrintLanguage
    
    style GhidraDecompiler fill:#e1f5fe
    style YagiArchitecture fill:#f3e5f5
    style IdaPrint fill:#e8f5e8
```

Sources: [yagi/src/ghidradecompiler.cc:16-20](), [yagi/src/yagiarchitecture.cc:11-30](), [yagi/include/print.hh:189-195]()

## GhidraDecompiler Class

The `GhidraDecompiler` class implements the main `Decompiler` interface and serves as the primary entry point for all decompilation operations. It manages a single `YagiArchitecture` instance and provides methods for function decompilation and architecture configuration.

### Key Responsibilities

| Method | Purpose | Return Type |
|--------|---------|--------------|
| `decompile()` | Main decompilation entry point | `std::optional<Decompiler::Result>` |
| `build()` | Static factory for creating instances | `std::optional<std::unique_ptr<Decompiler>>` |
| `compute_sleigh_id()` | Generates Sleigh language identifier | `std::string` |
| `findVarSymbols()` | Extracts variable symbol information | `void` |
| `findFunctionSymbols()` | Extracts function call information | `void` |

### Sleigh ID Computation

The decompiler maps compiler types to Ghidra's Sleigh language specifications through `compute_sleigh_id()`. The method constructs identifiers in the format: `language:endianness:bitness:variant`.

**Supported Architecture Mappings**
```mermaid
graph LR
    subgraph "Compiler Types"
        X86["Compiler::Language::X86"]
        ARM["Compiler::Language::ARM"] 
        MIPS["Compiler::Language::MIPS"]
        eBPF["Compiler::Language::eBPF"]
        SPARC["Compiler::Language::SPARC"]
    end
    
    subgraph "Sleigh Languages"
        X86Sleigh["x86:LE:32:default"]
        ARMSleigh["ARM:LE:32:v7"]
        MIPSSleigh["MIPS:BE:32:default"]
        eBPFSleigh["eBPF:LE:64:default"]
        SPARCSleigh["sparc:BE:32:default"]
    end
    
    X86 --> X86Sleigh
    ARM --> ARMSleigh
    MIPS --> MIPSSleigh
    eBPF --> eBPFSleigh
    SPARC --> SPARCSleigh
```

Sources: [yagi/src/ghidradecompiler.cc:222-343](), [yagi/include/ghidradecompiler.hh:80-86]()

### Symbol Extraction Pipeline

The decompiler extracts three categories of symbols during analysis:

1. **Variable Symbols** - Local variables with memory locations and program counter references
2. **Function Symbols** - Called functions and the current function being analyzed  
3. **Constant Symbols** - Immediate values used in operations

Each symbol extraction method populates a `std::map<std::string, MemoryLocation>` that associates symbol names with their memory locations and usage points.

Sources: [yagi/src/ghidradecompiler.cc:23-147](), [yagi/include/ghidradecompiler.hh:37-51]()

## YagiArchitecture Class

`YagiArchitecture` extends Ghidra's `SleighArchitecture` to provide the execution environment for decompilation. It manages the type system, symbol database, action framework, and architecture-specific optimizations.

### Core Components

The architecture initializes several key subsystems during the `build*` methods:

| Component | Method | Purpose |
|-----------|--------|---------|
| `TypeManager` | `buildTypegrp()` | Manages data types and type resolution |
| `Database` | `buildDatabase()` | Symbol table with `YagiScope` |
| `LoaderFactory` | `buildLoader()` | Memory and file loading interface |
| Action System | `buildAction()` | Variable renaming and optimization actions |

### Action Framework

`YagiArchitecture` implements a sophisticated action system that processes functions through multiple stages:

**Action Execution Flow**
```mermaid
sequenceDiagram
    participant Caller
    participant YagiArch as "YagiArchitecture"
    participant InitAction as "m_initAction"
    participant ArchAction as "m_archSpecific" 
    participant RetypeAction as "m_retypeAction"
    participant RenameAction as "m_renameAction"
    participant GhidraActions as "allacts.getCurrent()"
    
    Caller->>YagiArch: "performActions(Funcdata)"
    YagiArch->>InitAction: "perform(data)"
    YagiArch->>GhidraActions: "perform(data) [break at constbase]"
    YagiArch->>ArchAction: "perform(data)"
    YagiArch->>RetypeAction: "perform(data)"
    YagiArch->>GhidraActions: "perform(data) [complete]"
    YagiArch->>RenameAction: "perform(data)"
    YagiArch-->>Caller: "return combined result"
```

### Architecture-Specific Optimizations

The architecture supports specialized actions for different processor families:

- **x86/Windows**: Control Flow Guard patching via `RuleWindowsControlFlowGuard`
- **MIPS**: T9 register optimization via `ActionMIPST9Optimization`  
- **eBPF**: System call injection via `ActionAddeBPFSyscall`

Sources: [yagi/src/yagiarchitecture.cc:104-136](), [yagi/src/yagiarchitecture.cc:86-101](), [yagi/src/yagiarchitecture.cc:386-400]()

## Decompiler Factory System

The `GhidraDecompiler::build()` method implements a factory pattern that creates configured decompiler instances:

**Factory Build Process**
```mermaid
graph TD
    BuildRequest["GhidraDecompiler::build()"]
    ComputeSleigh["compute_sleigh_id()"]
    CreateArch["new YagiArchitecture()"]
    AddOptimizations["Add arch-specific actions"]
    InitArch["architecture->init()"]
    CreateDecompiler["new GhidraDecompiler()"]
    
    BuildRequest --> ComputeSleigh
    ComputeSleigh --> CreateArch
    CreateArch --> AddOptimizations
    AddOptimizations --> InitArch
    InitArch --> CreateDecompiler
    
    subgraph "Dependencies"
        Logger["std::unique_ptr<Logger>"]
        SymbolDB["std::unique_ptr<SymbolInfoFactory>"]
        TypeDB["std::unique_ptr<TypeInfoFactory>"]
    end
    
    CreateArch --> Logger
    CreateArch --> SymbolDB  
    CreateArch --> TypeDB
```

The factory configures the architecture with:

- Sleigh language specification based on `Compiler` settings
- Default calling convention computation via `compute_default_cc()`
- Injection mappings for function name replacements
- Architecture-specific rules and actions

Sources: [yagi/src/ghidradecompiler.cc:365-413](), [yagi/include/ghidradecompiler.hh:103-108]()

## Type System Integration  

The core engine integrates closely with Yagi's type management system. `YagiArchitecture` creates a `TypeManager` instance that maintains core C types and interfaces with IDA Pro's type information.

### Core Type Definitions

The architecture initializes fundamental types during `buildTypegrp()`:

```cpp
types->setCoreType("void", 1, TYPE_VOID, false);
types->setCoreType("uint32_t", 4, TYPE_UINT, false);  
types->setCoreType("int32_t", 4, TYPE_INT, false);
types->setCoreType("float", 4, TYPE_FLOAT, false);
```

The type system supports both standard C types and IDA-specific types like `__uint8`, `__uint16` for unknown-sized integers.

Sources: [yagi/src/yagiarchitecture.cc:44-67](), [yagi/include/ghidradecompiler.hh:8-9]()

## Error Handling and Recovery

The decompilation engine implements comprehensive error handling with multiple exception types:

- `LowlevelError` - Ghidra internal errors during analysis
- `Error` - General Ghidra framework errors  
- `std::exception` - Standard C++ exceptions
- `NoDefaultCallingConvention` - Missing calling convention for architecture

All errors are logged through the injected `Logger` instance and result in `std::nullopt` return values rather than propagating exceptions to the caller.

Sources: [yagi/src/ghidradecompiler.cc:204-218](), [yagi/src/ghidradecompiler.cc:408-412]()

---

