<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 1 Overview · fetched 2026-11-17 -->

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

