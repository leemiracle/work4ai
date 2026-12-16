<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 1 QuickJS Overview · fetched 2026-11-17 -->

# QuickJS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



This document provides an introduction to QuickJS, a lightweight and embeddable JavaScript engine. It covers the purpose, architecture, core components, and key features of QuickJS. For detailed information about specific components, please refer to the corresponding documentation pages.

## Purpose and Scope

QuickJS is a small, fast, and ES2020-compliant JavaScript engine designed to be easily embeddable in other applications. It focuses on providing a standards-compliant JavaScript implementation with a small footprint and minimal dependencies, while still supporting modern JavaScript features.

The engine was created by Fabrice Bellard and Charlie Gordon to provide a lightweight alternative to larger JavaScript engines, making it suitable for environments with limited resources or applications that need to embed a JavaScript interpreter with low overhead.

Sources: [README.md:67-73](), [README.md:83-93]()

## Core Features

QuickJS offers a comprehensive set of features that make it a powerful yet lightweight JavaScript engine:

| Feature | Description |
|---------|-------------|
| Size | Small footprint - approximately 180 KiB for a simple "hello world" program |
| Performance | Low startup time and fast execution - runs ECMAScript Test Suite in ~100 seconds |
| Standards compliance | Almost complete ES2020 support, including modules, async/await, generators, and proxies |
| Compilation | Ability to compile JavaScript to standalone executables with no external dependencies |
| Memory management | Reference counting garbage collection with cycle removal |
| Mathematical extensions | Support for BigInt, BigFloat, BigDecimal, and operator overloading |
| Embeddability | Simple C API designed for easy integration |
| Standard library | Built-in modules providing system access and utilities |

Sources: [README.md:86-95]()

## Architecture Overview

QuickJS is organized into several key subsystems that work together to provide JavaScript execution capabilities.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph "QuickJS Engine"
        Core["Core Runtime System"]
        Compiler["Compiler & Bytecode"]
        Tools["Command-line Tools"]
        StdLib["Standard Library"]
        Extensions["Language Extensions"]
    end
    
    Core --- JSRuntime["JSRuntime"]
    Core --- JSContext["JSContext"]
    Core --- ValSys["Value System"]
    Core --- MemMgmt["Memory Management"]
    Core --- ModSys["Module System"]
    
    Compiler --- Parser["Parser"]
    Compiler --- BytecodeGen["Bytecode Generator"]
    Compiler --- CodeExec["Code Execution"]
    
    Tools --- QJS["qjs Interpreter"]
    Tools --- QJSC["qjsc Compiler"]
    Tools --- QJSCALC["qjscalc Calculator"]
    
    StdLib --- STDMod["std Module"]
    StdLib --- OSMod["os Module"]
    
    Extensions --- MathExt["Mathematical Extensions"]
    Extensions --- RegExpEng["RegExp Engine"]
    Extensions --- Unicode["Unicode Support"]
    
    Applications["External Applications"] -.- Core
    Applications -.- StdLib
```

Sources: [README.md:70-95](), [README.md:592-597]()

## Runtime System

The runtime system is the core of QuickJS, handling JavaScript execution, memory management, and object representation.

### Core Runtime Components

```mermaid
flowchart TB
    JSRuntime["JSRuntime"] --> MemAlloc["Memory Allocator"]
    JSRuntime --> AtomTable["Atom Table (Strings)"]
    JSRuntime --> ShapeCache["Shape Cache"]
    JSRuntime --> Contexts["Context List"]
    JSRuntime --> GC["Garbage Collection"]
    
    JSContext["JSContext"] --> GlobalObj["Global Object"]
    JSContext --> Values["JSValue Objects"]
    JSContext --> ClassProtos["Class Prototypes"]
    
    Values --> Primitives["Primitive Values"]
    Values --> Objects["JS Objects"]
    Values --> Functions["JS Functions"]
    
    JSRuntime -.-> JSContext
    
    subgraph "Memory Management"
        RefCount["Reference Counting"]
        CycleDetection["Cycle Detection"]
    end
    
    GC --> RefCount
    GC --> CycleDetection
```

Sources: [README.md:597-602](), [README.md:710-718]()

### JSRuntime and JSContext

The QuickJS runtime model is built around two main structures:

- **JSRuntime**: Represents a JavaScript runtime with its own memory allocator and garbage collector. It maintains shared resources like the atom table and shape cache. Multiple runtimes can exist independently, but objects cannot be shared between them.

- **JSContext**: Represents a JavaScript execution context with its own global object and built-in objects. Multiple contexts can exist within a single runtime and can share objects.

This separation allows for isolation between different execution environments while still enabling efficient resource sharing when needed.

Sources: [README.md:597-602](), [README.md:604-610]()

## JSValue System

JSValue is a core concept in QuickJS that represents any JavaScript value (primitive or object). The system uses reference counting for memory management with a cycle removal algorithm for handling circular references.

Key characteristics of the JSValue system:

- Primitive types (numbers, strings, booleans) and objects are represented as JSValue
- Uses reference counting for automatic memory management
- JSValues must be explicitly managed through JS_DupValue() and JS_FreeValue() in the C API
- Optimized representation for 32-bit integers to improve performance
- All JavaScript values are manipulated through this abstraction

Sources: [README.md:602-604](), [README.md:716-722]()

## Compilation and Execution

QuickJS uses a compact bytecode format for code execution. The compilation process is streamlined for efficiency.

### Compilation Pipeline

```mermaid
flowchart LR
    JSSource["JavaScript Source"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> BytecodeGen["Bytecode Generator"]
    BytecodeGen --> Bytecode["Bytecode"]
    
    Bytecode --> Interpreter["VM Interpreter"]
    
    Bytecode --> QJSC["qjsc Compiler"]
    QJSC --> CSource["C Source Code"]
    CSource --> CCompiler["C Compiler"]
    CCompiler --> Executable["Standalone Executable"]
    
    Executable --> Execution["Execution"]
    Interpreter --> Execution
```

Sources: [README.md:654-663](), [README.md:669-679]()

The compilation process has these key features:

- Direct bytecode generation without intermediate representations for speed
- Stack-based bytecode for compact representation 
- Pre-calculated maximum stack size for each function
- Multiple optimization steps for efficient code execution
- Optional compilation to C source code that can be compiled to standalone executables

Sources: [README.md:654-677]()

## Module System

QuickJS implements the ES6 module system, allowing for modular JavaScript code organization with proper imports and exports.

Module loading follows these rules:

- Module names with leading `.` or `..` are relative to current module path
- Module names without leading `.` or `..` are system modules (e.g., `std` or `os`)
- Module names ending with `.so` are native modules using the QuickJS C API

The module system supports dynamic loading, which allows for extensibility and code separation.

Sources: [README.md:302-309]()

## Standard Library

QuickJS provides a standard library with built-in modules for system interaction:

1. **Standard Module (`std`)**: Provides wrappers for libc stdlib.h and stdio.h, offering:
   - File operations
   - String manipulation
   - Process control
   - Global evaluation

2. **OS Module (`os`)**: Provides operating system-specific functionality:
   - Low-level file I/O
   - Signal handling
   - Timers
   - Asynchronous I/O
   - Worker threads

These modules enable JavaScript code to interact with the underlying system in a controlled manner.

Sources: [README.md:310-492]()

## Command-line Tools

QuickJS includes several command-line tools:

1. **`qjs` Interpreter**: A REPL (Read-Eval-Print Loop) for interactive JavaScript execution
   - Supports modules, scripts, and mathematical extensions
   - Includes command-line editing and completion

2. **`qjsc` Compiler**: Compiles JavaScript code to standalone executables
   - Can generate C source code or direct executables
   - Supports feature set configuration to reduce executable size
   - Handles modules and dependencies

3. **`qjscalc` Application**: A calculator application with extended mathematical capabilities
   - Supports arbitrary-precision arithmetic
   - Handles complex numbers, fractions, and more

Sources: [README.md:113-143](), [README.md:146-193](), [README.md:233-236]()

## C API

QuickJS provides a C API for embedding the engine in other applications, creating native modules, and extending the engine's functionality.

Key aspects of the C API:

- Simple design with explicit memory management
- Functions to create and manage runtime and context
- JSValue manipulation functions
- Exception handling
- Script evaluation
- Native module creation

The C API is designed to be straightforward to use while providing full access to the engine's capabilities.

Sources: [README.md:591-647]()

## Mathematical Extensions

QuickJS offers mathematical extensions, available in the `qjsbn` version, that provide support for:

- **BigInt**: Arbitrary-precision integers
- **BigFloat**: Arbitrary-precision floating-point numbers
- **BigDecimal**: Arbitrary-precision decimal numbers
- **Operator overloading**: Customize operator behavior for user-defined types
- Special directives:
  - `"use bigint"`: Makes BigInt the default for integers
  - `"use math"`: Enables mathematical mode where division and exponentiation on integers produce fractions

These extensions make QuickJS suitable for scientific computing and financial applications where precision is critical.

Sources: [README.md:292-301]()

## Memory Management

QuickJS uses a combination of reference counting and cycle detection for memory management:

- **Reference Counting**: Primary memory management strategy
  - Objects are freed when their reference count reaches zero
  - Provides deterministic memory deallocation
  - Efficient for most common use cases

- **Cycle Detection**: Supplementary algorithm to handle circular references
  - Runs periodically to detect and break reference cycles
  - Ensures that circular structures are eventually freed

This dual approach provides both efficiency and completeness in memory management.

Sources: [README.md:710-714]()

## Conclusion

QuickJS is a versatile JavaScript engine that combines standards compliance with a small footprint and efficient execution. Its modular architecture, comprehensive feature set, and simple C API make it suitable for a wide range of applications, from embedded systems to desktop utilities.

Whether used as a standalone JavaScript environment or embedded in other applications, QuickJS provides a powerful yet lightweight platform for JavaScript execution.

---

