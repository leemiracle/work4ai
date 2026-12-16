<!-- source: DeepWiki mcp.deepwiki.com · repo tinygo-org/tinygo · page 2 Compiler Architecture · fetched 2026-11-17 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [cgo/cgo.go](cgo/cgo.go)
- [cgo/cgo_test.go](cgo/cgo_test.go)
- [cgo/const.go](cgo/const.go)
- [cgo/const_test.go](cgo/const_test.go)
- [cgo/libclang.go](cgo/libclang.go)
- [cgo/libclang_stubs.c](cgo/libclang_stubs.c)
- [cgo/testdata/basic.out.go](cgo/testdata/basic.out.go)
- [cgo/testdata/const.go](cgo/testdata/const.go)
- [cgo/testdata/const.out.go](cgo/testdata/const.out.go)
- [cgo/testdata/errors.go](cgo/testdata/errors.go)
- [cgo/testdata/errors.out.go](cgo/testdata/errors.out.go)
- [cgo/testdata/flags.out.go](cgo/testdata/flags.out.go)
- [cgo/testdata/symbols.go](cgo/testdata/symbols.go)
- [cgo/testdata/symbols.out.go](cgo/testdata/symbols.out.go)
- [cgo/testdata/types.go](cgo/testdata/types.go)
- [cgo/testdata/types.out.go](cgo/testdata/types.out.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [loader/loader.go](loader/loader.go)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/cgo/extra.go](testdata/cgo/extra.go)
- [testdata/cgo/test.h](testdata/cgo/test.h)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This document explains the architecture of the TinyGo compiler, which transforms Go source code into executables for various targets including microcontrollers, WebAssembly, and conventional operating systems. It details the compilation pipeline, key components, and how they interact to produce efficient binaries optimized for small places.

For information about runtime features like garbage collection and scheduler implementation, see [Runtime System](#3). For hardware abstraction details, see [Hardware Abstraction Layer](#4).

## Overview

TinyGo's compiler is designed around a multi-stage compilation pipeline that leverages LLVM as its backend. The compiler takes Go source code, transforms it through multiple intermediate representations, and ultimately produces target-specific binaries. The architecture emphasizes code size optimization while maintaining Go language compatibility.

```mermaid
flowchart TB
    Go["Go Source Code"] --> Loader["Package Loader"]
    Loader --> CGo["CGo Processing"]
    CGo --> SSA["SSA Generation"]
    SSA --> LLVM["LLVM IR Generation"]
    LLVM --> Optimize["LLVM Optimization"]
    Optimize --> CodeGen["Target Code Generation"]
    CodeGen --> Binary["Output Binary"]
    
    subgraph "Compiler Config"
        Config["CompileOpts Config"]
        Target["Target Specification"]
    end
    
    Config --> Loader
    Target --> Loader
    Config --> Optimize
    Target --> CodeGen
    
    style LLVM fill:#f5f5f5,stroke:#333,stroke-width:2px
    style SSA fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Diagram: TinyGo Compiler Architecture**

Sources: [compiler/compiler.go:92-135](compiler/compiler.go:92-135), [builder/build.go:100-218](builder/build.go:100-218), [compileopts/config.go:18-23](compileopts/config.go:18-23)

## Configuration System

TinyGo's compiler is highly configurable, allowing it to target a wide range of platforms with different requirements.

### CompileOpts Configuration

The `compileopts.Config` struct represents the complete configuration for a compilation:

```mermaid
classDiagram
    class Config {
        Options *Options
        Target *TargetSpec
        GoMinorVersion int
        TestConfig TestConfig
        Triple() string
        CPU() string
        Features() string
        ABI() string
        GOOS() string
        GOARCH() string
        BuildTags() []string
        GC() string
        OptLevel() (level string, speedLevel, sizeLevel int)
        PanicStrategy() string
    }
    
    class Options {
        GOOS string
        GOARCH string
        Target string
        Opt string
        GC string
        PanicStrategy string
        Scheduler string
        Debug bool
        Tags []string
        GlobalValues map[string]map[string]string
    }
    
    class TargetSpec {
        Triple string
        CPU string
        Features string
        ABI string
        GOOS string
        GOARCH string
        BuildTags []string
        GC string
        Scheduler string
        Libc string
        BuildMode string
        DefaultStackSize uint64
    }
    
    Config *-- Options
    Config *-- TargetSpec
```

**Diagram: Compiler Configuration**

Sources: [compileopts/config.go:18-62](compileopts/config.go:18-62), [compileopts/options.go:22-62](compileopts/options.go:22-62), [compileopts/target.go:25-69](compileopts/target.go:25-69)

The `Config` consolidates user options with target specifications to determine:
- Target platform triple (e.g., `wasm32-unknown-wasi`)
- CPU architecture
- Optimization levels
- Garbage collection strategy
- Scheduler implementation
- Build tags to include

Target specifications can be loaded from JSON files, allowing for inheritance and specialized configurations for different platforms.

Sources: [compileopts/target.go:179-203](compileopts/target.go:179-203)

## Compilation Pipeline

TinyGo's compilation process follows a series of well-defined stages:

```mermaid
flowchart TB
    Input["Input: Package Name/Files"] --> LoadPkg["Load Packages"]
    LoadPkg --> ParseAST["Parse Go AST"]
    ParseAST --> CGo{"CGo Used?"}
    CGo -->|Yes| CGoParse["Process CGo Declarations"]
    CGo -->|No| SSAGen["Generate SSA IR"]
    CGoParse --> SSAGen
    SSAGen --> LLVMIR["Generate LLVM IR"]
    LLVMIR --> Interp["Partial Evaluation"]
    Interp --> Optimize["Optimize"]
    Optimize --> Target{"Target Format?"}
    Target -->|Object| Object["Output .o File"]
    Target -->|Binary| Binary["Output Binary"]
    Target -->|WebAssembly| Wasm["Output .wasm File"]
    
    subgraph "Package Loading"
        LoadPkg
        ParseAST
        CGoParse
    end
    
    subgraph "IR Generation"
        SSAGen
        LLVMIR
        Interp
    end
    
    subgraph "Backend"
        Optimize
        Object
        Binary
        Wasm
    end
```

**Diagram: Compilation Pipeline**

Sources: [builder/build.go:96-356](builder/build.go:96-356), [compiler/compiler.go:276-356](compiler/compiler.go:276-356)

### Package Loading

The first stage of compilation is loading the necessary packages:

1. **Package Resolution**: Using the Go module system to resolve dependencies
2. **File Collection**: Gathering all Go source files for each package
3. **CGo Processing** (if needed): Processing C code embedded in Go files

TinyGo uses a custom package loader (`loader.Load`) that works with the standard Go build system to resolve dependencies while honoring build tags appropriate for the target platform.

Sources: [loader/loader.go:106-265](loader/loader.go:106-265)

### CGo Processing

When a package uses CGo (via `import "C"`), TinyGo processes the C code using libclang:

1. Extract C preamble (code before `import "C"`)
2. Parse the C code to extract types, functions, and constants
3. Generate Go stubs for C functions and types

The CGo processor transforms C declarations into Go declarations that can be understood by the Go type checker and later converted to appropriate LLVM calls.

Sources: [cgo/cgo.go:124-145](cgo/cgo.go:124-145), [cgo/libclang.go:113-115](cgo/libclang.go:113-115)

### SSA Generation

Go source code is transformed into Static Single Assignment (SSA) form, an intermediate representation where each variable is assigned exactly once:

1. Parse Go files into AST
2. Type check using Go's standard type checker
3. Convert to SSA using Go's standard SSA package
4. Build SSA for the entire program

The SSA representation makes optimizations and analysis easier for subsequent compilation stages.

Sources: [compiler/compiler.go:283-299](compiler/compiler.go:283-299)

### LLVM IR Generation

The TinyGo compiler converts SSA to LLVM Intermediate Representation (IR):

1. Translate Go packages to LLVM modules
2. Implement Go-specific features (interfaces, defer, etc.)
3. Generate special runtime calls as needed

This stage handles the mapping between Go's semantics and LLVM's lower-level representation.

Sources: [compiler/compiler.go:385-390](compiler/compiler.go:385-390)

### Optimization

TinyGo performs several optimization passes:

1. **Partial Evaluation**: Evaluates package initialization at compile time when possible
2. **LLVM Optimizations**: Standard optimizations based on the configured level
3. **Size Optimizations**: Special passes to reduce binary size

The optimization level can be configured via the `-opt` flag, with options ranging from minimal (`0`) to size-optimized (`z`).

Sources: [compileopts/config.go:165-182](compileopts/config.go:165-182), [builder/build.go:483](builder/build.go:483)

## Key Subsystems

### Interface Implementation

Go interfaces pose a unique challenge for a compiler targeting small devices. TinyGo implements interfaces efficiently:

```mermaid
flowchart TB
    subgraph "Runtime Type System"
        TypeCode["Type Codes (Metadata)"]
        ItfTable["Interface Tables"]
    end
    
    subgraph "Interface Value"
        TypePtr["Type Pointer"]
        DataPtr["Data Pointer"]
    end
    
    subgraph "Interface Operations"
        TypeAssert["Type Assertions"]
        Method["Method Dispatch"]
    end
    
    TypeCode --> TypePtr
    ItfTable --> Method
    TypePtr --> TypeAssert
    DataPtr --> Method
```

**Diagram: Interface System**

Sources: [compiler/interface.go:77-85](compiler/interface.go:77-85), [compiler/interface.go:123-169](compiler/interface.go:123-169)

Interfaces are represented as a two-field structure:
- Type code pointer: Points to compile-time generated type information
- Value pointer: Points to the actual data

Type information is generated at compile time with details about methods, field layouts, and type identity, allowing efficient runtime operations like type assertions and method dispatching.

### Defer Implementation

The `defer` mechanism is implemented through a linked list of defer frames:

```mermaid
flowchart LR
    subgraph "Function Entry"
        DeferPtr["Defer List Pointer\n(Initially null)"]
    end
    
    subgraph "Defer Statement"
        Frame1["Defer Frame 1"]
        Frame2["Defer Frame 2"]
        Frame3["Defer Frame 3"]
    end
    
    subgraph "Function Exit"
        RunDefers["runtime.rundefers()"]
    end
    
    DeferPtr --> Frame1
    Frame1 --> Frame2
    Frame2 --> Frame3
    RunDefers --> Frame1
```

**Diagram: Defer Mechanism**

Sources: [compiler/defer.go:63-76](compiler/defer.go:63-76)

When a `defer` statement is encountered:
1. A new defer frame is allocated
2. Function pointer and arguments are stored in the frame
3. The frame is linked to the previous defer frame
4. The list head is updated

At function exit, `runtime.rundefers` is called to execute deferred functions in reverse order.

### Function Calling Convention

TinyGo implements an efficient calling convention for Go functions:

```mermaid
flowchart TB
    subgraph "Go Function"
        FnPtr["Function Pointer"]
        Context["Context Pointer"]
    end
    
    subgraph "Parameters"
        RegularParams["Regular Parameters"]
        ContextParam["Context Parameter"]
    end
    
    FnPtr --> Call["Function Call"]
    Context --> ContextParam
    RegularParams --> Call
    Call --> Result["Return Values"]
```

**Diagram: Function Calling Convention**

Sources: [compiler/calls.go:38-54](compiler/calls.go:38-54), [compiler/func.go:15-22](compiler/func.go:15-22)

Function values in TinyGo consist of two parts:
- Function pointer: Points to the actual code
- Context pointer: Used for closures (or null for regular functions)

All function calls include an implicit context parameter, enabling efficient closures and consistent ABI across different platforms.

### Special Target Support

TinyGo includes specialized support for WebAssembly and other targets:

```mermaid
flowchart TB
    subgraph "WebAssembly"
        WASM["WebAssembly Target"]
        WASI["WASI Target"]
    end
    
    subgraph "Features"
        Scheduler["Asyncify Scheduler"]
        Exports["WASM Exports"]
        WT["wasm-tools Integration"]
    end
    
    WASM --> Scheduler
    WASM --> Exports
    WASI --> Exports
    WASI --> WT
    
    subgraph "Libc Support"
        WASILibc["WASI-libc"]
        WASMBuiltins["WASM Builtins"]
    end
    
    WASI --> WASILibc
    WASM --> WASMBuiltins
```

**Diagram: WebAssembly Support**

Sources: [targets/wasm.json:1-30](targets/wasm.json:1-30)

WebAssembly support includes:
- WASI support for filesystem and other OS interfaces
- JavaScript interoperability
- Asyncify scheduler for goroutines
- WASM export annotations for exposing Go functions

## Build System Integration

The compiler integrates with a build system that manages the compilation process:

```mermaid
flowchart TB
    Command["TinyGo Command"] --> Build["Build Function"]
    Build --> Config["Load Config"]
    Config --> Machine["Create Target Machine"]
    Machine --> LoadPkgs["Load Packages"]
    LoadPkgs --> BuildPkgs["Build Packages"]
    
    subgraph "Package Jobs"
        BuildPkgs --> PackageJob1["Package 1"]
        BuildPkgs --> PackageJob2["Package 2"]
        BuildPkgs --> PackageJobN["Package N"]
    end
    
    PackageJob1 --> Link["Link Packages"]
    PackageJob2 --> Link
    PackageJobN --> Link
    
    Link --> Format["Format Output"]
    Format --> Binary["Final Binary"]
    
    subgraph "Libc Integration"
        LibC["Libc Selection"]
        LibMusl["musl"]
        LibPico["picolibc"]
        WASI["wasi-libc"]
    end
    
    Config --> LibC
    LibC --> LibMusl
    LibC --> LibPico
    LibC --> WASI
    LibC --> BuildPkgs
```

**Diagram: Build System Integration**

Sources: [builder/build.go:100-150](builder/build.go:100-150), [builder/library.go:50-76](builder/library.go:50-76)

The build system:
1. Parses and validates configuration options
2. Sets up a build cache to speed up incremental builds
3. Creates parallel compilation jobs for each package
4. Manages dependencies between packages
5. Handles C library integration (musl, picolibc, wasi-libc, etc.)
6. Performs linking and final binary generation

## Conclusion

TinyGo's compiler architecture is designed to efficiently translate Go code to a variety of target platforms with minimal overhead. By leveraging LLVM's optimization infrastructure and implementing specialized handling for Go-specific features like interfaces and defers, TinyGo achieves the goal of "Go for small places."

The compiler's modular design separates concerns like configuration, package loading, and code generation, making it extensible for new targets and language features. The focus on size optimization and careful memory management makes TinyGo suitable for constrained environments like microcontrollers and WebAssembly.

---

