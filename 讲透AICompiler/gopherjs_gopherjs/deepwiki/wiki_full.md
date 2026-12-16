# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compiler/version_check.go](compiler/version_check.go)
- [doc/packages.md](doc/packages.md)

</details>



GopherJS is a compiler that translates Go code to pure JavaScript, enabling developers to write front-end web applications in Go. This page provides a comprehensive overview of the GopherJS system, explaining its purpose, architecture, and basic usage.

## Purpose and Scope

GopherJS allows you to write client-side web application code in Go, which then gets compiled to JavaScript that runs in any modern browser. This provides several benefits:

- Use Go's type system, tooling, and packages for front-end development
- Share code between server and client
- Leverage Go's concurrency model (goroutines and channels) in the browser

For details about the compiler's internals, see [Compiler Core](#2), and for runtime implementation specifics, see [Runtime System](#4).

Sources: [README.md:1-7]()

## System Architecture

GopherJS consists of several interconnected systems that work together to compile Go code to JavaScript and provide runtime support for Go features.

### High-Level System Components

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command-line Tool (tool.go)"]
        Docs["Documentation"]
    end

    subgraph "Core Compiler"
        CompilerEngine["Compiler Engine"]
        BuildSystem["Build System"]
        DCE["Dead Code Elimination"]
        ASTTranslation["AST Translation"]
        TypeChecking["Type Checking"]
    end

    subgraph "Runtime Support"
        Prelude["JavaScript Prelude"]
        JSInterop["js Package Interface"]
        GoRuntime["Go Runtime in JavaScript"]
        NativeImpl["Native Library Implementations"]
    end

    CLI --> BuildSystem
    BuildSystem --> CompilerEngine
    CompilerEngine --> ASTTranslation
    CompilerEngine --> TypeChecking
    CompilerEngine --> DCE
    CompilerEngine --> Prelude
    
    GoRuntime --> JSInterop
    NativeImpl --> GoRuntime
```

The GopherJS architecture consists of three main components:

1. **User Interface**: The command-line tool that provides the primary way to interact with GopherJS
2. **Core Compiler**: Transforms Go code into JavaScript through parsing, type checking, and translation
3. **Runtime Support**: Provides JavaScript implementations of Go's runtime features and standard library

Sources: [README.md:151-158]()

## Current Version and Compatibility

GopherJS 1.19.0-beta1 is compatible with Go 1.19.x. Using the correct Go version is important for compatibility, and GopherJS includes a version checking mechanism to ensure this.

```mermaid
graph LR
    Go119["Go 1.19.x"] --> GopherJS["GopherJS 1.19.0-beta1"]
    GopherJS --> JavaScript["JavaScript Output"]
    
    CheckVersion["CheckGoVersion()"] --> |"Verifies"| Go119
```

Key compatibility notes:
- GopherJS emulates a 32-bit environment
- `int`, `uint`, and `uintptr` have a precision of 32 bits
- 64-bit integer types (`int64` and `uint64`) are fully supported
- The environment is identified as `GOOS=js` and `GOARCH=ecmascript`
- Code can use these values in build constraints for platform-specific code

Sources: [compiler/version_check.go:14-19](), [README.md:155-157]()

## Compilation Process

GopherJS transforms Go source code into JavaScript through a multi-stage pipeline:

```mermaid
flowchart LR
    GoSource["Go Source Code"] --> ParseGo["Parse Go Code"]
    ParseGo --> TypeCheck["Type Checking"]
    TypeCheck --> Analyze["Analysis"]
    Analyze --> Simplify["AST Simplification"]
    Simplify --> Augment["AST Augmentation"]
    Augment --> CollectGeneric["Collect Generic Instances"]
    CollectGeneric --> TranslateExpr["Translate Expressions"]
    TranslateExpr --> TranslateStmt["Translate Statements"]
    TranslateStmt --> DCE["Dead Code Elimination"]
    DCE --> GenJS["Generate JavaScript"]
    GenJS --> Minify["Minify (optional)"]
    Minify --> JSOutput["JavaScript Output"]
```

This pipeline handles various aspects of translating Go code to JavaScript:

1. **Parsing and Type Checking**: Analyzes Go source code for correctness
2. **AST Processing**: Simplifies and augments the Abstract Syntax Tree (AST)
3. **Translation**: Converts Go expressions and statements to JavaScript
4. **Optimization**: Eliminates unused code and optionally minifies output

For more details on the compilation pipeline, see [Compilation Pipeline](#2.1).

Sources: [README.md:7-7]()

## Runtime System

GopherJS includes a JavaScript runtime that implements Go's runtime features, allowing Go code to run in browsers or Node.js environments.

```mermaid
graph TD
    subgraph "JavaScript Environment"
        JSRuntime["JavaScript Runtime"]
        Browser["Browser APIs"]
        NodeJS["Node.js APIs"]
    end
    
    subgraph "GopherJS Runtime Layer"
        GoRuntime["Go Runtime in JS"]
        Goroutines["Goroutine Emulation"]
        Channels["Channel Implementation"]
        TypeSystem["Go Type System in JS"]
        JSMapping["Go-JS Type Mapping"]
    end
    
    subgraph "User Code"
        CompiledCode["Compiled Go Code"]
        JSPackage["js Package"]
    end
    
    CompiledCode --> GoRuntime
    CompiledCode --> JSPackage
    JSPackage --> Browser
    JSPackage --> NodeJS
    
    GoRuntime --> Goroutines
    GoRuntime --> Channels
    GoRuntime --> TypeSystem
    GoRuntime --> JSMapping
    
    Goroutines --> JSRuntime
    Channels --> JSRuntime
    TypeSystem --> JSRuntime
    JSMapping --> JSRuntime
```

The runtime system handles:

1. **Goroutines**: JavaScript has no built-in concurrency, so GopherJS implements goroutines using a custom scheduler
2. **Type System**: Implements Go's type system in JavaScript
3. **JS Interoperability**: Provides mechanisms for Go code to interact with JavaScript

Sources: [README.md:166-184]()

### Goroutine Implementation

GopherJS implements Go's concurrency model in JavaScript, which lacks native concurrency support:

```mermaid
flowchart TD
    subgraph "Go Concurrency in JavaScript"
        Goroutine["Goroutine (function + state)"]
        Scheduler["Scheduler"]
        ReadyQueue["Ready Queue"]
        SleepingQueue["Sleeping Queue"]
        
        Channel["Channel Implementation"]
        SelectStmt["Select Statement"]
        
        BlockingOp{"Blocking Operation?"}
        
        Goroutine --> BlockingOp
        BlockingOp -->|"Yes"| UnwindStack["Unwind Stack"]
        UnwindStack --> SaveState["Save Goroutine State"]
        SaveState --> SleepingQueue
        BlockingOp -->|"No"| ContinueExec["Continue Execution"]
        
        Scheduler --> CheckReady["Check Ready Queue"]
        CheckReady --> |"Empty"| CheckSleeping["Check Sleeping Queue"]
        CheckReady --> |"Not Empty"| PickNext["Pick Next Goroutine"]
        CheckSleeping --> |"Has Unblocked"| MoveToReady["Move to Ready Queue"]
        MoveToReady --> PickNext
        PickNext --> RestoreState["Restore Goroutine State"]
        RestoreState --> ResumeExec["Resume Execution"]
        
        Channel --> Send["Send Operation"]
        Channel --> Receive["Receive Operation"]
        Send --> BlockingOp
        Receive --> BlockingOp
        
        SelectStmt --> Channel
    end
```

When a goroutine encounters a blocking operation (like waiting on a channel), GopherJS:
1. Unwinds the entire call stack
2. Saves the goroutine's state
3. Switches to another runnable goroutine
4. Later restores and resumes the blocked goroutine when it can proceed

This allows for concurrent programming patterns in a single-threaded JavaScript environment.

Sources: [README.md:166-184]()

## JavaScript Interoperability

GopherJS provides mechanisms for Go code to interact with JavaScript APIs through the `github.com/gopherjs/gopherjs/js` package.

```mermaid
graph TD
    subgraph "Go Types"
        BasicTypes["Basic Types (int, string, etc.)"]
        Structs["Struct Types"]
        Interfaces["Interface Types"]
        Slices["Slice Types"]
        Maps["Map Types"]
    end
    
    subgraph "JavaScript Types"
        JSNumber["Number"]
        JSString["String"]
        JSObject["Object"]
        JSArray["Array"]
        JSFunction["Function"]
    end
    
    subgraph "Conversion System"
        Externalize["$externalize (Go → JS)"]
        Internalize["$internalize (JS → Go)"]
        MakeWrapper["js.MakeWrapper"]
        JSObject["js.Object"]
    end
    
    BasicTypes <--> Externalize
    Structs <--> Externalize
    Interfaces <--> Externalize
    Slices <--> Externalize
    Maps <--> Externalize
    
    JSNumber <--> Internalize
    JSString <--> Internalize
    JSObject <--> Internalize
    JSArray <--> Internalize
    JSFunction <--> Internalize
    
    Externalize --> JSNumber
    Externalize --> JSString
    Externalize --> JSObject
    Externalize --> JSArray
    Externalize --> JSFunction
    
    Internalize --> BasicTypes
    Internalize --> Structs
    Internalize --> Interfaces
    Internalize --> Slices
    Internalize --> Maps
    
    Structs --> MakeWrapper
    MakeWrapper --> JSObject
```

Example of accessing JavaScript DOM APIs from Go:

```go
// JavaScript: document.write("Hello world!");
js.Global.Get("document").Call("write", "Hello world!")
```

Example of exposing Go functions to JavaScript:

```go
js.Global.Set("pet", map[string]interface{}{
    "New": New,
})
```

For more details on JavaScript interoperability, see [JavaScript Interoperability](#4.3).

Sources: [README.md:101-147]()

## Installation and Usage

### Installation

Install GopherJS using `go install`:

```
go install github.com/gopherjs/gopherjs@v1.19.0-beta1
```

If your local Go distribution is newer than Go 1.19, set the `GOPHERJS_GOROOT` environment variable:

```
go install golang.org/dl/go1.19.13@latest
go1.19.13 download
export GOPHERJS_GOROOT="$(go1.19.13 env GOROOT)"
```

Sources: [README.md:34-50](), [compiler/version_check.go:14-19]()

### Basic Usage

GopherJS provides several commands similar to the standard Go tool:

```mermaid
flowchart TD
    CLI["gopherjs CLI"]
    
    CLI --> Build["build command"]
    CLI --> Install["install command"]
    CLI --> Run["run command"]
    CLI --> Test["test command"]
    CLI --> Serve["serve command"]
    CLI --> Get["get command"]
    CLI --> Version["version command"]
    
    Build --> BuildProject["Build Project"]
    BuildProject --> PrepareAllSources["Prepare Sources"]
    PrepareAllSources --> ParseFiles["Parse Files"]
    ParseFiles --> AugmentFiles["Augment Files"]
    AugmentFiles --> Compile["Compile"]
    Compile --> WriteOutput["Write JS Output"]
    
    Run --> BuildFiles["Build Files"]
    Run --> ExecuteNodeJS["Execute with Node.js"]
    
    Serve --> HTTPServer["HTTP Server"]
    HTTPServer --> OnDemandCompile["On-demand Compilation"]
```

Common commands:
- `gopherjs build [package]` - Compile package to JavaScript
- `gopherjs install [package]` - Compile package and move to GOPATH/bin
- `gopherjs run [file]` - Compile and run Go file with Node.js
- `gopherjs test [package]` - Test package using Node.js
- `gopherjs serve` - Start HTTP server with on-demand compilation

Sources: [README.md:51-72]()

## Supported Go Packages

GopherJS supports most of the Go standard library, with some packages having partial or no support. Here's a summary of key package support:

| Category | Fully Supported | Partially Supported | Not Supported |
|----------|-----------------|---------------------|---------------|
| Core | builtin, bytes, context, errors, fmt, io, reflect, sort, strconv, strings, sync, time | runtime | plugin, unsafe |
| Data Structures | container/*, encoding/*, compress/* | - | - |
| Concurrency | sync/atomic | - | - |
| Networking | net/url, net/textproto | net, net/http, net/rpc | crypto/tls |
| File System | path, path/filepath | os (Node.js only) | - |
| Testing | testing/iotest, testing/fstest, testing/quick | testing | - |
| Security | crypto/* (except tls) | - | - |

For the complete list, see [Go Package Support](#5).

Sources: [doc/packages.md:1-167]()

## Performance Considerations

To optimize the performance of GopherJS-compiled code:

1. Use the `-m` command line flag to generate minified code
2. Apply gzip compression for serving JavaScript files
3. Use `int` instead of specific-sized integer types
4. Use `float64` instead of `float32`

Sources: [README.md:84-90]()

---

# Page: Compiler Core

# Compiler Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/compiler_test.go](compiler/compiler_test.go)
- [compiler/expressions.go](compiler/expressions.go)
- [compiler/internal/symbol/symbol.go](compiler/internal/symbol/symbol.go)
- [compiler/linkname/linkname.go](compiler/linkname/linkname.go)
- [compiler/linkname/linkname_test.go](compiler/linkname/linkname_test.go)
- [compiler/package.go](compiler/package.go)
- [compiler/sources/sources.go](compiler/sources/sources.go)
- [compiler/statements.go](compiler/statements.go)
- [compiler/utils.go](compiler/utils.go)
- [internal/errorList/errorList.go](internal/errorList/errorList.go)

</details>



This document provides a high-level overview of the GopherJS compiler core architecture, which is responsible for translating Go code into JavaScript. The compiler core sits at the heart of the GopherJS system, handling the transformation of Go source code through various stages until it produces executable JavaScript.

For information about the build system that manages package loading and dependency resolution, see [Build System](#3). For details about the runtime system that supports the compiled Go code, see [Runtime System](#4).

## Compiler Architecture Overview

The GopherJS compiler transforms Go source code into JavaScript through a multi-stage process. At its core, it maintains separate contexts for packages and functions, and processes Go code at both the expression and statement level.

```mermaid
flowchart TD
    subgraph "Input"
        GoSources["Go Source Files"]
    end

    subgraph "Compiler Core"
        Prep["PrepareAllSources\nParsing & Analysis"]
        Comp["Compile\nTranslation"]
        
        subgraph "Translation Components"
            ExpTrans["Expression Translation"]
            StmtTrans["Statement Translation"]
            TypeTrans["Type Translation"]
            DCE["Dead Code Elimination"]
        end
    end

    subgraph "Output"
        JSOutput["JavaScript Output"]
    end

    GoSources --> Prep
    Prep --> Comp
    
    Comp --> ExpTrans
    Comp --> StmtTrans
    Comp --> TypeTrans
    Comp --> DCE
    
    ExpTrans --> JSOutput
    StmtTrans --> JSOutput
    TypeTrans --> JSOutput
    DCE --> JSOutput
```

Sources: [compiler/package.go:153-225](), [compiler/expressions.go:36-831](), [compiler/statements.go:18-834]()

## Core Data Structures

The compiler uses several primary data structures to maintain state and context during compilation:

### Package and Function Contexts

```mermaid
classDiagram
    class pkgContext {
        +Info: analysis.Info
        +Collector: dce.Collector
        +additionalSelections: map
        +typesCtx: *types.Context
        +typeNames: typesutil.TypeNames
        +pkgVars: map[string]string
        +anonTypes: []*types.TypeName
        +escapingVars: map[*types.Var]bool
        +fileSet: *token.FileSet
        +errList: errorList.ErrorList
        +instanceSet: *typeparams.PackageInstanceSets
    }
    
    class funcContext {
        +FuncInfo: *analysis.FuncInfo
        +instance: typeparams.Instance
        +funcRef: string
        +pkgCtx: *pkgContext
        +parent: *funcContext
        +sig: *typesutil.Signature
        +allVars: map[string]int
        +localVars: []string
        +flowDatas: map[*types.Label]*flowData
        +output: []byte
        +objectNames: map[types.Object]string
    }
    
    pkgContext <-- funcContext : contains
    funcContext <-- funcContext : parent-child 
```

- **pkgContext**: Maintains compiler context for a specific package including type information, dependencies, and the package's environment.
- **funcContext**: Represents a lexical scope for generated JavaScript code, maintaining information about a function's variables, flow control, and generated code.

Sources: [compiler/package.go:20-47](), [compiler/package.go:49-117]()

### Archive Structure

The resulting output of compilation is an `Archive` containing the JavaScript representation of the Go package:

```mermaid
classDiagram
    class Archive {
        +ImportPath: string
        +Name: string
        +Imports: []string
        +Package: *types.Package
        +Declarations: []*Decl
        +FileSet: *token.FileSet
        +Minified: bool
        +GoLinknames: []linkname.GoLinkname
    }
```

Sources: [compiler/package.go:215-224]()

## Compilation Process

The compilation process involves several key phases:

### 1. Source Preparation

Before translation begins, the compiler prepares all source files:

```mermaid
flowchart TD
    Start(["Start"]) --> Sort["Sort Files\nEnsure Reproducible Order"]
    Sort --> TypeCheck["Type Checking\nGo Source Files"]
    TypeCheck --> GLN["Parse Go Linknames\nCompiler Directives"]
    GLN --> Simplify["Simplify AST\nReduce Complexity"]
    Simplify --> Collect["Collect Generic Instances\nResolve Type Parameters"]
    Collect --> Analyze["Static Analysis\nBlocking & Escaping"]
    Analyze --> Propagate["Propagate Analysis\nAcross Packages"]
    Propagate --> Ready(["Ready for Compilation"])
```

Sources: [compiler/package.go:227-283](), [compiler/sources/sources.go:66-194]()

### 2. Translation Process

The main `Compile` function orchestrates the translation of Go code to JavaScript:

```mermaid
flowchart TD
    Start(["Start Compilation"]) --> Root["Create Root Context"]
    Root --> ImportDecls["Process Import Declarations"]
    ImportDecls --> TopLevel["Identify Top-Level Objects\nVars, Functions, Types"]
    TopLevel --> VarDecls["Translate Variable Declarations"]
    VarDecls --> FuncDecls["Translate Function Declarations"]
    FuncDecls --> TypeDecls["Translate Named Type Declarations"]
    TypeDecls --> AnonTypeDecls["Translate Anonymous Types"]
    AnonTypeDecls --> Combine["Combine All Declarations"]
    Combine --> Archive["Generate JavaScript Archive"]
    Archive --> End(["End Compilation"])
```

Sources: [compiler/package.go:153-225]()

## Expression Translation

Expression translation is a critical part of the compiler, responsible for converting Go expressions to their JavaScript equivalents. This is handled by the `translateExpr` function.

```mermaid
flowchart TD
    subgraph "Expression Types"
        Literals["Literals\nStrings, Numbers, etc."]
        Identifiers["Identifiers\nVariables, Constants"]
        Operators["Operators\n+, -, *, /, etc."]
        FuncCalls["Function Calls"]
        Selectors["Selectors\nField Access"]
        Indexing["Indexing\nArrays, Slices, Maps"]
        TypeAssert["Type Assertions"]
        ComposLit["Composite Literals"]
    end

    Input["Go Expression"] --> Analyze["Analyze Expression Type"]
    Analyze --> Const{"Is Constant?"}
    
    Const -->|Yes| ConstVal["Translate Constant Value"]
    Const -->|No| ExprType["Determine Expression Type"]
    
    ExprType --> Literals
    ExprType --> Identifiers
    ExprType --> Operators
    ExprType --> FuncCalls
    ExprType --> Selectors
    ExprType --> Indexing
    ExprType --> TypeAssert
    ExprType --> ComposLit
    
    Literals --> GenerateJS["Generate JavaScript Expression"]
    Identifiers --> GenerateJS
    Operators --> GenerateJS
    FuncCalls --> GenerateJS
    Selectors --> GenerateJS
    Indexing --> GenerateJS
    TypeAssert --> GenerateJS
    ComposLit --> GenerateJS
    ConstVal --> GenerateJS
```

Sources: [compiler/expressions.go:36-831]()

## Statement Translation

The `translateStmt` function handles conversion of Go statements to JavaScript:

```mermaid
flowchart TD
    subgraph "Statement Types"
        Block["Block Statements"]
        If["If Statements"]
        Switch["Switch Statements"]
        For["For Statements"]
        Range["Range Statements"]
        Return["Return Statements"]
        Defer["Defer Statements"]
        Go["Go Statements"]
        Assign["Assignment Statements"]
        Decl["Declaration Statements"]
        Send["Channel Send"]
        Select["Select Statements"]
    end

    Input["Go Statement"] --> Filter["Apply Statement Filters"]
    Filter --> Pos["Record Source Position"]
    
    Pos --> StmtType["Determine Statement Type"]
    
    StmtType --> Block
    StmtType --> If
    StmtType --> Switch
    StmtType --> For
    StmtType --> Range
    StmtType --> Return
    StmtType --> Defer
    StmtType --> Go
    StmtType --> Assign
    StmtType --> Decl
    StmtType --> Send
    StmtType --> Select
    
    Block --> Emit["Emit JavaScript Code"]
    If --> Emit
    Switch --> Emit
    For --> Emit
    Range --> Emit
    Return --> Emit
    Defer --> Emit
    Go --> Emit
    Assign --> Emit
    Decl --> Emit
    Send --> Emit
    Select --> Emit
```

Sources: [compiler/statements.go:18-547]()

## Dead Code Elimination

Dead code elimination (DCE) is a key optimization step in the compiler. It identifies and removes code that is never executed, reducing the size of the generated JavaScript.

```mermaid
flowchart TD
    Start(["Start DCE"]) --> Collect["Collect Program Dependencies"]
    Collect --> MarkRoot["Mark Root Functions\nmain(), init()"]
    MarkRoot --> Traverse["Traverse Dependency Graph"]
    Traverse --> Remove["Remove Unused Code"]
    Remove --> End(["End DCE"])
```

Sources: [compiler/package.go:173-199]()

## Type System and Generic Support

The compiler includes robust support for Go's type system, including generics (type parameters):

```mermaid
flowchart TD
    subgraph "Type Handling"
        Basic["Basic Types\nint, string, etc."]
        Composite["Composite Types\nslice, map, etc."]
        Named["Named Types\nstructs, interfaces"]
        Generic["Generic Types\ntype parameters"]
    end
    
    Input["Go Type"] --> TypeName["Get JavaScript Type Name"]
    TypeName --> IsGeneric{"Has Type Parameters?"}
    
    IsGeneric -->|Yes| Instances["Collect Type Instances"]
    Instances --> Substitute["Substitute Type Parameters"]
    Substitute --> JSType["Generate JavaScript Type"]
    
    IsGeneric -->|No| JSType
    
    Basic --> JSType
    Composite --> JSType
    Named --> JSType
    Generic --> JSType
```

Sources: [compiler/utils.go:492-531](), [compiler/package.go:284-336]()

## Key Functions

The compiler core is built around several critical functions:

| Function | Description | File |
|----------|-------------|------|
| `Compile` | Main entry point for compiling a package | compiler/package.go |
| `PrepareAllSources` | Prepares sources for compilation | compiler/package.go |
| `translateExpr` | Translates Go expressions to JavaScript | compiler/expressions.go |
| `translateStmt` | Translates Go statements to JavaScript | compiler/statements.go |
| `typeName` | Returns JavaScript name for a Go type | compiler/utils.go |
| `objectName` | Returns JavaScript name for a Go object | compiler/utils.go |
| `translateCall` | Handles function call translation | compiler/expressions.go |
| `translateLoopingStmt` | Translates loop statements | compiler/statements.go |

Sources: [compiler/package.go:153-225](), [compiler/package.go:227-283](), [compiler/expressions.go:36-831](), [compiler/statements.go:18-547](), [compiler/utils.go:492-531](), [compiler/utils.go:411-440](), [compiler/expressions.go:833-849](), [compiler/statements.go:637-695]()

## Workflow Integration

The compiler core interacts with other components of the GopherJS system:

```mermaid
flowchart LR
    subgraph "Input"
        CLI["Command-line Interface"]
        GoFiles["Go Source Files"]
    end
    
    subgraph "Compiler Core"
        Prepare["Source Preparation"]
        Compile["Compilation"]
        Translate["Translation"]
    end
    
    subgraph "Output"
        Runtime["Runtime Environment"]
        JSFiles["JavaScript Files"]
    end
    
    CLI --> Prepare
    GoFiles --> Prepare
    
    Prepare --> Compile
    Compile --> Translate
    
    Translate --> Runtime
    Translate --> JSFiles
```

Sources: [compiler/package.go:153-225](), [compiler/package.go:227-283]()

## Error Handling

The compiler implements robust error handling to provide meaningful feedback:

```mermaid
flowchart TD
    Error["Error Detected"] -->|Panic Recovery| Classify{"Error Type?"}
    
    Classify -->|Compilation Error| Format["Format Error Message\nwith Source Position"]
    Classify -->|Import Error| FormatImport["Format Import Error"]
    Classify -->|Type Error| FormatType["Format Type Error"]
    
    Format --> Return["Return Error Message"]
    FormatImport --> Return
    FormatType --> Return
```

Sources: [compiler/package.go:158-172](), [compiler/statements.go:26-47](), [internal/errorList/errorList.go:12-68]()

The Compiler Core forms the foundation of GopherJS, enabling the translation of Go programs into JavaScript. It carefully handles the complexities of Go's type system, control flow mechanisms, and concurrency model, producing JavaScript code that faithfully represents the original Go program's behavior.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.go](build/build.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/expressions.go](compiler/expressions.go)
- [compiler/package.go](compiler/package.go)
- [compiler/statements.go](compiler/statements.go)
- [compiler/utils.go](compiler/utils.go)
- [tool.go](tool.go)

</details>



This document provides a detailed explanation of GopherJS's compilation pipeline, which transforms Go source code into JavaScript. Understanding this process is essential for contributors to the GopherJS project and for developers who need to troubleshoot compilation issues. For information about expression and statement translation, see [Expression Translation](#2.2) and [Statement Translation](#2.3). For details on dead code elimination, see [Dead Code Elimination](#2.4).

## Overview of the Compilation Process

GopherJS transforms Go programs into JavaScript through a series of well-defined steps. The compilation pipeline takes Go source files as input and produces JavaScript code that can run in browsers or Node.js environments.

```mermaid
flowchart LR
    GoSource["Go Source Files"] --> ParseGo["Parse Go Code"]
    ParseGo --> TypeCheck["Type Checking"]
    TypeCheck --> ParseLinknames["Parse Go Linknames"]
    ParseLinknames --> Simplify["Simplify AST"]
    Simplify --> Analyze["Cross-Package Analysis"]
    Analyze --> CollectInstances["Collect Generic Instances"]
    CollectInstances --> Compile["Compile"]
    Compile --> Translate["Translate to JavaScript"]
    Translate --> DCE["Dead Code Elimination"]
    DCE --> GenOutput["Generate JavaScript Output"]
    
    style GoSource fill:#f5f5f5,stroke:#333,stroke-width:1px
    style GenOutput fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [compiler/package.go:153-225](), [build/build.go:915-929]()

## Source Preparation

Before compilation begins, GopherJS prepares the source code by parsing Go files, performing type checking, and analyzing dependencies.

### Parsing and Type Checking

The first step is to parse Go source files into an Abstract Syntax Tree (AST) and perform type checking. This is handled by the Go standard library's `go/parser` and `go/types` packages.

```mermaid
flowchart TD
    GoFiles["Go Source Files"] --> Parser["Go Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> TypeChecker["Type Checker"]
    TypeChecker --> TypeInfo["Type Information"]
    TypeInfo --> Simplifier["AST Simplifier"]
    Simplifier --> SimplifiedAST["Simplified AST"]
```

Sources: [build/build.go:227-269](), [build/build.go:169-194]()

### Go Linkname Parsing

GopherJS extracts `go:linkname` compiler directives from the source code. These directives create connections between symbols in different packages, allowing GopherJS to implement platform-specific functionality.

Sources: [build/build.go:252-256](), [compiler/compiler.go:113-123]()

### AST Simplification

The AST is simplified to normalize Go constructs before translation. This includes:

- Converting complex statements into simpler equivalents
- Handling control flow constructs
- Preparing for translation to JavaScript

Sources: [build/build.go:258-261]()

### Cross-Package Analysis

GopherJS analyzes dependencies across packages to identify blocking operations, escape analysis, and other cross-package concerns.

```mermaid
flowchart LR
    AllSources["All Source Packages"] --> InstanceCollection["Collect Generic Instances"]
    InstanceCollection --> Analysis["Package Analysis"]
    Analysis --> PropagateAnalysis["Propagate Analysis Across Packages"]
```

Sources: [build/build.go:265-281]()

## Package Augmentation

GopherJS augments standard library packages with JavaScript-specific implementations to handle platform differences.

### Native Package Overlays

For many standard library packages, GopherJS provides alternative implementations that are better suited for JavaScript environments. These implementations are in the `compiler/natives` directory and are merged with the original Go code during compilation.

```mermaid
flowchart TD
    OrigPackage["Original Go Package"] --> AugmentProcess["Package Augmentation"]
    JSOverlays["JavaScript Overlays"] --> AugmentProcess
    AugmentProcess --> AugmentedPackage["Augmented Package"]
    
    subgraph "Overlay Processing"
        OverlayAST["Parse Overlay Files"] --> CollectOverrides["Collect Compiler Directives"]
        CollectOverrides --> HandleDirectives["Process Directives"]
        HandleDirectives --> MergeCode["Merge with Original Code"]
    end
    
    AugmentProcess --> OverlayAST
```

Sources: [build/build.go:169-194](), [build/build.go:196-239](), [build/build.go:283-326]()

### Directive Handling

GopherJS processes special compiler directives in overlay files:

- `gopherjs:keep-original`: Keeps the original implementation but renames it with a `_gopherjs_original_` prefix
- `gopherjs:purge`: Removes both the original and overlay implementations
- `gopherjs:override-signature`: Changes the original function's signature to match the override

Sources: [build/build.go:283-326](), [build/build.go:348-370]()

## Core Compilation

The core compilation process translates Go code into JavaScript.

### Translation Process

The translation process involves converting:
1. Top-level objects (variables, functions, type declarations)
2. Function bodies and expressions
3. Type information for runtime type operations

```mermaid
flowchart TD
    PreparedSources["Prepared Sources"] --> RootContext["Create Root Context"]
    RootContext --> ImportDecls["Generate Import Declarations"]
    ImportDecls --> TopLevelObjects["Extract Top-Level Objects"]
    TopLevelObjects --> VarDecls["Translate Variable Declarations"]
    VarDecls --> FuncDecls["Translate Function Declarations"]
    FuncDecls --> TypeDecls["Translate Type Declarations"]
    TypeDecls --> AnonTypeDecls["Translate Anonymous Types"]
    AnonTypeDecls --> CombineDecls["Combine Declarations"]
    CombineDecls --> CreateArchive["Create Archive"]
```

Sources: [compiler/package.go:153-225]()

### Object Translation

Different kinds of Go objects are translated differently:

| Go Object Type | JavaScript Translation |
|----------------|------------------------|
| Variables | JavaScript variable declarations |
| Functions | JavaScript function declarations |
| Methods | Properties on prototype objects |
| Types | Constructor functions with prototypes |
| Interfaces | Runtime type information for dynamic dispatch |

Sources: [compiler/package.go:175-199]()

### Expression Translation

Go expressions are translated to equivalent JavaScript expressions. The translation depends on the expression type and the Go types involved.

```mermaid
flowchart TD
    GoExpr["Go Expression"] --> ExprType["Determine Expression Type"]
    ExprType --> ConstValue{"Is Constant?"}
    ConstValue -->|"Yes"| TranslateConst["Translate Constant Value"]
    ConstValue -->|"No"| ExprKind["Determine Expression Kind"]
    
    ExprKind -->|"Binary Op"| TranslateBinary["Translate Binary Operation"]
    ExprKind -->|"Function Call"| TranslateCall["Translate Function Call"]
    ExprKind -->|"Index"| TranslateIndex["Translate Index Expression"]
    ExprKind -->|"Other"| TranslateOther["Translate Other Expression"]
    
    TranslateConst --> JSExpr["JavaScript Expression"]
    TranslateBinary --> JSExpr
    TranslateCall --> JSExpr
    TranslateIndex --> JSExpr
    TranslateOther --> JSExpr
```

Sources: [compiler/expressions.go:36-795]()

### Statement Translation

Go statements are translated to equivalent JavaScript statements, with special handling for control flow constructs like loops and goroutines.

Sources: [compiler/statements.go:18-833]()

## Dead Code Elimination and Optimization

GopherJS performs dead code elimination to remove unused code from the output, reducing the size of the generated JavaScript.

### DCE Process

The DCE process identifies live code by starting from entry points (e.g., `main` function, exported functions) and traversing the call graph.

```mermaid
flowchart TD
    AllDecls["All Declarations"] --> EntryPoints["Identify Entry Points"]
    EntryPoints --> BuildDeps["Build Dependency Graph"]
    BuildDeps --> TraverseDeps["Traverse Dependencies"]
    TraverseDeps --> LiveCode["Identify Live Code"]
    LiveCode --> FilterDead["Filter Dead Code"]
```

Sources: [compiler/compiler.go:121-135](), [compiler/internal/dce/collector.go]()

### Minification

When the `--minify` flag is used, GopherJS applies additional optimizations:

- Shortening variable names
- Removing whitespace and comments
- Simplifying JavaScript expressions

Sources: [compiler/utils.go:838-882](), [compiler/package.go:205-208]()

## Output Generation

The final step is to generate JavaScript output from the translated code.

### JavaScript Code Generation

GopherJS outputs JavaScript code in a specific structure:

1. The JavaScript prelude that provides runtime support
2. Package declarations for each Go package
3. Initialization code for the main package

```mermaid
flowchart TD
    Archive["Compiled Archives"] --> WritePrelude["Write JavaScript Prelude"]
    WritePrelude --> WritePackages["Write Package Code"]
    WritePackages --> WriteMain["Write Main Initialization"]
    WriteMain --> JSOutput["JavaScript Output"]
    
    subgraph "Package Writing"
        WritePackageHeader["Write Package Header"] --> WriteDeclarations["Write Declarations"]
        WriteDeclarations --> WriteMethods["Write Method Lists"]
        WriteMethods --> WriteTypeInit["Write Type Initializers"]
        WriteTypeInit --> WriteLinknames["Write Linknames"]
        WriteLinknames --> WriteInit["Write Init Function"]
    end
    
    WritePackages --> WritePackageHeader
```

Sources: [compiler/compiler.go:111-166](), [compiler/compiler.go:168-256]()

### Source Map Generation

GopherJS generates source maps that map positions in the generated JavaScript back to the original Go source code, making debugging easier.

Sources: [compiler/compiler.go:353-392](), [tool.go:650-664]()

## Conclusion

The GopherJS compilation pipeline is a sophisticated process that transforms Go code into JavaScript. It involves multiple steps including parsing, type checking, augmentation, translation, and optimization. Understanding this pipeline is essential for anyone looking to extend or optimize GopherJS, or to troubleshoot compilation issues.

---

# Page: Expression Translation

# Expression Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/expressions.go](compiler/expressions.go)
- [compiler/package.go](compiler/package.go)
- [compiler/statements.go](compiler/statements.go)
- [compiler/utils.go](compiler/utils.go)

</details>



This document explains how GopherJS translates Go expressions into equivalent JavaScript code. Expression translation is a fundamental part of the compilation pipeline, transforming Go's type-rich expressions into JavaScript while preserving the original semantics. For information about how statements are translated, see [Statement Translation](#2.3).

## Overview

Expression translation converts individual Go expressions (such as literals, identifiers, operators, and function calls) into their JavaScript equivalents. The process is primarily driven by the AST (Abstract Syntax Tree) representation of Go code and the type information derived from it.

```mermaid
flowchart TD
    subgraph "Expression Translation Process"
        GoExpr["Go Expression\n(AST Node)"] --> TypeAnalysis["Type Analysis"]
        TypeAnalysis --> SelectImpl["Select Implementation\nBased on Node Type"]
        SelectImpl --> |"Literal"| TransLit["Translate Literal"]
        SelectImpl --> |"Binary Op"| TransBin["Translate Binary Op"]
        SelectImpl --> |"Call"| TransCall["Translate Call"]
        SelectImpl --> |"Other"| TransOther["Translate Other Expressions"]
        
        TransLit --> JSExpr["JavaScript Expression"]
        TransBin --> JSExpr
        TransCall --> JSExpr
        TransOther --> JSExpr
    end
```

Sources: [compiler/expressions.go:36-836](compiler/expressions.go:36-836)

## Core Components

### The Expression Structure

The fundamental unit of translated expressions is the `expression` struct:

```mermaid
classDiagram
    class expression {
        str: string
        parens: bool
        String()
        StringWithParens()
    }
```

This simple structure holds:
- `str`: The translated JavaScript code as a string
- `parens`: A flag indicating whether parentheses should surround the expression

Sources: [compiler/expressions.go:20-34](compiler/expressions.go:20-34)

### The Translation Function

The main entry point for expression translation is the `translateExpr` method of `funcContext`:

```mermaid
flowchart TD
    subgraph "translateExpr"
        GoExpr["AST Expression"] --> CheckConst["Check for Constant Value"]
        CheckConst --> |"Is Constant"| TransConst["Translate Constant Value"]
        CheckConst --> |"Not Constant"| CheckNodeType["Check Node Type"]
        
        CheckNodeType --> |"CompositeLit"| TransComp["Translate Composite Literal"]
        CheckNodeType --> |"FuncLit"| TransFunc["Translate Function Literal"]
        CheckNodeType --> |"UnaryExpr"| TransUnary["Translate Unary Expression"]
        CheckNodeType --> |"BinaryExpr"| TransBinary["Translate Binary Expression"]
        CheckNodeType --> |"CallExpr"| TransCall["Translate Function Call"]
        CheckNodeType --> |"..."| TransOther["Translate Other Node Types"]
        
        TransConst --> JSExpr["Return JavaScript Expression"]
        TransComp --> JSExpr
        TransFunc --> JSExpr
        TransUnary --> JSExpr
        TransBinary --> JSExpr
        TransCall --> JSExpr
        TransOther --> JSExpr
    end
```

Sources: [compiler/expressions.go:36-831](compiler/expressions.go:36-831)

## Expression Type Handling

One of the key aspects of expression translation is handling Go's rich type system. The translation process relies heavily on type information to generate correct JavaScript code.

```mermaid
flowchart LR
    subgraph "Type-Based Translation"
        GoExpr["Go Expression"] --> GetType["Get Expression Type"]
        GetType --> HandleType["Handle Type-Specific Behavior"]
        HandleType --> |"Basic Types"| TransBasic["Translate Basic Types"]
        HandleType --> |"Composite Types"| TransComp["Translate Composite Types"]
        HandleType --> |"Interface"| TransIface["Translate Interface Operations"]
        
        TransBasic --> |"Numeric"| NumericJS["Generate Numeric JS"]
        TransBasic --> |"String"| StringJS["Generate String JS"]
        TransBasic --> |"Boolean"| BoolJS["Generate Boolean JS"]
        
        TransComp --> |"Array/Slice"| ArrayJS["Generate Array JS"]
        TransComp --> |"Struct"| StructJS["Generate Object JS"]
        TransComp --> |"Map"| MapJS["Generate Map JS"]
        
        TransIface --> IfaceJS["Generate Interface Checks"]
    end
```

Sources: [compiler/expressions.go:36-100](compiler/expressions.go:36-100), [compiler/utils.go:498-531](compiler/utils.go:498-531)

## Translation By Expression Type

### Constants

Constants are handled directly by checking the `Value` field in the type information:

```
if value := fc.pkgCtx.Types[expr].Value; value != nil {
    // Translate based on constant type (int, float, string, etc.)
}
```

The translation depends on the constant's basic type:
- Boolean → JavaScript boolean literal
- Integer → JavaScript number or custom Int64/Uint64 object 
- Float → JavaScript number with correct precision
- Complex → Custom complex number object
- String → JavaScript string with proper escaping

Sources: [compiler/expressions.go:38-77](compiler/expressions.go:38-77)

### Composite Literals

Composite literals like arrays, slices, maps, and structs are translated to appropriate JavaScript objects:

| Go Type | JavaScript Representation |
|---------|---------------------------|
| Array | Native array via `$toNativeArray` |
| Slice | Custom slice object (`new $slice([...])`) |
| Map | Custom map object with key handling |
| Struct | Custom struct object with field mappings |

Sources: [compiler/expressions.go:100-201](compiler/expressions.go:100-201)

### Function Literals

Function literals in Go are translated to JavaScript function expressions, with special handling for capturing and escaping variables:

```mermaid
flowchart TD
    funcLit["Function Literal"] --> createJSFunc["Create JS Function"]
    createJSFunc --> hasEscaping{"Has Escaping Variables?"}
    hasEscaping --> |"Yes"| wrapClosure["Wrap in Closure to Capture Variables"]
    hasEscaping --> |"No"| simpleFunc["Return Simple Function"]
    wrapClosure --> result["Final JS Function"]
    simpleFunc --> result
```

Sources: [compiler/expressions.go:203-220](compiler/expressions.go:203-220)

### Unary Expressions

Unary operators are translated with special handling for Go-specific semantics:

| Go Operator | JavaScript Translation |
|-------------|------------------------|
| `+` | No change (expression is used as-is) |
| `-` | Negation with handling for numeric types |
| `^` | Bitwise NOT with handling for numeric types |
| `!` | Logical NOT |
| `*` | Dereference (generates appropriate accessor) |
| `&` | Address-of (generates pointer object) |
| `<-` | Channel receive (translates to blocking call) |

Sources: [compiler/expressions.go:221-316](compiler/expressions.go:221-316)

### Binary Expressions

Binary expressions are carefully translated to preserve Go's semantics:

```mermaid
flowchart TD
    binExpr["Binary Expression"] --> checkTypes["Check Operand Types"]
    checkTypes --> isNumeric{"Are Operands Numeric?"}
    
    isNumeric --> |"Yes"| handleNumeric["Handle Numeric Operations"]
    isNumeric --> |"No"| handleOther["Handle Other Operations"]
    
    handleNumeric --> is64bit{"Is 64-bit Integer?"}
    is64bit --> |"Yes"| handle64["Use 64-bit Arithmetic Functions"]
    is64bit --> |"No"| handleRegular["Use Regular JS Operators"]
    
    handleOther --> isCompare{"Is Comparison?"}
    isCompare --> |"Yes"| handleCompare["Generate Type-Specific Comparison"]
    isCompare --> |"No"| handleNonCompare["Handle Other Operators"]
```

The translation handles special cases like:
- 64-bit integer arithmetic
- Complex number operations
- Integer division and remainder
- Bit operations with Go semantics
- Equality checks for reference types
- Logical operators with blocking support

Sources: [compiler/expressions.go:314-482](compiler/expressions.go:314-482)

### Index and Slicing Expressions

Index and slicing expressions require special handling for Go's bounds checking and different container types:

| Expression Type | JavaScript Translation |
|-----------------|------------------------|
| Array indexing | Bounds-checked array access |
| Slice indexing | Offset-adjusted array access |
| String indexing | Character code access |
| Map indexing | Key lookup with runtime checking |
| String slicing | Substring operation |
| Array/slice slicing | Custom slice creation |

Sources: [compiler/expressions.go:484-572](compiler/expressions.go:484-572)

### Selector Expressions (Field/Method Access)

Selector expressions are translated based on their selection kind:

```mermaid
flowchart TD
    selector["Selector Expression\n(x.y)"] --> selKind["Determine Selection Kind"]
    
    selKind --> |"Field"| fieldAccess["Generate Field Access"]
    selKind --> |"Method Value"| methodValue["Generate Method Value"]
    selKind --> |"Method Expression"| methodExpr["Generate Method Expression"]
    
    fieldAccess --> jsTag{"Has js Tag?"}
    jsTag --> |"Yes"| jsFieldAccess["Generate JS Object Access"]
    jsTag --> |"No"| goFieldAccess["Generate Go Struct Field Access"]
    
    methodValue --> genMethodVal["Create Method Value Function"]
    methodExpr --> genMethodExpr["Create Method Expression"]
```

Sources: [compiler/expressions.go:574-601](compiler/expressions.go:574-601)

### Function Calls

Function calls are one of the most complex expressions to translate, with special handling for:

1. Type conversions (treated as special function calls)
2. Built-in functions (like `make`, `len`, `append`, etc.)
3. Method calls with receiver handling
4. Regular function calls with argument conversion
5. JavaScript interoperability (`js` package calls)
6. Variadic functions
7. Blocking calls (for goroutines)

```mermaid
flowchart TD
    call["Function Call"] --> isType{"Is Type Conversion?"}
    isType --> |"Yes"| translateConversion["Translate Type Conversion"]
    isType --> |"No"| checkBuiltin["Check if Built-in"]
    
    checkBuiltin --> |"Yes"| translateBuiltin["Translate Built-in Function"]
    checkBuiltin --> |"No"| isMethod{"Is Method Call?"}
    
    isMethod --> |"Yes"| translateMethod["Translate Method Call"]
    isMethod --> |"No"| translateRegular["Translate Regular Call"]
    
    translateMethod --> jsObj{"Is js.Object Method?"}
    jsObj --> |"Yes"| specialJS["Special JS Bridge"]
    jsObj --> |"No"| normalMethod["Normal Method Call"]
    
    translateRegular --> convertArgs["Convert Arguments"]
    convertArgs --> isBlocking{"Is Blocking?"}
    isBlocking --> |"Yes"| genBlockingCall["Generate Blocking Call"]
    isBlocking --> |"No"| genRegularCall["Generate Regular Call"]
```

Sources: [compiler/expressions.go:602-757](compiler/expressions.go:602-757), [compiler/expressions.go:833-849](compiler/expressions.go:833-849)

## Helper Functions and Utilities

The expression translation relies on several helper functions:

### Expression Formatting

The `formatExpr` and `formatParenExpr` methods handle the creation of JavaScript expressions with proper parentheses and substitutions:

```mermaid
flowchart LR
    format["formatExpr"] --> scan["Scan Format String"]
    scan --> process["Process Format Directives"]
    process --> hasMulti{"Has Multiple\nReferences?"}
    hasMulti --> |"Yes"| gen["Generate with\nTemporary Variables"]
    hasMulti --> |"No"| direct["Generate Direct Code"]
    gen --> result["Final JavaScript"]
    direct --> result
```

Sources: [compiler/expressions.go:1386-1532](compiler/expressions.go:1386-1532)

### Type Conversion

The type conversion system handles translation between Go types in JavaScript:

```mermaid
flowchart TD
    convert["Type Conversion"] --> explicit{"Is Explicit Conversion?"}
    explicit --> |"Yes"| handleExplicit["Handle Explicit Conversion"]
    explicit --> |"No"| handleImplicit["Handle Implicit Conversion"]
    
    handleExplicit --> checkTypes["Check Source and Target Types"]
    checkTypes --> basicConv{"Basic Type Conversion?"}
    basicConv --> |"Yes"| numStr["Handle Number/String\nConversions"]
    basicConv --> |"No"| compConv{"Composite Type Conversion?"}
    
    compConv --> |"Yes"| specialized["Generate Specialized Conversion"]
    compConv --> |"No"| generic["Use Generic Conversion"]
```

Sources: [compiler/expressions.go:1090-1307](compiler/expressions.go:1090-1307)

## Special Cases

### JavaScript Interoperability

GopherJS provides special handling for the `js` package to allow seamless interaction with JavaScript:

```mermaid
flowchart TD
    jsInterop["js Package Expression"] --> isGlobal{"Is js.Global?"}
    isGlobal --> |"Yes"| global["$global"]
    isGlobal --> |"No"| isUndefined{"Is js.Undefined?"}
    
    isUndefined --> |"Yes"| undef["undefined"]
    isUndefined --> |"No"| isMethod{"Is Method Call?"}
    
    isMethod --> |"Yes"| methodTypes{"Which Method?"}
    methodTypes --> |"Get"| jsGet["Get Property"]
    methodTypes --> |"Set"| jsSet["Set Property"]
    methodTypes --> |"Call"| jsCall["Call Method"]
    methodTypes --> |"etc."| jsOther["Other JS Operations"]
```

Sources: [compiler/expressions.go:88-97](compiler/expressions.go:88-97), [compiler/expressions.go:661-729](compiler/expressions.go:661-729)

### Go-Specific Features

Several Go features require special handling in JavaScript:

1. **Pointers**: Go pointers are translated to JavaScript objects with getter/setter methods
2. **Goroutines**: Channel operations are translated to asynchronous JavaScript functions
3. **Interfaces**: Interface values are translated to JavaScript objects with type and value
4. **Type Assertions**: Translated to runtime type checks

Sources: [compiler/expressions.go:221-285](compiler/expressions.go:221-285), [compiler/expressions.go:776-784](compiler/expressions.go:776-784)

## Conclusion

The Expression Translation system in GopherJS is a sophisticated component that handles the complexities of mapping Go's type system and expression semantics to JavaScript. It handles a wide range of Go expressions including constants, composite literals, operators, function calls, and type conversions, carefully translating each to preserve the original semantics. This system works in conjunction with the Statement Translation system to produce a complete JavaScript representation of Go code.

---

# Page: Statement Translation

# Statement Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/expressions.go](compiler/expressions.go)
- [compiler/package.go](compiler/package.go)
- [compiler/statements.go](compiler/statements.go)
- [compiler/utils.go](compiler/utils.go)

</details>



This page explains how GopherJS translates Go statements to JavaScript code. It covers the transformation of Go's control structures, declarations, and other statement types into equivalent JavaScript code. For information about expression translation, see [Expression Translation](#2.2).

## Overview

Statement translation is a core part of the GopherJS compilation pipeline, transforming Go statement AST nodes into JavaScript code. This process handles control flow structures (if/else, loops, switches), declarations, assignments, and concurrency primitives (defer, go).

```mermaid
flowchart TD
    subgraph "Statement Translation Pipeline"
        GoStmt["Go Statement AST"] --> Translate["translateStmt()"]
        Translate --> Filter["Filter & Simplify"]
        Filter --> Identify["Identify Statement Type"]
        
        Identify --> Block["Block Statement"]
        Identify --> IfStmt["If Statement"]
        Identify --> SwitchStmt["Switch Statements"]
        Identify --> ForStmt["For & Range Loops"]
        Identify --> Return["Return Statement"]
        Identify --> Defer["Defer Statement"]
        Identify --> GoRoutine["Go Statement"]
        Identify --> Assign["Assignment"]
        Identify --> Decl["Declarations"]
        Identify --> OtherStmt["Other Statements"]
        
        Block --> TransList["translateStmtList()"]
        IfStmt --> TransBranch["translateBranchingStmt()"]
        SwitchStmt --> TransBranch
        ForStmt --> TransLoop["translateLoopingStmt()"]
        
        TransList --> JSOut["JavaScript Output"]
        TransBranch --> JSOut
        TransLoop --> JSOut
        Return --> JSOut
        Defer --> JSOut
        GoRoutine --> JSOut
        Assign --> JSOut
        Decl --> JSOut
        OtherStmt --> JSOut
    end
```

Sources: [compiler/statements.go:18-24](compiler/statements.go:18-24), [compiler/statements.go:25-47](compiler/statements.go:25-47)

## Translation Entry Points

The statement translation process has two main entry points:

- `translateStmt`: Processes a single Go statement, dispatching to specialized handlers based on the statement type
- `translateStmtList`: Processes a sequence of statements in order

The statement translator uses context information stored in `funcContext` to track the current function's state, including local variables, control flow, and position information for source maps.

Sources: [compiler/statements.go:18-24](compiler/statements.go:18-24), [compiler/statements.go:25-547](compiler/statements.go:25-547), [compiler/package.go:49-117](compiler/package.go:49-117)

## Statement Type Handling

```mermaid
classDiagram
    class "Go Statement" {
        <<interface>>
    }
    
    "Go Statement" <|-- "Control Flow"
    "Go Statement" <|-- "Simple Statements"
    "Go Statement" <|-- "Declarations"
    
    "Control Flow" <|-- "If Statement"
    "Control Flow" <|-- "Switch Statement"
    "Control Flow" <|-- "TypeSwitch Statement"
    "Control Flow" <|-- "For Statement" 
    "Control Flow" <|-- "Range Statement"
    "Control Flow" <|-- "Select Statement"
    "Control Flow" <|-- "Return Statement"
    "Control Flow" <|-- "Defer Statement"
    "Control Flow" <|-- "Go Statement"
    "Control Flow" <|-- "Branch Statement"
    "Control Flow" <|-- "Labeled Statement"
    
    "Simple Statements" <|-- "Assignment"
    "Simple Statements" <|-- "Expression Statement"
    "Simple Statements" <|-- "Send Statement"
    "Simple Statements" <|-- "Empty Statement"
    
    "Declarations" <|-- "Var Declaration"
    "Declarations" <|-- "Type Declaration"
    "Declarations" <|-- "Const Declaration"
```

Sources: [compiler/statements.go:54-546](compiler/statements.go:54-546)

### Block Statements

Block statements are simply translated by processing each statement in sequence.

```go
case *ast.BlockStmt:
    fc.translateStmtList(s.List)
```

Sources: [compiler/statements.go:55-56](compiler/statements.go:55-56)

### If Statements

If statements are processed through `translateBranchingStmt`, which converts them to either:
- JS if-else chains for simple cases
- Switch-case statements for complex cases that require flattening

```go
case *ast.IfStmt:
    var caseClauses []*ast.CaseClause
    ifStmt := s
    for {
        caseClauses = append(caseClauses, &ast.CaseClause{List: []ast.Expr{ifStmt.Cond}, Body: ifStmt.Body.List})
        elseStmt, ok := ifStmt.Else.(*ast.IfStmt)
        if !ok {
            break
        }
        ifStmt = elseStmt
    }
    var defaultClause *ast.CaseClause
    if block, ok := ifStmt.Else.(*ast.BlockStmt); ok {
        defaultClause = &ast.CaseClause{Body: block.List}
    }
    fc.translateBranchingStmt(caseClauses, defaultClause, false, fc.translateExpr, nil, fc.Flattened[s])
```

Sources: [compiler/statements.go:58-76](compiler/statements.go:58-76), [compiler/statements.go:550-634](compiler/statements.go:550-634)

### Switch and Type Switch

Both regular switch and type switch statements are handled by `translateBranchingStmt`. Type switches require special handling to extract the value being tested and to handle type assertions.

For type switches, the compiler:
1. Creates a reference variable for the switched value
2. Translates each case with the appropriate type assertion
3. Sets up any implicit variables declared in the switch cases

Sources: [compiler/statements.go:77-172](compiler/statements.go:77-172), [compiler/statements.go:550-634](compiler/statements.go:550-634)

### For and Range Loops

For loops and range loops are processed through `translateLoopingStmt`. Range loops receive special handling depending on the type being iterated (string, array, slice, map, or channel).

For example, when ranging over a map:
```go
keysVar := fc.newLocalVariable("_keys")
fc.Printf("%s = %s ? %s.keys() : undefined;", keysVar, refVar, refVar)
// ...generate loop using JavaScript Map.keys() iterator
```

Sources: [compiler/statements.go:174-302](compiler/statements.go:174-302), [compiler/statements.go:637-695](compiler/statements.go:637-695)

### Return Statements

Return statements involve:
1. Evaluating return expressions
2. Setting return values (possibly to named result variables)
3. Adding special handling for deferred functions
4. Adding control flow logic for flattened functions

For a blocking return in a flattened function:
```go
nextCase := fc.caseCounter
fc.caseCounter++
fc.Printf("$s = %[1]d; case %[1]d: return%[2]s;", nextCase, rVal)
```

Sources: [compiler/statements.go:327-369](compiler/statements.go:327-369), [compiler/statements.go:776-822](compiler/statements.go:776-822)

### Defer Statements

Defer statements are translated by:
1. Converting the deferred call to a callable function and its arguments
2. Adding them to a deferred call stack (`$deferred`)

```go
case *ast.DeferStmt:
    callable, arglist := fc.delegatedCall(s.Call)
    fc.Printf("$deferred.push([%s, %s]);", callable, arglist)
```

Sources: [compiler/statements.go:371-373](compiler/statements.go:371-373), [compiler/expressions.go:862-904](compiler/expressions.go:862-904)

### Goroutine Execution (Go Statements)

Go statements are translated into calls to the `$go` runtime function:

```go
case *ast.GoStmt:
    callable, arglist := fc.delegatedCall(s.Call)
    fc.Printf("$go(%s, %s);", callable, arglist)
```

Sources: [compiler/statements.go:468-470](compiler/statements.go:468-470), [compiler/expressions.go:862-904](compiler/expressions.go:862-904)

### Assignment Statements

Assignment handling depends on the number and types of values being assigned:

1. Single-value assignment directly translates to JavaScript assignment
2. Multiple-value assignments to a single value (e.g., from a function returning multiple values) are unpacked 
3. Multiple assignments may use temporary variables to ensure correct order of operations

Special handling occurs for map assignments, which use the `set` method of the map object.

Sources: [compiler/statements.go:375-419](compiler/statements.go:375-419), [compiler/statements.go:697-774](compiler/statements.go:697-774)

### Declaration Statements

Declaration statements handle:
- Variable declarations (`var`) - initialized with zero values if no explicit initialization
- Type declarations (`type`) - recorded but actual translation happens elsewhere
- Constant declarations (`const`) - skipped as constants are inlined

Sources: [compiler/statements.go:421-453](compiler/statements.go:421-453)

## Control Flow Flattening

One of the most complex aspects of statement translation is "flattening" for handling potentially blocking operations like channel operations or function calls that may block.

```mermaid
flowchart TD
    subgraph "Normal JS Function"
        A1["Statement 1"] --> A2["Statement 2"]
        A2 --> A3["Statement 3 (blocking)"]
        A3 --> A4["Statement 4"]
    end
    
    subgraph "Flattened JS Function"
        B1["case 0: Statement 1"] --> B2["Statement 2"]
        B2 --> B3["Blocking operation"]
        B3 --> B4["$s = 1; continue"]
        B4 --> B5["case 1: Statement 4"]
    end
    
    style A3 fill:#f96
    style B3 fill:#f96
```

When flattening is required:
1. The function is transformed into a state machine with numbered cases
2. Each blocking point sets a state variable and continues the outer loop
3. When the function is resumed, execution jumps to the right case

This technique enables GopherJS to implement Go's concurrency features using JavaScript's single-threaded event loop.

Sources: [compiler/statements.go:99-122](compiler/statements.go:99-122), [compiler/statements.go:367-368](compiler/statements.go:367-368), [compiler/statements.go:550-695](compiler/statements.go:550-695)

## Label and Branch Handling

Go's `break`, `continue`, `goto`, and labeled statements are translated into:
- Plain JavaScript `break`/`continue` for simple cases
- State changes and `continue` statements for flattened functions

The translator tracks control flow information in a `flowData` structure, which records where control should jump to when a `break` or `continue` is encountered.

Sources: [compiler/statements.go:304-325](compiler/statements.go:304-325), [compiler/statements.go:458-466](compiler/statements.go:458-466), [compiler/package.go:147-151](compiler/package.go:147-151)

## Select Statement Translation

Select statements, unique to Go, are translated into calls to the `$select` runtime function:

1. Create a selection variable to store the result
2. Collect channel operations into an array
3. Call `$select` to determine which channel is ready
4. Create a switch statement to handle the selected case

```go
selectCall := fc.setType(&ast.CallExpr{
    Fun:  fc.newIdent("$select", types.NewSignatureType(...)),
    Args: []ast.Expr{fc.newIdent(fmt.Sprintf("[%s]", strings.Join(channels, ", ")), types.NewInterfaceType(nil, nil))},
}, types.Typ[types.Int])
```

Sources: [compiler/statements.go:481-539](compiler/statements.go:481-539)

## Error Handling

Statement translation includes robust error handling to help diagnose compilation issues:

1. Each statement translation is wrapped in a `defer` to catch and enhance panics
2. Information about the statement being compiled is collected
3. Errors are converted to user-friendly messages with source position information

When a panic occurs during statement translation, the compiler:
- Recovers from the panic
- Collects debugging information about the statement
- Formats the statement for display
- Initiates an "orderly bailout" with the enhanced error

Sources: [compiler/statements.go:26-47](compiler/statements.go:26-47), [compiler/utils.go:936-988](compiler/utils.go:936-988)

## Integration with Expression Translation

Statement translation frequently invokes expression translation to handle embedded expressions. Key points of integration:

1. Expressions in conditions, assignments, and function calls are translated through `translateExpr`
2. Results are incorporated into the generated JavaScript
3. Special handling exists for potentially blocking expressions

The functional contexts (`funcContext`) maintain state that's shared between statement and expression translation.

Sources: [compiler/statements.go:699-726](compiler/statements.go:699-726), [compiler/expressions.go:36-831](compiler/expressions.go:36-831)

---

# Page: Dead Code Elimination

# Dead Code Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/internal/dce/README.md](compiler/internal/dce/README.md)
- [compiler/internal/dce/collector.go](compiler/internal/dce/collector.go)
- [compiler/internal/dce/dce_test.go](compiler/internal/dce/dce_test.go)
- [compiler/internal/dce/filters.go](compiler/internal/dce/filters.go)
- [compiler/internal/dce/info.go](compiler/internal/dce/info.go)
- [compiler/internal/dce/selector.go](compiler/internal/dce/selector.go)

</details>



Dead Code Elimination (DCE) is a crucial optimization technique in GopherJS that identifies and removes unused code from the JavaScript output. This document explains how GopherJS determines which code is essential ("alive") and which can be safely eliminated ("dead"). 

For information on how Go code is translated to JavaScript expressions and statements, see [Expression Translation](#2.2) and [Statement Translation](#2.3).

## 1. Core Concepts

DCE in GopherJS operates by tracking dependencies between declarations (types, functions, variables) and determining which ones are reachable from entry points.

### 1.1 Alive vs. Dead Code

- **Alive Code**: Code that's reachable from entry points or has important side effects
- **Dead Code**: Code that's unreachable and can be safely eliminated

A declaration's "aliveness" is tracked in the `Info` struct, which maintains information about whether a declaration should be preserved in the output.

```go
type Info struct {
    alive bool
    objectFilter string
    methodFilter string
    deps map[string]struct{}
}
```

Sources: [compiler/internal/dce/info.go:14-35]()

### 1.2 Entry Points

The following are always considered entry points (and thus "alive"):

- The `main` function in the `main` package
- All `init` functions in every included file
- Variable initializations with side effects
- Linked functions or variables (via `//go:linkname`)

Entry points serve as the seeds from which the DCE process discovers other alive code.

Sources: [compiler/internal/dce/README.md:232-236]()

### 1.3 Dependencies

Dependencies represent relationships between declarations. When a declaration depends on another, it means the dependent declaration uses the other in some way.

For example:
- A function depends on the types used in its parameters/results
- A method depends on its receiver type
- A struct depends on the types of its fields

```mermaid
flowchart LR
    subgraph "DCE Process"
        direction TB
        A["Entry Points"] --> B["Mark as Alive"]
        B --> C["Resolve Dependencies"]
        C --> D["Mark Dependencies as Alive"]
        D -->|"More Dependencies?"| C
        D --> E["Eliminate Dead Code"]
    end

    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [compiler/internal/dce/README.md:93-158](), [compiler/internal/dce/selector.go:62-93]()

## 2. DCE Architecture

### 2.1 Component Overview

The DCE system consists of several key components that work together:

```mermaid
classDiagram
    class "Info" {
        +bool alive
        +string objectFilter
        +string methodFilter
        +map[string]struct{} deps
        +SetAsAlive()
        +SetName(object, typeArgs)
        +addDep(object, typeArgs)
        +isAlive() bool
    }
    
    class "Collector" {
        +Info* dce
        +CollectDCEDeps(decl, func())
        +DeclareDCEDep(object, typeArgs)
    }
    
    class "Selector~D~" {
        +map[string][]*declInfo byFilter
        +[]D pendingDecls
        +Include(decl, implementsLink)
        +AliveDecls() map[D]struct{}
    }
    
    class "Decl Interface" {
        +Dce() *Info
    }
    
    "Collector" --> "Info" : uses
    "Selector~D~" --> "Decl Interface" : uses
    "Decl Interface" --> "Info" : returns
```

Sources: [compiler/internal/dce/info.go:14-35](), [compiler/internal/dce/collector.go:8-46](), [compiler/internal/dce/selector.go:11-93]()

### 2.2 DCE Process Flow

The DCE process follows these steps:

1. **Initialization**:
   - Every declaration gets an `Info` structure
   - Entry points are marked as alive

2. **Collection**:
   - For each declaration, collect all its dependencies
   - The `Collector` helps track these dependencies during code translation

3. **Selection**:
   - Using the `Selector`, determine which declarations are alive
   - Starting from known alive declarations, follow dependencies to mark others as alive

4. **Elimination**:
   - Declarations not marked as alive are excluded from JavaScript output

```mermaid
sequenceDiagram
    participant Compiler
    participant DCEInfo as "Info"
    participant Collector
    participant Selector
    
    Compiler->>DCEInfo: Create for each declaration
    Compiler->>DCEInfo: SetName(object)
    Compiler->>DCEInfo: SetAsAlive() for entry points
    
    loop For each declaration
        Compiler->>Collector: CollectDCEDeps(decl, func)
        Collector->>DCEInfo: addDep(object)
    end
    
    Compiler->>Selector: Include(decl)
    Compiler->>Selector: AliveDecls()
    
    loop For each pending decl
        Selector->>DCEInfo: Get dependencies
        Selector->>Selector: Mark dependencies as alive
    end
    
    Selector-->>Compiler: Set of alive declarations
    
    Note over Compiler: Generate JS only for alive declarations
```

Sources: [compiler/internal/dce/selector.go:62-93](), [compiler/internal/dce/collector.go:20-46]()

## 3. Naming and Filtering

DCE uses a naming system to track declarations and their dependencies. These names (or "filters") are used to match dependencies with declarations.

### 3.1 Object Filters

The object filter is the primary name for a declaration:
- For variables, functions, and types: `<package>.<name>`
- For methods: the receiver type's name
- For generics: includes type arguments, e.g., `<package>.<name>[<type args>]`

Examples:
- A variable `Count` in package `counter`: `counter.Count`
- A generic type `Map[K, V]` in package `collections`: `collections.Map[comparable, any]`

Sources: [compiler/internal/dce/README.md:267-279](), [compiler/internal/dce/filters.go:10-47]()

### 3.2 Method Filters

For unexported methods, a secondary filter is used:
- Format: `<package>.<method name>(<parameter types>)(<result types>)`
- This helps match unexported methods with interfaces in the same package

Example:
- An unexported method `counter.increment(int) int`: `counter.increment(int) int`

```mermaid
flowchart TD
    subgraph "Naming System"
        A["Declaration"] --> B{"Type?"}
        B -->|"Function"| C["package.funcName[typeArgs]"]
        B -->|"Variable"| D["package.varName"]
        B -->|"Type"| E["package.typeName[typeArgs]"]
        B -->|"Method"| F{"Exported?"}
        
        F -->|"Yes"| G["Receiver Type Name"]
        F -->|"No"| H["Receiver Type Name +<br>Method Signature"]
    end
```

Sources: [compiler/internal/dce/README.md:280-332](), [compiler/internal/dce/filters.go:49-74]()

## 4. Special Cases and Considerations

### 4.1 Generics and Instances

For generic functions and types, DCE treats each instance with specific type arguments separately:

- Each instance depends on its type arguments
- Only used instances are considered alive
- Methods on generic types are also instantiated with specific type arguments
- Unexported methods on generic types need special handling for duck-typing

Example: If `StringKeys[int]` is used but `StringKeys[string]` is not, only the `int` instance will be kept.

Sources: [compiler/internal/dce/README.md:159-205](), [compiler/internal/dce/filters.go:170-188]()

### 4.2 Interfaces and Duck-Typing

Interface handling requires special consideration:

- If an interface is alive, all its method signatures are alive
- When a type is alive, all its exported methods are alive (for potential duck-typing)
- Unexported methods are only alive if used or required by an interface in the same package

```mermaid
flowchart TD
    subgraph "Interface Duck-Typing"
        A["Alive Interface"] --> B["All method signatures alive"]
        C["Alive Type"] --> D["All exported methods alive"]
        E["Unexported Method"] --> F{"Used by Alive<br>Interface?"}
        F -->|"Yes"| G["Mark as Alive"]
        F -->|"No"| H{"Directly Used?"}
        H -->|"Yes"| G
        H -->|"No"| I["Can be eliminated"]
    end
```

Sources: [compiler/internal/dce/README.md:96-132]()

### 4.3 Side Effects

Variable initializations with side effects must be preserved even if the variable itself isn't used:

```go
var (
    _ = count() // This must be preserved if count() has side effects
    unusedVar = fmt.Println("Starting") // Must be preserved due to side effect
)
```

The DCE system marks such initializations as alive to ensure their side effects are preserved.

Sources: [compiler/internal/dce/README.md:146-158](), [compiler/internal/dce/README.md:486-517]()

## 5. Integration with GopherJS Compiler

DCE is integrated into the GopherJS compilation pipeline, typically running after translation of expressions and statements but before JavaScript generation.

```mermaid
flowchart LR
    A["Go Source"] --> B["Parse Go Code"]
    B --> C["Type Checking"]
    C --> D["AST Translation"]
    D --> E["Dead Code Elimination"]
    E --> F["Generate JavaScript"]
    
    style A stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

The DCE implementation is more focused on declaration-level elimination rather than statement-level elimination within function bodies. The Go compiler and linters already handle unused variables and unreachable code within functions.

Sources: [compiler/internal/dce/README.md:613-625]()

## 6. Example Scenarios

### 6.1 Dead Package Example

Consider a package with multiple methods where only some are used:

```go
package point

import "math"

type Point struct {
   X float64
   Y float64
}

func (p Point) Sub(other Point) Point { ... }
func (p Point) ToQuadrant1() Point { ... }
func (p Point) Manhattan(other Point) float64 { ... }
func (p Point) Distance(other Point) float64 { ... } // Uses math.Sqrt
```

If only `Manhattan` is used and not `Distance`, then the `math` package's functions like `Sqrt` are not needed. However, GopherJS won't eliminate the entire `math` package as it might contain initialization side effects.

Sources: [compiler/internal/dce/README.md:383-432]()

### 6.2 Interface Duck-Typing

Duck-typing with interfaces requires careful DCE handling:

```go
type Dangerous interface {
    EatBrains()
}

type Zombie struct{}
func (z Zombie) EatBrains() {}

// If code checks for Dangerous interface
if _, ok := obj.(Dangerous); ok { ... }
```

Even if `EatBrains()` is never directly called, it must be preserved for correct duck-typing behavior.

Sources: [compiler/internal/dce/README.md:442-483]()

## 7. Limitations

- DCE in GopherJS operates at the declaration level, not within function bodies
- Package-level elimination is limited to avoid removing potential side effects
- Reflection access can't be fully analyzed, so some dead code might be kept
- GopherJS doesn't perform JavaScript-level tree-shaking after generating the output

Sources: [compiler/internal/dce/README.md:598-625]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.go](build/build.go)
- [build/context.go](build/context.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/jsFile/jsFile.go](compiler/jsFile/jsFile.go)
- [tool.go](tool.go)

</details>



The GopherJS build system manages the process of compiling Go packages into JavaScript. It handles package loading, dependency resolution, source code augmentation, and interactions with the compiler. This document explains how the build system coordinates these activities to produce JavaScript code from Go sources.

For information about how the command-line interface interacts with the build system, see [Command-Line Interface](#3.1). For details on the internal compiler operation, see [Compilation Pipeline](#2.1).

## Overview

The GopherJS build system serves as a bridge between the command-line tool and the compiler. It provides the infrastructure to:

1. Load and resolve Go packages and their dependencies
2. Augment standard library packages with JavaScript-specific implementations
3. Parse and process Go source files
4. Manage compilation caching for better performance
5. Support file watching for incremental builds
6. Generate JavaScript output files with optional source maps

## Architecture

### Build System Components

```mermaid
flowchart TD
    subgraph "Build System Components"
        Session["Session\nManages build state"]
        XContext["XContext\nHandles package loading"]
        PackageData["PackageData\nExtended package info"]
        SourceMapping["SourceMapping\nSource map generation"]
    end

    subgraph "External Components"
        CLI["Command-Line Tool"]
        Compiler["GopherJS Compiler"]
        FSWatcher["Filesystem Watcher"]
        Cache["Build Cache"]
    end

    CLI -->|"Invokes"| Session
    Session -->|"Creates & uses"| XContext
    Session -->|"Loads"| PackageData
    Session -->|"Passes sources to"| Compiler
    Session -->|"Uses"| SourceMapping
    Session -->|"Optionally uses"| FSWatcher
    Session -->|"May use"| Cache
    XContext -.->|"Different implementations"| ChainedCtx["chainedCtx"]
    XContext -.->|"Different implementations"| SimpleCtx["simpleCtx"]
    XContext -->|"Resolves"| PackageData
```

Sources: [build/build.go:746-770](), [build/context.go:67-77]()

### Build Process Flow

```mermaid
flowchart TB
    BuildStart["Build Start"] --> LoadPackages["Load Packages"]
    LoadPackages -->|"For each package"| ParseAugment["Parse & Augment Sources"]
    ParseAugment --> PrepareAnalyze["Prepare & Analyze Sources"]
    PrepareAnalyze --> CompilePackage["Compile Packages"]
    CompilePackage --> WriteOutput["Write Output"]
    
    subgraph "Package Loading"
        LoadPackages --> FindPackage["Find Package"]
        FindPackage --> LoadDependencies["Load Dependencies"]
        LoadDependencies --> CheckModTime["Check Modification Time"]
    end
    
    subgraph "Source Processing"
        ParseAugment --> ParseOriginal["Parse Original Files"]
        ParseAugment --> ParseOverlay["Parse Overlay Files"]
        ParseOriginal --> MergeFiles["Merge Files"]
        ParseOverlay --> MergeFiles
    end
    
    subgraph "Cache Management"
        CheckModTime --> CheckArchiveCache["Check Archive Cache"]
        CheckArchiveCache -->|"Cache miss"| ParseAugment
        CheckArchiveCache -->|"Cache hit"| UseCachedArchive["Use Cached Archive"]
    end
```

Sources: [build/build.go:922-940](), [build/build.go:1105-1141]()

## Build Context

The build system uses a custom build context that extends Go's standard build context with GopherJS-specific features. The primary interface is `XContext`, which abstracts away different package sources.

### XContext Interface

`XContext` provides a unified interface for importing packages from different sources:

```mermaid
classDiagram
    class XContext {
        <<interface>>
        +Import(path, srcDir string, mode build.ImportMode) (*PackageData, error)
        +Env() Env
        +Match(patterns []string) ([]string, error)
    }
    
    XContext <|-- simpleCtx
    XContext <|-- chainedCtx
    
    class simpleCtx {
        -bctx build.Context
        -isVirtual bool
        +Import()
        +Env()
        +Match()
    }
    
    class chainedCtx {
        -primary XContext
        -secondary XContext
        +Import()
        +Env()
        +Match()
    }
    
    class PackageData {
        +*build.Package
        +JSFiles []jsFile.JSFile
        +IsTest bool
        +SrcModTime time.Time
        +UpToDate bool
        +IsVirtual bool
    }
```

Sources: [build/context.go:63-77](), [build/build.go:630-641]()

The build system supports several types of contexts:

1. **goCtx**: Loads packages from the real filesystem (GOROOT/GOPATH or Go Modules)
2. **overlayCtx**: Loads GopherJS-specific native overrides for standard library packages
3. **gopherjsCtx**: Loads embedded GopherJS packages (js, nosync)
4. **chainedCtx**: Combines multiple contexts, trying primary first then falling back to secondary

These contexts allow GopherJS to handle both standard Go packages and its own special packages seamlessly.

Sources: [build/context.go:292-404]()

## Package Loading and Processing

### Session Management

The `Session` struct is the main entry point of the build system. It maintains the state of a single GopherJS build run:

```go
type Session struct {
    options *Options
    xctx XContext
    importPaths map[string]map[string]string
    sources map[string]*sources.Sources
    UpToDateArchives map[string]*compiler.Archive
    Watcher *fsnotify.Watcher
}
```

A new session is created for each build command execution. In watch mode, the session stays alive and responds to file changes.

Sources: [build/build.go:746-770](), [build/build.go:772-804]()

### Package Loading

The package loading process recursively resolves dependencies:

```mermaid
flowchart TD
    LoadPackages["loadPackages(pkg)"] --> CheckExists{{"Already loaded?"}}
    CheckExists -->|"Yes"| ReturnExisting["Return existing sources"]
    CheckExists -->|"No"| CheckModTime["Check modification times"]
    CheckModTime --> LoadDeps["Load dependencies"]
    LoadDeps --> ParseFiles["Parse and augment files"]
    ParseFiles --> CacheSources["Cache sources"]
    CacheSources --> ReturnSources["Return sources"]
```

Sources: [build/build.go:1052-1116]()

### Package Augmentation

A key feature of the build system is its ability to augment standard library packages with GopherJS-specific implementations. This is done through a system of overlay files:

1. **parseAndAugment**: Loads both original and overlay files
2. **augmentOverlayFile**: Processes compiler directives in overlay files
3. **augmentOriginalFile**: Modifies original files based on overlay information

The augmentation process supports several directives:
- `gopherjs:keep-original`: Keeps original implementation alongside the new one
- `gopherjs:purge`: Removes both original and overlay implementations
- `gopherjs:override-signature`: Changes the function signature but keeps the body

Sources: [build/build.go:169-194](), [build/build.go:283-438]()

## Compilation Process

### Package Compilation

Once packages are loaded and parsed, they're compiled into archives:

```mermaid
flowchart LR
    Sources["Source Files"] --> PrepareAll["PrepareAllSources"]
    PrepareAll --> SortSources["Sort by Import Depth"]
    SortSources --> CompilePackages["Compile Each Package"]
    CompilePackages --> CacheArchives["Cache Archives"]
    CacheArchives --> Finalize["Finalize Output"]
```

The `Archive` type represents a compiled package and contains:
- Declarations for all package-level symbols
- JavaScript code from `.inc.js` files
- Type information for exported symbols
- File set for source mapping

Sources: [build/build.go:1118-1141](), [compiler/compiler.go:40-64]()

### Dead Code Elimination

The build system performs dead code elimination in conjunction with the compiler to reduce the output size:

1. The compiler identifies live declarations through a reachability analysis
2. The build system includes only live declarations in the output

For more details on the dead code elimination algorithm, see [Dead Code Elimination](#2.4).

Sources: [compiler/compiler.go:121-135]()

## Output Generation

### Output Writing

The final output is generated by:

1. Collecting all dependencies
2. Writing the JavaScript prelude
3. Writing code for each package
4. Writing the initialization code

For command packages (those with `main` function), the output is written to a single JavaScript file, along with an optional source map file.

Sources: [build/build.go:1226-1258](), [compiler/compiler.go:111-166]()

### Source Maps

GopherJS generates source maps to help with debugging:

```go
func (s *Session) SourceMappingCallback(m *sourcemap.Map) func(...) {
    return NewMappingCallback(m, s.xctx.Env().GOROOT, s.xctx.Env().GOPATH, s.options.MapToLocalDisk)
}
```

Source maps link generated JavaScript back to the original Go source, making debugging easier.

Sources: [build/build.go:1221-1223](), [compiler/compiler.go:353-392]()

## Build Caching

To improve build performance, GopherJS implements a caching system:

1. Archives are cached in memory during a session
2. Modification times are tracked to detect changes
3. When a file is changed, its package and all dependent packages are recompiled

In watch mode, the cache is used extensively to only recompile changed packages.

Sources: [build/build.go:1052-1081](), [build/build.go:1118-1166]()

## Command Integration

The build system is designed to support various commands provided by the GopherJS CLI:

| Command | Build System Function | Description |
|---------|------------------------|-------------|
| build | BuildFiles/BuildProject | Compiles packages to JavaScript |
| install | BuildProject | Compiles and places output in install location |
| run | BuildFiles | Compiles and executes with Node.js |
| test | BuildProject | Compiles and runs tests |
| serve | (Custom HTTP handler) | Dynamically compiles on HTTP request |

Each command uses the build system in slightly different ways, but all follow the same core package loading and compilation process.

Sources: [tool.go:88-510]()

## Summary

The GopherJS build system provides a comprehensive framework for transforming Go code into JavaScript. It handles package loading, dependency resolution, source code augmentation, and compilation. The system is designed to be flexible, supporting different package sources and build modes while maintaining compatibility with the Go package model.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.go](build/build.go)
- [compiler/compiler.go](compiler/compiler.go)
- [tool.go](tool.go)

</details>



This page documents the GopherJS command-line interface (CLI), which provides various commands for compiling, running, testing, and serving Go code compiled to JavaScript. The CLI is the primary way users interact with the GopherJS compiler and build system.

For information about the underlying build system, see [Build System](#3). For details on package management and standard library overrides, see [Package Management](#3.2).

## Overview

GopherJS provides a command-line tool that follows patterns similar to the standard Go toolchain. The CLI offers commands for common development tasks including building, testing, and running Go code that has been compiled to JavaScript.

```mermaid
flowchart TD
    subgraph "GopherJS CLI Commands"
        CLI["gopherjs"]
        Build["build - Compile packages"]
        Install["install - Install packages"]
        Get["get - Download and install packages"]
        Run["run - Compile and run program"]
        Test["test - Run tests"]
        Serve["serve - HTTP server with on-demand compilation"]
        Version["version - Print compiler version"]
        Doc["doc - Display documentation"]
        Clean["clean - Clear build cache"]
    end

    CLI --> Build
    CLI --> Install
    CLI --> Get
    CLI --> Run
    CLI --> Test
    CLI --> Serve
    CLI --> Version
    CLI --> Doc
    CLI --> Clean
```

Sources: [tool.go:535-536]()

## Common Options

Most GopherJS commands accept a common set of options for controlling the compilation process:

| Option | Flag | Description |
|--------|------|-------------|
| Verbose | `-v`, `--verbose` | Print package names as they are compiled |
| Quiet | `-q`, `--quiet` | Suppress non-fatal warnings |
| Minify | `-m`, `--minify` | Minify generated JavaScript code |
| Build Tags | `--tags` | A list of build tags to consider satisfied during the build |
| Source Maps | `-s`, `--source_map` | Enable generation of source maps (enabled by default) |
| Local Source Maps | `--localmap` | Use local paths for source maps |
| Disable Cache | `-a`, `--no_cache` | Rebuild all packages from scratch |
| Watch | `-w`, `--watch` | Watch for changes to source files and recompile automatically |
| Color | `--color` | Enable colored output (default: enabled for terminals) |

Sources: [tool.go:72-86]()

Additionally, the following global options apply to all commands:

| Option | Flag | Description |
|--------|------|-------------|
| Log Level | `--log_level` | Set compiler log level (debug, info, warn, error, fatal, panic) |
| CPU Profile | `--cpu_profile` | Save GopherJS compiler CPU profile at the given path |
| Alloc Profile | `--alloc_profile` | Save GopherJS compiler allocation profile at the given path |

Sources: [tool.go:538-543]()

## Build Command

The `build` command compiles Go packages and their dependencies into JavaScript files.

```
gopherjs build [options] [packages]
```

The build command accepts the common options listed above, plus:

| Option | Flag | Description |
|--------|------|-------------|
| Output | `-o`, `--output` | Output file name (default: package name + .js) |

Sources: [tool.go:88-173]()

The build command supports both building by package import path and building individual Go files:

```
gopherjs build github.com/user/project    # Build a package
gopherjs build main.go helper.go          # Build specific Go files
```

### Build Process

```mermaid
flowchart TD
    BuildCmd["gopherjs build"] --> ParseArgs["Parse arguments and flags"]
    ParseArgs --> NewSession["Create new Session"]
    NewSession --> CheckMode{"Build mode?"}
    
    CheckMode -->|"Files"| BuildFiles["Build individual files"]
    CheckMode -->|"Package"| ImportPkg["Import package"]
    
    ImportPkg --> BuildProject["Build project"]
    BuildFiles --> BuildProject
    
    BuildProject --> LoadPackages["Load and parse packages"]
    LoadPackages --> ParseAndAugment["Parse and augment source files"]
    ParseAndAugment --> PrepareAllSources["Prepare all sources"]
    PrepareAllSources --> CompilePackages["Compile packages to archives"]
    CompilePackages --> WriteCommandPackage["Write final JS output"]
```

Sources: [tool.go:97-164](), [build/build.go:912-941](), [build/build.go:1225-1258]()

## Install Command

The `install` command compiles and installs packages and dependencies.

```
gopherjs install [options] [packages]
```

The install command is similar to the build command but places the compiled JavaScript in the appropriate installation directory. For executable packages, the output is placed in:

1. `$GOBIN` directory, if set
2. `$GOPATH/bin` directory, if GOPATH is set
3. `$HOME/go/bin` directory, otherwise

For non-executable packages, the output is placed in the package's obj directory.

Sources: [tool.go:175-236](), [build/build.go:725-740]()

## Run Command

The `run` command compiles and executes a Go program.

```
gopherjs run [options] [gofiles...] [arguments...]
```

The run command compiles the specified Go files or package and immediately executes the resulting JavaScript using Node.js. Additional arguments are passed to the program.

```mermaid
flowchart TD
    RunCmd["gopherjs run"] --> CompileTemp["Compile to temporary file"]
    CompileTemp --> ExecuteNode["Execute with Node.js"]
    ExecuteNode --> CleanupTemp["Clean up temporary files"]
    
    subgraph "Node.js Execution"
        NodeArgs["Set Node.js args:\n--enable-source-maps\n--stack_size"]
        RunJS["Run JavaScript"]
    end
    
    ExecuteNode --> NodeArgs
    NodeArgs --> RunJS
```

Sources: [tool.go:259-302](), [tool.go:816-881]()

## Test Command

The `test` command runs tests for Go packages compiled to JavaScript.

```
gopherjs test [options] [packages]
```

The test command supports standard Go test flags:

| Option | Flag | Description |
|--------|------|-------------|
| Bench | `--bench` | Run benchmarks matching the regular expression |
| Benchtime | `--benchtime` | Specify benchmark duration |
| Count | `--count` | Run each test n times |
| Run | `--run` | Run only tests matching the regular expression |
| Short | `--short` | Tell tests to run in short mode |
| Verbose | `-v`, `--verbose` | Log all tests |
| Compile Only | `-c`, `--compileonly` | Compile tests without running them |
| Output | `-o`, `--output` | Specify output file name for test binary |
| Parallel | `-p`, `--parallel` | Control parallel test execution |

The test command:
1. Compiles the package along with its tests
2. Generates a synthetic `testmain` package
3. Compiles the testmain package to JavaScript
4. Executes the tests using Node.js

Sources: [tool.go:304-467](), [build/build.go:953-989]()

## Serve Command

The `serve` command provides an HTTP server that compiles Go code on-the-fly.

```
gopherjs serve [options] [root]
```

The serve command accepts the common options, plus:

| Option | Flag | Description |
|--------|------|-------------|
| HTTP | `--http` | HTTP bind address to serve (default: `:8080`) |

```mermaid
flowchart TD
    ServeCmd["gopherjs serve"] --> StartHTTP["Start HTTP server"]
    StartHTTP --> HandleRequest["Handle request"]
    
    HandleRequest --> CheckReq{"Request type?"}
    CheckReq -->|"package.js"| CompileOnDemand["Compile package on demand"]
    CheckReq -->|"package.js.map"| ServeSourceMap["Serve source map"]
    CheckReq -->|"index.html"| ServeIndex["Serve index.html"]
    CheckReq -->|"Other files"| ServeSourceFiles["Serve source files"]
    
    CompileOnDemand --> BuildProject["Build project"]
    BuildProject --> GenerateJS["Generate JavaScript"]
    GenerateJS --> GenerateSourceMap["Generate source map"]
```

The serve command creates a development HTTP server that:
1. Serves your Go source code and compiled JavaScript
2. Compiles Go packages on-demand when they are requested
3. Automatically generates source maps
4. Provides a basic HTML file for running the application in a browser

This is particularly useful during development as it eliminates the need for manual compilation.

Sources: [tool.go:469-510](), [tool.go:606-716]()

## Get Command

The `get` command downloads and installs packages and dependencies.

```
gopherjs get [options] [packages]
```

The get command is similar to `go get` followed by `gopherjs install`. It:
1. Downloads the specified packages and dependencies using `go get -d`
2. Compiles and installs them using GopherJS

Sources: [tool.go:250-257](), [tool.go:199-206]()

## Doc Command

The `doc` command displays documentation for the requested package, method, or symbol.

```
gopherjs doc [arguments]
```

The doc command is a wrapper around `go doc` that sets the appropriate environment variables to view documentation for JavaScript-compiled packages.

Sources: [tool.go:238-248]()

## Version Command

The `version` command prints the GopherJS compiler version.

```
gopherjs version
```

Sources: [tool.go:512-519]()

## Clean Command

The `clean` command clears the GopherJS build cache.

```
gopherjs clean
```

This removes cached compiled packages, forcing them to be recompiled the next time they are needed.

Sources: [tool.go:521-527]()

## Watch Mode

Several commands (`build`, `install`, and `serve`) support a watch mode via the `-w` or `--watch` flag. When this flag is enabled, GopherJS watches for changes to source files and automatically recompiles the affected packages.

```mermaid
flowchart TD
    Command["gopherjs command --watch"] --> Execute["Execute command once"]
    Execute --> SetupWatcher["Set up file watcher"]
    SetupWatcher --> WaitChange["Wait for file changes"]
    
    WaitChange --> FileChanged{"File changed?"}
    FileChanged -->|"Yes"| ClearCache["Clear cache"]
    ClearCache --> Execute
    
    FileChanged -->|"No"| WaitChange
```

When a file is modified:
1. GopherJS clears cached compilations
2. The package is recompiled
3. In serve mode, subsequent requests will get the updated JavaScript

This provides a seamless development experience when actively modifying code.

Sources: [tool.go:85-86](), [build/build.go:797-804](), [build/build.go:1300-1330]()

## Integration With Node.js

GopherJS relies on Node.js for executing JavaScript code when using the `run` and `test` commands. GopherJS configures Node.js with the following options:

1. Enables source maps for better error reporting using `--enable-source-maps`
2. Sets appropriate stack size with `--stack_size` to accommodate deep recursion in Go programs
3. Manages goroutine and channel implementations through the JavaScript runtime

```mermaid
flowchart TD
    RunJS["Run JavaScript with Node.js"] --> SetupNodeArgs["Set up Node.js arguments"]
    SetupNodeArgs --> EnableSourceMaps["Enable source maps"]
    SetupNodeArgs --> ConfigureStack["Configure stack size"]
    
    ConfigureStack --> DetermineLimit["Determine stack size limit"]
    DetermineLimit --> CreateNodeProcess["Create Node.js process"]
    
    CreateNodeProcess --> ExecuteJS["Execute JavaScript"]
    ExecuteJS --> CaptureOutput["Capture stdout/stderr"]
    CaptureOutput --> HandleExit["Handle exit code"]
```

Sources: [tool.go:816-870]()

## Environment Variables

GopherJS recognizes several environment variables that control its behavior:

| Variable | Description |
|----------|-------------|
| `GOPATH` | The Go path for finding packages |
| `GOBIN` | Directory where executables are installed |
| `GOPHERJS_GOROOT` | Override for finding the Go standard library |
| `SOURCE_MAP_SUPPORT` | Controls source map support (default: enabled) |

Sources: [build/build.go:40-51](), [tool.go:818-819]()

## Execution Model

```mermaid
flowchart TD
    subgraph "GopherJS Tool Flow"
        CLI["gopherjs CLI"] --> Session["Create Session"]
        Session --> BuildProject["Build Project"]
        BuildProject --> ImportPackages["Import Packages"]
        ImportPackages --> ParseAugment["Parse & Augment Files"]
        ParseAugment --> Compile["Compile"]
        Compile --> WriteOutput["Write Output"]
    end

    subgraph "Core Components"
        Session -.-> BuildContext["Build Context"]
        BuildContext -.-> "GOOS=js\nGOARCH=ecmascript"
        
        ImportPackages -.-> PackageData["PackageData"]
        PackageData -.-> "Manage package info\nand dependencies"
        
        Compile -.-> Archive["Generate Archive"]
        Archive -.-> "Intermediate compilation output"
        
        WriteOutput -.-> JavaScript["Generate JavaScript"]
        JavaScript -.-> "Final output file"
    end
```

Sources: [tool.go:65-587](), [build/build.go:598-625](), [build/build.go:771-814]()

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build_test.go](build/build_test.go)
- [compiler/astutil/astutil.go](compiler/astutil/astutil.go)
- [compiler/astutil/astutil_test.go](compiler/astutil/astutil_test.go)
- [compiler/internal/symbol/symbol_test.go](compiler/internal/symbol/symbol_test.go)
- [compiler/natives/src/runtime/runtime.go](compiler/natives/src/runtime/runtime.go)
- [compiler/typesutil/typenames.go](compiler/typesutil/typenames.go)
- [compiler/typesutil/typenames_test.go](compiler/typesutil/typenames_test.go)
- [internal/srctesting/srctesting_test.go](internal/srctesting/srctesting_test.go)
- [tests/js_test.go](tests/js_test.go)
- [tests/numeric_test.go](tests/numeric_test.go)

</details>



## Purpose and Overview

This page explains how GopherJS manages, augments, and overrides Go packages during the compilation process. Package management in GopherJS focuses primarily on handling standard library packages and providing JavaScript-compatible implementations for Go's standard library functions. For information about the overall build system, see [Build System](#3).

GopherJS employs a sophisticated system of package augmentation and replacement to ensure Go code can run correctly in JavaScript environments, where certain low-level operations are not directly translatable.

## Native Package Augmentation

GopherJS provides JavaScript-compatible implementations of many standard library packages through an "overlay" mechanism that augments or replaces portions of the original Go code.

```mermaid
flowchart TD
    subgraph "Go Standard Library"
        GoStdLib["Original Go Package"]
    end

    subgraph "GopherJS Native Implementations"
        NativeImpl["Native Overlay\n(JavaScript-compatible\nimplementation)"]
    end

    subgraph "Build Process"
        LoadPkg["Load Package"]
        CheckNative["Check for Native Implementation"]
        ApplyNative["Apply Native Overlay"]
        Augment["Process Directives\nand Augment"]
        PruneImports["Prune Unused Imports"]
    end

    GoStdLib --> LoadPkg
    LoadPkg --> CheckNative
    CheckNative --> |"Native exists"| ApplyNative
    CheckNative --> |"No native"| PruneImports
    NativeImpl --> ApplyNative
    ApplyNative --> Augment
    Augment --> PruneImports
```

Sources: [build/build_test.go:11-29](), [compiler/natives/src/runtime/runtime.go:1-15](), [compiler/astutil/astutil.go:1-14]()

### How Natives Are Organized

Native implementations are stored in the `compiler/natives/src` directory, mirroring the structure of Go's standard library. For example, the native implementation of the `runtime` package is found at `compiler/natives/src/runtime/runtime.go`.

These native implementations provide JavaScript-compatible alternatives to Go's standard library functions that cannot be directly translated to JavaScript or need special handling in a browser environment.

```mermaid
graph TD
    subgraph "GopherJS Compiler"
        Compiler["compiler/"]
        Natives["natives/"]
        Src["src/"]
        Runtime["runtime/"]
        Sync["sync/"]
        TimeDir["time/"]
        OtherPkgs["other packages..."]
        
        RuntimeGo["runtime.go"]
        SyncGo["sync.go"]
        TimeGo["time.go"]
    end
    
    Compiler --> Natives
    Natives --> Src
    Src --> Runtime
    Src --> Sync
    Src --> TimeDir
    Src --> OtherPkgs
    Runtime --> RuntimeGo
    Sync --> SyncGo
    TimeDir --> TimeGo
```

Sources: [compiler/natives/src/runtime/runtime.go:1-15]()

## Directive-Based Control

GopherJS uses special directives in comments to control how Go code is translated to JavaScript. These directives provide fine-grained control over the augmentation process.

### Available Directives

1. **`//gopherjs:keep-original`**: Preserves the original function and makes it accessible via a renamed version with a `_gopherjs_original_` prefix.
2. **`//gopherjs:purge`**: Removes code from the compiled output. This is useful for removing code that doesn't make sense in JavaScript or uses unsupported features.
3. **`//gopherjs:override-signature`**: Replaces a function's signature with a JavaScript-compatible version, particularly useful for handling generics.

```mermaid
graph TD
    subgraph "Original Go Code"
        OrigFunc["Original Function"]
        OrigType["Original Type"]
    end
    
    subgraph "Directives"
        KeepDir["//gopherjs:keep-original"]
        PurgeDir["//gopherjs:purge"]
        OverrideDir["//gopherjs:override-signature"]
    end
    
    subgraph "Resulting Code"
        KeptFunc["_gopherjs_original_Func"]
        PurgedCode["(Code Removed)"]
        NewSignature["Function with New Signature"]
    end
    
    OrigFunc --> KeepDir
    KeepDir --> KeptFunc
    
    OrigType --> PurgeDir
    PurgeDir --> PurgedCode
    
    OrigFunc --> OverrideDir
    OverrideDir --> NewSignature
```

Sources: [compiler/astutil/astutil.go:147-190](), [build/build_test.go:132-452]()

### Example of Directive Processing

When GopherJS encounters a directive like `//gopherjs:keep-original` before a function declaration, it preserves the original function by renaming it with a `_gopherjs_original_` prefix. This allows the native implementation to provide a new function with the original name while still allowing access to the original implementation.

The `//gopherjs:purge` directive causes code to be completely removed from the output, which is useful for removing features that are not supported in JavaScript environments.

The `//gopherjs:override-signature` directive allows replacing a function's signature with a different one, which is particularly useful for handling generics or complex Go types that don't translate well to JavaScript.

Sources: [build/build_test.go:454-740](), [compiler/astutil/astutil.go:147-190]()

## Import Management

GopherJS carefully manages imports in native packages to ensure they don't add extra dependencies beyond what the original packages imported, which could increase output size.

```mermaid
flowchart LR
    subgraph "Package Processing"
        Parse["Parse Go Code"]
        Augment["Apply Native Overlay"]
        ProcessDirs["Process Directives"]
        PruneImports["Prune Unused Imports"]
    end

    Parse --> Augment
    Augment --> ProcessDirs
    ProcessDirs --> PruneImports
    
    subgraph "Special Import Handling"
        SyncPkg["sync package"]
        NoSyncPkg["github.com/gopherjs/gopherjs/nosync"]
        EmptyFile["Empty File\n(Prune All Imports)"]
        UnsafeImport["_unsafe import\n(Preserved for directives)"]
    end
    
    SyncPkg -->|"Replaced with"| NoSyncPkg
    ProcessDirs -->|"If file empty"| EmptyFile
    ProcessDirs -->|"If has go: directives"| UnsafeImport
```

Sources: [build/build_test.go:20-130](), [compiler/astutil/astutil.go:78-109]()

### Special Cases

1. **sync package**: Automatically replaced with `github.com/gopherjs/gopherjs/nosync` to provide JavaScript-compatible alternatives.
2. **unsafe package**: Import is preserved when needed for Go compiler directives like `//go:linkname`.
3. **Empty files**: All imports are removed from files that end up empty after directive processing.

Sources: [build/build_test.go:48-51](), [build/build_test.go:674-715]()

## Package Processing Flow

The entire package processing flow in GopherJS follows these steps:

```mermaid
flowchart TD
    LoadPkg["Load Package"] --> ParseFiles["Parse Into AST"]
    ParseFiles --> CheckNative["Check for Native Implementation"]
    
    CheckNative -->|"Native exists"| ApplyOverlay["Apply Native Overlay"]
    CheckNative -->|"No native"| GenerateJS["Generate JavaScript"]
    
    ApplyOverlay --> ProcessDirectives["Process Directives"]
    ProcessDirectives --> AugmentOriginal["Augment Original Code"]
    AugmentOriginal --> PruneImports["Prune Unused Imports"]
    PruneImports --> GenerateJS
    
    subgraph "Directive Processing"
        direction LR
        KeepOrig["Process keep-original"]
        Purge["Process purge"]
        OverrideSig["Process override-signature"]
    end
    
    ProcessDirectives --> KeepOrig
    KeepOrig --> Purge
    Purge --> OverrideSig
```

Sources: [build/build_test.go:93-117](), [compiler/astutil/astutil.go:147-190]()

## Testing and Validation

GopherJS includes extensive tests to ensure the package management system works correctly, particularly focusing on:

1. Verifying that native implementations don't add extra imports
2. Ensuring directive processing works as expected
3. Checking that special cases like the `sync` package are handled correctly

The test suite uses example code patterns to verify each directive's behavior and confirm that import pruning operates correctly.

### Import Constraints

One crucial aspect of GopherJS's package management is ensuring that native implementations don't import packages that the original Go packages don't already import. This constraint helps minimize generated JavaScript size and prevents unexpected dependencies.

```mermaid
graph TD
    subgraph "Original Package"
        OrigImports["Original Imports"]
    end
    
    subgraph "Native Implementation"
        NativeImports["Native Imports"]
    end
    
    subgraph "Validation"
        CheckImports["Check Native Imports\nAre Subset of Original"]
        TestResult["Test Result"]
    end
    
    OrigImports --> CheckImports
    NativeImports --> CheckImports
    CheckImports -->|"Valid if subset"| TestResult
```

Sources: [build/build_test.go:20-81]()

## Summary

GopherJS's package management system is built around the concept of native overlays that provide JavaScript-compatible implementations of Go packages. This system is controlled by directives that determine how code is preserved, modified, or removed during the compilation process.

The careful handling of imports and the structured approach to package augmentation ensure that generated JavaScript code remains as small and efficient as possible while maintaining compatibility with the Go standard library's API.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/runtime/runtime.go](compiler/natives/src/runtime/runtime.go)
- [compiler/prelude/prelude.go](compiler/prelude/prelude.go)
- [tests/js_test.go](tests/js_test.go)
- [tests/misc_test.go](tests/misc_test.go)
- [tests/numeric_test.go](tests/numeric_test.go)

</details>



The GopherJS Runtime System is the JavaScript execution environment that supports compiled Go code. It provides JavaScript implementations of Go's core runtime features such as goroutines, concurrency primitives, type system, and memory management. This document gives an overview of the runtime architecture; for detailed information about specific subsystems, see [Go Type System in JavaScript](#4.1), [Goroutines and Concurrency](#4.2), and [JavaScript Interoperability](#4.3).

## Runtime Architecture

The GopherJS runtime consists of several JavaScript modules that together provide a complete implementation of Go's runtime capabilities in a browser or Node.js environment.

```mermaid
graph TD
    subgraph "GopherJS Runtime Components"
        Prelude["Prelude\n(Core Runtime)"]
        Types["Types\n(Type System)"]
        Numeric["Numeric\n(Number Operations)"]
        JSMapping["JSMapping\n(Go-JS Conversion)"]
        Goroutines["Goroutines\n(Concurrency Model)"]
    end
    
    subgraph "JavaScript Environment"
        Browser["Browser APIs"]
        NodeJS["Node.js Runtime"]
        DOM["DOM APIs"]
    end
    
    subgraph "Generated Code"
        UserCode["Compiled Go Code"]
    end
    
    Prelude --> Types
    Prelude --> Numeric
    Prelude --> JSMapping
    Prelude --> Goroutines
    
    UserCode --> Prelude
    JSMapping --> Browser
    JSMapping --> NodeJS
    JSMapping --> DOM
```

Sources: [compiler/prelude/prelude.go:10-26]()

The runtime is structured as a set of JavaScript files that are combined into a single "Prelude" that's included at the beginning of every compiled GopherJS program. This prelude contains:

1. **Base Prelude (prelude.js)**: Core runtime functionality and utility functions
2. **Types (types.js)**: Implementation of Go's type system in JavaScript
3. **Numeric (numeric.js)**: Handling of Go's numeric types and operations
4. **JS Mapping (jsmapping.js)**: Conversion between Go and JavaScript values
5. **Goroutines (goroutines.js)**: Implementation of Go's concurrency model

The combined JavaScript code can be optionally minified for production use.

Sources: [compiler/prelude/prelude.go:28-48]()

## Go Runtime Package Implementation

GopherJS provides native JavaScript implementations of functions from Go's `runtime` package, allowing idiomatic Go code that uses these functions to work correctly when compiled to JavaScript.

```mermaid
flowchart LR
    subgraph "Go Code"
        RuntimeAPI["runtime.* API Calls"]
    end
    
    subgraph "GopherJS Runtime"
        JSImplementation["JavaScript\nImplementations"]
    end
    
    subgraph "Key Implemented Functions"
        Goexit["runtime.Goexit()"]
        Gosched["runtime.Gosched()"]
        NumGoroutine["runtime.NumGoroutine()"]
        GC["runtime.GC()"]
        GOMAXPROCS["runtime.GOMAXPROCS()"]
        Stack["runtime.Stack()"]
        Caller["runtime.Caller()"]
    end
    
    RuntimeAPI --> JSImplementation
    JSImplementation --> Goexit
    JSImplementation --> Gosched
    JSImplementation --> NumGoroutine
    JSImplementation --> GC
    JSImplementation --> GOMAXPROCS
    JSImplementation --> Stack
    JSImplementation --> Caller
```

Sources: [compiler/natives/src/runtime/runtime.go:10-14](), [compiler/natives/src/runtime/runtime.go:315-332]()

The runtime provides implementations for functions such as:

- `runtime.Goexit()`: Terminates the current goroutine
- `runtime.Gosched()`: Yields control to other goroutines
- `runtime.NumGoroutine()`: Returns the number of active goroutines
- `runtime.GOMAXPROCS()`: Set/get the maximum number of CPUs (always returns 1 in JavaScript)
- Stack trace functions: `runtime.Caller()`, `runtime.Callers()`, `runtime.Stack()`

Some runtime features have minimal or no implementation due to JavaScript environment limitations:

- `runtime.GC()`: No-op function as JavaScript handles garbage collection
- `runtime.SetFinalizer()`: Not fully implemented
- `runtime.ReadMemStats()`: Minimal stub implementation

Sources: [compiler/natives/src/runtime/runtime.go:315-394]()

## Goroutine Execution

The JavaScript runtime implements Go's concurrency model using a cooperative scheduler. Goroutines are transformed into state machines that can be paused and resumed.

```mermaid
flowchart TD
    subgraph "Goroutine Scheduler"
        Scheduler["$go\nScheduler"]
        Ready["Ready\nQueue"]
        Sleeping["Sleeping\nQueue"]
        Current["Currently\nExecuting"]
    end
    
    subgraph "Goroutine Creation"
        GoStatement["go statement"]
        NewGoroutine["$go\nCreate New Goroutine"]
        IncrementCounter["$totalGoroutines++"]
    end
    
    subgraph "Blocking Operations"
        Channel["Channel Operations"]
        Time["Time.Sleep"]
        Block["Blocking Call"]
        Unwind["Unwind Stack"]
        SaveState["Save Goroutine State"]
    end
    
    GoStatement --> NewGoroutine
    NewGoroutine --> IncrementCounter
    NewGoroutine --> Ready
    
    Scheduler --> Ready
    Ready --> Current
    Current --> Block
    Block --> Unwind
    Unwind --> SaveState
    SaveState --> Sleeping
    
    Channel --> Block
    Time --> Block
    
    Sleeping --> Ready
```

Sources: [tests/misc_test.go:85-99](), [tests/misc_test.go:301-317](), [compiler/natives/src/runtime/runtime.go:317-327]()

Key aspects of the goroutine implementation:

1. **Scheduling**: JavaScript is single-threaded, so goroutines are scheduled cooperatively
2. **State Management**: Goroutines can be suspended and resumed at specific points
3. **Blocking Operations**: Operations like channel communications and sleep are implemented to support cooperative scheduling
4. **Goroutine Exit**: Implemented via `$curGoroutine.exit = true` and throwing an exception to unwind the stack

The `runtime.Gosched()` function uses JavaScript's `setTimeout` with a 0ms delay to yield control, allowing other goroutines to execute:

```javascript
// Simplified implementation of runtime.Gosched()
function Gosched() {
    // Create a channel that will be closed after a setTimeout
    setTimeout(function() { 
        // Close the channel, allowing the goroutine to continue
    }, 0);
    // Wait on the channel, effectively yielding control
}
```

Sources: [compiler/natives/src/runtime/runtime.go:324-328]()

## Type System and Reflection

Go's rich type system and reflection capabilities are implemented in JavaScript through a combination of runtime type information and helper functions.

```mermaid
flowchart LR
    subgraph "Go Types"
        basic["Basic Types\n(int, string, etc.)"]
        struct["Struct Types"]
        interface["Interface Types"]
        slice["Slice Types"]
        map["Map Types"]
        func["Function Types"]
    end
    
    subgraph "Runtime Type Operations"
        assert["$assertType"]
        convert["Type Conversion"]
        typeSwitch["Type Switches"]
        reflection["Reflection API"]
    end
    
    subgraph "Type Errors"
        typeAssertionError["TypeAssertionError"]
        interfaceError["Interface Conversion Error"]
    end
    
    basic --> assert
    struct --> assert
    interface --> assert
    slice --> assert
    map --> assert
    func --> assert
    
    assert --> typeAssertionError
    convert --> interfaceError
    typeSwitch --> assert
    reflection --> convert
```

Sources: [compiler/natives/src/runtime/runtime.go:17-69](), [tests/misc_test.go:705-724]()

The runtime implements:

1. **Type Assertion**: Validates type compatibility at runtime
2. **Interface Conversion**: Checks if types implement required methods
3. **Error Handling**: Provides detailed error messages for type mismatches
4. **Reflection API**: JavaScript implementation of Go's reflect package

When an interface conversion fails, the runtime generates appropriate error messages with the same format as Go:

```
interface conversion: int is not tests.I: missing method Get
```

Sources: [compiler/natives/src/runtime/runtime.go:45-69](), [tests/misc_test.go:705-724]()

## JavaScript Interoperability

The runtime provides bidirectional interoperability between Go and JavaScript through the `js` package and internal conversion mechanisms.

```mermaid
graph TD
    subgraph "Go to JavaScript Conversion"
        GoValue["Go Value"]
        externalize["$externalize"]
        JSValue["JavaScript Value"]
    end
    
    subgraph "JavaScript to Go Conversion"
        JSValue2["JavaScript Value"]
        internalize["$internalize"]
        GoValue2["Go Value"]
    end
    
    subgraph "Wrapper Methods"
        MakeWrapper["js.MakeWrapper"]
        MakeFullWrapper["js.MakeFullWrapper"]
        JSObject["js.Object"]
    end
    
    GoValue --> externalize
    externalize --> JSValue
    
    JSValue2 --> internalize
    internalize --> GoValue2
    
    GoStruct["Go Struct"] --> MakeWrapper
    MakeWrapper --> JSObject
    GoStruct --> MakeFullWrapper
    MakeFullWrapper --> JSObject
```

Sources: [tests/js_test.go:52-107](), [tests/js_test.go:567-710]()

The interoperability layer handles:

1. **Value Conversion**: Converting between Go and JavaScript value types
2. **Method Wrapping**: Making Go methods callable from JavaScript
3. **JS Object Access**: Providing access to JavaScript objects and their properties
4. **Type Mapping**: Mapping between Go types and their JavaScript representations

Special handling exists for various Go types:

- **Slices**: Go slices become JavaScript arrays or typed arrays
- **Maps**: Go maps become JavaScript objects
- **Structs**: Go structs become JavaScript objects with properties
- **Functions**: Go functions are wrapped to handle parameter and return value conversions

Sources: [tests/js_test.go:772-830](), [tests/numeric_test.go:101-122]()

## Error Handling and Stack Traces

The runtime implements Go's error handling and stack trace capabilities in JavaScript.

```mermaid
flowchart TD
    subgraph "Error Handling"
        Panic["panic()"]
        Recover["recover()"]
        JSError["JavaScript Error"]
        GoError["Go Error"]
    end
    
    subgraph "Stack Traces"
        JSStack["JavaScript\nStack Trace"]
        ParseStack["Parse Stack"]
        GoStack["Go-compatible\nStack Trace"]
        Caller["runtime.Caller()"]
        Callers["runtime.Callers()"]
    end
    
    Panic --> JSError
    JSError --> Recover
    Recover --> GoError
    
    JSStack --> ParseStack
    ParseStack --> GoStack
    GoStack --> Caller
    GoStack --> Callers
```

Sources: [compiler/natives/src/runtime/runtime.go:109-290]()

The runtime implements:

1. **panic/recover**: Go's panic/recover mechanism using JavaScript exceptions
2. **Stack Traces**: Parsing JavaScript stack traces to provide Go-compatible stack information
3. **Error Types**: Runtime errors similar to Go's standard library

The stack trace implementation adapts JavaScript stack traces to match Go's conventions:

- Translates JavaScript function names to their Go equivalents
- Hides implementation details that wouldn't be visible in native Go
- Provides source file and line number information

Sources: [compiler/natives/src/runtime/runtime.go:135-239]()

## Conclusion

The GopherJS Runtime System provides a comprehensive JavaScript implementation of Go's runtime environment, enabling Go code to run effectively in browsers and Node.js. It implements goroutines, channels, the type system, error handling, and other Go-specific features while providing interoperability with JavaScript.

The runtime is the foundation that makes it possible to write idiomatic Go code that seamlessly compiles to JavaScript, maintaining Go's behavior and semantics while leveraging the reach and capabilities of JavaScript platforms.

For more detailed information about specific aspects of the runtime, refer to the specialized pages:
- [Go Type System in JavaScript](#4.1)
- [Goroutines and Concurrency](#4.2)
- [JavaScript Interoperability](#4.3)

Sources: [compiler/prelude/prelude.go:10-26]()

---

# Page: Go Type System in JavaScript

# Go Type System in JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/os/file.go](compiler/natives/src/os/file.go)
- [compiler/prelude/goroutines.js](compiler/prelude/goroutines.js)
- [compiler/prelude/jsmapping.js](compiler/prelude/jsmapping.js)
- [compiler/prelude/numeric.js](compiler/prelude/numeric.js)
- [compiler/prelude/prelude.go](compiler/prelude/prelude.go)
- [compiler/prelude/prelude.js](compiler/prelude/prelude.js)
- [compiler/prelude/types.js](compiler/prelude/types.js)
- [tests/map_js_test.go](tests/map_js_test.go)
- [tests/misc_test.go](tests/misc_test.go)

</details>



This page explains how GopherJS implements Go's type system in JavaScript. For information about goroutines and concurrency, see [Goroutines and Concurrency](#4.2). For details on JavaScript interoperability, see [JavaScript Interoperability](#4.3).

## Overview

GopherJS translates Go's static type system into a dynamic JavaScript environment. This is one of the core components of the runtime system, enabling Go's type safety, method dispatch, and interface implementations to work correctly in JavaScript.

```mermaid
flowchart TD
    subgraph "Go Types" 
        GoBasic["Basic Types\n(int, string, etc.)"]
        GoComplex["Complex Types\n(struct, array, slice, etc.)"]
        GoInterface["Interfaces"]
    end
    
    subgraph "JavaScript Implementation"
        JSType["$newType Constructor"]
        TypeObjects["JavaScript Type Objects"]
        Methods["Method Tables"]
        Interfaces["Interface Tables"]
        Assertions["Type Assertions"]
    end
    
    GoBasic --> JSType
    GoComplex --> JSType
    GoInterface --> JSType
    
    JSType --> TypeObjects
    TypeObjects --> Methods
    TypeObjects --> Interfaces
    TypeObjects --> Assertions
```

Sources: [compiler/prelude/types.js:1-769](), [compiler/prelude/jsmapping.js:1-433]()

## Type Representation

### Kind System

Go types are identified by numeric kind constants in the JavaScript implementation. Each kind represents a different Go type category and determines how the type behaves.

| Kind Constant | Value | Go Type |
|--------------|-------|---------|
| `$kindBool` | 1 | `bool` |
| `$kindInt` | 2 | `int` |
| `$kindInt8` | 3 | `int8` |
| ... | ... | ... |
| `$kindArray` | 17 | Arrays |
| `$kindChan` | 18 | Channels |
| `$kindFunc` | 19 | Functions |
| `$kindInterface` | 20 | Interfaces |
| `$kindMap` | 21 | Maps |
| `$kindPtr` | 22 | Pointers |
| `$kindSlice` | 23 | Slices |
| `$kindString` | 24 | `string` |
| `$kindStruct` | 25 | Structs |
| `$kindUnsafePointer` | 26 | `unsafe.Pointer` |

Sources: [compiler/prelude/types.js:1-26]()

### Type Creation

All Go types are created using the `$newType` function, which constructs type objects with appropriate behaviors based on the kind.

```mermaid
flowchart TD
    NewType["$newType(size, kind, string, named, pkg, exported, constructor)"]
    
    subgraph "Type Construction"
        TypeSwitch["Switch on kind"]
        Constructor["Create constructor function"]
        AddCommon["Add common properties\n- id\n- size\n- kind\n- string\n- methods"]
        SetZero["Define zero() function"]
    end
    
    subgraph "Kind-Specific Initialization"
        direction LR
        InitArray["Array: init(elem, len)"]
        InitPtr["Pointer: init(elem)"]
        InitStruct["Struct: init(pkgPath, fields)"]
        InitInterface["Interface: init(methods)"]
        InitSlice["Slice: init(elem)"]
        InitMap["Map: init(key, elem)"]
        InitChan["Channel: init(elem, sendOnly, recvOnly)"]
        InitFunc["Function: init(params, results, variadic)"]
    end
    
    NewType --> TypeSwitch
    TypeSwitch --> Constructor
    Constructor --> AddCommon
    AddCommon --> SetZero
    SetZero --> InitArray
    SetZero --> InitPtr
    SetZero --> InitStruct
    SetZero --> InitInterface
    SetZero --> InitSlice
    SetZero --> InitMap
    SetZero --> InitChan
    SetZero --> InitFunc
```

Sources: [compiler/prelude/types.js:71-397]()

## Basic Type Implementation 

Basic Go types are represented as JavaScript objects with a wrapped value. These include boolean, numeric, and string types.

```javascript
// Basic type definition example
var $Bool = $newType(1, $kindBool, "bool", true, "", false, null);
var $Int = $newType(4, $kindInt, "int", true, "", false, null);
var $String = $newType(8, $kindString, "string", true, "", false, null);
```

When the kind is a basic type (boolean, integer, float, string), the constructor function wraps the primitive JavaScript value:

```javascript
typ = function (v) { this.$val = v; };
typ.wrapped = true;
```

For more complex basic types like int64 or complex numbers, specialized constructors are used to maintain the precise semantics of Go:

```javascript
// For int64
typ = function (high, low) {
    this.$high = (high + Math.floor(Math.ceil(low) / 4294967296)) >> 0;
    this.$low = low >>> 0;
    this.$val = this;
};
```

Sources: [compiler/prelude/types.js:74-137](), [compiler/prelude/types.js:465-482]()

## Complex Type Implementation

### Arrays

Arrays in Go are fixed-length sequences. In JavaScript, they're represented by either native JavaScript arrays or typed arrays (for basic numeric types).

Key aspects of array implementation:
- Uses `$nativeArray` function to determine the appropriate array type based on element kind
- Provides specialized copy and comparison operations
- Includes pointer semantics for array elements

Sources: [compiler/prelude/types.js:139-158](), [compiler/prelude/types.js:519-529]()

### Slices

Slices are implemented as objects with four properties:
- `$array`: The underlying array
- `$offset`: Starting index in the array
- `$length`: Number of elements
- `$capacity`: Maximum number of elements

```javascript
typ = function (array) {
    if (array.constructor !== typ.nativeArray) {
        array = new typ.nativeArray(array);
    }
    this.$array = array;
    this.$offset = 0;
    this.$length = array.length;
    this.$capacity = array.length;
    this.$val = this;
};
```

Sources: [compiler/prelude/types.js:219-235](), [compiler/prelude/types.js:656-681]()

### Maps

Maps are implemented using JavaScript `Map` objects, with special handling for key types:

```javascript
$makeMap = (keyForFunc, entries) => {
    var m = new Map();
    for (var i = 0; i < entries.length; i++) {
        var e = entries[i];
        m.set(keyForFunc(e.k), e);
    }
    return m;
};
```

Each Go map type includes a `keyFor` function that converts the key into a string representation for use as a map key.

Sources: [compiler/prelude/types.js:193-201](), [compiler/prelude/types.js:605-623]()

### Structs

Structs are implemented as JavaScript objects with properties corresponding to the struct fields. The implementation has several key aspects:

- Fields are directly accessible as properties
- Embedded fields are handled through method synthesis
- Struct copying uses field-by-field copying for deep semantics
- Special nil pointer handling with throwing getter/setter

```mermaid
flowchart TD
    StructType["Struct Type"]
    StructPtr["Struct Pointer Type"]
    FieldProps["Field Properties"]
    MethodSynth["Method Synthesizer"]
    
    StructType -- "creates" --> StructPtr
    StructType -- "has" --> FieldProps
    StructType -- "registers" --> MethodSynth
    
    subgraph "Field Operations"
        Copy["field-by-field copy()"]
        KeyFor["keyFor() for map keys"]
        Zero["zero() values"]
    end
    
    subgraph "Method Synthesis"
        EmbeddedFields["Embedded Fields"]
        StructMethods["Struct Methods"]
        PtrMethods["Pointer Methods"]
    end
    
    StructType --> Copy
    StructType --> KeyFor
    StructType --> Zero
    
    MethodSynth --> EmbeddedFields
    EmbeddedFields --> StructMethods
    EmbeddedFields --> PtrMethods
```

Sources: [compiler/prelude/types.js:237-307](), [compiler/prelude/types.js:683-713]()

### Interfaces

Interfaces are implemented through a system of method tables and type checking:

```javascript
typ = { implementedBy: {}, missingMethodFor: {} };
typ.keyFor = $ifaceKeyFor;
typ.init = methods => {
    typ.methods = methods;
    methods.forEach(m => {
        $ifaceNil[m.prop] = $throwNilPointerError;
    });
};
```

When a type is asserted against an interface, the system checks if all required methods are present in the value's type.

Sources: [compiler/prelude/types.js:182-191](), [compiler/prelude/types.js:582-604]()

## Method Sets and Method Resolution

The `$methodSet` function calculates the method set for a type by collecting methods from:
1. The type itself
2. The type's pointer methods (if an indirect reference)
3. Embedded fields (recursively)
4. Embedded interfaces

```mermaid
flowchart TD
    MethodSet["$methodSet(typ)"]
    Cache{{"methodSetCache != null?"}}
    BaseMap["base = {}"]
    Current["current = [{typ, indirect}]"]
    ProcessLoop["Process types in current"]
    
    subgraph "For Each Type"
        CheckNamed{"Is named type?"}
        CollectTypeMethods["Collect type methods"]
        CollectPtrMethods["Collect pointer methods if indirect"]
        
        ProcessStruct{"Is struct?"}
        ProcessInterface{"Is interface?"}
        
        CollectEmbedded["Collect embedded fields"]
        CollectInterfaceMethods["Collect interface methods"]
    end
    
    NextTypes["next = [embedded types]"]
    MergeMethods["Merge methods to base"]
    SortMethods["Sort methods by name"]
    SetCache["Set methodSetCache"]
    
    MethodSet --> Cache
    Cache -->|"Yes"| ReturnCache["Return cache"]
    Cache -->|"No"| BaseMap
    BaseMap --> Current
    Current --> ProcessLoop
    
    ProcessLoop --> CheckNamed
    CheckNamed -->|"Yes"| CollectTypeMethods
    CheckNamed -->|"Yes"| CollectPtrMethods
    
    ProcessLoop --> ProcessStruct
    ProcessStruct -->|"Yes"| CollectEmbedded
    
    ProcessLoop --> ProcessInterface
    ProcessInterface -->|"Yes"| CollectInterfaceMethods
    
    CollectEmbedded --> NextTypes
    CollectTypeMethods --> MergeMethods
    CollectPtrMethods --> MergeMethods
    CollectInterfaceMethods --> MergeMethods
    
    NextTypes --> Current
    MergeMethods --> SortMethods
    SortMethods --> SetCache
    SetCache --> ReturnCache
```

Sources: [compiler/prelude/types.js:399-463]()

## Type Assertions and Conversions

Type assertions are performed with the `$assertType` function, which has different behaviors depending on whether the target type is an interface or concrete type:

```javascript
$assertType = (value, type, returnTuple) => {
    var isInterface = (type.kind === $kindInterface), ok, missingMethod = "";
    // Check if value is nil
    if (value === $ifaceNil) {
        ok = false;
    } 
    // For concrete types, direct constructor comparison
    else if (!isInterface) {
        ok = value.constructor === type;
    } 
    // For interfaces, check method implementation
    else {
        // Implementation detection logic...
    }
    
    // Return result or panic
    if (!ok) {
        if (returnTuple) {
            return [type.zero(), false];
        }
        $panic(/* type assertion error */);
    }
    
    // Return the value
    /* ... */
};
```

For interface assertions, the system:
1. Checks a cache of known implementations
2. If not found, compares the method sets
3. Caches the result for future use

Sources: [compiler/prelude/types.js:715-769]()

## JavaScript Interoperability

The Go type system interfaces with JavaScript through two key functions:

1. `$externalize`: Converts Go values to JavaScript values
2. `$internalize`: Converts JavaScript values to Go values

Each Go type kind has specific conversion logic:

```mermaid
flowchart LR
    subgraph "Go Type System"
        GoValue["Go Value"]
        GoType["Go Type"]
    end
    
    subgraph "JavaScript"
        JSValue["JavaScript Value"]
    end
    
    GoValue -- "$externalize" --> JSValue
    JSValue -- "$internalize" --> GoValue
    GoType -- "Provides conversion rules" --> "$externalize"
    GoType -- "Provides conversion rules" --> "$internalize"
```

Type conversion includes special handling for:
- Wrapped basic types
- Complex numbers
- 64-bit integers
- Structs (converting to/from JavaScript objects)
- Arrays and slices (converting to/from JavaScript arrays)
- Functions (wrapping with parameter/return value conversion)
- Maps (converting to/from JavaScript objects)

Sources: [compiler/prelude/jsmapping.js:23-150](), [compiler/prelude/jsmapping.js:188-408]()

## Runtime Type Information

Each type in GopherJS maintains runtime type information:

- **Basic properties**:
  - `kind`: Numeric kind constant
  - `string`: String representation of the type
  - `size`: Size in bytes
  - `id`: Unique type ID
  - `methods`: Array of methods

- **Kind-specific properties**:
  - Arrays: `elem`, `len`
  - Slices: `elem`, `nativeArray`
  - Maps: `key`, `elem`
  - Structs: `fields`, `pkgPath`
  - Interfaces: `methods`, `implementedBy`

This type information enables dynamic operations like reflection, type assertions, and interface implementation checking.

Sources: [compiler/prelude/types.js:71-397]()

## Type Representation in Testing

The test files show how Go's type system is exercised in JavaScript:

```go
// Testing type conversions
type A struct {
    Value int
}

type B A

a1 := &A{Value: 1}
b1 := (*B)(a1)  // Pointer conversion
b1.Value = 2     
a2 := (*A)(b1)  // Converts back
```

These tests validate that Go's type system behaviors are correctly preserved in the JavaScript implementation, including type conversions, method sets on embedded types, interface implementation, and type assertions.

Sources: [tests/misc_test.go:186-209](), [tests/misc_test.go:500-505](), [tests/misc_test.go:705-724]()

## Zero Values

Each Go type has a defined zero value in JavaScript, implemented through the `zero()` method on the type. The implementation depends on the kind:

| Type Kind | Zero Value |
|-----------|------------|
| Bool | `false` |
| Numeric types | `0` |
| String | `""` (empty string) |
| Complex types | Type-specific object with zero fields |
| Array | Array of element zero values |
| Slice, Pointer | `nil` (type-specific representation) |
| Map, Channel, Interface | `nil` (type-specific representation) |
| Function | Function that throws nil panic |

Sources: [compiler/prelude/types.js:314-382]()

## Conclusion

GopherJS's implementation of Go's type system in JavaScript is a core part of the runtime that enables Go semantics to be preserved in the browser. It provides the foundation for:

1. Type safety in a dynamic environment
2. Method dispatch and inheritance
3. Interface implementation checking
4. Type assertions and conversions
5. JavaScript interoperability

For more details on how this type system interacts with JavaScript, see [JavaScript Interoperability](#4.3).

---

# Page: Goroutines and Concurrency

# Goroutines and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-gopherjs/action.yml](.github/actions/setup-gopherjs/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/measure-size.yml](.github/workflows/measure-size.yml)
- [.github/workflows/publish-size.yml](.github/workflows/publish-size.yml)
- [.golangci.toml](.golangci.toml)
- [compiler/prelude/prelude.go](compiler/prelude/prelude.go)
- [tests/gorepo/gorepo_test.go](tests/gorepo/gorepo_test.go)
- [tests/goroutine_test.go](tests/goroutine_test.go)
- [tests/misc_test.go](tests/misc_test.go)

</details>



This document details how GopherJS implements Go's goroutines and concurrency primitives in JavaScript, which is particularly challenging as JavaScript has a single-threaded execution model while Go's concurrency model relies on lightweight threads. For information about how Go types are represented in JavaScript, see [Go Type System in JavaScript](#4.1). For details on interacting with JavaScript from Go code, see [JavaScript Interoperability](#4.3).

## Overview of GopherJS Concurrency Model

GopherJS translates Go's concurrency primitives (goroutines, channels, select statements, and synchronization mechanisms) into JavaScript code that emulates their behavior. Since JavaScript is single-threaded with an event loop, GopherJS implements cooperative scheduling where goroutines voluntarily yield control.

```mermaid
flowchart TD
    subgraph "JavaScript Runtime"
        EventLoop["JavaScript Event Loop"]
    end
    
    subgraph "GopherJS Runtime"
        Scheduler["Goroutine Scheduler"]
        ReadyQueue["Ready Queue"]
        SleepingQueue["Sleeping Queue"]
        
        Goroutines["Goroutines\n(function + state)"]
        Channels["Channel Implementation"]
        SelectStmt["Select Implementation"]
        
        Scheduler --> ReadyQueue
        Scheduler --> SleepingQueue
        Goroutines --> Scheduler
        Channels --> Scheduler
        SelectStmt --> Channels
    end
    
    GopherJS["GopherJS Compiled Code"] --> Goroutines
    EventLoop --> Scheduler
```

Sources: [compiler/prelude/prelude.go:25-26](), [tests/goroutine_test.go:220-240]()

## Goroutine Implementation

Goroutines in GopherJS are not OS threads or Web Workers. Instead, they are implemented as JavaScript objects containing:

1. The function to execute
2. The current execution state
3. Any deferred functions
4. Panic handling state

When a blocking operation occurs, the goroutine's state is saved, and control returns to the scheduler.

```mermaid
flowchart TD
    Start["Go Statement\ngo func()"] --> CreateGoroutine["Create Goroutine Object"]
    CreateGoroutine --> EnqueueReady["Add to Ready Queue"]
    EnqueueReady --> RunNext["Scheduler Runs Next Goroutine"]
    
    RunNext --> BlockingOp{"Blocking\nOperation?"}
    BlockingOp -->|"Yes"| SaveState["Save Goroutine State"]
    SaveState --> EnqueueSleeping["Add to Sleeping Queue"]
    
    BlockingOp -->|"No"| Continue["Continue Execution"]
    Continue --> Finished{"Finished?"}
    Finished -->|"Yes"| Exit["Exit Goroutine"]
    Finished -->|"No"| RunNext
    
    Unblock["Unblocking Event\n(e.g., channel receive)"] --> WakeUp["Wake Up Goroutine"]
    WakeUp --> EnqueueReady
```

Sources: [tests/goroutine_test.go:302-316](), [tests/misc_test.go:514-517]()

## Scheduler

The GopherJS scheduler manages the execution of goroutines. It maintains two primary queues:

1. **Ready Queue**: Contains goroutines that are ready to execute
2. **Sleeping Queue**: Contains goroutines that are blocked on operations

The scheduler runs as part of the JavaScript event loop and ensures fair execution of goroutines by:
- Executing goroutines from the ready queue
- Periodically yielding to the JavaScript event loop to maintain UI responsiveness
- Moving goroutines between queues as blocking operations complete

```mermaid
sequenceDiagram
    participant EventLoop as "JavaScript Event Loop"
    participant Scheduler as "GopherJS Scheduler"
    participant ReadyQ as "Ready Queue"
    participant SleepingQ as "Sleeping Queue"
    participant G1 as "Goroutine 1"
    participant G2 as "Goroutine 2"
    
    EventLoop->>Scheduler: Invoke
    Scheduler->>ReadyQ: Check for ready goroutines
    ReadyQ-->>Scheduler: Return G1
    Scheduler->>G1: Resume execution
    G1->>Scheduler: Block on channel
    Scheduler->>SleepingQ: Add G1
    Scheduler->>ReadyQ: Check for ready goroutines
    ReadyQ-->>Scheduler: Return G2
    Scheduler->>G2: Execute
    G2->>Scheduler: Unblock G1 (send to channel)
    Scheduler->>SleepingQ: Remove G1
    Scheduler->>ReadyQ: Add G1
    G2->>Scheduler: Complete execution
    Scheduler->>ReadyQ: Check for ready goroutines
    ReadyQ-->>Scheduler: Return G1
    Scheduler->>G1: Resume execution
    G1->>Scheduler: Complete execution
    Scheduler->>EventLoop: Return control
```

Sources: [tests/goroutine_test.go:220-240](), [tests/goroutine_test.go:242-269]()

## Channel Implementation

Channels in GopherJS mirror Go's channel semantics, implementing both buffered and unbuffered communication between goroutines.

### Channel Structure

A GopherJS channel contains:
- A buffer (for buffered channels)
- Queues for blocked senders and receivers
- Status flags (closed state)

### Channel Operations

Channel operations follow these rules:
1. A send on a closed channel causes a panic
2. A receive from a closed channel returns the zero value
3. Unbuffered channels block the sender until a receiver is ready
4. Buffered channels block only when the buffer is full

```mermaid
flowchart TD
    subgraph "Channel Send"
        SendStart["ch <- value"] --> IsClosed{"Channel\nClosed?"}
        IsClosed -->|"Yes"| Panic["Panic"]
        IsClosed -->|"No"| HasBuffer{"Has Buffer\nSpace?"}
        HasBuffer -->|"Yes"| StoreValue["Store Value\nin Buffer"]
        StoreValue --> SendComplete["Send Complete"]
        HasBuffer -->|"No"| HasWaiting{"Receiver\nWaiting?"}
        HasWaiting -->|"Yes"| DirectSend["Transfer Value\nto Receiver"]
        DirectSend --> WakeReceiver["Wake Receiver"]
        WakeReceiver --> SendComplete
        HasWaiting -->|"No"| BlockSender["Block Sender"]
    end
    
    subgraph "Channel Receive"
        ReceiveStart["value := <-ch"] --> IsClosedR{"Channel\nClosed?"}
        IsClosedR -->|"Yes"| ReturnZero["Return Zero Value"]
        IsClosedR -->|"No"| HasValue{"Values in\nBuffer?"}
        HasValue -->|"Yes"| GetValue["Get Value\nfrom Buffer"]
        GetValue --> WakeSender["Wake Blocked\nSender if Any"]
        WakeSender --> ReceiveComplete["Receive Complete"]
        HasValue -->|"No"| HasSender{"Sender\nWaiting?"}
        HasSender -->|"Yes"| GetFromSender["Get Value\nfrom Sender"]
        GetFromSender --> WakeSender2["Wake Sender"]
        WakeSender2 --> ReceiveComplete
        HasSender -->|"No"| BlockReceiver["Block Receiver"]
    end
```

Sources: [tests/misc_test.go:85-99](), [tests/misc_test.go:412-430](), [tests/goroutine_test.go:150-174]()

## Select Statement

The `select` statement enables a goroutine to wait on multiple channel operations simultaneously. GopherJS implements select statements by checking all cases and:

1. If multiple cases are ready, choosing one at random
2. If no cases are ready and there's a default, executing the default case
3. If no cases are ready and there's no default, blocking until a case becomes ready

```mermaid
flowchart TD
    Start["select {cases}"] --> EvalCases["Evaluate All Cases"]
    EvalCases --> AnyReady{"Any Cases\nReady?"}
    AnyReady -->|"Yes"| MultipleReady{"Multiple\nReady?"}
    MultipleReady -->|"Yes"| RandomSelect["Select One\nRandomly"]
    MultipleReady -->|"No"| ExecuteCase["Execute\nReady Case"]
    RandomSelect --> ExecuteCase
    AnyReady -->|"No"| HasDefault{"Has\ndefault?"}
    HasDefault -->|"Yes"| ExecuteDefault["Execute\ndefault Case"]
    HasDefault -->|"No"| RegisterCases["Register Interest\nin All Cases"]
    RegisterCases --> Block["Block Goroutine"]
    Block --> ChannelReady["Channel Becomes\nReady"]
    ChannelReady --> ExecuteCase
```

Sources: [tests/misc_test.go:355-364](), [tests/goroutine_test.go:150-174](), [tests/misc_test.go:432-443]()

## Defer, Panic, and Recover

GopherJS fully supports Go's defer, panic, and recover mechanisms within goroutines. These constructs require careful stack management since JavaScript's execution model differs from Go's.

### Defer Implementation

Deferred functions are stored in the goroutine's state and executed in LIFO order when:
- The function returns normally
- The function panics
- The goroutine exits

### Panic and Recover

When a panic occurs:
1. The goroutine's state records the panic value
2. Deferred functions are executed in LIFO order
3. If a deferred function calls recover(), execution continues normally after that defer
4. If no recover() catches the panic, the goroutine terminates

```mermaid
flowchart TD
    Start["Function Execution"] --> DeferEncountered["defer func()"]
    DeferEncountered --> AddToStack["Add to Defer Stack"]
    AddToStack --> Continue["Continue Execution"]
    
    Continue --> PanicOrNormal{"Panic\nor Normal\nExit?"}
    PanicOrNormal -->|"Panic"| SetPanic["Set Panic State"]
    PanicOrNormal -->|"Return"| NormalReturn["Begin Normal Return"]
    
    SetPanic --> RunDefers["Run Deferred\nFunctions"]
    NormalReturn --> RunDefers
    
    RunDefers --> HasRecover{"defer calls\nrecover()?"}
    HasRecover -->|"Yes"| ClearPanic["Clear Panic State"]
    ClearPanic --> ContinueAfterDefer["Continue After defer"]
    HasRecover -->|"No"| MoreDefers{"More\ndefers?"}
    MoreDefers -->|"Yes"| RunDefers
    MoreDefers -->|"No"| IsPanic{"Is\nPanicking?"}
    IsPanic -->|"Yes"| PropagateUp["Propagate Panic\nUp the Stack"]
    IsPanic -->|"No"| FunctionExit["Function Exit"]
```

Sources: [tests/goroutine_test.go:23-40](), [tests/goroutine_test.go:42-77](), [tests/goroutine_test.go:79-104]()

## Goroutine Switching and Performance

GopherJS implements cooperative multitasking where goroutines voluntarily yield control. This approach has both benefits and limitations compared to Go's native implementation.

### Goroutine Switching

- Occurs at function calls and during blocking operations
- Non-preemptive (a CPU-bound loop won't yield automatically)
- Yields to the JavaScript event loop periodically to maintain responsiveness

### Performance Considerations

1. **JavaScript Event Loop Integration**: GopherJS carefully balances between goroutine execution and yielding to the event loop to maintain UI responsiveness
2. **Context Switching Overhead**: While lighter than OS threads, goroutine switching in GopherJS has more overhead than native Go
3. **Channel Operation Cost**: Channel operations require more bookkeeping in JavaScript

```mermaid
flowchart LR
    subgraph "JavaScript Environment"
        Event["JavaScript\nEvent Loop"]
        DOM["DOM Updates"]
        Network["Network Requests"]
    end
    
    subgraph "GopherJS Runtime"
        Scheduler["Goroutine\nScheduler"]
        G1["Goroutine 1"]
        G2["Goroutine 2"]
        G3["Goroutine 3"]
    end
    
    Event --> Scheduler
    Scheduler --> G1
    G1 -->|"yield"| Scheduler
    Scheduler --> G2
    G2 -->|"yield"| Scheduler
    Scheduler --> G3
    G3 -->|"yield"| Scheduler
    Scheduler -->|"return control"| Event
    Event --> DOM
    Event --> Network
    DOM --> Event
    Network --> Event
```

Sources: [tests/goroutine_test.go:220-240](), [tests/goroutine_test.go:242-269]()

## Handling Special Cases

GopherJS includes special handling for several edge cases in Go's concurrency model:

### Nil Channels

- Sending/receiving on nil channels blocks forever
- Select statements skip nil channel cases

### Channel Closing

- Multiple goroutines can be unblocked when a channel is closed
- Closing synchronizes with receive operations

### Goroutine Leakage Prevention

- GopherJS tries to prevent goroutine leaks by properly handling termination

| Operation | Behavior with nil channel | Behavior with closed channel |
|-----------|---------------------------|------------------------------|
| Send      | Blocks forever            | Panics                       |
| Receive   | Blocks forever            | Returns zero value, false    |
| Close     | Panics                    | Panics                       |
| Select    | Case is ignored           | Receive case always ready    |

Sources: [tests/misc_test.go:85-99](), [tests/goroutine_test.go:176-183]()

## Implementation Details

The core implementation of goroutines is found in the JavaScript prelude code embedded in the GopherJS compiler. This code provides the runtime support for all concurrency operations.

### Key Components

1. **Goroutine Scheduler**: Manages the execution of goroutines
2. **Channel Implementation**: Provides buffered and unbuffered communication
3. **Select Implementation**: Handles waiting on multiple channel operations
4. **Blocking Operation Support**: Manages goroutine state during blocking

### Native JavaScript Integration

GopherJS allows goroutines to interact with JavaScript promises and callbacks through the `js` package, enabling non-blocking I/O operations to properly integrate with Go's concurrency model.

Sources: [compiler/prelude/prelude.go:10-26]()

## Testing and Validation

GopherJS includes extensive tests to ensure its concurrency implementation correctly matches Go's semantics:

1. Basic goroutine tests
2. Channel operation tests  
3. Select statement tests
4. Panic/recover in goroutines
5. Edge cases like nil channels and closing

These tests validate that complex Go concurrency patterns work correctly when compiled to JavaScript.

Sources: [tests/misc_test.go:302-316](), [tests/goroutine_test.go:1-314]()

---

# Page: JavaScript Interoperability

# JavaScript Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/runtime/runtime.go](compiler/natives/src/runtime/runtime.go)
- [js/js.go](js/js.go)
- [js/js_test.go](js/js_test.go)
- [tests/js_test.go](tests/js_test.go)
- [tests/numeric_test.go](tests/numeric_test.go)

</details>



## Purpose and Scope

This document explains how GopherJS enables interoperability between Go code and JavaScript. It covers how to call JavaScript APIs from Go code, how to expose Go functions and types to JavaScript, and the type conversion mechanisms that bridge the two languages. For information about the Go type system implementation in JavaScript, see [Go Type System in JavaScript](#4.1). For information about concurrency in GopherJS, see [Goroutines and Concurrency](#4.2).

## Overview

GopherJS provides JavaScript interoperability through the `js` package, which offers a clean API for bidirectional communication between Go and JavaScript. The package allows Go code to access JavaScript objects, call methods, create new objects, and expose Go functions and structs to JavaScript.

```mermaid
flowchart LR
    subgraph "Go Code"
        GoFunc["Go Functions"]
        GoStruct["Go Structs"]
        GoTypes["Go Types"]
    end
    
    subgraph "js Package"
        JSObject["js.Object"]
        MakeWrapper["js.MakeWrapper()"]
        MakeFullWrapper["js.MakeFullWrapper()"]
        TypeConversion["Type Conversion System"]
    end
    
    subgraph "JavaScript"
        JSFuncs["JavaScript Functions"]
        JSObjects["JavaScript Objects"]
        DOM["DOM API"]
        WebAPIs["Web APIs"]
    end
    
    GoFunc --> TypeConversion
    GoStruct --> TypeConversion
    GoTypes --> TypeConversion
    
    TypeConversion --> JSObject
    JSObject --> JSFuncs
    JSObject --> JSObjects
    JSObject --> DOM
    JSObject --> WebAPIs
    
    GoFunc --> MakeWrapper --> JSFuncs
    GoStruct --> MakeFullWrapper --> JSObjects
```

Sources: [js/js.go:1-26](), [js/js.go:28-80]()

## The js Package

The `js` package is the core of JavaScript interoperability in GopherJS. All interactions with JavaScript go through this package.

### The Object Type

The central type in the `js` package is `*js.Object`, which serves as a container for native JavaScript objects:

```mermaid
classDiagram
    class Object {
        object *Object
        +Get(key string) *Object
        +Set(key string, value interface{})
        +Delete(key string)
        +Length() int
        +Index(i int) *Object
        +SetIndex(i int, value interface{})
        +Call(name string, args ...interface{}) *Object
        +Invoke(args ...interface{}) *Object
        +New(args ...interface{}) *Object
        +Bool() bool
        +String() string
        +Int() int
        +Float() float64
        +Interface() interface{}
    }
```

Sources: [js/js.go:28-80]()

### Global Objects

The `js` package provides several global objects for interacting with JavaScript:

- `js.Global`: Represents JavaScript's global object (window in browsers, global in Node.js)
- `js.Undefined`: Represents JavaScript's undefined value
- `js.Module`: Gives access to Node.js module exports (when available)

Sources: [js/js.go:97-110]()

## Type Conversions

When passing values between Go and JavaScript, GopherJS performs automatic type conversions. The following table shows the mapping between Go and JavaScript types:

| Go type               | JavaScript type       | Conversion back to interface{} |
|-----------------------|-----------------------|-------------------------------|
| bool                  | Boolean               | bool                         |
| integers and floats   | Number                | float64                      |
| string                | String                | string                       |
| []int8                | Int8Array             | []int8                       |
| []int16               | Int16Array            | []int16                      |
| []int32, []int        | Int32Array            | []int                        |
| []uint8               | Uint8Array            | []uint8                      |
| []uint16              | Uint16Array           | []uint16                     |
| []uint32, []uint      | Uint32Array           | []uint                       |
| []float32             | Float32Array          | []float32                    |
| []float64             | Float64Array          | []float64                    |
| all other slices      | Array                 | []interface{}                |
| arrays                | see slice type        | see slice type               |
| functions             | Function              | func(...interface{}) *js.Object |
| time.Time             | Date                  | time.Time                    |
| -                     | instanceof Node       | *js.Object                   |
| maps, structs         | instanceof Object     | map[string]interface{}       |

Additionally, for a struct containing a `*js.Object` field, only the content of the field will be passed to JavaScript and vice versa.

Sources: [js/js.go:3-24]()

## Calling JavaScript from Go

### Accessing JavaScript Objects and Properties

```go
// Access the JavaScript document object
doc := js.Global.Get("document")

// Get a DOM element by ID
element := doc.Call("getElementById", "myElement")

// Get a property
value := element.Get("textContent")

// Set a property
element.Set("textContent", "Hello from GopherJS!")
```

Sources: [js/js.go:31-35]()

### Calling JavaScript Methods

```go
// Call a method on an object
result := js.Global.Call("eval", "1 + 1")

// Call a method with multiple arguments
element := js.Global.Get("document").Call("createElement", "div")

// Chain method calls
js.Global.Get("console").Call("log", "Hello, world!")
```

Sources: [js/js.go:49-50]()

### Invoking JavaScript Functions

```go
// Call a function directly
jsFunc := js.Global.Get("JSON").Get("parse")
parsedObj := jsFunc.Invoke("{\"name\":\"John\"}")

// Create a new object using a constructor
newDate := js.Global.Get("Date").New()
```

Sources: [js/js.go:52-56]()

## Exposing Go to JavaScript

### Embedding js.Object

A common pattern is to embed `*js.Object` in a Go struct to create a wrapper around a JavaScript object:

```go
type Element struct {
    *js.Object
    Width  int    `js:"width"`
    Height int    `js:"height"`
    Text   string `js:"textContent"`
}

// Usage
element := &Element{Object: js.Global.Get("document").Call("getElementById", "myElement")}
fmt.Println(element.Width)  // Reads the width property
element.Text = "New text"   // Updates the textContent property
```

Sources: [tests/js_test.go:165-175](), [tests/js_test.go:187-205]()

### Making Go Functions Available to JavaScript

You can make Go functions callable from JavaScript using the `MakeFunc` function:

```go
js.Global.Set("greet", js.MakeFunc(func(this *js.Object, args []*js.Object) interface{} {
    name := args[0].String()
    return "Hello, " + name + "!"
}))

// Now you can call this from JavaScript as:
// greet("John")
```

Sources: [js/js.go:120-123]()

### Exposing Go Structs and Methods to JavaScript

GopherJS provides two main functions to expose Go structs to JavaScript:

1. `js.MakeWrapper`: Exposes only the methods of a Go struct
2. `js.MakeFullWrapper`: Exposes both methods and fields of a Go struct

```go
type Person struct {
    Name string
    Age  int
}

func (p *Person) Greet() string {
    return "Hello, my name is " + p.Name
}

// Expose to JavaScript
js.Global.Set("person", js.MakeWrapper(&Person{Name: "John", Age: 30}))

// Now in JavaScript you can do:
// person.Greet() // Returns "Hello, my name is John"
// But you can't access person.Name directly
```

With `MakeFullWrapper`, both fields and methods are accessible from JavaScript:

```go
js.Global.Set("person", js.MakeFullWrapper(&Person{Name: "John", Age: 30}))

// Now in JavaScript you can do:
// person.Greet() // Returns "Hello, my name is John"
// person.Name // Returns "John"
// person.Name = "Jane" // Updates the Name field
```

Sources: [js/js.go:138-154](), [js/js.go:156-247]()

## Type Conversion Architecture

The following diagram illustrates how type conversions work between Go and JavaScript:

```mermaid
flowchart TD
    subgraph "Go Values"
        GoBasic["Basic Types (bool, int, string)"]
        GoComplex["Complex Types (struct, map, slice)"]
        GoFunc["Functions"]
    end
    
    subgraph "Conversion System"
        Externalize["$externalize (Go → JS)"]
        Internalize["$internalize (JS → Go)"]
    end
    
    subgraph "JavaScript Values"
        JSBasic["JavaScript Primitives (Boolean, Number, String)"]
        JSObjects["JavaScript Objects"]
        JSArrays["JavaScript Arrays"]
        JSFunctions["JavaScript Functions"]
    end
    
    GoBasic --> Externalize
    GoComplex --> Externalize
    GoFunc --> Externalize
    
    Externalize --> JSBasic
    Externalize --> JSObjects
    Externalize --> JSArrays
    Externalize --> JSFunctions
    
    JSBasic --> Internalize
    JSObjects --> Internalize
    JSArrays --> Internalize
    JSFunctions --> Internalize
    
    Internalize --> GoBasic
    Internalize --> GoComplex
    Internalize --> GoFunc
```

Sources: [js/js.go:3-24](), [js/js.go:76-77]()

## Working with ArrayBuffers and TypedArrays

GopherJS provides special support for working with JavaScript's typed arrays. Go's byte slices (`[]byte`) are automatically converted to `Uint8Array` when passed to JavaScript:

```go
// Create an ArrayBuffer from a byte slice
buffer := js.NewArrayBuffer([]byte{1, 2, 3, 4})

// Now you can use this buffer with JavaScript APIs that expect ArrayBuffer
// For example, with WebSockets, WebGL, etc.
```

Sources: [js/js.go:249-255](), [tests/js_test.go:764-770]()

## Error Handling

JavaScript errors are encapsulated in the `*js.Error` type, which wraps a JavaScript error object:

```go
// Try to call a JavaScript function that might throw an error
func callJSFunction() {
    defer func() {
        if err := recover(); err != nil {
            if jsErr, ok := err.(*js.Error); ok {
                fmt.Println("JavaScript error:", jsErr.Error())
                fmt.Println("Stack trace:", jsErr.Stack())
            } else {
                panic(err) // Not a JavaScript error, re-panic
            }
        }
    }()
    
    // This might throw a JavaScript error
    js.Global.Call("nonExistentFunction")
}
```

Sources: [js/js.go:82-95](), [tests/js_test.go:469-484]()

## Helper Types

The `js` package provides two helper types for working with JavaScript objects:

1. `js.M`: A shorthand for `map[string]interface{}`, useful for creating JavaScript objects
2. `js.S`: A shorthand for `[]interface{}`, useful for creating JavaScript arrays

```go
// Create a JavaScript object
obj := js.Global.Get("Object").New()
obj.Set("name", "John")
obj.Set("age", 30)

// Or using js.M
obj = js.Global.Get("JSON").Call("parse", js.Global.Get("JSON").Call("stringify", 
    js.M{
        "name": "John",
        "age":  30,
        "address": js.M{
            "city":  "New York",
            "state": "NY",
        },
    },
))
```

Sources: [js/js.go:257-262]()

## Practical Examples

### DOM Manipulation

```go
// Get the document and body elements
doc := js.Global.Get("document")
body := doc.Get("body")

// Create a new element
div := doc.Call("createElement", "div")
div.Set("textContent", "Hello from GopherJS!")

// Add a class to the element
div.Get("classList").Call("add", "my-class")

// Append the element to the body
body.Call("appendChild", div)
```

### AJAX Requests

```go
// Create an XMLHttpRequest object
xhr := js.Global.Get("XMLHttpRequest").New()
xhr.Call("open", "GET", "https://api.example.com/data", true)

// Set up response handler
xhr.Set("onload", js.MakeFunc(func(this *js.Object, args []*js.Object) interface{} {
    if this.Get("status").Int() == 200 {
        response := this.Get("responseText").String()
        // Process the response...
    }
    return nil
}))

// Send the request
xhr.Call("send")
```

### Using JavaScript Libraries

```go
// Assuming jQuery is loaded in the page
$ := js.Global.Get("$")
$.Call("ajax", js.M{
    "url":     "https://api.example.com/data",
    "method":  "GET",
    "success": js.MakeFunc(func(this *js.Object, args []*js.Object) interface{} {
        data := args[0]
        // Process the data...
        return nil
    }),
})
```

## Common Patterns and Best Practices

1. **Use embedding for JavaScript types**: Embed `*js.Object` in your structs to create type-safe wrappers around JavaScript objects.

2. **Type tags for properties**: Use `js` struct tags to map struct fields to JavaScript properties.

3. **Error handling with recover**: Use Go's recover mechanism to handle JavaScript errors.

4. **Avoid circular references**: Be cautious with circular references between Go and JavaScript objects.

5. **Use appropriate wrappers**: Choose `MakeWrapper` or `MakeFullWrapper` based on your needs for exposing Go to JavaScript.

6. **Garbage collection considerations**: Be aware that JavaScript and Go have different garbage collection mechanisms. Keep references as needed.

## Conclusion

JavaScript interoperability is a key feature of GopherJS, allowing Go code to seamlessly interact with JavaScript libraries and browser APIs while maintaining Go's type safety and programming model. The `js` package provides a comprehensive API for this interoperability, making it possible to build complete web applications in Go.

---

# Page: Go Package Support

# Go Package Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/version_check.go](compiler/version_check.go)
- [doc/packages.md](doc/packages.md)

</details>



This page documents the compatibility status of Go standard library packages when used with GopherJS. It provides a comprehensive overview of which packages are fully supported, partially supported, or not supported at all, along with specific limitations where applicable. For information about runtime implementation details, see [Runtime System](#4), and for details about specific core package implementations, see [Core Package Implementations](#5.2).

## Support Status Overview

GopherJS aims to provide support for as much of the Go standard library as possible. However, due to the fundamental differences between Go's runtime environment and JavaScript environments (browsers and Node.js), some packages have limitations or cannot be supported at all.

```mermaid
flowchart TD
    subgraph "Go Standard Library"
        FullSupport["Fully Supported Packages"]
        PartialSupport["Partially Supported Packages"]
        NoSupport["Unsupported Packages"]
    end
    
    subgraph "Environment Constraints"
        Browser["Browser Environment"]
        NodeJS["Node.js Environment"]
        JSAPIs["JavaScript APIs"]
        SecurityModel["Security Sandbox"]
    end
    
    subgraph "GopherJS Implementation"
        Native["Native JavaScript Implementations"]
        Polyfills["Polyfills"]
        Emulation["Emulated Functionality"]
    end
    
    FullSupport --> Native
    PartialSupport --> Emulation
    PartialSupport --> NodeJS
    NoSupport --- SecurityModel
    Emulation --> JSAPIs
    NodeJS --- Polyfills
    Browser --- SecurityModel
```

Sources: [doc/packages.md:1-167]()

## Support Status Categories

GopherJS classifies package support into three categories:

| Status | Symbol | Meaning |
|--------|--------|---------|
| **Fully Supported** | ✅ yes | The package works completely and passes all tests |
| **Partially Supported** | ☑️ partially | The package works with specific limitations documented in comments |
| **Not Supported** | ❌ no | The package cannot be used with GopherJS |

The support status is continuously tested through GitHub Actions CI, which compiles all supported packages and runs their tests against each commit.

Sources: [doc/packages.md:3-5](), [doc/packages.md:7-8]()

## Runtime Environment Considerations

Support for certain packages depends on the JavaScript runtime environment:

```mermaid
graph TD
    subgraph "Runtime Environment"
        Browser["Browser"]
        NodeJS["Node.js"]
    end
    
    subgraph "Environment-Specific Support"
        OS["os package"]
        Syscall["syscall package"]
        Exec["os/exec package"]
        Signal["os/signal package"]
        User["os/user package"]
        Net["net package"]
    end
    
    Browser --> Limited["Limited API Access"]
    NodeJS --> ExtendedAPI["Extended API Access"]
    
    Limited --> PartialNet["net\n(localhost only)"]
    Limited --> HTTPClient["net/http\n(client only)"]
    
    ExtendedAPI --> OS
    ExtendedAPI --> Syscall
    ExtendedAPI --> Exec
    ExtendedAPI --> Signal
    ExtendedAPI --> User
    ExtendedAPI --> FullerNet["net\n(expanded capabilities)"]
    
    style OS fill:#f5f5f5
    style Syscall fill:#f5f5f5
    style Exec fill:#f5f5f5
    style Signal fill:#f5f5f5
    style User fill:#f5f5f5
    style Net fill:#f5f5f5
    style Browser fill:#f5f5f5
    style NodeJS fill:#f5f5f5
    style Limited fill:#f5f5f5
    style ExtendedAPI fill:#f5f5f5
    style PartialNet fill:#f5f5f5
    style HTTPClient fill:#f5f5f5
    style FullerNet fill:#f5f5f5
```

Sources: [doc/packages.md:116-133](), [doc/packages.md:152]()

## Go Version Compatibility

GopherJS is built to work with specific versions of Go. The current version of GopherJS targets Go 1.19.x.

```mermaid
flowchart LR
    subgraph "Version Checking System"
        VC["CheckGoVersion()"]
        GRV["goRootVersion()"]
        GR["GoRelease()"]
    end
    
    subgraph "Inputs"
        GOROOT["GOROOT Path"]
        ENV["GOPHERJS_SKIP_VERSION_CHECK\nEnvironment Variable"]
    end
    
    subgraph "Outputs"
        Compatible["Compatible\n(Continue Compilation)"]
        Incompatible["Incompatible\n(Error Message)"]
    end
    
    GOROOT --> GRV
    GRV --> VC
    ENV -->|"true"| SkipCheck["Skip Check"]
    SkipCheck --> Compatible
    
    VC -->|"Version matches Go 1.19.x"| Compatible
    VC -->|"Version doesn't match"| Incompatible
    
    GOROOT --> GR
    GR -->|"Fallback"| Version["Current Version:\ngo1.19.13"]
```

Sources: [compiler/version_check.go:1-79]()

## Standard Library Support Status

The following table summarizes the support status of major Go standard library packages:

| Package Category | Fully Supported | Partially Supported | Not Supported |
|------------------|-----------------|---------------------|---------------|
| Core Libraries | bytes, errors, fmt, io, strings, time | runtime | unsafe |
| Data Processing | encoding/json, encoding/xml, encoding/csv | - | - |
| Cryptography | crypto, crypto/aes, crypto/sha256 | - | crypto/tls |
| Networking | net/url | net, net/http | - |
| Operating System | path, filepath | os, os/exec, syscall | - |
| Concurrency | context, sync, sync/atomic | - | - |
| Reflection | reflect | - | - |
| Testing | testing/iotest, testing/fstest | testing | - |

For a complete and detailed list of all packages and their support status, refer to the [doc/packages.md]() file in the GopherJS repository.

Sources: [doc/packages.md:7-167]()

## Notable Package Limitations

### Networking (net, net/http)

The `net` package is partially supported, with the following limitations:
- Network is simulated, only localhost connections work
- HTTP client is emulated via Fetch/XMLHttpRequest APIs
- Node.js requires polyfills for some functionality

### Operating System (os, syscall)

OS and syscall packages:
- Only supported in Node.js environment
- Browser security sandbox prevents most system operations

### Runtime

The `runtime` package has limitations:
- `SetMutexProfileFraction`, `SetFinalizer`, and `ReadMemStats` are unsupported
- Profiling packages (`runtime/pprof`, `runtime/trace`) are not supported

### Time

The `time` package supports only UTC and Local time zones.

Sources: [doc/packages.md:116-129](), [doc/packages.md:130-133](), [doc/packages.md:140-146](), [doc/packages.md:162]()

## Unsupported Packages

Some packages cannot be supported due to fundamental platform limitations:

1. **unsafe** - JavaScript has no concept of direct memory manipulation
2. **embed** - Not yet implemented (see [GitHub issue #997](https://github.com/gopherjs/gopherjs/issues/997))
3. **runtime/cgo** - JavaScript cannot call native code directly
4. **plugin** - Dynamic loading not supported in JavaScript
5. **crypto/tls** - Lower-level TLS implementation not supported (browser APIs handle TLS)

Sources: [doc/packages.md:56](), [doc/packages.md:142](), [doc/packages.md:167](), [doc/packages.md:136](), [doc/packages.md:43]()

## Implementation Approaches

GopherJS uses different approaches to implement Go standard library packages in JavaScript:

```mermaid
graph TD
    subgraph "Implementation Strategies"
        Pure["Pure JavaScript\nReimplementation"]
        Native["Native API\nWrapping"]
        Partial["Partial\nImplementation"]
        Polyfill["Polyfill\nEnhancement"]
    end
    
    subgraph "Package Examples"
        Fmt["fmt"]
        Crypto["crypto"]
        NetHTTP["net/http"]
        OS["os"]
        Time["time"]
        Math["math"]
    end
    
    Pure --> Fmt
    Pure --> Math
    Pure --> Crypto
    
    Native --> NetHTTP
    Native --> Time
    
    Partial --> OS
    
    Polyfill -->|"Node.js"| OS
    
    style Pure fill:#f5f5f5
    style Native fill:#f5f5f5
    style Partial fill:#f5f5f5
    style Polyfill fill:#f5f5f5
    style Fmt fill:#f5f5f5
    style Crypto fill:#f5f5f5
    style NetHTTP fill:#f5f5f5
    style OS fill:#f5f5f5
    style Time fill:#f5f5f5
    style Math fill:#f5f5f5
```

Sources: [doc/packages.md:116-167]()

## Continuous Package Support Testing

GopherJS ensures package compatibility through continuous integration testing:

1. Every commit is automatically tested with GitHub Actions CI
2. Supported packages are compiled with GopherJS
3. Package tests are run to validate functionality
4. Test results determine package support status
5. Status is documented in the packages.md file

This continuous testing helps maintain an accurate and up-to-date record of which packages work with GopherJS.

Sources: [doc/packages.md:3-5]()

## Future Package Support

Package support is continuously evolving as GopherJS is updated for newer Go versions. When a new Go version is released:

1. GopherJS needs to be updated to support new language features
2. Standard library changes need to be examined for compatibility
3. New packages may be added to the supported list
4. Package implementation approaches may change based on JavaScript API evolution

The current GopherJS version (1.19.0-beta1) targets Go 1.19.13, so packages and features introduced in later Go versions are not yet supported.

Sources: [compiler/version_check.go:14-18]()

---

# Page: Syscall Implementation

# Syscall Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/syscall/legacy.go](compiler/natives/src/syscall/legacy.go)
- [compiler/natives/src/syscall/syscall_js_wasm.go](compiler/natives/src/syscall/syscall_js_wasm.go)
- [doc/syscalls.md](doc/syscalls.md)
- [node-syscall/binding.gyp](node-syscall/binding.gyp)
- [node-syscall/syscall.cc](node-syscall/syscall.cc)
- [tests/syscall_legacy_test.go](tests/syscall_legacy_test.go)
- [tests/syscall_test.go](tests/syscall_test.go)

</details>



## Purpose and Scope

This document explains how GopherJS implements system calls (syscalls) in JavaScript environments. System calls are the interface between applications and the operating system, used for file operations, network access, process management, and other interactions with resources outside the application. Since JavaScript environments have different capabilities and security models compared to native Go environments, GopherJS must emulate or adapt these syscalls accordingly.

For information about implementation of specific Go standard library packages that use syscalls, see [Core Package Implementations](#5.2).

Sources: [doc/syscalls.md:1-3]()

## Syscall Implementation Architecture

GopherJS provides two distinct syscall implementation approaches depending on the JavaScript runtime environment:

1. **Browser Environment**: Limited syscall capabilities due to security sandbox
2. **Node.js Environment**: Fuller syscall support using Node.js APIs
3. **Legacy Node-syscall Extension**: Optional C++ extension for direct syscalls (deprecated)

```mermaid
flowchart TD
    subgraph "GopherJS Syscall Implementation"
        syscallPackage["syscall package"]
        
        subgraph "Browser Environment"
            browserImpl["Limited Implementation"]
            consoleRedirect["Stdout/Stderr Redirection"]
            browserFS["Optional BrowserFS"]
        end
        
        subgraph "Node.js Environment"
            nodejsImpl["Node.js API Implementation"]
            fsAPI["fs API"]
            processAPI["process API"]
        end
        
        subgraph "Legacy Extension (Deprecated)"
            legacySyscall["legacy_syscall tag"]
            nodeSyscallExt["node-syscall C++ Extension"]
            nativeImpl["Native Syscall Mapping"]
        end
    end
    
    syscallPackage --> browserImpl
    syscallPackage --> nodejsImpl
    syscallPackage --> legacySyscall
    
    browserImpl --> consoleRedirect
    browserImpl --> browserFS
    
    nodejsImpl --> fsAPI
    nodejsImpl --> processAPI
    
    legacySyscall --> nodeSyscallExt
    nodeSyscallExt --> nativeImpl
```

Sources: [doc/syscalls.md:3-29]()

## Browser Environment Implementation

In a web browser, system calls face significant restrictions due to the browser's security sandbox model. Browsers intentionally isolate web applications from direct operating system access to protect users from malicious code.

### Console Output Redirection

When system calls are unavailable, GopherJS automatically redirects `os.Stdout` and `os.Stderr` to the browser's JavaScript console:

1. Output is buffered until a line break
2. Complete lines are sent to `console.log`
3. This enables `fmt.Println` and similar functions to work as expected

```mermaid
sequenceDiagram
    participant GoPkg as "Go Package (fmt, log, etc.)"
    participant OsStd as "os.Stdout/os.Stderr"
    participant Buffer as "Line Buffer"
    participant Console as "JavaScript console.log"
    
    GoPkg->>OsStd: Write data
    OsStd->>Buffer: Buffer data
    Note over Buffer: Check for line break
    alt Line complete
        Buffer->>Console: Output complete line
        Buffer->>Buffer: Clear buffer
    else No line break
        Buffer->>Buffer: Keep buffering
    end
```

### Limited Syscall Emulation

For browsers, GopherJS implements a minimal subset of syscalls compatible with the constraints of the browser environment:

- Same set of cross-platform syscalls as standard Go WebAssembly
- Emulated via JavaScript APIs available in the browser

### Third-Party Filesystem Emulation

Some filesystem-related syscalls can be emulated using third-party libraries:

- [BrowserFS](https://github.com/jvilk/BrowserFS) can emulate Node.js filesystem APIs
- Uses HTML5 LocalStorage or other browser storage mechanisms as backends
- Provides a more complete filesystem-like experience in browser environments

Sources: [doc/syscalls.md:9-16]()

## Node.js Environment Implementation

In Node.js environments, GopherJS provides more complete syscall support by leveraging Node.js platform APIs.

### Modern Implementation (GopherJS 1.18+)

Starting with GopherJS 1.18, syscalls are emulated using standard Node.js APIs without requiring any additional extensions:

```mermaid
flowchart TD
    subgraph "Node.js Syscall Implementation"
        syscallJS["syscall/js_wasm.go"]
        
        subgraph "Node.js APIs"
            fsAPI["fs API"]
            processAPI["process API"]
        end
        
        subgraph "Key Syscall Functions"
            envVars["Environment Variables"]
            fileOps["File Operations"]
            exitFunc["Exit Function"]
            statFunc["Stat Functions"]
        end
    end
    
    syscallJS --> envVars
    syscallJS --> fileOps
    syscallJS --> exitFunc
    syscallJS --> statFunc
    
    envVars --> processAPI
    fileOps --> fsAPI
    exitFunc --> processAPI
    statFunc --> fsAPI
```

### Environment Variables

Environment variables are accessed through Node.js `process.env`:

- `runtime_envs()`: Retrieves all environment variables as string slices
- `setenv_c()`: Sets environment variables
- `unsetenv_c()`: Removes environment variables

### File Statistics

File statistics are mapped from Node.js representation to Go's `Stat_t` structure:

- Timestamps are handled as float64 values to prevent truncation issues
- Node.js millisecond-based timestamps are converted to Go's seconds/nanoseconds format

### Process Management

Basic process management syscalls are implemented using Node.js `process` API:

- `Exit(code)`: Terminates the process with the specified exit code
- Falls back to console warning in browser environments

Sources: [compiler/natives/src/syscall/syscall_js_wasm.go:1-78](), [doc/syscalls.md:17-20]()

## Legacy Node-syscall Extension

Prior to GopherJS 1.18, a custom C++ Node.js extension was required for syscall support on Linux and macOS. This approach is now deprecated but still available with limitations.

### Legacy Extension Architecture

```mermaid
flowchart TD
    subgraph "Legacy Syscall Implementation"
        legacyTag["legacy_syscall build tag"]
        legacyGo["legacy.go"]
        nodeSyscallExt["node-syscall C++ Extension"]
        
        subgraph "Go Syscall Functions"
            syscall["Syscall"]
            syscall6["Syscall6"]
            rawSyscall["RawSyscall"]
            rawSyscall6["RawSyscall6"]
        end
        
        subgraph "C++ Extension Functions"
            cppSyscall["Syscall C++ function"]
            cppSyscall6["Syscall6 C++ function"]
            arena["Memory Arena"]
            toNative["toNative converter"]
        end
    end
    
    legacyTag --> legacyGo
    legacyGo --> syscall
    legacyGo --> syscall6
    legacyGo --> rawSyscall
    legacyGo --> rawSyscall6
    
    syscall --> cppSyscall
    syscall6 --> cppSyscall6
    rawSyscall --> cppSyscall
    rawSyscall6 --> cppSyscall6
    
    cppSyscall --> arena
    cppSyscall6 --> arena
    cppSyscall --> toNative
    cppSyscall6 --> toNative
```

### Enabling Legacy Syscall Support

The legacy syscall extension must be explicitly enabled:

1. Build GopherJS code with the `legacy_syscall` tag:
   ```
   gopherjs build --tags legacy_syscall pkg/name
   ```
2. Compile and install the C++ extension:
   ```
   cd gopherjs/node-syscall/
   npm install
   ```

### Legacy Extension Implementation Details

The node-syscall extension provides two main JavaScript functions:

1. **`Syscall`**: Handles syscalls with up to 3 arguments
2. **`Syscall6`**: Handles syscalls with up to 6 arguments

These functions are mapped to the corresponding Go syscall functions when the legacy_syscall build tag is enabled.

### Memory Management in Legacy Extension

The extension uses a custom memory arena to manage buffers allocated for syscall parameters:

- The `arena` class stores allocations and automatically frees them when the syscall completes
- This prevents memory leaks from repeated syscall invocations
- JavaScript values are converted to native values via the `toNative` function

### Limitations and Deprecation Reasons

The legacy syscall extension has several limitations that led to its deprecation:

1. Blocks all goroutines when executing syscalls
2. Limited to Linux and macOS (no Windows support)
3. Required complex setup for users
4. Technical debt and potential memory leaks
5. Required GopherJS to support multiple GOOS/GOARCH combinations
6. Modern Go WebAssembly APIs provide similar functionality without an extension

Sources: [node-syscall/syscall.cc:1-149](), [compiler/natives/src/syscall/legacy.go:1-86](), [doc/syscalls.md:21-64]()

## Specific Syscall Implementations

### Fork and Pipe

The `fork` and `pipe` syscalls receive special handling in the legacy extension:

- `SYS_fork`: Directly calls the native `fork()` function
- `SYS_pipe`: Creates a pipe and returns file descriptors in the result array

Other syscalls are passed directly to the native `syscall()` function.

### Syscall Result Format

Syscalls return results in a standardized format:

- A 3-element array containing:
  1. Primary result (r1)
  2. Secondary result (r2, often 0)
  3. Error code (errno)

### Exit Implementation

The `Exit` syscall is implemented differently in Node.js versus browser environments:

- In Node.js: Calls `process.exit(code)`
- In browsers: Logs a warning to the console when exit code is non-zero

Sources: [node-syscall/syscall.cc:73-86](), [compiler/natives/src/syscall/syscall_js_wasm.go:70-78]()

## Testing Syscall Implementation

GopherJS includes tests for verifying syscall functionality in different environments:

- Basic tests like `TestGetpid` verify process ID retrieval
- File operation tests check `Open` and `Close` syscalls
- Legacy syscall tests verify the node-syscall extension functionality

These tests ensure compatibility across environments and help identify regressions.

Sources: [tests/syscall_test.go:1-36](), [tests/syscall_legacy_test.go:1-28]()

## Best Practices and Recommendations

For maximum compatibility across JavaScript environments:

1. **Avoid direct `syscall` package usage**: Use higher-level packages like `os` instead
2. **Use `io/fs` abstractions**: For filesystem operations when possible
3. **Manage environment expectations**: Be aware of browser limitations
4. **Test in all target environments**: Behavior may differ between Node.js and browsers
5. **Avoid legacy syscall dependency**: The legacy extension is deprecated and will be removed

Sources: [doc/syscalls.md:41-42]()

---

# Page: Core Package Implementations

# Core Package Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/crypto/elliptic/nistec.go](compiler/natives/src/crypto/elliptic/nistec.go)
- [compiler/natives/src/crypto/internal/boring/bbig/big.go](compiler/natives/src/crypto/internal/boring/bbig/big.go)
- [compiler/natives/src/crypto/internal/nistec/nistec_test.go](compiler/natives/src/crypto/internal/nistec/nistec_test.go)
- [compiler/natives/src/crypto/internal/nistec/wrapper.go](compiler/natives/src/crypto/internal/nistec/wrapper.go)
- [compiler/natives/src/go/token/position.go](compiler/natives/src/go/token/position.go)
- [compiler/natives/src/hash/maphash/maphash.go](compiler/natives/src/hash/maphash/maphash.go)
- [compiler/natives/src/net/fastrand.go](compiler/natives/src/net/fastrand.go)
- [compiler/natives/src/os/os.go](compiler/natives/src/os/os.go)
- [compiler/natives/src/runtime/fastrand.go](compiler/natives/src/runtime/fastrand.go)
- [compiler/natives/src/sync/atomic/atomic.go](compiler/natives/src/sync/atomic/atomic.go)
- [compiler/natives/src/sync/atomic/atomic_test.go](compiler/natives/src/sync/atomic/atomic_test.go)
- [compiler/natives/src/testing/allocs_test.go](compiler/natives/src/testing/allocs_test.go)
- [compiler/natives/src/testing/helper_test.go](compiler/natives/src/testing/helper_test.go)
- [compiler/natives/src/testing/sub_test.go](compiler/natives/src/testing/sub_test.go)

</details>



## Introduction

This page documents how GopherJS implements key Go standard library packages in JavaScript. GopherJS provides JavaScript implementations for many core Go packages to ensure compatibility and appropriate behavior when compiled to JavaScript. These implementations are tailored to work around JavaScript's limitations while maintaining the expected API contracts from Go's standard library.

The core packages discussed here include `os`, `sync/atomic`, `runtime` (parts related to random number generation), and cryptographic primitives. For information about system calls specifically, see [Syscall Implementation](#5.1).

Sources: [compiler/natives/src/os/os.go:1-41](), [compiler/natives/src/sync/atomic/atomic.go:1-225]()

## Package Implementation Structure

GopherJS uses a "natives" system to provide JavaScript-specific implementations of Go standard library packages. These implementations are organized in the `compiler/natives/src/` directory, mirroring the structure of the Go standard library.

```mermaid
graph TD
    subgraph "Core Package Implementations"
        Natives["compiler/natives/src"]
        OS["os package"]
        Sync["sync package"]
        SyncAtomic["sync/atomic package"]
        Runtime["runtime functions"]
        Crypto["crypto packages"]
        Hash["hash implementations"]
        Net["net package"]
    end

    Natives --> OS
    Natives --> Sync
    Natives --> SyncAtomic
    Natives --> Runtime
    Natives --> Crypto
    Natives --> Hash
    Natives --> Net

    OS --> Args["Command-line arguments"]
    OS --> Executable["Executable path (stubbed)"]

    SyncAtomic --> AtomicOps["Atomic operations"]
    SyncAtomic --> Value["Atomic.Value"]

    Runtime --> FastRand["Random number generation"]

    Crypto --> NISTEC["Elliptic curves"]
    Crypto --> Big["BigInt implementation"]

    Hash --> MapHash["maphash implementation"]
    
    Net --> FastRandLink["Link to runtime.fastrand"]
```

Sources: [compiler/natives/src/os/os.go:1-41](), [compiler/natives/src/sync/atomic/atomic.go:1-225](), [compiler/natives/src/runtime/fastrand.go:1-28]()

## Random Number Generation

GopherJS implements random number generation by leveraging JavaScript's `Math.random()` function. This implementation is critical as it's used by many other packages and runtime components.

```mermaid
graph TD
    subgraph "Random Number Generation"
        FastRand["runtime.fastrand()"]
        FastRandN["runtime.fastrandn()"]
        FastRand64["runtime.fastrand64()"]
        FastRandU["runtime.fastrandu()"]
        MathRandom["js.Global.Math.random()"]
    end

    FastRand --> MathRandom
    FastRandN --> FastRand
    FastRand64 --> FastRand
    FastRandU --> FastRand

    subgraph "Dependent Packages"
        OS["os package"]
        MapHash["hash/maphash"]
        Net["net package"]
    end

    OS -- "Uses via linkname" --> FastRand
    MapHash -- "Uses via hashkey" --> FastRand
    Net -- "Uses via linkname" --> FastRandU
```

Key implementation details:

- `fastrand()` uses JavaScript's Math.random() to generate a random uint32 value.
- `fastrand64()` combines two 32-bit random values to create a 64-bit random value.
- These functions are made available to other packages via Go's `//go:linkname` directive.

Sources: [compiler/natives/src/runtime/fastrand.go:1-28](), [compiler/natives/src/net/fastrand.go:1-12](), [compiler/natives/src/hash/maphash/maphash.go:10-21]()

## Atomic Operations

The `sync/atomic` package is implemented with simplified operations that reflect JavaScript's single-threaded execution model.

```mermaid
graph TD
    subgraph "sync/atomic Package"
        AtomicOps["Atomic Operations"]
        Load["Load* functions"]
        Store["Store* functions"]
        Swap["Swap* functions"]
        CompareAndSwap["CompareAndSwap* functions"]
        Add["Add* functions"]
        Value["Value type"]
    end

    AtomicOps --> Load
    AtomicOps --> Store
    AtomicOps --> Swap
    AtomicOps --> CompareAndSwap
    AtomicOps --> Add
    AtomicOps --> Value

    Value --> LoadValue["Value.Load()"]
    Value --> StoreValue["Value.Store()"]
    Value --> SwapValue["Value.Swap()"]
    Value --> CompareAndSwapValue["Value.CompareAndSwap()"]
    Value --> CheckNewValue["Value.checkNew()"]
    Value --> SameType["sameType() function"]

    SameType --> JSConstructor["JavaScript constructor"]
```

In JavaScript, atomic operations are simpler since:

1. JavaScript executes in a single thread (even with async/await and Promises)
2. Operations that would require atomic guarantees in Go can be implemented as regular operations in JavaScript
3. The implementation leverages JavaScript's object references for the `Value` type

Key implementation details:

- Atomic operations like `LoadInt32`, `StoreInt64`, etc., are implemented as simple assignments
- `Value` type uses JavaScript's constructor equality to check type compatibility
- No need for memory barriers or hardware-level atomic instructions

Sources: [compiler/natives/src/sync/atomic/atomic.go:12-222]()

## OS Package Implementation

The `os` package implementation provides core OS functionality with adaptations for the JavaScript environment.

```mermaid
graph TD
    subgraph "os Package"
        OSPkg["os package"]
        Args["Args slice"]
        ExecPath["executable() function"]
        IsBigEndian["isBigEndian constant"]
        RuntimeArgs["runtime_args() function"]
        BeforeExit["runtime_beforeExit() function"]
    end

    OSPkg --> Args
    OSPkg --> ExecPath
    OSPkg --> IsBigEndian
    OSPkg --> RuntimeArgs
    OSPkg --> BeforeExit

    Args --> JSProcess["JavaScript process.argv"]
    Args --> Fallback["Fallback: ['?']"]

    ExecPath --> NotImplemented["Returns error: Not implemented for GOARCH=js"]
```

Key implementation details:

- Command-line arguments are fetched from Node.js `process.argv` when available
- `executable()` returns an error as this functionality isn't available in JavaScript
- A hard-coded `isBigEndian` constant (set to `false`) is provided

Sources: [compiler/natives/src/os/os.go:1-41]()

## Hash Implementation

The `hash/maphash` package is implemented to provide hashing functionality similar to Go's standard library, with adaptations for JavaScript's limitations.

```mermaid
graph TD
    subgraph "hash/maphash Package"
        MapHash["maphash package"]
        HashKey["hashkey variable"]
        Bytes["Bytes() function"]
        String["String() function"]
        RTHash["rthash() function"]
        MemHash["memhash() function"]
        Mix32["mix32() function"]
    end

    MapHash --> HashKey
    MapHash --> Bytes
    MapHash --> String
    MapHash --> RTHash
    MapHash --> MemHash
    MapHash --> Mix32

    HashKey --> RuntimeFastRand["runtime.fastrand()"]
    
    Bytes --> HashWrite["Hash.Write()"]
    String --> HashWriteString["Hash.WriteString()"]
    
    RTHash --> MemHash
    MemHash --> ReadUnaligned["readUnaligned32()"]
    MemHash --> Mix32
```

Key implementation details:

- Avoids using `unsafe` pointers which GopherJS doesn't support well
- Implements a modified hashing algorithm inspired by wyhash
- Provides alternatives to Go 1.17+ implementations that rely on unsafe pointers
- Uses a seeded hash function similar to Go's implementation

Sources: [compiler/natives/src/hash/maphash/maphash.go:1-166]()

## Cryptographic Implementations

GopherJS provides implementations for cryptographic operations, particularly for elliptic curve cryptography.

```mermaid
graph TD
    subgraph "Cryptographic Packages"
        NISTEC["crypto/internal/nistec"]
        Elliptic["crypto/elliptic"]
        Boring["crypto/internal/boring"]
    end

    NISTEC --> WrappedPoint["WrappedPoint interface"]
    NISTEC --> P224["P224 implementation"]
    NISTEC --> P256["P256 implementation"]
    NISTEC --> P384["P384 implementation"]
    NISTEC --> P521["P521 implementation"]

    Elliptic --> NistCurve["nistCurve struct"]
    Elliptic --> P224Curve["p224 curve"]
    Elliptic --> P256Curve["p256 curve"]
    Elliptic --> P384Curve["p384 curve"]
    Elliptic --> P521Curve["p521 curve"]

    NistCurve --> WrappedPoint
    
    Boring --> BBig["bbig package"]
    BBig --> BigIntConversion["BigInt conversion functions"]
```

Key implementation details:

- Implements elliptic curve operations for P224, P256, P384, and P521 curves
- Provides wrapper types to make the implementation work without Go generics
- Adapts implementations to avoid using unsafe pointers
- Includes functions to convert between Go's `big.Int` and JavaScript native number types

Sources: [compiler/natives/src/crypto/internal/nistec/wrapper.go:1-186](), [compiler/natives/src/crypto/elliptic/nistec.go:1-81](), [compiler/natives/src/crypto/internal/boring/bbig/big.go:1-42]()

## Common Implementation Patterns

Across the core package implementations, several common patterns emerge that are essential for GopherJS compatibility:

| Pattern | Description | Examples |
|---------|-------------|----------|
| Avoiding `unsafe` | Rewriting code to avoid using Go's `unsafe` package | `hash/maphash`, `crypto/internal/boring/bbig` |
| JavaScript integration | Using JavaScript native functions for better performance | `runtime.fastrand()` using `Math.random()` |
| Simplification | Simplifying complex operations that are unnecessary in JavaScript | Atomic operations in `sync/atomic` |
| Type compatibility | Ensuring Go types map appropriately to JavaScript | `sameType()` function in `atomic.Value` |
| Linkage | Using `//go:linkname` to make functions available across packages | `fastrand()` linked to multiple packages |
| Feature disabling | Skipping or stubbing features not supported in JavaScript | `executable()` in `os` package |

Sources: [compiler/natives/src/sync/atomic/atomic.go:215-222](), [compiler/natives/src/runtime/fastrand.go:8-14](), [compiler/natives/src/os/os.go:35-37]()

## Limitations and Go Version Compatibility

Several core package implementations include specific workarounds for JavaScript limitations and indicate Go version compatibility concerns:

### Generic Type Limitations

Many package implementations include modifications to work around the lack of generic type support in GopherJS:

- The `sync/atomic` package explicitly removes generic code for Go 1.19 compatibility
- The `crypto/elliptic` package replaces generic types with interface-based wrappers
- Many tests are skipped with notes indicating "GopherJS does not support generics yet"

### Memory and Performance Considerations

Several implementations make tradeoffs between compatibility and performance:

- The `hash/maphash` implementation includes detailed comments about performance optimizations from Go 1.17+ that can't be used
- Random number generation uses JavaScript's Math.random(), which may have different distribution properties than Go's native implementation
- Some test files skip tests related to memory allocations and statistics gathering

Sources: [compiler/natives/src/sync/atomic/atomic_test.go:1-77](), [compiler/natives/src/hash/maphash/maphash.go:108-118](), [compiler/natives/src/testing/allocs_test.go:1-10]()

---

# Page: Testing GopherJS

# Testing GopherJS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-gopherjs/action.yml](.github/actions/setup-gopherjs/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/measure-size.yml](.github/workflows/measure-size.yml)
- [.github/workflows/publish-size.yml](.github/workflows/publish-size.yml)
- [.golangci.toml](.golangci.toml)
- [compiler/internal/typeparams/collect.go](compiler/internal/typeparams/collect.go)
- [compiler/internal/typeparams/collect_test.go](compiler/internal/typeparams/collect_test.go)
- [compiler/internal/typeparams/instance.go](compiler/internal/typeparams/instance.go)
- [compiler/internal/typeparams/instance_test.go](compiler/internal/typeparams/instance_test.go)
- [compiler/internal/typeparams/utils.go](compiler/internal/typeparams/utils.go)
- [compiler/internal/typeparams/utils_test.go](compiler/internal/typeparams/utils_test.go)
- [compiler/typesutil/typesutil.go](compiler/typesutil/typesutil.go)
- [internal/srctesting/srctesting.go](internal/srctesting/srctesting.go)
- [tests/gorepo/gorepo_test.go](tests/gorepo/gorepo_test.go)
- [tests/gorepo/run.go](tests/gorepo/run.go)
- [tests/goroutine_test.go](tests/goroutine_test.go)

</details>



This document explains how to test both the GopherJS compiler itself and Go code that is compiled to JavaScript using GopherJS. It covers the testing framework, available testing commands, and best practices for testing your Go code when using GopherJS as a compiler.

## Testing Framework Overview

GopherJS employs multiple testing approaches to ensure quality and compatibility with the Go language specification. The testing system consists of several components working together to provide comprehensive test coverage.

```mermaid
graph TD
    subgraph "GopherJS Testing Architecture"
        CompilerTests["Compiler Unit Tests"]
        RuntimeTests["Runtime Support Tests"]
        GoRepoTests["Go Repository Tests"]
        UserCodeTests["User-written Tests"]
        
        CompilerTests --> GoTest["go test ./..."]
        RuntimeTests --> GoTest
        
        GoRepoTests --> CustomRunner["Custom Test Runner\n(tests/gorepo/run.go)"]
        CustomRunner --> GopherJSRun["gopherjs run"]
        
        UserCodeTests --> GopherJSTest["gopherjs test"]
        
        GoTest --> VerifyCompiler["Verify Compiler Behavior"]
        GopherJSRun --> VerifyCompatibility["Verify Go Compatibility"]
        GopherJSTest --> VerifyCompiledCode["Verify Compiled Code Behavior"]
    end
```

Sources: 
- [tests/gorepo/run.go]()
- [tests/gorepo/gorepo_test.go]()
- [.github/workflows/ci.yaml]()

## Testing the GopherJS Compiler

The GopherJS compiler is tested using standard Go testing tools. These tests verify that the compiler correctly translates Go code into JavaScript.

### Running Compiler Tests

To run unit tests for the GopherJS compiler:

```
go test ./...
```

This command runs all tests in the GopherJS repository, including tests for the compiler, build system, and runtime support.

For running specific tests, you can specify a package:

```
go test github.com/gopherjs/gopherjs/compiler/...
```

Sources:
- [.github/workflows/ci.yaml:120-136]()
- [compiler/internal/typeparams/collect_test.go]()
- [compiler/internal/typeparams/instance_test.go]()

## Testing Go Code with GopherJS

GopherJS provides a `test` command that works similarly to `go test` but compiles your tests to JavaScript and runs them in a JavaScript environment.

### Using `gopherjs test`

The basic syntax for running tests with GopherJS is:

```
gopherjs test [packages]
```

For example, to test a specific package:

```
gopherjs test ./mypackage
```

You can use the same flags as with `go test`, such as `-v` for verbose output and `-short` to run only short tests:

```
gopherjs test -v -short ./...
```

Sources:
- [.github/workflows/ci.yaml:180-208]()
- [tests/goroutine_test.go]()

### Test Example: Testing Goroutines

The following example shows how to test goroutines in GopherJS:

```go
func TestSelect(t *testing.T) {
    a := make(chan int)
    b := make(chan int)
    c := make(chan int)
    
    go func() {
        select {
        case <-a:
        case <-b:
        }
    }()
    
    go func() {
        a <- 1
        select {
        case b <- 1:
            t.Error("Should not happen")
        default:
            // Expected path
        }
        c <- 1
    }()
    
    <-c // Wait for test to complete
}
```

Sources:
- [tests/goroutine_test.go:150-174]()

## Go Repository Tests

GopherJS includes a custom test runner that executes tests from the Go repository to ensure compatibility with the Go language specification.

### Go Repository Test Runner

The custom test runner is located in `tests/gorepo/run.go`. It runs selected tests from the Go repository and verifies that GopherJS correctly implements Go language features.

```mermaid
flowchart TD
    Start["Start Go Repo Tests"] --> LoadTests["Load Test Files"]
    LoadTests --> FilterTests["Filter Tests by Build Tags & Shards"]
    FilterTests --> ProcessTests["Process Tests"]
    
    ProcessTests --> ParseTestFile["Parse Test File"]
    ParseTestFile --> ExtractActionAndArgs["Extract Action and Args"]
    ExtractActionAndArgs --> DetermineAction["Determine Test Action"]
    
    DetermineAction -->|"run/cmpout"| RunTest["Run Test with GopherJS"]
    DetermineAction -->|"skip"| SkipTest["Skip Test"]
    
    RunTest --> CheckOutput["Check Test Output"]
    CheckOutput -->|"match"| TestPass["Test Passes"]
    CheckOutput -->|"mismatch"| TestFail["Test Fails"]
    
    TestFail -->|"known issue"| KnownFail["Known Failure"]
    TestFail -->|"new issue"| UnexpectedFail["Unexpected Failure"]
    
    TestPass --> LogResult["Log Test Result"]
    KnownFail --> LogResult
    UnexpectedFail --> LogResult
    SkipTest --> LogResult
```

Sources:
- [tests/gorepo/run.go:44-165]()
- [tests/gorepo/run.go:572-622]()
- [tests/gorepo/gorepo_test.go]()

### Running Go Repository Tests

To run the Go repository tests:

```
go test github.com/gopherjs/gopherjs/tests/gorepo
```

This command will execute the tests and report which tests pass and which fail. Tests that are known to fail due to GopherJS limitations are tracked in the `knownFails` map in `tests/gorepo/run.go`.

Sources:
- [tests/gorepo/run.go:48-164]()
- [tests/gorepo/gorepo_test.go:10-31]()
- [.github/workflows/ci.yaml:210-223]()

## Known Limitations and Test Categories

The Go repository test runner categorizes test failures to help track which features are not yet fully supported in GopherJS:

| Category | Description |
|----------|-------------|
| `neverTerminates` | Tests that never terminate when run with GopherJS |
| `usesUnsupportedPackage` | Tests that use packages not supported by GopherJS (e.g., unsafe) |
| `requiresSourceMapSupport` | Tests that require source map support to run correctly |
| `usesUnsupportedGenerics` | Tests that use generics features not fully supported |
| `lowLevelRuntimeDifference` | Tests where JavaScript runtime behavior differs from Go |
| `notApplicable` | Tests that aren't applicable to GopherJS (e.g., GC-specific) |

Sources:
- [tests/gorepo/run.go:167-178]()
- [tests/gorepo/run.go:580-584]()

## Continuous Integration Testing

GopherJS uses GitHub Actions for continuous integration testing across multiple platforms. The CI workflow runs tests on Linux, Windows, and macOS to ensure cross-platform compatibility.

```mermaid
flowchart TD
    PROrPush["PR or Push"] --> CIWorkflow["CI Workflow"]
    
    CIWorkflow --> SetupGo["Setup Go"]
    CIWorkflow --> SetupNode["Setup Node.js"]
    CIWorkflow --> InstallDeps["Install Dependencies"]
    
    SetupGo --> BuildGopherJS["Build GopherJS"]
    SetupNode --> BuildGopherJS
    InstallDeps --> BuildGopherJS
    
    BuildGopherJS --> RunPlatformTests["Run Platform Tests"]
    
    RunPlatformTests --> LinuxTests["Linux Tests"]
    RunPlatformTests --> WindowsTests["Windows Tests"]
    RunPlatformTests --> MacOSTests["macOS Tests"]
    
    LinuxTests --> RunGoTests["Run Go Tests"]
    LinuxTests --> RunGopherJSTests["Run GopherJS Tests"]
    LinuxTests --> RunGoRepoTests["Run Go Repo Tests"]
    
    RunGoTests --> CollectResults["Collect Test Results"]
    RunGopherJSTests --> CollectResults
    RunGoRepoTests --> CollectResults
    
    CollectResults --> ReportResults["Report Test Results"]
```

Sources:
- [.github/workflows/ci.yaml]()
- [.github/actions/setup-gopherjs/action.yml]()
- [.github/workflows/measure-size.yml]()

## Best Practices for Testing with GopherJS

When writing tests for code that will be compiled with GopherJS, keep these best practices in mind:

1. **Test JavaScript Interoperability**: If your code uses the `js` package for JavaScript interoperability, write tests that verify this functionality works correctly.

2. **Test Concurrency Carefully**: Concurrency works differently in JavaScript. Test goroutines, channels, and synchronization primitives thoroughly.

3. **Use Conditional Tests**: Use build tags to conditionally run tests only in specific environments:

   ```go
   // +build js

   package mypackage

   import "testing"

   func TestJSSpecific(t *testing.T) {
       // Test code that only runs when compiled to JS
   }
   ```

4. **Test Both Environments**: For libraries that work in both standard Go and GopherJS, test in both environments to ensure compatibility.

5. **Handle Platform Differences**: Be aware of platform-specific limitations, such as differences in timing, floating-point precision, or environment variables.

Sources:
- [tests/goroutine_test.go:106-148]()
- [tests/goroutine_test.go:279-292]()

## Testing Internal Components

GopherJS includes testing utilities for internal components, particularly for testing the compiler's handling of Go type parameters (generics).

The `srctesting` package provides utilities for parsing and type-checking Go code in tests:

```go
func TestCollector(t *testing.T) {
    src := `package test
    type typ[T any] int
    func (t typ[T]) method(arg T) { var _ typ[int]; fun[int8](0) }
    `
    f := srctesting.New(t)
    file := f.Parse("test.go", src)
    info, pkg := f.Check("pkg/test", file)
    
    // Test code...
}
```

Sources:
- [internal/srctesting/srctesting.go]()
- [compiler/internal/typeparams/collect_test.go:326-378]()
- [compiler/internal/typeparams/instance_test.go:131-215]()

## Conclusion

Testing GopherJS and Go code compiled with GopherJS involves a combination of standard Go testing tools, custom test commands, and specialized test runners. By understanding the testing framework and best practices, you can ensure your Go code works correctly when compiled to JavaScript.

For more information about the GopherJS compiler architecture, see [Compiler Core](#2).