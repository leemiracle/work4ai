<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [docs/source/intro.rst](docs/source/intro.rst)
- [package/Readme.txt](package/Readme.txt)

</details>



This document provides an overview of QBDI (QuarkslaB Dynamic binary Instrumentation), a modular, cross-platform and cross-architecture DBI framework. It covers the core architecture, supported platforms, language bindings, and key capabilities of the framework.

For detailed information about specific APIs, see [C++ API](#3.1), [C API](#3.2), [Python API](#3.3), and [Frida JavaScript API](#3.4). For build instructions, see [Build System](#5).

## What is QBDI

QBDI is a dynamic binary instrumentation framework that enables runtime analysis and modification of binary programs without requiring source code access. Unlike traditional debuggers that rely on kernel mediation, QBDI injects instrumentation code directly into the target process, providing significantly better performance for automated analysis tools.

The framework uses Just-In-Time (JIT) recompilation to intercept and instrument program execution at the basic block level. This approach allows users to insert custom analysis code before, after, or around any instruction in the target program.

Sources: [README.rst:18-22](), [docs/source/intro.rst:37-44]()

## Core Architecture

### DBI Engine Components

The following diagram shows the core components of QBDI's dynamic binary instrumentation engine:

```mermaid
graph TB
    subgraph "QBDI Core Engine"
        VM["QBDI::VM<br/>Public API Interface"] 
        Engine["QBDI::Engine<br/>Core DBI Engine"]
        EBM["ExecBlockManager<br/>Code Cache Management"]
        EB["ExecBlock<br/>JIT Code Container"]
    end
    
    subgraph "LLVM Backend"
        Disasm["LLVM Disassembler"]
        CodeGen["LLVM Code Generator"] 
        InstInfo["Architecture InstInfo"]
    end
    
    subgraph "Instrumentation System"
        InstRules["Instrumentation Rules"]
        Callbacks["Callback System"]
        MemAccess["Memory Access Monitoring"]
        PatchGen["Patch Generation"]
    end
    
    VM --> Engine
    Engine --> EBM
    Engine --> InstRules
    Engine --> Disasm
    EBM --> EB
    
    Disasm --> CodeGen
    CodeGen --> PatchGen
    
    InstRules --> Callbacks
    InstRules --> MemAccess
    
    Engine --> InstInfo
```

The `QBDI::VM` class serves as the primary interface for users, providing methods for state management, instrumentation range configuration, and callback registration. The `QBDI::Engine` handles the core JIT loop, reading original program code and generating instrumented basic blocks through the `ExecBlockManager`.

Sources: [docs/source/api_cpp.rst:12-16](), [docs/source/intro.rst:55-62]()

### Execution Flow

QBDI operates by intercepting program execution and recompiling basic blocks with instrumentation:

1. **Host/Guest Separation**: The DBI engine (host) and target program (guest) share the same process but maintain separate execution contexts
2. **Basic Block Processing**: Each iteration of the JIT loop processes one basic block - a sequence of instructions ending with a branch
3. **Code Cache**: Instrumented basic blocks are stored in a code cache (`ExecBlock`) to avoid recompilation
4. **Callback Execution**: User-defined callbacks are triggered at specified instrumentation points

Sources: [docs/source/intro.rst:39-62]()

## Language Bindings Architecture

QBDI provides multiple language interfaces built on top of the core C++ implementation:

```mermaid
graph TB
    subgraph "Core Implementation"
        CoreCpp["QBDI::VM + Engine<br/>(C++ Classes)"]
    end
    
    subgraph "API Layers"
        CppAPI["C++ API<br/>QBDI::VM direct access"]
        CAPI["C API<br/>qbdi_* functions<br/>VMInstanceRef"]
        PyAPI["Python API<br/>pyqbdi.VM class"]
        JSAPI["JavaScript API<br/>VM class (Frida)"]
    end
    
    subgraph "Integration Tools"
        QBDIPreload["QBDIPreload<br/>LD_PRELOAD injection"]
        PyPreload["PyQBDIPreload<br/>Python process injection"]
        FridaInt["frida-qbdi.js<br/>Frida integration"]
    end
    
    CoreCpp --> CppAPI
    CoreCpp --> CAPI
    CoreCpp --> PyAPI
    CoreCpp --> JSAPI
    
    CAPI --> QBDIPreload
    PyAPI --> PyPreload
    JSAPI --> FridaInt
```

The C API (`qbdi_*` functions) provides a bridge between the C++ implementation and other language bindings. Each binding maintains the same core functionality while adapting to language-specific conventions.

Sources: [docs/source/api_c.rst:9-11](), [docs/source/api_pyqbdi.rst:9-11](), [docs/source/api_js.rst:9-15]()

## Platform and Architecture Support

QBDI targets multiple operating systems and CPU architectures with varying levels of maturity:

| Architecture | Operating Systems | Execution Support | Memory Access Info |
|--------------|-------------------|-------------------|-------------------|
| x86-64 | Android, Linux, macOS, Windows | Full Support | Full Support |
| x86 | Android, Linux, macOS, Windows | Full Support | Full Support |
| ARM | Android, Linux | Early Support | Early Support |
| AArch64 | Android, Linux, macOS | Early Support | Early Support |

The x86/x86-64 support is mature and production-ready, while ARM/AArch64 support is functional but may have stability issues. Each architecture has specific implementation details in the `src/` directory structure.

Sources: [README.rst:43-52](), [docs/source/architecture_support.rst:21-49]()

## Key Features

### Instrumentation Capabilities

- **Instruction-level Callbacks**: Register callbacks to execute before (`PREINST`) or after (`POSTINST`) specific instructions
- **Memory Access Monitoring**: Track read/write operations with detailed access information
- **Mnemonic-based Instrumentation**: Target specific instruction types across all occurrences  
- **Range-based Instrumentation**: Limit instrumentation to specific address ranges or modules

### Analysis Features

- **Instruction Analysis**: Detailed instruction metadata through `InstAnalysis` structures
- **Memory Access Analysis**: Complete memory operation details via `MemoryAccess` objects
- **VM Event Tracking**: Monitor basic block entry/exit, sequence boundaries, and execution transfers
- **Symbol Resolution**: Module and symbol name resolution for instrumented addresses

Sources: [docs/source/api_cpp.rst:69-196]()

## Current Limitations

QBDI has several important limitations that users must consider:

- **No Signal Handling**: Signal processing is not supported in instrumented code
- **Single-threaded**: Does not handle thread creation or multi-threaded execution
- **No C++ Exceptions**: Exception handling mechanisms are not supported
- **Shared Process Space**: Host and guest share the same process, requiring careful handling of non-reentrant code
- **Loader Restrictions**: Cannot instrument the dynamic loader itself

These limitations are by design to maintain the framework's modularity and performance characteristics. Future versions may address some of these restrictions through additional abstraction layers.

Sources: [README.rst:30-33](), [docs/source/intro.rst:66-84]()

---

