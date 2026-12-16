<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 3 Compiler Core · fetched 2026-11-17 -->

# Compiler Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [codon/compiler/compiler.cpp](codon/compiler/compiler.cpp)
- [codon/compiler/compiler.h](codon/compiler/compiler.h)
- [codon/dsl/dsl.h](codon/dsl/dsl.h)
- [codon/dsl/plugins.cpp](codon/dsl/plugins.cpp)
- [codon/dsl/plugins.h](codon/dsl/plugins.h)
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



## Purpose and Scope

This page introduces the `Compiler` class, which serves as the central orchestrator of the Codon compilation process. The `Compiler` class integrates all major compilation components—frontend parsing and type checking, IR generation and optimization, and backend code generation—into a cohesive pipeline. This page provides an overview of the `Compiler` class architecture, its key components, and how it coordinates the compilation flow.

For detailed information about the `Compiler` class API and methods, see [Compiler Class and Entry Points](#3.1). For information about extending the compiler with plugins, see [Plugin System](#3.2). For details on individual pipeline stages, see [Compiler Frontend](#4), [Compiler Middle-end](#5), and [Compiler Backend](#6).

## Architecture Overview

The `Compiler` class acts as a facade that manages five core subsystems:

```mermaid
graph TB
    Compiler["Compiler<br/>(codon/compiler/compiler.h)"]
    
    subgraph "Managed Components"
        PLM["PluginManager<br/>(plm)"]
        Cache["ast::Cache<br/>(cache)"]
        Module["ir::Module<br/>(module)"]
        PM["ir::transform::PassManager<br/>(pm)"]
        LLVM["ir::LLVMVisitor<br/>(llvisitor)"]
    end
    
    subgraph "Compilation Pipeline"
        Parse["parseFile()<br/>parseCode()"]
        TypeCheck["TypecheckVisitor::apply()"]
        Translate["TranslateVisitor::apply()"]
        Optimize["PassManager::run()"]
        CodeGen["LLVMVisitor::visit()"]
    end
    
    Compiler --> PLM
    Compiler --> Cache
    Compiler --> Module
    Compiler --> PM
    Compiler --> LLVM
    
    Parse --> TypeCheck
    TypeCheck --> Translate
    Translate --> Optimize
    Optimize --> CodeGen
    
    Compiler -.orchestrates.-> Parse
    Cache -.used by.-> TypeCheck
    Module -.populated by.-> Translate
    PM -.optimizes.-> Module
    LLVM -.lowers.-> Module
```

**Sources:** [codon/compiler/compiler.h:19-81](), [codon/compiler/compiler.cpp:32-51]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `plm` | `PluginManager` | Loads and manages DSL plugins |
| `cache` | `ast::Cache` | Stores type context, function realizations, imports |
| `module` | `ir::Module` | Contains Codon IR (functions, types, globals) |
| `pm` | `ir::transform::PassManager` | Runs IR optimization passes |
| `llvisitor` | `ir::LLVMVisitor` | Generates LLVM IR from Codon IR |

**Sources:** [codon/compiler/compiler.h:27-39](), [codon/compiler/compiler.cpp:32-51]()

## Compilation Modes

The `Compiler` supports three compilation modes that determine optimization levels and pass selection:

```mermaid
graph LR
    subgraph "Compiler::Mode"
        DEBUG["DEBUG<br/>No optimizations<br/>Debug info enabled"]
        RELEASE["RELEASE<br/>Full optimizations<br/>Debug info disabled"]
        JIT["JIT<br/>Fast compilation<br/>Dynamic execution"]
    end
    
    subgraph "PassManager Initialization"
        DEBUG --> PMDebug["PassManager::Init::DEBUG<br/>(or RELEASE if isTest)"]
        RELEASE --> PMRelease["PassManager::Init::RELEASE"]
        JIT --> PMJIT["PassManager::Init::JIT"]
    end
    
    PMDebug --> Passes1["Basic passes only"]
    PMRelease --> Passes2["Full optimization passes"]
    PMJIT --> Passes3["Minimal passes<br/>for fast compilation"]
```

**Sources:** [codon/compiler/compiler.h:21-25](), [codon/compiler/compiler.cpp:16-30]()

The mode affects:
- Whether debug symbols are generated (`db.debug` in `LLVMVisitor`)
- Which optimization passes are registered in the `PassManager`
- LLVM optimization level (-O0, -O2, -O3)

## Compilation Flow

The `Compiler` orchestrates a multi-stage compilation pipeline:

```mermaid
sequenceDiagram
    participant App as Application<br/>(main.cpp)
    participant C as Compiler
    participant P as Parser/Typechecker
    participant M as Module (IR)
    participant PM as PassManager
    participant L as LLVMVisitor
    
    App->>C: new Compiler(argv0, mode)
    Note over C: Initialize components:<br/>Cache, Module, PassManager,<br/>LLVMVisitor, PluginManager
    
    App->>C: load(plugin)
    C->>C: plm->load(plugin)
    Note over C: Register custom keywords,<br/>IR passes, stdlib paths
    
    App->>C: parseFile(file) / parseCode(code)
    C->>P: ast::parseFile() / ast::parseCode()
    P-->>C: AST nodes
    C->>P: TypecheckVisitor::apply()
    Note over P: Iterative type inference<br/>up to MAX_TYPECHECK_ITER
    P-->>C: Typed AST
    C->>M: TranslateVisitor::apply()
    Note over M: AST -> IR translation
    
    App->>C: compile()
    C->>PM: pm->run(module)
    Note over PM: Execute optimization passes<br/>in dependency order
    PM-->>C: Optimized IR
    C->>L: llvisitor->visit(module)
    Note over L: IR -> LLVM IR lowering
    L-->>C: LLVM Module
    
    App->>L: writeToExecutable() /<br/>writeToObjectFile() / etc.
    Note over L: Emit final output
```

**Sources:** [codon/compiler/compiler.cpp:79-163](), [codon/app/main.cpp:161-252]()

### Key Methods

#### Parsing Phase

- **`parseFile(file, testFlags, defines)`** - Parses a Codon source file
  - Calls `ast::parseFile()` to generate AST
  - Invokes `TypecheckVisitor::apply()` for type inference
  - Calls `TranslateVisitor::apply()` to generate IR
  - Returns `llvm::Error` on failure

- **`parseCode(file, code, startLine, testFlags, defines)`** - Parses Codon code from a string
  - Similar to `parseFile()` but takes code directly
  - Used by JIT compilation and REPL

**Sources:** [codon/compiler/compiler.cpp:79-143]()

#### Compilation Phase

- **`compile()`** - Executes the IR optimization and LLVM code generation
  - Runs `pm->run(module.get())` to optimize IR
  - Calls `llvisitor->visit(module.get())` to generate LLVM IR
  - Returns `llvm::Error` on failure

**Sources:** [codon/compiler/compiler.cpp:145-163]()

## Component Integration

### Cache Integration

The `ast::Cache` object stores type context and manages the abstract syntax tree traversal state:

```mermaid
graph TB
    Compiler["Compiler"]
    Cache["ast::Cache"]
    
    subgraph "Cache Contents"
        TypeCtx["Type Context<br/>Scoped bindings"]
        Funcs["Function Registry<br/>Overloads & realizations"]
        Classes["Class Registry<br/>Types & MRO"]
        Imports["Import Cache"]
        CustomKW["Custom Keywords<br/>from plugins"]
    end
    
    Compiler -->|"cache.get()"| Cache
    Cache --> TypeCtx
    Cache --> Funcs
    Cache --> Classes
    Cache --> Imports
    Cache --> CustomKW
    
    TypeCheck["TypecheckVisitor"] -.uses.-> Cache
    Translate["TranslateVisitor"] -.uses.-> Cache
    
    Cache -->|"cache->module"| Module["ir::Module"]
    Cache -->|"cache->compiler"| Compiler
```

**Sources:** [codon/compiler/compiler.cpp:43-46]()

### Module Integration

The `ir::Module` serves as the container for Codon IR:

```mermaid
graph LR
    subgraph "ir::Module"
        Funcs["Functions<br/>(BodiedFunc, ExternalFunc)"]
        Vars["Global Variables"]
        Types["Type Definitions"]
        SrcInfo["Source Information"]
    end
    
    Translate["TranslateVisitor"] -->|populates| Funcs
    Translate -->|populates| Vars
    Translate -->|populates| Types
    
    PM["PassManager"] -->|transforms| Funcs
    LLVMVis["LLVMVisitor"] -->|lowers| Funcs
    LLVMVis -->|lowers| Vars
```

**Sources:** [codon/compiler/compiler.cpp:39-47]()

### PassManager Integration

The `PassManager` runs optimization passes on the IR:

```mermaid
graph TB
    Compiler["Compiler(mode, disabledPasses)"]
    
    PM["PassManager<br/>(Init mode)"]
    
    subgraph "Pass Registration"
        Init["registerStandardPasses()"]
        Custom["Plugin IR passes"]
    end
    
    subgraph "Pass Execution"
        Order["Execution Order<br/>(dependency sorted)"]
        Analyses["Analysis Results<br/>(cached)"]
        Invalidation["Invalidation Tracking"]
    end
    
    Compiler -->|"pm.get()"| PM
    PM --> Init
    PM --> Custom
    
    Init --> Order
    Custom --> Order
    
    Order --> Analyses
    Analyses --> Invalidation
    
    PM -->|"run(module)"| Module["ir::Module"]
```

**Sources:** [codon/compiler/compiler.cpp:40-41](), [codon/cir/transform/manager.h:20-191]()

### LLVMVisitor Integration

The `LLVMVisitor` performs the final lowering to LLVM IR:

```mermaid
graph TB
    Compiler["Compiler"]
    LLVM["LLVMVisitor"]
    
    subgraph "LLVMVisitor Configuration"
        Debug["setDebug(debug)"]
        PluginMgr["setPluginManager(plm)"]
        Standalone["setStandalone()"]
    end
    
    subgraph "LLVMVisitor Outputs"
        Exec["writeToExecutable()"]
        Obj["writeToObjectFile()"]
        BC["writeToBitcodeFile()"]
        LL["writeToLLFile()"]
        PyExt["writeToPythonExtension()"]
    end
    
    Compiler -->|"llvisitor.get()"| LLVM
    
    Compiler --> Debug
    Compiler --> PluginMgr
    
    LLVM --> Exec
    LLVM --> Obj
    LLVM --> BC
    LLVM --> LL
    LLVM --> PyExt
```

**Sources:** [codon/compiler/compiler.cpp:48-49](), [codon/cir/llvm/llvisitor.h:259-388]()

## Plugin Integration

Plugins extend the compiler through the `PluginManager`:

```mermaid
graph TB
    App["Application"]
    Compiler["Compiler"]
    PLM["PluginManager"]
    
    App -->|"compiler->load(path)"| Compiler
    Compiler -->|"plm->load(path)"| PLM
    
    subgraph "Plugin Loading"
        TOML["plugin.toml<br/>Metadata"]
        SO["libplugin.so<br/>DSL implementation"]
        Stdlib["stdlib_ext/<br/>Codon library code"]
    end
    
    PLM --> TOML
    PLM --> SO
    PLM --> Stdlib
    
    subgraph "Plugin Integration Points"
        Keywords["Custom Keywords<br/>(cache->customExprStmts,<br/>customBlockStmts)"]
        IRPasses["IR Passes<br/>(pm->addIRPasses())"]
        StdlibPath["Stdlib Search Path<br/>(cache->fs->add_search_path())"]
    end
    
    SO --> Keywords
    SO --> IRPasses
    Stdlib --> StdlibPath
    
    Keywords -.registered in.-> Cache["ast::Cache"]
    IRPasses -.registered in.-> PM["PassManager"]
```

**Sources:** [codon/compiler/compiler.cpp:52-72](), [codon/dsl/plugins.cpp:24-128]()

The `load()` method:
1. Calls `plm->load(plugin)` to load the plugin's shared library
2. Extracts plugin metadata from `plugin.toml`
3. Registers custom keywords in `cache->customExprStmts` and `cache->customBlockStmts`
4. Calls `dsl->addIRPasses(pm.get(), debug)` to register IR passes
5. Adds plugin stdlib path to `cache->fs` search paths

## Usage Patterns

### Command-Line Tool

The main Codon executable uses the `Compiler` in three primary modes:

```mermaid
graph LR
    subgraph "codon run"
        Run1["Compiler(argv0, mode)"]
        Run2["parseFile(file)"]
        Run3["compile()"]
        Run4["llvisitor->run(args, libs)"]
        
        Run1 --> Run2 --> Run3 --> Run4
    end
    
    subgraph "codon build"
        Build1["Compiler(argv0, mode)"]
        Build2["parseFile(file)"]
        Build3["compile()"]
        Build4["llvisitor->writeToExecutable()<br/>or writeToObjectFile()<br/>or writeToBitcodeFile()"]
        
        Build1 --> Build2 --> Build3 --> Build4
    end
    
    subgraph "codon doc"
        Doc1["Compiler(argv0)"]
        Doc2["docgen(files)"]
        
        Doc1 --> Doc2
    end
```

**Sources:** [codon/app/main.cpp:254-267](), [codon/app/main.cpp:342-448](), [codon/app/main.cpp:114-159]()

### JIT Compilation

For JIT execution, the `jit::JIT` class wraps the `Compiler` with additional state management:

```mermaid
graph TB
    JIT["jit::JIT"]
    Compiler["Compiler<br/>(Mode::JIT)"]
    State["JITState<br/>(checkpoint/rollback)"]
    
    JIT --> Compiler
    JIT --> State
    
    Execute["execute(code)"]
    CheckPt["checkpoint()"]
    Rollback["rollback()"]
    
    JIT --> Execute
    Execute --> CheckPt
    Execute -.on error.-> Rollback
```

**Sources:** [codon/app/main.cpp:306-340]()

## Error Handling

The `Compiler` uses `llvm::Error` and `llvm::Expected<T>` for error propagation:

| Method | Return Type | Error Type |
|--------|-------------|------------|
| `load()` | `llvm::Error` | `error::PluginErrorInfo` |
| `parseFile()` | `llvm::Error` | `error::ParserErrorInfo` |
| `parseCode()` | `llvm::Error` | `error::ParserErrorInfo` |
| `compile()` | `llvm::Error` | (always succeeds) |
| `docgen()` | `llvm::Expected<std::string>` | `error::ParserErrorInfo` |

Errors are handled using `llvm::handleAllErrors()`:

```cpp
llvm::handleAllErrors(
    compiler->parseFile(input),
    [&failed](const codon::error::ParserErrorInfo &e) {
        display(e);
        failed = true;
    });
```

**Sources:** [codon/app/main.cpp:223-245](), [codon/compiler/error.h]()

## Compile-Time Configuration

The `Compiler` accepts compile-time definitions through the `defines` parameter:

```mermaid
graph LR
    CmdLine["-DN=16<br/>command-line flag"]
    DefMap["defines map<br/>{'N': '16'}"]
    Early["getEarlyDefines()<br/>{'__debug__': '0',<br/>'__py_numerics__': '0',<br/>...}"]
    
    CmdLine --> DefMap
    DefMap --> Parse["parseFile(file, testFlags, defines)"]
    Early --> Parse
    Parse --> TypeCheck["TypecheckVisitor::apply()<br/>(merges defines)"]
```

Early defines are automatically provided based on compilation mode:
- `__debug__` - "1" if debug mode, "0" otherwise
- `__py_numerics__` - "1" if Python numeric semantics enabled
- `__py_extension__` - "1" if compiling as Python extension
- `__apple__` - "1" on macOS, "0" otherwise

**Sources:** [codon/compiler/compiler.cpp:174-187](), [codon/app/main.cpp:195-212]()

---

