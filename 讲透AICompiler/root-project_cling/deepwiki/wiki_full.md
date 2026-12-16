# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)

</details>



Cling is an interactive C++ interpreter built on top of the LLVM/Clang infrastructure. It provides a REPL (Read-Eval-Print Loop) environment for C++ that enables developers to execute C++ code incrementally without the traditional compile-link-run cycle. This page introduces the high-level architecture and core components of Cling.

## What is Cling?

Cling extends the Clang compiler with capabilities for incremental code interpretation. It processes C++ code on-the-fly, compiling it to machine code via LLVM's JIT (Just-In-Time) compilation infrastructure, while maintaining the full language compatibility and performance of compiled C++.

```mermaid
flowchart TD
    subgraph "Cling High-Level View"
        User["User/Client"] --> |"inputs C++ code"| UI["UserInterface"]
        UI --> MetaProc["MetaProcessor"]
        MetaProc --> |"processes"| Interpreter["Interpreter"]
        Interpreter --> |"parses"| IncrParser["IncrementalParser"]
        Interpreter --> |"executes"| IncrExec["IncrementalExecutor"]
        IncrParser --> |"creates"| Transaction["Transaction"]
        IncrExec --> |"uses"| IncrJIT["IncrementalJIT"]
        IncrJIT --> |"compiles to machine code"| LLVM["LLVM Backend"]
    end

    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Interpreter,IncrParser,IncrExec,Transaction,IncrJIT core;
```

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:10-38](), [lib/Interpreter/IncrementalParser.h:50-56]()

## Core Architecture

Cling's architecture is organized around several key components that work together to process and execute C++ code interactively:

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["UserInterface"]
        MetaProc["MetaProcessor"]
    end

    subgraph "Core Interpreter Engine"
        Interp["Interpreter"]
        IncrParser["IncrementalParser"]
        IncrExec["IncrementalExecutor"]
        TransSys["Transaction System"]
        DeclColl["DeclCollector"]
    end

    subgraph "Code Transformation"
        ASTTrans["ASTTransformer"]
        ValPrint["ValuePrinterSynthesizer"]
        NullDeref["NullDerefProtectionTransformer"]
        DynLookup["DynamicLookup"]
    end

    subgraph "Execution"
        IncrJIT["IncrementalJIT"]
        ValSys["Value System"]
    end

    subgraph "Support Systems"
        LibMgr["DynamicLibraryManager"]
        LookupHelp["LookupHelper"]
    end

    UI --> MetaProc
    MetaProc --> Interp
    Interp --> IncrParser
    Interp --> IncrExec
    Interp --> LibMgr
    Interp --> LookupHelp
    IncrParser --> TransSys
    IncrParser --> DeclColl
    IncrParser --> ASTTrans
    ASTTrans --> ValPrint
    ASTTrans --> NullDeref
    ASTTrans --> DynLookup
    IncrExec --> IncrJIT
    IncrExec --> ValSys
```

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:89-107](), [lib/Interpreter/IncrementalParser.h:50-56]()

## Key Components

### Interpreter

The `Interpreter` class serves as the central hub in Cling's architecture. It manages the incremental compilation process and provides high-level interfaces for code evaluation, declaration, and execution.

Key responsibilities include:
- Setting up the compilation environment 
- Processing user input
- Managing transactions
- Coordinating between parsing and execution

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:203-246](), [lib/Interpreter/Interpreter.cpp:401-574]()

### IncrementalParser

The `IncrementalParser` handles the parsing and compilation of incremental C++ code input. It creates and manages transactions that represent units of compilation.

Key responsibilities include:
- Creating transactions for code units
- Collecting declarations through DeclCollector
- Managing the AST transformations
- Committing transactions for execution

Sources: [lib/Interpreter/IncrementalParser.h:50-56](), [lib/Interpreter/IncrementalParser.cpp:290-342](), [lib/Interpreter/IncrementalParser.cpp:487-502]()

### Transaction System

Transactions in Cling represent units of compilation. A transaction contains code that is parsed, compiled, and executed as a single unit.

```mermaid
stateDiagram-v2
    [*] --> "kCollecting": "beginTransaction()"
    "kCollecting" --> "kCompleted": "endTransaction()"
    "kCompleted" --> "kCommitted": "commitTransaction()"
    "kCompleted" --> "kRolledBack": "rollback request"
    "kCompleted" --> "kRolledBackWithErrors": "errors detected"
    
    "kCommitted" --> [*]
    "kRolledBack" --> [*]
    "kRolledBackWithErrors" --> [*]
```

Transaction states:
- **kCollecting**: Actively collecting declarations
- **kCompleted**: Ready for code generation 
- **kCommitted**: Successfully executed
- **kRolledBack**: Transaction undone (can be due to user request or errors)

Sources: [lib/Interpreter/IncrementalParser.cpp:487-553](), [lib/Interpreter/IncrementalParser.cpp:565-693]()

### IncrementalExecutor

The `IncrementalExecutor` is responsible for executing the compiled code using LLVM's JIT compilation infrastructure. It interfaces with the LLVM JIT system to generate and execute machine code.

Sources: [lib/Interpreter/Interpreter.cpp:268-275]()

## Execution Flow

This diagram shows how code flows through the Cling system, from user input to execution:

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["User Input"] --> UI["UserInterface"]
        UI --> MetaProc["MetaProcessor"]
        MetaProc --> |"meta commands"| MetaSema["MetaSema"]
        MetaProc --> |"C++ code"| Interpreter["Interpreter::process()"]
    end
    
    subgraph "Parsing Phase"
        Interpreter --> |"calls"| Parse["parse() or declare()"]
        Parse --> IncrParser["IncrementalParser"]
        IncrParser --> |"creates"| Trans["Transaction"]
        IncrParser --> |"collects"| Decls["Declarations"]
        Trans --> |"stores"| AST["Abstract Syntax Tree"]
    end
    
    subgraph "Transformation Phase"
        AST --> ASTTrans["ASTTransformer"]
        ASTTrans --> |"applies"| NullProt["NullDerefProtection"]
        ASTTrans --> |"applies"| ValPrint["ValuePrinting"]
        ASTTrans --> |"applies"| DynLook["DynamicLookup"]
    end
    
    subgraph "Execution Phase"
        Trans --> |"committed to"| IncrExec["IncrementalExecutor"]
        IncrExec --> |"uses"| JIT["IncrementalJIT"]
        JIT --> |"generates"| LLVMIR["LLVM IR"]
        LLVMIR --> |"compiles to"| Machine["Machine Code"]
        Machine --> |"execution produces"| Result["Execution Result"]
        Result --> |"stored in"| Value["Value object"]
    end
```

Sources: [lib/Interpreter/Interpreter.cpp:816-852](), [lib/Interpreter/IncrementalParser.cpp:565-693]()

## Integration Capabilities

Cling can be integrated into other applications as a library, providing C++ interpretation capabilities. This is demonstrated by the demo application that shows how to:

1. Use Cling as a library in a compiled application
2. Pass values between compiled and interpreted code
3. Call compiled functions from interpreted code and vice versa

```mermaid
graph TD
    subgraph "Using Cling as a Library"
        App["Host Application"] --> |"creates"| Interp["cling::Interpreter"]
        App --> |"calls"| Process["Interpreter::process()"]
        App --> |"calls"| Declare["Interpreter::declare()"]
        App --> |"retrieves"| Value["cling::Value"]
        Interp --> |"uses"| CI["clang::CompilerInstance"]
        Process --> |"executes"| Code["C++ Code"]
        Code --> |"produces"| Result["Result"]
        Result --> Value
    end
```

Sources: [tools/demo/cling-demo.cpp:10-82]()

## Build System

Cling is built using CMake, which generates either a standalone application or libraries that can be integrated into other projects.

Main components that can be built:
- **cling executable**: The standalone REPL application
- **libcling**: The shared library providing Cling's functionality
- **clingInterpreter**: Core interpreter functionality
- **clingUserInterface**: User interface components
- **clingUtils**: Utility functions

Sources: [CMakeLists.txt:99-101](), [tools/driver/CMakeLists.txt:10-110](), [cmake/modules/CMakeLists.txt:1-70]()

## Table of Core Libraries

| Library | Purpose | Key Components |
|---------|---------|----------------|
| clingInterpreter | Core interpreter functionality | Interpreter, IncrementalParser, Transaction |
| clingUserInterface | User interaction | UserInterface, MetaProcessor |
| clingMetaProcessor | Command processing | MetaProcessor, MetaSema |
| clingUtils | Support utilities | AST utilities, path handling, output formatting |

Sources: [tools/driver/CMakeLists.txt:14-22](), [CMakeLists.txt:481-482]()

## APIs and Entry Points

The main entry points for using Cling programmatically are:

| Method | Purpose | Location |
|--------|---------|----------|
| `Interpreter::process()` | Compiles and executes C++ code | [lib/Interpreter/Interpreter.h:528-530]() |
| `Interpreter::declare()` | Compiles declarations without execution | [lib/Interpreter/Interpreter.h:601]() |
| `Interpreter::evaluate()` | Evaluates expressions | [lib/Interpreter/Interpreter.h:615]() |
| `Interpreter::loadLibrary()` | Loads shared libraries | [lib/Interpreter/Interpreter.h:670-671]() |

Sources: [lib/Interpreter/Interpreter.h:519-680]()

For more detailed information about specific components:
- For code compilation and execution details, see the Core Interpreter Engine [page](#2)
- For transaction management, see the Transaction System [page](#3)
- For meta commands, see the Meta Command System [page](#4)
- For library management, see the Library Management [page](#5)

---

# Page: Core Interpreter Engine

# Core Interpreter Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)

</details>



## Purpose and Scope

The Core Interpreter Engine is the central orchestration layer of Cling, implemented primarily by the `Interpreter` class. It serves as the main entry point for users and coordinates all major subsystems including parsing, compilation, AST transformation, and execution. This page describes the `Interpreter` class architecture, initialization process, public API, and how it manages the lifecycle of code processing.

For details on incremental parsing and transaction management, see [Incremental Parsing and Compilation](#2.1). For JIT compilation and execution mechanics, see [Incremental JIT and Execution](#2.2). For value capture and printing, see [Value System](#2.3).

## Class Structure and Key Components

The `Interpreter` class owns and coordinates the major subsystems that enable interactive C++ execution:

```mermaid
graph TB
    subgraph "Interpreter Class"
        Interp["Interpreter<br/>Main Orchestrator"]
        
        subgraph "Core Owned Components"
            IncrParser["m_IncrParser<br/>(IncrementalParser)<br/>Parsing & Transactions"]
            Executor["m_Executor<br/>(IncrementalExecutor)<br/>JIT & Execution"]
            LookupH["m_LookupHelper<br/>(LookupHelper)<br/>AST Queries"]
            Callbacks["m_Callbacks<br/>(InterpreterCallbacks)<br/>Extension Points"]
            CUDAComp["m_CUDACompiler<br/>(IncrementalCUDADeviceCompiler)<br/>CUDA Support"]
        end
        
        subgraph "Configuration State"
            Opts["m_Opts<br/>(InvocationOptions)<br/>Command-line Options"]
            RuntimeOpts["m_RuntimeOptions<br/>(RuntimeOptions)<br/>Runtime Flags"]
            OptLevel["m_OptLevel<br/>Optimization Level"]
            Flags["m_DynamicLookupEnabled<br/>m_RawInputEnabled<br/>m_PrintDebug"]
        end
        
        subgraph "LLVM Context"
            TSCtx["TSCtx<br/>(ThreadSafeContext)<br/>LLVM State"]
        end
        
        subgraph "Caches"
            DtorCache["m_DtorWrappers<br/>Cached Destructors"]
            CachedTrns["m_CachedTrns<br/>Known Transactions"]
            StoredStates["m_StoredStates<br/>Saved States"]
        end
    end
    
    Interp --> IncrParser
    Interp --> Executor
    Interp --> LookupH
    Interp --> Callbacks
    Interp --> CUDAComp
    Interp --> Opts
    Interp --> RuntimeOpts
    Interp --> TSCtx
    
    IncrParser --> CI["CompilerInstance<br/>(via m_CI)"]
    IncrParser --> Parser["clang::Parser<br/>(via m_Parser)"]
    IncrParser --> CodeGen["CodeGenerator<br/>(via m_CodeGen)"]
    
    Executor --> DLM["DynamicLibraryManager<br/>Library Loading"]
    Executor --> IJT["IncrementalJIT<br/>ORC JIT Engine"]
```

Sources: [include/cling/Interpreter/Interpreter.h:91-246](), [lib/Interpreter/Interpreter.cpp:205-342]()

### Primary Member Variables

| Member | Type | Purpose |
|--------|------|---------|
| `m_IncrParser` | `std::unique_ptr<IncrementalParser>` | Manages incremental parsing and transactions |
| `m_Executor` | `std::unique_ptr<IncrementalExecutor>` | Handles JIT compilation and code execution |
| `m_LookupHelper` | `std::unique_ptr<LookupHelper>` | Provides AST reflection and symbol lookup |
| `m_Callbacks` | `std::unique_ptr<InterpreterCallbacks>` | Extension mechanism for custom behavior |
| `TSCtx` | `std::unique_ptr<llvm::orc::ThreadSafeContext>` | Thread-safe LLVM context wrapper |
| `m_Opts` | `InvocationOptions` | Parsed command-line options |
| `m_RuntimeOptions` | `RuntimeOptions` | Runtime configuration flags |
| `m_OptLevel` | `int` | Current optimization level (-1 to 3) |

Sources: [include/cling/Interpreter/Interpreter.h:177-245]()

## Initialization Flow

The `Interpreter` constructor performs a complex initialization sequence that sets up the compiler infrastructure and runtime environment:

```mermaid
stateDiagram-v2
    [*] --> ParseOptions
    
    ParseOptions --> CreateLLVMContext: Success
    ParseOptions --> [*]: Help/Version
    
    CreateLLVMContext --> CreateIncrParser
    
    CreateIncrParser --> LoadPlugins
    
    LoadPlugins --> ParseLLVMArgs
    
    ParseLLVMArgs --> SetupCUDA: CUDA Host Mode
    ParseLLVMArgs --> CreateExecutor: Normal Mode
    
    SetupCUDA --> CreateExecutor
    
    CreateExecutor --> SetupModules: C++ Modules
    CreateExecutor --> ParseInit: No Modules
    
    SetupModules --> ParseInit
    
    ParseInit --> CreateLookupHelper
    
    CreateLookupHelper --> SetupCallbacks: No Modules
    CreateLookupHelper --> CallInitialize: Modules
    
    SetupCallbacks --> CallInitialize
    
    CallInitialize --> SetupTransformers
    
    SetupTransformers --> CommitInit
    
    CommitInit --> [*]
    
    note right of CreateIncrParser
        Creates CompilerInstance
        via CIFactory
    end note
    
    note right of CallInitialize
        Sets up runtime symbols:
        gCling, __dso_handle,
        __cxa_atexit overrides
    end note
```

Sources: [lib/Interpreter/Interpreter.cpp:205-342]()

### Key Initialization Steps

**1. Options Parsing and LLVM Context Creation** [lib/Interpreter/Interpreter.cpp:205-221]()

The constructor first parses command-line options via `InvocationOptions`. If simple options like `--help` or `--version` are requested, initialization stops early. Otherwise, it creates the thread-safe LLVM context:

```cpp
auto LLVMCtx = std::make_unique<llvm::LLVMContext>();
TSCtx = std::make_unique<llvm::orc::ThreadSafeContext>(std::move(LLVMCtx));
```

**2. Compiler Instance Creation** [lib/Interpreter/Interpreter.cpp:222-224]()

The `IncrementalParser` is created, which internally uses `CIFactory` to create a configured `clang::CompilerInstance`:

```cpp
m_IncrParser.reset(new IncrementalParser(this, llvmdir, moduleExtensions));
```

**3. Plugin Loading and LLVM Options** [lib/Interpreter/Interpreter.cpp:226-239]()

Requested plugins are loaded, and `-mllvm` options are processed to configure LLVM optimization passes.

**4. Executor Creation** [lib/Interpreter/Interpreter.cpp:271-280]()

Unless in syntax-only mode or CUDA device mode, the `IncrementalExecutor` is created to manage JIT compilation and execution. Library search paths from options are added to the `DynamicLibraryManager`.

**5. Callbacks Setup** [lib/Interpreter/Interpreter.cpp:191-203](), [lib/Interpreter/Interpreter.cpp:282-324]()

The callback system is initialized. For parent interpreters, an `AutoloadCallback` is created to enable automatic header loading. The timing differs for C++ modules vs PCH mode.

**6. Initialization Transaction** [lib/Interpreter/Interpreter.cpp:403-585]()

The `Initialize()` method creates initialization code that:
- Includes runtime headers (`RuntimeUniverse.h` or `CValuePrinter.h`)
- Declares global `gCling` pointer to the interpreter instance
- Sets up `gClingOpts` pointer to runtime options
- Overrides `__cxa_atexit` and related functions to intercept exit handlers
- Defines `__dso_handle` macro to reference the interpreter instance
- Includes `<new>` for C++ mode to check ABI compatibility

**7. Runtime Symbol Setup** [lib/Interpreter/Interpreter.cpp:537-576]()

For execution mode, critical runtime symbols are registered:

```cpp
m_Executor->replaceSymbol("__lljit.cxa_atexit_helper",
                          utils::FunctionToVoidPtr(&registerCxaAtExitHelper));
m_Executor->replaceSymbol("__lljit.atexit_helper",
                          utils::FunctionToVoidPtr(&registerAtExitHelper));
m_Executor->replaceSymbol("__lljit.platform_support_instance", this);
m_Executor->replaceSymbol("__dso_handle", this);
```

These overrides intercept exit handlers and ensure they reference the interpreter rather than process-level exit mechanisms.

Sources: [lib/Interpreter/Interpreter.cpp:403-585]()

## Core API Methods

The `Interpreter` class provides several public methods for compiling and executing C++ code. Each method is optimized for a specific use case:

```mermaid
graph LR
    subgraph "User API"
        Process["process()<br/>General Purpose"]
        Parse["parse()<br/>No CodeGen"]
        Declare["declare()<br/>Declarations Only"]
        Evaluate["evaluate()<br/>Expression + Value"]
        Echo["echo()<br/>Expression + Print"]
        Execute["execute()<br/>Statements Only"]
    end
    
    subgraph "Internal Workers"
        DeclareInt["DeclareInternal()<br/>Raw Declaration"]
        EvaluateInt["EvaluateInternal()<br/>Expression Wrapper"]
        WrapInput["WrapInput()<br/>Function Wrapping"]
        RunFunction["RunFunction()<br/>JIT Execute"]
    end
    
    subgraph "CompilationOptions Flags"
        CO["DeclarationExtraction<br/>ValuePrinting<br/>ResultEvaluation<br/>CodeGeneration<br/>DynamicScoping<br/>CheckPointerValidity"]
    end
    
    Process --> WrapInput
    WrapInput --> EvaluateInt
    WrapInput --> DeclareInt
    
    Parse --> DeclareInt
    Declare --> DeclareInt
    
    Evaluate --> EvaluateInt
    Echo --> EvaluateInt
    Execute --> EvaluateInt
    
    EvaluateInt --> RunFunction
    
    DeclareInt --> CO
    EvaluateInt --> CO
```

Sources: [lib/Interpreter/Interpreter.cpp:827-1056]()

### API Method Details

| Method | Purpose | CompilationOptions Settings | Use Case |
|--------|---------|---------------------------|----------|
| `process()` | Auto-detect input type and compile | Auto-configured based on input | General REPL interface |
| `parse()` | Parse without code generation | `CodeGeneration=0` | Syntax checking, module generation |
| `declare()` | Compile declarations only | `DeclarationExtraction=0` | Header includes, forward decls |
| `evaluate()` | Evaluate expression, return value | `ResultEvaluation=1`, `ValuePrinting=0` | Programmatic evaluation |
| `echo()` | Evaluate and print result | `ResultEvaluation=1`, `ValuePrinting=Auto` | Interactive expression evaluation |
| `execute()` | Wrap and run statements | `DeclarationExtraction=0`, `ValuePrinting=0` | Script-like execution |

Sources: [lib/Interpreter/Interpreter.cpp:827-1056]()

### Process Method Workflow

The `process()` method implements the most sophisticated workflow, automatically detecting whether input contains statements or just declarations:

```mermaid
sequenceDiagram
    participant User
    participant Interpreter
    participant WrapInput
    participant EvaluateInternal
    participant DeclareInternal
    participant IncrParser
    participant Executor
    
    User->>Interpreter: process(input, V, T)
    
    Interpreter->>Interpreter: Check isRawInputEnabled()
    
    alt Raw Input Mode
        Interpreter->>DeclareInternal: DeclareInternal(input, CO)
        DeclareInternal->>IncrParser: Compile(input, CO)
        IncrParser-->>DeclareInternal: Transaction*
        DeclareInternal-->>Interpreter: kSuccess/kFailure
    else Normal Mode
        Interpreter->>WrapInput: getWrapPoint(input)
        WrapInput-->>Interpreter: wrapPoint or npos
        
        alt wrapPoint == npos (declarations only)
            Interpreter->>DeclareInternal: DeclareInternal(input, CO)
        else wrapPoint found (has statements)
            Interpreter->>EvaluateInternal: EvaluateInternal(input, CO, V, T, wrapPoint)
            EvaluateInternal->>WrapInput: WrapInput(input, buffer, wrapPoint)
            WrapInput-->>EvaluateInternal: wrapped code
            EvaluateInternal->>IncrParser: Compile(wrapped, CO)
            IncrParser-->>EvaluateInternal: Transaction*
            EvaluateInternal->>Executor: RunFunction(wrapperFD, V)
            Executor-->>EvaluateInternal: ExecutionResult
        end
    end
    
    Interpreter-->>User: CompilationResult
```

Sources: [lib/Interpreter/Interpreter.cpp:827-861]()

The key decision point is `utils::getWrapPoint()`, which scans the input to determine if it contains statements that need to be wrapped in a function.

### Input Wrapping Mechanism

When the input contains statements (not just declarations), `WrapInput()` creates a wrapper function:

```mermaid
graph TB
    Input["User Input:<br/>int x = 5;<br/>x * 2"]
    
    GetWrapPoint["getWrapPoint()<br/>Identifies wrap position"]
    
    WrapInput["WrapInput()<br/>Creates wrapper function"]
    
    Wrapped["Wrapped Code:<br/>void __cling_Wrapper_N() {<br/>  int x = 5;<br/>  x * 2<br/>}"]
    
    Input --> GetWrapPoint
    GetWrapPoint --> WrapInput
    WrapInput --> Wrapped
```

The wrapper function has a unique name like `__cling_Wrapper_N` where `N` is an incrementing counter. This allows the code to execute as a function body while maintaining proper scoping.

Sources: [lib/Interpreter/Interpreter.cpp:1058-1100]()

## Runtime Universe Setup

The interpreter establishes a bidirectional connection between C++ runtime code and the interpreter instance through global symbols:

```mermaid
graph TB
    subgraph "Interpreter Instance"
        InterpThis["Interpreter* this<br/>(C++ object)"]
    end
    
    subgraph "Generated Initialization Code"
        GClingDecl["extern 'C' Interpreter* gCling"]
        GClingInit["gCling = (Interpreter*)0x..."]
        OptsDecl["RuntimeOptions* gClingOpts"]
        OptsInit["gClingOpts = (RuntimeOptions*)0x..."]
        DSOHandle["#define __dso_handle<br/>((void*)0x...)"]
    end
    
    subgraph "JIT Symbol Table"
        GClingSym["Symbol: 'gCling'<br/>Address: this"]
        CxaAtExitSym["Symbol: '__cxa_atexit'<br/>Address: registerCxaAtExitHelper"]
        DSOSym["Symbol: '__dso_handle'<br/>Address: this"]
        LLJITInstance["Symbol: '__lljit.platform_support_instance'<br/>Address: this"]
    end
    
    subgraph "Runtime Functions (cling/runtime)"
        RuntimeFunc["runtime::internal::setValueNoAlloc()<br/>runtime::internal::EvaluateT()<br/>cling::printValue()"]
    end
    
    InterpThis --> GClingInit
    InterpThis --> OptsInit
    InterpThis --> DSOHandle
    
    GClingInit --> GClingSym
    DSOHandle --> DSOSym
    
    RuntimeFunc --> GClingSym
    RuntimeFunc --> OptsInit
    
    CxaAtExitSym --> InterpThis
    LLJITInstance --> InterpThis
```

Sources: [lib/Interpreter/Interpreter.cpp:403-585]()

### Key Runtime Symbols

**`gCling` Global Pointer** [lib/Interpreter/Interpreter.cpp:441-449]()

The interpreter generates code that declares and initializes a global `gCling` pointer:

```cpp
namespace cling { namespace runtime { 
  Interpreter* gCling=(Interpreter*)0x12345678;
}}
```

This allows runtime functions (in headers like `RuntimeUniverse.h`) to call back into the interpreter for operations like value extraction and dynamic lookup.

**`gClingOpts` Runtime Options** [lib/Interpreter/Interpreter.cpp:441-443]()

Similar to `gCling`, a pointer to `m_RuntimeOptions` is made available:

```cpp
RuntimeOptions* gClingOpts=(RuntimeOptions*)0x87654321;
```

This allows runtime code to check flags like `AllowRedefinition` to enable/disable features.

**`__dso_handle` Override** [lib/Interpreter/Interpreter.cpp:479-498](), [lib/Interpreter/Interpreter.cpp:556]()

The interpreter defines `__dso_handle` as a macro pointing to the interpreter instance. This is critical because:
1. It intercepts static object destruction registration
2. It prevents conflicts with process-level `__dso_handle`
3. It allows proper cleanup when unloading transactions

**`__cxa_atexit` Interception** [lib/Interpreter/Interpreter.cpp:493-535](), [lib/Interpreter/Interpreter.cpp:540-543]()

All exit handler registration functions are overridden to call `Interpreter::AddAtExitFunc()`:

```cpp
extern "C" int __cxa_atexit(void (*f)(void*), void*, void*);
// ... later in JIT symbol table:
m_Executor->replaceSymbol("__lljit.cxa_atexit_helper",
                          utils::FunctionToVoidPtr(&registerCxaAtExitHelper));
```

This ensures exit handlers are managed by the interpreter and can be properly cleaned up during unload operations.

Sources: [lib/Interpreter/Interpreter.cpp:74-82](), [lib/Interpreter/Interpreter.cpp:537-576]()

## Configuration and State Management

### CompilationOptions Factory

The `makeDefaultCompilationOpts()` method creates a `CompilationOptions` object with defaults based on current interpreter state:

```mermaid
graph LR
    State["Interpreter State"]
    
    subgraph "Configuration Sources"
        DynLookup["m_DynamicLookupEnabled"]
        PrintDebug["m_PrintDebug"]
        RawInput["m_RawInputEnabled"]
        HasCodeGen["m_IncrParser->hasCodeGenerator()"]
        OptLvl["m_OptLevel"]
    end
    
    DefaultCO["makeDefaultCompilationOpts()"]
    
    CO["CompilationOptions<br/>DeclarationExtraction=0<br/>EnableShadowing=0<br/>ValuePrinting=Disabled<br/>CodeGeneration=...<br/>DynamicScoping=...<br/>Debug=...<br/>CheckPointerValidity=...<br/>OptLevel=..."]
    
    DynLookup --> DefaultCO
    PrintDebug --> DefaultCO
    RawInput --> DefaultCO
    HasCodeGen --> DefaultCO
    OptLvl --> DefaultCO
    
    State --> DynLookup
    State --> PrintDebug
    State --> RawInput
    State --> HasCodeGen
    State --> OptLvl
    
    DefaultCO --> CO
```

Sources: [lib/Interpreter/Interpreter.cpp:779-791]()

### State Persistence

The interpreter provides methods to snapshot and compare internal state for debugging:

| Method | Purpose |
|--------|---------|
| `storeInterpreterState(name)` | Saves AST, included files, and lookup tables to `ClangInternalState` |
| `compareInterpreterState(name)` | Compares current state with previously stored snapshot |
| `dump(what, filter)` | Dumps various internal structures (AST, decls, transactions) |
| `printIncludedFiles(out)` | Lists all included files |

These methods use `PushTransactionRAII` to ensure deserialization operations happen within a transaction context.

Sources: [lib/Interpreter/Interpreter.cpp:700-727]()

### Child Interpreter Setup

Cling supports creating child interpreters that share state with a parent:

```mermaid
graph TB
    ParentInterp["Parent Interpreter"]
    
    ChildInterp["Child Interpreter"]
    
    ExternalSource["ExternalInterpreterSource<br/>(AST Source Bridge)"]
    
    ParentAST["Parent AST Context"]
    ChildAST["Child AST Context"]
    
    ParentExec["Parent IncrementalExecutor"]
    ChildExec["Child IncrementalExecutor"]
    
    ParentInterp --> ParentAST
    ParentInterp --> ParentExec
    
    ChildInterp --> ChildAST
    ChildInterp --> ChildExec
    
    ChildAST --> ExternalSource
    ExternalSource --> ParentAST
    
    ChildExec --> ParentExec
    
    Note1["Child queries parent<br/>for declarations"]
    Note2["Child delegates<br/>symbol resolution"]
    
    ExternalSource -.-> Note1
    ChildExec -.-> Note2
```

The child constructor calls the parent constructor via delegation, then sets up:
1. `ExternalInterpreterSource` - makes parent AST visible to child's `TranslationUnitDecl`
2. External executor registration - allows child to resolve symbols from parent's JIT
3. Shared diagnostic consumer - inherits parent's diagnostics (if customized)

Sources: [lib/Interpreter/Interpreter.cpp:344-378]()

### Helper RAII Objects

The `Interpreter` class provides RAII helpers for common patterns:

| Class | Purpose | Usage |
|-------|---------|-------|
| `PushTransactionRAII` | Automatically begins and commits a transaction | Used internally for operations that trigger deserialization |
| `StateDebuggerRAII` | Captures state before/after an operation for debugging | Used when `isPrintingDebug()` is enabled |
| `InputFlagsRAII` | Temporarily changes input context flags | Used when parsing files vs. interactive input |

Sources: [include/cling/Interpreter/Interpreter.h:97-171](), [lib/Interpreter/Interpreter.cpp:101-149]()

## Compiler Instance Access

The interpreter provides controlled access to the underlying Clang infrastructure:

```mermaid
graph TB
    Interp["Interpreter"]
    
    IncrParser["IncrementalParser<br/>m_IncrParser"]
    
    CI["CompilerInstance<br/>m_CI"]
    
    subgraph "Clang Components"
        Sema["Sema"]
        PP["Preprocessor"]
        SM["SourceManager"]
        Diags["DiagnosticsEngine"]
        Parser["Parser"]
        CodeGen["CodeGenerator"]
    end
    
    Interp --> IncrParser
    IncrParser --> CI
    
    CI --> Sema
    CI --> PP
    CI --> SM
    CI --> Diags
    IncrParser --> Parser
    IncrParser --> CodeGen
    
    Methods["getCI()<br/>getSema()<br/>getDiagnostics()<br/>getParser()<br/>..."]
    
    Interp --> Methods
    Methods -.delegates to.-> IncrParser
```

Key accessor methods:
- `getCI()` / `getCIOrNull()` - Returns the `CompilerInstance` [lib/Interpreter/Interpreter.cpp:754-760]()
- `getSema()` - Returns Clang's semantic analysis object [lib/Interpreter/Interpreter.cpp:762-764]()
- `getDiagnostics()` - Returns the diagnostics engine [lib/Interpreter/Interpreter.cpp:766-768]()
- `getParser()` - Returns Clang's parser [lib/Interpreter/Interpreter.cpp:151-157]()
- `getLookupHelper()` - Returns Cling's AST reflection helper [include/cling/Interpreter/Interpreter.h:403]()

Sources: [lib/Interpreter/Interpreter.cpp:754-768]()

## Summary

The `Interpreter` class serves as Cling's central orchestrator by:

1. **Owning Core Components**: It creates and manages `IncrementalParser`, `IncrementalExecutor`, `LookupHelper`, and callback systems
2. **Coordinating Initialization**: It performs complex setup including compiler instance creation, runtime symbol injection, and plugin loading
3. **Providing Public API**: It offers multiple entry points (`process`, `declare`, `evaluate`, etc.) optimized for different use cases
4. **Managing Runtime Environment**: It establishes bidirectional communication between JIT code and the interpreter through `gCling` and other global symbols
5. **Configuring Compilation**: It creates appropriate `CompilationOptions` based on mode flags and user settings
6. **Supporting Extensions**: It enables child interpreters and callback-based customization

The interpreter delegates actual parsing to `IncrementalParser` (see [Incremental Parsing and Compilation](#2.1)) and execution to `IncrementalExecutor` (see [Incremental JIT and Execution](#2.2)), but maintains overall control of the compilation pipeline and transaction lifecycle.

Sources: [lib/Interpreter/Interpreter.cpp:1-3597](), [include/cling/Interpreter/Interpreter.h:1-880]()

---

# Page: Incremental Parsing and Compilation

# Incremental Parsing and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)

</details>



## Purpose and Scope

This document describes Cling's incremental parsing and compilation infrastructure, focusing on how C++ code is parsed line-by-line through the `IncrementalParser` class and how the Clang compiler instance is configured via `CIFactory`. It covers the creation and lifecycle of transactions during the parsing phase.

For information about AST transformations applied after parsing, see [AST Transformation System](#3.1). For details about code generation and JIT compilation, see [Incremental JIT and Execution](#2.2). For the overall transaction system lifecycle including execution, see [Transaction System](#3).

## System Overview

Cling's incremental parsing system enables C++ code to be compiled and executed interactively, one input at a time. Unlike traditional batch compilation, the system maintains persistent compiler state across inputs, accumulating declarations and definitions incrementally.

```mermaid
graph TB
    Interpreter["Interpreter"]
    IncrParser["IncrementalParser"]
    CIFactory["CIFactory"]
    CI["CompilerInstance"]
    Parser["clang::Parser"]
    Consumer["DeclCollector"]
    TransactionPool["TransactionPool"]
    
    Interpreter -->|"owns"| IncrParser
    Interpreter -->|"calls process()/parse()"| IncrParser
    
    CIFactory -->|"createCI()"| CI
    IncrParser -->|"uses"| CIFactory
    IncrParser -->|"owns"| CI
    IncrParser -->|"owns"| Parser
    IncrParser -->|"owns"| TransactionPool
    
    CI -->|"provides"| Parser
    IncrParser -->|"owns"| Consumer
    Consumer -->|"attached to"| CI
    
    IncrParser -->|"beginTransaction()"| TransactionPool
    IncrParser -->|"endTransaction()"| TransactionPool
```

**Diagram: Core Parsing Components**

The `IncrementalParser` [lib/Interpreter/IncrementalParser.h:56]() orchestrates incremental compilation by maintaining a Clang `CompilerInstance` and using it to parse successive inputs into `Transaction` objects. The `CIFactory` [include/cling/Interpreter/CIFactory.h:31]() handles the complex setup of the `CompilerInstance` with appropriate language options, include paths, and platform-specific configurations.

Sources: [lib/Interpreter/IncrementalParser.h:56-268](), [include/cling/Interpreter/CIFactory.h:1-52](), [lib/Interpreter/Interpreter.h:91-175]()

## CompilerInstance Configuration via CIFactory

The `CIFactory` namespace provides factory methods for creating properly configured `clang::CompilerInstance` objects. This is one of the most complex parts of Cling's initialization, as it must detect and configure system headers, language options, and platform-specific settings.

### Main Entry Points

| Function | Purpose |
|----------|---------|
| `CIFactory::createCI(StringRef, InvocationOptions&, ...)` | Creates CI from code string [lib/Interpreter/CIFactory.cpp:838-1004]() |
| `CIFactory::createCI(MemBufPtr_t, int argc, ...)` | Creates CI from memory buffer [lib/Interpreter/CIFactory.cpp:1006-1063]() |

### Configuration Process

```mermaid
graph TB
    Start["createCI() called"]
    
    HostArgs["AddHostArguments()<br/>Detect system headers"]
    LangOpts["SetClingCustomLangOpts()<br/>Configure C++ mode"]
    TargetOpts["SetClingTargetLangOpts()<br/>Platform-specific settings"]
    
    ResourceDir["Set resource directory<br/>for builtin headers"]
    ModuleMaps["collectModuleMaps()<br/>Setup C++ modules overlay"]
    
    CreateCI["Create CompilerInstance"]
    InitPP["Initialize Preprocessor"]
    InitSema["Initialize Sema"]
    AttachConsumer["Attach ASTConsumer"]
    
    Result["Return CompilerInstance*"]
    
    Start --> HostArgs
    HostArgs --> LangOpts
    LangOpts --> TargetOpts
    TargetOpts --> ResourceDir
    ResourceDir --> ModuleMaps
    ModuleMaps --> CreateCI
    CreateCI --> InitPP
    InitPP --> InitSema
    InitSema --> AttachConsumer
    AttachConsumer --> Result
```

**Diagram: CompilerInstance Configuration Pipeline**

Sources: [lib/Interpreter/CIFactory.cpp:838-1063]()

### System Header Detection

The `AddHostArguments()` function [lib/Interpreter/CIFactory.cpp:226-394]() performs platform-specific detection of C++ standard library headers:

**On Unix/Linux Systems:**
- Executes compiler query: `g++ -xc++ -E -v /dev/null 2>&1` to extract include paths [lib/Interpreter/CIFactory.cpp:134-164]()
- Adds paths as `-cxx-isystem` arguments
- Checks `CLING_CPPSYSINCL` environment variable for cached paths [lib/Interpreter/CIFactory.cpp:122-132]()

**On Windows Systems:**
- Uses `GetVisualStudioDirs()` to locate Visual Studio installation [lib/Interpreter/CIFactory.cpp:238-264]()
- Adds Windows SDK and Universal CRT include paths [lib/Interpreter/CIFactory.cpp:251-272]()
- Configures MSVC-specific warning suppressions [lib/Interpreter/CIFactory.cpp:274-291]()

### Language Options Configuration

The `SetClingCustomLangOpts()` function [lib/Interpreter/CIFactory.cpp:396-466]() configures Clang's language options for interactive C++:

| Option | Value | Purpose |
|--------|-------|---------|
| `IncrementalExtensions` | 1 | Enable Clang's incremental processing mode [lib/Interpreter/CIFactory.cpp:420]() |
| `RecoveryAST` | 0 | Disable recovery expressions to prevent assertions [lib/Interpreter/CIFactory.cpp:429]() |
| `Exceptions` | 1 | Enable C++ exceptions [lib/Interpreter/CIFactory.cpp:431]() |
| `CXXExceptions` | 1 | Enable C++ exception specifications [lib/Interpreter/CIFactory.cpp:433]() |

The `SetClingTargetLangOpts()` function [lib/Interpreter/CIFactory.cpp:468-510]() adds platform-specific settings such as Microsoft extensions on Windows.

Sources: [lib/Interpreter/CIFactory.cpp:226-510]()

## IncrementalParser Architecture

The `IncrementalParser` class maintains the state necessary for incremental compilation, including the Clang parser, preprocessor, and transaction management.

### Key Member Variables

```mermaid
classDiagram
    class IncrementalParser {
        -Interpreter* m_Interpreter
        -unique_ptr~CompilerInstance~ m_CI
        -unique_ptr~Parser~ m_Parser
        -DeclCollector* m_Consumer
        -deque~Transaction*~ m_Transactions
        -unique_ptr~TransactionPool~ m_TransactionPool
        -CodeGenerator* m_CodeGen
        -FileID m_VirtualFileID
        -unsigned m_VirtualFileLocOffset
        
        +IncrementalParser(Interpreter*, llvmdir, extensions)
        +Initialize(results, isChildInterpreter)
        +beginTransaction(CompilationOptions)
        +endTransaction(Transaction*)
        +Compile(input, CompilationOptions)
        +commitTransaction(ParseResultTransaction&)
    }
    
    class CompilerInstance {
        +Preprocessor& getPreprocessor()
        +Sema& getSema()
        +Parser& getParser()
        +ASTContext& getASTContext()
    }
    
    class DeclCollector {
        +HandleTopLevelDecl(DeclGroupRef)
        +setTransaction(Transaction*)
        +getTransaction()
    }
    
    class TransactionPool {
        +takeTransaction(Sema&)
        +releaseTransaction(Transaction*)
    }
    
    IncrementalParser --> CompilerInstance
    IncrementalParser --> DeclCollector
    IncrementalParser --> TransactionPool
```

**Diagram: IncrementalParser Class Structure**

Sources: [lib/Interpreter/IncrementalParser.h:56-268]()

### Initialization Sequence

The `IncrementalParser` constructor [lib/Interpreter/IncrementalParser.cpp:290-343]() performs these steps:

1. Creates `DeclCollector` consumer [lib/Interpreter/IncrementalParser.cpp:293-294]()
2. Calls `CIFactory::createCI()` to create `CompilerInstance` [lib/Interpreter/IncrementalParser.cpp:295-296]()
3. Sets up code generator if not in syntax-only mode [lib/Interpreter/IncrementalParser.cpp:317-334]()
4. Attaches `DeclCollector` with wrapper consumers [lib/Interpreter/IncrementalParser.cpp:338]()
5. Creates `FilteringDiagConsumer` for diagnostic filtering [lib/Interpreter/IncrementalParser.cpp:340]()
6. Initializes virtual file system [lib/Interpreter/IncrementalParser.cpp:342]()

The `Initialize()` method [lib/Interpreter/IncrementalParser.cpp:345-413]() completes setup:

1. Creates `TransactionPool` for transaction allocation [lib/Interpreter/IncrementalParser.cpp:348]()
2. Initializes code generator with ASTContext [lib/Interpreter/IncrementalParser.cpp:349-350]()
3. Processes PCH (precompiled header) if specified [lib/Interpreter/IncrementalParser.cpp:358-373]()
4. Registers Cling pragmas [lib/Interpreter/IncrementalParser.cpp:375]()
5. Enters main source file in preprocessor [lib/Interpreter/IncrementalParser.cpp:379]()
6. Creates and initializes `clang::Parser` [lib/Interpreter/IncrementalParser.cpp:382-385]()
7. Parses initial top-level declarations to warm up lexer [lib/Interpreter/IncrementalParser.cpp:393]()
8. Includes `<new>` header and checks ABI compatibility [lib/Interpreter/IncrementalParser.cpp:397-405]()

Sources: [lib/Interpreter/IncrementalParser.cpp:290-413]()

## Transaction Lifecycle: Parsing Phase

Transactions are the fundamental unit of incremental compilation in Cling. Each input (expression, statement, or declaration) is parsed into a transaction that tracks all declarations created during that parse.

### Transaction States During Parsing

```mermaid
stateDiagram-v2
    [*] --> kCollecting: beginTransaction()
    
    kCollecting --> kCompleted: endTransaction()
    kCollecting --> kRolledBack: Parse error
    
    kCompleted --> kCommitted: commitTransaction()
    kCompleted --> kRolledBackWithErrors: Transformation error
    
    kCommitted --> [*]
    kRolledBack --> [*]
    kRolledBackWithErrors --> [*]
    
    note right of kCollecting
        Parser actively adding
        declarations to transaction
    end note
    
    note right of kCompleted
        Parsing done, transformers
        can now process AST
    end note
    
    note right of kCommitted
        Code generated and ready
        for execution
    end note
```

**Diagram: Transaction States (Parsing Focus)**

Sources: [lib/Interpreter/IncrementalParser.cpp:487-553]()

### Creating Transactions: beginTransaction()

The `beginTransaction()` method [lib/Interpreter/IncrementalParser.cpp:487-502]() creates a new transaction:

```mermaid
graph TB
    Begin["beginTransaction(CompilationOptions)"]
    
    GetOld["Get current transaction<br/>from DeclCollector"]
    TakeNew["Get new transaction<br/>from TransactionPool"]
    SetOpts["Set CompilationOptions<br/>on new transaction"]
    
    CheckNested{"Is there an<br/>active transaction?"}
    AddNested["Add as nested transaction<br/>to current one"]
    SetCurrent["Set new transaction<br/>as current in DeclCollector"]
    
    Return["Return new Transaction*"]
    
    Begin --> GetOld
    GetOld --> TakeNew
    TakeNew --> SetOpts
    SetOpts --> CheckNested
    
    CheckNested -->|Yes| AddNested
    CheckNested -->|No| SetCurrent
    AddNested --> SetCurrent
    SetCurrent --> Return
```

**Diagram: Transaction Creation Flow**

The transaction pool [lib/Interpreter/IncrementalParser.cpp:490]() reuses `Transaction` objects to avoid repeated allocations. Nested transactions occur when parsing triggers additional compilation (e.g., template instantiation).

Sources: [lib/Interpreter/IncrementalParser.cpp:487-502]()

### Completing Transactions: endTransaction()

The `endTransaction()` method [lib/Interpreter/IncrementalParser.cpp:504-553]() finalizes a transaction after parsing:

**Steps:**
1. Verifies transaction is in `kCollecting` state [lib/Interpreter/IncrementalParser.cpp:507]()
2. Checks all nested transactions are completed [lib/Interpreter/IncrementalParser.cpp:510-515]()
3. Sets state to `kCompleted` [lib/Interpreter/IncrementalParser.cpp:517]()
4. Determines parse result from diagnostics:
   - `kFailed` if errors occurred [lib/Interpreter/IncrementalParser.cpp:527-529]()
   - `kSuccessWithWarnings` if warnings present [lib/Interpreter/IncrementalParser.cpp:530-533]()
   - `kSuccess` otherwise [lib/Interpreter/IncrementalParser.cpp:522]()
5. If transaction is empty, returns it to pool [lib/Interpreter/IncrementalParser.cpp:536-548]()
6. Otherwise, adds to transaction list [lib/Interpreter/IncrementalParser.cpp:551]()
7. Returns `ParseResultTransaction` containing transaction and parse result [lib/Interpreter/IncrementalParser.cpp:552]()

Sources: [lib/Interpreter/IncrementalParser.cpp:504-553]()

## Virtual File System for Source Locations

Clang requires valid `SourceLocation` objects for all AST nodes, including those from interactive input. Cling creates a large virtual file that doesn't exist on disk to provide valid source locations.

### Virtual File Architecture

```mermaid
graph TB
    MainBuf["Main Memory Buffer<br/>(initial input)"]
    VirtualFile["Virtual File<br/>(enormous address space)"]
    
    Input1["input_line_1<br/>SourceLocation offset 100"]
    Input2["input_line_2<br/>SourceLocation offset 200"]
    Input3["input_line_3<br/>SourceLocation offset 300"]
    InputN["input_line_N<br/>SourceLocation offset N*100"]
    
    MainBuf --> VirtualFile
    VirtualFile --> Input1
    VirtualFile --> Input2
    VirtualFile --> Input3
    VirtualFile --> InputN
    
    note1["Each input gets unique<br/>offsets in virtual file"]
    Input1 -.-> note1
```

**Diagram: Virtual File Source Location System**

The `initializeVirtualFile()` method [lib/Interpreter/IncrementalParser.cpp:860-879]() creates this virtual file:

1. Creates a `MemoryBuffer` with maximum possible size [lib/Interpreter/IncrementalParser.cpp:870-871]()
2. Adds it to `SourceManager` as main file [lib/Interpreter/IncrementalParser.cpp:872]()
3. Stores the `FileID` [lib/Interpreter/IncrementalParser.cpp:873]()
4. Initializes offset counter starting at 100 [lib/Interpreter/IncrementalParser.h:76]()

Each call to `getNextAvailableUniqueSourceLoc()` [lib/Interpreter/IncrementalParser.cpp:458-462]() returns a fresh location by incrementing the offset into this virtual file.

Sources: [lib/Interpreter/IncrementalParser.cpp:458-462](), [lib/Interpreter/IncrementalParser.cpp:860-879]()

## Parsing Process

The actual parsing of user input happens through the `Compile()` and `ParseInternal()` methods, which drive Clang's parser on wrapped input.

### High-Level Compilation Flow

```mermaid
graph TB
    Compile["Compile(input, CompilationOptions)"]
    
    BeginTx["beginTransaction()"]
    CreateBuf["Create MemoryBuffer<br/>for input string"]
    ParseOrWrap["ParseOrWrapTopLevelDecl()"]
    ParseInternal["ParseInternal(input)"]
    EndTx["endTransaction()"]
    
    WrapCheck{"Does input need<br/>wrapper function?"}
    CreateWrapper["Create wrapper:<br/>void __cling_Un{N}(void* res)"]
    ParseWrapper["Parse wrapper function"]
    
    ClangParse["clang::Parser::ParseTopLevelDecl()"]
    CollectDecls["DeclCollector captures<br/>declarations into Transaction"]
    
    Compile --> BeginTx
    BeginTx --> CreateBuf
    CreateBuf --> ParseOrWrap
    ParseOrWrap --> WrapCheck
    
    WrapCheck -->|Yes| CreateWrapper
    WrapCheck -->|No| ParseInternal
    CreateWrapper --> ParseWrapper
    ParseWrapper --> ParseInternal
    
    ParseInternal --> ClangParse
    ClangParse --> CollectDecls
    CollectDecls --> EndTx
    
    EndTx --> ReturnPRT["Return ParseResultTransaction"]
```

**Diagram: Input Compilation Flow**

Sources: [lib/Interpreter/IncrementalParser.cpp:881-936]()

### ParseInternal Implementation

The `ParseInternal()` method [lib/Interpreter/IncrementalParser.cpp:938-1041]() performs the actual parsing:

1. Creates `MemoryBuffer` from input string [lib/Interpreter/IncrementalParser.cpp:944-947]()
2. Pushes buffer onto preprocessor's include stack [lib/Interpreter/IncrementalParser.cpp:971-974]()
3. Enters caching lexer mode [lib/Interpreter/IncrementalParser.cpp:977]()
4. Enters source file in preprocessor [lib/Interpreter/IncrementalParser.cpp:978-982]()
5. Loops parsing top-level declarations:
   ```
   while (!m_Parser->ParseTopLevelDecl()) {}
   ```
   [lib/Interpreter/IncrementalParser.cpp:1026]()
6. Each parsed declaration is captured by `DeclCollector` [lib/Interpreter/DeclCollector.h]()
7. Returns parse result based on diagnostics [lib/Interpreter/IncrementalParser.cpp:1030-1039]()

The `DeclCollector::HandleTopLevelDecl()` callback [lib/Interpreter/DeclCollector.cpp]() stores each parsed declaration in the current transaction.

Sources: [lib/Interpreter/IncrementalParser.cpp:938-1041]()

### Wrapper Function Generation

For inputs containing statements or expressions (not just declarations), Cling wraps them in a function. This happens in the `Interpreter` class before calling `IncrementalParser`:

```cpp
// In Interpreter::WrapInput()
std::string wrapper = "void __cling_Un" + std::to_string(counter) + "(void* res) {\n";
wrapper += input;
wrapper += "\n}";
```

The wrapper name format is `__cling_Un{N}` where N is a unique counter [lib/Interpreter/Interpreter.cpp:2185-2190]().

Sources: [lib/Interpreter/Interpreter.cpp:2185-2265]()

## Integration with Interpreter

The `Interpreter` class provides the public API that internally uses `IncrementalParser`:

| Interpreter Method | IncrementalParser Usage |
|-------------------|------------------------|
| `process()` [lib/Interpreter/Interpreter.cpp:827-861]() | Wraps input, calls `Compile()`, commits transaction |
| `parse()` [lib/Interpreter/Interpreter.cpp:863-874]() | Calls `Compile()` with `CodeGeneration=0` |
| `declare()` [lib/Interpreter/Interpreter.cpp:966-1021]() | Calls `DeclareInternal()` → `Compile()` |
| `evaluate()` [lib/Interpreter/Interpreter.cpp:1023-1031]() | Calls `EvaluateInternal()` → wraps → `Compile()` |

The typical flow from user input to parsed transaction:

```mermaid
sequenceDiagram
    participant User
    participant Interpreter
    participant IncrParser as IncrementalParser
    participant Parser as clang::Parser
    participant Collector as DeclCollector
    participant Tx as Transaction
    
    User->>Interpreter: process("int x = 42;")
    Interpreter->>Interpreter: WrapInput() if needed
    Interpreter->>IncrParser: Compile(input, opts)
    IncrParser->>IncrParser: beginTransaction(opts)
    IncrParser->>Tx: Create new Transaction
    Tx-->>IncrParser: Transaction*
    IncrParser->>Collector: setTransaction(Tx)
    IncrParser->>Parser: ParseTopLevelDecl()
    Parser->>Collector: HandleTopLevelDecl(DeclGroup)
    Collector->>Tx: append(DeclGroup)
    Parser-->>IncrParser: Parse complete
    IncrParser->>IncrParser: endTransaction(Tx)
    IncrParser-->>Interpreter: ParseResultTransaction
    Interpreter->>IncrParser: commitTransaction(PRT)
    IncrParser-->>Interpreter: Transaction committed
```

**Diagram: User Input Processing Sequence**

Sources: [lib/Interpreter/Interpreter.cpp:827-1031](), [lib/Interpreter/IncrementalParser.cpp:881-936]()

## Module Management

When code generation is enabled, `IncrementalParser` creates LLVM modules to hold generated code.

The `StartModule()` method [lib/Interpreter/IncrementalParser.cpp:559-563]() creates a new LLVM module:

```cpp
llvm::Module* IncrementalParser::StartModule() {
  return getCodeGenerator()->StartModule(makeModuleName(),
                                         *m_Interpreter->getLLVMContext(),
                                         getCI()->getCodeGenOpts());
}
```

Module names follow the pattern `cling-module-{N}` where N is incremented with each module [lib/Interpreter/IncrementalParser.cpp:555-557]().

The `codeGenTransaction()` method [lib/Interpreter/IncrementalParser.cpp:707-764]() finalizes code generation:

1. Completes any deferred template instantiations [lib/Interpreter/IncrementalParser.cpp:650]()
2. Calls `CodeGenerator::HandleTranslationUnit()` to finalize code generation [lib/Interpreter/IncrementalParser.cpp:741]()
3. Releases the LLVM module from code generator [lib/Interpreter/IncrementalParser.cpp:746]()
4. Attaches module to transaction [lib/Interpreter/IncrementalParser.cpp:749]()
5. Creates new module for next transaction [lib/Interpreter/IncrementalParser.cpp:762]()

Sources: [lib/Interpreter/IncrementalParser.cpp:555-764]()

## Error Handling and Diagnostics

The `FilteringDiagConsumer` class [lib/Interpreter/IncrementalParser.cpp:123-236]() wraps the diagnostic client to suppress certain warnings that are expected in interactive mode:

**Suppressed in Interactive Mode:**
- `warn_unused_expr` - Unused expression results
- `warn_unused_result` - Unused function call results  
- `warn_unused_call` - Unused function calls
- `warn_unused_comparison` - Unused comparison expressions
- `ext_return_has_expr` - Return with expression in void function

The filter tracks whether to ignore diagnostics using a stack [lib/Interpreter/IncrementalParser.cpp:124](), allowing nested contexts with different diagnostic policies.

Sources: [lib/Interpreter/IncrementalParser.cpp:123-236]()

## Summary

The incremental parsing system provides the foundation for Cling's interactive C++ execution:

1. **CIFactory** sets up a properly configured `CompilerInstance` with system headers and language options
2. **IncrementalParser** maintains persistent compiler state and orchestrates incremental parsing
3. **Transactions** track each parse as a unit that can be compiled, committed, or rolled back
4. **Virtual file system** provides valid source locations for all interactive inputs
5. **DeclCollector** captures parsed declarations into transactions
6. **Module management** organizes generated LLVM IR into discrete units

This architecture enables C++ code to be parsed interactively while maintaining the full power of Clang's semantic analysis and the ability to incrementally build upon previous declarations.

Sources: [lib/Interpreter/IncrementalParser.cpp:1-1041](), [lib/Interpreter/CIFactory.cpp:1-1436](), [lib/Interpreter/Interpreter.cpp:1-3597]()

---

# Page: Incremental JIT and Execution

# Incremental JIT and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Interpreter/BackendPasses.cpp](lib/Interpreter/BackendPasses.cpp)
- [lib/Interpreter/BackendPasses.h](lib/Interpreter/BackendPasses.h)
- [lib/Interpreter/IncrementalExecutor.cpp](lib/Interpreter/IncrementalExecutor.cpp)
- [lib/Interpreter/IncrementalExecutor.h](lib/Interpreter/IncrementalExecutor.h)
- [lib/Interpreter/IncrementalJIT.cpp](lib/Interpreter/IncrementalJIT.cpp)
- [lib/Interpreter/IncrementalJIT.h](lib/Interpreter/IncrementalJIT.h)
- [lib/Interpreter/TransactionUnloader.cpp](lib/Interpreter/TransactionUnloader.cpp)
- [lib/Interpreter/TransactionUnloader.h](lib/Interpreter/TransactionUnloader.h)

</details>



This page documents the core Just-In-Time compilation and execution system in Cling. It explains how C++ code fragments are compiled on-demand, executed, and optionally unloaded, providing Cling with its interactive capabilities. For information about the Transaction system that manages code units, see [Transaction System](#3).

## Overview

The Incremental JIT and Execution system compiles LLVM IR modules into executable machine code on-demand. The `IncrementalExecutor` orchestrates the compilation pipeline through `BackendPasses` (LLVM optimization) and `IncrementalJIT` (ORC JIT compilation). This enables interactive C++ by allowing code to be added, executed, and removed at runtime.

**System Architecture: Core JIT Pipeline**

```mermaid
flowchart LR
    subgraph "lib/Interpreter"
        Transaction["Transaction<br/>(owns Module)"]
        IncrExec["IncrementalExecutor<br/>m_JIT, m_BackendPasses"]
        BP["BackendPasses<br/>runOnModule()"]
        IncrJIT["IncrementalJIT<br/>LLJIT wrapper"]
    end
    
    subgraph "LLVM Infrastructure"
        LLJIT["LLJIT"]
        ObjLayer["ObjectLinkingLayer<br/>or RTDyldObjectLinkingLayer"]
        MemMgr["ClingMemoryManager<br/>or ClingJITLinkMemoryManager"]
    end
    
    Transaction --> |"takeModule()"| IncrExec
    IncrExec --> |"runOnModule()"| BP
    BP --> |"optimized Module"| IncrJIT
    IncrJIT --> |"addIRModule()"| LLJIT
    LLJIT --> |"uses"| ObjLayer
    ObjLayer --> |"allocates via"| MemMgr
```

Sources: [lib/Interpreter/IncrementalExecutor.h:55-62](), [lib/Interpreter/IncrementalExecutor.cpp:36-59](), [lib/Interpreter/IncrementalJIT.h:58-138]()
</thinking>

<old_str>
#### Symbol Resolution

The JIT resolves symbols through a chain of `DefinitionGenerator` objects attached to JITDylib instances:

**Symbol Resolution Pipeline**

```mermaid
flowchart TD
    Lookup["Symbol Lookup Request"] --> MainJD["MainJITDylib<br/>(user code)"]
    MainJD --> |"not found"| ProcJD["ProcessSymbolsJITDylib"]
    
    subgraph "ProcessSymbolsJITDylib Generators"
        Gen1["RTDynamicLibrarySearchGenerator<br/>GetForCurrentProcess()"]
        Gen2["RTDynamicLibrarySearchGenerator<br/>ExtraLibHandle"]
        Gen3["DelegateGenerator<br/>(parent interpreter)"]
        
        Gen1 --> |"dlsym()"| HostProc["Host Process Symbols"]
        Gen2 --> |"dlsym()"| ExtraLib["Extra Library Symbols"]
        Gen3 --> |"Jit->lookupLinkerMangled()"| ParentJIT["Parent IncrementalJIT"]
    end
    
    ProcJD --> Gen1
    Gen1 --> |"not found"| Gen2
    Gen2 --> |"not found"| Gen3
    Gen3 --> |"not found"| Error["SymbolsNotFound Error"]
    
    Error --> ErrorHandler["ErrorReporter lambda"]
    ErrorHandler --> HandleMissing["IncrementalExecutor::<br/>HandleMissingFunction()"]
```

- **RTDynamicLibrarySearchGenerator** (lines 284-370): Custom generator that tracks symbols resolved via `dlsym` using a `ResourceTracker`, enabling proper cleanup when libraries are unloaded
- **DelegateGenerator** (lines 378-399): Allows cross-interpreter symbol lookup by delegating to another `IncrementalJIT`'s `lookupLinkerMangled()` method
- **m_ForbidDlSymbols** (line 116, 622-640): Prevents recursive `dlsym` calls when `IncludeHostSymbols=false`

Sources: [lib/Interpreter/IncrementalJIT.cpp:284-370](), [lib/Interpreter/IncrementalJIT.cpp:378-399](), [lib/Interpreter/IncrementalJIT.cpp:619-643](), [lib/Interpreter/IncrementalExecutor.cpp:63-66]()
</old_str>

<new_str>
#### Memory Management

The JIT system uses platform-specific memory managers controlled by the `UseJITLink()` function:

**Memory Manager Selection Logic**

```mermaid
flowchart TD
    UseJITLink["UseJITLink(Triple)"] --> |"returns true"| JITLink["JITLink path"]
    UseJITLink --> |"returns false"| RTDyld["RTDyld path"]
    
    JITLink --> ObjLinkLayer["ObjectLinkingLayer"]
    ObjLinkLayer --> CJLMM["ClingJITLinkMemoryManager<br/>(InProcessMemoryManager)"]
    
    RTDyld --> RTDyldLayer["RTDyldObjectLinkingLayer"]
    RTDyldLayer --> CMM["ClingMemoryManager<br/>(SectionMemoryManager)"]
    
    CJLMM --> |"deallocate() disabled"| Alloc1["FinalizedAlloc.release()"]
    CMM --> |"releaseMappedMemory() disabled"| Alloc2["Memory leak by design"]
    
    Note1["Architecture-specific:<br/>aarch64, riscv64, etc."]
    Note1 -.-> JITLink
    
    Note2["Reserves contiguous memory<br/>for .text/.data/.rodata"]
    Note2 -.-> CMM
```

- **ClingJITLinkMemoryManager** (lines 250-269): Overrides `deallocate()` to prevent memory release, keeping `FinalizedAlloc` objects alive
- **ClingMemoryManager** (lines 133-247): Implements `reserveAllocationSpace()` to pre-allocate contiguous memory blocks for code and data sections, critical for exception handling which requires contiguous `.text` and `.eh_frame` sections

Sources: [lib/Interpreter/IncrementalJIT.cpp:99-269](), [lib/Interpreter/IncrementalJIT.cpp:401-423](), [lib/Interpreter/IncrementalJIT.cpp:554-610]()

## Core Components

### IncrementalJIT

The `IncrementalJIT` class is responsible for Just-In-Time compilation of LLVM IR into executable machine code. It wraps LLVM's ORC JIT infrastructure to provide incremental compilation capabilities.

#### Key Features

- Built on top of LLVM's `LLJIT` framework
- Manages JIT-compiled modules and their lifecycle
- Provides symbol resolution across compiled modules
- Supports runtime code unloading
- Handles platform-specific compilation details

```mermaid
classDiagram
    class IncrementalJIT {
        -LLJIT* Jit
        -TargetMachine* m_TM
        -ThreadSafeContext SingleThreadedContext
        -map~Transaction*, ResourceTrackerSP~ m_MainResourceTrackers
        -map~Module*, ThreadSafeModule~ m_CompiledModules
        +IncrementalJIT(IncrementalExecutor&, CompilerInstance&, EPC, Error&, ExtraLibHandle, Verbose)
        +addModule(Transaction&)
        +removeModule(const Transaction&)
        +getSymbolAddress(StringRef, bool)
        +addOrReplaceDefinition(StringRef, ExecutorAddr)
        +runCtors()
    }
```

Sources: [lib/Interpreter/IncrementalJIT.h:58-138](). [lib/Interpreter/IncrementalJIT.cpp:459-668]().

#### Memory Management

The JIT system employs specialized memory managers depending on the platform and configuration:

- `ClingMemoryManager`: A custom memory manager derived from LLVM's `SectionMemoryManager` that reserves contiguous memory for code and data sections
- `ClingJITLinkMemoryManager`: Used when JITLink is enabled, manages allocation and ensures memory isn't deallocated during runtime

```mermaid
flowchart TD
    subgraph "Memory Management"
        JIT["IncrementalJIT"] --> |JITLink enabled?| CJLMM["ClingJITLinkMemoryManager"]
        JIT --> |JITLink disabled?| CMM["ClingMemoryManager"]
        
        CJLMM --> |no deallocation during runtime| MemBlocks1["Memory blocks"]
        CMM --> |reserves contiguous memory| MemBlocks2["Code/Data sections"]
    end
```

Sources: [lib/Interpreter/IncrementalJIT.cpp:46-216](). 

#### Custom Optimization Passes

Cling implements custom LLVM passes in the `BackendPasses::CreatePasses()` pipeline:

| Pass Name | Purpose | Implementation |
|-----------|---------|----------------|
| `WorkAroundConstructorPriorityBugPass` | Adjusts constructor priorities to ensure stable ordering | Lines 90-151 |
| `UniqueInitFunctionNamePass` | Renames `__cxx_global_var_init*` functions to avoid name collisions | Lines 48-87 |
| `KeepLocalGVPass` | Changes internal linkage to weak to preserve symbols for incremental linking | Lines 154-195 |
| `WeakTypeinfoVTablePass` | Changes `_ZT*` (typeinfo/vtable) symbols to weak linkage | Lines 248-278 |
| `ReuseExistingWeakSymbols` | Converts weak symbol definitions to declarations if already JIT-compiled | Lines 352-422 |
| `PreventLocalOptPass` | Removes `dso_local` and adjusts visibility to prevent cross-module optimization assumptions | Lines 198-245 |
| `UniqueCUDAStructorName` | Makes CUDA module constructors/destructors unique | Lines 286-346 |

These passes run before standard LLVM optimization pipelines (`buildO0DefaultPipeline()` or `buildPerModuleDefaultPipeline()`).

Sources: [lib/Interpreter/BackendPasses.cpp:48-346](), [lib/Interpreter/BackendPasses.cpp:460-554]()

### IncrementalExecutor

The `IncrementalExecutor` class manages the execution of JIT-compiled code and coordinates with the interpreter to handle C++ language features like static initialization and destruction.

#### Key Features

- Initializes and manages the `IncrementalJIT`
- Runs static initializers for global variables
- Executes wrapper functions for expression evaluation
- Handles C++ `atexit` functions for proper destruction
- Resolves missing symbols and provides diagnostics
- Facilitates cross-interpreter symbol lookup

```mermaid
classDiagram
    class IncrementalExecutor {
        -IncrementalJIT* m_JIT
        -BackendPasses* m_BackendPasses
        -InterpreterCallbacks* m_Callbacks
        -AtExitFunctions m_AtExitFuncs
        -unordered_set~string~ m_unresolvedSymbols
        -DynamicLibraryManager m_DyLibManager
        +runStaticInitializersOnce(Transaction&)
        +executeWrapper(StringRef, Value*)
        +getAddressOfGlobal(StringRef, bool*)
        +AddAtExitFunc(void (*)(void*), void*, Transaction*)
        +runAtExitFuncs()
        +runAndRemoveStaticDestructors(Transaction*)
    }
```

Sources: [lib/Interpreter/IncrementalExecutor.h:55-279](). [lib/Interpreter/IncrementalExecutor.cpp:36-352]().

#### Static Initialization and Destruction

The executor manages the lifecycle of global objects through:

1. `runStaticInitializersOnce`: Runs constructors for global objects
2. `runAndRemoveStaticDestructors`: Runs destructors for global objects when a transaction is unloaded
3. `AddAtExitFunc`: Registers destructors to be called at the appropriate time
4. `runAtExitFuncs`: Runs all registered destructors in the correct order

Sources: [lib/Interpreter/IncrementalExecutor.cpp:155-195]().

### BackendPasses

The `BackendPasses` class manages LLVM optimization passes that run on the IR before JIT compilation. These passes improve code quality and handle Cling-specific requirements.

#### Key Features

- Creates optimization pipelines based on the desired optimization level
- Runs Cling-specific passes to address issues like uniqueness of global constructors
- Configures the LLVM PassManager with appropriate analysis passes
- Adjusts symbol linkage and visibility for better JIT performance

```mermaid
flowchart TD
    subgraph "BackendPasses System"
        Module["LLVM Module"] --> |input to| MPM["ModulePassManager"]
        
        MPM --> |runs| ClingPasses["Cling-specific Passes"]
        MPM --> |runs| OptPasses["Optimization Passes"]
        
        ClingPasses --> UniqueInit["UniqueInitFunctionNamePass"]
        ClingPasses --> KeepLocal["KeepLocalGVPass"]
        ClingPasses --> WeakTypeinfo["WeakTypeinfoVTablePass"]
        ClingPasses --> ReuseWeak["ReuseExistingWeakSymbols"]
        ClingPasses --> PreventLocal["PreventLocalOptPass"]
        
        OptPasses --> O0["O0 Passes"]
        OptPasses --> O1["O1 Passes"]
        OptPasses --> O2["O2 Passes"]
        OptPasses --> O3["O3 Passes"]
    end
    
    OptLevel["Optimization Level"] --> |configures| OptPasses
```

Sources: [lib/Interpreter/BackendPasses.h:39-58](). [lib/Interpreter/BackendPasses.cpp:444-574]().

### Module Addition Process

When `IncrementalExecutor::runStaticInitializersOnce()` is called:

**Transaction Compilation and Registration Flow**

```mermaid
sequenceDiagram
    participant T as Transaction
    participant IE as IncrementalExecutor
    participant BP as BackendPasses
    participant IJ as IncrementalJIT
    participant LLJIT as LLJIT
    
    Note over IE: runStaticInitializersOnce(T)
    IE->>IE: emitModule(T)
    IE->>T: getModule()
    T-->>IE: llvm::Module*
    
    IE->>BP: runOnModule(*Module, OptLevel)
    Note over BP: CreatePasses()<br/>MPM.run(M, MAM)
    BP-->>IE: optimized Module
    
    IE->>IJ: addModule(T)
    IJ->>IJ: createResourceTracker()
    Note over IJ: MainRT = MainJITDylib.createResourceTracker()<br/>ProcessRT = ProcessSymbolsJITDylib.createResourceTracker()
    IJ->>T: takeModule()
    T-->>IJ: unique_ptr<Module>
    
    IJ->>IJ: Reset function sections
    Note over IJ: Fn.setSection("") for all functions
    
    IJ->>IJ: ThreadSafeModule(Module, SingleThreadedContext)
    IJ->>LLJIT: addIRModule(MainRT, TSM)
    LLJIT-->>IJ: Error or Success
    
    Note over IE: Check m_unresolvedSymbols
    IE->>IJ: runCtors()
    IJ->>LLJIT: initialize(MainJITDylib)
    Note over LLJIT: Execute llvm.global_ctors
```

Key steps in `IncrementalJIT::addModule()` (lines 710-745):
1. Create `ResourceTrackerSP` for both `MainJITDylib` and `ProcessSymbolsJITDylib`
2. Take ownership of module from transaction
3. Reset function sections to avoid macOS exception handling issues
4. Wrap module in `ThreadSafeModule` with `SingleThreadedContext`
5. Add to LLJIT via `addIRModule()` with resource tracker
6. Store module pointer in `m_CompiledModules` map (via `setNotifyCompiled` callback)

Sources: [lib/Interpreter/IncrementalExecutor.cpp:155-177](), [lib/Interpreter/IncrementalExecutor.h:238-244](), [lib/Interpreter/IncrementalJIT.cpp:710-745]()

## Execution Workflow

The following diagram illustrates the full workflow of how code passes through the Incremental JIT and Execution system:

```mermaid
sequenceDiagram
    participant Transaction
    participant IncrementalExecutor
    participant BackendPasses
    participant IncrementalJIT
    participant LLJIT
    participant Runtime
    
    Transaction->>IncrementalExecutor: runStaticInitializersOnce()
    IncrementalExecutor->>IncrementalExecutor: emitModule()
    IncrementalExecutor->>BackendPasses: runOnModule()
    BackendPasses->>BackendPasses: CreatePasses()
    BackendPasses->>Transaction: Apply optimization passes to module
    IncrementalExecutor->>IncrementalJIT: addModule()
    IncrementalJIT->>LLJIT: addIRModule()
    IncrementalJIT->>LLJIT: runCtors()
    LLJIT->>Runtime: Execute static initializers
    
    Note over Transaction, Runtime: Execution of function (e.g. expression evaluation)
    
    Transaction->>IncrementalExecutor: executeWrapper()
    IncrementalExecutor->>IncrementalExecutor: jitInitOrWrapper()
    IncrementalExecutor->>IncrementalJIT: getSymbolAddress()
    IncrementalJIT->>LLJIT: lookup()
    LLJIT->>IncrementalExecutor: Return function pointer
    IncrementalExecutor->>Runtime: Call JIT-compiled function
    Runtime->>IncrementalExecutor: Return result as Value
```

Sources: [lib/Interpreter/IncrementalExecutor.cpp:155-177](). [lib/Interpreter/IncrementalExecutor.cpp:204-221](). [lib/Interpreter/IncrementalExecutor.h:234-244]().

### Module Addition Process

When a new transaction (unit of code) is processed:

1. The transaction's LLVM module is optimized by `BackendPasses`
2. The module is added to `IncrementalJIT`
3. A resource tracker is created to manage the module's lifecycle
4. Static initializers are run if needed
5. The module is ready for execution

```mermaid
flowchart TD
    Transaction[Transaction] --> |takeModule| Module["LLVM Module"]
    Module --> |optimized by| BP["BackendPasses"]
    BP --> |produces| OptModule["Optimized Module"]
    OptModule --> |addModule| IJIT["IncrementalJIT"]
    IJIT --> |creates| RT["ResourceTracker"]
    RT --> |tracks| TSM["ThreadSafeModule"]
    TSM --> |added to| LLJIT["LLJIT"]
    LLJIT --> |calls| Initializers["Static Initializers"]
```

Sources: [lib/Interpreter/IncrementalExecutor.h:234-244](). [lib/Interpreter/IncrementalJIT.cpp:614-648]().

### Module Removal Process

When a transaction is unloaded:

1. `IncrementalExecutor` runs destructors for the transaction's global objects
2. `IncrementalJIT` removes the module using its resource tracker
3. The module's symbols are removed from the JIT's symbol tables
4. Memory allocated for the module's code and data is marked as no longer used (but not freed during runtime)

Sources: [lib/Interpreter/IncrementalJIT.cpp:651-668](). [lib/Interpreter/IncrementalExecutor.cpp:179-195](). [lib/Interpreter/TransactionUnloader.cpp:115-182]().

## JIT Compilation Internals

### CompilerInstance to Machine Code

The JIT compilation process converts Clang's AST (through LLVM IR) into executable machine code:

```mermaid
flowchart LR
    subgraph "Compiler Frontend"
        CI["CompilerInstance"] --> |produces| AST["Abstract Syntax Tree"]
        AST --> |converted to| IR["LLVM IR Module"]
    end
    
    subgraph "JIT Compilation Pipeline"
        IR --> |optimized by| BP["BackendPasses"]
        BP --> |produces| OIR["Optimized IR"]
        OIR --> |compiled by| IJIT["IncrementalJIT"]
        IJIT --> |uses| TM["TargetMachine"]
        IJIT --> |uses| MC["Memory Manager"]
        IJIT --> |produces| Code["Machine Code"]
    end
    
    subgraph "Execution"
        Code --> |registered in| ST["Symbol Table"]
        ST --> |lookup by| IExec["IncrementalExecutor"]
        IExec --> |calls| FP["Function Pointer"]
    end
```

Sources: [lib/Interpreter/IncrementalJIT.cpp:366-409](). [lib/Interpreter/BackendPasses.cpp:444-574]().

### Symbol Resolution and Error Diagnostics

`IncrementalJIT::getSymbolAddress()` (lines 817-850) implements a two-stage lookup:

**Symbol Lookup Flow**

```mermaid
flowchart TD
    GetSymAddr["getSymbolAddress(Name, IncludeHostSymbols)"]
    
    GetSymAddr --> LockCheck{IncludeHostSymbols?}
    LockCheck --> |false| ForbidLock["Lock SkipHostProcessLookup<br/>Insert Name into m_ForbidDlSymbols"]
    LockCheck --> |true| MainLookup["Jit->lookup(MainJITDylib, Name)"]
    ForbidLock --> MainLookup
    
    MainLookup --> MainFound{Found?}
    MainFound --> |yes| UnlockReturn["Unlock if needed<br/>Return address"]
    MainFound --> |no| ProcLookup["Jit->lookup(*ProcessSymbolsJITDylib, Name)"]
    
    ProcLookup --> ProcFound{Found?}
    ProcFound --> |yes| UnlockReturn
    ProcFound --> |no| InsertUnresolved["m_unresolvedSymbols.insert(Name)"]
    
    InsertUnresolved --> Diagnose["diagnoseUnresolvedSymbols()"]
    Diagnose --> HandleMissing["HandleMissingFunction(symbol)"]
    HandleMissing --> SearchLib["DynamicLibraryManager::<br/>searchLibrariesForSymbol()"]
    SearchLib --> Demangle["platform::Demangle(symbol)"]
    Demangle --> UserError["Print error with library suggestion"]
    UserError --> ReturnStub["Return &unresolvedSymbol stub"]
```

**Error Reporting Chain** (IncrementalExecutor::diagnoseUnresolvedSymbols, lines 289-352):

1. Check `m_unresolvedSymbols` set
2. Trigger `InterpreterCallbacks::LibraryLoadingFailed()` for each symbol
3. Demangle symbol name using `platform::Demangle()`
4. Search for symbol in known libraries via `DynamicLibraryManager::searchLibrariesForSymbol()`
5. Print user-friendly error: *"Symbol found in 'libfoo.so'; did you mean to load it with '.L libfoo.so'?"*
6. Return pointer to `unresolvedSymbol()` stub function to avoid crashes

Sources: [lib/Interpreter/IncrementalJIT.cpp:817-850](), [lib/Interpreter/IncrementalExecutor.cpp:96-116](), [lib/Interpreter/IncrementalExecutor.cpp:289-352]()

## Special Handling Features

### Memory Management and Code Unloading

Cling's JIT system needs special memory management to handle code unloading:

1. When JITLink is enabled (default on macOS and RISC-V), `ClingJITLinkMemoryManager` is used
2. Otherwise, `ClingMemoryManager` is used to manage contiguous memory blocks
3. Neither actually frees memory during runtime to avoid issues with functions potentially still in use

Sources: [lib/Interpreter/IncrementalJIT.cpp:46-216](). [lib/Interpreter/IncrementalJIT.cpp:474-519]().

### Cross-Interpreter Symbol Sharing

Parent-child interpreter relationships are established via `registerExternalIncrementalExecutor()`:

**Cross-Interpreter Delegation**

```mermaid
flowchart TB
    subgraph Parent["Parent Interpreter"]
        ParentIE["IncrementalExecutor"]
        ParentIJ["IncrementalJIT"]
        ParentIE --> ParentIJ
    end
    
    subgraph Child["Child Interpreter"]
        ChildIE["IncrementalExecutor"]
        ChildIJ["IncrementalJIT"]
        ChildProcJD["ProcessSymbolsJITDylib"]
        ChildIE --> ChildIJ
        ChildIJ --> ChildProcJD
    end
    
    RegisterCall["registerExternalIncrementalExecutor(ParentIE)"]
    RegisterCall --> GetGen["ParentIJ->getGenerator()"]
    GetGen --> CreateDelegate["DelegateGenerator(lambda)"]
    CreateDelegate --> Lambda["lambda: ParentIJ->lookupLinkerMangled(Name)"]
    Lambda --> AddGen["ChildProcJD->addGenerator(DelegateGenerator)"]
    
    subgraph "Symbol Lookup in Child"
        ChildLookup["Symbol lookup in Child"]
        ChildLookup --> ChildProcGen["ProcessSymbolsJITDylib Generators"]
        ChildProcGen --> HostGen["RTDynamicLibrarySearchGenerator<br/>(host process)"]
        HostGen --> ParentGen["DelegateGenerator<br/>(parent JIT)"]
        ParentGen --> ParentJITLookup["Jit->lookupLinkerMangled(Name)<br/>in Parent"]
    end
```

**Implementation:**

- `IncrementalExecutor::registerExternalIncrementalExecutor()` (lines 63-66): Calls `m_JIT->addGenerator(IE.m_JIT->getGenerator())`
- `IncrementalJIT::getGenerator()` (lines 705-708): Returns `DelegateGenerator` with lambda that calls `Jit->lookupLinkerMangled()`
- `DelegateGenerator::tryToGenerate()` (lines 385-398): Invokes lookup lambda for each requested symbol

This allows child interpreters to access symbols defined in parent interpreters transparently.

Sources: [lib/Interpreter/IncrementalExecutor.cpp:63-66](), [lib/Interpreter/IncrementalJIT.cpp:705-708](), [lib/Interpreter/IncrementalJIT.cpp:378-399]()

### Error Handling

The JIT system provides comprehensive error handling:

1. Symbol resolution errors trigger diagnostic messages
2. Missing symbols are reported with suggestions for which libraries to load
3. Compiler errors in JIT-compiled code are reported through Clang's diagnostic system
4. Runtime errors in JIT-compiled code can be caught through normal C++ exception handling

Sources: [lib/Interpreter/IncrementalJIT.cpp:578-606](). [lib/Interpreter/IncrementalExecutor.cpp:106-115](). [lib/Interpreter/IncrementalExecutor.cpp:290-352]().

## Conclusion

The Incremental JIT and Execution system is the core that enables Cling to interpret C++ code interactively. It provides a seamless workflow from code parsing to execution, with careful handling of C++ language features like static initialization and destruction. The system's flexibility allows for incremental addition and removal of code, making it suitable for interactive use.

Understanding this system is crucial for anyone looking to extend Cling or integrate it with other tools. The careful balance between performance, correctness, and flexibility makes it a powerful foundation for C++ interpreters and interactive tools.

---

# Page: Value System

# Value System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/DynamicLookupLifetimeHandler.h](include/cling/Interpreter/DynamicLookupLifetimeHandler.h)
- [include/cling/Interpreter/DynamicLookupRuntimeUniverse.h](include/cling/Interpreter/DynamicLookupRuntimeUniverse.h)
- [include/cling/Interpreter/RuntimePrintValue.h](include/cling/Interpreter/RuntimePrintValue.h)
- [include/cling/Interpreter/Value.h](include/cling/Interpreter/Value.h)
- [lib/Interpreter/Value.cpp](lib/Interpreter/Value.cpp)
- [lib/Interpreter/ValuePrinter.cpp](lib/Interpreter/ValuePrinter.cpp)
- [test/Prompt/ValuePrinter/Collections.C](test/Prompt/ValuePrinter/Collections.C)
- [test/Prompt/ValuePrinter/TuplesAndPairs.C](test/Prompt/ValuePrinter/TuplesAndPairs.C)

</details>



The Value System in Cling provides a mechanism for representing, storing, and displaying C++ values of arbitrary types within the interpreter environment. It enables the interpreter to handle type-safe operations on values, manage memory for complex objects, and provide a consistent interface for value display. This page documents the core components of the Value System, their interactions, and how they integrate with the rest of the interpreter.

## Overview

The Value System is a foundational component of Cling that bridges the gap between compile-time and runtime type information. It allows the interpreter to:

- Store values of arbitrary C++ types with their associated type information
- Safely manage memory for values that require heap allocation
- Perform type-safe casting and access operations
- Display values in a human-readable format
- Support interpreter features like expression evaluation and variable inspection

Sources: [include/cling/Interpreter/Value.h:87-97](), [lib/Interpreter/Value.cpp:135-137]()

## Core Components

```mermaid
classDiagram
    class Value {
        +Storage m_Storage
        -bool m_NeedsManagedAlloc
        -TypeKind m_TypeKind
        -void* m_Type
        -Interpreter* m_Interpreter
        +Value()
        +Value(QualType Ty, Interpreter& Interp)
        +~Value()
        +getType() QualType
        +getASTContext() ASTContext&
        +needsManagedAllocation() bool
        +isValid() bool
        +hasValue() bool
        +template<typename T> T castAs()
        +print(raw_ostream& Out)
    }
    
    class Storage {
        +bool m_Bool
        +char m_Char_S
        +signed char m_SChar
        +int m_Int
        +...
        +void* m_Ptr
    }
    
    class AllocatedValue {
        -unsigned m_RefCnt
        -DtorFunc_t m_DtorFunc
        -unsigned long m_AllocSize
        -unsigned long m_NElements
        -char m_Payload[1]
        +getFromPayload(void* payload)
        +Retain()
        +Release()
    }
    
    Value *-- Storage : contains
    Value ..> AllocatedValue : uses for complex objects
```

### Value Class

The `cling::Value` class is the central component of the Value System. It represents a type-value pair providing type-safe access to values of any C++ type. Values can represent simple built-in types, pointers, references, or even complex objects.

Key features:

- **Type information**: Stores Clang's `QualType` to maintain type safety
- **Multi-purpose storage**: Uses a union to efficiently store built-in types or pointers
- **Memory management**: Special handling for complex objects requiring heap allocation
- **Type-safe casting**: Template methods for safely casting to supported types
- **Value printing**: Integration with the printing system for display

Sources: [include/cling/Interpreter/Value.h:97-308](), [lib/Interpreter/Value.cpp:137-226]()

### Storage Mechanism

The Value class uses a union-based storage mechanism to hold values of different types:

```mermaid
flowchart TD
    Value["Value Object"] --> Storage["Storage Union"]
    Storage --> SimpleTypes["Built-in Types\n(bool, int, float, etc.)"]
    Storage --> Pointer["void* m_Ptr"]
    
    Pointer --> Direct["Direct Value\n(small objects)"]
    Pointer --> Managed["AllocatedValue\n(complex objects)"]
    
    Managed --> Payload["Object Data"]
    Managed --> RefCount["Reference Count"]
    Managed --> Destructor["Destructor Function"]
```

The Storage union contains:
- Fields for all built-in types (bool, char, int, float, etc.)
- A void pointer that can either point directly to a value or to an AllocatedValue for managed objects

For complex objects or those requiring special memory management, the system uses an `AllocatedValue` which implements reference counting and proper destruction.

Sources: [include/cling/Interpreter/Value.h:99-106](), [lib/Interpreter/Value.cpp:38-133]()

## Memory Management

The Value System employs sophisticated memory management for complex objects:

### Reference Counting

For complex objects that need heap allocation, the system uses reference counting:

```mermaid
sequenceDiagram
    participant Client
    participant Value as "Value Object"
    participant AllocVal as "AllocatedValue"
    
    Client->>Value: Create Value(complexType)
    Value->>AllocVal: CreatePayload(size, dtor)
    AllocVal-->>Value: payload pointer
    
    Note over Value,AllocVal: Value created with m_RefCnt=1
    
    Client->>Value: Copy Value
    Value->>AllocVal: getFromPayload()->Retain()
    AllocVal->>AllocVal: m_RefCnt++
    
    Client->>Value: Destroy Value copy
    Value->>AllocVal: getFromPayload()->Release()
    AllocVal->>AllocVal: m_RefCnt--
    AllocVal->>AllocVal: if m_RefCnt==0, call m_DtorFunc and deallocate
```

### Managed Allocation

The `AllocatedValue` class manages the lifecycle of complex objects:

1. **Allocation**: When a Value with complex type is created, AllocatedValue allocates the necessary memory
2. **Reference tracking**: Each Value referring to the same object increments the reference counter
3. **Destruction**: When reference count reaches zero, the destructor is called and memory is freed
4. **Array support**: Handles arrays of objects, calling destructor for each element

Sources: [lib/Interpreter/Value.cpp:38-133](), [lib/Interpreter/Value.cpp:249-267]()

## Type System Integration

The Value class integrates closely with Clang's type system:

```mermaid
flowchart TD
    Value["Value Object"] --> QualType["clang::QualType\n(stored as void*)"]
    QualType --> TypeChecking["Type checking & validation"]
    QualType --> TypeCasting["Type-safe casting"]
    QualType --> TypePrinting["Type representation in output"]
    
    Value --> TypeKind["TypeKind enum\n(optimized type access)"]
    TypeKind --> BuiltinAccess["Direct access for builtins"]
    TypeKind --> PointerAccess["Pointer type handling"]
    
    Value --> ASTContext["Interpreter's ASTContext"]
    ASTContext --> TypeSize["Determine type size"]
    ASTContext --> TypeProperties["Access type properties"]
```

Key features:

- Stores Clang's `QualType` for complete type information
- Uses a `TypeKind` enum for optimized access to common types 
- Integrates with the interpreter's `ASTContext` for type operations
- Provides safe casting through template methods

Sources: [include/cling/Interpreter/Value.h:108-116](), [lib/Interpreter/Value.cpp:145-169]()

## Value Printing System

The Value System includes a sophisticated printing mechanism to display values in a human-readable format:

```mermaid
flowchart TD
    Client["Client Code"] --> PrintValue["printValue(Value*)"]
    PrintValue --> TypeInfo["Get Type Information"]
    PrintValue --> ValueInfo["Get Value Representation"]
    
    TypeInfo --> FormatType["Format Type String"]
    ValueInfo --> PrintUnpacked["printUnpackedClingValue()"]
    
    PrintUnpacked --> BuiltinHandler["Built-in Type Handlers"]
    PrintUnpacked --> EnumHandler["Enum Value Handler"]
    PrintUnpacked --> FunctionHandler["Function Value Handler"]
    PrintUnpacked --> StringHandler["String Value Handler"]
    PrintUnpacked --> DefaultHandler["Default Pointer Handler"]
    
    BuiltinHandler --> PrintPrimitives["Print numbers, chars, etc."]
    EnumHandler --> PrintEnum["Print enum name & value"]
    FunctionHandler --> PrintFunc["Print function location & body"]
    
    FormatType --> Output["Formatted Output"]
    PrintUnpacked --> Output
```

### Value Printer Implementation

The printing system consists of:

1. **Type-specific printers**: Special handling for built-in types, enums, functions, pointers, etc.
2. **Extensible framework**: Ability to add custom printers for user-defined types
3. **Collection printing**: Special handling for STL containers like vectors, maps, etc.
4. **Runtime print value generation**: Code that synthesizes print statements for complex types

Sources: [lib/Interpreter/ValuePrinter.cpp:55-997](), [include/cling/Interpreter/RuntimePrintValue.h:38-369]()

### Printing Process

When a value needs to be displayed:

1. The system gets the type information from the Value object
2. It determines the appropriate printer function based on the type
3. For built-in types, it directly formats the value
4. For complex types, it may call into specialized printing functions
5. For very complex types, it can generate and execute code to print the value

Sources: [lib/Interpreter/ValuePrinter.cpp:954-972](), [lib/Interpreter/ValuePrinter.cpp:870-949]()

## Integration with Interpreter

The Value System is tightly integrated with the Cling interpreter:

```mermaid
flowchart TD
    Interpreter["Interpreter"] --> Evaluate["evaluate()"]
    Evaluate --> CreateValue["Create Value object"]
    CreateValue --> SetValue["Set value from expression"]
    
    Interpreter --> LookupHelper["LookupHelper"]
    LookupHelper --> GetTypeInfo["Get type information"]
    GetTypeInfo --> Value["Value Object"]
    
    Interpreter --> CompileDtor["compileDtorCallFor()"]
    CompileDtor --> AllocatedValue["AllocatedValue"]
    
    Value --> PrintValue["printValue()"]
    PrintValue --> Output["Human-readable output"]
    
    Transaction["Transaction"] --> WrapperFD["Wrapper FunctionDecl"]
    WrapperFD --> LastExpr["Last Expression"]
    LastExpr --> Value
```

Integration points:

1. **Expression evaluation**: Results of expressions are stored in Value objects
2. **Type resolution**: The interpreter provides type information needed by Values
3. **Destructor compilation**: For complex types, the interpreter compiles destructor calls
4. **Value printing**: The interpreter uses the Value system to display results

Sources: [test/Interfaces/evaluate.C:15-110](), [lib/Interpreter/ValuePrinter.cpp:574-671]()

## Example Usage

The following table shows common usage patterns of the Value system in Cling:

| Operation | Description | Example |
|-----------|-------------|---------|
| Expression Evaluation | Evaluating C++ expressions | `gCling->evaluate("return 1;", V);` |
| Value Inspection | Examining value contents | `V.getType()`, `V.castAs<int>()` |
| Value Printing | Displaying values | `V.print(llvm::outs())`, `V.dump()` |
| Memory Management | Handling complex objects | `Value(QualType, Interpreter&)` |
| Type Casting | Safe type conversion | `V.castAs<double>()` |

Sources: [test/Interfaces/evaluate.C:18-28](), [test/Prompt/ValuePrinter/Assignments.C:11-69]()

## Practical Applications

The Value System enables several key interpreter features:

1. **Interactive evaluation**: Results of expressions can be safely stored and accessed
2. **Type-safe operations**: Values maintain their type information for safety
3. **Automatic memory management**: Complex objects are properly destroyed
4. **Rich display capabilities**: Values can be displayed in a meaningful way
5. **Integration with dynamic lookup**: Values can be used with dynamic language features

Sources: [lib/Interpreter/ValuePrinter.cpp:572-726](), [include/cling/Interpreter/DynamicLookupRuntimeUniverse.h:52-59]()

The Value System is a cornerstone of Cling's ability to provide a rich, interactive C++ environment while maintaining type safety and proper memory management.

---

# Page: Transaction System

# Transaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/Transaction.h](include/cling/Interpreter/Transaction.h)
- [lib/Interpreter/ASTTransformer.cpp](lib/Interpreter/ASTTransformer.cpp)
- [lib/Interpreter/ASTTransformer.h](lib/Interpreter/ASTTransformer.h)
- [lib/Interpreter/CheckEmptyTransactionTransformer.cpp](lib/Interpreter/CheckEmptyTransactionTransformer.cpp)
- [lib/Interpreter/CheckEmptyTransactionTransformer.h](lib/Interpreter/CheckEmptyTransactionTransformer.h)
- [lib/Interpreter/DeclCollector.cpp](lib/Interpreter/DeclCollector.cpp)
- [lib/Interpreter/DeclCollector.h](lib/Interpreter/DeclCollector.h)
- [lib/Interpreter/Transaction.cpp](lib/Interpreter/Transaction.cpp)
- [lib/Interpreter/TransactionPool.h](lib/Interpreter/TransactionPool.h)
- [test/CodeUnloading/TransactionPool.C](test/CodeUnloading/TransactionPool.C)

</details>



The transaction system is Cling's fundamental mechanism for organizing incremental C++ input into manageable units of work. Each transaction represents a discrete batch of declarations, macros, and code that can be parsed, transformed, compiled, and potentially unloaded as a cohesive unit. Transactions enable Cling's interactive capabilities by tracking what was added when, allowing code to be rolled back or unloaded during experimentation.

For information about the AST transformation pipeline that operates on transactions, see [AST Transformation System](#3.1). For details on dynamic symbol resolution within transactions, see [Dynamic Lookup System](#3.2).

## Transaction Class Overview

The `Transaction` class ([include/cling/Interpreter/Transaction.h:54-541]()) serves as a container for all declarations, macros, and metadata associated with a single unit of parsed input. It maintains both the AST-level declarations and the generated LLVM IR module, providing a complete snapshot of incrementally added code.

**Core responsibilities:**
- Store declarations collected during parsing via `DeclGroupRef` containers
- Track transaction state through a well-defined state machine
- Maintain compilation options specific to this unit of code
- Support nesting for hierarchical code organization
- Enable code unloading by retaining module information
- Provide iteration over declarations, macros, and nested transactions

Sources: [include/cling/Interpreter/Transaction.h:45-53](), [lib/Interpreter/Transaction.cpp:28-51]()

## Transaction State Machine

Transactions progress through a well-defined lifecycle with five possible states, each representing a distinct phase of processing.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> kCollecting: Transaction created
    
    kCollecting --> kCompleted: endTransaction()
    kCollecting --> kRolledBack: Parse error
    
    kCompleted --> kCommitted: Code generation succeeds
    kCompleted --> kRolledBackWithErrors: Transformation fails
    
    kCommitted --> [*]: Transaction complete
    kRolledBack --> [*]: Transaction aborted
    kRolledBackWithErrors --> [*]: Transaction aborted with errors
    
    note right of kCollecting
        Declarations being appended
        State: m_State = 0
    end note
    
    note right of kCompleted
        Parsing complete
        Ready for transformation
        State: m_State = 1
    end note
    
    note right of kCommitted
        Code generated and loaded
        Executable in memory
        State: m_State = 4
    end note
```

**State definitions** ([include/cling/Interpreter/Transaction.h:207-214]()):

| State | Value | Description |
|-------|-------|-------------|
| `kCollecting` | 0 | Transaction is actively collecting declarations from the parser |
| `kCompleted` | 1 | Parsing finished; declarations ready for transformation |
| `kRolledBack` | 2 | Transaction aborted cleanly without errors |
| `kRolledBackWithErrors` | 3 | Transaction aborted due to compilation errors |
| `kCommitted` | 4 | Code successfully generated, compiled, and loaded into memory |

The state field is stored compactly as a 3-bit unsigned integer ([include/cling/Interpreter/Transaction.h:138]()).

Sources: [include/cling/Interpreter/Transaction.h:207-214](), [lib/Interpreter/Transaction.cpp:41](), [lib/Interpreter/Transaction.cpp:345-353]()

## Transaction Structure

### Core Data Members

```mermaid
classDiagram
    class Transaction {
        -DeclQueue m_DeclQueue
        -DeclQueue m_DeserializedDeclQueue
        -unique_ptr~NestedTransactions~ m_NestedTransactions
        -Transaction* m_Parent
        -unsigned m_State : 3
        -unsigned m_IssuedDiags : 2
        -bool m_Unloading : 1
        -CompilationOptions m_Opts
        -NamespaceDecl* m_DefinitionShadowNS
        -unique_ptr~Module~ m_Module
        -Module* m_CompiledModule
        -IncrementalExecutor* m_Exe
        -FunctionDecl* m_WrapperFD
        -Transaction* m_Next
        -Sema& m_Sema
        -MacroDirectiveInfoQueue m_MacroDirectiveInfoQueue
        -FileID m_BufferFID
        +append(DelayCallInfo)
        +getState() State
        +setState(State)
        +getModule() Module*
        +getWrapperFD() FunctionDecl*
    }
    
    class DelayCallInfo {
        +DeclGroupRef m_DGR
        +ConsumerCallInfo m_Call
        +print()
        +dump()
    }
    
    class MacroDirectiveInfo {
        +IdentifierInfo* m_II
        +MacroDirective* m_MD
        +print()
        +dump()
    }
    
    Transaction "1" *-- "0..*" DelayCallInfo : m_DeclQueue
    Transaction "1" *-- "0..*" MacroDirectiveInfo : m_MacroDirectiveInfoQueue
    Transaction "1" o-- "0..*" Transaction : m_NestedTransactions
    Transaction "0..1" --> "0..1" Transaction : m_Parent
    Transaction --> "1" Sema : m_Sema
```

**Declaration queues** ([include/cling/Interpreter/Transaction.h:116-128]()):
- `m_DeclQueue`: Primary declarations from direct parsing
- `m_DeserializedDeclQueue`: Declarations loaded from PCH/PCM files

Each entry is a `DelayCallInfo` structure ([include/cling/Interpreter/Transaction.h:72-88]()) that records not just the declaration but also which Clang consumer callback (`ConsumerCallInfo`) originally produced it (e.g., `kCCIHandleTopLevelDecl`, `kCCIHandleVTable`). This preserves the exact sequence of Clang's internal processing.

**Module and execution state** ([include/cling/Interpreter/Transaction.h:156-172]()):
- `m_Module`: Unique pointer to the LLVM IR module generated for this transaction
- `m_CompiledModule`: Raw pointer used for ORCv2 unloading compatibility
- `m_Exe`: Pointer to `IncrementalExecutor` for code unloading operations
- `m_WrapperFD`: The wrapper function declaration if one exists

**Compilation metadata**:
- `m_Opts`: `CompilationOptions` controlling transformers and code generation
- `m_IssuedDiags`: Tracks whether errors or warnings occurred (2 bits)
- `m_BufferFID`: Source file ID for the input buffer that started this transaction

Sources: [include/cling/Interpreter/Transaction.h:113-198](), [lib/Interpreter/Transaction.cpp:38-51]()

### Nested Transactions

Transactions support hierarchical nesting, allowing child transactions to be created within a parent transaction. This structure reflects nested scopes or includes processed during parsing.

```mermaid
graph TB
    ParentTx["Transaction (Parent)<br/>m_Parent = nullptr"]
    NestedTx1["Transaction (Nested 1)<br/>m_Parent = Parent"]
    NestedTx2["Transaction (Nested 2)<br/>m_Parent = Parent"]
    Marker1["DelayCallInfo<br/>m_DGR = null<br/>m_Call = kCCINone"]
    Marker2["DelayCallInfo<br/>m_DGR = null<br/>m_Call = kCCINone"]
    
    ParentTx --> Marker1
    ParentTx --> Marker2
    Marker1 -.marks start of.-> NestedTx1
    Marker2 -.marks start of.-> NestedTx2
    
    ParentTx -- "m_NestedTransactions[0]" --> NestedTx1
    ParentTx -- "m_NestedTransactions[1]" --> NestedTx2
```

When a nested transaction is added ([lib/Interpreter/Transaction.cpp:97-109]()), a marker with null `DeclGroupRef` is inserted into the parent's declaration queue to indicate where the nested transaction begins. The `removeNestedTransaction()` method ([lib/Interpreter/Transaction.cpp:111-134]()) removes both the nested transaction and its corresponding marker.

Sources: [lib/Interpreter/Transaction.cpp:97-134](), [include/cling/Interpreter/Transaction.h:421-437]()

## Declaration Collection

The `DeclCollector` class ([lib/Interpreter/DeclCollector.h:43-116]()) acts as the bridge between Clang's AST parsing infrastructure and Cling's transaction system. It implements `clang::ASTConsumer` and intercepts all declarations produced by the parser, appending them to the current transaction.

### DeclCollector Architecture

```mermaid
graph LR
    ClangParser["Clang Parser<br/>clang::Parser"]
    ClangSema["Clang Sema<br/>clang::Sema"]
    DeclCollector["DeclCollector<br/>ASTConsumer"]
    Transaction["Transaction<br/>m_CurTransaction"]
    Transformers["AST Transformers<br/>m_TransactionTransformers"]
    CodeGen["Code Generator<br/>m_Consumer"]
    
    ClangParser --> ClangSema
    ClangSema --> DeclCollector
    DeclCollector --> Transaction
    DeclCollector --> Transformers
    DeclCollector --> CodeGen
    
    DeclCollector -- "append(DelayCallInfo)" --> Transaction
    Transformers -- "Transform(Decl*)" --> DeclCollector
```

**Key methods** ([lib/Interpreter/DeclCollector.h:96-104]()):
- `HandleTopLevelDecl(DeclGroupRef)`: Receives top-level declarations
- `HandleInterestingDecl(DeclGroupRef)`: Receives declarations of special interest
- `HandleTagDeclDefinition(TagDecl*)`: Receives complete struct/class definitions
- `HandleVTable(CXXRecordDecl*)`: Receives vtable generation requests
- `HandleCXXImplicitFunctionInstantiation(FunctionDecl*)`: Receives template instantiations
- `HandleCXXStaticMemberVarInstantiation(VarDecl*)`: Receives static member instantiations
- `CompleteTentativeDefinition(VarDecl*)`: Receives tentative definition completions

Each callback creates a `DelayCallInfo` with the appropriate `ConsumerCallInfo` tag and appends it to the current transaction.

Sources: [lib/Interpreter/DeclCollector.h:43-116](), [lib/Interpreter/DeclCollector.cpp:191-332]()

### DelayCallInfo Structure

The `DelayCallInfo` structure ([include/cling/Interpreter/Transaction.h:72-88]()) captures both the declaration content and its processing context:

```cpp
struct DelayCallInfo {
  clang::DeclGroupRef m_DGR;     // The declaration(s)
  ConsumerCallInfo m_Call;        // How it was received
};
```

**ConsumerCallInfo enumeration** ([include/cling/Interpreter/Transaction.h:56-66]()):

| Value | Callback Origin |
|-------|----------------|
| `kCCINone` | Marker for nested transaction boundaries |
| `kCCIHandleTopLevelDecl` | Standard top-level declaration |
| `kCCIHandleInterestingDecl` | Declaration flagged as interesting by Sema |
| `kCCIHandleTagDeclDefinition` | Complete tag (struct/class/enum) definition |
| `kCCIHandleVTable` | Virtual table generation request |
| `kCCIHandleCXXImplicitFunctionInstantiation` | Template function instantiation |
| `kCCIHandleCXXStaticMemberVarInstantiation` | Static member variable instantiation |
| `kCCICompleteTentativeDefinition` | Tentative definition (C language feature) |

This information allows Cling to replay the exact sequence of events if needed, maintaining compatibility with Clang's internal processing order.

Sources: [include/cling/Interpreter/Transaction.h:56-88](), [lib/Interpreter/Transaction.cpp:246-287]()

### Macro Collection

Macros are collected separately through a `PPCallbacks` adapter ([lib/Interpreter/DeclCollector.cpp:76-104]()). The `PPAdapter` class intercepts `MacroDefined` and `MacroUndefined` callbacks and stores them as `MacroDirectiveInfo` structures in the transaction.

```mermaid
sequenceDiagram
    participant PP as Preprocessor
    participant Adapter as DeclCollector::PPAdapter
    participant Tx as Transaction
    
    PP->>Adapter: MacroDefined(Token, MacroDirective)
    Adapter->>Tx: append(MacroDirectiveInfo)
    
    PP->>Adapter: MacroUndefined(Token, MacroDirective)
    Adapter->>Tx: append(MacroDirectiveInfo)
```

The `MacroDirectiveInfo` structure ([include/cling/Interpreter/Transaction.h:95-111]()) stores both the `IdentifierInfo` (macro name) and the `MacroDirective` (definition) to enable unloading:

```cpp
struct MacroDirectiveInfo {
  clang::IdentifierInfo* m_II;
  const clang::MacroDirective* m_MD;
};
```

Sources: [lib/Interpreter/DeclCollector.cpp:76-104](), [include/cling/Interpreter/Transaction.h:95-111](), [lib/Interpreter/Transaction.cpp:207-233]()

## Transaction Lifecycle Operations

### Creation and Initialization

Transactions are created by `IncrementalParser` through the `TransactionPool` (see next section). Upon construction ([lib/Interpreter/Transaction.cpp:28-36]()), the `Initialize()` method ([lib/Interpreter/Transaction.cpp:38-51]()) resets all members to their default state.

### Appending Declarations

The `append()` family of methods adds content to a transaction:

```cpp
// Append with full DelayCallInfo
void append(DelayCallInfo DCI);

// Convenience: wrap DeclGroupRef with kCCIHandleTopLevelDecl
void append(clang::DeclGroupRef DGR);

// Convenience: wrap single Decl
void append(clang::Decl* D);

// Force append even if transaction completed
void forceAppend(DelayCallInfo DCI);
```

The standard `append()` asserts that the transaction is in `kCollecting` state ([lib/Interpreter/Transaction.cpp:136-141]()). The `forceAppend()` variant ([lib/Interpreter/Transaction.cpp:143-193]()) allows adding declarations to completed transactions, used by transformers that inject additional declarations.

**Deserialized declarations** are segregated into `m_DeserializedDeclQueue` ([lib/Interpreter/Transaction.cpp:189-192]()). The `comesFromASTReader()` method ([lib/Interpreter/Transaction.cpp:389-416]()) determines if a declaration originated from a PCH/PCM file, considering both `isFromASTFile()` and module compilation contexts.

Sources: [lib/Interpreter/Transaction.cpp:136-204](), [lib/Interpreter/Transaction.cpp:389-416]()

### Transaction Completion

When `IncrementalParser::endTransaction()` is called, the transaction transitions from `kCollecting` to `kCompleted`. At this point:
1. No more declarations can be appended via standard `append()`
2. The declaration queue is finalized
3. AST transformers can begin processing
4. Nested transactions must be committed or rolled back

### Commit and Rollback

**Commit** ([include/cling/Interpreter/Transaction.h:212]()): Transitions the transaction to `kCommitted` state after successful code generation. The generated `llvm::Module` is stored in `m_Module`, and the `m_CompiledModule` pointer is set for unloading support.

**Rollback**: Transitions to either `kRolledBack` or `kRolledBackWithErrors`. This can occur due to:
- Parse errors during `kCollecting`
- Transformation failures during `kCompleted`
- Explicit undo requests (`.undo` meta-command)

Nested transactions must reach `kCommitted` or rolled back state before their parent can be finalized ([lib/Interpreter/Transaction.cpp:56-62]()).

Sources: [include/cling/Interpreter/Transaction.h:207-214](), [lib/Interpreter/Transaction.cpp:53-63]()

### Code Unloading

Committed transactions retain their LLVM module to enable code unloading. The `m_Module` field ([include/cling/Interpreter/Transaction.h:158]()) provides the unique pointer to the module, while `m_CompiledModule` ([include/cling/Interpreter/Transaction.h:168]()) is a raw pointer hack for ORCv2 compatibility ([include/cling/Interpreter/Transaction.h:160-168]()).

The `m_Exe` field ([include/cling/Interpreter/Transaction.h:172]()) points to the `IncrementalExecutor` responsible for unloading this transaction's code. The `m_Unloading` flag ([include/cling/Interpreter/Transaction.h:145]()) prevents nested transactions from being created during unload operations.

Sources: [include/cling/Interpreter/Transaction.h:156-172](), [lib/Interpreter/Transaction.cpp:42-50]()

## Transaction Pool

The `TransactionPool` class ([lib/Interpreter/TransactionPool.h:22-86]()) manages memory reuse for transactions, avoiding repeated heap allocations during interactive sessions.

### Pool Architecture

```mermaid
graph TB
    Pool["TransactionPool<br/>m_Transactions"]
    T1["Transaction 1<br/>State: kNumStates"]
    T2["Transaction 2<br/>State: kNumStates"]
    T3["Transaction 3<br/>State: kNumStates"]
    Active["Active Transaction<br/>State: kCollecting"]
    
    Pool -.contains.-> T1
    Pool -.contains.-> T2
    Pool -.contains.-> T3
    
    subgraph "Pool Size"
        T1
        T2
        T3
    end
    
    Pool -- "takeTransaction()" --> Active
    Active -- "releaseTransaction()" --> Pool
    
    note1["kPoolSize = 16<br/>SmallVector capacity"]
    note2["Destructed but memory retained<br/>State set to kNumStates"]
```

### Memory Management Strategy

**Taking a transaction** ([lib/Interpreter/TransactionPool.h:48-56]()):
```cpp
Transaction* takeTransaction(clang::Sema& S) {
  if (kDebugMode || m_Transactions.empty())
    T = new Transaction(S);
  else
    T = new (m_Transactions.pop_back_val()) Transaction(S);  // Placement new
  return T;
}
```

In release builds, if the pool is non-empty, placement new constructs a new `Transaction` over the existing memory.

**Releasing a transaction** ([lib/Interpreter/TransactionPool.h:60-84]()):
```cpp
void releaseTransaction(Transaction* T, bool reuse = true) {
  // Must be completed or rolled back
  assert((T->getState() == Transaction::kCompleted ||
          T->getState() == Transaction::kRolledBack));
  
  // Remove from parent if nested
  if (T->getParent())
    T->getParent()->removeNestedTransaction(T);
  
  if (reuse && m_Transactions.size() < kPoolSize) {
    T->m_State = Transaction::kNumStates;  // Mark as recycled
    T->~Transaction();                      // Explicit destructor
    m_Transactions.push_back(T);            // Return to pool
  } else {
    delete T;                               // Exceed capacity, deallocate
  }
}
```

The transaction's destructor is called explicitly, but the memory is retained. The state is set to `kNumStates` ([lib/Interpreter/TransactionPool.h:78]()) to mark it as invalid and catch accidental reuse.

**Debug mode**: In debug builds (`kDebugMode = 1`), the pool is disabled and transactions are always freshly allocated ([lib/Interpreter/TransactionPool.h:24-28]()). This helps detect use-after-free bugs during development.

Sources: [lib/Interpreter/TransactionPool.h:22-86](), [include/cling/Interpreter/Transaction.h:200-201]()

## Integration with AST Transformers

Transactions serve as the context for AST transformation. The `ASTTransformer` base class ([lib/Interpreter/ASTTransformer.h:34-113]()) receives a pointer to the current transaction when transforming declarations.

### Transformer-Transaction Interface

```mermaid
graph LR
    DeclCollector["DeclCollector<br/>m_CurTransaction"]
    TT1["TransactionTransformer 1"]
    TT2["TransactionTransformer 2"]
    WT1["WrapperTransformer 1"]
    WT2["WrapperTransformer 2"]
    Transaction["Transaction"]
    
    DeclCollector --> TT1
    TT1 --> TT2
    TT2 --> WT1
    WT1 --> WT2
    
    DeclCollector -. "getTransaction()" .-> Transaction
    TT1 -. "m_Transaction" .-> Transaction
    TT2 -. "m_Transaction" .-> Transaction
    WT1 -. "m_Transaction" .-> Transaction
    WT2 -. "m_Transaction" .-> Transaction
```

**Key transformer methods** ([lib/Interpreter/ASTTransformer.h:96-99]()):
```cpp
Result Transform(clang::Decl* D, Transaction* T) {
  m_Transaction = T;
  return Transform(D);
}
```

Transformers can:
- Access transaction state via `getTransaction()`
- Read compilation options via `getCompilationOpts()`
- Emit new declarations via `Emit()`, which appends to the transaction
- Query transaction metadata (parent, nesting, module)

The `DeclCollector` applies transformers in sequence ([lib/Interpreter/DeclCollector.cpp:134-160]()), setting error diagnostics on the transaction if any transformer fails.

Sources: [lib/Interpreter/ASTTransformer.h:34-113](), [lib/Interpreter/DeclCollector.cpp:134-189](), [lib/Interpreter/ASTTransformer.cpp:21-24]()

## Diagnostic and Debug Support

Transactions provide extensive introspection capabilities for debugging and logging.

### Print Methods

```cpp
void dump() const;                  // Print with AST context settings
void dumpPretty() const;            // Print with language options
void print(llvm::raw_ostream&, const PrintingPolicy&, 
           unsigned Indent, bool PrintInstantiation) const;
void printStructure(size_t nindent) const;        // Hierarchical structure
void printStructureBrief(size_t nindent) const;   // Concise summary
```

The `print()` method ([lib/Interpreter/Transaction.cpp:310-342]()) iterates through all declarations, printing nested transactions inline with markers, and displays deserialized declarations separately.

**Structure output example** ([lib/Interpreter/Transaction.cpp:344-373]()):
```
Transaction @0x12345678: 
   state: Committed decl groups, 
   currently unloading, 2 nested transactions
   wrapper: 0x87654321, parent: 0x0, next: 0x11111111
      Transaction @0xABCDEF00:
         state: Collecting decl groups, 0 nested transactions
         wrapper: 0x0, parent: 0x12345678, next: 0x0
```

### Declaration Search

The `containsNamedDecl()` method ([lib/Interpreter/Transaction.cpp:72-95]()) searches for a declaration by name, including inside `LinkageSpecDecl` nodes (e.g., `extern "C"` blocks). This is used by meta-commands to locate symbols within specific transactions.

### Unique Identification

Each transaction has a unique ID derived from its buffer file ID hash ([lib/Interpreter/Transaction.cpp:235-237]()):
```cpp
unsigned getUniqueID() const {
  return m_BufferFID.getHashValue();
}
```

This provides a stable identifier for tracking transactions across interpreter sessions, useful for clients checking whether new input has been processed.

Sources: [lib/Interpreter/Transaction.cpp:298-342](), [lib/Interpreter/Transaction.cpp:344-387](), [lib/Interpreter/Transaction.cpp:72-95](), [lib/Interpreter/Transaction.cpp:235-237]()

---

# Page: AST Transformation System

# AST Transformation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/RuntimeUniverse.h](include/cling/Interpreter/RuntimeUniverse.h)
- [include/cling/Interpreter/Transaction.h](include/cling/Interpreter/Transaction.h)
- [lib/Interpreter/ASTTransformer.cpp](lib/Interpreter/ASTTransformer.cpp)
- [lib/Interpreter/ASTTransformer.h](lib/Interpreter/ASTTransformer.h)
- [lib/Interpreter/AutoSynthesizer.cpp](lib/Interpreter/AutoSynthesizer.cpp)
- [lib/Interpreter/AutoSynthesizer.h](lib/Interpreter/AutoSynthesizer.h)
- [lib/Interpreter/CheckEmptyTransactionTransformer.cpp](lib/Interpreter/CheckEmptyTransactionTransformer.cpp)
- [lib/Interpreter/CheckEmptyTransactionTransformer.h](lib/Interpreter/CheckEmptyTransactionTransformer.h)
- [lib/Interpreter/DeclCollector.cpp](lib/Interpreter/DeclCollector.cpp)
- [lib/Interpreter/DeclCollector.h](lib/Interpreter/DeclCollector.h)
- [lib/Interpreter/DeclExtractor.cpp](lib/Interpreter/DeclExtractor.cpp)
- [lib/Interpreter/DeclExtractor.h](lib/Interpreter/DeclExtractor.h)
- [lib/Interpreter/NullDerefProtectionTransformer.cpp](lib/Interpreter/NullDerefProtectionTransformer.cpp)
- [lib/Interpreter/NullDerefProtectionTransformer.h](lib/Interpreter/NullDerefProtectionTransformer.h)
- [lib/Interpreter/Transaction.cpp](lib/Interpreter/Transaction.cpp)
- [lib/Interpreter/TransactionPool.h](lib/Interpreter/TransactionPool.h)
- [lib/Interpreter/ValueExtractionSynthesizer.cpp](lib/Interpreter/ValueExtractionSynthesizer.cpp)
- [lib/Interpreter/ValueExtractionSynthesizer.h](lib/Interpreter/ValueExtractionSynthesizer.h)
- [lib/Interpreter/ValuePrinterSynthesizer.cpp](lib/Interpreter/ValuePrinterSynthesizer.cpp)
- [lib/Interpreter/ValuePrinterSynthesizer.h](lib/Interpreter/ValuePrinterSynthesizer.h)
- [test/CodeUnloading/TransactionPool.C](test/CodeUnloading/TransactionPool.C)

</details>



The AST Transformation System is a core component in Cling that manipulates the Abstract Syntax Tree (AST) produced by Clang to enable dynamic code interpretation. It performs transformations on the AST nodes to support features like dynamic symbol lookup, runtime type binding, null pointer dereference protection, value printing, and declaration extraction.

For information about the overall Transaction system that this fits into, see [Transaction System](#3).

## Overview

```mermaid
flowchart TB
    AST["Raw AST from Clang"]
    Transform["AST Transformation System"]
    IncrParser["Incremental Parser"]
    
    IncrParser --> AST
    AST --> Transform
    Transform --> |"Modified AST"| IncrExec["Incremental Executor"]
    
    subgraph "AST Transformation Components"
        NullDeref["NullDerefProtectionTransformer"]
        DynLookup["EvaluateTSynthesizer (Dynamic Lookup)"]
        ValuePrint["ValuePrinterSynthesizer"]
        DeclExt["DeclExtractor"]
        AutoSyn["AutoSynthesizer"]
    end
    
    Transform --- NullDeref
    Transform --- DynLookup
    Transform --- ValuePrint
    Transform --- DeclExt
    Transform --- AutoSyn
```

Sources: [lib/Interpreter/NullDerefProtectionTransformer.cpp:257-316](), [lib/Interpreter/DynamicLookup.cpp:152-270](), [lib/Interpreter/ValuePrinterSynthesizer.cpp:30-65](), [lib/Interpreter/DeclExtractor.cpp:64-84](), [lib/Interpreter/AutoSynthesizer.cpp:94-124]()

The AST Transformation System in Cling is responsible for modifying the AST before code generation and execution take place. These transformations are essential for enabling features required in an interpreter environment that would normally be impossible in a regular compiled C++ program.

## Base Transformer Architecture

```mermaid
classDiagram
    class ASTTransformer {
        #Sema* m_Sema
        #CompilationOptions m_CompilationOptions
        +ASTTransformer(Sema* S)
        +virtual Result Transform(Decl* D) = 0
        +virtual ~ASTTransformer()
    }
    
    class WrapperTransformer {
        +WrapperTransformer(Sema* S)
        +virtual Result Transform(Decl* D) = 0
        +virtual ~WrapperTransformer()
    }
    
    class NullDerefProtectionTransformer {
        -Interpreter* m_Interp
        -DenseMap~DirectoryEntry*, bool~ m_ShouldVisitDir
        +NullDerefProtectionTransformer(Interpreter* I)
        +Result Transform(Decl* D)
    }
    
    class EvaluateTSynthesizer {
        -FunctionDecl* m_EvalDecl
        -CXXRecordDecl* m_LifetimeHandlerDecl
        -CXXMethodDecl* m_LHgetMemoryDecl
        -CXXRecordDecl* m_DynamicExprInfoDecl
        +EvaluateTSynthesizer(Sema* S)
        +Result Transform(Decl* D)
    }
    
    class DeclExtractor {
        -ASTContext* m_Context
        -unsigned long long m_UniqueNameCounter
        +DeclExtractor(Sema* S)
        +Result Transform(Decl* D)
    }
    
    class ValuePrinterSynthesizer {
        -ASTContext* m_Context
        -LookupResult* m_LookupResult
        +ValuePrinterSynthesizer(Sema* S)
        +Result Transform(Decl* D)
    }
    
    class AutoSynthesizer {
        -AutoFixer* m_AutoFixer
        +AutoSynthesizer(Sema* S)
        +Result Transform(Decl* D)
    }
    
    ASTTransformer <|-- WrapperTransformer
    ASTTransformer <|-- NullDerefProtectionTransformer
    ASTTransformer <|-- EvaluateTSynthesizer
    WrapperTransformer <|-- DeclExtractor
    WrapperTransformer <|-- ValuePrinterSynthesizer
    ASTTransformer <|-- AutoSynthesizer
```

Sources: [lib/Interpreter/NullDerefProtectionTransformer.h:28-46](), [lib/Interpreter/DynamicLookup.h:118-187](), [lib/Interpreter/ValuePrinterSynthesizer.h:32-71](), [lib/Interpreter/DeclExtractor.h:32-115](), [lib/Interpreter/AutoSynthesizer.h:25-41]()

The AST Transformation System is built around the `ASTTransformer` base class, which defines the common interface for all transformers. Each transformer implements the `Transform` method that takes a `Decl` (declaration) node and returns a modified version along with a success flag.

Some transformers specifically target wrapper functions (functions created by Cling to wrap user input), and these are derived from the `WrapperTransformer` class. Each transformer is responsible for a specific aspect of AST manipulation to support the interpreter's functionality.

## Specific Transformers

### NullDerefProtectionTransformer

This transformer analyzes the AST and injects runtime checks to prevent null pointer dereferences. It wraps pointer access expressions with a function call to `cling_runtime_internal_throwIfInvalidPointer`, which throws an exception if a null or invalid pointer is dereferenced.

```mermaid
flowchart LR
    subgraph "NullDerefProtection"
        direction TB
        original["p->member"]
        transformed["cling_runtime_internal_throwIfInvalidPointer(interp, p, p)->member"]
    end
    
    original --> |"transforms to"| transformed
```

Sources: [lib/Interpreter/NullDerefProtectionTransformer.cpp:65-185](), [include/cling/Interpreter/Exception.h:34-50]()

The transformer visits AST nodes that involve pointer dereferencing:
- Unary operators with the dereference operator (`*`)
- Member expressions using the arrow operator (`->`)
- Function calls with parameters marked with `nonnull` attribute

When enabled, this protection prevents segmentation faults by throwing a controlled exception with diagnostic information.

### EvaluateTSynthesizer (Dynamic Lookup)

```mermaid
flowchart TB
    subgraph "Dynamic Lookup Process"
        direction TB
        code["int x = unknown_symbol;"]
        dependent["int x = EvaluateT<int>(DynamicExprInfo, DeclContext);"]
        evaluation["Runtime Evaluation of 'unknown_symbol'"]
        
        code --> |"transform to"| dependent
        dependent --> |"runtime call"| evaluation
        evaluation --> |"result"| x["int x = evaluated_result;"]
    end
```

Sources: [lib/Interpreter/DynamicLookup.cpp:155-271](), [lib/Interpreter/DynamicLookup.cpp:669-888]()

The `EvaluateTSynthesizer` (also referred to as Dynamic Lookup) is a critical transformer that handles undefined symbols in the code. Instead of generating compilation errors, it:

1. Detects symbols that aren't in scope (through artificially dependent expressions)
2. Replaces them with calls to `EvaluateT<T>` with appropriate type arguments
3. Provides the necessary context to evaluate these symbols at runtime

This allows for code with forward references to be compiled and executed, which is essential in an interactive interpreter where declarations may come after their use.

Key features:
- Uses wrapper classes like `DynamicExprInfo` to store information about expressions
- Implements a `LifetimeHandler` to manage memory for dynamically created objects
- Preserves the intended semantics of the original code

### DeclExtractor

```mermaid
flowchart LR
    subgraph "Declaration Extraction"
        direction TB
        input["void __wrapper() { 
            class MyClass { ... }; 
            MyClass obj; 
        }"]
        
        extracted["// Global scope:
        class MyClass { ... };
        MyClass obj;
        
        void __wrapper() { }"]
    end
    
    input --> |"transforms to"| extracted
```

Sources: [lib/Interpreter/DeclExtractor.cpp:64-116](), [lib/Interpreter/DeclExtractor.cpp:110-228]()

The `DeclExtractor` is responsible for extracting declarations from the temporary wrapper functions that Cling creates for each input line. It:

1. Identifies declarations inside wrapper functions
2. Moves them to the global scope (translation unit context)
3. Updates references to maintain correct semantics
4. Handles name conflicts with existing declarations
5. Preserves the initialization order when moving declarations

This process makes declarations available for future inputs, allowing users to incrementally build up a program.

### ValuePrinterSynthesizer

```mermaid
flowchart LR
    subgraph "Value Printing"
        direction TB
        expr["expression;"]
        print["cling_PrintValue(expression);"]
    end
    
    expr --> |"transforms to"| print
```

Sources: [lib/Interpreter/ValuePrinterSynthesizer.cpp:42-121](), [lib/Interpreter/ValuePrinterSynthesizer.cpp:122-166]()

The `ValuePrinterSynthesizer` adds code to print the values of expressions in interactive mode. It:

1. Identifies expressions whose values should be printed
2. Wraps them with calls to `cling_PrintValue`
3. Passes necessary context for proper value printing

This transformer enables the interactive behavior where expressions automatically print their values, similar to how other interpreters work.

### AutoSynthesizer

```mermaid
flowchart LR
    subgraph "Auto Type Handling"
        direction TB
        code["auto_var;  // Only reference, no declaration"]
        fixed["auto auto_var;  // Add missing declaration
        auto_var;"]
    end
    
    code --> |"transforms to"| fixed
```

Sources: [lib/Interpreter/AutoSynthesizer.cpp:94-125](), [lib/Interpreter/AutoSynthesizer.cpp:19-91]()

The `AutoSynthesizer` handles automatic insertion of variable declarations with the `auto` keyword when they're missing. It:

1. Identifies variables annotated with `__Auto` that are used but not declared
2. Inserts appropriate declarations before their use
3. Supports compound statements and try-catch blocks

This transformer is particularly useful for making interactive usage more convenient by automatically declaring variables that were not explicitly declared.

## Transformation Process

```mermaid
sequenceDiagram
    participant IP as IncrementalParser
    participant T as Transaction
    participant AT as ASTTransformer
    participant IE as IncrementalExecutor
    
    IP->>T: beginTransaction()
    Note over IP,T: Parse user input into AST
    IP->>T: endTransaction()
    
    T->>AT: Transform each declaration
    Note over AT: Apply all registered transformers
    
    loop For each transformer
        AT->>AT: Apply specific transformations
    end
    
    T->>IE: Execute transformed AST
    T->>T: commitTransaction()
```

Sources: [lib/Interpreter/NullDerefProtectionTransformer.cpp:306-315](), [lib/Interpreter/DynamicLookup.cpp:246-279](), [lib/Interpreter/ValuePrinterSynthesizer.cpp:41-51](), [lib/Interpreter/DeclExtractor.cpp:75-83](), [lib/Interpreter/AutoSynthesizer.cpp:109-124]()

The AST transformation process in Cling follows these steps:

1. The Cling interpreter receives user input and passes it to the incremental parser
2. The parser generates an AST and wraps it in a transaction
3. Before the transaction is committed, it runs through the AST transformation system
4. Each registered transformer is applied to the AST in a specific order
5. The transformed AST is then compiled and executed
6. The transaction is committed, making the results permanent

The transformation order is important, as some transformers depend on the results of others. For example, the `DeclExtractor` should run before the `ValuePrinterSynthesizer` to ensure extracted declarations are available for value printing.

## Utils::AST Support Library

The AST Transformation System relies heavily on utility functions provided by the `cling::utils::AST` namespace, which offers tools for:

- Analyzing AST nodes (`Analyze` namespace)
- Synthesizing new AST nodes (`Synthesize` namespace)
- Transforming types and expressions (`Transform` namespace)
- Looking up names in various contexts (`Lookup` namespace)
- Working with type names and qualifiers (`TypeName` namespace)

```mermaid
classDiagram
    class Analyze {
        +bool IsWrapper(const FunctionDecl*)
        +void maybeMangleDeclName(GlobalDecl&, std::string&)
        +Expr* GetOrCreateLastExpr(FunctionDecl*, int*, bool, Sema*)
        +bool IsStdClass(const NamedDecl&)
        +bool IsStdOrCompilerDetails(const NamedDecl&)
        +bool isOnScopeChains(const NamedDecl*, Sema&)
    }
    
    class Synthesize {
        +const char* UniquePrefix
        +IntegerLiteral* IntegerLiteralExpr(ASTContext&, uintptr_t)
        +Expr* CStyleCastPtrExpr(Sema*, QualType, uintptr_t)
        +Expr* CStyleCastPtrExpr(Sema*, QualType, Expr*)
    }
    
    class Transform {
        +class Config
        +bool SingleStepPartiallyDesugarType(QualType&, const ASTContext&)
        +QualType GetPartiallyDesugaredType(const ASTContext&, QualType, const Config&, bool)
    }
    
    class Lookup {
        +NamespaceDecl* Namespace(Sema*, const char*, const DeclContext*)
        +NamedDecl* Named(Sema*, StringRef, const DeclContext*)
        +NamedDecl* Named(Sema*, const char*, const DeclContext*)
        +TagDecl* Tag(Sema*, StringRef, const DeclContext*)
    }
    
    class TypeName {
        +QualType GetFullyQualifiedType(QualType, const ASTContext&)
        +string GetFullyQualifiedName(QualType, const ASTContext&)
        +NestedNameSpecifier* CreateNestedNameSpecifier(const ASTContext&, const NamespaceDecl*)
    }
    
    class AST_Utils {
        +Analyze
        +Synthesize 
        +Transform
        +Lookup
        +TypeName
    }
    
    AST_Utils --> Analyze
    AST_Utils --> Synthesize
    AST_Utils --> Transform
    AST_Utils --> Lookup
    AST_Utils --> TypeName
```

Sources: [include/cling/Utils/AST.h:44-107](), [include/cling/Utils/AST.h:113-133](), [include/cling/Utils/AST.h:140-180](), [include/cling/Utils/AST.h:187-293](), [include/cling/Utils/AST.h:297-362]()

These utilities simplify common AST operations and are extensively used by all the transformers to:

1. Create new AST nodes with proper source locations
2. Cast between different types safely
3. Check if a declaration is in scope
4. Create qualified type names
5. Analyze existing AST structures

## Runtime Support

The AST transformers inject code that interfaces with Cling's runtime library, particularly the `cling::runtime` namespace which provides:

- Exception handling for invalid pointer dereferences 
- Dynamic expression evaluation
- Value printing functionality
- Memory management for dynamically created objects

```mermaid
flowchart TB
    subgraph "Runtime Support for AST Transformers"
        direction TB
        
        NullCheck["cling_runtime_internal_throwIfInvalidPointer"]
        EvalT["EvaluateT<T>"]
        PrintVal["cling_PrintValue"]
        LifeHand["LifetimeHandler"]
        
        NullCheck --> Exc["InvalidDerefException"]
        EvalT --> DynExpr["DynamicExprInfo"]
        PrintVal --> Valprnt["Value Printing System"]
        LifeHand --> Memory["Dynamic Memory Management"]
    end
```

Sources: [include/cling/Interpreter/RuntimeUniverse.h:31-194](), [include/cling/Interpreter/Exception.h:22-70](), [lib/Interpreter/Exception.cpp:22-67]()

The runtime components work in concert with the AST transformations to provide the runtime behavior that makes Cling work as an interpreter.

## Integration with Cling

The AST Transformation System is integrated into Cling's incremental compilation process:

```mermaid
flowchart TB
    Input["User Input"] --> MetaProcessor
    MetaProcessor --> Interp["Interpreter"]
    Interp --> IncrParser["IncrementalParser"]
    IncrParser --> Trans["Transaction"]
    
    subgraph "AST Transformation"
        Trans --> |"before codegen"| ASTTransform["AST Transformer Registry"]
        ASTTransform --> ASTTrans1["NullDerefProtectionTransformer"]
        ASTTransform --> ASTTrans2["EvaluateTSynthesizer"]
        ASTTransform --> ASTTrans3["DeclExtractor"]
        ASTTransform --> ASTTrans4["ValuePrinterSynthesizer"]
        ASTTransform --> ASTTrans5["AutoSynthesizer"]
    end
    
    ASTTransform --> IncrExec["IncrementalExecutor"]
    IncrExec --> Output["Execution Result"]
```

Sources: [lib/Interpreter/NullDerefProtectionTransformer.cpp:258-315](), [lib/Interpreter/DynamicLookup.cpp:153-271](), [lib/Interpreter/ValuePrinterSynthesizer.cpp:32-69](), [lib/Interpreter/DeclExtractor.cpp:66-107](), [lib/Interpreter/AutoSynthesizer.cpp:95-124](), [lib/UserInterface/UserInterface.cpp:113-122]()

When Cling processes a user input:

1. The `MetaProcessor` handles special commands or passes code to the interpreter
2. The `Interpreter` creates a transaction and passes it to the incremental parser
3. After parsing, but before code generation, the AST transformation system is invoked
4. Each registered transformer is applied to the AST
5. The transformed AST is passed to the incremental executor for compilation and execution
6. Results are returned to the user

## Summary

The AST Transformation System is a critical component of Cling that enables C++ to be used as an interpreted language. Through its various transformers, it:

1. Protects against common runtime errors like null pointer dereferences
2. Enables forward referencing and dynamic symbol resolution
3. Makes declarations available beyond their original scope
4. Provides automatic value printing for interactive use
5. Inserts missing declarations for convenience

These capabilities transform standard C++ code into a form that can be incrementally compiled and interactively executed, making Cling a powerful tool for C++ development, debugging, and exploration.

---

# Page: Dynamic Lookup System

# Dynamic Lookup System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Utils/AST.h](include/cling/Utils/AST.h)
- [lib/Interpreter/DynamicLookup.cpp](lib/Interpreter/DynamicLookup.cpp)
- [lib/Interpreter/DynamicLookup.h](lib/Interpreter/DynamicLookup.h)
- [lib/Utils/AST.cpp](lib/Utils/AST.cpp)

</details>



## Purpose and Scope

The Dynamic Lookup System enables Cling to handle unresolved symbols (undefined variables, types, functions) at compile-time by deferring their resolution to runtime. When Clang's semantic analyzer encounters unknown symbols that would normally cause compilation errors, this system marks them as "artificially dependent" and transforms them into runtime evaluation calls. This allows interactive C++ code to reference symbols that may not be defined until later in the session.

For information about how symbols are resolved through library loading and callbacks, see [Library Management](#5) and [Callback and Extension System](#5.1). For autoloading of forward-declared types, see [Forward Declaration and Autoloading](#3.3).

## Overview

The dynamic lookup process occurs in two phases:

1. **Compile-Time Marking**: When Clang encounters an unknown symbol, the `DynamicIDHandler` (part of `InterpreterCallbacks`) marks expressions containing that symbol as "artificially dependent"—similar to how template-dependent expressions are treated, but without actual template instantiation.

2. **AST Transformation**: The `EvaluateTSynthesizer` transformer walks the AST and replaces artificially dependent expressions with calls to `EvaluateT<T>`, a templated runtime evaluation function. The type parameter `T` is deduced from context (e.g., the left-hand side of an assignment, a function parameter type, or a variable declaration type).

```mermaid
graph TB
    subgraph "Compile-Time Phase"
        UnknownSym["Unknown Symbol<br/>e.g., x = unknownVar"]
        DynHandler["DynamicIDHandler<br/>(InterpreterCallbacks)"]
        MarkDependent["Mark as<br/>Artificially Dependent"]
        
        UnknownSym --> DynHandler
        DynHandler --> MarkDependent
    end
    
    subgraph "AST Transformation"
        EvalTSynth["EvaluateTSynthesizer"]
        DetectDependent["IsArtificiallyDependent()"]
        DeduceType["Deduce Expected Type<br/>from Context"]
        SubstUnknown["SubstituteUnknownSymbol()"]
        BuildCall["BuildEvalCallExpr()"]
        
        MarkDependent --> EvalTSynth
        EvalTSynth --> DetectDependent
        DetectDependent --> DeduceType
        DeduceType --> SubstUnknown
        SubstUnknown --> BuildCall
    end
    
    subgraph "Runtime Evaluation"
        EvaluateTFunc["EvaluateT<T>"]
        DynExprInfo["DynamicExprInfo"]
        InterpEval["Interpreter::Evaluate()"]
        Result["Typed Result"]
        
        BuildCall --> EvaluateTFunc
        EvaluateTFunc --> DynExprInfo
        EvaluateTFunc --> InterpEval
        InterpEval --> Result
    end
```

**Diagram: Dynamic Lookup Pipeline**

Sources: [lib/Interpreter/DynamicLookup.h:70-117](), [lib/Interpreter/DynamicLookup.cpp:1-980]()

## Key Components

### EvaluateTSynthesizer

The `EvaluateTSynthesizer` class is the core AST transformer that performs the dynamic lookup transformation.

| Component | Type | Purpose |
|-----------|------|---------|
| `m_EvalDecl` | `FunctionDecl*` | Template declaration for `cling::runtime::internal::EvaluateT<T>` |
| `m_DynamicExprInfoDecl` | `CXXRecordDecl*` | Declaration of `DynamicExprInfo` helper class |
| `m_LifetimeHandlerDecl` | `CXXRecordDecl*` | Declaration of `LifetimeHandler` for complex object initialization |
| `m_DeclContextDecl` | `CXXRecordDecl*` | Declaration of `clang::DeclContext` (passed to `EvaluateT`) |
| `m_gCling` | `VarDecl*` | Global `cling::runtime::gCling` pointer to interpreter instance |
| `m_SubstSymbolMap` | `MapTy` | Maps new AST nodes to original replaced nodes |
| `m_CurDeclContext` | `DeclContext*` | Current declaration context during traversal |

Sources: [lib/Interpreter/DynamicLookup.h:118-170](), [lib/Interpreter/DynamicLookup.cpp:154-163]()

### Runtime Support Classes

```mermaid
graph LR
    subgraph "cling::runtime::internal"
        EvaluateT["EvaluateT&lt;T&gt;<br/>Template Function"]
        DynExprInfo["DynamicExprInfo<br/>Expression Metadata"]
        LH["LifetimeHandler<br/>Object Lifetime Management"]
    end
    
    subgraph "Expression Components"
        Template["Expression Template<br/>(string with @ placeholders)"]
        Addresses["Variable Addresses<br/>(void* array)"]
        VP["ValuePrinterReq<br/>(bool)"]
    end
    
    subgraph "Interpreter"
        gCling["gCling<br/>(global Interpreter*)"]
        Evaluate["Interpreter::Evaluate()"]
    end
    
    DynExprInfo --> Template
    DynExprInfo --> Addresses
    DynExprInfo --> VP
    
    EvaluateT --> DynExprInfo
    EvaluateT --> gCling
    
    LH --> DynExprInfo
    LH --> gCling
    
    gCling --> Evaluate
```

**Diagram: Runtime Components**

Sources: [lib/Interpreter/DynamicLookup.cpp:953-979](), [include/cling/Interpreter/DynamicExprInfo.h]()

## Transformation Process

### Entry Point and Initialization

The transformation begins when `EvaluateTSynthesizer::Transform()` is called on a declaration:

1. Check if dynamic scoping is enabled via `getCompilationOpts().DynamicScoping`
2. Verify the declaration is a `FunctionDecl` with body and should be visited
3. Call `Initialize()` on first use to look up runtime declarations
4. Visit the function body and transform dependent nodes

Sources: [lib/Interpreter/DynamicLookup.cpp:245-269](), [lib/Interpreter/DynamicLookup.cpp:165-243]()

### Detecting Artificially Dependent Nodes

The `IsArtificiallyDependent()` method determines if an expression was marked dependent by the dynamic lookup system (rather than being genuinely template-dependent):

```
bool IsArtificiallyDependent(Expr* Node):
  if NOT (value-dependent OR type-dependent OR instantiation-dependent):
    return false
  
  DC = m_CurDeclContext
  while DC exists:
    if DC is dependent context:
      return false  // Genuinely dependent
    DC = DC->getParent()
  
  return true  // Artificially dependent
```

Sources: [lib/Interpreter/DynamicLookup.cpp:920-931]()

### Statement Visiting

The transformer implements various `Visit*` methods for different statement types:

```mermaid
graph TB
    VisitStmt["VisitStmt()<br/>Base visitor"]
    VisitCompoundStmt["VisitCompoundStmt()<br/>Handle statement blocks"]
    VisitIfStmt["VisitIfStmt()<br/>Handle conditionals"]
    VisitDeclStmt["VisitDeclStmt()<br/>Handle declarations"]
    VisitBinaryOp["VisitBinaryOperator()<br/>Handle assignments"]
    VisitCallExpr["VisitCallExpr()<br/>Handle function calls"]
    VisitDeclRefExpr["VisitDeclRefExpr()<br/>Handle variable refs"]
    
    VisitStmt --> VisitCompoundStmt
    VisitStmt --> VisitIfStmt
    VisitStmt --> VisitDeclStmt
    VisitStmt --> VisitBinaryOp
    VisitStmt --> VisitCallExpr
    VisitStmt --> VisitDeclRefExpr
```

**Diagram: Statement Visitor Methods**

Sources: [lib/Interpreter/DynamicLookup.cpp:273-670]()

### Type Deduction from Context

The system deduces the expected type of an unknown expression based on its usage context:

| Context | Type Deduction Strategy | Example |
|---------|------------------------|---------|
| Assignment RHS | Use LHS type | `int x = unknownVar;` → `EvaluateT<int>` |
| If condition | Assume `bool` | `if (unknownVar) {...}` → `EvaluateT<bool>` |
| Function parameter | Use parameter type | `func(unknownVar)` → Use declared param type |
| Declaration initializer | Use declared type | `MyClass obj(unknownVar);` → Use constructor param type |
| Auto declaration | **Error** - cannot deduce | `auto x = unknownVar;` → Compilation error |

Sources: [lib/Interpreter/DynamicLookup.cpp:298-339](), [lib/Interpreter/DynamicLookup.cpp:614-638](), [lib/Interpreter/DynamicLookup.cpp:407-419]()

### Substitution with EvaluateT Call

The `SubstituteUnknownSymbol()` method replaces a dependent expression with a call to `EvaluateT<T>`:

```mermaid
graph TD
    Input["Dependent Expression<br/>+ Expected Type T"]
    BuildInfo["BuildDynamicExprInfo()<br/>Create expression metadata"]
    BuildArg0["Arg0: DynamicExprInfo*"]
    BuildArg1["Arg1: DeclContext*<br/>(cast from m_CurDeclContext)"]
    BuildCall["BuildEvalCallExpr()<br/>Instantiate EvaluateT&lt;T&gt;"]
    MapSubst["Add to m_SubstSymbolMap"]
    Output["CallExpr to<br/>EvaluateT&lt;T&gt;(...)"]
    
    Input --> BuildInfo
    BuildInfo --> BuildArg0
    Input --> BuildArg1
    BuildArg0 --> BuildCall
    BuildArg1 --> BuildCall
    BuildCall --> MapSubst
    MapSubst --> Output
```

**Diagram: Substitution Process**

Sources: [lib/Interpreter/DynamicLookup.cpp:673-699]()

## Building Dynamic Expression Info

The `BuildDynamicExprInfo()` method creates a `DynamicExprInfo` object that captures the expression for runtime evaluation:

### Expression Template Generation

The system converts the AST expression into a string template with `@` placeholders marking local variable positions:

1. Use `StmtPrinterHelper` to print the expression
2. For each `DeclRefExpr` (local variable reference), output `@` instead of the variable name
3. Collect addresses of referenced variables in an array
4. Create format: `"expression_with_@_placeholders"`

Example transformation:
```
Original AST:    x = unknownFunc(localVar)
Template String: "(unknownFunc(@))"
Addresses Array: {&localVar}
```

Sources: [lib/Interpreter/DynamicLookup.cpp:701-723](), [lib/Interpreter/DynamicLookup.cpp:35-111]()

### DynamicExprInfo Construction

```mermaid
graph TB
    ExprTemplate["Expression Template<br/>(const char*)"]
    AddrArray["Address Array<br/>(void**)"]
    VPFlag["Value Printer Flag<br/>(bool)"]
    
    BuildArray["Build Array Literal<br/>InitListExpr"]
    BuildCompound["BuildCompoundLiteralExpr"]
    BuildString["ConstructConstCharPtrExpr"]
    BuildBool["ActOnCXXBoolLiteral"]
    
    CtorArgs["Constructor Arguments"]
    NewExpr["new DynamicExprInfo(...)"]
    
    ExprTemplate --> BuildString
    AddrArray --> BuildArray
    BuildArray --> BuildCompound
    VPFlag --> BuildBool
    
    BuildString --> CtorArgs
    BuildCompound --> CtorArgs
    BuildBool --> CtorArgs
    
    CtorArgs --> NewExpr
```

**Diagram: DynamicExprInfo Construction**

Sources: [lib/Interpreter/DynamicLookup.cpp:724-811]()

The resulting call looks like:
```cpp
EvaluateT<Type>(
  new DynamicExprInfo("expression_template", addresses_array, valuePrinterFlag),
  (clang::DeclContext*)currentDeclContext
)
```

## Runtime Evaluation

### Template Instantiation

`BuildEvalCallExpr()` instantiates the `EvaluateT` function template with the deduced type:

1. Set semantic context to `m_EvalDecl`'s declaration context
2. Create template argument with canonical type
3. Call `Sema::SubstDecl()` to substitute template parameters
4. Instantiate function definition with `Sema::InstantiateFunctionDefinition()`
5. Build `DeclRefExpr` to instantiated function
6. Build `CallExpr` with arguments

Sources: [lib/Interpreter/DynamicLookup.cpp:841-907]()

### Runtime Implementation

At runtime, the `EvaluateT<T>()` function (defined in `cling::runtime::internal`) receives the expression info and:

1. Reconstruct the expression string by replacing `@` placeholders with actual values from the address array
2. Call `Interpreter::Evaluate()` to compile and execute the reconstructed expression
3. Return the result cast to type `T`

This creates a recursive interpretation scenario where the running interpreter invokes itself to evaluate the deferred expression.

Sources: [lib/Interpreter/DynamicLookup.cpp:953-979]()

## LifetimeHandler for Complex Types

### Problem

When an unknown symbol initializes a stack-allocated object with a complex type, simply calling `EvaluateT` is insufficient because:

- The object may have a private copy constructor
- Stack allocation requires compile-time type knowledge
- The object's lifetime must be properly managed

### Solution

The `LifetimeHandler` class manages heap-allocated objects and provides reference semantics:

```mermaid
graph TB
    StackDecl["Stack Declaration:<br/>MyClass obj(unknownVar);"]
    
    CreateLH["Create LifetimeHandler<br/>unique variable"]
    LHCtor["LifetimeHandler constructor:<br/>- Evaluate 'new MyClass(...)'<br/>- Store pointer in m_Memory"]
    
    ChangeRef["Change declaration to reference:<br/>MyClass& obj"]
    GetMem["Call unique.getMemory()"]
    Deref["Dereference to MyClass&"]
    
    LHDtor["LifetimeHandler destructor:<br/>- Execute 'delete (MyClass*)ptr'"]
    
    StackDecl --> CreateLH
    CreateLH --> LHCtor
    LHCtor --> ChangeRef
    ChangeRef --> GetMem
    GetMem --> Deref
    
    Deref -.lifetime end.-> LHDtor
```

**Diagram: LifetimeHandler Transformation**

Sources: [lib/Interpreter/DynamicLookup.cpp:394-572](), [lib/Interpreter/DynamicLookup.cpp:956-979]()

### Transformation Steps

For a declaration like `MyClass obj(unknownFunc());`:

1. Create unique variable name (e.g., `__dynamic__cling_Un1Qu30`)
2. Instantiate `LifetimeHandler` with:
   - `DynamicExprInfo*` containing the expression
   - `DeclContext*` for evaluation context
   - Type name as `const char*` (e.g., `"MyClass"`)
   - Global `gCling` interpreter pointer
3. Change declaration from value to reference: `MyClass& obj`
4. Set initializer to dereferenced memory: `*(MyClass*)__dynamic__cling_Un1Qu30.getMemory()`

Sources: [lib/Interpreter/DynamicLookup.cpp:428-559]()

The `LifetimeHandler` constructor evaluates `new MyClass(...)` at runtime and stores the pointer. Its destructor executes the corresponding `delete` to clean up.

Sources: [lib/Interpreter/DynamicLookup.cpp:956-976]()

## Annotation-Based Control

Functions must be annotated with `__ResolveAtRuntime` to enable dynamic lookup transformation:

```cpp
void ShouldVisit(FunctionDecl* D) {
  if (AnnotateAttr* A = D->getAttr<AnnotateAttr>())
    if (A->getAnnotation() == "__ResolveAtRuntime")
      return true;
  return false;
}
```

This annotation is automatically added to wrapper functions generated by Cling for user input, ensuring that dynamic expressions in interactive code are properly transformed.

Sources: [lib/Interpreter/DynamicLookup.cpp:912-918]()

## Example Transformation

Input code with unknown symbol:
```cpp
int x = unknownVariable + 5;
```

After dynamic lookup transformation:
```cpp
int x = EvaluateT<int>(
  new DynamicExprInfo(
    "(unknownVariable + 5)",
    (void*[]){},
    false
  ),
  (clang::DeclContext*)0x... // current context
);
```

At runtime, `EvaluateT<int>` calls `Interpreter::Evaluate("(unknownVariable + 5)")`, which compiles and executes the expression in the saved declaration context, returning the result as an `int`.

Sources: [lib/Interpreter/DynamicLookup.cpp:673-699](), [lib/Interpreter/DynamicLookup.cpp:841-907]()

---

# Page: Forward Declaration and Autoloading

# Forward Declaration and Autoloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/AutoloadCallback.h](include/cling/Interpreter/AutoloadCallback.h)
- [include/cling/Interpreter/InterpreterCallbacks.h](include/cling/Interpreter/InterpreterCallbacks.h)
- [lib/Interpreter/AutoloadCallback.cpp](lib/Interpreter/AutoloadCallback.cpp)
- [lib/Interpreter/ForwardDeclPrinter.cpp](lib/Interpreter/ForwardDeclPrinter.cpp)
- [lib/Interpreter/ForwardDeclPrinter.h](lib/Interpreter/ForwardDeclPrinter.h)
- [lib/Interpreter/InterpreterCallbacks.cpp](lib/Interpreter/InterpreterCallbacks.cpp)
- [lib/Interpreter/MultiplexInterpreterCallbacks.h](lib/Interpreter/MultiplexInterpreterCallbacks.h)
- [test/Autoloading/AutoForwarding.C](test/Autoloading/AutoForwarding.C)
- [test/Autoloading/Def2.h](test/Autoloading/Def2.h)
- [test/Autoloading/Def2sub.h](test/Autoloading/Def2sub.h)
- [test/Autoloading/Incomplete.C](test/Autoloading/Incomplete.C)
- [test/Autoloading/nesting/h1.h](test/Autoloading/nesting/h1.h)
- [test/Autoloading/nesting/h2.h](test/Autoloading/nesting/h2.h)

</details>



The Forward Declaration and Autoloading system in Cling provides mechanisms for automatically generating forward declarations of C++ types and handling their autoloading when needed. This system enables the interpreter to work with types that haven't been fully defined yet, by generating appropriate placeholder declarations and automatically loading their full definitions when required.

For information about handling declarations in general, see [Transaction System](#3), and for broader context on how libraries are managed, see [Library Management](#5).

## Overview

In C++, forward declarations allow referencing a type before its complete definition is available. Cling extends this concept by:

1. Automatically creating forward declarations for undefined types when they are referenced
2. Attaching annotations that indicate which header files contain the actual definitions
3. Automatically updating these declarations when the required headers are included

This system solves a common problem in interactive C++ interpretation: allowing users to reference types before their complete definitions are available.

### Key Marker

The system is identified by a special marker injected into forward declaration output:

```cpp
extern int __Cling_AutoLoading_Map;
```

This marker is used to identify files containing autoloadable declarations.

Sources: [lib/Interpreter/ForwardDeclPrinter.cpp:59]()

## System Architecture

The forward declaration and autoloading system consists of two main components that work together:

1. **ForwardDeclPrinter** - Generates appropriate forward declarations with annotations
2. **AutoloadCallback** - Processes inclusions and updates forward declarations when needed

### Architecture Diagram

```mermaid
graph TD
    subgraph "Code Generation"
        U["User Input"] --> |references undefined type| I["Interpreter"]
        I --> |generates| FDP["ForwardDeclPrinter"]
        FDP --> |produces| FD["Forward Declarations"]
        FD --> |annotated with| A["$clingAutoload$ Annotations"]
    end
    
    subgraph "Header Processing"
        INC["#include directive"] --> |triggers| ALC["AutoloadCallback"]
        ALC --> |processes| M["Autoloading Map"]
        M --> |updates| DECL["Forward-declared types"]
    end
    
    FDP --> |populates| M
```

Sources: [lib/Interpreter/ForwardDeclPrinter.h:94-297](), [include/cling/Interpreter/AutoloadCallback.h:31-65]()

## Forward Declaration Generation

The `ForwardDeclPrinter` is responsible for creating appropriate forward declarations for various C++ entities (classes, templates, functions, etc.) that haven't been fully defined yet.

### Primary Responsibilities

1. Generate syntactically correct forward declarations for different entity types
2. Add annotations indicating the source header file for each declaration
3. Filter out declarations that cannot be properly forward declared
4. Maintain a record of visited declarations to avoid duplicates

### Forward Declaration Process

```mermaid
flowchart TD
    D["Declaration needed"] --> V{"Already\nvisited?"}
    V -->|Yes| S["Skip"]
    V -->|No| SS{"Should\nskip?"}
    SS -->|Yes| SK["Mark as skipped"]
    SS -->|No| T{"Declaration\ntype?"}
    
    T -->|"Class/Struct"| RC["Visit RecordDecl"]
    T -->|"Enum"| EC["Visit EnumDecl"] 
    T -->|"Function"| FC["Visit FunctionDecl"]
    T -->|"Template"| TC["Visit TemplateDecl"]
    T -->|"Typedef"| TD["Visit TypedefDecl"]
    
    RC --> A["Add autoload annotation"]
    EC --> A
    FC --> A
    TC --> A
    TD --> A
    
    A --> O["Output forward declaration"]
```

Sources: [lib/Interpreter/ForwardDeclPrinter.cpp:120-142](), [lib/Interpreter/ForwardDeclPrinter.cpp:160-287]()

### Annotation Mechanism

The system marks forward declarations with special annotations using `__attribute__((annotate(...)))` to indicate the header file containing the complete definition. This annotation follows the pattern `$clingAutoload$header_path`.

For example:
```cpp
__attribute__((annotate("$clingAutoload$vector"))) class vector;
```

Sources: [lib/Interpreter/ForwardDeclPrinter.cpp:268-286]()

## Autoloading System

The autoloading component monitors file inclusions and updates forward declarations when their corresponding header files are included.

### AutoloadCallback

The `AutoloadCallback` class implements interpreter callbacks that:

1. Track forward-declared entities and their associated header files
2. Process `#include` directives to identify when a relevant header is included
3. Update forward declarations when their headers are included (removing temporary elements like default arguments)

```mermaid
sequenceDiagram
    participant User
    participant Interpreter
    participant AutoloadCallback
    participant AutoLoadingVisitor
    
    User->>Interpreter: #include <header.h>
    Interpreter->>AutoloadCallback: InclusionDirective()
    AutoloadCallback->>AutoloadCallback: Find declarations for header.h
    AutoloadCallback->>AutoLoadingVisitor: Remove default arguments
    AutoLoadingVisitor->>Interpreter: Update forward declarations
    AutoloadCallback->>AutoloadCallback: Remove processed declarations from map
```

Sources: [lib/Interpreter/AutoloadCallback.cpp:331-355]()

### Forward Declaration Tracking

The system maintains a mapping between header files and the declarations that need to be updated when those files are included. This mapping is populated during transaction commits and consulted during header inclusion.

```cpp
// Map type for tracking declarations that need to be updated per file
typedef llvm::DenseMap<const clang::FileEntry*, std::vector<clang::Decl*>> FwdDeclsMap;
```

Sources: [include/cling/Interpreter/AutoloadCallback.h:33-34]()

## Template Handling

Template handling is particularly complex because forward declarations of templates may include default arguments that should be removed when the actual template definition is loaded.

### Default Argument Management

When a template is forward-declared, default arguments may be added. When the actual template definition is loaded, these default arguments need to be removed to prevent conflicts.

```mermaid
graph TD
    subgraph "Forward Declaration Phase"
        FT["Forward-declared Template"] --> |may contain| DA["Temporary Default Arguments"]
    end
    
    subgraph "Header Inclusion Phase"
        INC["#include directive"] --> |triggers| RM["Default Argument Removal"]
        RM --> |produces| CT["Clean Template Declaration"]
    end
```

The `AutoLoadingVisitor` class within `AutoloadCallback` is responsible for:

1. Tracking template parameters with default arguments
2. Removing default arguments when the header with the real definition is included
3. Handling different types of template parameters (type, non-type, template template)

Sources: [lib/Interpreter/AutoloadCallback.cpp:254-313]()

## Practical Example

Here's how the system works in practice:

1. User references an undefined type, e.g., `std::vector<int>`
2. Cling generates a forward declaration: `__attribute__((annotate("$clingAutoload$vector"))) class vector;`
3. When `#include <vector>` is processed, the system finds this forward declaration
4. The forward declaration is updated to match the actual definition from the header

### Forward Declaration Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ForwardDeclared: Type referenced but not defined
    ForwardDeclared --> AnnotatedDecl: Add autoload annotation
    AnnotatedDecl --> HeaderIncluded: #include directive processed
    HeaderIncluded --> DefaultsRemoved: Remove forward decl defaults
    DefaultsRemoved --> FullyDefined: Complete definition available
    FullyDefined --> [*]
```

Sources: [lib/Interpreter/AutoloadCallback.cpp:65-329]()

## Implementation Details

### AutoloadCallback

The callback integrates with the Cling interpreter's event system to:

1. Process transaction commits to collect autoloadable declarations
2. Handle inclusion directives to update forward declarations
3. Provide lookup capabilities for object resolution

Key method implementations:

- `TransactionCommitted`: Processes declarations after a transaction is committed
- `InclusionDirective`: Handles inclusion of header files
- `LookupObject`: Provides suggestions for undefined types

Sources: [lib/Interpreter/AutoloadCallback.cpp:331-396]()

### Forward Declaration Filtering

Not all declarations can be properly forward-declared. The `ForwardDeclPrinter` implements filtering logic to skip declarations that:

1. Are within incompatible declaration contexts
2. Are built-in types or operators
3. Have dependencies on other skipped declarations
4. Are static or private members

This filtering ensures that only declarations that can be safely forward-declared are processed.

Sources: [lib/Interpreter/ForwardDeclPrinter.h:175-221](), [lib/Interpreter/ForwardDeclPrinter.cpp:1347-1369]()

## Technical Challenges and Solutions

### Header File Resolution

Determining the correct header file for a declaration can be complex. The system uses source location information and preprocessor facilities to identify the most appropriate header file.

```cpp
// Determine if a header file can be directly reached by the include path
auto isDirectlyReacheable = [&PP](llvm::StringRef FileName) {
    // Check if the file is accessible via the preprocessor's lookup mechanism
    auto FE = PP.LookupFile(...);
    return FE.has_value();
};
```

Sources: [lib/Interpreter/ForwardDeclPrinter.cpp:210-227]()

### Template Specialization

Template specializations require special handling because they reference both the template declaration and specific template arguments. The system traverses template arguments to ensure all required types are properly forward-declared.

Sources: [lib/Interpreter/ForwardDeclPrinter.cpp:1090-1127](), [lib/Interpreter/ForwardDeclPrinter.cpp:1223-1268]()

## Performance Considerations

To optimize performance, the system:

1. Maintains caches of visited declarations to avoid duplicate processing
2. Only updates declarations that are relevant to the included header
3. Implements efficient lookups using dense maps for file-to-declaration mappings

Sources: [lib/Interpreter/AutoloadCallback.cpp:104-176]()

## Integration with Cling

The autoloading system integrates with other Cling components:

1. **Transaction System**: Receives notifications when transactions are committed
2. **AST Transformation**: Coordinates with AST transformations for declaration processing
3. **Interpreter Core**: Provides services for declaration lookup and type resolution

Sources: [include/cling/Interpreter/AutoloadCallback.h:31-65]()

This tight integration allows the system to function seamlessly within the larger Cling interpreter framework, providing automatic forward declaration and loading capabilities that enhance the interactive C++ experience.

---

# Page: Meta Command System

# Meta Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/MetaProcessor/MetaProcessor.h](include/cling/MetaProcessor/MetaProcessor.h)
- [lib/MetaProcessor/MetaParser.cpp](lib/MetaProcessor/MetaParser.cpp)
- [lib/MetaProcessor/MetaProcessor.cpp](lib/MetaProcessor/MetaProcessor.cpp)
- [lib/MetaProcessor/MetaSema.cpp](lib/MetaProcessor/MetaSema.cpp)
- [lib/UserInterface/UserInterface.cpp](lib/UserInterface/UserInterface.cpp)
- [tools/driver/cling.cpp](tools/driver/cling.cpp)

</details>



**Purpose**: The Meta Command System provides an interactive command-line interface for the Cling interpreter. It processes special meta-commands (prefixed with `.` by default) that control interpreter behavior such as loading files, managing libraries, setting options, and introspecting the C++ environment, as distinct from C++ code that is compiled and executed. This system also handles input validation, multi-line continuation, and output redirection.

For information about symbol lookup and AST introspection capabilities used by meta commands, see [Symbol Lookup and Reflection](#4.1). For library loading mechanisms, see [Library Management](#5).

## System Architecture

The Meta Command System consists of four primary components that collaborate to process user input in the REPL:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["UserInterface<br/>(runInteractively)"]
        TI["TextInput<br/>(readline-like)"]
    end
    
    subgraph "Meta Command Processing"
        MP["MetaProcessor<br/>(process method)"]
        IV["InputValidator<br/>(validate completion)"]
        MPar["MetaParser<br/>(isMetaCommand)"]
        MS["MetaSema<br/>(actOn* methods)"]
    end
    
    subgraph "Interpreter Integration"
        Interp["Interpreter<br/>(process C++ code)"]
        DLM["DynamicLibraryManager<br/>(loadLibrary)"]
    end
    
    UI --> TI
    TI --> MP
    MP --> IV
    MP --> MPar
    MPar --> MS
    MP --> Interp
    MS --> Interp
    MS --> DLM
    
    style MP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**MetaProcessor Component Relationships**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:286-293](), [lib/UserInterface/UserInterface.cpp:113-116](), [include/cling/MetaProcessor/MetaProcessor.h:33-46]()

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| `MetaProcessor` | [lib/MetaProcessor/MetaProcessor.cpp]() | Orchestrates input processing, delegates to parser or interpreter |
| `MetaParser` | [lib/MetaProcessor/MetaParser.cpp]() | Lexical analysis and syntax checking of meta commands |
| `MetaSema` | [lib/MetaProcessor/MetaSema.cpp]() | Semantic actions for each meta command (execution logic) |
| `InputValidator` | (included by MetaProcessor) | Validates input completeness for multi-line continuation |
| `UserInterface` | [lib/UserInterface/UserInterface.cpp]() | Interactive REPL loop, history, tab completion |

## Input Processing Flow

The following state machine shows how user input flows through the system:

```mermaid
stateDiagram-v2
    [*] --> ReadInput: "User enters text"
    
    ReadInput --> CheckEmpty: "Got input line"
    CheckEmpty --> ReadInput: "Empty line + in continuation"
    CheckEmpty --> MetaCommandCheck: "Non-empty line"
    
    state "Meta Command Detection" as MetaCommandCheck {
        [*] --> IsMetaSymbol: "Check first char(s)"
        IsMetaSymbol --> ParseCommand: "Starts with '.'"
        IsMetaSymbol --> CppCode: "No meta prefix"
        
        ParseCommand --> DispatchAction: "MetaParser.isCommand"
        DispatchAction --> ExecuteAction: "MetaSema.actOn*"
    }
    
    ExecuteAction --> CheckQuit: "Command executed"
    CppCode --> ValidateInput: "Not a meta command"
    
    state "Input Validation" as ValidateInput {
        [*] --> CheckBalance: "InputValidator.validate"
        CheckBalance --> Complete: "Balanced braces/parens"
        CheckBalance --> Incomplete: "Unbalanced"
    }
    
    Complete --> CompileCode: "kComplete"
    Incomplete --> UpdatePrompt: "kIncomplete"
    UpdatePrompt --> ReadInput: "Add continuation prompt"
    
    CompileCode --> ExecuteCpp: "Interpreter.process"
    ExecuteCpp --> CheckQuit
    
    CheckQuit --> [*]: "Quit requested"
    CheckQuit --> ReadInput: "Continue REPL"
```

**Input Processing State Transitions**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:295-345](), [lib/UserInterface/UserInterface.cpp:148-189](), [lib/MetaProcessor/MetaParser.cpp:95-131]()

## Meta Command Syntax

Meta commands use a configurable prefix (default `.`) followed by a command identifier and optional arguments. The `MetaLexer` tokenizes the input, and `MetaParser` validates syntax.

### Command Recognition Process

```mermaid
graph LR
    Input["Input Line"]
    CheckSymbol["Check Meta Symbol<br/>(default '.')"]
    Tokenize["MetaLexer<br/>(tokenize)"]
    Parse["MetaParser<br/>(parse tokens)"]
    Dispatch["Dispatch to<br/>MetaSema.actOn*"]
    
    Input --> CheckSymbol
    CheckSymbol -->|"Matches"| Tokenize
    CheckSymbol -->|"No match"| CppPath["Pass to Interpreter"]
    Tokenize --> Parse
    Parse --> Dispatch
    
    style CheckSymbol fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Parse fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Meta Symbol Detection and Parsing**

Sources: [lib/MetaProcessor/MetaParser.cpp:28-39](), [lib/MetaProcessor/MetaParser.cpp:104-111]()

The meta symbol is configurable via `InvocationOptions.MetaString` and defaults to `"."`. The `MetaParser` constructor caches tokens for this symbol.

## Available Meta Commands

The following table lists all meta commands implemented in `MetaSema`:

| Command | Syntax | Method | Description |
|---------|--------|--------|-------------|
| `.L` | `.L <file>` | `actOnLCommand` | Load file or library |
| `.x` | `.x <file>[(args)]` | `actOnxCommand` | Execute file as macro with optional arguments |
| `.U` | `.U <file>` | `actOnUCommand` | Unload previously loaded file |
| `.I` | `.I [path]` | `actOnICommand` | Show or add include path |
| `.O` | `.O [0-3]` | `actOnOCommand` | Set/show optimization level |
| `.undo` | `.undo [N]` | `actOnUndoCommand` | Unload last N transactions |
| `.q` | `.q` | `actOnqCommand` | Quit interpreter |
| `.@` | `.@` | `actOnAtCommand` | Cancel multi-line input |
| `.help` or `.?` | `.help` | `actOnhelpCommand` | Display help information |
| `.rawInput` | `.rawInput [0\|1]` | `actOnrawInputCommand` | Toggle raw input mode |
| `.debug` | `.debug [level]` | `actOndebugCommand` | Set debug symbol generation level |
| `.printDebug` | `.printDebug [0\|1]` | `actOnprintDebugCommand` | Toggle debug printing |
| `.dynamicExtensions` | `.dynamicExtensions [0\|1]` | `actOndynamicExtensionsCommand` | Toggle dynamic lookup |
| `.class` | `.class [name]` | `actOnClassCommand` | Show class information |
| `.g` | `.g [var]` | `actOngCommand` | Show global variable information |
| `.files` | `.files` | `actOnfilesCommand` | List included files |
| `.!` | `.! <command>` | `actOnShellCommand` | Execute shell command |
| `.>` | `.> <file>` | `actOnRedirectCommand` | Redirect stdout/stderr |

Sources: [lib/MetaProcessor/MetaSema.cpp:60-503](), [lib/MetaProcessor/MetaParser.cpp:113-131](), [lib/MetaProcessor/MetaSema.cpp:318-402]()

### Command Implementation Pattern

Each meta command follows a consistent pattern:

1. **Parsing** (`MetaParser::is*Command`): Tokenizes and validates command syntax
2. **Semantic Action** (`MetaSema::actOn*Command`): Executes the command logic
3. **Result** (`MetaSema::ActionResult`): Returns `AR_Success` or `AR_Failure`

Example from `.L` command:

```mermaid
sequenceDiagram
    participant MP as MetaParser
    participant MS as MetaSema
    participant I as Interpreter
    participant DLM as DynamicLibraryManager
    
    MP->>MP: isLCommand()
    MP->>MP: consumeAnyStringToken()
    MP->>MS: actOnLCommand(file)
    MS->>MS: actOnUCommand(file)
    Note over MS: Unload if already loaded
    MS->>I: lookupFileOrLibrary(file)
    MS->>I: loadFile(pathname)
    I->>DLM: loadLibrary() or parse file
    MS->>MS: registerUnloadPoint()
    MS-->>MP: AR_Success/AR_Failure
```

**Load Command Execution Sequence**

Sources: [lib/MetaProcessor/MetaParser.cpp:136-153](), [lib/MetaProcessor/MetaSema.cpp:60-85](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

## Input Validation and Multi-Line Continuation

The `InputValidator` determines whether user input is complete or requires continuation by checking for:

- Balanced braces `{}`
- Balanced parentheses `()`
- Balanced brackets `[]`
- Block comments `/* */`
- Backslash-newline continuation `\`

```mermaid
stateDiagram-v2
    [*] --> Validate
    
    state "InputValidator::validate()" as Validate {
        [*] --> CountBraces
        CountBraces --> CountParens
        CountParens --> CheckComments
        CheckComments --> CheckBackslash
        
        CheckBackslash --> kComplete: "All balanced"
        CheckBackslash --> kIncomplete: "Unbalanced"
    }
    
    kComplete --> Reset: "InputValidator::reset()"
    kIncomplete --> UpdateIndent: "getExpectedIndent()"
    
    Reset --> [*]
    UpdateIndent --> [*]: "Return indent count"
```

**Input Validation State Machine**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:302-333](), [lib/MetaProcessor/MetaProcessor.h:39-42]()

When `validate()` returns `InputValidator::kIncomplete`, the `MetaProcessor` returns a positive indent value, which the `UserInterface` uses to display a continuation prompt:

```
[cling]$ if (true) {
[cling]$ ?   int x = 5;
[cling]$ ? }
```

Sources: [lib/UserInterface/UserInterface.cpp:161-174]()

## File Execution: `.x` and `.L` Commands

### `.L` Command: Load File or Library

The `.L` command loads either a C++ source file or a shared library. The system attempts to determine the file type and handle it appropriately.

```mermaid
graph TB
    Start["'.L filename'"]
    Unload["actOnUCommand<br/>(unload if exists)"]
    SavePoint["Save unload point<br/>(getLastTransaction)"]
    Lookup["lookupFileOrLibrary<br/>(resolve path)"]
    Load["Interpreter.loadFile<br/>(allowSharedLib=true)"]
    Register["registerUnloadPoint<br/>(for .U command)"]
    
    Start --> Unload
    Unload --> SavePoint
    SavePoint --> Lookup
    Lookup --> Load
    Load --> Register
    
    Load --> IsSo{{"File type?"}}
    IsSo -->|"Shared library"| LoadLib["DynamicLibraryManager<br/>.loadLibrary()"]
    IsSo -->|"Source file"| ParseFile["Parse and compile"]
    
    style Load fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Loading Decision Flow**

Sources: [lib/MetaProcessor/MetaSema.cpp:60-85](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

### `.x` Command: Execute Macro

The `.x` command loads a file and attempts to execute a function matching the filename stem. It supports optional arguments:

```
.x myMacro.C(arg1, arg2)
```

Execution flow:

1. Call `.L` to load the file (creates `Transaction* T`)
2. Generate function name from filename stem using `makeValidCXXIdentifier`
3. Try to call function via `Transaction::containsNamedDecl`
4. If found, execute via `Interpreter::echo` with wrapper call
5. Respect the transaction's optimization level

```mermaid
sequenceDiagram
    participant MP as MetaParser
    participant MS as MetaSema
    participant I as Interpreter
    participant T as Transaction
    
    MP->>MS: actOnxCommand(file, args)
    MS->>MS: actOnLCommand(file, &T)
    Note over MS: File loaded into Transaction T
    MS->>MS: makeValidCXXIdentifier(stem)
    Note over MS: e.g., "my-macro.C" -> "my_macro"
    MS->>T: containsNamedDecl(funcName)
    T-->>MS: found/not found
    alt Function found
        MS->>MS: Get T's OptLevel
        MS->>I: echo("funcName(args)")
        I-->>MS: result
    else Function not found
        MS->>MS: Issue warning
        Note over MS: Falls back to .L behavior
    end
```

**Macro Execution Sequence**

Sources: [lib/MetaProcessor/MetaSema.cpp:119-175](), [lib/MetaProcessor/MetaParser.cpp:269-326]()

The function name is derived from the file stem with these rules:
- If starts with digit, prepend `_`
- Replace non-alphanumeric characters (except `_`) with `_`

## Output Redirection

The `.>` command redirects stdout and/or stderr to files. The syntax supports:

- `.> file` or `.1> file` - redirect stdout
- `.2> file` - redirect stderr
- `.&> file` or `.2>&1` - redirect both streams
- `.>> file` - append mode
- `.>` (no file) - undo last redirection

```mermaid
graph TB
    Input["'.> file'<br/>or variants"]
    Parse["MetaParser<br/>isRedirectCommand"]
    
    Parse --> ParseFD{{"Parse FD"}}
    ParseFD -->|"'2>'"| StdErr["scope = kSTDERR"]
    ParseFD -->|"'1>' or '>'"| StdOut["scope = kSTDOUT"]
    ParseFD -->|"'&>'"| Both["scope = kSTDBOTH"]
    
    StdErr --> CheckAppend
    StdOut --> CheckAppend
    Both --> CheckAppend
    
    CheckAppend{{"'>>' ?"}}
    CheckAppend -->|"Yes"| SetAppend["append = true"]
    CheckAppend -->|"No"| SetTrunc["append = false"]
    
    SetAppend --> SpecialCheck
    SetTrunc --> SpecialCheck
    
    SpecialCheck{{"'&1' or '&2'?"}}
    SpecialCheck -->|"Yes"| SetStdStrm["Add kSTDSTRM flag"]
    SpecialCheck -->|"No"| ParseFile["Parse filename"]
    
    SetStdStrm --> ActOn
    ParseFile --> ActOn["actOnRedirectCommand"]
    
    ActOn --> SetStream["setStdStream"]
    SetStream --> Create["RedirectOutput<br/>.redirect()"]
    
    Create --> Dup["dup() backup FD"]
    Create --> Open["open() new file"]
    Create --> Dup2["dup2() redirect"]
    
    style Parse fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Create fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Output Redirection Processing**

Sources: [lib/MetaProcessor/MetaParser.cpp:179-263](), [lib/MetaProcessor/MetaProcessor.cpp:47-272]()

The `RedirectOutput` class maintains a stack of redirections and uses file descriptor operations:
- `dup()` to backup original stdout/stderr
- `open()` to create/open target file
- `dup2()` to redirect the stream
- `close()` to restore on unredirection

Example redirection stack for `.> out.txt` then `.2> err.txt`:

| Stack Entry | FD | Scope | File |
|-------------|-----|-------|------|
| 1 | 5 (backup of 1) | kSTDOUT | out.txt |
| 2 | 6 (backup of 2) | kSTDERR | err.txt |

Sources: [lib/MetaProcessor/MetaProcessor.cpp:102-272]()

## Unloading and Transaction Management

The `.U` and `.undo` commands support incremental unloading of previously loaded code:

### `.U` Command: Unload File

Unloads a specific file by reverting all transactions up to the unload point registered during `.L`:

```mermaid
graph TB
    Start["'.U filename'"]
    Lookup["lookupFileOrLibrary<br/>(resolve path)"]
    FindFE["FileManager.getFileRef"]
    LookupTx["m_FEToTransaction[FE]"]
    Check{{"Transaction<br/>still exists?"}}
    
    Start --> Lookup
    Lookup --> FindFE
    FindFE --> LookupTx
    LookupTx --> Check
    
    Check -->|"Yes"| RevertLoop["while (lastTx != unloadPoint)"]
    Check -->|"No"| Error["Print error"]
    
    RevertLoop --> Unload1["Interpreter.unload(1)"]
    Unload1 --> RemoveMap["Remove from maps"]
    RemoveMap --> NextTx{{"More to revert?"}}
    NextTx -->|"Yes"| RevertLoop
    NextTx -->|"No"| UnloadLib["DLM.unloadLibrary()"]
    
    style LookupTx fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Unloading Process**

The system maintains two maps:
- `m_FEToTransaction`: `FileEntry` → `Transaction*` (unload point)
- `m_TransactionToFE`: `Transaction*` → `FileEntry`

Sources: [lib/MetaProcessor/MetaSema.cpp:190-236](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

### `.undo` Command: Unload Transactions

Unloads the last N transactions directly without file-based tracking:

```cpp
// From MetaSema::actOnUndoCommand
m_Interpreter.unload(N);
```

This delegates to `Interpreter::unload(unsigned)` which reverts AST changes and unloads JIT code.

Sources: [lib/MetaProcessor/MetaSema.cpp:185-188](), [lib/MetaProcessor/MetaParser.cpp:527-539]()

## Integration with Interpreter

The `MetaSema` class has direct access to the `Interpreter` instance and uses it for various operations:

```mermaid
graph LR
    subgraph "MetaSema Actions"
        L[".L command"]
        X[".x command"]
        I[".I command"]
        O[".O command"]
        Debug[".debug command"]
        Class[".class command"]
    end
    
    subgraph "Interpreter Operations"
        LoadFile["loadFile()"]
        Echo["echo()"]
        AddInclude["AddIncludePath()"]
        SetOpt["setDefaultOptLevel()"]
        GetCI["getCI()"]
        Dump["dump()"]
    end
    
    L --> LoadFile
    X --> Echo
    I --> AddInclude
    O --> SetOpt
    Debug --> GetCI
    Class --> Dump
    
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
    style X fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Meta Commands and Interpreter Methods**

Key integration points:

| Meta Command | Interpreter Method(s) | Purpose |
|--------------|----------------------|---------|
| `.L` | `loadFile()`, `lookupFileOrLibrary()` | Load source or library |
| `.x` | `echo()`, `loadFile()` | Execute macro function |
| `.U` | `unload()`, `getDynamicLibraryManager()` | Unload transactions/libraries |
| `.undo` | `unload(N)` | Revert N transactions |
| `.I` | `AddIncludePath()`, `DumpIncludePath()` | Manage include paths |
| `.O` | `setDefaultOptLevel()`, `getDefaultOptLevel()` | Control optimization |
| `.rawInput` | `enableRawInput()`, `isRawInputEnabled()` | Toggle raw mode |
| `.debug` | `getCI()->getCodeGenOpts()` | Set debug info level |
| `.dynamicExtensions` | `enableDynamicLookup()` | Toggle dynamic lookup |
| `.class` | Display functions via LookupHelper | Introspect classes |

Sources: [lib/MetaProcessor/MetaSema.cpp:60-462]()

## MetaProcessor Process Method

The central method `MetaProcessor::process()` orchestrates all input processing:

```mermaid
graph TB
    Start["process(input_line)"]
    CheckEmpty{{"Empty or<br/>blank line?"}}
    
    Start --> CheckEmpty
    CheckEmpty -->|"Yes"| ReturnIndent["Return expectedIndent"]
    CheckEmpty -->|"No"| CreateParser["MetaParser parser(input_line)"]
    
    CreateParser --> InBlock{{"In block<br/>comment?"}}
    InBlock -->|"Yes"| SkipMeta["Skip meta check"]
    InBlock -->|"No"| CheckMeta["parser.isMetaCommand()"]
    
    CheckMeta --> IsMeta{{"Is meta<br/>command?"}}
    IsMeta -->|"Yes"| ExecuteMeta["Execute via MetaSema"]
    IsMeta -->|"No"| ValidateInput["InputValidator.validate()"]
    
    ExecuteMeta --> CheckQuit{{"Quit<br/>requested?"}}
    CheckQuit -->|"Yes"| ReturnQuit["Return -1"]
    CheckQuit -->|"No"| ReturnIndent
    
    ValidateInput --> IsComplete{{"Complete?"}}
    IsComplete -->|"No"| SetIncomplete["compRes = kMoreInputExpected"]
    IsComplete -->|"Yes"| ProcessCpp["Interpreter.process()"]
    
    SetIncomplete --> ReturnIndent
    ProcessCpp --> ReturnZero["Return 0"]
    
    SkipMeta --> ValidateInput
    
    style CreateParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CheckMeta fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**MetaProcessor::process() Control Flow**

Return values:
- `-1`: Quit requested
- `0`: Complete input processed successfully
- `N > 0`: Continuation needed with N spaces of indent

Sources: [lib/MetaProcessor/MetaProcessor.cpp:295-345]()

## Summary

The Meta Command System provides a powerful interactive layer above the C++ interpreter core. It separates interpreter control operations (meta commands) from C++ code compilation, enabling a rich REPL experience with features like:

- File and library loading/unloading
- Optimization level control
- Debug symbol generation
- Output redirection
- Introspection of loaded declarations
- Shell command execution

The architecture cleanly separates concerns:
- **MetaProcessor**: Orchestration and state management
- **MetaParser**: Syntax analysis
- **MetaSema**: Semantic execution
- **InputValidator**: Completion checking
- **UserInterface**: Interactive loop and terminal management

This design enables extensibility (adding new commands requires implementing `is*Command` and `actOn*Command`) while maintaining a consistent user experience across all meta commands.

---

# Page: Symbol Lookup and Reflection

# Symbol Lookup and Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/LookupHelper.h](include/cling/Interpreter/LookupHelper.h)
- [include/cling/Utils/ParserStateRAII.h](include/cling/Utils/ParserStateRAII.h)
- [lib/Interpreter/LookupHelper.cpp](lib/Interpreter/LookupHelper.cpp)
- [lib/Utils/ParserStateRAII.cpp](lib/Utils/ParserStateRAII.cpp)

</details>



## Purpose and Scope

The **LookupHelper** system provides programmatic AST (Abstract Syntax Tree) query capabilities that allow Cling and its components to perform reflection operations on C++ code. This system enables looking up types, functions, classes, data members, and other declarations by name, using the same Clang Parser, Sema, and Preprocessor infrastructure that processes user code.

This page covers the reflection and lookup mechanisms. For information about how symbols are resolved dynamically at runtime, see [Dynamic Lookup System](#3.2). For information about how external libraries are searched for symbols, see [Library Management](#5).

## LookupHelper Class Architecture

The `LookupHelper` class ([include/cling/Interpreter/LookupHelper.h:40-256]()) serves as the primary interface for reflection operations. It is owned by the `Interpreter` and provides methods to query the AST for various declaration types.

### Core Components

```mermaid
graph TB
    subgraph "Main Interface"
        LH["LookupHelper"]
    end
    
    subgraph "Owned Resources"
        Parser["clang::Parser*<br/>m_Parser"]
        Interp["Interpreter*<br/>m_Interpreter"]
        Cache["m_ParseBufferCache<br/>hash_code → FileID"]
        StringCache["m_StringTy<br/>Cached string types"]
    end
    
    subgraph "RAII Helpers"
        StartParsing["StartParsingRAII<br/>Prepares parsing environment"]
        ParserState["ParserStateRAII<br/>Saves/restores parser state"]
    end
    
    subgraph "Lookup Methods"
        FindType["findType()<br/>QualType lookup"]
        FindScope["findScope()<br/>Class/namespace lookup"]
        FindClassTemplate["findClassTemplate()<br/>Template lookup"]
        FindDataMember["findDataMember()<br/>Field lookup"]
        FindFunction["findFunctionProto()<br/>Function lookup"]
    end
    
    LH --> Parser
    LH --> Interp
    LH --> Cache
    LH --> StringCache
    
    FindType -.uses.-> StartParsing
    FindScope -.uses.-> StartParsing
    FindClassTemplate -.uses.-> StartParsing
    
    StartParsing --> ParserState
    StartParsing --> Cache
    
    LH --> FindType
    LH --> FindScope
    LH --> FindClassTemplate
    LH --> FindDataMember
    LH --> FindFunction
```

**Sources:** [include/cling/Interpreter/LookupHelper.h:44-76](), [lib/Interpreter/LookupHelper.cpp:161-165]()

### Diagnostic Settings

All lookup methods accept a `DiagSetting` parameter ([include/cling/Interpreter/LookupHelper.h:54-57]()):

| Setting | Purpose |
|---------|---------|
| `NoDiagnostics` | Suppress all diagnostic messages during lookup |
| `WithDiagnostics` | Allow diagnostics to be reported |

This allows lookups to be performed silently when checking for symbol existence, or with full error reporting when the user needs feedback.

**Sources:** [include/cling/Interpreter/LookupHelper.h:54-57](), [lib/Interpreter/LookupHelper.cpp:83-84]()

## Lookup Infrastructure

### Parse Buffer Management

LookupHelper creates temporary source buffers to parse type and declaration names. To avoid repeated allocation and parsing, it maintains a cache of these buffers ([lib/Interpreter/LookupHelper.cpp:64-69]()):

```mermaid
graph LR
    Input["String to lookup<br/>(e.g., 'std::vector')"]
    Hash["Compute hash_code<br/>llvm::hash_value()"]
    CacheLookup{"In<br/>m_ParseBufferCache?"}
    ReuseBuffer["Reuse existing FileID<br/>Increment m_CacheHits"]
    CreateBuffer["Create MemoryBuffer<br/>Allocate new FileID"]
    StoreCache["Store FileID in cache"]
    
    Input --> Hash
    Hash --> CacheLookup
    CacheLookup -->|Yes| ReuseBuffer
    CacheLookup -->|No| CreateBuffer
    CreateBuffer --> StoreCache
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:99-148]()

The cache stores mappings from `llvm::hash_code` (computed from the lookup string) to raw source locations that encode `FileID`s. When the same string is looked up again, the existing buffer is reused ([lib/Interpreter/LookupHelper.cpp:105-137]()):

```cpp
auto cacheItr = m_LH.m_ParseBufferCache.find(hashedCode);
if (cacheItr != m_LH.m_ParseBufferCache.end()) {
  SourceLocation FileStartLoc = 
    SourceLocation::getFromRawEncoding(cacheItr->second);
  FID = SM.getFileID(FileStartLoc);
  // Validate buffer contents match
  if (CacheIsValid) {
    NewLoc = SM.getIncludeLoc(FID);
    ++m_LH.m_CacheHits;
  }
}
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:100-148]()

### StartParsingRAII

The `StartParsingRAII` class ([lib/Interpreter/LookupHelper.cpp:41-71]()) prepares the parsing environment for lookups:

**Responsibilities:**
1. Marks the LookupHelper as recursively running to prevent nested calls
2. Cleans up and restores preprocessor/lexer state via `CleanupAndRestoreCacheRAII`
3. Saves and restores the current parser token via `ParserCurTokRestoreRAII`
4. Resets parser state (paren counts, etc.) via `ParserStateRAII`
5. Sets up SFINAE trap to catch template instantiation errors
6. Suppresses diagnostics based on `DiagSetting`
7. Creates or reuses a source buffer for the lookup string
8. Enters the source file and lexes the first token

**Sources:** [lib/Interpreter/LookupHelper.cpp:41-157]()

### ParserStateRAII

The `ParserStateRAII` class ([include/cling/Utils/ParserStateRAII.h:29-52]()) is a critical RAII helper that saves and restores parser state during lookups:

```mermaid
graph TB
    subgraph "Constructor - Save State"
        SaveTok["Save current token<br/>OldTok = p.Tok"]
        SaveCounts["Save paren/bracket/brace counts"]
        SaveDiag["Save diagnostic flags"]
        SaveTemplate["Save template parameter depth"]
        SaveSFINAE["Save SFINAE context"]
        SaveTemplateIds["Swap out TemplateIds"]
        ResetCounts["Reset counts to 0"]
    end
    
    subgraph "Destructor - Restore State"
        SkipToEOF{"SkipToEOF?"}
        SkipTokens["SkipUntil(annot_repl_input_end)"]
        RestoreTok["Restore OldTok"]
        RestoreCounts["Restore paren/bracket/brace counts"]
        RestoreDiag["Restore diagnostic flags"]
        RestoreTemplate["Restore template depth"]
        RestoreSFINAE["Restore SFINAE context"]
        RestoreTemplateIds["Swap back TemplateIds"]
        ResetDiagnostics["Reset diagnostics if no errors"]
    end
    
    SaveTok --> SaveCounts
    SaveCounts --> SaveDiag
    SaveDiag --> SaveTemplate
    SaveTemplate --> SaveSFINAE
    SaveSFINAE --> SaveTemplateIds
    SaveTemplateIds --> ResetCounts
    
    SkipToEOF -->|Yes| SkipTokens
    SkipToEOF -->|No| RestoreTok
    SkipTokens --> RestoreCounts
    RestoreTok --> RestoreCounts
    RestoreCounts --> RestoreDiag
    RestoreDiag --> RestoreTemplate
    RestoreTemplate --> RestoreSFINAE
    RestoreSFINAE --> RestoreTemplateIds
    RestoreTemplateIds --> ResetDiagnostics
```

**Sources:** [include/cling/Utils/ParserStateRAII.h:29-52](), [lib/Utils/ParserStateRAII.cpp:17-80]()

State preserved includes:
- Current token (`clang::Token OldTok`)
- Previous token location
- Parenthesis, bracket, and brace counts
- Template parameter depth
- Diagnostic error states and suppression flags
- Spell checking language options
- SFINAE context state
- Template ID annotations

**Sources:** [include/cling/Utils/ParserStateRAII.h:33-45](), [lib/Utils/ParserStateRAII.cpp:17-42]()

## Type Lookup

The `findType()` method ([include/cling/Interpreter/LookupHelper.h:88-89]()) looks up a type by name and returns a `clang::QualType`:

### Type Lookup Flow

```mermaid
flowchart TD
    Start["findType(typeName, diagOnOff)"]
    Empty{"typeName<br/>empty?"}
    Lock["Acquire InterpreterAccessRAII"]
    Transaction["Push transaction<br/>PushTransactionRAII"]
    QuickPath["quickFindType()"]
    QuickSuccess{"Quick lookup<br/>succeeded?"}
    ReturnQuick["Return QualType"]
    
    SetupParsing["StartParsingRAII<br/>Create parse buffer"]
    ParseType["Parser::ParseTypeName()"]
    CheckEOF{"Consumed all<br/>input?"}
    GetType["Sema::GetTypeFromParser()"]
    ReturnType["Return QualType"]
    ReturnNull["Return null QualType"]
    
    Start --> Empty
    Empty -->|Yes| ReturnNull
    Empty -->|No| Lock
    Lock --> Transaction
    Transaction --> QuickPath
    QuickPath --> QuickSuccess
    QuickSuccess -->|Yes| ReturnQuick
    QuickSuccess -->|No| SetupParsing
    SetupParsing --> ParseType
    ParseType --> CheckEOF
    CheckEOF -->|Yes| GetType
    CheckEOF -->|No| ReturnNull
    GetType --> ReturnType
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:469-526]()

### Quick Type Lookup Optimization

The `quickFindType()` function ([lib/Interpreter/LookupHelper.cpp:380-467]()) provides a fast path for common type lookups without full parsing:

**Handled cases:**
1. **Built-in types**: `int`, `float`, `double`, `bool`, `char`, etc. ([lib/Interpreter/LookupHelper.cpp:313-367]())
2. **Simple qualified names**: Types without template arguments
3. **Const qualifiers**: Inner and outer `const` qualifiers
4. **Pointer/reference types**: Arbitrary combinations of `*`, `&`, `&&`

The function parses these syntactically using string operations, avoiding the overhead of Clang's full parser ([lib/Interpreter/LookupHelper.cpp:387-466]()):

```cpp
// Strip 'const' prefix
if (quickTypeName.starts_with("const ")) {
  quickTypeName = StringRef(quickTypeName.data()+6, ...);
  innerConst = true;
}
// Collect pointer/reference suffixes
for(auto c = quickTypeName.end()-1; c != quickTypeName.begin(); --c) {
  if (*c == '*')  ptrref.push_back(kPointerType);
  else if (*c == '&') {
    if (*(c-1)== '&') {
      --c;
      ptrref.push_back(kRRefType);
    } else
      ptrref.push_back(kLRefType);
  }
  else break;
}
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:380-467]()

## Scope Lookup

The `findScope()` method ([include/cling/Interpreter/LookupHelper.h:103-106]()) looks up classes, structs, unions, namespaces, and enums by name:

### Scope Lookup Algorithm

```mermaid
flowchart TD
    Start["findScope(className, diagOnOff,<br/>resultType, instantiateTemplate)"]
    PushTx["Push transaction<br/>May trigger instantiation"]
    
    QuickDecl["quickFindDecl()"]
    QuickDone{"Definitive<br/>result?"}
    CheckResult{"Found?"}
    
    TagDecl{"Is TagDecl?"}
    CheckDef{"Has<br/>definition?"}
    NeedInstantiate{"instantiateTemplate<br/>== true?"}
    Instantiate["RequireCompleteDeclContext()"]
    ReturnDef["Return definition"]
    
    Typedef{"Is TypedefNameDecl?"}
    GetTagType["Extract TagType<br/>from typedef"]
    
    Namespace{"Is NamespaceDecl?"}
    ReturnCanonical["Return canonical decl"]
    
    FullParse["StartParsingRAII<br/>Parse as nested-name-specifier"]
    TryAnnotate["TryAnnotateCXXScopeToken()"]
    AnnotSuccess{"tok::annot_cxxscope?"}
    
    ExtractNNS["Extract NestedNameSpecifier"]
    SwitchKind{"NNS kind?"}
    
    NSCase["Namespace:<br/>Return NamespaceDecl"]
    NSAliasCase["NamespaceAlias:<br/>Return underlying namespace"]
    TypeCase["TypeSpec/TypeSpecWithTemplate"]
    GetTagDecl["Get TagDecl from Type"]
    RequireComplete["RequireCompleteDeclContext()"]
    
    GlobalCase["Global:<br/>Return TranslationUnitDecl"]
    
    RetryAsType["Retry parsing as type<br/>TryAnnotateTypeOrScopeToken()"]
    
    Start --> PushTx
    PushTx --> QuickDecl
    QuickDecl --> QuickDone
    QuickDone -->|Yes| CheckResult
    QuickDone -->|No| FullParse
    
    CheckResult -->|Yes| TagDecl
    CheckResult -->|No| ReturnDef
    
    TagDecl -->|Yes| CheckDef
    TagDecl -->|No| Typedef
    
    CheckDef -->|Yes| ReturnDef
    CheckDef -->|No| NeedInstantiate
    
    NeedInstantiate -->|Yes| Instantiate
    NeedInstantiate -->|No| ReturnDef
    Instantiate --> ReturnDef
    
    Typedef -->|Yes| GetTagType
    Typedef -->|No| Namespace
    GetTagType --> CheckDef
    
    Namespace -->|Yes| ReturnCanonical
    Namespace -->|No| ReturnDef
    
    FullParse --> TryAnnotate
    TryAnnotate --> AnnotSuccess
    AnnotSuccess -->|Yes| ExtractNNS
    AnnotSuccess -->|No| RetryAsType
    
    ExtractNNS --> SwitchKind
    SwitchKind --> NSCase
    SwitchKind --> NSAliasCase
    SwitchKind --> TypeCase
    SwitchKind --> GlobalCase
    
    TypeCase --> GetTagDecl
    GetTagDecl --> RequireComplete
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:528-794]()

### Quick Declaration Lookup

The `quickFindDecl()` function ([lib/Interpreter/LookupHelper.cpp:207-311]()) provides optimized lookup for simple scoped names:

**Process:**
1. Parse the name character-by-character
2. Split on `::` scope separators
3. Use `utils::Lookup::Named()` for each scope component
4. Handle typedefs by extracting underlying types
5. Require complete definition for each scope before proceeding

**Limitations:**
- Returns `false` (triggering full parse) for:
  - Template instances (containing `<`, `>`)
  - Types with spaces, `&`, `*`, `[`, `]` characters
  - Ambiguous lookup results
  - Incomplete types that need instantiation context

**Sources:** [lib/Interpreter/LookupHelper.cpp:207-311]()

## Function Lookup

LookupHelper provides multiple methods for looking up functions with varying specificity:

### Function Lookup Methods

| Method | Purpose | Matching Criteria |
|--------|---------|-------------------|
| `findAnyFunction()` | Find any function by name | Name (and optional const) |
| `findFunctionProto()` | Find function with compatible parameters | Name + parameter types (allows conversions) |
| `matchFunctionProto()` | Find function with exact parameters | Name + exact parameter types |
| `findFunctionTemplate()` | Find function template | Template name |
| `hasFunction()` | Test if function exists | Name only (boolean result) |

**Sources:** [include/cling/Interpreter/LookupHelper.h:146-249]()

### Function Lookup with Overload Resolution

The `findFunctionProto()` method ([lib/Interpreter/LookupHelper.cpp:1229-1346]()) uses Clang's overload resolution to select the best matching function:

```mermaid
graph TB
    Start["findFunctionProto(scopeDecl,<br/>funcName, funcProto, diagOnOff)"]
    
    GetContext["getContextAndSpec()<br/>Convert scopeDecl to DeclContext"]
    ValidContext{"Valid<br/>DeclContext?"}
    
    CreateLookup["Create LookupResult<br/>LookupOrdinaryName"]
    DoLookup["LookupQualifiedName(Result, foundDC)"]
    FoundAny{"Found any<br/>declarations?"}
    
    ParseArgs["Parse funcProto string<br/>into Expr list"]
    
    OverloadSelect["overloadFunctionSelector()<br/>Use Clang overload resolution"]
    
    BuildCandidateSet["Build OverloadCandidateSet"]
    AddCandidates["AddMethodCandidate() or<br/>AddOverloadCandidate()"]
    PerformResolution["PerformOverloadResolution()"]
    
    CheckResult{"Overload<br/>resolution<br/>succeeded?"}
    GetBest["GetBestViableFunction()"]
    Return["Return FunctionDecl*"]
    
    Start --> GetContext
    GetContext --> ValidContext
    ValidContext -->|Yes| CreateLookup
    ValidContext -->|No| Return
    CreateLookup --> DoLookup
    DoLookup --> FoundAny
    FoundAny -->|Yes| ParseArgs
    FoundAny -->|No| Return
    ParseArgs --> OverloadSelect
    
    OverloadSelect --> BuildCandidateSet
    BuildCandidateSet --> AddCandidates
    AddCandidates --> PerformResolution
    PerformResolution --> CheckResult
    CheckResult -->|Yes| GetBest
    CheckResult -->|No| Return
    GetBest --> Return
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:1229-1346](), [lib/Interpreter/LookupHelper.cpp:1084-1214]()

### Overload Candidate Set Construction

The `overloadFunctionSelector()` function ([lib/Interpreter/LookupHelper.cpp:1084-1214]()) builds a candidate set and resolves overloads:

**For member functions** ([lib/Interpreter/LookupHelper.cpp:1140-1156]()):
```cpp
CXXMethodDecl* MD = cast<CXXMethodDecl>(FD);
S.AddMethodCandidate(MD, I.getPair(), MD->getParent(),
                     /*ObjectType=*/ClassType,
                     /*ObjectClassification=*/ObjExprClassification,
                     llvm::ArrayRef<Expr*>(GivenArgs.data(), GivenArgs.size()),
                     Candidates);
```

**For non-member functions** ([lib/Interpreter/LookupHelper.cpp:1174-1185]()):
```cpp
S.AddOverloadCandidate(FD, I.getPair(),
                       llvm::ArrayRef<Expr*>(GivenArgs.data(), GivenArgs.size()),
                       Candidates);
```

**For function templates** ([lib/Interpreter/LookupHelper.cpp:1188-1203]()):
```cpp
S.AddTemplateOverloadCandidate(FTD, I.getPair(),
                               const_cast<TemplateArgumentListInfo*>(FuncTemplateArgs),
                               llvm::ArrayRef<Expr*>(GivenArgs.data(), GivenArgs.size()),
                               Candidates,
                               /*SuppressUserConversions=*/false);
```

**Sources:** [lib/Interpreter/LookupHelper.cpp:1084-1214]()

### Argument Expression Parsing

The `findArgList()` method ([lib/Interpreter/LookupHelper.cpp:1347-1410]()) parses a string representation of function arguments into `clang::Expr*` objects:

**Process:**
1. Wrap argument string in a function call: `__cling_Un1Qu3(argList)`
2. Parse as a call expression using `ParseExpression()`
3. Extract arguments from the resulting `CallExpr`
4. Return as `SmallVector<Expr*>`

This allows argument types to be determined through Clang's type checking rather than string parsing.

**Sources:** [lib/Interpreter/LookupHelper.cpp:1347-1410]()

## Data Member Lookup

The `findDataMember()` method ([include/cling/Interpreter/LookupHelper.h:126-128]()) looks up fields, static data members, and enumerators:

**Implementation** ([lib/Interpreter/LookupHelper.cpp:911-935]()):
1. Convert field name to `DeclarationName`
2. Call `DeclContext::lookup()` on the scope
3. Filter results to find `ValueDecl` that is not a `FunctionDecl`
4. Return first matching declaration

**Sources:** [lib/Interpreter/LookupHelper.cpp:911-935]()

## Template Lookup

### Class Template Lookup

The `findClassTemplate()` method ([include/cling/Interpreter/LookupHelper.h:116-117]()) locates class template declarations:

**Process** ([lib/Interpreter/LookupHelper.cpp:796-909]()):
1. Parse name as scope or type annotation
2. If `annot_cxxscope`: Extract `DeclContext` from nested name specifier
3. If `annot_typename`: Check for deduced template specialization type
4. If plain identifier: Search in global scope
5. Call `DeclContext::lookup()` with template name
6. Filter results for `ClassTemplateDecl`

**Handles:**
- Qualified names: `ns::MyTemplate`
- Deduced templates: C++17 class template argument deduction
- Nested templates: `Outer::Inner::Template`

**Sources:** [lib/Interpreter/LookupHelper.cpp:796-909]()

### Function Template Lookup

The `findFunctionTemplate()` method ([lib/Interpreter/LookupHelper.cpp:1412-1492]()) finds function template declarations within a scope, with optional const-correctness checking for member function templates.

**Sources:** [lib/Interpreter/LookupHelper.cpp:1412-1492]()

## Helper Functions

### Scope Completion

The `RequireCompleteDeclContext()` function ([lib/Interpreter/LookupHelper.cpp:171-194]()) forces completion of forward-declared or incomplete types:

**Uses:**
- Template instantiation when scope is incomplete
- Completing forward declarations before member lookup
- Triggering deserialization from PCH/modules

**Sources:** [lib/Interpreter/LookupHelper.cpp:171-194](), [lib/Interpreter/LookupHelper.cpp:987-1036]()

### Context and Scope Spec Construction

The `getContextAndSpec()` function ([lib/Interpreter/LookupHelper.cpp:938-984]()) converts a `Decl` into a `DeclContext` and `CXXScopeSpec` for qualified name lookup:

**Handles:**
- `NamespaceDecl`: Creates namespace nested name specifier
- `RecordDecl`: Creates type-based nested name specifier, requires complete context
- `TranslationUnitDecl`: Creates global scope spec
- Template contexts: Rejects dependent contexts

**Sources:** [lib/Interpreter/LookupHelper.cpp:938-984]()

## Integration with Cling

### Usage Throughout Cling

LookupHelper is used extensively by other Cling components:

```mermaid
graph TB
    LH["LookupHelper"]
    
    subgraph "Interpreter Core"
        Interp["Interpreter<br/>Owns LookupHelper"]
        DynLookup["EvaluateTSynthesizer<br/>Dynamic lookup transform"]
    end
    
    subgraph "Callback System"
        Callbacks["InterpreterCallbacks<br/>LookupObject methods"]
        Autoload["AutoloadCallback<br/>Header loading"]
    end
    
    subgraph "Value System"
        ValuePrinter["ValuePrinterSynthesizer<br/>Type queries for printing"]
        ValueExtractor["ValueExtractionSynthesizer<br/>Type analysis"]
    end
    
    subgraph "External Tools"
        ROOT["ROOT/meta<br/>Type normalization"]
        Plugins["Cling plugins<br/>Reflection queries"]
    end
    
    Interp --> LH
    DynLookup -.queries.-> LH
    Callbacks -.queries.-> LH
    Autoload -.queries.-> LH
    ValuePrinter -.queries.-> LH
    ValueExtractor -.queries.-> LH
    ROOT -.queries.-> LH
    Plugins -.queries.-> LH
```

**Sources:** Based on architecture diagrams and [lib/Interpreter/LookupHelper.cpp:10-30]()

### Common Use Cases

**1. Type normalization**: Resolving typedefs and template aliases  
**2. Autoloading**: Looking up forward declarations to determine which headers to load  
**3. Value printing**: Determining appropriate `printValue()` overload for a type  
**4. Dynamic lookup**: Checking if symbols exist before deferring to runtime  
**5. Plugin reflection**: External tools querying Cling's AST for type information

**Sources:** Inferred from architecture and callback system design

### Statistics and Performance

LookupHelper tracks cache performance ([lib/Interpreter/LookupHelper.cpp:70-73]()):

```cpp
/// Number of times we hit the cache.
unsigned m_CacheHits = 0;
/// Number of times we missed the cache.
unsigned m_TotalParseRequests = 0;
```

The `printStats()` method can report cache hit rates to diagnose performance issues.

**Sources:** [include/cling/Interpreter/LookupHelper.h:254](), [lib/Interpreter/LookupHelper.cpp:70-73]()

## Summary

The LookupHelper system provides Cling with comprehensive reflection capabilities through:

1. **Efficient lookup mechanisms** with fast paths for common cases and caching of parse buffers
2. **Type queries** supporting built-in types, classes, templates, and complex type expressions
3. **Scope resolution** for classes, namespaces, and nested types with template instantiation support
4. **Function overload resolution** using Clang's semantic analysis infrastructure
5. **Parser state isolation** ensuring lookups don't interfere with ongoing parsing
6. **Diagnostic control** allowing silent checks or verbose error reporting

This infrastructure enables interactive C++ features like autoloading, dynamic lookup, and value printing by providing programmatic access to the same AST information that the compiler uses.

**Sources:** [include/cling/Interpreter/LookupHelper.h:40-256](), [lib/Interpreter/LookupHelper.cpp:1-2023]()

---

# Page: Library Management

# Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/DynamicLibraryManager.h](include/cling/Interpreter/DynamicLibraryManager.h)
- [include/cling/Utils/Platform.h](include/cling/Utils/Platform.h)
- [lib/Interpreter/DynamicLibraryManager.cpp](lib/Interpreter/DynamicLibraryManager.cpp)
- [lib/Interpreter/DynamicLibraryManagerSymbol.cpp](lib/Interpreter/DynamicLibraryManagerSymbol.cpp)
- [lib/Utils/PlatformPosix.cpp](lib/Utils/PlatformPosix.cpp)
- [lib/Utils/PlatformWin.cpp](lib/Utils/PlatformWin.cpp)

</details>



## Purpose and Scope

The Library Management system handles loading, unloading, and searching shared libraries (`.so`, `.dll`, `.dylib`) to resolve symbols at runtime. This system enables Cling to dynamically load C++ libraries on-demand when the interpreter encounters undefined symbols or when the user explicitly requests library loading via meta-commands.

This document covers the `DynamicLibraryManager` class and its supporting infrastructure. For information about how undefined symbols trigger library loading through callbacks, see [Callback and Extension System](#5.1). For details on how symbols are resolved during runtime evaluation, see [Dynamic Lookup System](#3.2).

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:10-215](), [lib/Interpreter/DynamicLibraryManager.cpp:1-505]()

## System Architecture

The library management system consists of three layers: the public `DynamicLibraryManager` API, the internal `Dyld` symbol scanner, and the platform abstraction layer.

```mermaid
graph TB
    User["User Code / Meta Commands"]
    DLM["DynamicLibraryManager<br/>Public API"]
    Dyld["Dyld<br/>Symbol Scanner"]
    Platform["Platform Abstraction<br/>DLOpen/DLClose/DLSym"]
    BloomFilter["BloomFilter<br/>Symbol Optimization"]
    LibraryPath["LibraryPath<br/>Library Metadata"]
    
    User -->|".L libX.so"| DLM
    User -->|"searchLibrariesForSymbol"| DLM
    
    DLM -->|"loadLibrary"| Platform
    DLM -->|"lookupLibrary"| DLM
    DLM -->|"searchLibrariesForSymbol"| Dyld
    
    Dyld -->|"ScanForLibraries"| LibraryPath
    Dyld -->|"ContainsSymbol"| BloomFilter
    
    LibraryPath -->|"MayExistSymbol"| BloomFilter
    
    Platform -->|"DLOpen/DLClose"| OS["Operating System<br/>dlopen/LoadLibrary"]
    
    DLM -.manages.-> SearchPaths["m_SearchPaths<br/>User + System Paths"]
    DLM -.tracks.-> LoadedLibs["m_LoadedLibraries<br/>m_DyLibs"]
    
    Dyld -.scans.-> Libraries["m_Libraries<br/>m_SysLibraries"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:10-66](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:501-593]()

## DynamicLibraryManager Class

The `DynamicLibraryManager` class is the primary interface for library operations. It maintains search paths, tracks loaded libraries, and delegates symbol searching to the internal `Dyld` subsystem.

### Key Responsibilities

| Responsibility | Methods | Data Members |
|---------------|---------|--------------|
| **Search Path Management** | `addSearchPath()`, `getSearchPaths()` | `m_SearchPaths` |
| **Library Loading** | `loadLibrary()`, `unloadLibrary()` | `m_DyLibs`, `m_LoadedLibraries` |
| **Library Lookup** | `lookupLibrary()`, `lookupLibInPaths()` | - |
| **Symbol Resolution** | `searchLibrariesForSymbol()` | `m_Dyld` |
| **Callback Integration** | `setCallbacks()`, `getCallbacks()` | `m_Callbacks` |

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:26-213]()

### Core Data Structures

```mermaid
classDiagram
    class DynamicLibraryManager {
        -DyLibs m_DyLibs
        -StringSet m_LoadedLibraries
        -SearchPathInfos m_SearchPaths
        -InterpreterCallbacks* m_Callbacks
        -Dyld* m_Dyld
        +loadLibrary(libStem, permanent, resolved) LoadLibResult
        +lookupLibrary(libStem, RPath, RunPath, libLoader) string
        +searchLibrariesForSymbol(mangledName, searchSystem) string
        +addSearchPath(dir, isUser, prepend)
        +isLibraryLoaded(fullPath) bool
    }
    
    class SearchPathInfo {
        +string Path
        +bool IsUser
    }
    
    class LoadLibResult {
        <<enumeration>>
        kLoadLibSuccess
        kLoadLibAlreadyLoaded
        kLoadLibNotFound
        kLoadLibLoadError
    }
    
    DynamicLibraryManager *-- SearchPathInfo
    DynamicLibraryManager --> LoadLibResult
```

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:38-66](), [lib/Interpreter/DynamicLibraryManager.cpp:30-66]()

## Search Path System

The search path system maintains an ordered list of directories where libraries are searched. Paths are categorized as either user paths (from `LD_LIBRARY_PATH`) or system paths (platform-specific default locations).

### Path Initialization

The constructor initializes search paths in the following order:

```mermaid
graph LR
    EnvVars["Environment Variables<br/>LD_LIBRARY_PATH<br/>DYLD_LIBRARY_PATH<br/>PATH (Windows)"]
    CWD["Current Working<br/>Directory '.'"]
    SystemPaths["System Library Paths<br/>Platform-Specific"]
    
    EnvVars -->|1. User paths| SearchPaths["m_SearchPaths"]
    CWD -->|2. CWD| SearchPaths
    SystemPaths -->|3. System paths| SearchPaths
    
    SearchPaths --> Priority["Search Priority:<br/>1. User paths<br/>2. CWD<br/>3. System paths"]
```

The initialization process:

1. **Environment variables** are split and added as user paths ([lib/Interpreter/DynamicLibraryManager.cpp:31-56]())
2. **Current working directory** (`.`) is always added ([lib/Interpreter/DynamicLibraryManager.cpp:59]())
3. **System paths** are obtained via `platform::GetSystemLibraryPaths()` ([lib/Interpreter/DynamicLibraryManager.cpp:61-65]())

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:30-66](), [include/cling/Interpreter/DynamicLibraryManager.h:39-51]()

### Platform-Specific System Paths

| Platform | System Paths |
|----------|-------------|
| **POSIX** | `/usr/local/lib/`, `/usr/X11R6/lib/`, `/usr/lib/`, `/lib/`, `/lib/x86_64-linux-gnu/`, `/usr/local/lib64/`, `/usr/lib64/`, `/lib64/` |
| **Linux (dynamic)** | Parsed from `LD_DEBUG=libs LD_PRELOAD=DOESNOTEXIST ls` output or `CLING_LDSYSPATH` environment variable |
| **Windows** | `C:\Windows\System32`, `C:\Windows` |
| **macOS** | Same as POSIX plus Apple-specific framework paths |

**Sources:** [lib/Utils/PlatformPosix.cpp:171-223](), [lib/Utils/PlatformWin.cpp:648-669]()

## Library Lookup and Loading

Library lookup resolves a library name (stem) to a full canonical path. The process handles various naming conventions, extensions, and search strategies.

### Library Lookup Flow

```mermaid
flowchart TD
    Start["lookupLibrary(libStem, RPath, RunPath, libLoader)"]
    
    IsAbsolute{"Is libStem<br/>absolute path?"}
    Start --> IsAbsolute
    
    IsAbsolute -->|Yes| CheckShared["isSharedLibrary(libStem)"]
    CheckShared -->|Yes| Normalize1["normalizePath(libStem)"]
    CheckShared -->|No| ReturnEmpty1["return empty"]
    Normalize1 --> Return["Return path"]
    
    IsAbsolute -->|No| SubstAll["substAll(libStem, libLoader)<br/>Handle @executable_path, @loader_path,<br/>$origin, @rpath"]
    
    SubstAll --> IsShared2{"isSharedLibrary(result)?"}
    IsShared2 -->|Yes| Normalize2["normalizePath(result)"]
    Normalize2 --> Return
    
    IsShared2 -->|No| Variate{"variateLibStem<br/>== true?"}
    
    Variate -->|Yes| MaybeAddExt["lookupLibMaybeAddExt<br/>Try: libStem, libStem.so,<br/>libStem.dll, libStem.dylib"]
    Variate -->|No| InPaths["lookupLibInPaths(libStem)"]
    
    MaybeAddExt --> Found1{"Found?"}
    Found1 -->|Yes| NormalizeFinal["platform::NormalizePath"]
    Found1 -->|No| TryLib["Try with 'lib' prefix:<br/>lib + libStem"]
    
    TryLib --> Found2{"Found?"}
    Found2 -->|Yes| NormalizeFinal
    Found2 -->|No| ReturnEmpty2["return empty"]
    
    InPaths --> Found3{"Found?"}
    Found3 -->|Yes| NormalizeFinal
    Found3 -->|No| ReturnEmpty2
    
    NormalizeFinal --> Return
    ReturnEmpty2 --> Return
    ReturnEmpty1 --> Return
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:287-349]()

### RPATH and RUNPATH Resolution

The library lookup system follows the standard dynamic linker priority order for `RPATH` and `RUNPATH`:

```mermaid
graph LR
    Start["Library Lookup Priority"]
    
    Start --> RPATH["1. RPATH<br/>(from loading library)"]
    RPATH --> SearchPaths["2. LD_LIBRARY_PATH /<br/>m_SearchPaths"]
    SearchPaths --> RUNPATH["3. RUNPATH<br/>(from loading library)"]
    
    RPATH -.contains.-> RPaths["@rpath entries<br/>@loader_path<br/>@executable_path<br/>$origin"]
    RUNPATH -.contains.-> RunPaths["Similar to RPATH<br/>but lower priority"]
```

The `lookupLibInPaths()` method implements this priority order ([lib/Interpreter/DynamicLibraryManager.cpp:128-210]()):

1. Search all `RPATH` entries with variable substitution
2. Search all `m_SearchPaths` (user and system)
3. Search all `RUNPATH` entries with variable substitution

**Variable Substitution:**
- **macOS**: `@executable_path`, `@loader_path`, `@rpath`
- **Linux**: `$origin` (and potentially `$lib`, `$platform`)

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:80-125](), [lib/Interpreter/DynamicLibraryManager.cpp:128-210]()

### Library Loading Process

```mermaid
sequenceDiagram
    participant User
    participant DLM as DynamicLibraryManager
    participant Platform
    participant Callbacks as InterpreterCallbacks
    
    User->>DLM: loadLibrary(libStem, permanent, resolved)
    
    alt resolved == false
        DLM->>DLM: lookupLibrary(libStem)
        DLM-->>DLM: canonicalLoadedLib
    end
    
    DLM->>DLM: Check m_LoadedLibraries
    alt Already loaded
        DLM-->>User: kLoadLibAlreadyLoaded
    else Not loaded
        DLM->>Platform: DLOpen(canonicalLoadedLib, &errMsg)
        
        alt DLOpen failed
            Platform-->>DLM: nullptr + errMsg
            DLM->>Callbacks: LibraryLoadingFailed(errMsg, libStem, permanent, resolved)
            Callbacks-->>DLM: bool (handled?)
            alt Callback handled
                DLM-->>User: kLoadLibSuccess
            else Callback didn't handle
                DLM-->>User: kLoadLibLoadError
            end
        else DLOpen succeeded
            Platform-->>DLM: dyLibHandle
            DLM->>Callbacks: LibraryLoaded(dyLibHandle, canonicalLoadedLib)
            DLM->>DLM: Insert into m_DyLibs and m_LoadedLibraries
            DLM-->>User: kLoadLibSuccess
        end
    end
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:351-397]()

## Symbol Resolution System

Symbol resolution finds which unloaded library contains a given symbol. This is critical for dynamic lookup where Cling needs to automatically load libraries containing undefined symbols.

### Dyld Class Architecture

The `Dyld` class maintains separate collections of user libraries and system libraries, each with metadata including Bloom filters for fast symbol lookup.

```mermaid
classDiagram
    class Dyld {
        -BasePaths m_BasePaths
        -LibraryPaths m_Libraries
        -LibraryPaths m_SysLibraries
        -LibraryPaths m_QueriedLibraries
        -bool m_FirstRun
        -bool m_FirstRunSysLib
        -bool m_UseBloomFilter
        -bool m_UseHashTable
        +searchLibrariesForSymbol(mangledName, searchSystem) string
        -ScanForLibraries(searchSystemLibraries)
        -BuildBloomFilter(Lib, BinObjFile, IgnoreSymbolFlags)
        -ContainsSymbol(Lib, mangledName, IgnoreSymbolFlags) bool
    }
    
    class LibraryPath {
        +const BasePath& m_Path
        +string m_LibName
        +BloomFilter m_Filter
        +StringSet m_Symbols
        +GetFullName() string
        +MayExistSymbol(hash) bool
        +ExistSymbol(symbol) bool
        +AddBloom(symbol)
        +AddSymbol(symbol)
    }
    
    class BloomFilter {
        -vector~uint64_t~ m_BloomTable
        -uint32_t m_SymbolsCount
        -uint32_t m_BloomSize
        -uint32_t m_BloomShift
        +TestHash(hash) bool
        +AddHash(hash)
        +ResizeTable(newSymbolsCount)
    }
    
    class LibraryPaths {
        -vector~LibraryPath*~ m_Libs
        -unordered_set~LibraryPath~ m_LibsH
        +HasRegisteredLib(Lib) bool
        +GetRegisteredLib(Lib) LibraryPath*
        +RegisterLib(Lib) LibraryPath*
        +UnregisterLib(Lib)
    }
    
    Dyld *-- LibraryPaths
    LibraryPaths *-- LibraryPath
    LibraryPath *-- BloomFilter
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:160-272](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:99-150](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:502-593]()

### Symbol Search Algorithm

```mermaid
flowchart TD
    Start["searchLibrariesForSymbol(mangledName, searchSystem)"]
    
    Start --> Lazy{"Lazy initialization<br/>m_FirstRun?"}
    Lazy -->|Yes| ScanUser["ScanForLibraries(false)<br/>Scan user libraries"]
    Lazy -->|No| CheckSys
    
    ScanUser --> CheckSys{"searchSystem &&<br/>m_FirstRunSysLib?"}
    CheckSys -->|Yes| ScanSys["ScanForLibraries(true)<br/>Scan system libraries"]
    CheckSys -->|No| CalcHash
    
    ScanSys --> CalcHash["hash = GNUHash(mangledName)"]
    CalcHash --> SearchQueried["Search m_QueriedLibraries<br/>(previously found but unloaded)"]
    
    SearchQueried --> FoundQueried{"Found and<br/>not loaded?"}
    FoundQueried -->|Yes| ReturnLib["Return library path"]
    FoundQueried -->|No| SearchUser
    
    SearchUser["Iterate m_Libraries"]
    SearchUser --> BloomTest1{"Bloom filter<br/>MayExistSymbol(hash)?"}
    BloomTest1 -->|No| NextUser["Next library"]
    BloomTest1 -->|Yes| Contains1["ContainsSymbol(Lib, mangledName)"]
    
    Contains1 --> Found1{"Symbol found?"}
    Found1 -->|Yes| AddQueried["Add to m_QueriedLibraries"]
    Found1 -->|No| NextUser
    
    AddQueried --> ReturnLib
    NextUser --> MoreUser{"More user<br/>libraries?"}
    MoreUser -->|Yes| SearchUser
    MoreUser -->|No| SearchSysCheck
    
    SearchSysCheck{"searchSystem?"}
    SearchSysCheck -->|No| ReturnEmpty["return empty"]
    SearchSysCheck -->|Yes| SearchSys2["Iterate m_SysLibraries"]
    
    SearchSys2 --> BloomTest2{"Bloom filter<br/>MayExistSymbol(hash)?"}
    BloomTest2 -->|No| NextSys["Next library"]
    BloomTest2 -->|Yes| Contains2["ContainsSymbol(Lib, mangledName)"]
    
    Contains2 --> Found2{"Symbol found?"}
    Found2 -->|Yes| AddQueried2["Add to m_QueriedLibraries"]
    Found2 -->|No| NextSys
    
    AddQueried2 --> ReturnLib
    NextSys --> MoreSys{"More system<br/>libraries?"}
    MoreSys -->|Yes| SearchSys2
    MoreSys -->|No| ReturnEmpty
    
    ReturnLib --> End["End"]
    ReturnEmpty --> End
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:1244-1424]()

### Library Scanning Process

The `ScanForLibraries()` method recursively scans directories and processes library dependencies:

```mermaid
flowchart TD
    Start["ScanForLibraries(searchSystemLibraries)"]
    
    Start --> IteratePaths["Iterate getSearchPaths()"]
    IteratePaths --> FilterPath{"IsUser ==<br/>!searchSystemLibraries?"}
    
    FilterPath -->|Yes| RealPath["RealPath = cached_realpath(Path)"]
    FilterPath -->|No| NextPath["Next path"]
    
    RealPath --> IsDir{"Is directory?"}
    IsDir -->|No| NextPath
    IsDir -->|Yes| AlreadyScanned{"Already scanned<br/>this BasePath?"}
    
    AlreadyScanned -->|Yes| NextPath
    AlreadyScanned -->|No| IterateFiles["Iterate directory files"]
    
    IterateFiles --> HandleLib["HandleLib(FileName, level)"]
    
    HandleLib --> Registered{"Already<br/>registered?"}
    Registered -->|Yes| NextFile
    Registered -->|No| Ignore{"ShouldPermanentlyIgnore?"}
    
    Ignore -->|Yes| NextFile
    Ignore -->|No| RegisterLib["Register in m_Libraries<br/>or m_SysLibraries"]
    
    RegisterLib --> ParseObject["Parse ObjectFile<br/>(ELF/MachO/COFF)"]
    
    ParseObject --> ExtractDeps["Extract:<br/>- RPATH<br/>- RUNPATH<br/>- DT_NEEDED dependencies"]
    
    ExtractDeps --> Heuristic{"Optimization<br/>Heuristics"}
    
    Heuristic -->|"Skip if RPATH+RUNPATH empty"| NextFile
    Heuristic -->|"Skip if subset of SearchPaths"| NextFile
    Heuristic -->|"Process"| RecurseDeps
    
    RecurseDeps["Recursively HandleLib<br/>for each dependency"]
    RecurseDeps --> NextFile["Next file"]
    
    NextFile --> MoreFiles{"More files?"}
    MoreFiles -->|Yes| IterateFiles
    MoreFiles -->|No| NextPath
    
    NextPath --> MorePaths{"More paths?"}
    MorePaths -->|Yes| IteratePaths
    MorePaths -->|No| End["End"]
```

**Key optimizations** ([lib/Interpreter/DynamicLibraryManagerSymbol.cpp:820-836]()):
- **Heuristic 1**: Skip dependency processing if both `RPATH` and `RUNPATH` are empty
- **Heuristic 2**: Skip if all `RPATH`/`RUNPATH` entries are already in `m_SearchPaths`

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:651-875]()

### Bloom Filter Optimization

Bloom filters provide O(1) probabilistic symbol lookup, dramatically reducing expensive file I/O operations.

#### Bloom Filter Implementation

The Bloom filter uses GNU hash function and two hash bits per symbol:

```
hash1 = GNUHash(symbol)
hash2 = hash1 >> bloomShift

bit_index1 = hash1 % 64
bit_index2 = hash2 % 64

table_index = (hash1 >> log2(64)) % bloomSize

mask = (1 << bit_index1) | (1 << bit_index2)
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:88-148]()

#### Symbol Lookup with Bloom Filter

```mermaid
sequenceDiagram
    participant Caller
    participant LibPath as LibraryPath
    participant Bloom as BloomFilter
    participant File as Object File
    
    Caller->>LibPath: MayExistSymbol(hash)
    LibPath->>Bloom: TestHash(hash)
    
    alt Symbol definitely absent
        Bloom-->>LibPath: false (100% certain)
        LibPath-->>Caller: false (skip this library)
    else Symbol might exist
        Bloom-->>LibPath: true (uncertain)
        LibPath-->>Caller: true (need to check)
        
        Caller->>LibPath: ExistSymbol(symbol)
        LibPath->>LibPath: Check m_Symbols StringSet
        
        alt In cache
            LibPath-->>Caller: true/false
        else Not in cache
            LibPath->>File: Parse symbol table
            File-->>LibPath: Symbol found/not found
            LibPath->>LibPath: Add to m_Symbols cache
            LibPath-->>Caller: true/false
        end
    end
```

**Performance characteristics:**
- **False positive rate**: ~2% (configurable via `m_P` parameter)
- **Memory overhead**: ~1.44 * symbolCount * log2(1/p) bits = ~8.6 bits per symbol for p=0.02
- **Lookup time**: O(1) for both bloom filter test and hash table lookup

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:99-218](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:877-923]()

### ELF-Specific Optimization

For ELF files, Cling reads the `.gnu.hash` section directly from the object file, avoiding the need to build a custom bloom filter:

```mermaid
flowchart LR
    ELF["ELF Object File"]
    GnuHash[".gnu.hash Section"]
    BloomData["Bloom Filter Data<br/>(maskwords, shift2)"]
    Test["MayExistInElfObjectFile"]
    
    ELF --> GnuHash
    GnuHash --> BloomData
    BloomData --> Test
    
    Test --> Result{"Hash matches<br/>bloom filter?"}
    Result -->|Yes| MayExist["true (may exist)"]
    Result -->|No| NotExist["false (definitely not)"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:442-486](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:461-486]()

## Platform Abstraction Layer

Platform-specific operations are abstracted through functions in `cling::utils::platform` namespace, ensuring portability across POSIX and Windows systems.

### Platform API

| Function | Purpose | POSIX Implementation | Windows Implementation |
|----------|---------|---------------------|----------------------|
| `DLOpen` | Load library | `dlopen(path, RTLD_LAZY\|RTLD_GLOBAL)` | `LoadLibraryA(path)` |
| `DLSym` | Find symbol | `dlsym(handle, name)` | `GetProcAddress` + `EnumProcessModulesEx` |
| `DLClose` | Unload library | `dlclose(handle)` | `FreeLibrary(handle)` |
| `NormalizePath` | Get canonical path | `realpath(path, buf)` | `_fullpath(buf, path, size)` |
| `GetSystemLibraryPaths` | Get system lib dirs | Parse `LD_DEBUG` output or hardcoded | `SHGetFolderPathA` (System32, Windows) |
| `IsMemoryValid` | Check pointer validity | `msync(base, pagesize, MS_ASYNC)` | `VirtualQuery` (disabled) |

**Sources:** [include/cling/Utils/Platform.h:25-83](), [lib/Utils/PlatformPosix.cpp:96-223](), [lib/Utils/PlatformWin.cpp:480-669]()

### Platform-Specific Library Formats

```mermaid
graph TB
    subgraph "POSIX Systems"
        ELF["ELF Format<br/>(.so files)"]
        MachO["Mach-O Format<br/>(.dylib files on macOS)"]
    end
    
    subgraph "Windows"
        PE["PE/COFF Format<br/>(.dll files)"]
    end
    
    Identify["isSharedLibrary()<br/>llvm::identify_magic()"]
    
    ELF --> Identify
    MachO --> Identify
    PE --> Identify
    
    Identify -->|"file_magic::elf_shared_object"| Valid1["Valid on Linux"]
    Identify -->|"file_magic::macho_dynamically_linked_shared_lib"| Valid2["Valid on macOS"]
    Identify -->|"file_magic::pecoff_executable"| PECheck["IsDLL() check"]
    
    PECheck -->|"IMAGE_FILE_DLL set"| Valid3["Valid on Windows"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:447-502](), [lib/Utils/PlatformWin.cpp:480-523]()

### Path Normalization and Caching

The symbol resolution system uses heavily optimized caching for filesystem operations:

```mermaid
graph TB
    CachedRealpath["cached_realpath()"]
    CachedLstat["cached_lstat()"]
    CachedReadlink["cached_readlink()"]
    
    Cache1["Static StringMap<br/>path -> realpath"]
    Cache2["Static StringMap<br/>path -> mode_t"]
    Cache3["Static StringMap<br/>path -> symlink target"]
    
    CachedRealpath -.uses.-> Cache1
    CachedLstat -.uses.-> Cache2
    CachedReadlink -.uses.-> Cache3
    
    ScanForLibraries["ScanForLibraries()"] --> CachedRealpath
    HandleLib["HandleLib()"] --> CachedLstat
    SymlinkResolve["Symlink Resolution"] --> CachedReadlink
```

These cached versions avoid repeated system calls during recursive library scanning, providing significant performance improvements.

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:276-409]()

## Integration with Callbacks

The `DynamicLibraryManager` notifies `InterpreterCallbacks` about library loading events, enabling extensions to react to library operations.

```mermaid
sequenceDiagram
    participant DLM as DynamicLibraryManager
    participant Platform
    participant CB as InterpreterCallbacks
    participant User as Extension/Autoload
    
    DLM->>Platform: DLOpen(path, &errMsg)
    
    alt Load Failed
        Platform-->>DLM: nullptr + errMsg
        DLM->>CB: LibraryLoadingFailed(errMsg, libStem, permanent, resolved)
        CB->>User: Custom handling
        User-->>CB: Return true (handled)
        CB-->>DLM: true
        Note over DLM: Reports success even though load failed
    else Load Succeeded
        Platform-->>DLM: handle
        DLM->>CB: LibraryLoaded(handle, canonicalPath)
        CB->>User: Notification
    end
    
    Note over DLM: Later...
    DLM->>Platform: DLClose(handle)
    DLM->>CB: LibraryUnloaded(handle, canonicalPath)
    CB->>User: Notification
```

**Callback Methods:**
- `LibraryLoaded(DyLibHandle, llvm::StringRef)` - Called after successful load
- `LibraryUnloaded(DyLibHandle, llvm::StringRef)` - Called after unload
- `LibraryLoadingFailed(const std::string&, llvm::StringRef, bool, bool)` - Called on load error

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:378-388](), [lib/Interpreter/DynamicLibraryManager.cpp:422-423]()

## Example Usage Patterns

### Loading a Library by Name

```cpp
// User calls via meta-command: .L libmylib.so
// Or programmatically:
DynamicLibraryManager::LoadLibResult result = 
    dynLibMgr.loadLibrary("mylib", /*permanent=*/true, /*resolved=*/false);

// Process:
// 1. lookupLibrary("mylib") 
//    -> searches for "mylib", "mylib.so", "libmylib", "libmylib.so"
// 2. normalizePath() to get canonical path
// 3. Check if already loaded
// 4. platform::DLOpen() to load
// 5. Track in m_DyLibs and m_LoadedLibraries
```

### Finding a Symbol's Library

```cpp
// Called from dynamic lookup when symbol not found
std::string libPath = dynLibMgr.searchLibrariesForSymbol(
    "_Z3fooi",  // mangled name
    true        // search system libraries too
);

// Process:
// 1. Lazily scan user libraries (first call)
// 2. Optionally scan system libraries (first call)
// 3. Compute GNUHash("_Z3fooi")
// 4. Iterate libraries:
//    a. Test bloom filter
//    b. If may exist, parse symbol table
//    c. Check actual symbol presence
// 5. Return library path or empty string
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:351-397](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:1244-1424]()

## Performance Considerations

### Memory Efficiency

| Data Structure | Purpose | Memory Overhead |
|----------------|---------|-----------------|
| `BasePaths` deduplication | Avoid storing repeated path prefixes | ~1 pointer per library instead of full path |
| Bloom filter | Fast negative lookups | ~8.6 bits per symbol (for p=0.02) |
| Symbol cache (`m_Symbols`) | Avoid re-parsing symbol tables | String interning via `StringSet` |

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `searchLibrariesForSymbol` | O(n) worst case | Amortized O(1) per library due to bloom filter |
| `loadLibrary` | O(p) | p = number of search paths |
| `isLibraryLoaded` | O(1) | Hash table lookup in `m_LoadedLibraries` |
| Bloom filter test | O(1) | Two hash computations, two bit tests |
| Symbol table lookup | O(n) first time, O(1) cached | n = symbols in library |

**Heuristics to avoid scanning all dependencies:**
1. Skip libraries with empty RPATH and RUNPATH
2. Skip libraries whose paths are already in search paths

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:820-836](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:124-132]()

---

# Page: Callback and Extension System

# Callback and Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/AutoloadCallback.h](include/cling/Interpreter/AutoloadCallback.h)
- [include/cling/Interpreter/InterpreterCallbacks.h](include/cling/Interpreter/InterpreterCallbacks.h)
- [lib/Interpreter/AutoloadCallback.cpp](lib/Interpreter/AutoloadCallback.cpp)
- [lib/Interpreter/InterpreterCallbacks.cpp](lib/Interpreter/InterpreterCallbacks.cpp)
- [lib/Interpreter/MultiplexInterpreterCallbacks.h](lib/Interpreter/MultiplexInterpreterCallbacks.h)
- [tools/plugins/clad/CMakeLists.txt](tools/plugins/clad/CMakeLists.txt)

</details>



## Purpose and Scope

The Callback and Extension System in Cling provides a mechanism for plugins and extensions to integrate with the interpreter. It enables external code to observe, intercept, and modify the behavior of the interpreter at various points during execution. This page documents the `InterpreterCallbacks` interface, the callback dispatch mechanism, and the plugin architecture, including concrete examples like `AutoloadCallback`. For information about library loading and management, see page 5.

## Overview

The Extension System is built around the `InterpreterCallbacks` interface, which defines hooks that are triggered at key points during the interpreter's operation. These hooks allow extensions to intercept and participate in processes such as code parsing, lookup, and execution.

```mermaid
graph TD
    subgraph "Cling Interpreter Core"
        Interpreter["Interpreter"]
        MetaProc["MetaProcessor"]
        IncrParser["IncrementalParser"]
        Sema["Sema"]
        PP["Preprocessor"]
    end
    
    subgraph "Extension System"
        ICallbacks["InterpreterCallbacks"]
        MultiplexCallbacks["MultiplexInterpreterCallbacks"]
        ExternalSemaSrc["InterpreterExternalSemaSource"]
        PPCallbacks["InterpreterPPCallbacks"]
        
        ICallbacks --> |"may use"| ExternalSemaSrc
        ICallbacks --> |"may use"| PPCallbacks
        MultiplexCallbacks --> |"contains"| ICallbacks
    end
    
    subgraph "Extensions/Plugins"
        CustomCallbacks["Custom Callbacks Implementation"]
        CladPlugin["Clad Plugin"]
    end
    
    Interpreter --> |"registers"| ICallbacks
    Interpreter --> |"can use"| MultiplexCallbacks
    MetaProc --> |"notifies"| ICallbacks
    IncrParser --> |"notifies"| ICallbacks
    Sema --> |"integrates with"| ExternalSemaSrc
    PP --> |"integrates with"| PPCallbacks
    
    CustomCallbacks --> |"implements"| ICallbacks
    CladPlugin --> |"implements"| CustomCallbacks
```

Sources: [include/cling/Interpreter/InterpreterCallbacks.h:43-218](), [lib/Interpreter/InterpreterCallbacks.cpp:265-314]()

## Callback Architecture

The Extension System is designed around the following key components:

1. **InterpreterCallbacks** - The base abstract class that defines the interface for all callbacks
2. **InterpreterExternalSemaSource** - Translates semantic analysis events into callbacks
3. **InterpreterPPCallbacks** - Translates preprocessor events into callbacks
4. **MultiplexInterpreterCallbacks** - Allows multiple callback implementations to be active simultaneously

### Core Components Relationship

```mermaid
classDiagram
    class InterpreterCallbacks {
        #Interpreter* m_Interpreter
        #InterpreterExternalSemaSource* m_ExternalSemaSource
        #InterpreterPPCallbacks* m_PPCallbacks
        #bool m_IsRuntime
        +SetIsRuntime(bool)
        +FileNotFound(StringRef) bool
        +LookupObject(LookupResult&, Scope*) bool
        +LookupObject(DeclContext*, DeclarationName) bool
        +TransactionCommitted(Transaction&)
        +LibraryLoaded(void*, StringRef)
        +... (other callback methods)
    }
    
    class MultiplexInterpreterCallbacks {
        -vector~unique_ptr~InterpreterCallbacks~~ m_Callbacks
        +addCallback(unique_ptr~InterpreterCallbacks~)
        +FileNotFound(StringRef) bool
        +... (overridden methods)
    }
    
    class InterpreterExternalSemaSource {
        -InterpreterCallbacks* m_Callbacks
        -Sema* m_Sema
        +InitializeSema(Sema&)
        +LookupUnqualified(LookupResult&, Scope*) bool
    }
    
    class InterpreterPPCallbacks {
        -InterpreterCallbacks* m_Callbacks
        +InclusionDirective(...)
        +FileNotFound(StringRef) bool
    }
    
    InterpreterCallbacks <|-- MultiplexInterpreterCallbacks
    InterpreterCallbacks "1" *-- "0..1" InterpreterExternalSemaSource
    InterpreterCallbacks "1" *-- "0..1" InterpreterPPCallbacks
```

Sources: [include/cling/Interpreter/InterpreterCallbacks.h:43-219](), [lib/Interpreter/InterpreterCallbacks.cpp:32-70](), [lib/Interpreter/InterpreterCallbacks.cpp:189-263](), [lib/Interpreter/MultiplexInterpreterCallbacks.h:18-184]()

## Extension Points

The `InterpreterCallbacks` class provides numerous entry points for extensions to integrate with Cling. The main categories of extension points include:

### Lookup and Resolution Callbacks

These callbacks are triggered during name lookup and symbol resolution:

* `LookupObject(LookupResult&, Scope*)` - Called when the interpreter needs to resolve objects
* `LookupObject(DeclContext*, DeclarationName)` - Alternative lookup method
* `LookupObject(TagDecl*)` - Called when completing a tag type

### File and Library Callbacks

These callbacks handle file inclusion and library management:

* `FileNotFound(StringRef)` - Called when an included file cannot be found
* `InclusionDirective(...)` - Called when a file inclusion is processed
* `LibraryLoaded(void*, StringRef)` - Called when a dynamic library is loaded
* `LibraryUnloaded(void*, StringRef)` - Called when a dynamic library is unloaded
* `LibraryLoadingFailed(string&, string&, bool, bool)` - Called when library loading fails

### Transaction Callbacks

These callbacks provide notifications about code compilation and execution:

* `TransactionCommitted(Transaction&)` - Called when a transaction is committed
* `TransactionUnloaded(Transaction&)` - Called when a transaction is unloaded
* `TransactionRollback(Transaction&)` - Called when a transaction is rolled back
* `TransactionCodeGenStarted(Transaction&)` - Called when code generation begins
* `TransactionCodeGenFinished(Transaction&)` - Called when code generation completes

### Threading and Execution Control Callbacks

These callbacks help manage thread synchronization:

* `EnteringUserCode()` - Called before executing user code
* `ReturnedFromUserCode(void*)` - Called after executing user code
* `LockCompilationDuringUserCodeExecution()` - Helps manage locks during recursive compilation
* `UnlockCompilationDuringUserCodeExecution(void*)` - Releases locks after compilation

Sources: [include/cling/Interpreter/InterpreterCallbacks.h:90-218]()

## Callback Initialization and Registration

The base `InterpreterCallbacks` constructor can optionally create and register both a semantic source and preprocessor callbacks:

```mermaid
sequenceDiagram
    participant Client
    participant Interpreter
    participant ICB as InterpreterCallbacks
    participant Sema
    participant PP as Preprocessor
    participant IESS as InterpreterExternalSemaSource
    participant IPPC as InterpreterPPCallbacks
    
    Client->>Interpreter: create
    Client->>ICB: create(interpreter, enableExternalSemaSource, enablePP)
    
    alt enableExternalSemaSource is true
        ICB->>IESS: create new InterpreterExternalSemaSource
        ICB->>Sema: addExternalSource(m_ExternalSemaSource)
        
        alt Existing source present
            ICB->>IESS: Create MultiplexExternalSemaSource
            ICB->>Sema: setExternalSource(multiplexSource)
        else No existing source
            ICB->>Sema: setExternalSource(m_ExternalSemaSource)
        end
    end
    
    alt enablePPCallbacks is true
        ICB->>IPPC: create new InterpreterPPCallbacks
        ICB->>PP: addPPCallbacks(m_PPCallbacks)
    end
    
    Client->>Interpreter: setCallbacks(callbacks)
```

Sources: [lib/Interpreter/InterpreterCallbacks.cpp:265-314]()

## Multiplex Callbacks

Cling supports registering multiple callback implementations simultaneously through the `MultiplexInterpreterCallbacks` class. This allows different extensions to coexist and respond to the same events.

### Multiplexer Architecture

```mermaid
graph TD
    subgraph "Interpreter"
        Interp["Interpreter"]
    end
    
    subgraph "Multiplex System"
        Multiplex["MultiplexInterpreterCallbacks"]
        Callback1["Extension Callback 1"]
        Callback2["Extension Callback 2"]
        Callback3["Extension Callback 3"]
        
        Multiplex -->|"contains"| Callback1
        Multiplex -->|"contains"| Callback2
        Multiplex -->|"contains"| Callback3
    end
    
    Interp -->|"holds"| Multiplex
    
    subgraph "Event Flow Example"
        Event["Interpreter Event (e.g., TransactionCommitted)"]
        Event --> Multiplex
        Multiplex --> Callback1
        Multiplex --> Callback2
        Multiplex --> Callback3
    end
```

In the multiplexer, all methods follow the same pattern:
1. Forward the call to all registered callbacks
2. Combine the results appropriately (e.g., boolean OR for lookup results)

Sources: [lib/Interpreter/MultiplexInterpreterCallbacks.h:18-184]()

## Implementing Custom Extensions

To create a custom extension for Cling, you need to implement a subclass of `InterpreterCallbacks` and override the methods of interest. Here's the typical implementation pattern:

1. Create a subclass of `InterpreterCallbacks`
2. Override the callback methods you need
3. Register your implementation with the interpreter

### Customization Example

The codebase contains a test implementation named `SymbolResolverCallback` which demonstrates how to implement a callback that resolves symbols at runtime:

```mermaid
classDiagram
    class InterpreterCallbacks {
        +LookupObject(LookupResult&, Scope*) bool
        +other callback methods...
    }
    
    class SymbolResolverCallback {
        -bool m_Resolve
        -NamedDecl* m_TesterDecl
        +SymbolResolverCallback(Interpreter*, bool)
        +LookupObject(LookupResult&, Scope*) bool
        +ShouldResolveAtRuntime(LookupResult&, Scope*) bool
    }
    
    InterpreterCallbacks <|-- SymbolResolverCallback
```

The `SymbolResolverCallback` overrides `LookupObject` to intercept unresolved symbols during interpretation and dynamically resolve them to a test object.

Sources: [include/cling/Interpreter/InterpreterCallbacks.h:244-261](), [lib/Interpreter/InterpreterCallbacks.cpp:412-519]()

## Clad Plugin Example

The Cling codebase includes integration with the Clad automatic differentiation plugin, which serves as a real-world example of using the extension system.

```mermaid
graph TD
    subgraph "Cling"
        Interpreter["Interpreter"]
        Callbacks["InterpreterCallbacks System"]
    end
    
    subgraph "Clad Plugin"
        CladPlugin["cladPlugin"]
        CladDiff["cladDifferentiator"]
    end
    
    Interpreter -->|"loads"| CladPlugin
    CladPlugin -->|"registers callbacks with"| Callbacks
    CladPlugin -->|"uses"| CladDiff
    
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        ExternalProject["ExternalProject_Add"]
        
        CMake -->|"configures"| ExternalProject
        ExternalProject -->|"builds"| CladPlugin
        ExternalProject -->|"builds"| CladDiff
    end
```

The Clad plugin is built as an external project and loaded by Cling. It registers callbacks to intercept specific code patterns for automatic differentiation.

Sources: [tools/plugins/clad/CMakeLists.txt:1-123]()

## Callback Lifecycle

When a callback is registered with Cling, it participates in various stages of the interpretation process:

```mermaid
sequenceDiagram
    participant User
    participant Interpreter
    participant MetaProc as MetaProcessor
    participant Parser
    participant Sema
    participant Callbacks as InterpreterCallbacks
    
    User->>Interpreter: Input code
    Interpreter->>MetaProc: Process input
    
    alt File inclusion
        Parser->>Callbacks: InclusionDirective(...)
    end
    
    alt Symbol lookup failure
        Sema->>Callbacks: LookupObject(result, scope)
    end
    
    alt Transaction completion
        Interpreter->>Callbacks: TransactionCommitted(transaction)
    end
    
    alt Code execution
        Interpreter->>Callbacks: EnteringUserCode()
        Interpreter->>User: Execute code
        Interpreter->>Callbacks: ReturnedFromUserCode(state)
    end
```

Sources: [include/cling/Interpreter/InterpreterCallbacks.h:90-218](), [lib/Interpreter/InterpreterCallbacks.cpp:32-70]()

## Integration with External Semantic Source

One of the most powerful extension points is the integration with Clang's external semantic source mechanism, which allows intercepting symbol lookups:

```mermaid
graph TD
    subgraph "Clang"
        Sema["Sema"]
        ASTContext["ASTContext"]
        ExternalSource["ExternalASTSource"]
    end
    
    subgraph "Cling Extension System"
        Callbacks["InterpreterCallbacks"]
        ExtSema["InterpreterExternalSemaSource"]
        ExtSourceWrapper["ExternalASTSourceWrapper"]
        MultiplexSource["MultiplexExternalSemaSource"]
    end
    
    Sema -->|"uses"| ASTContext
    ASTContext -->|"uses"| ExternalSource
    
    Callbacks -->|"creates"| ExtSema
    ExtSema -->|"implements"| ExternalSource
    ExternalSource -->|"wrapped by"| ExtSourceWrapper
    ExtSourceWrapper -->|"combined with ExtSema in"| MultiplexSource
    MultiplexSource -->|"assigned to"| ASTContext
```

The `InterpreterExternalSemaSource` class integrates with Clang's semantic analysis to intercept unqualified lookups and provide custom symbol resolution.

Sources: [lib/Interpreter/InterpreterCallbacks.cpp:74-184](), [lib/Interpreter/InterpreterCallbacks.cpp:189-263]()

## Best Practices

When implementing extensions using the callback system, consider these best practices:

1. **Selective Override**: Only override the callback methods you need
2. **Avoid Blocking**: Keep callback implementations lightweight to prevent blocking the interpreter
3. **Handle Failures Gracefully**: Always provide fallback mechanisms
4. **Thread Safety**: Ensure thread-safe implementations if using Cling in multi-threaded environments
5. **Error Reporting**: Use appropriate error reporting mechanisms rather than throwing exceptions

## Summary

The Extension System in Cling provides a flexible and powerful mechanism for extending and customizing the interpreter's behavior. Through the `InterpreterCallbacks` interface, extensions can intercept and modify various aspects of the interpretation process, from symbol resolution to transaction management. The system supports multiple simultaneous extensions through the `MultiplexInterpreterCallbacks` class, allowing for complex integration scenarios.

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Interpreter/CMakeLists.txt](lib/Interpreter/CMakeLists.txt)
- [lib/MetaProcessor/CMakeLists.txt](lib/MetaProcessor/CMakeLists.txt)
- [lib/UserInterface/CMakeLists.txt](lib/UserInterface/CMakeLists.txt)
- [lib/Utils/CMakeLists.txt](lib/Utils/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/Plugins/Simple.C](test/Plugins/Simple.C)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/plugins/CMakeLists.txt](tools/plugins/CMakeLists.txt)
- [tools/plugins/clad/CMakeLists.txt](tools/plugins/clad/CMakeLists.txt)
- [tools/plugins/example/CMakeLists.txt](tools/plugins/example/CMakeLists.txt)
- [tools/plugins/example/DemoPlugin.cpp](tools/plugins/example/DemoPlugin.cpp)

</details>



This document explains how to build Cling from source code and create distribution packages for various platforms. It covers both manual builds using CMake and automated builds using the Cling Packaging Tool (CPT). For information about integrating Cling into your own applications, see [Integration Guide](#7).

## Overview of the Build and Packaging System

Cling uses CMake as its primary build system and offers a specialized Python-based tool called Cling Packaging Tool (CPT) for automating the build and packaging process. The build system supports multiple configurations:

- Building as a standalone project against installed LLVM/Clang
- Building as part of LLVM (e.g., as a Clang tool)
- Building as part of ROOT (where Cling serves as the C++ interpreter)

### Build System Architecture

```mermaid
flowchart TD
    User["User"] --> |"chooses"| BuildMethod["Build Method"]
    
    BuildMethod --> |"manual"| CMake["CMake Build"]
    BuildMethod --> |"automated"| CPT["Cling Packaging Tool (CPT)"]
    
    CMake --> CMakeConfig["cmake -D..."]
    CMakeConfig --> BuildTool["make/ninja/msbuild"]
    BuildTool --> Install["make install"]
    
    CPT --> FetchSource["Fetch Sources"]
    FetchSource --> AutoConfigure["Auto-Configure CMake"]
    AutoConfigure --> AutoBuild["Auto-Build"]
    AutoBuild --> Package["Create Package"]
    
    subgraph "Build Variants"
        Standalone["Standalone Build"]
        LLVM["As LLVM Component"]
        ROOT["As ROOT Component"]
    end
    
    CMakeConfig -.-> Standalone
    CMakeConfig -.-> LLVM
    CMakeConfig -.-> ROOT
    
    AutoConfigure -.-> Standalone
```

Sources: [CMakeLists.txt:12-127](), [tools/packaging/cpt.py:610-655]()

## Prerequisites

Before building Cling, ensure you have the following requirements installed:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| CMake       | 3.5 (Unix), 3.6.2 (Windows) | Required for all build methods |
| C++ Compiler| GCC 5+, Clang 3.9+, MSVC 2015+ | Must support C++17 |
| Python 3    | 3.5+ | Required for CPT and testing |
| Git         | Any recent version | Required for source fetching |
| LLVM/Clang  | Matching version | Either built from source or pre-installed |

Cling requires the NVPTX backend to be enabled in LLVM. This is mandatory for CUDA support in the interpreter.

Sources: [CMakeLists.txt:1-9](), [CMakeLists.txt:129-132](), [tools/packaging/cpt.py:948-973]()

## Building with CMake

This section explains how to build Cling manually using CMake.

### Standalone Build

When building Cling as a standalone project, you need to have LLVM and Clang installed or built separately:

```bash
mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/install/path /path/to/cling/source
cmake --build . --config Release
cmake --install .
```

Key CMake options:

| Option | Description |
|--------|-------------|
| CMAKE_BUILD_TYPE | Set to Release, Debug, RelWithDebInfo |
| LLVM_TARGETS_TO_BUILD | Must include "host;NVPTX" |
| CLING_CXX_HEADERS | Path to C++ standard library headers |
| CLING_CXX_PATH | Path to C++ compiler for runtime use |

Sources: [CMakeLists.txt:12-48](), [lib/Interpreter/CMakeLists.txt:117-242]()

### Building as Part of LLVM

To build Cling as a Clang tool within LLVM:

1. Clone the LLVM project
2. Place Cling in the `clang/tools` directory
3. Build LLVM with Cling enabled

```bash
git clone https://github.com/llvm/llvm-project.git
cd llvm-project/clang/tools
git clone https://github.com/root-project/cling.git
cd ../../..
mkdir build && cd build
cmake -DLLVM_ENABLE_PROJECTS=clang -DLLVM_TARGETS_TO_BUILD="host;NVPTX" ../llvm
cmake --build .
```

Sources: [CMakeLists.txt:104-127]()

## Cling Packaging Tool (CPT)

The Cling Packaging Tool automates the build and packaging process for Cling. It can fetch the required source code, configure and build Cling, and create distribution packages.

### CPT Architecture

```mermaid
flowchart TD
    CPT["cpt.py"] --> CheckReq["Check Requirements"]
    CheckReq --> FetchSrc["Fetch Source Code"]
    FetchSrc --> Configure["Configure Build"]
    Configure --> Compile["Compile"]
    Compile --> Install["Install to Temporary Prefix"]
    Install --> Filter["Filter Distribution Files"]
    Filter --> CreatePkg["Create Package"]
    
    subgraph "Package Types"
        Tarball["tar.bz2"]
        Deb["Debian (.deb)"]
        Windows["Windows Installer"]
        MacOS["macOS Package (.dmg)"]
    end
    
    CreatePkg --> Tarball
    CreatePkg --> Deb
    CreatePkg --> Windows
    CreatePkg --> MacOS
```

Sources: [tools/packaging/cpt.py:201-281](), [tools/packaging/cpt.py:610-655](), [tools/packaging/cpt.py:863-926]()

### Basic Usage

To build and package Cling using CPT:

```bash
cd tools/packaging
python3 cpt.py --current-dev=tar
```

This will build the current development version and create a tarball.

### Common Options

| Option | Description |
|--------|-------------|
| --current-dev=FORMAT | Build current dev version (FORMAT: tar, deb, nsis, dmg) |
| --last-stable=FORMAT | Build last stable version |
| --tarball-tag=TAG | Build specific tag |
| --with-workdir=DIR | Specify working directory |
| --with-cmake-flags=FLAGS | Pass flags to CMake |
| --with-llvm-binary | Use pre-built LLVM binaries |
| --with-llvm-tar | Download and use LLVM tarball |

Sources: [tools/packaging/cpt.py:142-198](), [.travis.yml:145-167]()

## Platform-Specific Considerations

### Linux

On Linux, Cling can be built with GCC or Clang. The CPT script can create Debian packages for easy installation on Debian-based distributions.

```bash
# Build with GCC on Linux
CXX=g++ CC=gcc python3 cpt.py --current-dev=tar

# Create a Debian package
python3 cpt.py --current-dev=deb
```

Debian-specific build processes handle dependencies and create appropriate package metadata.

Sources: [tools/packaging/cpt.py:947-985](), [.github/workflows/ci.yml:52-64]()

### macOS

On macOS, Cling can be built with Apple Clang or GCC installed via Homebrew/MacPorts:

```bash
# Build with Apple Clang
python3 cpt.py --current-dev=tar

# Create a DMG package
python3 cpt.py --current-dev=dmg
```

MacOS builds handle SDK path detection and set appropriate deployment target flags.

Sources: [tools/packaging/cpt.py:252-327](), [lib/Interpreter/CMakeLists.txt:298-310](), [.github/workflows/ci.yml:65-77]()

### Windows

Windows builds require Visual Studio or Ninja:

```batch
# Using Visual Studio generator
python cpt.py --current-dev=tar --with-cmake-flags="-G \"Visual Studio 16 2019\" -A x64"

# Using Ninja generator
python cpt.py --current-dev=tar --with-cmake-flags="-G Ninja"
```

Windows builds require special handling for symbol exports and runtime libraries.

Sources: [tools/driver/CMakeLists.txt:44-104](), [appveyor.yml:42-59]()

## Continuous Integration

Cling uses multiple CI systems to ensure it builds correctly across different platforms:

- **GitHub Actions**: Builds on Ubuntu, macOS with different compilers
- **Travis CI**: Additional Linux and macOS configurations
- **AppVeyor**: Windows builds with Visual Studio

CI configurations use CPT with various options to test different build configurations.

```mermaid
flowchart LR
    PR["Pull Request"] --> CI["CI Systems"]
    
    subgraph "CI Systems"
        GHA["GitHub Actions"]
        Travis["Travis CI"]
        AppVeyor["AppVeyor"]
    end
    
    subgraph "Platforms"
        Linux["Ubuntu 16.04-20.04"]
        MacOS["macOS 10.15+"]
        Windows["Windows/VS2015+"]
    end
    
    subgraph "Compilers"
        GCC["GCC 5-9"]
        Clang["Clang 3.9+"]
        MSVC["MSVC 2015+"]
    end
    
    GHA --> Linux
    GHA --> MacOS
    Travis --> Linux
    Travis --> MacOS
    AppVeyor --> Windows
    
    Linux --> GCC
    Linux --> Clang
    MacOS --> Clang
    MacOS --> GCC
    Windows --> MSVC
```

Sources: [.travis.yml:8-188](), [.github/workflows/ci.yml:1-106](), [appveyor.yml:1-71]()

## Creating Distribution Packages

CPT can create various types of distribution packages:

### Tarballs

```bash
python3 cpt.py --current-dev=tar
```

The resulting tarball contains the Cling interpreter, libraries, and headers according to the filter list in `dist-files.txt`.

Sources: [tools/packaging/cpt.py:863-871](), [tools/packaging/dist-files.txt:1-8]()

### Debian Packages

```bash
python3 cpt.py --current-dev=deb
```

Debian packages include appropriate metadata and dependencies for easy installation on Debian-based systems.

### Windows Installers

```bash
python cpt.py --current-dev=nsis
```

Windows installers are created using NSIS and include the necessary registry settings and file associations.

### macOS Packages

```bash
python3 cpt.py --current-dev=dmg
```

macOS packages are created as .dmg files and include the necessary framework structure.

## Building Cling as a Library

Cling can be built as a library for integration into other applications. The `libcling` target builds a shared or static library that can be linked by other applications.

```bash
cmake -DLIBCLING_BUILD_STATIC=ON  # Optional: build static library too
cmake --build . --target libcling
```

The built library includes all necessary Cling components:
- Interpreter
- MetaProcessor
- UserInterface
- Utils

The library's name is `libcling` on Windows and `cling` on other platforms.

Sources: [tools/libcling/CMakeLists.txt:1-108](), [tools/CMakeLists.txt:9-18]()

## CMake Integration for Consumers

Cling provides CMake configuration files so that other projects can easily find and use Cling as a dependency:

```cmake
find_package(cling REQUIRED)
target_link_libraries(your_target clingInterpreter)
```

The CMake modules are installed to `lib/cmake/cling/` and define the necessary targets and include paths.

An example project demonstrating how to use Cling as a library is provided in the `tools/demo` directory.

Sources: [cmake/modules/CMakeLists.txt:1-70](), [cmake/modules/ClingConfig.cmake.in:1-21](), [tools/demo/CMakeLists.txt:1-43](), [tools/demo/README.md:1-19]()

## Testing the Build

To run the Cling test suite after building:

```bash
cmake --build . --target check-cling
```

This runs a suite of tests to ensure Cling is functioning correctly. The tests are located in the `test` directory and are run using LLVM's lit testing framework.

Sources: [test/CMakeLists.txt:1-66](), [tools/packaging/cpt.py:785-860]()

---

# Page: Integration Guide

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/DynamicLibraryManager.h](include/cling/Interpreter/DynamicLibraryManager.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [include/cling/MetaProcessor/MetaProcessor.h](include/cling/MetaProcessor/MetaProcessor.h)
- [include/cling/Utils/Platform.h](include/cling/Utils/Platform.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/DynamicLibraryManager.cpp](lib/Interpreter/DynamicLibraryManager.cpp)
- [lib/Interpreter/DynamicLibraryManagerSymbol.cpp](lib/Interpreter/DynamicLibraryManagerSymbol.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)
- [lib/MetaProcessor/MetaParser.cpp](lib/MetaProcessor/MetaParser.cpp)
- [lib/MetaProcessor/MetaProcessor.cpp](lib/MetaProcessor/MetaProcessor.cpp)
- [lib/MetaProcessor/MetaSema.cpp](lib/MetaProcessor/MetaSema.cpp)
- [lib/UserInterface/UserInterface.cpp](lib/UserInterface/UserInterface.cpp)
- [lib/Utils/PlatformPosix.cpp](lib/Utils/PlatformPosix.cpp)
- [lib/Utils/PlatformWin.cpp](lib/Utils/PlatformWin.cpp)
- [tools/driver/cling.cpp](tools/driver/cling.cpp)

</details>



This document provides comprehensive guidance for developers who want to integrate the Cling C++ interpreter into their own applications. It covers build configuration, interface components, extension mechanisms, and common integration patterns. For information about extending Cling with plugins, see [Extension System](#5.1).

## 1. Building Cling as a Library

Cling can be built as a standalone shared or static library called `libcling` which can then be linked into your application. The library includes the core interpreter, metaprocessor, and utility components bundled together.

### 1.1 Build Configuration

To build `libcling` as a shared library:

```bash
cmake -DLIBCLING_BUILD_STATIC=OFF /path/to/cling/source
make libcling
```

To build as both static and shared libraries:

```bash
cmake -DLIBCLING_BUILD_STATIC=ON /path/to/cling/source
make libcling
```

The CMake system will produce a library named `libcling.so` on Linux, `libcling.dylib` on macOS, or `libcling.dll` on Windows.

Sources:
[tools/libcling/CMakeLists.txt:67-89]()

### 1.2 Required Dependencies

Cling depends on the following libraries which must be available when linking your application:

| Component | Description | Required by |
| --------- | ----------- | ----------- |
| LLVM Core | Core LLVM infrastructure | JIT compilation, optimization |
| Clang Frontend | C++ parsing infrastructure | Source code interpretation |
| libdl | Dynamic loading library | Library loading on Unix platforms |

Sources:
[tools/libcling/CMakeLists.txt:13-47]()
[lib/Interpreter/CMakeLists.txt:8-46]()

## 2. Integration Architecture

When integrating Cling, it's important to understand how the components fit together in the embedding application:

```mermaid
graph TD
    subgraph "Host Application"
        App["Application Code"]
        App --> |creates| Interp["cling::Interpreter"]
        App --> |optional| UI["cling::UserInterface"]
        App --> |optional| Callbacks["Custom InterpreterCallbacks"]
    end

    subgraph "Cling Library Components"
        Interp --> |uses| MetaProc["cling::MetaProcessor"]
        Interp --> |manages| DynLib["cling::DynamicLibraryManager"]
        Interp --> |uses| IncrParser["cling::IncrementalParser"]
        Interp --> |uses| IncrExec["cling::IncrementalExecutor"]
        IncrParser --> |uses| Transaction["cling::Transaction"]
        
        UI --> |operates on| MetaProc
        Callbacks --> |extends| Interp
    end

    subgraph "Clang/LLVM Infrastructure"
        Interp --> |creates| CI["clang::CompilerInstance"]
        IncrExec --> |runs| JIT["llvm::orc::JIT"]
    end

    style Interp fill:#ddd,stroke:#000
    style UI fill:#ddd,stroke:#000
    style Callbacks fill:#ddd,stroke:#000
    style MetaProc fill:#ddd,stroke:#000
```

Sources:
[lib/Interpreter/Interpreter.cpp]()
[lib/UserInterface/CMakeLists.txt:28-49]()

## 3. Basic Integration Steps

### 3.1 Including Headers

The primary headers needed for integration are:

```cpp
#include "cling/Interpreter/Interpreter.h"
#include "cling/Utils/Casting.h"

// If you need interactive features:
#include "cling/UserInterface/UserInterface.h"

// If you need callbacks:
#include "cling/Interpreter/InterpreterCallbacks.h"
```

### 3.2 Creating an Interpreter Instance

```cpp
// Create argc/argv with cling-specific options
int argc = 3;
const char* argv[] = {"my-app", "-std=c++17", "-I/path/to/includes"};

// Create interpreter instance
cling::Interpreter interpreter(argc, argv);

// Process C++ code
interpreter.process("#include <iostream>");
interpreter.process("std::cout << \"Hello from Cling!\" << std::endl;");
```

### 3.3 Working with Results

```cpp
// Execute code that returns a value
cling::Value result;
interpreter.process("40 + 2", &result);

// Access the result 
if (result.isValid()) {
    int value = cling::Value::castTo<int>(result);
    // Use value...
}
```

## 4. Extending Cling with Callbacks

One of the most powerful integration mechanisms is the `InterpreterCallbacks` system, which allows you to customize interpreter behavior.

```mermaid
classDiagram
    class InterpreterCallbacks {
        +Interpreter* m_Interpreter
        +bool m_IsRuntime
        +LookupObject(LookupResult&, Scope*) bool
        +TransactionCommitted(const Transaction&) void
        +LibraryLoaded(const void*, StringRef) void
        +SetIsRuntime(bool val) void
    }
    
    class CustomCallbacks {
        +HandleSpecialCase() bool
    }
    
    class MultiplexInterpreterCallbacks {
        +vector~unique_ptr~InterpreterCallbacks~~ m_Callbacks
        +addCallback(unique_ptr~InterpreterCallbacks~) void
    }
    
    InterpreterCallbacks <|-- CustomCallbacks
    InterpreterCallbacks <|-- MultiplexInterpreterCallbacks
    MultiplexInterpreterCallbacks o-- InterpreterCallbacks : contains
    
```

Sources:
[include/cling/Interpreter/InterpreterCallbacks.h:43-218]()
[lib/Interpreter/MultiplexInterpreterCallbacks.h:18-182]()

### 4.1 Creating Custom Callbacks

To implement custom interpreter behaviors, create a derived class of `InterpreterCallbacks`:

```cpp
class MyCallbacks : public cling::InterpreterCallbacks {
public:
    MyCallbacks(cling::Interpreter* interp) 
        : InterpreterCallbacks(interp, true, true) {}
        
    // Override callback methods
    bool LookupObject(clang::LookupResult& R, clang::Scope* S) override {
        // Custom symbol resolution logic
        return false; // Return true if handled
    }
    
    void TransactionCommitted(const cling::Transaction& T) override {
        // Do something after code is committed
    }
};
```

### 4.2 Registering Callbacks

Register your callbacks with the interpreter:

```cpp
// Create interpreter
cling::Interpreter interpreter(argc, argv);

// Create and register callbacks
std::unique_ptr<MyCallbacks> callbacks(new MyCallbacks(&interpreter));
interpreter.setCallbacks(std::move(callbacks));
```

### 4.3 Using Multiple Callbacks

For complex integration scenarios, use the `MultiplexInterpreterCallbacks` to combine multiple callback objects:

```cpp
// Create interpreter
cling::Interpreter interpreter(argc, argv);

// Create multiplexer
auto multiplexer = std::make_unique<cling::MultiplexInterpreterCallbacks>(&interpreter);

// Add specific callbacks
multiplexer->addCallback(std::make_unique<CallbacksTypeA>(&interpreter));
multiplexer->addCallback(std::make_unique<CallbacksTypeB>(&interpreter));

// Set multiplexer as the callbacks handler
interpreter.setCallbacks(std::move(multiplexer));
```

Sources:
[lib/Interpreter/MultiplexInterpreterCallbacks.h:23-27]()
[lib/Interpreter/InterpreterCallbacks.cpp:262-311]()

## 5. Thread Safety Considerations

When embedding Cling in a multi-threaded application, proper synchronization is essential. The `InterpreterCallbacks` interface provides methods for thread safety:

```cpp
class ThreadSafeCallbacks : public cling::InterpreterCallbacks {
private:
    std::mutex m_Mutex;
    
public:
    ThreadSafeCallbacks(cling::Interpreter* interp) 
        : InterpreterCallbacks(interp) {}
        
    void* EnteringUserCode() override {
        m_Mutex.unlock();
        return nullptr;
    }
    
    void ReturnedFromUserCode(void*) override {
        m_Mutex.lock();
    }
    
    void* LockCompilationDuringUserCodeExecution() override {
        m_Mutex.lock();
        return nullptr;
    }
    
    void UnlockCompilationDuringUserCodeExecution(void*) override {
        m_Mutex.unlock();
    }
};
```

Sources:
[include/cling/Interpreter/InterpreterCallbacks.h:166-212]()

## 6. Common Integration Patterns

### 6.1 Simple Embedding

For basic integration with minimal customization:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Interpreter"]
    B --> C["Process Startup Scripts"]
    C --> D["Execute User Code"]
    D --> E["Process Results"]
    E --> |"More code?"| D
    E --> |"Done"| F["Cleanup"]
```

### 6.2 Interactive Application

For integrating with a REPL-like interface:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Interpreter"]
    B --> C["Create UserInterface"]
    C --> D["Run Input Loop"]
    D --> E["Get User Input"]
    E --> F["Process Input"]
    F --> |"Valid Input"| G["Execute Code"]
    F --> |"Invalid Input"| E
    G --> |"Continue"| E
    G --> |"Exit Command"| H["Cleanup"]
```

### 6.3 Custom Symbol Resolution

For applications that need to expose internal objects to the interpreter:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Custom Callbacks"]
    B --> C["Create Interpreter"]
    C --> D["Register Callbacks"]
    D --> E["Execute Code with References to App Objects"]
    E --> F["Callback.LookupObject resolves symbols"]
    F --> G["Process continues with resolved symbols"]
```

Sources:
[lib/Interpreter/InterpreterCallbacks.cpp:409-511]()

## 7. Advanced Usage Examples

### 7.1 Exposing Application Objects

To expose application objects to be used in interpreted code:

```cpp
// In your application
MyClass* appObject = new MyClass();

// Register the pointer with the interpreter
interpreter.process("MyClass* obj;");
interpreter.getRuntime().setValueNoAlloc("obj", appObject);

// Now interpreted code can use 'obj'
interpreter.process("obj->someMethod();");
```

### 7.2 Custom Lookup Callbacks

To resolve symbols that would normally be undefined:

```cpp
class MyResolver : public cling::InterpreterCallbacks {
public:
    MyResolver(cling::Interpreter* interp) : InterpreterCallbacks(interp) {}
    
    bool LookupObject(clang::LookupResult& R, clang::Scope* S) override {
        // Get the identifier being looked up
        clang::DeclarationName Name = R.getLookupName();
        
        // Check if it's a symbol we want to handle
        if (Name.isIdentifier()) {
            std::string NameStr = Name.getAsIdentifierInfo()->getName().str();
            
            if (NameStr == "AppObject") {
                // Find the proper declaration for AppObject
                // Add it to the lookup result
                // Return true to indicate we handled it
                return true;
            }
        }
        
        // Not handled by us
        return false;
    }
};
```

Sources:
[lib/Interpreter/InterpreterCallbacks.cpp:334-347]()

## 8. Common Issues and Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Symbol resolution failures | Missing include paths | Add include directories via interpreter arguments |
| Linker errors | Missing library dependencies | Ensure all required libraries are linked |
| Memory leaks | Improper cleanup of interpreter-created objects | Use RAII patterns or manual cleanup |
| Thread deadlocks | Improper synchronization | Implement proper thread-safety callbacks |

Sources:
[lib/Interpreter/CMakeLists.txt:116-242]()

---

By following this integration guide, you should be able to successfully embed the Cling C++ interpreter into your application, customize its behavior through callbacks, and safely interact with interpreted code. For more information about specific API details, refer to the header files in the Cling source code.