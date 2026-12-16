# Page: QuickJS Overview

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

# Page: Version History and Changes

# Version History and Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [README.md](README.md)
- [VERSION](VERSION)
- [bench.md](bench.md)
- [readme.txt](readme.txt)

</details>



## Purpose and Scope

This document tracks the evolution of QuickJS through its various versions, focusing on key feature additions, JavaScript standards compliance updates, and performance improvements. It serves as a comprehensive reference for developers to understand when specific capabilities were added and what changes occurred between releases. For information about ECMAScript conformance details, see [ECMAScript Conformance](#1.2).

## Version Timeline Overview

QuickJS has evolved significantly since its first public release in July 2019. The timeline below shows major releases and their key features.

```mermaid
timeline
    title QuickJS Release Timeline
    section 2019
      July 9 : "First public release"
      July 21 : "Unicode 12.1.0 support"
      July 28 : "Dynamic import, Promise.allSettled"
      August 10 : "Class fields, Private methods"
      August 18 : "Module autodetection"
      September 1 : "globalThis support"
    section 2020
      January 5 : "BigDecimal, String.prototype.replaceAll"
      March 16 : "Error handling improvements"
      April 12 : "Cross-realm support, AggregateError"
      July 5 : "os.Worker support"
      September 6 : "Logical assignment operators"
      November 8 : "Function parameter optimizations"
    section 2021-2023
      March 2021 : "Array performance improvements"
      December 2023 : "Object.hasOwn, at() method"
    section 2024
      January 13 : "Top-level await, static blocks"
```

Sources: [Changelog:1-176](), [VERSION:1-2]()

## First Public Release and Early Evolution

QuickJS was first publicly released on July 9, 2019. The initial release established the foundation of the JavaScript engine with its core features:

- Lightweight and embeddable design
- Nearly complete ES2019 support
- Reference counting garbage collection
- Module system
- Command-line interpreter and compiler

Within the first month after release, several significant improvements were made:

- Unicode 12.1.0 support (July 21, 2019)
- Fixed multi-context creation
- Dynamic import support (July 28, 2019)
- Promise.allSettled implementation
- String.prototype.matchAll
- Public and private class fields (August 10, 2019)

Sources: [Changelog:173-169](), [README.md:67-95]()

## Feature Evolution Diagram

```mermaid
graph TD
    subgraph "JavaScript Features Evolution"
        First["First Release (July 2019)"] --> ES2019["ES2019 Support"]
        ES2019 --> Classes["Class Features (Aug 2019)"]
        Classes --> DynamicImport["Dynamic Import (July 2019)"]
        DynamicImport --> Promise["Promise Enhancements (2019-2020)"]
        Promise --> Operators["Operator Additions (2020)"]
        Operators --> BigNum["BigInt/BigDecimal (2020)"]
        BigNum --> ES2022["ES2022+ Features (2023-2024)"]
    end
    
    subgraph "API and Runtime Evolution"
        FirstR["Runtime v1 (2019)"] --> GC["GC Improvements (Dec 2019)"]
        GC --> CrossRealm["Cross-realm Support (Apr 2020)"]
        CrossRealm --> ErrorHandle["Error Handling (Mar 2020)"]
        ErrorHandle --> Workers["Worker Support (Jul 2020)"]
        Workers --> ArrayPerf["Array Performance (Mar 2021)"]
        ArrayPerf --> Unicode15["Unicode 15.0 (Dec 2023)"]
    end
```

Sources: [Changelog:1-176]()

## Major Releases Details

### 2024-01-13 (Latest)

This release brought several ES2023/ES2024 features:

- Top-level await support in modules
- Array and TypedArray methods: `with`, `toReversed`, `toSpliced`, `toSorted`
- String prototype methods: `isWellFormed` and `toWellFormed`
- `Object.groupBy` and `Map.groupBy`
- `Promise.withResolvers`
- Class static initialization blocks
- `in` operator support for private fields
- RegExp 'd' flag for indices
- Fixed RegExp zero length match logic and case insensitive flag

System improvements:
- Added Cosmopolitan build support
- Added `os.getpid()` and `os.now()`
- REPL now supports `await`

Sources: [Changelog:1-18](), [VERSION:1-2]()

### 2023-12-09

This release focused on adding ES2022 features and Unicode improvements:

- Added `Object.hasOwn`
- Added `at()` method to String, Array, and TypedArray prototypes
- Added `findLast` and `findLastIndex` to Array and TypedArray prototypes
- BigInt support enabled even with CONFIG_BIGNUM disabled
- Updated to Unicode 15.0.0

Sources: [Changelog:20-26]()

### 2021-03-27

This release focused on performance improvements:

- Faster `Array.prototype.push` and `Array.prototype.unshift`
- Added `JS_UpdateStackTop()`
- Fixed Windows console issues

Sources: [Changelog:28-33]()

### 2020 Releases

The year 2020 saw multiple releases that significantly enhanced QuickJS:

**2020-11-08:**
- Improved function parameter initializers
- Added environment variable functions: `std.setenv()`, `std.unsetenv()`, `std.getenviron()`
- Added `JS_EvalThis()`

**2020-09-06:**
- Added logical assignment operators
- Added IsHTMLDDA support
- Faster for-of loops
- `os.Worker` now takes a module filename as parameter
- qjsc: added -D option for dynamically loaded modules or workers

**2020-07-05:**
- Modified `JS_GetPrototype()` to return a live value
- Added Unicode support for characters larger than 16 bits in REPL
- Added `os.Worker`
- Improved object serialization
- Added `std.parseExtJSON`

**2020-04-12:**
- Added cross realm support
- Added `AggregateError` and `Promise.any`
- Added env, uid and gid options in `os.exec()`

**2020-03-16:**
- Reworked error handling in std and os libraries
- Added `std.loadFile()`, `std.strerror()`, `std.FILE.prototype.tello()`
- Added `JS_GetRuntimeOpaque()`, `JS_SetRuntimeOpaque()`, `JS_NewUint32()`
- Updated to Unicode 13.0.0

**2020-01-19:**
- Added `os.chdir()`
- Added `-I` option to qjs
- Modified operator overloading semantics to align with TC39 proposal
- Suppressed "use bigint" mode and simplified "use math" mode
- Changed BigDecimal suffix from 'd' to 'm'

**2020-01-05:**
- Made bignum code always compiled in with `--bignum` option added to qjs
- Added BigDecimal support
- Added `String.prototype.replaceAll`

Sources: [Changelog:34-96]()

### 2019 Late Releases

**2019-12-21:**
- Added nullish coalescing operator
- Added optional chaining
- Removed recursions in garbage collector
- Improved backtrace logic
- Added `JS_SetHostPromiseRejectionTracker()`
- Allowed exotic constructors
- Improved C++ compatibility

**2019-09-18 to 2019-10-27:**
- Added system call support through `os.exec`
- Added cross-compilation support
- Added `globalThis`
- Added `import.meta.url` and `import.meta.main`
- Added 'debugger' statement
- Added file system functions in the `os` module

**2019-07-28 to 2019-08-18:**
- Added dynamic import
- Added `Promise.allSettled`, `String.prototype.matchAll`, `Object.fromEntries`
- Improved async function and generator implementation
- Added BigInt support in Atomics
- Added public and private class fields, methods, and accessors

Sources: [Changelog:97-172]()

## Component Evolution Matrix

The following table shows how different components of QuickJS have evolved through major versions:

| Component | 2019 (Initial) | 2020 | 2021-2022 | 2023-2024 |
|-----------|----------------|------|-----------|-----------|
| **Core Runtime** | Basic reference counting GC | Improved GC, Cross-realm support | Optimized stack handling | Further optimizations |
| **JavaScript Support** | ES2019, basic modules | ES2020, BigInt, BigDecimal | ES2021 features | ES2022/2023 features, Top-level await |
| **Standard Library** | Basic std/os functions | Enhanced error handling, Workers | Enhancements | New OS functions |
| **RegExp Engine** | ES2019 support | Bug fixes | Case insensitive fixes | 'd' flag, Zero-length match fixes |
| **Unicode** | Unicode 12.1.0 | Unicode 13.0.0 | Maintenance | Unicode 15.0.0 |
| **qjsc Compiler** | Basic compilation | Dynamic module loading | Maintenance | Maintenance |

Sources: [Changelog:1-176](), [README.md:67-95]()

## API Stability and Changes

The QuickJS C API has maintained good stability across versions, with most additions being non-breaking. Notable API additions include:

```mermaid
graph TD
    subgraph "QuickJS C API Evolution"
        CoreAPI["Initial C API (2019)"] --> RuntimeAPI["Runtime API Additions (2020)"]
        RuntimeAPI --> ValueAPI["JSValue API Enhancements (2020)"]
        ValueAPI --> PrototypeAPI["JS_GetPrototype changes (2020)"]
        PrototypeAPI --> EvalAPI["Evaluation API (JS_EvalThis, 2020)"]
        EvalAPI --> StackAPI["Stack Handling (JS_UpdateStackTop, 2021)"]
    end
```

Key API changes:
- 2020-04-12: Added cross realm support
- 2020-03-16: Added `JS_GetRuntimeOpaque()`, `JS_SetRuntimeOpaque()`, `JS_NewUint32()`
- 2020-01-19: Modified operator overloading semantics
- 2019-09-18: Exported `JS_ValueToAtom()`
- 2019-08-10: Changed `JS_ToCStringLen()` prototype
- 2019-07-28: Exported `JS_NewPromiseCapability()`

Sources: [Changelog:34-176]()

## ECMAScript Compliance Evolution

QuickJS has progressively implemented ECMAScript features. The following table highlights when major ES features were added:

| ECMAScript Feature | Version Added | Date |
|--------------------|---------------|------|
| ES2019 (nearly complete) | First release | July 2019 |
| Class private fields and methods | Early update | August 2019 |
| Dynamic import | Early update | July 2019 |
| Optional chaining | 2019-12-21 | December 2019 |
| Nullish coalescing | 2019-12-21 | December 2019 |
| String.prototype.replaceAll | 2020-01-05 | January 2020 |
| Logical assignment operators | 2020-09-06 | September 2020 |
| at() method (ES2022) | 2023-12-09 | December 2023 |
| Top-level await | 2024-01-13 | January 2024 |
| Static class blocks | 2024-01-13 | January 2024 |

Sources: [Changelog:1-176](), [README.md:270-301]()

## Binary Size and Performance Considerations

QuickJS has maintained its goal of being a lightweight JavaScript engine throughout its development. 

- Initial release (2019): Executable size approximately 620KB
- Optimizations have focused on improving performance while keeping the engine small
- Array operation performance improvements in March 2021
- Regular expression engine optimizations in 2024

Sources: [README.md:85-87](), [bench.md:1-44]()

## Tools and Utilities Evolution

The command-line tools provided by QuickJS have also evolved:

- `qjs`: Enhanced with more options like `-I` in 2020-01-19
- `qjsc`: Added `-D` option for dynamic modules in 2020-09-06
- `qjsbn`: Maintained with bignum support
- REPL: Unicode support for characters larger than 16 bits (2020-07-05)
- Top-level await support in REPL (2024-01-13)

Sources: [Changelog:1-176](), [README.md:113-144]()

---

# Page: ECMAScript Conformance

# ECMAScript Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [readme.txt](readme.txt)
- [test262.conf](test262.conf)
- [test262_errors.txt](test262_errors.txt)

</details>



This document details QuickJS's compliance with the ECMAScript specification, including supported features and known limitations. For information about specific mathematical extensions to ECMAScript, see [Mathematical Extensions](#6).

## Overview of ECMAScript Support

QuickJS provides comprehensive support for modern JavaScript, implementing nearly the entire ES2019 specification with many ES2020 features. The engine passes 100% of the ECMAScript Test Suite (Test262) with only a small number of exceptions for edge cases.

QuickJS aims to be a standards-compliant JavaScript implementation with a focus on correctness and completeness rather than performance optimizations that might sacrifice spec compliance.

Sources: [README.md:70-90](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:70-90), [README.md:270-286](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:270-286)

## Supported ECMAScript Versions

QuickJS implements:
- Complete ES2019 specification including Annex B (legacy web compatibility features)
- Many ES2020 features
- BigInt support (part of ES2020)

The following diagram illustrates QuickJS's ECMAScript standard conformance:

```mermaid
flowchart TD
    subgraph "ECMAScript Standards Support"
        ES2019["ES2019 (ECMA-262 10th Edition)"]
        ES2020["ES2020 (ECMA-262 11th Edition)"]
        Future["Future ECMAScript Features"]
    end

    subgraph "QuickJS Implementation Status"
        QJS_Complete["Completely Implemented"]
        QJS_Partial["Partially Implemented"]
        QJS_Extensions["QuickJS Extensions"]
    end

    ES2019 --> QJS_Complete
    ES2020 --> QJS_Partial
    
    QJS_Extensions --> BigInt["BigInt Support"]
    QJS_Extensions --> BigFloat["BigFloat Extension"]
    QJS_Extensions --> OperatorOverloading["Operator Overloading"]
    QJS_Extensions --> DirectiveStripMode["use strip Directive"]
    QJS_Extensions --> DirectiveBigIntMode["use bigint Directive"]
    QJS_Extensions --> DirectiveMathMode["use math Directive"]
```

Sources: [README.md:70-72](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:70-72), [README.md:88-90](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:88-90), [README.md:288-301](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:288-301)

## Test262 Conformance

QuickJS has been extensively tested with the official ECMAScript Test262 test suite, which verifies compliance with the ECMAScript specification. The engine passes virtually all tests with only a handful of known exceptions.

### Test Suite Coverage

The Test262 suite used with QuickJS tests the following aspects:

- Core language features
- Built-in objects and methods
- Standard library functionality
- Edge cases and error handling
- Strict and non-strict mode behavior

```mermaid
graph TD
    subgraph "Test262 Test Categories"
        Core["Core Language Tests"]
        BuiltIns["Built-In Objects"]
        Annexes["Annex Features"]
        Modules["ES Modules"]
        Async["Async Features"]
    end
    
    subgraph "QuickJS Test Runner"
        TestRunner["test262 Runner"]
        Config["test262.conf Configuration"]
        ErrorList["Known Exceptions List"]
    end
    
    Core --> TestRunner
    BuiltIns --> TestRunner
    Annexes --> TestRunner
    Modules --> TestRunner
    Async --> TestRunner
    
    TestRunner --> Config
    TestRunner --> ErrorList
    
    TestRunner --> TestResults["Test Results"]
    
    TestResults --> PassedTests["Passed Tests"]
    TestResults --> KnownFailures["Known Failures"]
```

The `test262.conf` file defines which features are tested and which ones are skipped. QuickJS implements the vast majority of specified features, with only a small number excluded or marked for skipping.

Sources: [README.md:242-265](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:242-265), [test262.conf](https://github.com/quickjs-zh/QuickJS/blob/master/test262.conf), [test262_errors.txt](https://github.com/quickjs-zh/QuickJS/blob/master/test262_errors.txt)

### Known Exceptions

QuickJS has a small number of known test failures documented in the `test262_errors.txt` file. These primarily relate to:

1. Specific error handling edge cases
2. Some collisions in lexical declarations in sloppy mode
3. Differences in reference handling for null/undefined

The total list of exceptions is very small (only 8 documented failures), highlighting the engine's high level of conformance.

Sources: [test262_errors.txt](https://github.com/quickjs-zh/QuickJS/blob/master/test262_errors.txt)

## Supported and Unsupported Features

### Fully Supported ES2019 Features

QuickJS implements almost all ES2019 features including:

- ES modules
- Async generators
- Proxies
- Full Annex B support (legacy web compatibility)
- Object spread/rest
- Optional catch binding
- JSON superset
- String trimming
- Array.prototype.flat/flatMap
- Symbol.prototype.description
- Well-formed JSON.stringify

### ES2020 Features Supported

- BigInt (native support in the core engine)
- Dynamic import
- Nullish coalescing operator
- Optional chaining
- globalThis
- Promise.allSettled
- String.prototype.matchAll

### Currently Unsupported Features

The following features are currently not supported by QuickJS:

- Realms (although the C API supports different runtimes and contexts)
- Tail calls
- ECMA402 (Internationalization API)

Sources: [README.md:270-286](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:270-286), [test262.conf:46-209](https://github.com/quickjs-zh/QuickJS/blob/master/test262.conf:46-209)

The following table summarizes the feature support status:

| Feature Category | Support Level | Notes |
|------------------|---------------|-------|
| ES2019 Core Language | Complete | Including modules, async generators |
| ES2019 Built-ins | Complete | Full implementation of standard objects |
| ES2020 Features | Partial | BigInt, globalThis, etc. fully supported |
| Tail Calls | Not Supported | Considered overly complex for limited benefit |
| Realms | Not Supported | C API provides similar functionality |
| Internationalization | Not Supported | ECMA402 not implemented |

Sources: [README.md:274-277](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:274-277), [README.md:283-285](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:283-285)

## QuickJS Language Extensions

QuickJS implements several extensions to the ECMAScript standard that enhance functionality while maintaining backward compatibility:

### Directives

1. `"use strip"` directive: Removes debugging information (including function source code) to save memory
2. `"use bigint"` directive: Makes BigInt the default for integers
3. `"use math"` directive: Enables "math mode" where division and power operators on integers produce fractions

### Mathematical Extensions

In the `qjsbn` version, QuickJS provides advanced mathematical capabilities:

- Native BigInt implementation (ES2020 standard)
- BigFloat support for arbitrary-precision floating-point numbers
- Operator overloading
- Math mode for advanced numerical computations

Scripts can also ignore the first line if it begins with `#!` for Unix script compatibility.

Sources: [README.md:288-301](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:288-301)

## Running ECMAScript Tests

QuickJS includes built-in support for running the Test262 test suite to verify its ECMAScript conformance. The test runner and configuration are part of the QuickJS distribution.

```mermaid
flowchart LR
    subgraph "Test262 Testing Flow"
        Test262Repo["Test262 Repository"]
        RunScript["run-test262 Script"]
        TestConf["test262.conf"]
        KnownErrors["test262_errors.txt"]
        Results["Test Results"]
    end
    
    Test262Repo --> |"Clone & Patch"| PreparedTests["Prepared Test Suite"]
    PreparedTests --> RunScript
    TestConf --> RunScript
    KnownErrors --> RunScript
    
    RunScript --> |"Execute Tests"| Results
    Results --> |"Compare with"| KnownErrors
    Results --> |"Generate"| Report["test262_report.txt"]
```

### Setting Up the Test Suite

1. Clone the Test262 repository
2. Apply the QuickJS patch for Test262
3. Run tests using the `run-test262` script

```
git clone https://github.com/tc39/test262.git test262
cd test262
git checkout 94b1e80ab3440413df916cd56d29c5a2fa2ac451
patch -p1 < ../tests/test262.patch
cd ..
make test2
```

### Test Configuration

The test262.conf file controls which tests and features are enabled:

- Sets which language features to test
- Controls strict vs. non-strict mode testing
- Enables/disables async tests and modules
- Lists features to skip that aren't yet implemented

You can run the tests with variations by using different configurations or modifying the `test262.conf` file.

Sources: [README.md:242-265](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:242-265), [test262.conf](https://github.com/quickjs-zh/QuickJS/blob/master/test262.conf)

## Conformance vs. Performance Trade-offs

QuickJS balances ECMAScript conformance with performance considerations. While the engine prioritizes correctness and standards compliance, it also aims to maintain reasonable performance for an interpreter.

The benchmarks in the QuickJS repository show that it performs well compared to other JavaScript interpreters, though naturally slower than JIT-compiled engines like V8. This performance profile is expected for an engine that prioritizes standards compliance and small footprint over raw execution speed.

Sources: [bench.md](https://github.com/quickjs-zh/QuickJS/blob/master/bench.md)

## Implementation Details Affecting Conformance

Several implementation characteristics of QuickJS contribute to its high level of ECMAScript conformance:

1. **Unicode Support**: QuickJS includes a dedicated Unicode library that handles normalization and other Unicode requirements for ECMAScript compliance

2. **Regular Expression Engine**: The engine has a custom regex implementation that supports all ES2019 regex features including Unicode properties

3. **Number Representation**: Numbers can be either 32-bit signed integers or 64-bit IEEE-754 floating-point values, with optimized paths for integer operations

4. **Memory Management**: Uses reference counting with cycle detection garbage collection, which allows for deterministic behavior without sacrificing conformance

5. **Bytecode Compilation**: Direct compilation to bytecode with multiple optimization steps, enabling correct behavior while maintaining reasonable performance

Sources: [README.md:653-741](https://github.com/quickjs-zh/QuickJS/blob/master/README.md:653-741)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



This document explains the high-level architecture of QuickJS and how its main components interact. It provides an overview of the central structures and systems that form the foundation of the QuickJS JavaScript engine.

For detailed information about specific components, see:
- [JSRuntime and JSContext](#2.1)
- [JSValue System](#2.2)
- [Memory Management](#2.3)
- [Atom System](#2.4)

## Architectural Overview

### QuickJS High-Level Architecture

```mermaid
graph TD
    Engine["QuickJS Engine"] --> Runtime["Core Runtime"]
    Engine --> Tools["Command-line Tools"]
    Engine --> StdLib["Standard Library"]
    Engine --> Extensions["Extensions"]
    
    Runtime --> JSRuntime["JSRuntime"]
    Runtime --> JSContext["JSContext"]
    Runtime --> JSValue["JSValue System"]
    Runtime --> Memory["Memory Management"]
    Runtime --> Compiler["Compiler & Bytecode"]
    Runtime --> Objects["Object System"]
    Runtime --> Modules["Module System"]
    
    Tools --> QJS["qjs Interpreter"]
    Tools --> QJSC["qjsc Compiler"]
    Tools --> QJSCalc["qjscalc Calculator"]
    
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"]
    
    Extensions --> BigNum["BigInt/BigFloat"]
    Extensions --> Unicode["Unicode Support"]
```

Sources: [README.md:69-72](), [quickjs.c:1-65]()

The core of QuickJS consists of the following main components:

1. **Core Runtime**: The foundation of the engine including JSRuntime, JSContext, JSValue, memory management, and execution model
2. **Command-line Tools**: A set of programs for running JavaScript code (qjs, qjsc, qjscalc)
3. **Standard Library**: Built-in JavaScript modules for file I/O, OS interaction, etc.
4. **Extensions**: Optional features like BigInt/BigFloat support

This document focuses on the Core Runtime, which is the heart of the QuickJS engine.

## Core Runtime Components

### Component Relationships

```mermaid
graph TD
    JSRuntime["JSRuntime"] --> MemoryMgr["Memory Manager"]
    JSRuntime --> AtomTable["Atom Table"]
    JSRuntime --> ClassDefs["Class Definitions"]
    JSRuntime --> ShapeCache["Shape Cache"]
    JSRuntime --> JobQueue["Promise Job Queue"]
    JSRuntime --> ContextsList["JSContext List"]
    
    ContextsList --> JSContext["JSContext"]
    
    JSContext --> GlobalObj["Global Object"]
    JSContext --> Prototypes["Class Prototypes"]
    JSContext --> LoadedModules["Loaded Modules"]
    
    JSContext --> JSValues["JSValues"]
    
    JSValues --> Primitives["Primitives"]
    JSValues --> Objects["JS Objects"]
    JSValues --> Functions["JS Functions"]
    
    Objects --> ShapePtr["Shape Pointer"]
    Objects --> PropertyStorage["Property Storage"]
    
    ShapePtr --> ShapeCache
```

Sources: [quickjs.c:236-305](), [quickjs.c:412-458](), [quickjs.h:49-51]()

### JSRuntime

The JSRuntime is the central structure in QuickJS, defined in [quickjs.c:236-305](). Each runtime instance represents a completely isolated JavaScript environment. The runtime is responsible for:

- Memory allocation and management
- Garbage collection through reference counting and cycle detection
- Atom table management (for string interning)
- Class definitions and shape cache for objects
- Promise job queue
- Module loading system

A program can create multiple runtime instances, but there's no direct sharing of objects between them. The C API provides functions like `JS_NewRuntime()` and `JS_FreeRuntime()` to create and destroy runtime instances.

Sources: [quickjs.c:236-305](), [quickjs.h:334-348]()

### JSContext

A JSContext, defined in [quickjs.c:412-458](), represents a JavaScript execution context or realm. Each context has:

- Its own global object
- Built-in prototype objects (Object, Function, Array, etc.)
- JavaScript values and objects
- RegExp and eval capabilities (which can be disabled)

Multiple contexts can exist within a single runtime, allowing for isolated execution environments that can share objects when needed. The contexts within a runtime are linked in a list from the `context_list` field of JSRuntime.

Sources: [quickjs.c:412-458](), [quickjs.h:353-368]()

### JSValue

JSValue, defined throughout [quickjs.h:66-245](), is the core representation of JavaScript values. QuickJS uses efficient encoding techniques:

1. **NaN-boxing** (default in 32-bit systems): Encodes all values into a 64-bit integer, using the IEEE-754 NaN patterns to store pointers and other data
2. **Tagged union** (used in 64-bit systems): Uses a tag field and a union to store different types of values

JSValue handles all JavaScript value types:
- Primitive values (numbers, booleans, null, undefined)
- String and symbol references
- Object references
- Special values (exceptions, uninitialized)

The reference counting system is integrated into the JSValue handling with functions like `JS_DupValue()` and `JS_FreeValue()`.

Sources: [quickjs.h:66-245](), [quickjs.c:460-464]()

### Memory Management

QuickJS uses a combination of techniques for memory management:

1. **Reference counting**: Each object has a reference count that is incremented when referenced and decremented when dereferenced. When the count reaches zero, the object is freed.
2. **Cycle detection**: A separate garbage collector phase detects and removes circular references that reference counting alone cannot handle.

This approach provides deterministic cleanup in most cases, with fallback cycle detection for complex cases. The garbage collection phases are defined in the `JSGCPhaseEnum` enumeration [quickjs.c:211-214]().

Sources: [quickjs.c:211-214](), [README.md:711-713]()

### Compiler and Execution Pipeline

```mermaid
flowchart LR
    Source["JavaScript Source"] --> Parser["Parser"]
    Parser --> BytecodeGen["Bytecode Generator"]
    BytecodeGen --> Bytecode["Bytecode"]
    Bytecode --> Interpreter["VM Interpreter"]
    Interpreter --> Result["Result"]
    
    Bytecode --> QJSC["qjsc Compiler"]
    QJSC --> CSource["C Source"]
    CSource --> CCompiler["C Compiler"]
    CCompiler --> Executable["Executable"]
    Executable --> Interpreter
```

Sources: [README.md:654-667]()

The compiler is designed for speed, with no intermediate representation such as an AST, making it suitable for on-the-fly compilation. The bytecode is optimized for size and execution efficiency. The maximum stack size is computed at compile time to avoid runtime stack overflow checks.

The bytecode operations are defined in the `OPCodeEnum` enumeration [quickjs.c:995-1015](), which includes operations for all JavaScript language features.

Sources: [README.md:654-667](), [quickjs.c:995-1015]()

### Object System

QuickJS uses a shape-based object system for efficient property access, defined in [quickjs.c:858-969]():

- Object shapes (property names and attributes) are shared between similar objects
- Shape hash table in the runtime stores and manages object shapes
- Arrays are optimized with fast access paths
- Support for all ECMAScript object types and exotic behaviors

The shape system allows efficient property lookup and storage, while minimizing memory usage by sharing common object layouts. Each object's shape points to an entry in the shape cache, which defines property names, attributes, and lookup structures.

Sources: [quickjs.c:858-969](), [README.md:695-701]()

## Execution Model

JavaScript execution in QuickJS follows these steps:

1. **Runtime creation**: A JSRuntime is created to manage resources
2. **Context creation**: A JSContext is created within the runtime
3. **Code evaluation**: JavaScript code is parsed, compiled to bytecode, and executed
4. **Value processing**: Results are handled as JSValue objects
5. **Cleanup**: Reference counting and GC handle memory cleanup

The C API functions `JS_Eval()`, `JS_Call()`, and `JS_EvalFunction()` provide different ways to execute JavaScript code.

Sources: [quickjs.h:784-790](), [quickjs.h:773-781]()

## Integration with Host Environment

### QuickJS C API Structure

```mermaid
graph TD
    HostApp["Host Application"] --> JSAPI["QuickJS C API"]
    
    JSAPI --> RuntimeAPI["Runtime Management"]
    JSAPI --> ContextAPI["Context Operations"]
    JSAPI --> ValueAPI["Value Handling"]
    JSAPI --> EvalAPI["Code Evaluation"]
    JSAPI --> ObjectAPI["Object Manipulation"]
    JSAPI --> FunctionAPI["Function Calling"]
    
    RuntimeAPI --> JSRuntime["JSRuntime"]
    ContextAPI --> JSContext["JSContext"]
    ValueAPI --> JSValue["JSValue"]
    
    JSRuntime --> JSContext
    JSContext --> JSValue
```

Sources: [quickjs.h:334-368](), [quickjs.h:506-682](), [quickjs.h:784-790]()

The C API enables:
- Creating and managing runtime environments
- Evaluating JavaScript code
- Manipulating JavaScript values from C
- Exposing C functions to JavaScript
- Handling callbacks between JavaScript and C

The integration API is designed to be simple yet complete, making it easy to embed QuickJS in other applications. The key API functions include:

| Category | Key Functions | Purpose |
|----------|---------------|---------|
| Runtime Management | `JS_NewRuntime`, `JS_FreeRuntime` | Create and destroy runtime instances |
| Context Management | `JS_NewContext`, `JS_FreeContext` | Create and destroy contexts |
| Value Handling | `JS_NewXXX`, `JS_ToXXX`, `JS_DupValue`, `JS_FreeValue` | Create, convert, and manage values |
| Code Execution | `JS_Eval`, `JS_Call`, `JS_EvalFunction` | Execute JavaScript code |
| Object Manipulation | `JS_GetProperty`, `JS_SetProperty`, `JS_DefineProperty` | Work with JavaScript objects |
| Error Handling | `JS_GetException`, `JS_Throw`, `JS_IsException` | Handle JavaScript exceptions |

Sources: [quickjs.h:334-368](), [quickjs.h:952-970]()

## Extensibility

QuickJS can be extended in several ways:

1. **C Functions**: Define new functions in C and expose them to JavaScript using `JS_NewCFunction()` and related functions
2. **Custom Classes**: Define custom object types with specific behaviors using `JS_NewClass()`
3. **Native Modules**: Create native modules that can be imported from JavaScript
4. **Memory Handlers**: Provide custom memory allocation functions via `JS_NewRuntime2()`
5. **Module Loaders**: Customize how modules are loaded and resolved with `JS_SetModuleLoaderFunc()`

This architecture allows QuickJS to be both small and fully-featured, making it suitable for embedded systems and other environments where resources are limited.

Sources: [quickjs.h:487-505](), [quickjs.h:873-877](), [quickjs.h:952-970]()

---

# Page: JSRuntime and JSContext

# JSRuntime and JSContext

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)

</details>



This document explains the two fundamental structures of the QuickJS JavaScript engine: JSRuntime and JSContext. These structures form the core architecture that enables JavaScript execution within QuickJS. JSRuntime is responsible for memory management and global resources, while JSContext provides isolated execution environments with their own global objects.

For information about the internal value representation system, see [JSValue System](#2.2). For details about memory management, see [Memory Management](#2.3).

## Relationship and Hierarchy

```mermaid
graph TD
    Runtime["JSRuntime (Object Heap)"]
    Context1["JSContext 1"]
    Context2["JSContext 2"]
    Context3["JSContext 3"]
    
    Runtime --> Context1
    Runtime --> Context2
    Runtime --> Context3
    
    Context1 --> GlobalObj1["Global Object 1"]
    Context2 --> GlobalObj2["Global Object 2"]
    Context3 --> GlobalObj3["Global Object 3"]
```

Sources: [quickjs.c:236-306](quickjs.c:236-306), [quickjs.c:412-458](quickjs.c:412-458), [quickjs.h:48-53](quickjs.h:48-53)

The relationship between JSRuntime and JSContext follows a one-to-many pattern:

- A single JSRuntime can host multiple JSContexts
- Each JSContext belongs to exactly one JSRuntime
- Each JSContext has its own global object and environment
- Multiple contexts within the same runtime can share objects
- Different runtimes cannot exchange objects directly

This structure mirrors how web browsers isolate origins (contexts) while allowing same-origin frames to share JavaScript objects.

## JSRuntime Structure

### Core Components of JSRuntime

```mermaid
graph TD
    Runtime["JSRuntime"]
    
    subgraph "Memory Management"
        MemAlloc["Memory Functions (mf)"]
        MemState["Malloc State"]
        StackLimits["Stack Size/Limits"]
        GCThreshold["malloc_gc_threshold"]
    end
    
    subgraph "Object System"
        Classes["class_array"]
        ShapeTable["shape_hash"]
        GCObjList["gc_obj_list"]
    end
    
    subgraph "String Internment"
        Atoms["atom_array/atom_hash"]
    end
    
    subgraph "Execution"
        ContextList["context_list"]
        Exception["current_exception"]
        StackFrame["current_stack_frame"]
        Interrupt["interrupt_handler"]
    end
    
    subgraph "Asynchronous Features"
        JobQueue["job_list"]
        ModuleSys["Module Functions"]
    end
    
    Runtime --> MemAlloc
    Runtime --> MemState
    Runtime --> StackLimits
    Runtime --> GCThreshold
    Runtime --> Classes
    Runtime --> ShapeTable
    Runtime --> GCObjList
    Runtime --> Atoms
    Runtime --> ContextList
    Runtime --> Exception
    Runtime --> StackFrame
    Runtime --> Interrupt
    Runtime --> JobQueue
    Runtime --> ModuleSys
```

Sources: [quickjs.c:236-306](quickjs.c:236-306), [quickjs.h:334-348](quickjs.h:334-348)

JSRuntime serves as the container for all resources in a QuickJS instance. Its key responsibilities include:

1. **Memory Management**
   - Custom memory allocation functions (`mf`)
   - Memory state tracking (`malloc_state`)
   - Stack size limitations (`stack_size`, `stack_top`, `stack_limit`)
   - Garbage collection threshold (`malloc_gc_threshold`)

2. **Object System**
   - Class registry for JavaScript objects (`class_array`)
   - Shape cache for object property layouts (`shape_hash`)
   - List of all GC objects (`gc_obj_list`, `gc_zero_ref_count_list`)

3. **String Management**
   - Atom table for efficient string internment (`atom_hash`, `atom_array`)

4. **Execution Control**
   - List of all contexts in this runtime (`context_list`)
   - Current exception for propagation (`current_exception`)
   - Current stack frame (`current_stack_frame`)
   - Interrupt handler for execution timeouts (`interrupt_handler`)

5. **Asynchronous Features**
   - Promise job queue (`job_list`)
   - Module loading system (`module_normalize_func`, `module_loader_func`)

## JSContext Structure

### Core Components of JSContext

```mermaid
graph TD
    Context["JSContext"]
    
    subgraph "Runtime Connection"
        RT["rt (JSRuntime*)"]
        Link["link (list_head)"]
    end
    
    subgraph "Global Environment"
        GlobalObj["global_obj"]
        GlobalVarObj["global_var_obj"]
    end
    
    subgraph "Standard Objects"
        ClassProtos["class_proto[]"]
        FuncProto["function_proto"]
        FuncCtor["function_ctor"]
        ArrayCtor["array_ctor"]
        RegExpCtor["regexp_ctor"]
        PromiseCtor["promise_ctor"]
        ErrorProtos["native_error_proto[]"]
        IterProtos["iterator_proto/async_iterator_proto"]
    end
    
    subgraph "Execution State"
        ArrayShape["array_shape"]
        Random["random_state"]
        Interrupt["interrupt_counter"]
    end
    
    subgraph "Module System"
        Modules["loaded_modules"]
    end
    
    Context --> RT
    Context --> Link
    Context --> GlobalObj
    Context --> GlobalVarObj
    Context --> ClassProtos
    Context --> FuncProto
    Context --> FuncCtor
    Context --> ArrayCtor
    Context --> RegExpCtor
    Context --> PromiseCtor
    Context --> ErrorProtos
    Context --> IterProtos
    Context --> ArrayShape
    Context --> Random
    Context --> Interrupt
    Context --> Modules
```

Sources: [quickjs.c:412-458](quickjs.c:412-458), [quickjs.h:353-357](quickjs.h:353-357)

JSContext represents a complete JavaScript execution environment or "realm." Each context contains:

1. **Runtime Connection**
   - Pointer to parent runtime (`rt`)
   - Link in runtime's context list (`link`)

2. **Global Environment**
   - Global object (`global_obj`) - the `this` value at global scope
   - Global variable object (`global_var_obj`) - stores let/const definitions

3. **Standard Objects**
   - Class prototypes array (`class_proto`)
   - Function prototype and constructor (`function_proto`, `function_ctor`)
   - Built-in constructors (`array_ctor`, `regexp_ctor`, `promise_ctor`)
   - Error prototypes (`native_error_proto`)
   - Iterator prototypes (`iterator_proto`, `async_iterator_proto`)

4. **Execution State**
   - Initial shape for Array objects (`array_shape`)
   - Random state for Math.random() (`random_state`)
   - Interrupt counter (`interrupt_counter`)

5. **Module System**
   - List of loaded modules (`loaded_modules`)

## Lifecycle Management

```mermaid
sequenceDiagram
    participant App as Application
    participant RT as JSRuntime
    participant Ctx as JSContext
    
    App->>RT: JS_NewRuntime()
    Note right of RT: Runtime created with default settings
    
    App->>RT: JS_SetMemoryLimit(rt, limit)
    App->>RT: JS_SetGCThreshold(rt, threshold)
    App->>RT: JS_SetMaxStackSize(rt, stack_size)
    
    App->>Ctx: JS_NewContext(rt)
    Note right of Ctx: Context created with standard objects
    
    alt Selective Initialization
        App->>Ctx: JS_NewContextRaw(rt)
        Note right of Ctx: Minimal context without standard objects
        App->>Ctx: JS_AddIntrinsicBaseObjects(ctx)
        App->>Ctx: JS_AddIntrinsicDate(ctx)
        Note right of Ctx: Selective feature initialization
    end
    
    App->>Ctx: JS_Eval(ctx, script, ...)
    Ctx->>RT: Memory allocation, object creation
    
    App->>Ctx: JS_FreeContext(ctx)
    Note right of Ctx: Context resources freed
    
    App->>RT: JS_FreeRuntime(rt)
    Note right of RT: Runtime resources freed
```

Sources: [quickjs.h:334-348](quickjs.h:334-348), [quickjs.h:353-357](quickjs.h:353-357), [quickjs.h:365-382](quickjs.h:365-382)

The lifecycle of JSRuntime and JSContext follows a clear pattern:

1. **Creation**
   - Create a runtime with `JS_NewRuntime()` or `JS_NewRuntime2()`
   - Create contexts within the runtime with `JS_NewContext()`
   - Optionally use `JS_NewContextRaw()` for minimal contexts with selective feature initialization

2. **Configuration**
   - Set memory limits with `JS_SetMemoryLimit()`
   - Set GC threshold with `JS_SetGCThreshold()`
   - Set stack size limit with `JS_SetMaxStackSize()`
   - Set interrupt handler with `JS_SetInterruptHandler()`

3. **Usage**
   - Evaluate scripts with `JS_Eval()`
   - Call functions with `JS_Call()`, `JS_Invoke()`
   - Create and manipulate objects and values

4. **Cleanup**
   - Free contexts with `JS_FreeContext()`
   - Free runtime with `JS_FreeRuntime()`

## Memory Management Between Runtime and Context

```mermaid
graph TB
    subgraph "JSRuntime"
        MemAlloc["Memory Allocator"]
        GC["Garbage Collection"]
        RefCount["Reference Counting"]
        AtomTable["Atom Table"]
        ShapeCache["Shape Cache"]
    end
    
    subgraph "JSContext 1"
        Objects1["JS Objects"]
        Values1["JS Values"]
        Globals1["Global Object"]
    end
    
    subgraph "JSContext 2"
        Objects2["JS Objects"]
        Values2["JS Values"]
        Globals2["Global Object"]
    end
    
    MemAlloc --> Objects1
    MemAlloc --> Values1
    MemAlloc --> Objects2
    MemAlloc --> Values2
    
    GC --> Objects1
    GC --> Objects2
    
    RefCount --> Values1
    RefCount --> Values2
    
    AtomTable --> Objects1
    AtomTable --> Objects2
    
    ShapeCache --> Objects1
    ShapeCache --> Objects2
```

Sources: [quickjs.c:236-306](quickjs.c:236-306), [quickjs.h:645-664](quickjs.h:645-664)

Memory management in QuickJS is handled primarily at the runtime level:

1. **Memory Allocation**: The runtime provides all memory allocation for all contexts.

2. **Reference Counting**: JSValues use reference counting for memory management:
   - `JS_DupValue()` increases the reference count
   - `JS_FreeValue()` decreases the reference count
   - When the count reaches zero, the value is freed

3. **Garbage Collection**: For handling cycles that reference counting cannot address:
   - Automatic cycle detection and removal when memory grows beyond threshold
   - Manual trigger with `JS_RunGC(rt)`

4. **Resource Sharing**: Contexts within the same runtime share:
   - The atom table (interned strings)
   - The shape cache (object property layouts)
   - Class definitions

This architecture enables multiple contexts to efficiently share memory resources while maintaining isolation between their execution environments.

## Using JSRuntime and JSContext in the C API

### Basic Usage Pattern

```c
// Create a new runtime
JSRuntime *rt = JS_NewRuntime();

// Configure runtime parameters
JS_SetMemoryLimit(rt, 1024 * 1024 * 8);  // 8MB memory limit
JS_SetGCThreshold(rt, 1024 * 1024);      // GC threshold at 1MB

// Create a new context within the runtime
JSContext *ctx = JS_NewContext(rt);

// Get the global object
JSValue global = JS_GetGlobalObject(ctx);

// Evaluate JavaScript code
JSValue result = JS_Eval(ctx, "1 + 1", 5, "<input>", 0);

// Use the result
int32_t n;
JS_ToInt32(ctx, &n, result);
printf("Result: %d\n", n);

// Free values
JS_FreeValue(ctx, result);
JS_FreeValue(ctx, global);

// Clean up context and runtime
JS_FreeContext(ctx);
JS_FreeRuntime(rt);
```

Sources: [quickjs.h:334-348](quickjs.h:334-348), [quickjs.h:353-357](quickjs.h:353-357), [quickjs.h:784-786](quickjs.h:784-786)

When working with JSRuntime and JSContext in the C API, keep these principles in mind:

1. **Value ownership**: All JSValues returned from API functions are owned by the caller and must be freed with `JS_FreeValue()` when no longer needed.

2. **Context-specific values**: JSValues must be freed in the same context where they were created.

3. **Cleanup order**: Contexts must be freed before their parent runtime is freed.

4. **Exception handling**: Most API functions can return the special value `JS_EXCEPTION`, which indicates an exception occurred. The actual exception object can be retrieved with `JS_GetException(ctx)`.

5. **Resource limitations**: Set appropriate memory and stack limits to prevent runaway scripts from consuming excessive resources.

The JSRuntime and JSContext structures provide a flexible foundation for embedding QuickJS in applications, allowing fine-grained control over memory usage while maintaining JavaScript language compliance.

---

# Page: JSValue System

# JSValue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)

</details>



The JSValue system is the cornerstone of data representation within QuickJS. It provides a unified type system for representing all JavaScript values in the C implementation of the engine. This document explains how QuickJS internally represents JavaScript values, how type information is encoded, and how to work with these values in the C API.

For information about memory management of JSValues, see [Memory Management](#2.3).

## Overview

JSValue is a data type that can represent any JavaScript value - primitives (numbers, strings, booleans) as well as objects and function references. It serves as the fundamental data exchange unit between the JavaScript runtime and C code.

### JSValue Representation

QuickJS uses two different JSValue representations depending on the architecture:

```mermaid
graph TD
    subgraph "JSValue Representations"
        direction TB
        A["JSValue"] --> B["NaN Boxing (32-bit systems)"]
        A --> C["Structure (64-bit systems)"]
        
        B --> D["64-bit integer where\nupper 32 bits = tag\nlower 32 bits = value/pointer"]
        
        C --> E["struct with tag and union:\n{union JSValueUnion u; int64_t tag;}"]
        E --> F["union contains int32, float64, or pointer"]
    end
```

Sources: [quickjs.h:196-245](quickjs.h:196-245)

#### NaN Boxing (32-bit Systems)

In 32-bit systems, QuickJS uses a technique called NaN boxing:

```c
typedef uint64_t JSValue;
```

In this representation:
- The upper 32 bits contain the type tag
- The lower 32 bits contain the value (for primitive types) or a pointer (for objects, strings, etc.)

This approach takes advantage of the fact that IEEE-754 floating point numbers have many bit patterns that represent NaN (Not a Number), and these can be repurposed to encode other types.

#### Structure (64-bit Systems)

In 64-bit systems, JSValue is a struct with two components:

```c
typedef struct JSValue {
    JSValueUnion u;
    int64_t tag;
} JSValue;

typedef union JSValueUnion {
    int32_t int32;
    double float64;
    void *ptr;
} JSValueUnion;
```

The `tag` identifies the type, and the `union` holds the actual value, which can be:
- An integer value (for JS_TAG_INT and JS_TAG_BOOL)
- A floating-point value (for JS_TAG_FLOAT64)
- A pointer to data structures like objects or strings (for reference types)

Sources: [quickjs.h:89-245](quickjs.h:89-245)

## Type Tags System

Each JSValue has a tag that identifies its type. The tag system is organized as follows:

```mermaid
graph TD
    subgraph "JSValue Type Tags"
        direction TB
        A["JSValue Tags"] --> B["Reference Types (negative tags)"]
        A --> C["Primitive Types (non-negative tags)"]
        
        B --> D["JS_TAG_OBJECT (-1)"]
        B --> E["JS_TAG_STRING (-7)"]
        B --> F["JS_TAG_SYMBOL (-8)"]
        B --> G["JS_TAG_BIG_INT (-10)"]
        
        C --> H["JS_TAG_INT (0)"]
        C --> I["JS_TAG_BOOL (1)"]
        C --> J["JS_TAG_NULL (2)"]
        C --> K["JS_TAG_UNDEFINED (3)"]
        C --> L["JS_TAG_FLOAT64 (7)"]
    end
```

Sources: [quickjs.h:67-88](quickjs.h:67-88)

The key principle is:
- **Negative tags** (-11 to -1) indicate reference-counted values (objects, strings, etc.)
- **Non-negative tags** (0 to 7) indicate primitive values that don't need reference counting

Common tag constants include:
- `JS_TAG_INT (0)`: 32-bit integer
- `JS_TAG_BOOL (1)`: Boolean value (0 or 1)
- `JS_TAG_NULL (2)`: JavaScript null
- `JS_TAG_UNDEFINED (3)`: JavaScript undefined
- `JS_TAG_OBJECT (-1)`: JavaScript object
- `JS_TAG_STRING (-7)`: JavaScript string
- `JS_TAG_FLOAT64 (7)`: 64-bit floating point number

QuickJS provides macros to access the tag and value:
- `JS_VALUE_GET_TAG(v)`: Get the tag
- `JS_VALUE_GET_INT(v)`, `JS_VALUE_GET_BOOL(v)`, `JS_VALUE_GET_PTR(v)`, etc.: Get the value based on type

Sources: [quickjs.h:106-117](quickjs.h:106-117), [quickjs.h:137-140](quickjs.h:137-140), [quickjs.h:210-216](quickjs.h:210-216)

## Reference Counting and Lifecycle

JSValues with negative tags (objects, strings, etc.) use reference counting for memory management:

```mermaid
graph TD
    subgraph "JSValue Lifecycle"
        direction TB
        A["Create JSValue\nJS_NewInt32, JS_NewString, etc."] --> B["Use JSValue\nJS_ToInt32, JS_ToString, etc."]
        B --> C{"Need to keep\nfor later use?"}
        C -->|"Yes"| D["JS_DupValue(ctx, val)\nIncrement ref_count"]
        D --> B
        C -->|"No"| E["JS_FreeValue(ctx, val)\nDecrement ref_count"]
        E --> F{"ref_count == 0?"}
        F -->|"Yes"| G["Free memory\n__JS_FreeValue(ctx, val)"]
        F -->|"No"| H["Keep object"]
    end
```

Sources: [quickjs.h:646-682](quickjs.h:646-682)

Key functions for reference counting:
- `JS_DupValue(ctx, val)`: Increment the reference count
- `JS_FreeValue(ctx, val)`: Decrement the reference count, and free the memory if it reaches zero

The reference counting system is efficient but requires careful management to avoid memory leaks.

## Creating and Converting JSValues

QuickJS provides several functions to create JSValues from C types:

```mermaid
graph LR
    subgraph "JSValue Conversion"
        direction TB
        A["C Types"] --> B["JSValue Creation\nJS_New* functions"]
        B --> C["JSValue"]
        C --> D["JSValue Extraction\nJS_To* functions"]
        D --> E["C Types"]
    end
```

Sources: [quickjs.h:508-567](quickjs.h:508-567), [quickjs.h:684-711](quickjs.h:684-711)

### Creating JSValues

- `JS_NewBool(ctx, val)`: Create a boolean
- `JS_NewInt32(ctx, val)`: Create a 32-bit integer
- `JS_NewFloat64(ctx, val)`: Create a floating-point number
- `JS_NewString(ctx, str)`: Create a string
- `JS_NewObject(ctx)`: Create an empty object

### Converting JSValues

- `JS_ToBool(ctx, val)`: Convert to boolean
- `JS_ToInt32(ctx, &res, val)`: Convert to integer
- `JS_ToFloat64(ctx, &res, val)`: Convert to floating-point
- `JS_ToString(ctx, val)`: Convert to string
- `JS_ToCString(ctx, val)`: Convert to C string (must be freed with `JS_FreeCString`)

### Special Values

QuickJS defines constants for common values:
- `JS_NULL`: JavaScript null
- `JS_UNDEFINED`: JavaScript undefined
- `JS_TRUE`: Boolean true
- `JS_FALSE`: Boolean false
- `JS_EXCEPTION`: Exception indicator

Sources: [quickjs.h:255-260](quickjs.h:255-260)

## Type Checking

Functions to check the type of a JSValue:

- `JS_IsNumber(val)`: Check if value is a number (integer or float)
- `JS_IsString(val)`: Check if value is a string
- `JS_IsObject(val)`: Check if value is an object
- `JS_IsBool(val)`: Check if value is a boolean
- `JS_IsNull(val)`: Check if value is null
- `JS_IsUndefined(val)`: Check if value is undefined
- `JS_IsException(val)`: Check if value is an exception

Sources: [quickjs.h:569-631](quickjs.h:569-631)

## Best Practices

1. **Always manage references correctly**:
   - Use `JS_DupValue` when storing a JSValue for later use
   - Use `JS_FreeValue` when you're done with a JSValue
   - Every `JS_DupValue` should have a matching `JS_FreeValue`

2. **Check for exceptions**:
   - After calling functions that can fail, use `JS_IsException(val)` to check if an exception occurred
   - If an exception occurred, use `JS_GetException(ctx)` to get the exception object

3. **Be mindful of type conversions**:
   - Use the appropriate type checking functions before conversion
   - Handle conversion errors properly

4. **Understand tag implications**:
   - Negative tags (-11 to -1) indicate reference-counted types
   - Non-negative tags (0 to 7) indicate primitive types that don't need reference counting

5. **Use the provided macros and functions**:
   - Use `JS_VALUE_GET_TAG(v)` to get the tag
   - Use type-specific getters like `JS_VALUE_GET_INT(v)` to get values

Sources: [quickjs.c:350-387](quickjs.c:350-387), [quickjs.h:645-682](quickjs.h:645-682)

## Example: Handling a JSValue

```c
// Creating a JSValue
JSValue val = JS_NewInt32(ctx, 42);

// Using the JSValue
int32_t num;
if (JS_ToInt32(ctx, &num, val) >= 0) {
    printf("Value: %d\n", num);
}

// Freeing the JSValue
JS_FreeValue(ctx, val);

// Creating an object and keeping it
JSValue obj = JS_NewObject(ctx);
// Store obj somewhere for later use
someStruct->savedObj = JS_DupValue(ctx, obj);
JS_FreeValue(ctx, obj);

// Later when done with the saved object
JS_FreeValue(ctx, someStruct->savedObj);
```

This illustrates the basic pattern of creating, using, and freeing JSValues in QuickJS.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO](TODO)
- [bench.md](bench.md)
- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



## Purpose and Scope

This document describes the memory management system in QuickJS, focusing on how memory is allocated, tracked, and reclaimed. It covers the reference counting mechanism, garbage collection process for cyclic references, and memory configuration options. For information about how JavaScript values are represented in memory, see [JSValue System](#2.2). For details about runtime and context management, see [JSRuntime and JSContext](#2.1).

## Memory Management Architecture

QuickJS employs a hybrid memory management approach that combines reference counting with cycle detection garbage collection. This architecture provides deterministic memory management while still handling complex scenarios like circular references.

**Memory Management System Overview**

```mermaid
graph TD
    subgraph "JSRuntime"
        MallocState["malloc_state"]
        MallocFuncs["mf (JSMallocFunctions)"]
        GCObjList["gc_obj_list"]
        GCZeroRefList["gc_zero_ref_count_list"]
        GCPhase["gc_phase"]
        GCThreshold["malloc_gc_threshold"]
    end
    
    Object["JSGCObjectHeader"]
    RefCountObj["JSRefCountHeader"]
    
    MallocState -->|"tracks"| MemStats["Memory Statistics\n- malloc_count\n- malloc_size\n- malloc_limit"]
    MallocFuncs -->|"provides"| MemFuncs["Custom Allocators\n- js_malloc\n- js_free\n- js_realloc"]
    
    Object -->|"tracked in"| GCObjList
    RefCountObj -->|"when ref_count = 0"| GCZeroRefList
    GCThreshold -->|"triggers GC when\nmemory > threshold"| GCPhase
    
    JSValue -->|"if complex type"| RefCountObj
    JSValue -->|"if object type"| Object
```

Sources: [quickjs.c:236-306](), [quickjs.h:318-330]()

The key components of this architecture include:

- **JSMallocState**: Tracks memory allocation statistics (count, size, limits)
- **JSMallocFunctions**: Custom memory allocation functions that can be provided
- **gc_obj_list**: Linked list of objects tracked by the garbage collector
- **gc_phase**: Current phase of garbage collection (none, decref, or remove_cycles)
- **malloc_gc_threshold**: Memory threshold that triggers garbage collection

## Reference Counting

Reference counting is the primary memory management mechanism in QuickJS. Each object that can be referenced from JavaScript has a reference count header that tracks the number of references to the object.

**Reference Counting Flow**

```mermaid
flowchart TD
    Create["JS_NewXXX()\nCreates object with ref_count=1"] --> Object["Object with JSRefCountHeader"]
    
    DupValue["JS_DupValue()"] -->|"ref_count++"| Object
    FreeValue["JS_FreeValue()"] -->|"ref_count--"| RefCheck["ref_count == 0?"]
    
    RefCheck -->|"Yes"| FreeObj["__JS_FreeValue()\nFrees object memory"]
    RefCheck -->|"No"| Object
```

Sources: [quickjs.h:90-92](), [quickjs.h:646-673]()

The reference count header is defined as:

```c
typedef struct JSRefCountHeader {
    int ref_count;
} JSRefCountHeader;
```

Key operations that modify reference counts:

| Function | Operation | Description |
|----------|-----------|-------------|
| `JS_NewXXX()` | Initialize | Creates object with reference count of 1 |
| `JS_DupValue()` | Increment | Increases reference count |
| `JS_FreeValue()` | Decrement | Decreases reference count, frees if zero |
| `JS_DupValueRT()` | Increment | Runtime-level version of JS_DupValue |
| `JS_FreeValueRT()` | Decrement | Runtime-level version of JS_FreeValue |

Only complex types (objects, strings, etc.) have reference counts. Primitive types like numbers and booleans do not.

## Garbage Collection

While reference counting efficiently handles most memory management scenarios, it cannot handle circular references. To address this limitation, QuickJS implements a cycle detection garbage collection mechanism.

**Garbage Collection Process**

```mermaid
flowchart TD
    Trigger["Trigger GC\n- memory > threshold\n- JS_RunGC() call"] --> Phase1["JS_GC_PHASE_DECREF"]
    
    Phase1 -->|"Process zero ref objects"| Phase2["JS_GC_PHASE_REMOVE_CYCLES"]
    
    Phase2 --> Mark["Mark Phase\n- Start from GC roots\n- Mark reachable objects"]
    Mark --> Sweep["Sweep Phase\n- Free unmarked objects\n- Handle detected cycles"]
    
    Sweep --> Done["GC Complete\nJS_GC_PHASE_NONE"]
```

Sources: [quickjs.c:210-214](), [quickjs.c:253-261]()

The garbage collection process includes these phases:

1. **Trigger**: GC is triggered when memory usage exceeds the threshold or when explicitly called
2. **Decref Phase**: Process objects with zero reference counts
3. **Cycle Detection Phase**: 
   - Mark reachable objects starting from GC roots
   - Sweep and free unmarked objects, which are part of unreachable cycles

Objects that might participate in cycles are managed through a special header:

```c
struct JSGCObjectHeader {
    int ref_count;          /* must come first, 32-bit */
    JSGCObjectTypeEnum gc_obj_type : 4;
    uint8_t mark : 4;       /* used by the GC */
    struct list_head link;  /* links to gc_obj_list */
};
```

QuickJS's cycle detection algorithm doesn't require explicit handling of GC roots in C code, making it easier to implement custom objects.

Sources: [quickjs.c:347-357]()

## Memory Allocation Functions

QuickJS provides a comprehensive set of memory allocation functions for both runtime-level and context-level operations:

| Function | Description |
|----------|-------------|
| `js_malloc(ctx, size)` | Allocate memory with context tracking |
| `js_free(ctx, ptr)` | Free memory allocated with js_malloc |
| `js_realloc(ctx, ptr, size)` | Resize a memory block |
| `js_mallocz(ctx, size)` | Allocate zero-initialized memory |
| `js_malloc_rt(rt, size)` | Runtime-level allocation |
| `js_free_rt(rt, ptr)` | Runtime-level free |
| `js_realloc_rt(rt, ptr, size)` | Runtime-level realloc |

Sources: [quickjs.h:387-400]()

The functions manage memory tracking internally, updating allocation statistics and potentially triggering garbage collection when needed.

## Memory Limits and Configuration

QuickJS allows configuring memory limits and obtaining detailed memory usage statistics:

**Memory Configuration Options**

| Function | Description |
|----------|-------------|
| `JS_SetMemoryLimit(rt, limit)` | Set maximum memory allocation limit |
| `JS_SetGCThreshold(rt, threshold)` | Set GC trigger threshold |
| `JS_SetMaxStackSize(rt, size)` | Set maximum stack size |
| `JS_ComputeMemoryUsage(rt, s)` | Get detailed memory usage stats |
| `JS_RunGC(rt)` | Manually trigger garbage collection |

Sources: [quickjs.h:337-351]()

Memory usage statistics available through `JSMemoryUsage` include:

```c
typedef struct JSMemoryUsage {
    int64_t malloc_size, malloc_limit, memory_used_size;
    int64_t malloc_count;
    int64_t memory_used_count;
    int64_t atom_count, atom_size;
    int64_t str_count, str_size;
    int64_t obj_count, obj_size;
    int64_t prop_count, prop_size;
    /* Additional fields for various object types */
} JSMemoryUsage;
```

Sources: [quickjs.h:402-416]()

## Memory Management for Custom C Types

When implementing custom JavaScript classes with C data, proper memory management requires defining:

1. A **finalizer function** called when objects are freed
2. A **GC mark function** to identify references during garbage collection

**Custom Class Memory Management**

```mermaid
flowchart LR
    subgraph "JSClassDef"
        Finalizer["finalizer()"]
        GCMark["gc_mark()"]
    end
    
    subgraph "Object Lifecycle"
        Create["JS_NewObjectClass()"]
        Use["JS_SetOpaque()/JS_GetOpaque()"]
        Free["Object freed when ref_count=0"]
    end
    
    Create -->|"Creates object with class_id"| Use
    Use -->|"Manages opaque C data"| Free
    Free -->|"Calls"| Finalizer
    
    GC["Garbage Collection"] -->|"Calls during mark phase"| GCMark
    GCMark -->|"Marks references in\nopaque data"| GC
```

Sources: [quickjs.h:487-500]()

Example of class definition structure:

```c
JSClassDef my_class = {
    "MyClass",                  /* class_name */
    my_finalizer_function,      /* finalizer */
    my_gc_mark_function,        /* gc_mark */
    NULL,                       /* call (for function objects) */
    NULL                        /* exotic methods */
};
```

## Best Practices

For efficient memory management in QuickJS:

1. **Always free JSValues** when you're done with them using `JS_FreeValue()`
2. **Set appropriate memory limits** using `JS_SetMemoryLimit()` to prevent excessive memory usage
3. **Consider manually running GC** in memory-constrained environments with `JS_RunGC()`
4. **Implement proper finalizers** for custom classes to release associated resources
5. **Implement GC mark functions** for custom classes that contain references to other JS objects
6. **Monitor memory usage** with `JS_ComputeMemoryUsage()` to detect memory leaks

Sources: [README.md:435-443](), [quickjs.h:318-419]()

## Common Pitfalls

Some common memory management issues to avoid:

1. **Forgetting to free JSValues** - Results in memory leaks
2. **Double-freeing JSValues** - Can cause crashes
3. **Not implementing gc_mark** - Can lead to premature object collection
4. **Creating reference cycles** without breaking them - While the GC will eventually collect them, it's more efficient to break cycles
5. **Not setting memory limits** - Can lead to memory exhaustion in constrained environments

Sources: [quickjs.h:646-664]()

## Memory Management Implementation Details

QuickJS implements memory management with these key design choices:

1. **Reference counting** as the primary mechanism provides predictable cleanup
2. **Cycle detection** as a backup mechanism handles reference cycles
3. **Separate JSRuntime and JSContext** allows multiple contexts to share memory management
4. **Configurable memory limits** enable use in constrained environments
5. **Custom memory allocators** can be provided for specialized memory management

This hybrid approach balances performance with deterministic behavior, making QuickJS suitable for both embedded systems and larger applications.

Sources: [quickjs.c:236-306](), [README.md:92-92](), [README.md:712-713]()

---

# Page: Atom System

# Atom System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)

</details>



The Atom System in QuickJS provides an efficient string interning mechanism that enables unique identification and fast comparison of strings. By storing each unique string only once, it reduces memory usage and allows string equality checks to be performed by simple pointer comparison instead of character-by-character evaluation. The Atom System is a core component of QuickJS's internal architecture, used throughout the engine for property names, symbols, and various identifiers.

## Atom Fundamentals

An atom in QuickJS is essentially a unique identifier for a string. When a string is "atomized" (interned), it's stored once in a global table, and all references to that string can then use the atom identifier instead of duplicating the string content.

```mermaid
flowchart TD
    A["String: 'constructor'"] --> B["JS_NewAtom()"]
    C["String: 'constructor'"] --> B
    B --> D["JSAtom (uint32_t identifier)"]
    D --> E["Fast comparison (O(1))"]
    D --> F["Memory efficiency"]
    D --> G["Central string storage"]
```

Sources: [quickjs.h:54](), [quickjs.c:208](), [quickjs.c:242-247]()

### Key Benefits

The Atom System provides several important advantages:

1. **Memory Efficiency**: Each unique string is stored only once
2. **Performance**: String comparisons become simple integer comparisons
3. **Centralized String Management**: Strings are tracked in one place
4. **Standardization**: Common JavaScript strings (like property names) have predefined atoms

## Atom Architecture

The Atom System is implemented within the JSRuntime structure and consists of several key components:

```mermaid
classDiagram
    class JSRuntime {
        +JSAtomStruct** atom_array
        +uint32_t* atom_hash
        +int atom_size
        +int atom_count
        +int atom_hash_size
        +int atom_free_index
    }
    
    class JSAtomStruct {
        +JSRefCountHeader header
        +uint32_t len
        +uint8_t is_wide_char
        +uint32_t hash
        +uint8_t atom_type
        +uint32_t hash_next
        +uint8_t/uint16_t string_data
    }
    
    JSRuntime *-- JSAtomStruct : "stores"
```

Sources: [quickjs.c:236-247](), [quickjs.c:486-503]()

### Core Components

1. **atom_array**: An array of pointers to JSAtomStruct objects, indexed by atom identifiers
2. **atom_hash**: A hash table for quick lookups of atoms by their string content
3. **atom_size**: The total size of the atom_array
4. **atom_count**: The current number of atoms in use
5. **atom_hash_size**: The size of the atom hash table (always a power of two)
6. **atom_free_index**: Index of the first free slot in a free list for reusing atom slots

## Atom Types

QuickJS supports several different types of atoms, each serving a specific purpose:

| Atom Type | Value | Purpose |
|-----------|-------|---------|
| JS_ATOM_TYPE_STRING | 1 | Regular string atoms (most common) |
| JS_ATOM_TYPE_GLOBAL_SYMBOL | 2 | Symbols created with Symbol.for() |
| JS_ATOM_TYPE_SYMBOL | 3 | Regular symbols |
| JS_ATOM_TYPE_PRIVATE | 3 | Private class fields (uses same value as symbols but different hash) |

Sources: [quickjs.c:467-471]()

### Special Atoms

QuickJS predefines a set of common JavaScript strings as atoms during initialization. These include:

- JavaScript keywords (`if`, `else`, `var`, etc.)
- Common property names (`length`, `prototype`, `constructor`, etc.)
- Built-in method names (`toString`, `valueOf`, etc.)
- Special symbols (like `Symbol.iterator`)

These predefined atoms have fixed atom IDs and are listed in `quickjs-atom.h` which is included in the codebase.

Sources: [quickjs.c:972-985](), [quickjs.c:1017-1617]()

## Tagged Integers and Special Handling

For optimization purposes, QuickJS employs a technique to encode small integers directly as atoms without allocating memory:

```mermaid
flowchart TD
    A["Integer Value"] --> B{"Is numeric string?"}
    B -->|"Yes"| C["Encode as tagged integer"]
    B -->|"No"| D["Create standard atom"]
    C --> E["JSAtom with JS_ATOM_TAG_INT"]
    D --> F["JSAtom pointing to atom_array"]
```

Sources: [quickjs.c:2389-2464](), [quickjs.c:5380-5403]()

The system uses the high bit (`JS_ATOM_TAG_INT` defined as 1U << 31) to distinguish tagged integers from regular atom indices. This allows integers to be used directly as atoms without needing to allocate memory for their string representation.

## Atom Lifecycle

### Atom Creation

When creating a new atom, QuickJS follows these steps:

1. Check if the string can be represented as a tagged integer
2. Check if the string already exists in the atom hash table
3. If it exists, return the existing atom ID
4. If it doesn't exist, allocate a new JSAtomStruct, store the string, and add it to the hash table
5. Return the new atom ID

```mermaid
flowchart TD
    A["JS_NewAtom()"] --> B{"Is Number?"}
    B -->|"Yes"| C["Return tagged integer atom"]
    B -->|"No"| D{"In hash table?"}
    D -->|"Yes"| E["Return existing atom"]
    D -->|"No"| F["Create new atom"]
    F --> G["Add to atom_array"]
    F --> H["Add to hash table"]
    F --> I["Return new atom ID"]
```

Sources: [quickjs.c:5380-5556]()

### Reference Counting

Atoms use reference counting for memory management, similar to other objects in QuickJS. When an atom is used, its reference count is incremented with `JS_DupAtom()`, and when it's no longer needed, the reference count is decremented with `JS_FreeAtom()`.

Key functions:
- `JS_DupAtom()`: Increment the reference count
- `JS_FreeAtom()`: Decrement the reference count and potentially free the atom

Sources: [quickjs.c:2630-2643](), [quickjs.c:5586-5607]()

## Atom Hash Table

The atom hash table is a core component that enables quick lookups of atoms by their string content.

```mermaid
flowchart TD
    subgraph "Atom Hash Table"
        H1["Hash Bucket 1"] --> A1["Atom 1"]
        A1 --> A2["Atom 2"]
        H2["Hash Bucket 2"] --> A3["Atom 3"]
        H3["Hash Bucket 3"] --> A4["Atom 4"]
        A4 --> A5["Atom 5"]
    end
    S1["String lookup"] --> |"hash(string)"| H2
```

Sources: [quickjs.c:2562-2590](), [quickjs.c:5460-5483]()

### Hash Function

QuickJS uses a simple but effective hash function for strings:

- For 8-bit strings: `h = h * 263 + str[i]` for each character
- For 16-bit strings: same algorithm but with 16-bit characters

The hash table itself is a power-of-two sized array of buckets, with collision resolution through chaining.

Sources: [quickjs.c:2466-2493]()

## Atom API

The QuickJS API provides several functions for working with atoms:

| Function | Purpose |
|----------|---------|
| `JS_NewAtomLen(ctx, str, len)` | Create a new atom from a string with specified length |
| `JS_NewAtom(ctx, str)` | Create a new atom from a null-terminated string |
| `JS_NewAtomUInt32(ctx, n)` | Create a new atom representing an integer |
| `JS_DupAtom(ctx, atom)` | Increment the reference count of an atom |
| `JS_FreeAtom(ctx, atom)` | Decrement the reference count and possibly free the atom |
| `JS_AtomToValue(ctx, atom)` | Convert an atom to a JavaScript string value |
| `JS_AtomToString(ctx, atom)` | Convert an atom to a JavaScript string value |
| `JS_AtomToCString(ctx, atom)` | Convert an atom to a C string (must be freed) |
| `JS_ValueToAtom(ctx, val)` | Convert a JavaScript value to an atom |

Sources: [quickjs.h:424-433](), [quickjs.c:5380-5607]()

## Implementation Details

### Atom Initialization

QuickJS initializes a set of predefined atoms during runtime creation. These atoms include JavaScript keywords, common property names, and special symbols.

```mermaid
flowchart TD
    A["JS_NewRuntime()"] --> B["JS_InitAtoms()"]
    B --> C["Create predefined atoms"]
    C --> D["Store in atom_array"]
    C --> E["Add to hash table"]
```

Sources: [quickjs.c:1592-1619](), [quickjs.c:972-985]()

### Atom Resizing

When the atom hash table becomes too full (atom_count > atom_count_resize), QuickJS resizes it to maintain efficient lookups. This involves:

1. Allocating a new hash table with twice the size
2. Rehashing all existing atoms into the new table
3. Freeing the old hash table

Sources: [quickjs.c:2562-2590]()

### Special Atom Constants

QuickJS defines several special atom constants:

- `JS_ATOM_NULL` (0): Represents a null atom
- Predefined atom constants like `JS_ATOM_prototype`, `JS_ATOM_constructor`, etc.

These are used throughout the codebase to refer to common JavaScript strings without needing to create new atoms each time.

Sources: [quickjs.h:422](), [quickjs.c:972-985]()

## Performance Considerations

The Atom System significantly improves performance in several key areas:

1. **Property Access**: Object property access uses atoms, making property name comparison very fast
2. **Memory Usage**: By storing each unique string only once, memory usage is reduced
3. **String Comparison**: Comparing two strings that have been atomized is as simple as comparing their atom IDs
4. **Symbol Implementation**: JavaScript Symbols are implemented as special atoms

The atom hash table is also carefully designed to balance memory usage with lookup performance, automatically resizing when needed to maintain efficient access patterns.

Sources: [quickjs.c:2562-2590](), [quickjs.c:5380-5556]()

---

# Page: JavaScript Engine

# JavaScript Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.c](quickjs.c)
- [readme.txt](readme.txt)

</details>



This document provides an overview of the QuickJS JavaScript Engine, explaining how it compiles and executes JavaScript code. It covers the general architecture, compilation pipeline, bytecode format, execution model, and optimizations. For more detailed information about specific components, see the following pages:
- [Compilation Pipeline](#3.1) for details on how JavaScript source code is converted to bytecode
- [Bytecode Execution](#3.2) for specifics on how bytecode is interpreted
- [Regular Expression Engine](#3.3) for the implementation of regular expressions
- [Module System](#3.4) for how modules are loaded and executed

## Architecture Overview

The QuickJS JavaScript Engine uses a straightforward compilation and execution pipeline that prioritizes small code size and fast execution. It directly compiles JavaScript source code to bytecode without intermediate representations, then executes this bytecode through a virtual machine.

```mermaid
flowchart LR
    src["JavaScript Source"] --> parser["Parser"]
    parser --> bytecode["Bytecode Generator"]
    bytecode --> bc["Bytecode"]
    
    subgraph ExecutionPaths["Execution Paths"]
        bc --> direct["Direct Execution"]
        bc --> qjsc["qjsc Compiler"]
        qjsc --> csrc["C Source Code"]
        csrc --> gcc["C Compiler (gcc/clang)"]
        gcc --> exe["Native Executable"]
    end
    
    direct --> vm["VM Interpreter"]
    exe --> vm
    vm --> result["Execution Result"]
```

Sources: [README.md:654-666](), [quickjs.c:49-55]()

Key components include:
- **Parser**: Processes JavaScript source code and directly generates bytecode
- **Bytecode Generator**: Applies optimizations to the generated bytecode
- **VM Interpreter**: Executes the bytecode instructions
- **qjsc Compiler**: Optionally compiles bytecode to C source code for standalone executables

## Bytecode Format and Generation

QuickJS uses a stack-based bytecode format optimized for simplicity and compactness. The bytecode is generated directly in a single pass, without creating an intermediate abstract syntax tree (AST).

```mermaid
flowchart TB
    bc["JSFunctionBytecode"] --> code["byte_code_buf: Bytecode Buffer"]
    bc --> vars["vardefs: Local Variables"]
    bc --> closure["closure_var: Closure Variables"]
    bc --> args["arg_count: Argument Count"]
    bc --> varcount["var_count: Variable Count"]
    bc --> stack["stack_size: Maximum Stack Size"]
    bc --> cpool["cpool: Constant Pool"]
    bc --> dbg["debug: Debug Information"]
    
    dbg --> filename["filename: Source Filename"]
    dbg --> linenum["line_num: Line Number"]
    dbg --> source["source: Source Code"]
    dbg --> pc2line["pc2line_buf: PC to Line Mapping"]
```

Sources: [quickjs.c:584-624](), [README.md:654-666]()

Key characteristics:
- **Compile-time stack analysis**: Maximum stack size is calculated during compilation to avoid runtime overflow checks
- **Line number mapping**: Uses a compressed format to map bytecode positions to source code lines
- **Closure variable optimization**: Access to closure variables is optimized to be almost as fast as local variables
- **Constant pooling**: Literals and constants are stored in a constant pool for efficient reuse

## Execution Model

The bytecode is executed by a VM interpreter that processes instructions sequentially. QuickJS provides two options for the dispatch mechanism:

```mermaid
flowchart TB
    vm["VM Interpreter"] --> stack["Stack Management"]
    vm --> dispatch["Instruction Dispatch"]
    vm --> eval["Evaluation Logic"]
    
    dispatch --> direct["Direct Dispatch (if supported)"]
    dispatch --> switch["Switch Dispatch (fallback)"]
    
    eval --> ops["Operation Handlers"]
    eval --> calls["Function Call Handling"]
    eval --> exc["Exception Handling"]
```

Sources: [quickjs.c:49-55](), [README.md:667-675]()

The execution can follow two paths:
1. **Direct execution**: The bytecode is immediately executed by the VM interpreter
2. **Compiled execution**: The bytecode is compiled to C source code by `qjsc`, then compiled to a native executable with no external dependencies

During execution, the VM maintains a stack for:
- Function arguments
- Local variables
- Temporary values for expression evaluation

## Optimization Strategies

QuickJS employs several optimization strategies to maintain small size while achieving good performance:

1. **Single-pass compilation**: Generates bytecode directly without intermediate representations
2. **Compile-time analysis**: Pre-calculates stack requirements and performs static analysis
3. **Bytecode optimizations**: Multiple optimization passes on the generated bytecode
4. **Selectable features**: Optional features like `eval` or regular expressions can be disabled to produce smaller executables
5. **Efficient closures**: Optimizes access to variables in closures

Sources: [README.md:654-666](), [quickjs.c:49-50]()

## Integration with Other Components

The JavaScript Engine integrates with various other components of QuickJS:

```mermaid
flowchart TB
    jsengine["JavaScript Engine"] --> parser["Parser"]
    jsengine --> bytecode["Bytecode Generator"]
    jsengine --> vm["VM Interpreter"]
    
    vm --> gc["Memory Management (GC)"]
    vm --> regexp["RegExp Engine"]
    vm --> modules["Module System"]
    vm --> stdlib["Standard Library"]
    
    gc --> refcount["Reference Counting"]
    gc --> cyclerem["Cycle Removal"]
    
    modules --> loader["Module Loader"]
    modules --> resolver["Module Resolver"]
    
    stdlib --> globals["Global Objects"]
    stdlib --> stdmod["std Module"]
    stdlib --> osmod["os Module"]
```

Sources: [README.md:726-747](), [README.md:252-286](), [README.md:302-477]()

Key integrations:
- **Memory Management**: Uses reference counting with cycle removal for garbage collection
- **RegExp Engine**: A specialized engine optimized for JavaScript regular expressions
- **Module System**: Supports ES6 modules with various resolution strategies
- **Standard Library**: Provides access to built-in objects and functions

## Performance Characteristics

QuickJS prioritizes small code size and startup speed over raw execution performance. The engine can:

- Start up in less than 300 microseconds
- Run the complete ECMAScript Test Suite in about 95 seconds on a single core
- Generate compact standalone executables (~180 KiB for a "hello world" program)

Sources: [README.md:85-98](), [bench.md:6-24]()

The bytecode interpreter is optimized for:
- Fast startup time
- Low memory usage
- Deterministic behavior through reference counting
- Predictable execution without JIT compilation

## Feature Selection and Customization

When using `qjsc` to compile JavaScript to standalone executables, you can disable specific language features to reduce the size:

| Feature Flag | Description |
|--------------|-------------|
| `-fno-eval` | Removes support for the `eval` function |
| `-fno-regexp` | Removes the regular expression engine |
| `-fno-json` | Removes JSON parsing support |
| `-fno-proxy` | Removes Proxy object support |
| `-fno-bigint` | Removes BigInt support |
| `-flto` | Enables link-time optimization for smaller code |

Sources: [README.md:229-232](), [README.md:318-326]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [qjsc.c](qjsc.c)
- [quickjs.c](quickjs.c)

</details>



The QuickJS compilation pipeline is responsible for transforming JavaScript source code into executable bytecode. Unlike many other JavaScript engines that use intermediate representations, QuickJS is designed to compile source code directly into bytecode for efficiency. This page details the stages of this compilation process, how JavaScript source flows through the system, and how the resulting bytecode can be executed or further compiled.

For information about bytecode execution, see [Bytecode Execution](#3.2).

## Overall Compilation Flow

Here's a diagram showing the high-level flow of the compilation pipeline:

```mermaid
flowchart LR
    src["JavaScript Source"] --> parser["Parser"]
    parser --> bytecodeGen["Bytecode Generator"]
    bytecodeGen --> bytecode["Bytecode"]
    
    subgraph "Execution Paths"
        bytecode --> directExec["Direct Execution"]
        bytecode --> qjsc["qjsc Compiler"]
        
        qjsc --> cSrc["C Source Code"]
        cSrc --> sysCompiler["System Compiler"]
        sysCompiler --> exe["Executable"]
    end
    
    directExec --> vm["VM Interpreter"]
    exe --> vm
    vm --> result["Result"]
```

Sources: [quickjs.c:92-106](), [qjsc.c:282-318]()

## Parsing and Bytecode Generation

In QuickJS, the parsing and bytecode generation steps are tightly integrated for performance. The compiler directly generates bytecode without creating a full parse tree or abstract syntax tree (AST) as an intermediate representation, making the compilation process very fast.

```mermaid
flowchart LR
    src["JavaScript Source"] --> lexer["Lexical Analysis"]
    lexer --> parser["Parser"]
    parser --> bytecode["Bytecode Generation"]
    bytecode --> opt["Optimization Passes"]
    opt --> final["Final Bytecode"]
```

Sources: [quickjs.c:987-1015]()

### Lexical Analysis & Parsing

The lexical analyzer (lexer) processes the JavaScript source code into tokens, which are then processed by the parser. The parser analyzes the grammar structure while simultaneously generating bytecode instructions.

The compilation flags can be configured to control the parsing behavior:

| Flag | Description |
|------|-------------|
| `JS_EVAL_TYPE_GLOBAL` | Compile as a global script |
| `JS_EVAL_TYPE_MODULE` | Compile as an ES6 module |
| `JS_EVAL_FLAG_COMPILE_ONLY` | Only compile, don't execute |
| `JS_EVAL_FLAG_STRICT` | Force strict mode |

Sources: [qjsc.c:293-303]()

### Bytecode Generation

During parsing, the compiler directly emits bytecode instructions. The bytecode is stack-based, with operations popping operands from and pushing results onto a virtual stack.

The opcodes used in the bytecode are defined in the `OPCodeEnum` enumeration:

```mermaid
classDiagram
    class OPCodeEnum {
        OP_push_i32
        OP_push_const
        OP_push_undefined
        OP_call
        OP_return
        OP_add
        OP_sub
        OP_mul
        OP_div
        ...many more operations
    }
```

For each function, the maximum stack size is computed at compile time, eliminating the need for runtime stack overflow checks.

Sources: [quickjs.c:986-1015]()

## Bytecode Optimization

After the initial bytecode generation, several optimization passes are performed to improve code efficiency:

1. **Constant folding**: Computing constant expressions at compile time
2. **Dead code elimination**: Removing unreachable code
3. **Peephole optimizations**: Replacing sequences of instructions with more efficient equivalents
4. **Stack usage optimization**: Reducing the maximum stack size needed

These optimizations are controlled by compile-time configuration flags:

```c
#define OPTIMIZE         1
#define SHORT_OPCODES    1
```

Sources: [quickjs.c:49-51]()

## Debug Information

Alongside the bytecode, a separate compressed line number table is maintained for debugging purposes. This allows mapping bytecode instructions back to the original source code locations, which is essential for providing meaningful error messages and stack traces.

The debug information can be included or stripped based on the compilation mode:

```c
/* dump the bytecode of the compiled functions: combination of bits
   1: dump pass 3 final byte code
   2: dump pass 2 code
   4: dump pass 1 code
   8: dump stdlib functions
  16: dump bytecode in hex
  32: dump line number table
  64: dump compute_stack_size
 */
//#define DUMP_BYTECODE  (1)
```

The directive `"use strip"` can be used in JavaScript code to indicate that debug information should not be retained, which saves memory.

Sources: [quickjs.c:83-91]()

## Function Bytecode Structure

Compiled JavaScript functions are represented as `JSFunctionBytecode` objects, which contain:

```mermaid
classDiagram
    class JSFunctionBytecode {
        uint8_t* byte_code_buf
        int byte_code_len
        JSAtom func_name
        JSVarDef* vardefs
        JSClosureVar* closure_var
        uint16_t arg_count
        uint16_t var_count
        uint16_t stack_size
        JSContext* realm
        JSValue* cpool
        struct debug
    }
```

This structure contains the bytecode itself, variable definitions, closure information, and debug data.

Sources: [quickjs.c:584-624]()

## Execution Paths

Once bytecode has been generated, there are two main execution paths:

### 1. Direct Execution

The bytecode can be directly executed by the QuickJS VM interpreter. This is the default path when using the `qjs` command-line interpreter or embedding QuickJS in an application.

The VM interpreter iterates through the bytecode instructions, performing the operations defined by each opcode.

### 2. Compilation to Native Code

Alternatively, the bytecode can be compiled to C source code using the `qjsc` compiler. This process:

1. Serializes the bytecode to a binary format
2. Generates C code that includes this bytecode as data
3. Optionally adds initialization code and a `main()` function
4. Compiles the C code to a standalone executable

This approach allows creating standalone applications that don't require the QuickJS runtime to be loaded separately.

Example workflow using `qjsc`:

```
./qjsc -o hello examples/hello.js
./hello
```

This generates a `hello` executable with no external dependencies.

Sources: [qjsc.c:173-199](), [qjsc.c:397-465]()

## Bytecode Serialization

The bytecode is serialized using the `JS_WriteObject` function, which creates a binary representation of the compiled JavaScript. This serialized form includes:

- Bytecode instructions
- Constant pool values
- Function metadata
- Debug information (unless stripped)

When compiling to C code, this serialized bytecode is included as a byte array:

```c
const uint32_t qjsc_hello_size = 340;

const uint8_t qjsc_hello[340] = {
 0x02, 0x04, 0x0e, 0x00, 0x00, 0x00, 0x00, 0x00,
 0x48, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
 /* more bytes... */
};
```

Sources: [qjsc.c:158-196]()

## Memory Usage Considerations

The compilation pipeline is designed to be memory-efficient:

- Direct bytecode generation avoids the memory overhead of maintaining an AST
- Maximum stack size computation at compile time avoids runtime checks
- Optional stripping of debug information reduces memory usage
- Efficient bytecode encoding reduces the size of the compiled code

These optimizations allow QuickJS to maintain a small footprint while providing good performance.

Sources: [quickjs.c:200-203]()

---

# Page: Bytecode Execution

# Bytecode Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.c](quickjs.c)
- [readme.txt](readme.txt)

</details>



This page explains how JavaScript code is executed in QuickJS after it has been compiled to bytecode. It covers the interpreter mechanism, stack operations, and execution flow within the QuickJS virtual machine. For information about how JavaScript code is compiled into bytecode, see [Compilation Pipeline](#3.1).

## Overview

In QuickJS, executed JavaScript code passes through a compilation stage that transforms it into bytecode instructions, which are then processed by a virtual machine interpreter. This design choice provides a balance between execution speed and memory usage, making QuickJS suitable for embedded environments while maintaining good performance.

The bytecode execution system is built around a stack-based virtual machine that processes opcodes sequentially, manipulating values on a stack and in variables according to the semantics of JavaScript.

```mermaid
flowchart TB
    subgraph "QuickJS Bytecode Execution Overview"
        A["JavaScript Code"] --> B["Parser"]
        B --> C["AST"]
        C --> D["Bytecode Generator"]
        D --> E["Bytecode"]
        
        E --> F["VM Interpreter"]
        
        F --> G["Execution Stack"]
        F --> H["Variables"]
        F --> I["JSContext State"]
        
        G <--> F
        H <--> F
        I <--> F
        
        F --> J["Result"]
    end
```

Sources: [README.md:650-667]()

## Bytecode Structure

QuickJS uses a stack-based bytecode format, chosen for its simplicity and compact representation. The bytecode consists of instructions (opcodes) that operate primarily on an evaluation stack, where values are pushed, popped, and manipulated during execution.

Key characteristics of the bytecode structure:

- Instructions operate on a stack, pushing results and popping operands
- The maximum stack size is computed at compile time, eliminating runtime overflow checks
- A separate compressed line number table is maintained to facilitate exception reporting
- The bytecode is optimized for size and execution speed

```mermaid
flowchart LR
    subgraph "QuickJS Bytecode Structure"
        direction TB
        A["Bytecode Function"] --> B["Function Header"]
        A --> C["Bytecode Instructions"]
        A --> D["Line Number Table"]
        A --> E["Constant Pool"]
        
        C --> F["Opcode 1"]
        C --> G["Opcode 2"]
        C --> H["..."]
        C --> I["Opcode N"]
    end
```

Each function in JavaScript is compiled to a bytecode function that contains:
- A header with metadata (stack size, argument count, etc.)
- A sequence of bytecode instructions
- A compressed line number table for exception reporting
- A constant pool for literals and constants used by the function

Sources: [README.md:650-667](), [quickjs.c:584-624]()

## The Interpreter Engine

The core of the bytecode execution is the interpreter, which fetches, decodes, and executes instructions. QuickJS implements the interpreter as a loop that processes each bytecode instruction sequentially.

### Execution Loop

The interpreter follows this general pattern:
1. Fetch the next instruction
2. Decode the opcode and its operands
3. Execute the operation
4. Update the program counter
5. Repeat until function returns or exception occurs

QuickJS optimizes this process by using direct dispatch when possible, which avoids the overhead of a large switch statement by using computed gotos (a GCC extension).

```mermaid
flowchart TB
    subgraph "Interpreter Execution Loop"
        Start["Initialize Interpreter"] --> Loop["Fetch Next Opcode"]
        Loop --> Decode["Decode Opcode"]
        Decode --> Execute["Execute Instruction"]
        Execute --> Check["Check for Return/Exception"]
        Check -->|"Continue"| Loop
        Check -->|"Return/Exception"| End["End Execution"]
    end
```

Sources: [quickjs.c:49-55]()

## Stack-based Execution Model

The QuickJS VM is stack-based, meaning operations primarily manipulate a stack of values. This model simplifies the bytecode and makes it more compact.

### Stack Operations

Most bytecode instructions operate by:
- Popping values from the stack as operands
- Performing some operation
- Pushing results back onto the stack

For example, an addition operation would:
1. Pop two values from the stack
2. Add them together
3. Push the result back onto the stack

```mermaid
flowchart TB
    subgraph "Stack-based Execution Example (Addition)"
        A["Initial Stack State<br>[1, 2, ...]"] --> 
        B["Execute ADD Opcode"] -->
        C["Pop Operands<br>[...]"] -->
        D["Compute 1 + 2 = 3"] -->
        E["Push Result<br>[3, ...]"] -->
        F["Move to Next Instruction"]
    end
```

### Stack Size Computation

One notable optimization in QuickJS is that the maximum stack size is computed at compile time. This eliminates the need for runtime stack overflow checks, improving performance while maintaining safety.

Sources: [README.md:650-667]()

## Function Execution

When executing functions, the bytecode interpreter creates a new execution context with its own stack, local variables, and scope. Function calls in QuickJS follow these steps:

1. Evaluate function arguments and push them onto the stack
2. Create a new stack frame
3. Set up argument and local variable access
4. Execute the function's bytecode
5. Clean up and return the result

### Closure Variables

QuickJS optimizes access to closure variables (variables from outer scopes), making them almost as fast as local variables. This is especially important for JavaScript, where closures are commonly used.

```mermaid
flowchart TB
    subgraph "Function Call Execution"
        A["Push Arguments"] --> 
        B["Create Stack Frame"] -->
        C["Initialize Local Variables"] -->
        D["Execute Function Bytecode"] -->
        E["Handle Return Value"] -->
        F["Restore Caller Context"]
    end
```

Sources: [README.md:650-667](), [quickjs.c:323-336](), [quickjs.c:505-516]()

## Exception Handling

QuickJS maintains a separate compressed line number table to map bytecode positions to source code positions. This allows for precise error reporting when exceptions occur.

Exception handling follows these steps:
1. When an exception occurs, the interpreter enters exception mode
2. The stack is unwound until a catch handler is found
3. If a catch handler exists, execution continues there
4. If no handler is found, the exception propagates to the caller

Sources: [README.md:650-667]()

## Bytecode Optimization

QuickJS performs several optimization passes on the generated bytecode to improve execution speed and reduce code size.

### Compile-time Optimizations

- Function inlining for small functions
- Constant folding and propagation
- Dead code elimination
- Variable access optimization

### Special Case Optimizations

- Direct `eval` in strict mode is specially optimized
- Access to closure variables is optimized
- Fast paths for common operations

```mermaid
flowchart LR
    subgraph "Bytecode Optimization Flow"
        A["Initial Bytecode"] --> B["Constant Folding"]
        B --> C["Dead Code Elimination"]
        C --> D["Peephole Optimization"]
        D --> E["Variable Access Optimization"]
        E --> F["Final Optimized Bytecode"]
    end
```

Sources: [README.md:650-667]()

## Integration with Runtime Components

The bytecode execution system integrates with other components of QuickJS:

### Garbage Collection

The bytecode interpreter works with the reference counting garbage collector to manage object lifetimes:
- Creating new objects increments their reference counts
- Discarding references decrements reference counts
- The cycle removal algorithm is triggered when memory usage grows too large

### Module System

When executing modules, the bytecode interpreter handles module initialization, export, and import operations according to ES6 module semantics.

### JSContext and JSRuntime

The interpreter operates within a JSContext, which provides access to global objects, standard library functions, and other runtime services. The JSContext, in turn, belongs to a JSRuntime, which manages memory allocation and global resources.

```mermaid
flowchart TB
    subgraph "Bytecode Execution in QuickJS Architecture"
        VM["VM Interpreter"] -->|"Executes in"| CTX["JSContext"]
        CTX -->|"Belongs to"| RT["JSRuntime"]
        
        VM -->|"Uses"| GC["Garbage Collection"]
        VM -->|"Interacts with"| MOD["Module System"]
        VM -->|"Accesses"| OBJ["Object System"]
        VM -->|"Uses"| MEM["Memory Management"]
        
        GC -->|"Manages"| OBJ
        MOD -->|"Creates"| OBJ
        OBJ -->|"Allocated via"| MEM
        MEM -->|"Controlled by"| RT
    end
```

Sources: [quickjs.c:236-306](), [quickjs.c:412-458]()

## Performance Considerations

QuickJS's bytecode execution is optimized for a balance between speed and memory usage:

- The stack-based VM provides compact code
- Optimizations reduce unnecessary operations
- Computed stack sizes eliminate runtime checks
- Direct dispatch improves instruction dispatch speed
- Reference counting reduces memory usage and provides deterministic behavior

While QuickJS is not as fast as JIT-compiling engines like V8, its bytecode execution system is designed to minimize startup time and memory usage while maintaining good performance for many applications.

Sources: [README.md:650-667](), [quickjs.c:49-55](), [bench.md:1-44]()

---

# Page: Regular Expression Engine

# Regular Expression Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [libregexp.c](libregexp.c)
- [quickjs-opcode.h](quickjs-opcode.h)
- [quickjs.c](quickjs.c)
- [readme.txt](readme.txt)

</details>



## Purpose and Overview

The Regular Expression Engine in QuickJS is a specialized component for parsing, compiling, and executing regular expressions according to ECMAScript standards. This document describes its architecture, implementation details, and key optimizations. The engine focuses on being both compact and efficient, with a full size of approximately 15 KiB while supporting all ES2019 regular expression features including Unicode property escapes.

Sources: [README.md:726-737](), [libregexp.c:1-24]()

## Architecture

The QuickJS Regular Expression Engine uses a direct bytecode generation approach without creating an intermediate parse tree. It processes regular expressions in a single pass, parsing the pattern and emitting bytecode instructions simultaneously.

```mermaid
flowchart LR
    A["Regular Expression Pattern"] --> B["REParseState"]
    B --> C["Parser"]
    C --> D["Bytecode Generator"]
    D --> E["Bytecode"]
    E --> F["Execution Engine"]
    F --> G["Match Results"]
    
    subgraph "Parsing Process"
        C --> C1["Disjunction Parser"]
        C1 --> C2["Alternative Parser"]
        C2 --> C3["Term Parser"]
        C3 --> C4["Atom Parser"]
    end
    
    subgraph "Memory Structures"
        B -.-> M1["byte_code (DynBuf)"]
        B -.-> M2["Flags"]
        B -.-> M3["Capture Information"]
    end
```

The regular expression engine consists of several key components:

1. **Parser**: Processes the regular expression pattern and calls appropriate handlers for each syntax element
2. **Bytecode Generator**: Emits specialized bytecode instructions based on the parsed pattern
3. **Execution Engine**: Interprets the bytecode to match strings against the pattern

Sources: [libregexp.c:63-157](), [libregexp.c:338-381]()

## Core Data Structures

### REParseState

The parsing state is maintained in the `REParseState` structure which tracks the compilation process:

```mermaid
classDiagram
    class REParseState {
        DynBuf byte_code
        const uint8_t* buf_ptr
        const uint8_t* buf_end
        const uint8_t* buf_start
        int re_flags
        BOOL is_utf16
        BOOL ignore_case
        BOOL dotall
        int capture_count
        int total_capture_count
        int has_named_captures
        void* opaque
        DynBuf group_names
        union u {
            error_msg[TMP_BUF_SIZE]
            tmp_buf[TMP_BUF_SIZE]
        }
    }
```

This structure maintains:
- The dynamic buffer for bytecode output
- Pointers to the current position in the regex pattern buffer
- Various flags that affect parsing and execution behavior
- Capture group tracking information
- Error handling buffers

Sources: [libregexp.c:63-81]()

### Bytecode Operations

The engine defines a set of operations (opcodes) for the bytecode interpreter:

| Opcode Category | Examples | Purpose |
|-----------------|----------|---------|
| Character Matching | REOP_char, REOP_char32, REOP_range | Match specific characters or ranges |
| Position Assertions | REOP_line_start, REOP_line_end, REOP_word_boundary | Check position constraints |
| Flow Control | REOP_goto, REOP_split_goto_first, REOP_loop | Control execution flow and handle branching |
| Capture Groups | REOP_save_start, REOP_save_end, REOP_back_reference | Manage capture groups and backreferences |
| Specialized | REOP_lookahead, REOP_negative_lookahead | Implement lookahead assertions |

Sources: [libregexp.c:47-52](), [libregexp.c:90-98]()

## Parsing and Compilation Pipeline

The regular expression compilation follows a well-defined pipeline that directly emits bytecode during parsing:

```mermaid
flowchart TD
    A["Regular Expression String"] --> B["re_parse_disjunction"]
    B --> C["re_parse_alternative"]
    C --> D["re_parse_term"]
    D --> E["get_class_atom/parse_char_class"]
    
    D --> F["Handle Quantifiers"]
    F --> G["Emit Bytecode"]
    
    E --> G
    
    G --> H["Optimizations"]
    H --> I["Final Bytecode"]
    
    subgraph "Key Optimizations"
        H1["Simple Quantifier Detection"]
        H2["Zero Advance Check"]
        H3["Explicit Backtracking"]
    end
    
    H -.-> H1
    H -.-> H2
    H -.-> H3
```

The parsing functions are organized hierarchically to match the structure of regular expression syntax:

1. **re_parse_disjunction**: Handles alternatives separated by '|'
2. **re_parse_alternative**: Processes sequences of terms
3. **re_parse_term**: Parses individual terms (atoms with optional quantifiers)
4. **Character class and atom parsing**: Handles character classes, escapes, etc.

Sources: [libregexp.c:1133-1623](), [libregexp.c:1625-1657](), [libregexp.c:1659-1896]()

## Bytecode Generation

The engine emits bytecode instructions during parsing using the following key functions:

| Function | Purpose |
|----------|---------|
| re_emit_op | Emit a simple opcode with no arguments |
| re_emit_op_u8 | Emit an opcode with an 8-bit argument |
| re_emit_op_u16 | Emit an opcode with a 16-bit argument |
| re_emit_op_u32 | Emit an opcode with a 32-bit argument |
| re_emit_goto | Emit a control flow instruction with a target address |
| re_emit_range | Emit character range instructions |

These functions add instructions to the `byte_code` buffer in the `REParseState` structure.

Sources: [libregexp.c:338-366](), [libregexp.c:765-801]()

## Regular Expression Features

### Character Classes and Ranges

The engine supports standard character classes like `\d`, `\s`, and `\w` as well as custom character ranges:

```mermaid
flowchart TD
    A["Character Class/Range"] --> B{"Standard Class?"}
    B -->|Yes| C["Use Predefined Range"]
    B -->|No| D["Parse Custom Range"]
    
    C --> E["cr_init_char_range"]
    D --> F["get_class_atom"]
    
    E --> G["Emit Range Bytecode"]
    F --> G
    
    G --> H["REOP_range/REOP_range32"]
```

Predefined character classes include:
- `\d`, `\D`: Digits and non-digits
- `\s`, `\S`: Whitespace and non-whitespace
- `\w`, `\W`: Word characters and non-word characters

Sources: [libregexp.c:120-192](), [libregexp.c:765-801]()

### Unicode Support

The engine includes comprehensive Unicode support:

1. **Unicode Property Escapes**: `\p{...}` and `\P{...}` for matching Unicode character properties
2. **UTF-16 Encoding**: Proper handling of surrogate pairs
3. **Unicode Character Classes**: Support for standard Unicode categories

This functionality is implemented through the `parse_unicode_property` and `lre_parse_escape` functions.

Sources: [libregexp.c:436-545](), [libregexp.c:547-650]()

### Capture Groups and Backreferences

The engine supports both numbered and named capture groups:

```mermaid
flowchart TD
    A["Capture Group"] --> B{"Named Group?"}
    B -->|Yes| C["Parse Group Name"]
    B -->|No| D["Use Numeric Index"]
    
    C --> E["Store in group_names"]
    C --> F["Emit Capture Opcodes"]
    D --> F
    
    F --> G["REOP_save_start/REOP_save_end"]
    
    H["Backreference"] --> I{"Named Reference?"}
    I -->|Yes| J["Look up in group_names"]
    I -->|No| K["Use Numeric Index"]
    
    J --> L["Emit Backreference"]
    K --> L
    
    L --> M["REOP_back_reference"]
```

Named capture groups are stored in the `group_names` buffer and can be referenced by name later in the pattern.

Sources: [libregexp.c:987-1039](), [libregexp.c:1041-1093](), [libregexp.c:1254-1269]()

## Key Optimizations

### Simple Quantifier Detection

The engine detects and optimizes simple patterns with quantifiers:

```c
/* return -1 if a simple quantifier cannot be used. Otherwise return
   the number of characters in the atom. */
static int re_is_simple_quantifier(const uint8_t *bc_buf, int bc_buf_len)
```

This allows for specialized handling of common quantifier patterns, making matching more efficient.

Sources: [libregexp.c:947-984]()

### Zero Advance Check

The engine avoids potential infinite loops by checking if a pattern consumes input:

```c
/* Return:
   - true if the opcodes may not advance the char pointer
   - false if the opcodes always advance the char pointer
*/
static BOOL re_need_check_advance(const uint8_t *bc_buf, int bc_buf_len)
```

This is crucial for patterns that might match empty strings inside quantifiers.

Sources: [libregexp.c:893-943]()

### Explicit Backtracking

Unlike traditional regex engines that use a recursion-prone backtracking stack, QuickJS uses explicit backtracking with control flow instructions in the bytecode. This approach:

1. Eliminates the possibility of stack overflows from deep recursion
2. Makes the behavior more predictable
3. Simplifies the implementation

The explicit backtracking is implemented through opcodes like `REOP_split_goto_first`, `REOP_split_next_first`, and `REOP_loop`.

Sources: [libregexp.c:1526-1610]()

## Implementation Notes

### Error Handling

The engine provides detailed error messages for syntax errors and other issues:

```c
static int __attribute__((format(printf, 2, 3))) re_parse_error(REParseState *s, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(s->u.error_msg, sizeof(s->u.error_msg), fmt, ap);
    va_end(ap);
    return -1;
}
```

Common errors include invalid escape sequences, malformed character classes, and unsupported syntax.

Sources: [libregexp.c:374-381]()

### Memory Management

The engine uses dynamic buffers for bytecode and other variable-sized data:

```c
typedef struct {
    DynBuf byte_code;
    /* ... other fields ... */
    DynBuf group_names;
} REParseState;
```

All memory allocations are handled through the opaque allocator interface provided during initialization.

Sources: [libregexp.c:63-81]()

## Integration with QuickJS

The regular expression engine is integrated with QuickJS through the compiler interface:

```mermaid
flowchart LR
    A["JavaScript Code"] --> B["QuickJS Parser"]
    B --> C["RegExp Detection"]
    C --> D["libregexp Compilation"]
    D --> E["Compiled Bytecode"]
    E --> F["Runtime Execution"]
    
    B --> G["Other JS Constructs"]
    G --> E
```

When a regular expression is encountered in JavaScript code (either literal or constructed via the RegExp constructor), QuickJS invokes the regular expression compiler to create the bytecode representation, which is then stored in the JSRegExp structure.

Sources: [quickjs.c:648-651](), [README.md:726-737]()

## Performance Considerations

The regular expression engine was designed with performance in mind, particularly:

1. **Low Overhead**: Direct bytecode generation without intermediate representations
2. **Efficient Matching**: Optimized handling of common patterns
3. **Memory Efficiency**: Compact representation of character ranges and bytecode
4. **Predictable Behavior**: Explicit backtracking with bounds on execution time

These design choices make the engine suitable for embedded environments and performance-critical applications.

Sources: [README.md:726-737]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [examples/test_fib.js](examples/test_fib.js)
- [examples/test_point.js](examples/test_point.js)
- [quickjs.c](quickjs.c)
- [readme.txt](readme.txt)

</details>



The QuickJS Module System provides comprehensive support for ECMAScript 6 (ES6) modules, allowing JavaScript code to be organized into reusable, encapsulated units with explicit imports and exports. This document explains how modules are defined, loaded, and executed in QuickJS, including the support for native C modules and the internal module lifecycle.

## Module Types

QuickJS supports three primary types of modules:

1. **ES6 Modules** - Standard JavaScript modules using the ES6 import/export syntax
2. **Built-in System Modules** - QuickJS provides built-in modules like `std` and `os`
3. **Native C Modules** - Dynamically loaded shared object (.so) files that implement modules in C

```mermaid
graph TD
    subgraph "QuickJS Module System"
        ModuleLoader["Module Loader"]
        ModuleCache["Module Cache"]
        ModuleResolver["Module Resolver"]
        ModuleEvaluator["Module Evaluator"]
    end
    
    subgraph "Module Types"
        ESModule["ES6 Modules (.js/.mjs)"]
        SystemModule["System Modules (std, os)"]
        NativeModule["Native C Modules (.so)"]
    end
    
    ModuleLoader --> ModuleResolver
    ModuleResolver --> ESModule
    ModuleResolver --> SystemModule
    ModuleResolver --> NativeModule
    ModuleLoader --> ModuleCache
    ModuleLoader --> ModuleEvaluator
```

Sources: [README.md:302-309]()

## Module Name Resolution

QuickJS uses a straightforward resolution mechanism to locate modules based on their specifiers:

1. Module names starting with `.` or `..` are treated as relative paths to the current module
2. Module names without a leading `.` or `..` are considered system modules (e.g., `std` or `os`)
3. Module names ending with `.so` are treated as native C modules to be dynamically loaded

This resolution strategy is particularly visible in the command-line tools where the `-m` flag can be used to explicitly load files as ES6 modules.

```mermaid
flowchart TD
    Start["Module Import Request"] --> HasPrefix{"Starts with . or ..?"}
    HasPrefix -->|"Yes"| RelativePath["Resolve relative to current module"]
    HasPrefix -->|"No"| HasSuffix{"Ends with .so?"}
    HasSuffix -->|"Yes"| NativeModule["Load as Native C Module"]
    HasSuffix -->|"No"| SystemModule["Load as System Module"]
    
    RelativePath --> ResolveFilePath["Resolve file path"]
    ResolveFilePath --> LoadModule["Load module content"]
    NativeModule --> LoadSharedObject["Load shared object"]
    SystemModule --> LoadBuiltinModule["Load built-in module"]
    
    LoadModule --> Parse["Parse as ES6 module"]
    LoadSharedObject --> InitNative["Initialize native module"]
    LoadBuiltinModule --> UseBuiltin["Use built-in implementation"]
    
    Parse --> Evaluate["Evaluate module"]
    InitNative --> Evaluate
    UseBuiltin --> Evaluate
```

Sources: [README.md:302-309]()

## Module Lifecycle

Modules in QuickJS progress through a well-defined lifecycle, represented by the `JSModuleStatus` enum:

| Status | Description |
|--------|-------------|
| UNLINKED | Initial state when a module is first created |
| LINKING | Module is in the process of being linked (dependencies resolved) |
| LINKED | Module is successfully linked but not yet evaluated |
| EVALUATING | Module code is currently being executed |
| EVALUATING_ASYNC | Module with top-level await is being evaluated asynchronously |
| EVALUATED | Module has been fully evaluated and is ready for use |

The lifecycle ensures proper dependency resolution and prevents cyclic dependencies from causing infinite loops.

Sources: [quickjs.c:770-777]()

## Internal Module Representation

Internally, each module is represented by a `JSModuleDef` structure that tracks:

- Module name and namespace
- Import and export entries
- Required modules (dependencies)
- Evaluation status and exceptions
- Function object (for JavaScript modules) or initialization function (for C modules)

This comprehensive structure allows QuickJS to efficiently manage module loading, linking, and evaluation while maintaining proper encapsulation.

```mermaid
classDiagram
    class JSModuleDef {
        JSAtom module_name
        JSValue module_ns
        JSExportEntry* export_entries
        JSImportEntry* import_entries
        JSReqModuleEntry* req_module_entries
        JSModuleStatus status
        JSValue func_obj
        JSModuleInitFunc* init_func
    }
    
    class JSExportEntry {
        JSExportTypeEnum export_type
        JSAtom export_name
        JSAtom local_name
    }
    
    class JSImportEntry {
        int var_idx
        JSAtom import_name
        int req_module_idx
    }
    
    class JSReqModuleEntry {
        JSAtom module_name
        JSModuleDef* module
    }
    
    JSModuleDef --> JSExportEntry: "contains"
    JSModuleDef --> JSImportEntry: "contains"
    JSModuleDef --> JSReqModuleEntry: "contains"
```

Sources: [quickjs.c:779-825]()

## Using ES6 Modules in QuickJS

ES6 modules use the standard `import` and `export` syntax. Files with the `.mjs` extension are automatically treated as modules, while `.js` files can be loaded as modules using the `-m` flag.

For example, a simple module that exports a function might look like:

```javascript
// mymodule.js
export function greet(name) {
  return `Hello, ${name}!`;
}
```

And could be imported and used as:

```javascript
// main.js
import { greet } from './mymodule.js';
console.log(greet('World'));
```

Running this with QuickJS would be:

```
./qjs -m main.js
```

Sources: [README.md:176](), [README.md:302-309]()

## Native C Module Integration

QuickJS allows JavaScript to import modules implemented in C via shared libraries (.so files). This provides powerful extensibility and performance benefits for computationally intensive tasks.

The examples directory includes demonstrations like `test_fib.js` that imports a C-implemented Fibonacci function:

```javascript
import { fib } from "./fib.so";
console.log("fib(10)=", fib(10));
```

The C module implementation defines initialization functions and exposes JavaScript-callable functions through the QuickJS C API.

Sources: [examples/test_fib.js:1-6](), [examples/test_point.js:1-40]()

## Module Loading in the Runtime

The QuickJS runtime provides functions for normalizing module names and loading modules through callback mechanisms:

```mermaid
flowchart TD
    ImportStmt["import statement"] --> ModuleNormalizer["module_normalize_func"]
    ModuleNormalizer --> ModuleLoader["module_loader_func"]
    ModuleLoader --> ModuleCache{"In cache?"}
    ModuleCache -->|"Yes"| ReturnCached["Return cached module"]
    ModuleCache -->|"No"| CreateModule["Create new module"]
    CreateModule --> ParseModule["Parse module source"]
    ParseModule --> ResolveImports["Resolve imports"]
    ResolveImports --> LinkModule["Link module"]
    LinkModule --> EvalModule["Evaluate module"]
    EvalModule --> CacheModule["Cache module"]
    CacheModule --> ReturnModule["Return module"]
```

The runtime maintains a list of loaded modules through the `loaded_modules` member in the `JSContext` structure, which ensures modules are only loaded once.

Sources: [quickjs.c:448](), [quickjs.c:283-285]()

## Asynchronous Module Evaluation

QuickJS supports modules with top-level await, which requires asynchronous evaluation. These modules have the `has_tla` flag set and are processed differently during module evaluation, allowing for promises to be properly resolved before the module is considered fully evaluated.

Sources: [quickjs.c:803](), [quickjs.c:775]()

## C API for Module Implementation

The QuickJS C API provides functions for creating and managing modules:

| Function | Purpose |
|----------|---------|
| `JS_NewModuleDef` | Create a new module definition |
| `JS_AddModuleExport` | Add an export to a module |
| `JS_AddModuleExportList` | Add multiple exports |
| `JS_SetModuleExport` | Set the value of a module export |
| `JS_SetModuleExports` | Set values for multiple exports |

The API also provides hooks for module normalization and loading:

```c
// Set the module normalizer function
JS_SetModuleNormalizeFunc(runtime, normalizer_function, opaque);

// Set the module loader function
JS_SetModuleLoaderFunc(runtime, loader_function, opaque);
```

These functions allow customizing how modules are resolved and loaded, enabling integration with different file systems or module bundlers.

Sources: [quickjs.c:283-285]()

## Conclusion

The QuickJS Module System provides comprehensive support for ES6 modules, native C modules, and built-in system modules. It implements the full module lifecycle according to the ECMAScript specification, including asynchronous evaluation for modules with top-level await. The clean design and flexible API make it suitable for both simple scripts and complex applications requiring modular code organization.

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



This page documents the command-line tools provided by QuickJS for interpreting, compiling, and running JavaScript code. These tools represent the user-facing interfaces to the QuickJS JavaScript engine and allow developers to execute JavaScript code and compile it to standalone executables.

For information about the runtime library and core engine internals, see [Core Architecture](#2).

## Overview of Available Tools

QuickJS provides three main command-line tools:

1. `qjs` - A JavaScript interpreter with REPL (Read-Eval-Print Loop) capabilities
2. `qjsc` - A JavaScript-to-C/executable compiler 
3. `qjscalc` - A calculator application with mathematical extensions

Additionally, variants with the "bn" suffix (`qjsbn`, `qjscbn`) include the bignum mathematical extensions for arbitrary precision arithmetic.

Sources: [README.md:100-128]()

## Command-line Tools Architecture

```mermaid
flowchart TD
    classDef toolNode stroke-width:2px,stroke:#333

    subgraph "QuickJS Command-line Tools"
        qjs["qjs Interpreter"]
        qjsc["qjsc Compiler"]
        qjscalc["qjscalc Calculator"]
        qjsbn["qjsbn\n(with bignum extensions)"]
        qjscbn["qjscbn\n(with bignum extensions)"]
    end
    
    JSRuntime --> qjs
    JSRuntime --> qjsbn
    JSRuntime --> qjscalc
    
    JSCompiler["JS Compiler/Bytecode Generator"] --> qjsc
    JSCompiler --> qjscbn
    
    qjs --> REPL["Interactive Shell"]
    qjs --> ScriptExec["Script Execution"]
    qjs --> ModuleExec["Module Execution"]
    
    qjsc --> COutput["C Source Output"]
    qjsc --> ExeOutput["Executable Output"]
    
    StdLib["Standard Library\n(std & os modules)"] --> qjs
    StdLib --> qjsbn
    MathExt["Mathematical Extensions\n(BigInt, BigFloat, BigDecimal)"] --> qjsbn
    MathExt --> qjscalc
    MathExt --> qjscbn
```

Sources: [README.md:100-144]()

## The `qjs` Interpreter

The `qjs` interpreter is the main tool for executing JavaScript code in QuickJS. It can run JavaScript files, evaluate expressions, and provide an interactive REPL environment.

### Command-line Options

```
usage: qjs [options] [file [args]]
```

Basic options:
| Option | Description |
|--------|-------------|
| `-h`, `--help` | Display help message with available options |
| `-e EXPR`, `--eval EXPR` | Evaluate JavaScript expression |
| `-i`, `--interactive` | Enter interactive mode (not default when files are provided) |
| `-m`, `--module` | Load as ES6 module (default=autodetect) |
| `--script` | Load as ES6 script (default=autodetect) |
| `--bignum` | Enable bignum extensions (BigDecimal, BigFloat, etc.) |
| `-I file`, `--include file` | Include an additional file |

Advanced options:
| Option | Description |
|--------|-------------|
| `--std` | Make `std` and `os` modules available to non-module scripts |
| `-d`, `--dump` | Dump memory usage statistics |
| `-q`, `--quit` | Just instantiate the interpreter and quit |

Sources: [README.md:146-168]()

### Usage Examples

```bash
# Run a JavaScript file
./qjs examples/hello.js

# Evaluate an expression
./qjs -e "console.log('Hello world')"

# Start interactive REPL
./qjs -i

# Run file as module
./qjs -m my-module.js

# Include bignum extensions
./qjs --bignum math-example.js
```

The `qjs` interpreter creates a JavaScript execution environment, evaluates the provided code, and cleans up when execution is complete. When running in interactive mode, it provides a REPL interface with completion and syntax highlighting.

Sources: [README.md:114-128]()

## The `qjsc` Compiler

The `qjsc` compiler transforms JavaScript code into either C source code or standalone executables. This allows JavaScript programs to be distributed without requiring the QuickJS runtime to be installed on the target system.

### Command-line Options

```
usage: qjsc [options] [files]
```

| Option | Description |
|--------|-------------|
| `-c` | Output bytecode in a C file (no executable) |
| `-e` | Output `main()` and bytecode in a C file |
| `-o output` | Set output filename (default is out.c or a.out) |
| `-N cname` | Set C name of the generated data |
| `-m` | Compile as JavaScript module (default=autodetect) |
| `-D module_name` | Compile a dynamically loaded module and its dependencies |
| `-M module_name[,cname]` | Add initialization code for an external C module |
| `-x` | Byte swapped output (for cross-compilation) |
| `-flto` | Use link time optimization (slower compilation but faster executable) |
| `-fno-[feature]` | Disable language features to produce smaller executables |
| `-fbignum` | Enable bignum extensions |

Sources: [README.md:191-227]()

### Compilation Pipeline

```mermaid
flowchart LR
    JS["JavaScript Source"] --> Parser
    Parser --> AST["Abstract Syntax Tree"]
    AST --> BytecodeGen["Bytecode Generator"]
    BytecodeGen --> Bytecode
    
    subgraph "Execution Options"
        Bytecode --> DirectExec["Direct Execution\nby qjs"]
        Bytecode --> qjsc
        qjsc --> CSource["C Source Code"]
        CSource --> Compiler["System C Compiler\n(gcc/clang)"]
        Compiler --> Executable["Standalone Executable"]
    end
    
    DirectExec --> Result
    Executable --> Result
```

Sources: [README.md:221-227](), [README.md:654-679]()

### Usage Examples

```bash
# Compile JavaScript to executable
./qjsc -o hello examples/hello.js
./hello

# Compile JavaScript to C source
./qjsc -c -o hello.c examples/hello.js

# Compile with bignum extensions
./qjscbn -o calculator examples/calculator.js

# Optimize executable size by disabling unused features
./qjsc -o small_hello -fno-eval -fno-regexp examples/hello.js
```

When compiling to a standalone executable, the QuickJS runtime is included in the output, allowing the program to run without external dependencies. The `-fno-X` options allow disabling specific language features to reduce the executable size.

Sources: [README.md:124-127](), [README.md:670-679]()

## Feature Disabling Options

The `-fno-` options allow disabling specific JavaScript features to reduce the size of the output executable. This is useful for applications that don't need the full JavaScript language.

| Option | Description | Impact |
|--------|-------------|--------|
| `-fno-eval` | Disable `eval()` and `new Function()` | Removes the parser and code generator |
| `-fno-string-normalize` | Disable `String.prototype.normalize()` | Removes Unicode normalization tables |
| `-fno-regexp` | Disable RegExp support | Removes the RegExp engine |
| `-fno-json` | Disable `JSON` object | Removes JSON parsing/stringifying |
| `-fno-proxy` | Disable `Proxy` object | Removes Proxy support |
| `-fno-map` | Disable `Map` and `Set` objects | Removes related code |
| `-fno-typedarray` | Disable `TypedArray` objects | Removes binary data support |
| `-fno-promise` | Disable `Promise` object | Removes Promise and async/await |
| `-fno-bigint` | Disable `BigInt` object | Removes BigInt support |

These options leverage link time optimization to remove unused code from the executable. The `-flto` option is automatically set when using these options.

Sources: [README.md:317-327]()

## The `qjscalc` Application

The `qjscalc` application is a JavaScript calculator built on top of the QuickJS engine, showcasing the mathematical extensions available in QuickJS.

### Features

- Support for arbitrarily large integers and floating point numbers
- Fraction support with exact representation
- Complex number operations
- Polynomial and matrix calculations
- Interactive REPL with specialized calculator functions

`qjscalc` is essentially a customized version of the `qjs` interpreter with additional mathematical libraries loaded. The source code is in `qjscalc.js`.

Sources: [README.md:233-238]()

## Testing Tools

QuickJS includes several tools for testing the implementation against the ECMAScript specification.

### Built-in Tests

The QuickJS archive contains a set of built-in tests that can be run with:

```bash
make test
```

These tests verify basic functionality of the QuickJS engine and its tools.

Sources: [README.md:240-244]()

### Test262 Runner

QuickJS includes a runner for the Test262 ECMAScript Test Suite, which tests compliance with the ECMAScript specification:

```bash
# Install test262
git clone https://github.com/tc39/test262.git test262
cd test262
patch -p1 < ../tests/test262.patch
cd ..

# Run the tests
make test2
```

The Test262 runner supports various options for running and filtering tests:

```bash
# Run a single test
./run-test262 -c test262.conf -f filename.js

# Start testing at test number N
./run-test262 -c test262.conf N

# Update error list
./run-test262 -u
```

Configuration files (`test262.conf` and `test262bn.conf`) contain options for running different test sets.

Sources: [README.md:246-389]()

## Command-line Tools Integration

```mermaid
flowchart TD
    subgraph "QuickJS Engine"
        JSRuntime["JSRuntime"]
        JSContext["JSContext"]
        Bytecode["Bytecode System"]
        Compiler["JavaScript Compiler"]
    end
    
    subgraph "Command Tools"
        qjs["qjs\nInterpreter"]
        qjsc["qjsc\nCompiler"]
        qjscalc["qjscalc\nCalculator"]
    end
    
    subgraph "External"
        SystemC["System C Compiler\n(gcc/clang)"]
        UserInput["User JavaScript Files/Expressions"]
        Output["Program Output\n(console/files)"]
    end
    
    UserInput --> qjs
    UserInput --> qjsc
    UserInput --> qjscalc
    
    qjs --> JSRuntime
    qjscalc --> JSRuntime
    
    JSRuntime --> JSContext
    JSContext --> Bytecode
    Compiler --> Bytecode
    
    qjsc --> Compiler
    qjsc --> CSource["C Source Files"]
    CSource --> SystemC
    SystemC --> Executable["Standalone Executable"]
    
    JSRuntime --> Output
    Executable --> Output
```

The command-line tools serve as interfaces to the core QuickJS engine. They handle input/output, command-line arguments, and file operations, while delegating the actual JavaScript execution to the runtime.

Sources: [README.md:595-607](), [README.md:670-679]()

---

# Page: qjs Interpreter

# qjs Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [qjs.c](qjs.c)
- [readme.txt](readme.txt)

</details>



The `qjs` interpreter is the command-line interface for the QuickJS JavaScript engine, providing a Read-Eval-Print Loop (REPL) environment for executing JavaScript code. This document describes the usage, features, and implementation of the `qjs` interpreter. For information about the `qjsc` compiler, see [qjsc Compiler](#4.2).

## Overview

The `qjs` interpreter serves as the primary interface for running JavaScript code with the QuickJS engine. It supports various execution modes including:

- Running JavaScript files
- Evaluating expressions directly from the command line
- Interactive REPL mode with completion and syntax highlighting
- Module loading and execution

The interpreter integrates with the QuickJS runtime and provides access to the standard library modules (`std` and `os`).

## Command-line Options

The `qjs` interpreter supports numerous command-line options to control its behavior:

| Option | Description |
|--------|-------------|
| `-h`, `--help` | Display help information |
| `-e EXPR`, `--eval EXPR` | Evaluate JavaScript expression |
| `-i`, `--interactive` | Enter interactive mode |
| `-m`, `--module` | Load as ES6 module (default=autodetect) |
| `--script` | Load as ES6 script (default=autodetect) |
| `-I file`, `--include file` | Include an additional file |
| `--std` | Make `std` and `os` modules available to the loaded script |
| `--bignum` | Enable bignum extensions (BigFloat, BigDecimal) |
| `--qjscalc` | Load the QJSCalc runtime |
| `-T`, `--trace` | Trace memory allocation |
| `-d`, `--dump` | Dump memory usage statistics |
| `--memory-limit n` | Limit memory usage to n bytes |
| `--stack-size n` | Limit stack size to n bytes |
| `--unhandled-rejection` | Dump unhandled promise rejections |
| `-q`, `--quit` | Just instantiate the interpreter and quit |

Sources: [README.md:149-151](), [qjs.c:272-294]()

## Execution Flow

The flowchart below illustrates the execution flow of the `qjs` interpreter:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Parse Options"]
    B --> C["Initialize Runtime"]
    C --> D["Create Context"]
    D --> E{"Execution Mode"}
    E -->|"File"| F["Load and Execute JavaScript File"]
    E -->|"Expression"| G["Evaluate Expression"]
    E -->|"Interactive"| H["Enter REPL Mode"]
    F --> I["Process Result"]
    G --> I
    H --> I
    I --> J["Clean Up Resources"]
```

Sources: [qjs.c:296-560]()

## REPL Mode

The interactive REPL mode provides a user-friendly environment for executing JavaScript code. It offers several features:

- Command history navigation
- Syntax highlighting
- Tab completion for JavaScript identifiers
- Multi-line editing capabilities

The REPL is implemented in JavaScript and loaded from a pre-compiled binary included in the interpreter.

```mermaid
flowchart LR
    A["User Input"] --> B["JavaScript Parser"]
    B --> C{"Complete?"}
    C -->|"Yes"| D["Evaluate Expression"]
    C -->|"No"| E["Continue Input"]
    D --> F["Display Result"]
    F --> A
    E --> A
```

Sources: [qjs.c:517-518](), [README.md:116-116]()

## Implementation Architecture

The `qjs` interpreter is implemented in C and integrates closely with the QuickJS runtime. The diagram below shows the main components and their interactions:

```mermaid
flowchart TD
    A["qjs Interpreter"] --> B["Command Processor"]
    A --> C["QuickJS Runtime"]
    C --> D["Context Manager"]
    C --> E["Module Loader"]
    C --> F["Memory Manager"]
    B --> G["File Executor"]
    B --> H["Expression Evaluator"]
    B --> I["REPL Environment"]
    G --> J["JS_Eval()"]
    H --> J
    I --> J
    D --> K["Standard Library"]
    K --> L["std Module"]
    K --> M["os Module"]
```

Sources: [qjs.c:25-560]()

## Runtime Initialization

The `qjs` interpreter initializes the QuickJS runtime with the following sequence:

1. Create a new runtime with `JS_NewRuntime()` or `JS_NewRuntime2()`
2. Set memory and stack limits if specified
3. Initialize standard handlers with `js_std_init_handlers()`
4. Create a new context with `JS_NewCustomContext()`
5. Set the module loader with `JS_SetModuleLoaderFunc()`
6. Add standard library helpers with `js_std_add_helpers()`

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Runtime as "JSRuntime"
    participant Context as "JSContext"
    participant ModLoader as "Module Loader"
    participant StdLib as "Standard Library"
    
    Main->>Runtime: JS_NewRuntime()
    Main->>Runtime: JS_SetMemoryLimit()
    Main->>Runtime: JS_SetMaxStackSize()
    Main->>Runtime: js_std_init_handlers()
    Main->>Context: JS_NewCustomContext()
    Main->>ModLoader: JS_SetModuleLoaderFunc()
    Main->>StdLib: js_std_add_helpers()
```

Sources: [qjs.c:451-495]()

## Memory Management

The `qjs` interpreter provides options for memory management and tracking:

- Memory limits can be set with `--memory-limit`
- Stack size can be configured with `--stack-size`
- Memory allocation tracing with `--trace`
- Memory usage statistics with `--dump`

When memory tracing is enabled, the interpreter uses custom memory allocation functions that track and report allocations.

Sources: [qjs.c:132-266](), [qjs.c:522-526]()

## Module System Integration

The `qjs` interpreter integrates with the QuickJS module system to support ES6 modules. It detects modules automatically based on the file extension (`.mjs`) or by analyzing the source code for `import` statements.

The module loader is registered with `JS_SetModuleLoaderFunc()` and uses `js_module_loader()` to load modules from various sources:

- File system modules
- Built-in modules like `std` and `os`
- Native modules (`.so` files)

Sources: [qjs.c:58-78](), [qjs.c:474-474](), [README.md:304-309]()

## Standard Library Integration

The `qjs` interpreter provides access to the QuickJS standard library:

- The `std` module provides wrappers for libc (stdio.h, stdlib.h) and other utilities
- The `os` module provides operating system-specific functionality
- Global helpers like `print()` and `console.log()`

The standard library is made available to scripts through initialization calls in the interpreter:

```c
js_init_module_std(ctx, "std");
js_init_module_os(ctx, "os");
```

For non-module scripts, the `--std` option makes the standard library available through global imports.

Sources: [qjs.c:121-123](), [qjs.c:489-495](), [README.md:312-313]()

## Error Handling

The `qjs` interpreter handles JavaScript exceptions and reports them to the user:

- Exceptions from evaluating files or expressions are caught and formatted
- Runtime errors include line numbers and source context
- When `--unhandled-rejection` is specified, unhandled promise rejections are tracked and reported

Sources: [qjs.c:70-77](), [qjs.c:476-478]()

## Extended Features

The `qjs` interpreter supports additional features through command-line options:

- BigNum extensions with `--bignum` (BigInt, BigFloat, BigDecimal)
- QJSCalc application loading with `--qjscalc`
- Customization of execution environment

These extensions are conditionally compiled with `CONFIG_BIGNUM` and are optional enhancements to the core interpreter.

Sources: [qjs.c:113-119](), [qjs.c:483-485]()

## Relationship to Other Components

The `qjs` interpreter is one of several command-line tools in the QuickJS ecosystem:

```mermaid
flowchart TD
    A["QuickJS Engine"] --> B["Core Runtime"]
    A --> C["Command-line Tools"]
    A --> D["Standard Library"]
    
    C --> E["qjs Interpreter"]
    C --> F["qjsc Compiler"]
    C --> G["qjscalc Calculator"]
    
    E --> B
    F --> B
    G --> B
    
    E --> D
    F --> D
    G --> D
```

The relationship between these tools allows for a complete JavaScript development workflow:
- `qjs` for interactive development and script execution
- `qjsc` for compiling JavaScript to standalone executables
- `qjscalc` for mathematical operations with extended number types

Sources: [README.md:10-24]()

---

# Page: qjsc Compiler

# qjsc Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [qjsc.c](qjsc.c)
- [readme.txt](readme.txt)

</details>



## Introduction

The qjsc compiler is a command-line tool that transforms JavaScript code into standalone executables or C source code. This page covers its purpose, usage, internal architecture, and configuration options. For information about the JavaScript interpreter, see [qjs Interpreter](#4.1).

Sources: [README.md:192-198](), [README.md:122-128]()

## Basic Usage

The qjsc compiler takes JavaScript files as input and produces either C source code or standalone executables with no external dependencies:

```
./qjsc -o hello examples/hello.js
./hello
```

This creates a standalone executable `hello` that can be run without the QuickJS runtime.

Sources: [README.md:192-201]()

## Command Line Options

The qjsc compiler supports various options to control the compilation process:

| Option | Description |
|--------|-------------|
| `-c` | Only output bytecode in a C file instead of an executable |
| `-e` | Output `main()` and bytecode in a C file |
| `-o output` | Set output filename (default = `out.c` or `a.out`) |
| `-N cname` | Set the C name of the generated data |
| `-m` | Compile as JavaScript module (default=autodetect) |
| `-D module_name` | Compile a dynamically loaded module and its dependencies |
| `-M module_name[,cname]` | Add initialization code for an external C module |
| `-x` | Byte swapped output (for cross compilation) |
| `-flto` | Use link time optimization for smaller and faster executables |
| `-fno-[feature]` | Disable specific language features (eval, regexp, etc.) |
| `-fbignum` | Enable bignum extensions |

Sources: [README.md:229-327](), [qjsc.c:341-357]()

## Compilation Pipeline

The following diagram illustrates the workflow of the qjsc compiler:

```mermaid
flowchart LR
    subgraph "Inputs"
        A["JavaScript Sources"]
        B["Feature Flags"]
        C["Module Settings"]
    end
    
    subgraph "qjsc Compiler"
        D["Parse Arguments"]
        E["Initialize JS Runtime"]
        F["Load & Compile Files"]
        G["Generate Bytecode"]
        H["Output Generation"]
    end
    
    subgraph "Outputs"
        I["C Source (.c)"]
        J["Executable"]
    end
    
    A --> F
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    style Inputs fill:#f9f
    style "qjsc Compiler" fill:#f9f
    style Outputs fill:#f9f
```

Sources: [qjsc.c:483-761]()

## Compiler Architecture

The internal architecture of the qjsc compiler consists of several key components:

```mermaid
flowchart TD
    A["Command Processing"] -->|options| B["JS Runtime"]
    B -->|context| C["File Compiler"]
    
    C -->|bytecode| D["Object Code Generator"]
    D --> E["C Code Output"]
    
    C -->|module specs| F["Module Loader"]
    F -->|modules| C
    
    E -->|C source| G["Native Compiler"]
    G -->|gcc/clang| H["Executable"]
    
    subgraph "Key Functions"
        I["main()"] -.-> A
        J["compile_file()"] -.-> C
        K["output_object_code()"] -.-> D
        L["output_executable()"] -.-> G
        M["jsc_module_loader()"] -.-> F
    end
    
    style "Key Functions" fill:#f9f
```

Sources: [qjsc.c:281-319](), [qjsc.c:173-199](), [qjsc.c:377-474](), [qjsc.c:229-279]()

## Executable Generation Process

When generating an executable, qjsc performs the following steps:

1. Parses command-line arguments to determine compilation mode and features
2. Initializes a JavaScript runtime
3. Loads and compiles each input JavaScript file to bytecode
4. Generates C source code containing the bytecode and runtime initialization
5. Invokes a system compiler (gcc/clang) to produce the final executable

The C code generation adds the necessary code to initialize the JavaScript runtime, load the bytecode, and execute it.

Sources: [qjsc.c:483-761](), [README.md:672-679]()

## Feature Flags

The qjsc compiler allows selective disabling of language features to reduce executable size:

```mermaid
flowchart LR
    A["Feature Bitmap"] --> B["JS Engine Features"]
    
    subgraph "B"
        C["Date"] 
        D["Eval"]
        E["StringNormalize"]
        F["RegExp"]
        G["JSON"]
        H["Proxy"]
        I["MapSet"]
        J["TypedArrays"]
        K["Promise"]
        L["ModuleLoader"]
        M["BigInt"]
    end
    
    N["Command Line Arguments"] -->|"-fno-xxx"| A
    A -->|"Disabled Features"| O["Smaller Executable"]
    
    style A fill:#f9f
    style B fill:#f9f
    style N fill:#f9f
    style O fill:#f9f
```

Source: [qjsc.c:67-80](), [qjsc.c:536-561](), [qjsc.c:680-696]()

## Module Integration

The qjsc compiler supports integrating JavaScript modules and external C modules:

| Module Type | Description | Option |
|-------------|-------------|--------|
| JavaScript Modules | ES6 modules loaded via imports | Automatic or `-m` |
| Dynamic Modules | Modules loaded at runtime | `-D module_name` |
| External C Modules | Native C code as modules | `-M module_name[,cname]` |

JavaScript modules are automatically detected by the `.mjs` extension or the presence of `import` statements. Dynamic modules are needed when your code uses the `import` keyword or `os.Worker` constructor.

Sources: [README.md:296-307](), [qjsc.c:229-279]()

## Compilation Output Options

The qjsc compiler provides three main output options:

1. **C Source Only** (`-c`): Outputs only the bytecode in a C file without a `main()` function
2. **C Source with Main** (`-e`): Outputs bytecode and a `main()` function in a C file
3. **Executable** (default): Generates a standalone executable using a system compiler

The C source output contains:
- The bytecode of the compiled JavaScript
- Optional runtime initialization code with `main()`
- Optional feature initializations based on enabled features

Sources: [qjsc.c:644-747](), [README.md:277-283]()

## Working With External C Modules

To include external C modules in your compiled application:

1. Create a C module using the QuickJS C API
2. Use the `-M module_name,cname` option to include it in compilation
3. Reference the module in your JavaScript code

The `c_module` example in the QuickJS repository demonstrates this functionality.

Sources: [README.md:304-307](), [qjsc.c:568-581]()

## Binary Format and Serialization

The qjsc compiler works by serializing compiled scripts or modules to a binary format. This binary representation:

1. Is version-specific to the QuickJS engine
2. Contains no safety checks before execution
3. Should not be loaded from untrusted sources
4. Can be used as binary JSON for a subset of features

The `test_bjson.js` example demonstrates the use of this binary format.

Sources: [README.md:680-687]()

## Performance Optimizations

For optimal performance of generated executables:

| Optimization | Description | Command Line Option |
|--------------|-------------|---------------------|
| Link Time Optimization | Slower compilation but faster execution | `-flto` |
| Feature Disabling | Remove unused JavaScript features | `-fno-[feature]` |
| Minimal Dependencies | No external library dependencies | Default |

These optimizations can significantly reduce the size and improve the performance of the generated executables.

Sources: [README.md:312-320](), [qjsc.c:429-437]()

## Cross-Compilation Support

The qjsc compiler provides basic support for cross-compilation through:

1. The `-x` option for byte-swapped output
2. Support for building with different toolchains

This allows compiling JavaScript code on one platform to run on another.

Sources: [README.md:308-311](), [qjsc.c:61-62]()

---

# Page: qjscalc Calculator

# qjscalc Calculator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



## Purpose and Scope

The qjscalc application is a specialized calculator that demonstrates the BigNum mathematical extensions in QuickJS. It extends the `qjs` command-line interpreter to provide a computational environment with support for arbitrary precision arithmetic, including:

- Arbitrary precision integers (BigInt)
- Arbitrary precision floating-point numbers (BigFloat, BigDecimal)
- Fractions with exact representation
- Complex numbers
- Polynomials and matrices

This document covers the qjscalc calculator's architecture, capabilities, and implementation. For information about the underlying mathematical extensions, see [BigInt and BigFloat](#6.1), [BigDecimal](#6.2), and [Operator Overloading](#6.3).

Sources: [README.md:232-237]()

## System Architecture

qjscalc is built as a specialized application on top of QuickJS, utilizing its mathematical extensions to provide advanced calculation capabilities:

### QuickJS Component Relationship

```mermaid
graph TD
    QuickJS["QuickJS JavaScript Engine"] --> Core["Core Runtime"]
    QuickJS --> Tools["Command-line Tools"]
    QuickJS --> MathExt["Mathematical Extensions"]
    
    Tools --> qjs["qjs Interpreter"]
    Tools --> qjsc["qjsc Compiler"]
    Tools --> qjscalc["qjscalc Calculator"]
    
    MathExt --> BigInt["BigInt"]
    MathExt --> BigFloat["BigFloat"]
    MathExt --> BigDecimal["BigDecimal"]
    MathExt --> OpOverload["Operator Overloading"]
    
    qjscalc --> qjs["Extends"]
    qjscalc --> MathExt["Utilizes"]
    
    BigFloat --> LibBF["libbf Library"]
    BigDecimal --> LibBF
```

Sources: [README.md:71-95](), [README.md:234-237]()

### Mathematical Type Hierarchy

qjscalc implements a comprehensive mathematical type system built on top of the QuickJS BigNum extensions:

```mermaid
graph TD
    qjscalc["qjscalc.js"] --> NumericTypes["Numeric Types"]
    qjscalc --> MathOps["Mathematical Operations"]
    qjscalc --> DataStructures["Mathematical Structures"]
    
    NumericTypes --> BigIntType["BigInt"]
    NumericTypes --> BigFloatType["BigFloat"]
    NumericTypes --> BigDecimalType["BigDecimal"]
    NumericTypes --> FractionType["Fraction"]
    NumericTypes --> ComplexType["Complex"]
    
    MathOps --> ArithmeticOps["Arithmetic Operators"]
    MathOps --> TranscendentalFuncs["Transcendental Functions"]
    MathOps --> AlgebraicOps["Algebraic Operations"]
    
    DataStructures --> PolynomialImpl["Polynomial"]
    DataStructures --> MatrixImpl["Matrix"]
    
    ArithmeticOps --> OpDispatch["Symbol.operatorSet Dispatch"]
```

Sources: [README.md:234-237](), [doc/jsbignum.html:90-109]()

## Mathematical Capabilities

### Numeric Types

qjscalc supports a comprehensive set of numeric types:

| Type | Description | Implementation |
|------|-------------|----------------|
| BigInt | Arbitrary precision integers | ECMAScript BigInt with extensions |
| BigFloat | Base-2 arbitrary precision floating-point | Uses libbf for IEEE 754 semantics |
| BigDecimal | Base-10 arbitrary precision decimal | Custom implementation on top of libbf |
| Fraction | Exact rational numbers (n/d) | Pair of BigInt values |
| Complex | Complex numbers (a+bi) | Pair of numeric values |

Sources: [README.md:90-95](), [README.md:234-237](), [doc/jsbignum.html:90-109]()

### Mathematical Structures

The calculator provides advanced mathematical structures:

| Structure | Description | Operations |
|-----------|-------------|------------|
| Polynomial | Algebraic polynomials | Addition, multiplication, division, evaluation, roots |
| Matrix | Mathematical matrices | Addition, multiplication, determinant, inverse, eigenvalues |

Sources: [README.md:234-237]()

### Mathematical Modes

qjscalc leverages different mathematical modes enabled through JavaScript directives:

| Mode | Directive | Behavior |
|------|-----------|----------|
| Standard | (default) | Standard JavaScript semantics |
| BigInt | `"use bigint"` | Integer literals become BigInt by default |
| Math | `"use math"` | Division produces fractions, `^` is power, floating-point literals are BigFloat, integers are BigInt |

Sources: [README.md:290-301](), [doc/jsbignum.html:101-105]()

## Implementation Details

qjscalc is implemented in JavaScript (in the file `qjscalc.js`) and demonstrates the mathematical extensions of QuickJS.

### Operator Overloading

The calculator uses QuickJS's operator overloading system based on the `Symbol.operatorSet` property. This allows defining custom behavior for operators when applied to various mathematical types.

The operator dispatch logic follows this pattern:
1. Check if operands have the `Symbol.operatorSet` property
2. If both operands have it, use the operator implementation from the left operand
3. If only one has it, use that implementation
4. Otherwise, fall back to standard JavaScript behavior

Sources: [doc/jsbignum.html:110-128]()

### BigNum Integration

qjscalc showcases the integration with the QuickJS BigNum extensions:

- **BigFloat**: Provides arbitrary precision base-2 floating-point calculations with IEEE 754 semantics
- **BigDecimal**: Offers arbitrary precision base-10 decimal calculations
- **BigInt Extensions**: Adds mathematical operations to the standard BigInt type

The underlying implementation relies on the `libbf` library, which provides the core arbitrary-precision floating-point operations.

Sources: [README.md:746-747](), [doc/jsbignum.html:90-105]()

### Specialized Data Structures

The calculator implements specialized mathematical structures with their respective operations:

1. **Fraction**: Represented as a pair of BigInt values
   - Keeps fractions in reduced form
   - Provides exact arithmetic operations

2. **Complex**: Implements complex number arithmetic
   - Supports all standard operations
   - Includes transcendental functions for complex values

3. **Polynomial**: Implemented as arrays of coefficients
   - Supports arithmetic operations
   - Includes evaluation and root finding

4. **Matrix**: Implemented as two-dimensional arrays
   - Provides matrix operations
   - Supports linear algebra computations

Sources: [README.md:234-237]()

## Calculation Flow

The following diagram illustrates how calculations are processed by qjscalc:

```mermaid
sequenceDiagram
    User->>qjscalc: "Enter mathematical expression"
    qjscalc->>Parser: "Parse expression"
    Parser->>TypeSystem: "Determine value types"
    TypeSystem->>OperatorDispatch: "Select appropriate operations"
    OperatorDispatch->>MathOperations: "Execute mathematical operations"
    MathOperations->>qjscalc: "Return calculated result"
    qjscalc->>User: "Display formatted result"
```

Sources: [doc/jsbignum.html:110-128](), [README.md:234-237]()

## Usage

qjscalc can be launched by executing:

```
./qjscalc
```

This starts an interactive JavaScript environment with all mathematical extensions enabled. Examples of calculations that can be performed:

```javascript
// Arbitrary precision integer arithmetic
1234567890123456789n * 9876543210987654321n

// Complex number calculation
(1 + 2i) * (3 - 4i)

// Matrix operations
[[1, 2], [3, 4]] * [[5, 6], [7, 8]]

// Fraction arithmetic
1/3 + 2/5

// Polynomial operations
// Multiplying (x² + 2x + 1)(x + 1)
poly([1, 2, 1]) * poly([1, 1])
```

Additionally, the web version of qjscalc is available at [http://numcalc.com](http://numcalc.com) with more detailed documentation.

Sources: [README.md:234-237]()

## Related Pages
- [BigInt and BigFloat](#6.1) - Details on arbitrary precision numeric types
- [BigDecimal](#6.2) - Information about decimal number implementation
- [Operator Overloading](#6.3) - How operator overloading works in QuickJS

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



The Standard Library in QuickJS provides essential functionality beyond the core ECMAScript language features. It consists of global objects and a set of modules that enable file I/O, process management, system interaction, and utility functions. This document covers the structure and components of the standard library and how they integrate with the rest of QuickJS.

For information about the mathematical extensions like BigInt and BigFloat, see [Mathematical Extensions](#6). For details about the core runtime features like JSRuntime and JSContext, see [Core Architecture](#2).

## Overview of the Standard Library

The QuickJS Standard Library consists of several key components that work together to provide essential functionality:

```mermaid
graph TD
    StdLib["Standard Library"] --> Global["Global Objects"]
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"] 
    StdLib --> WorkerAPI["Worker API"]
    
    Global --> ScriptArgs["scriptArgs"]
    Global --> Print["print()"]
    Global --> Console["console.log()"]
    
    StdModule --> FileOps["File Operations"]
    StdModule --> StringOps["String Functions"]
    StdModule --> EnvVars["Environment Variables"]
    StdModule --> Eval["Script Evaluation"]
    StdModule --> Error["Error Handling"]
    
    OSModule --> ProcessOps["Process Functions"]
    OSModule --> SysFileOps["Low-level File I/O"]
    OSModule --> SignalHandling["Signal Handling"]
    OSModule --> TimerFunctions["Timers"]
    OSModule --> Workers["Worker Threads"]
```

Sources: [README.md:310-312](), [README.md:329-333]()

## Integration with QuickJS Architecture

The Standard Library is integrated into the QuickJS runtime and interacts with other components of the engine:

```mermaid
flowchart TD
    QuickJS["QuickJS Runtime"] --> CoreEngine["Core Engine"]
    QuickJS --> ModuleSystem["Module System"]
    QuickJS --> StdLib["Standard Library"]
    
    CoreEngine --> JSContext["JSContext"]
    CoreEngine --> JSValue["JSValue System"]
    CoreEngine --> GC["Garbage Collection"]
    
    ModuleSystem --> ModuleLoader["Module Loader"]
    ModuleLoader --> ESModules["ES Modules"]
    ModuleLoader --> NativeModules["Native Modules"]
    
    StdLib --> GlobalObjects["Global Objects"]
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"]
    
    GlobalObjects --- JSContext
    StdModule --- NativeModules
    OSModule --- NativeModules
```

Sources: [README.md:312-313](), [README.md:634-635]()

## Global Objects

QuickJS provides several global objects and functions that are available in any JavaScript context without requiring imports:

| Global Object/Function | Description |
|------------------------|-------------|
| `scriptArgs` | Array of command-line arguments. The first element is the script name. |
| `print(...args)` | Prints arguments separated by spaces followed by a newline. |
| `console.log(...args)` | Same as `print()`. |

Sources: [README.md:314-326]()

## std Module

The `std` module provides wrappers for C library functions from `stdlib.h` and `stdio.h`, along with additional utilities for file operations, string manipulation, and process control.

### Module Exports

| Function/Property | Description |
|-------------------|-------------|
| `exit(n)` | Exit the process with code `n`. |
| `evalScript(str)` | Evaluate `str` as a script (global eval). |
| `loadScript(filename)` | Load and evaluate file as a script (global eval). |
| `Error(errno)` | Error constructor with `errno` and `message` properties. |
| `strerror(errno)` | Return a string describing the error. |
| `open(filename, flags)` | Open a file (wrapper for libc's `fopen()`). Throws `std.Error` on I/O errors. |
| `tmpfile()` | Open a temporary file. Throws `std.Error` on I/O errors. |
| `puts(str)` | Equivalent to `std.out.puts(str)`. |
| `printf(fmt, ...args)` | Equivalent to `std.out.printf(fmt, ...args)`. |
| `sprintf(fmt, ...args)` | Equivalent to libc's `sprintf()`. |
| `in`, `out`, `err` | Wrappers for libc's `stdin`, `stdout`, `stderr`. |
| `SEEK_SET`, `SEEK_CUR`, `SEEK_END` | Constants for `seek()`. |
| `global` | Reference to the global object. |
| `gc()` | Manually call the cycle removal algorithm. |
| `getenv(name)` | Get environment variable value or `undefined` if not defined. |

### Error Constants

The `std.Error` constructor includes constants for common error codes:

| Constant | Description |
|----------|-------------|
| `EINVAL` | Invalid argument |
| `EIO` | I/O error |
| `EACCES` | Permission denied |
| `EEXIST` | File exists |
| `ENOSPC` | No space left on device |
| `ENOSYS` | Function not implemented |
| `EBUSY` | Device or resource busy |
| `ENOENT` | No such file or directory |
| `EPERM` | Operation not permitted |
| `EPIPE` | Broken pipe |

### FILE Prototype

The FILE objects returned by `std.open()` and similar functions provide the following methods:

| Method | Description |
|--------|-------------|
| `close()` | Close the file. |
| `puts(str)` | Output string using UTF-8 encoding. |
| `printf(fmt, ...args)` | Formatted printf with the same format as libc printf. |
| `flush()` | Flush buffered file. |
| `seek(offset, whence)` | Seek to a specific file position. |
| `tell()` | Return current file position. |
| `eof()` | Return true if end of file. |
| `fileno()` | Return associated OS handle. |
| `read(buffer, position, length)` | Read bytes from file into ArrayBuffer. |
| `write(buffer, position, length)` | Write bytes from ArrayBuffer to file. |
| `getline()` | Return next line from file, assumed to be UTF-8 encoded. |
| `getByte()` | Return next byte from file. |
| `putByte(c)` | Write one byte to file. |

Sources: [README.md:328-378]()

## os Module

The `os` module provides low-level OS-specific functionality including file access, signals, timers, and asynchronous I/O. OS functions typically return 0 if OK, or a specific OS error code.

### Module Exports

| Function/Property | Description |
|-------------------|-------------|
| `open(filename, flags, mode = 0o666)` | Open a file. Return a handle or <0 if error. |
| `close(fd)` | Close file handle `fd`. |
| `seek(fd, offset, whence)` | Seek in file. Use `std.SEEK_*` for `whence`. |
| `read(fd, buffer, offset, length)` | Read from file handle into ArrayBuffer. |
| `write(fd, buffer, offset, length)` | Write from ArrayBuffer to file handle. |
| `isatty(fd)` | Return `true` if `fd` is a TTY (terminal) handle. |
| `ttyGetWinSize(fd)` | Return TTY size `[width, height]` or `null` if not available. |
| `ttySetRaw(fd)` | Set TTY in raw mode. |
| `remove(filename)` | Remove a file. Return 0 if OK, <0 if error. |
| `rename(oldname, newname)` | Rename a file. Return 0 if OK, <0 if error. |
| `setReadHandler(fd, func)` | Add a read handler for file handle. |
| `setWriteHandler(fd, func)` | Add a write handler for file handle. |
| `signal(signal, func)` | Call `func` when signal `signal` occurs. |
| `setTimeout(func, delay)` | Call function after `delay` milliseconds. |
| `clearTimer(handle)` | Cancel timer. |
| `platform` | Return string representing the platform: `"linux"`, `"darwin"`, `"win32"` or `"js"`. |

### File Open Flags

| Flag | Description |
|------|-------------|
| `O_RDONLY` | Open for reading only |
| `O_WRONLY` | Open for writing only |
| `O_RDWR` | Open for reading and writing |
| `O_APPEND` | Append on each write |
| `O_CREAT` | Create file if it does not exist |
| `O_EXCL` | Error if O_CREAT and the file exists |
| `O_TRUNC` | Truncate file to zero length |
| `O_TEXT` | Open in text mode (Windows specific) |

### Signal Constants

| Constant | Description |
|----------|-------------|
| `SIGINT` | Interrupt signal (Ctrl+C) |
| `SIGABRT` | Abort signal |
| `SIGFPE` | Floating-point exception |
| `SIGILL` | Illegal instruction |
| `SIGSEGV` | Segmentation fault |
| `SIGTERM` | Termination signal |

Sources: [README.md:380-484](), [README.md:575-584]()

## Worker API

The Worker API allows for multi-threaded JavaScript execution, similar to Web Workers in browsers. Workers run in separate threads and communicate through message passing.

```mermaid
sequenceDiagram
    participant MainThread as "Main Thread"
    participant Worker as "Worker Thread"
    
    MainThread->>Worker: new os.Worker(module_filename)
    MainThread->>Worker: worker.postMessage(data)
    Worker->>Worker: self.onmessage(event)
    Worker->>MainThread: self.postMessage(result)
    MainThread->>MainThread: worker.onmessage(event)
```

### Worker Usage

Workers are part of the `os` module and can be created with `new os.Worker(module_filename)`. The API provides:

| Method/Event | Description |
|--------------|-------------|
| `worker.postMessage(obj)` | Send a message to the worker. |
| `worker.onmessage` | Handler called when a message is received from the worker. |
| `worker.onerror` | Handler called when an error occurs in the worker. |

Inside a worker, `self` refers to the worker global object which includes:

| Property/Method | Description |
|-----------------|-------------|
| `self.postMessage(obj)` | Send a message to the parent. |
| `self.onmessage` | Handler called when a message is received from the parent. |

Sources: [README.md:484-590]()

## Using the Standard Library

The Standard Library can be used in different ways depending on the context:

### In the Command Line Interpreter

When using the `qjs` command-line interpreter, the standard library is automatically included. Global objects are directly available, and modules can be imported using:

```javascript
import * as std from 'std';
import * as os from 'os';
```

### In Compiled Applications

When compiling JavaScript applications with `qjsc`, you can use the `--std` option to make the standard library available without explicit imports. Otherwise, you must import modules explicitly.

### Implementation Details

The Standard Library is implemented in native C code, providing efficient access to system resources while maintaining a JavaScript-friendly API. The implementation is contained in several C files in the QuickJS source:

- `quickjs-libc.c`: Implements the `std` and `os` modules
- `quickjs.c`: Integrates the standard library with the core engine

Sources: [README.md:252-265](), [README.md:634-636]()

---

# Page: std Module

# std Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



The `std` module is a core component of QuickJS that provides wrappers for C standard library functions (primarily from stdlib.h and stdio.h) and additional utility functions. It serves as a bridge between JavaScript and the underlying operating system, enabling file operations, environment variable access, and script evaluation capabilities.

This module is automatically included in the QuickJS command-line interpreter. For system-specific functionality like process management and low-level I/O, see the [os Module](#5.2).

## Module Overview

```mermaid
flowchart TD
    subgraph "std Module"
        direction TB
        stdModule["std Module"]
        fileOps["File Operations"]
        stringFuncs["String Functions"]
        envVars["Environment Variables"]
        evalFuncs["Script Evaluation"]
        errorHandling["Error Handling"]
        utilities["Utilities"]
        
        stdModule --> fileOps
        stdModule --> stringFuncs
        stdModule --> envVars
        stdModule --> evalFuncs
        stdModule --> errorHandling
        stdModule --> utilities
        
        fileOps --> fileIO["File I/O Functions"]
        fileOps --> fileObj["FILE Object Methods"]
        fileOps --> stdFiles["Standard Files (in/out/err)"]
        
        stringFuncs --> printf["printf/sprintf"]
        stringFuncs --> puts["puts"]
        
        errorHandling --> errObj["Error Constructor"]
        errorHandling --> errCodes["Error Codes"]
        errorHandling --> strerror["strerror()"]
        
        evalFuncs --> evalScript["evalScript()"]
        evalFuncs --> loadScript["loadScript()"]
        
        envVars --> getenv["getenv()"]
        
        utilities --> exit["exit()"]
        utilities --> global["global"]
        utilities --> gc["gc()"]
    end
```

Sources: [README.md:329-351](). [README.md:379-425]()

## Exported Functions and Objects

### Process Control

- `exit(n)`: Exits the process with code `n`

### Script Evaluation

- `evalScript(str)`: Evaluates string `str` as a script (global eval)
- `loadScript(filename)`: Loads and evaluates the file `filename` as a script (global eval)

### Error Handling

- `Error(errno)`: Constructor for the `std.Error` object. Error instances contain fields:
  - `errno`: Error code number
  - `message`: Error message string from `std.Error.strerror(errno)`

- Error code constants:
  | Constant | Description |
  |----------|-------------|
  | `EINVAL` | Invalid argument |
  | `EIO` | Input/output error |
  | `EACCES` | Permission denied |
  | `EEXIST` | File exists |
  | `ENOSPC` | No space left on device |
  | `ENOSYS` | Function not implemented |
  | `EBUSY` | Device or resource busy |
  | `ENOENT` | No such file or directory |
  | `EPERM` | Operation not permitted |
  | `EPIPE` | Broken pipe |

- `strerror(errno)`: Returns a string describing the error code `errno`

Sources: [README.md:346-376]()

### File Operations

- `open(filename, flags)`: Opens a file (wrapper for libc's `fopen()`). Throws `std.Error` on I/O errors
- `tmpfile()`: Opens a temporary file. Throws `std.Error` on I/O errors
- `puts(str)`: Same as `std.out.puts(str)`
- `printf(fmt, ...args)`: Same as `std.out.printf(fmt, ...args)`
- `sprintf(fmt, ...args)`: Equivalent to C's `sprintf()`

- Standard file objects:
  - `in`: Wrapper for libc's `stdin`
  - `out`: Wrapper for libc's `stdout`
  - `err`: Wrapper for libc's `stderr`

- Seek constants:
  - `SEEK_SET`: Seek from beginning of file
  - `SEEK_CUR`: Seek from current position
  - `SEEK_END`: Seek from end of file

Sources: [README.md:378-412]()

### Other Utilities

- `global`: Reference to the global object
- `gc()`: Manually calls the cycle removal algorithm for garbage collection. While automatically called when needed, this is useful for testing or specific memory constraints
- `getenv(name)`: Returns the value of environment variable `name`, or `undefined` if not defined

Sources: [README.md:414-425]()

## FILE Prototype

The `FILE` prototype provides methods for working with file handles. Here's a diagram showing the relationship between file operations:

```mermaid
classDiagram
    class FILE {
        +close()
        +puts(str)
        +printf(fmt, ...args)
        +flush()
        +seek(offset, whence)
        +tell()
        +eof()
        +fileno()
        +read(buffer, position, length)
        +write(buffer, position, length)
        +getline()
        +getByte()
        +putByte(c)
    }
    
    class stdFile {
        std.in
        std.out
        std.err
    }
    
    FILE <|-- stdFile
    
    class stdModule {
        +open(filename, flags)
        +tmpfile()
    }
    
    stdModule --> FILE : creates
```

FILE objects provide the following methods:

- `close()`: Closes the file
- `puts(str)`: Outputs string using UTF-8 encoding
- `printf(fmt, ...args)`: Formatted output with libc printf format specifiers
- `flush()`: Flushes the buffered file
- `seek(offset, whence)`: Seeks to a specific file position (use with `std.SEEK_*` constants). Throws `std.Error` on I/O errors
- `tell()`: Returns the current file position
- `eof()`: Returns true if at end of file
- `fileno()`: Returns the associated OS handle
- `read(buffer, position, length)`: Reads `length` bytes into ArrayBuffer `buffer` starting at byte position `position`
- `write(buffer, position, length)`: Writes `length` bytes from ArrayBuffer `buffer` starting at byte position `position`
- `getline()`: Returns the next line from the file, assuming UTF-8 encoding, excluding trailing newline
- `getByte()`: Returns the next byte from the file
- `putByte(c)`: Writes a byte to the file

Sources: [README.md:426-476]()

## Integration with QuickJS System

The following diagram shows how the `std` module integrates with other components of the QuickJS system:

```mermaid
graph TD
    subgraph "QuickJS Runtime"
        JSRuntime["JSRuntime"]
        JSContext["JSContext"]
        ModuleSystem["Module System"]
    end
    
    subgraph "Standard Library"
        stdModule["std Module"]
        osModule["os Module"]
        globalObjs["Global Objects"]
    end
    
    subgraph "C Library Wrappers"
        stdioWrappers["stdio.h Wrappers"]
        stdlibWrappers["stdlib.h Wrappers"]
    end
    
    JSRuntime --> JSContext
    JSContext --> ModuleSystem
    ModuleSystem --> stdModule
    ModuleSystem --> osModule
    JSContext --> globalObjs
    
    stdModule --> stdioWrappers
    stdModule --> stdlibWrappers
    
    stdModule --> fileOps["File Operations"]
    stdModule --> evalOps["Eval Operations"]
    stdModule --> errorOps["Error Handling"]
    stdModule --> envOps["Environment Access"]
    
    osModule --> sysOps["System Operations"]
    osModule --> processOps["Process Management"]
```

Sources: [README.md:310-333]()

## Usage Examples

### Basic File Operations

```javascript
// Reading a file line by line
const f = std.open("example.txt", "r");
if (f) {
  let line;
  while ((line = f.getline()) !== null) {
    std.puts(line + "\n");
  }
  f.close();
}

// Writing to a file
const out = std.open("output.txt", "w");
if (out) {
  out.puts("Hello, world!\n");
  out.printf("The answer is %d\n", 42);
  out.close();
}
```

### Error Handling

```javascript
try {
  const f = std.open("nonexistent.txt", "r");
} catch (e) {
  if (e instanceof std.Error && e.errno === std.ENOENT) {
    std.printf("File not found: %s\n", e.message);
  } else {
    throw e;
  }
}
```

### Environment Variables

```javascript
// Print PATH environment variable
const path = std.getenv("PATH");
if (path !== undefined) {
  std.printf("PATH = %s\n", path);
}
```

### Dynamic Script Evaluation

```javascript
// Evaluate a JavaScript expression
let result = std.evalScript("1 + 2 * 3");
std.printf("Result: %d\n", result);

// Load and run a JavaScript file
std.loadScript("my_script.js");
```

Sources: [README.md:329-476]()

## Implementation Notes

The `std` module is built into the QuickJS core and is automatically available to scripts run in the command-line interpreter (`qjs`). It is essentially a JavaScript interface to libc functions, providing a bridge between JavaScript and the underlying operating system.

For standalone applications compiled with `qjsc`, the `std` module can be made available using the `--std` option.

The module is primarily intended for file operations and basic system interactions. For more advanced system operations, including low-level file I/O, signals, timers, and asynchronous I/O, the complementary [os Module](#5.2) should be used.

Sources: [README.md:310-333](), [README.md:253-257]()

---

# Page: os Module

# os Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



The os Module is a core component of QuickJS's standard library that provides operating system-specific functionality. This module offers a JavaScript interface to low-level OS features including file system access, signal handling, timers, asynchronous I/O operations, and worker threads.

Unlike the [std Module](#5.1), which provides higher-level abstractions, the os Module acts as a thin wrapper around operating system calls, giving JavaScript code direct access to platform capabilities while maintaining a consistent cross-platform API where possible.

## Architecture and Functionality

The os Module bridges JavaScript code with operating system functionality, exposing native capabilities through a structured API hierarchy:

```mermaid
graph TD
    subgraph "os Module"
        FileOps["Low-level File I/O"]
        SysOps["Process Functions"]
        SignalHandling["Signal Handling"]
        TimerFunctions["Timers"]
        Workers["Worker Threads"]
    end
    
    FileOps --> open["open()"]
    FileOps --> read["read()"]
    FileOps --> write["write()"]
    FileOps --> close["close()"]
    FileOps --> seek["seek()"]
    FileOps --> rename["rename()"]
    FileOps --> remove["remove()"]
    
    SysOps --> isatty["isatty()"]
    SysOps --> ttyGetWinSize["ttyGetWinSize()"]
    SysOps --> ttySetRaw["ttySetRaw()"]
    
    SignalHandling --> signalFunc["signal()"]
    SignalHandling --> signalConsts["SIGINT, SIGABRT, etc."]
    
    TimerFunctions --> setTimeout["setTimeout()"]
    TimerFunctions --> clearTimer["clearTimer()"]
    
    Workers --> Worker["Worker"]
```

Sources: `README.md:480-489`

### Integration with QuickJS Runtime

The os Module implements a bridge between the JavaScript environment and the underlying operating system:

```mermaid
graph TD
    subgraph "JavaScript Code"
        JSApp["Application JavaScript"]
    end
    
    subgraph "QuickJS Engine"
        JSRuntime["JSRuntime"]
        JSContext["JSContext"]
        ModuleSystem["Module System"]
        subgraph "Standard Library"
            osModule["os Module"]
            stdModule["std Module"]
        end
    end
    
    subgraph "Operating System"
        FileSystem["File System"]
        ProcessAPI["Process API"]
        SignalAPI["Signal API"]
        TimerAPI["Timer Services"]
        ThreadingAPI["Threading"]
    end
    
    JSApp --> osModule
    JSRuntime --> ModuleSystem
    ModuleSystem --> osModule
    osModule --> FileSystem
    osModule --> ProcessAPI
    osModule --> SignalAPI
    osModule --> TimerAPI
    osModule --> ThreadingAPI
```

Sources: `README.md:480-544`

## File Operations

The os Module provides low-level file operations that map closely to POSIX file APIs:

| Function | Description | Return Value |
|----------|-------------|--------------|
| `open(filename, flags, mode = 0o666)` | Opens a file with specified access mode | File descriptor (≥0) or error code (<0) |
| `close(fd)` | Closes a file descriptor | 0 on success, <0 on error |
| `seek(fd, offset, whence)` | Sets file position | New position or error code |
| `read(fd, buffer, offset, length)` | Reads from a file descriptor | Bytes read or error code |
| `write(fd, buffer, offset, length)` | Writes to a file descriptor | Bytes written or error code |
| `remove(filename)` | Removes a file | 0 on success, <0 on error |
| `rename(oldname, newname)` | Renames a file | 0 on success, <0 on error |

File open flags follow POSIX conventions:

| Constant | Description |
|----------|-------------|
| `O_RDONLY` | Open for reading only |
| `O_WRONLY` | Open for writing only |
| `O_RDWR` | Open for reading and writing |
| `O_APPEND` | Append on each write |
| `O_CREAT` | Create file if it doesn't exist |
| `O_EXCL` | Error if O_CREAT and file exists |
| `O_TRUNC` | Truncate file to zero length |
| `O_TEXT` | Open in text mode (Windows-specific) |

Sources: `README.md:493-532`

## Terminal Operations

Functions for working with terminal devices:

| Function | Description |
|----------|-------------|
| `isatty(fd)` | Tests if file descriptor refers to a terminal | 
| `ttyGetWinSize(fd)` | Gets terminal window size as `[width, height]` |
| `ttySetRaw(fd)` | Sets terminal to raw mode |

Sources: `README.md:533-544`

## Signal Handling

The os Module provides a mechanism for handling operating system signals:

| Function | Description |
|----------|-------------|
| `signal(signal, func)` | Registers a function to handle a signal |

Signal constants available:
- `SIGINT` - Terminal interrupt signal (Ctrl+C)
- `SIGABRT` - Abnormal termination signal
- `SIGFPE` - Floating point exception signal
- `SIGILL` - Illegal instruction signal
- `SIGSEGV` - Segmentation violation signal
- `SIGTERM` - Termination request signal

Sources: `README.md:561-576`

## Asynchronous I/O

The os Module implements an event-driven asynchronous I/O model:

```mermaid
sequenceDiagram
    participant JS as "JavaScript Code"
    participant OS as "os Module"
    participant System as "Operating System"
    
    JS->>OS: setReadHandler(fd, callback)
    OS->>System: Register interest in read events
    
    Note over System: Data becomes available
    
    System->>OS: Notify of read readiness
    OS->>JS: Invoke callback()
    JS->>OS: read(fd, buffer, offset, length)
    OS->>System: Read data
    System-->>OS: Return data
    OS-->>JS: Return bytes read
```

Functions for asynchronous I/O:

| Function | Description |
|----------|-------------|
| `setReadHandler(fd, func)` | Sets a handler for file descriptor read events |
| `setWriteHandler(fd, func)` | Sets a handler for file descriptor write events |

Sources: `README.md:555-560`

## Timers

The os Module provides timer functionality for delayed execution:

| Function | Description |
|----------|-------------|
| `setTimeout(func, delay)` | Executes a function after specified delay (milliseconds) |
| `clearTimer(handle)` | Cancels a timer |

Sources: `README.md:579-584`

## Platform Information

The os Module provides information about the current platform:

| Property | Description |
|----------|-------------|
| `platform` | String identifying the platform: "linux", "darwin", "win32", or "js" |

Sources: `README.md:586-588`

## Worker API

The os Module provides the Worker API for multi-threaded JavaScript execution. Workers allow running JavaScript code in parallel threads, enabling applications to perform CPU-intensive operations without blocking the main thread.

```mermaid
graph TD
    subgraph "Main Thread"
        MainJS["JavaScript Code"]
        osModule["os Module"]
    end
    
    subgraph "Worker Thread 1"
        Worker1["Worker Instance"]
        WorkerRuntime1["Worker JSRuntime"]
    end
    
    subgraph "Worker Thread 2"
        Worker2["Worker Instance"]
        WorkerRuntime2["Worker JSRuntime"] 
    end
    
    MainJS --> osModule
    osModule --> Worker1
    osModule --> Worker2
    Worker1 --> WorkerRuntime1
    Worker2 --> WorkerRuntime2
    
    Worker1 -.message passing.-> MainJS
    Worker2 -.message passing.-> MainJS
```

For more details on the Worker API, see the [Worker API](#5.3) page.

Sources: Repository Architecture Overview diagram

## Usage Examples

### Basic File Operations

```javascript
import * as os from 'os';

// Open a file for writing
const fd = os.open("example.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644);
if (fd < 0) {
    console.error("Failed to open file");
    exit(1);
}

// Prepare data to write
const text = "Hello, QuickJS os Module!";
const encoder = new TextEncoder();
const data = encoder.encode(text);

// Write to file
const bytesWritten = os.write(fd, data.buffer, 0, data.length);
if (bytesWritten < 0) {
    console.error("Write error");
}

// Close the file
os.close(fd);
```

### Using Timers

```javascript
import * as os from 'os';

console.log("Starting timer...");

// Set a timeout for 1 second
const timer = os.setTimeout(() => {
    console.log("Timer expired after 1 second");
}, 1000);

// To cancel: os.clearTimer(timer);
```

### Signal Handling

```javascript
import * as os from 'os';

// Handle Ctrl+C
os.signal(os.SIGINT, () => {
    console.log("\nCaught SIGINT (Ctrl+C), exiting gracefully");
    exit(0);
});

console.log("Press Ctrl+C to exit");

// Keep program running
while (true) {
    os.setTimeout(() => {}, 1000);
}
```

### Asynchronous I/O

```javascript
import * as os from 'os';

// Open a file for reading
const fd = os.open("example.txt", os.O_RDONLY);

// Register read handler
os.setReadHandler(fd, () => {
    const buffer = new ArrayBuffer(1024);
    const bytesRead = os.read(fd, buffer, 0, 1024);
    
    if (bytesRead > 0) {
        const decoder = new TextDecoder();
        const text = decoder.decode(new Uint8Array(buffer, 0, bytesRead));
        console.log("Read:", text);
    } else {
        // End of file or error
        os.setReadHandler(fd, null); // Remove handler
        os.close(fd);
    }
});
```

## Implementation Details

The os Module is implemented as a native C module in QuickJS, providing JavaScript bindings to operating system functionalities. Key implementation characteristics include:

1. **Minimal Abstraction**: Direct mapping to system calls without additional layers
2. **Cross-Platform Compatibility**: Consistent API across supported platforms
3. **Error Handling**: OS functions return 0 for success or an error code on failure
4. **Resource Management**: Proper cleanup of system resources like file descriptors

The implementation follows QuickJS's overall design philosophy of being small, efficient, and closely matching the semantics of the underlying system.

Sources: `README.md:480-489`

---

# Page: Worker API

# Worker API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



The Worker API in QuickJS provides multithreaded JavaScript execution capabilities similar to Web Workers in browsers. This document covers the implementation, usage, and considerations when working with the `os.Worker` constructor in QuickJS.

## Overview

The Worker API allows you to run JavaScript code in separate threads, enabling concurrent execution and better CPU utilization in QuickJS applications. Workers run in isolated environments with separate memory spaces, communicating with the main thread and other workers through message passing.

Sources: [README.md:487-492]()

## Architecture

The Worker API is implemented as part of the `os` module in QuickJS, alongside other system-level functionalities such as process management, file operations, signal handling, and timers.

### Worker API in the QuickJS Ecosystem

```mermaid
graph TD
    subgraph "QuickJS Runtime"
        JSRuntime["JSRuntime"] --> JSContext["JSContext"]
        JSContext --> GlobalObj["Global Object"]
        GlobalObj --> OSModule["os Module"]
        
        OSModule --> ProcessFunctions["Process Functions"]
        OSModule --> FileIO["Low-level File I/O"]
        OSModule --> SignalHandling["Signal Handling"]
        OSModule --> TimerFunctions["Timers"]
        OSModule --> WorkerAPI["Worker API"]
    end
    
    WorkerAPI --> Worker1["Worker Thread 1"]
    WorkerAPI --> Worker2["Worker Thread 2"]
    WorkerAPI --> WorkerN["Worker Thread N"]
    
    Worker1 --> WorkerRuntime1["Isolated Runtime"]
    Worker2 --> WorkerRuntime2["Isolated Runtime"]
    WorkerN --> WorkerRuntimeN["Isolated Runtime"]
```

Sources: [README.md:479-492]()

## Basic Usage

The Worker API is accessed through the `os.Worker` constructor. To use it, you must first import the `os` module.

### Creating a Worker

```javascript
import * as os from 'os';

// Create a new worker that executes code in 'worker_script.js'
const worker = new os.Worker('worker_script.js');

// Send a message to the worker
worker.postMessage({type: 'command', data: 'some data'});

// Receive messages from the worker
worker.onmessage = function(msg) {
    console.log('Received from worker:', msg);
};
```

Inside the worker script (`worker_script.js`):

```javascript
// Handle messages from the main thread
onmessage = function(msg) {
    console.log('Worker received:', msg);
    
    // Do some work...
    
    // Send a response back
    postMessage({type: 'response', result: 'processed data'});
};
```

Sources: [README.md:485-492]()

## Worker Communication Model

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Worker as "Worker Thread"
    
    Main->>Worker: new os.Worker("worker_script.js")
    Note over Worker: Worker initialized with separate runtime
    
    Main->>Worker: postMessage(data)
    Note over Worker: onmessage handler processes data
    Worker->>Main: postMessage(result)
    Note over Main: onmessage handler processes result
    
    Main->>Worker: postMessage(moreData)
    Worker->>Main: postMessage(moreResults)
    
    Main->>Worker: terminate()
    Note over Worker: Worker thread terminated
```

Sources: [README.md:479-492]()

## Compilation Considerations

When using the Worker API with the QuickJS compiler (`qjsc`), you need to be aware of the following:

1. **Dynamic Module Loading**: Since workers dynamically load modules at runtime, the compiler needs to be explicitly informed about these dependencies.

2. **Using the `-D` Flag**: When compiling code that uses the `os.Worker` constructor, you must use the `-D module_name` flag to include the dynamically loaded modules and their dependencies.

Example:
```bash
./qjsc -o myapp -D worker_script.js main.js
```

This ensures that the worker script and its dependencies are included in the compiled output.

Sources: [README.md:295-301]()

## Worker API Internals

```mermaid
graph TD
    subgraph "Main Thread"
        OSModule["os Module"]
        WorkerConstructor["os.Worker Constructor"]
        MessageChannel["Message Channel"]
    end
    
    subgraph "Worker Thread"
        WorkerRuntime["Isolated JSRuntime"]
        WorkerContext["Isolated JSContext"]
        WorkerGlobal["Worker Global Scope"]
        WorkerMessageHandler["onmessage Handler"]
        WorkerPostMessage["postMessage Function"]
    end
    
    OSModule --> WorkerConstructor
    WorkerConstructor --> WorkerRuntime
    WorkerRuntime --> WorkerContext
    WorkerContext --> WorkerGlobal
    WorkerGlobal --> WorkerMessageHandler
    WorkerGlobal --> WorkerPostMessage
    
    MessageChannel -->|"Main → Worker"| WorkerMessageHandler
    WorkerPostMessage -->|"Worker → Main"| MessageChannel
```

Sources: [README.md:479-492](), [README.md:295-301]()

## Limitations and Considerations

1. **Separate Memory Spaces**: Workers operate in completely isolated memory environments, so data must be explicitly passed between threads via message passing.

2. **No Shared Memory**: Unlike some browser implementations that support `SharedArrayBuffer`, QuickJS Workers do not currently support shared memory between threads.

3. **Module Resolution**: Worker scripts are resolved relative to the main script when using relative paths.

4. **Compilation Requirements**: Always use the `-D` flag with `qjsc` when your code uses the `os.Worker` constructor to ensure all necessary dependencies are included.

Sources: [README.md:295-301]()

## Example: Computing Primes with Workers

Here's a complete example demonstrating how to use Workers to compute prime numbers in parallel:

### Main Script (main.js)

```javascript
import * as os from 'os';
import * as std from 'std';

// Number of worker threads to create
const NUM_WORKERS = 4;
// Range of numbers to check for primality
const MIN = 1;
const MAX = 1000000;
const CHUNK_SIZE = Math.ceil((MAX - MIN + 1) / NUM_WORKERS);

let workers = [];
let results = [];
let completedWorkers = 0;

// Create workers and assign ranges
for (let i = 0; i < NUM_WORKERS; i++) {
    const start = MIN + i * CHUNK_SIZE;
    const end = Math.min(start + CHUNK_SIZE - 1, MAX);
    
    const worker = new os.Worker('prime_worker.js');
    workers.push(worker);
    
    worker.onmessage = function(msg) {
        if (msg.type === 'result') {
            results = results.concat(msg.primes);
            completedWorkers++;
            
            if (completedWorkers === NUM_WORKERS) {
                // All workers have completed
                results.sort((a, b) => a - b);
                std.out.printf("Found %d prime numbers\n", results.length);
                // Clean up workers
                workers.forEach(w => w.terminate());
            }
        }
    };
    
    // Start the worker with its range
    worker.postMessage({start, end});
}
```

### Worker Script (prime_worker.js)

```javascript
// Check if a number is prime
function isPrime(n) {
    if (n <= 1) return false;
    if (n <= 3) return true;
    if (n % 2 === 0 || n % 3 === 0) return false;
    
    let i = 5;
    while (i * i <= n) {
        if (n % i === 0 || n % (i + 2) === 0) return false;
        i += 6;
    }
    return true;
}

// Handle messages from main thread
onmessage = function(msg) {
    const start = msg.start;
    const end = msg.end;
    let primes = [];
    
    // Find primes in the assigned range
    for (let i = start; i <= end; i++) {
        if (isPrime(i)) {
            primes.push(i);
        }
    }
    
    // Send results back to main thread
    postMessage({
        type: 'result',
        primes: primes
    });
};
```

To compile and run this example:

```bash
./qjsc -o find_primes -D prime_worker.js main.js
./find_primes
```

Sources: [README.md:295-301](), [README.md:479-492]()

## Related Topics

For more information about other components of the QuickJS standard library:
- To learn about the full `os` module, see [os Module](#5.2)
- For information about the standard library, see [Standard Library](#5)

---

# Page: Mathematical Extensions

# Mathematical Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [libbf.c](libbf.c)
- [readme.txt](readme.txt)

</details>



The Mathematical Extensions in QuickJS provide powerful capabilities for arbitrary-precision arithmetic and mathematical operations. These extensions enhance JavaScript with advanced numeric types and operations while maintaining full backward compatibility. They are particularly useful for applications requiring high precision calculations, such as scientific computing, finance, and cryptography.

This page documents the mathematical extensions available in QuickJS, which include BigInt extensions, BigFloat, BigDecimal, operator overloading, and math mode. For information about the core JavaScript engine, see [QuickJS Overview](#1).

## Overview of Mathematical Extensions

QuickJS extends JavaScript's numerical capabilities through several integrated components:

```mermaid
graph TD
    subgraph "QuickJS Mathematical Extensions"
        A["Operator Overloading"] --> B["BigInt Extensions"]
        A --> C["BigFloat"]
        A --> D["BigDecimal"]
        B --> E["Math Mode"]
        C --> E
        D --> E
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:72-73](). [README.md:92-93](). [README.md:294-301]().

The mathematical extensions in QuickJS are available in specialized versions of the interpreter and compiler:

- `qjsbn`: Interpreter with math extensions
- `qjscbn`: Compiler with math extensions
- `qjscalc`: Calculator application built on these extensions

Sources: [README.md:130-143]().

## BigInt Extensions

QuickJS extends the standard ECMAScript BigInt type with additional operations for more advanced mathematical applications.

### Extended Operations

These operations provide advanced integer arithmetic capabilities beyond the standard BigInt operations:

| Method | Description |
|--------|-------------|
| `BigInt.tdiv(a, b)` | Truncated division |
| `BigInt.fdiv(a, b)` | Floor division |
| `BigInt.cdiv(a, b)` | Ceiling division |
| `BigInt.ediv(a, b)` | Euclidian division |
| `BigInt.tdivrem(a, b)` | Truncated division with remainder |
| `BigInt.fdivrem(a, b)` | Floor division with remainder |
| `BigInt.cdivrem(a, b)` | Ceiling division with remainder |
| `BigInt.edivrem(a, b)` | Euclidian division with remainder |
| `BigInt.sqrt(a)` | Integer square root |
| `BigInt.sqrtrem(a)` | Integer square root with remainder |
| `BigInt.floorLog2(a)` | Floor of base-2 logarithm |
| `BigInt.ctz(a)` | Count trailing zeros |

Sources: [doc/jsbignum.html:140-188]().

## BigFloat

The BigFloat type represents arbitrary-precision binary floating-point numbers following IEEE 754 semantics.

### BigFloat Structure and Operations

```mermaid
graph TD
    subgraph "BigFloat System"
        BF["BigFloat Type"] --- BFE["BigFloatEnv"]
        BFE --- P["Precision Control"]
        BFE --- R["Rounding Modes"]
        BFE --- F["Status Flags"]
        
        BF --- Ops["Mathematical Operations"]
        BF --- Literals["BigFloat Literals (with 'l' suffix)"]
        
        P --- GP["Global Precision Setting"]
        P --- LP["Local Precision Setting"]
        
        R --- RM1["RNDN - Round to Nearest"]
        R --- RM2["RNDZ - Round to Zero"]
        R --- RM3["RNDD - Round Down"]
        R --- RM4["RNDU - Round Up"]
        R --- RM5["RNDA - Round Away from Zero"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:196-231](). [libbf.c:411-463]().

### Key Concepts

1. **Representation**: A BigFloat is represented as a sign, mantissa, and exponent, with special values like `NaN`, `+/-Infinity`, `+0`, and `-0`.

2. **Precision and Rounding**: Operations are performed with infinite precision and then rounded according to the specified environment.

3. **BigFloatEnv**: Controls the precision, rounding mode, and status flags.

4. **Global Environment**: Default parameters when no specific environment is provided:
   - Rounding mode: Always `RNDN` (round to nearest with ties to even)
   - Default precision: 113 bits (equivalent to IEEE 754 128-bit format)
   - Default exponent bits: 15

5. **Literals**: BigFloat literals end with an `l` suffix (e.g., `1.234l`).

Sources: [doc/jsbignum.html:196-231](). [doc/jsbignum.html:249-252]().

### Example Usage

```javascript
// Creating BigFloats
const a = 1.5l;              // BigFloat literal
const b = BigFloat(2);       // Conversion from Number
const c = BigFloat("3.25");  // From string

// Operations use the global floating point environment
const sum = a + b;           // 3.5l
const product = a * c;       // 4.875l

// Using a specific environment
const env = new BigFloatEnv(100); // 100 bits of precision
env.rounding = BigFloatEnv.RNDU;  // Round toward +∞
const result = env.add(a, b);     // Precise control of operation
```

Sources: [doc/jsbignum.html:250-300]().

## BigDecimal

BigDecimal provides arbitrary-precision decimal floating-point numbers, designed for applications where binary floating-point rounding is problematic, such as financial calculations.

### BigDecimal Structure

```mermaid
graph TD
    subgraph "BigDecimal System"
        BD["BigDecimal Type"] --- Ops2["Mathematical Operations"]
        BD --- Repr["Representation: Coefficient × 10^Exponent"]
        BD --- Lit["BigDecimal Literals (with 'm' suffix)"]
        
        BD --- RC["Rounding Context"]
        RC --- P2["Precision"]
        RC --- RM["Rounding Mode"]
        RC --- MR["Maximum Precision"]
        RC --- MX["Maximum Exponent"]
        RC --- MN["Minimum Exponent"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:1146-1148]().

### Key Features

1. **Representation**: Each BigDecimal is represented as coefficient × 10^exponent.

2. **Exact Decimal Representation**: Unlike binary floating-point, decimal values like 0.1 can be represented exactly.

3. **Literals**: BigDecimal literals use the `m` suffix (e.g., `1.23m`).

4. **Rounding**: Operations use a rounding context that specifies precision and rounding mode.

Sources: [doc/jsbignum.html:1146-1200]().

## Operator Overloading

QuickJS implements operator overloading inspired by the TC39 proposal, allowing mathematical types to define custom behavior for standard operators.

### Implementation

```mermaid
flowchart TD
    subgraph "Operator Overloading System"
        Op["Operation (e.g., a + b)"] --> DL["Dispatch Logic"]
        DL --> SO["Symbol.operatorSet Lookup"]
        SO --> OD["Operator Definition"]
        OD --> ER["Execution Result"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:113-126]().

### Key Differences from TC39 Proposal

1. No explicit `with operators from` syntax - operator overloading is always enabled
2. Dynamic lookup of `Symbol.operatorSet` property instead of static field
3. `Operators.create()` is used to create a new OperatorSet
4. Array indexing (`[]`) cannot be overloaded
5. In math mode, BigInt division and power operators can be overloaded

Sources: [doc/jsbignum.html:119-132]().

## Math Mode

Math mode integrates all the mathematical extensions into a cohesive environment for numerical computing.

### Features

```mermaid
graph TD
    subgraph "Math Mode"
        MM["Math Mode Directive: 'use math'"] --- D["Division Returns Fraction"]
        MM --- P["Power Operator Extensions"]
        MM --- M["Modulo is Euclidian Remainder"]
        MM --- C["Caret (^) as Power Operator"]
        MM --- X["Double Caret (^^) as XOR"]
        MM --- I["Integers Default to BigInt"]
        MM --- F["Floats Default to BigFloat"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:1836-1842](). [README.md:300-301]().

### Enabling Math Mode

Math mode is enabled by adding the directive `"use math"` at the beginning of a script or function. This changes several aspects of numerical computation:

1. Division of integers can return fractions rather than truncated results
2. Integers are BigInt by default
3. Floating point literals are BigFloat by default
4. `^` becomes an alias for the power operator (`**`)
5. `^^` is used for bitwise XOR

Sources: [README.md:296-301](). [doc/jsbignum.html:1836-1842]().

## Integration with QuickJS

The mathematical extensions are tightly integrated with the QuickJS engine but are optional. They add approximately 60 KB to the executable size.

```mermaid
graph TD
    subgraph "QuickJS with Math Extensions"
        Core["QuickJS Core"] --- Tools["Command-line Tools"]
        Tools --- QJS["qjs - Standard Interpreter"]
        Tools --- QJSBN["qjsbn - Math-enabled Interpreter"]
        Tools --- QJSC["qjsc - Standard Compiler"]
        Tools --- QJSCBN["qjscbn - Math-enabled Compiler"]
        Tools --- QJSCALC["qjscalc - Calculator Application"]
        
        Core --- MathLib["Mathematical Library"]
        MathLib --- LibBF["LibBF - Arbitrary Precision Library"]
        LibBF --- BFImpl["BigFloat Implementation"]
        LibBF --- BDImpl["BigDecimal Implementation"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:130-143](). [README.md:746-747]().

### Implementation Details

The mathematical extensions are implemented using the `libbf` library, which provides arbitrary-precision IEEE 754 floating-point operations with exact rounding and transcendental functions. The library is about 60 KB in size (x86 code).

Sources: [README.md:746-747](). [libbf.c:1-50]().

## Examples and Usage

### Simple Calculator Example

```javascript
"use math"; // Enable math mode

function calculatePi(digits) {
    // Chudnovsky algorithm for computing pi
    const env = new BigFloatEnv(digits * 4); // Set precision
    let a = BigFloat(13591409);
    let b = BigFloat(545140134);
    let c = BigFloat(640320);
    let d = BigFloat(426880);
    let e = BigFloat(10005).sqrt();
    
    // Calculation using high-precision arithmetic
    // (Simplified for illustration)
    let sum = BigFloat(0);
    for (let k = 0; k < digits/14; k++) {
        // ...calculation...
    }
    
    // Return with digits of precision
    return (d * e / sum).toString(10, digits);
}

console.log(calculatePi(1000)); // Compute 1000 digits of pi
```

This example demonstrates how the mathematical extensions can be used to perform high-precision calculations, which would be impossible with standard JavaScript number types.

Sources: [README.md:133-137]().

### Advanced Example: Calculating e^π

```javascript
"use math";

function calculateE_pi() {
    const env = new BigFloatEnv(200); // 200 bits of precision
    const pi = BigFloat.PI(env);
    return BigFloat.exp(pi, env);
}

console.log(calculateE_pi().toString(10, 50)); // 50 decimal digits
```

This example shows how the mathematical extensions provide access to mathematical constants and functions with arbitrary precision.

Sources: [doc/jsbignum.html:500-600]().

## Conclusion

The mathematical extensions in QuickJS provide powerful capabilities for arbitrary-precision arithmetic that go beyond what's available in standard JavaScript. These extensions are particularly useful for scientific computing, financial applications, and other scenarios where precision is critical.

By combining BigInt extensions, BigFloat, BigDecimal, operator overloading, and math mode, QuickJS offers a comprehensive environment for mathematical programming that remains fully compatible with standard JavaScript.

---

# Page: BigInt and BigFloat

# BigInt and BigFloat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [libbf.c](libbf.c)
- [readme.txt](readme.txt)

</details>



## Purpose and Scope

This document describes QuickJS's BigInt and BigFloat mathematical extensions, which provide arbitrary precision integer and floating-point arithmetic. These extensions are implemented in the core engine and offer capabilities beyond JavaScript's native numeric types. For information about BigDecimal, see [BigDecimal](#6.2). For information about the "math mode" that leverages these types, see [Math Mode](#6).

## Introduction

QuickJS optionally supports mathematical extensions for arbitrary precision arithmetic. These extensions are available in special builds of the interpreter (`qjsbn`) and compiler (`qjscbn`).

The main features are:

1. **BigInt**: An implementation of the ECMAScript standard BigInt type with additional operations
2. **BigFloat**: Arbitrary precision floating point numbers in base 2 with IEEE 754 semantics

Both types are fully compatible with standard JavaScript and allow for mathematical operations that require high precision.

Sources: [README.md:71-72](), [README.md:91-93]()

## BigInt Implementation

The BigInt type follows the ECMAScript standard but extends it with additional mathematical operations. BigInt values represent arbitrary precision integers and can be created using the `n` suffix (e.g., `123n`).

### Extension Methods

QuickJS adds the following methods to the standard BigInt object:

- `BigInt.tdiv(a, b)`: Truncated division (returns `trunc(a/b)`)
- `BigInt.fdiv(a, b)`: Floor division (returns `floor(a/b)`)
- `BigInt.cdiv(a, b)`: Ceiling division (returns `ceil(a/b)`)
- `BigInt.ediv(a, b)`: Euclidean division
- `BigInt.sqrt(a)`: Integer square root (returns `floor(sqrt(a))`)
- `BigInt.floorLog2(a)`: Floor of log base 2
- `BigInt.ctz(a)`: Count trailing zeros

Each division method has a corresponding remainder method (e.g., `tdivrem`, `fdivrem`).

Sources: [README.md:296-297](), [jsbignum.html:135-188]()

## BigFloat Implementation

The BigFloat type represents arbitrary precision floating point numbers in base 2 with IEEE 754 semantics.

### Internal Structure

Internally, a BigFloat is represented by the `bf_t` structure, which contains:

- `sign`: Sign bit (0 for positive, 1 for negative)
- `expn`: Exponent value or special value (NaN, Infinity, Zero)
- `tab`: Array of limbs (portions of the mantissa)
- `len`: Number of limbs used

The implementation uses the `libbf` library for arbitrary precision floating-point operations. This library provides around 60 KiB of x86 code and supports IEEE 754 operations with exact rounding.

Sources: [README.md:746-747](), [libbf.c:200-208]()

### BigFloat Literals and Creation

BigFloat literals are written with an `l` suffix, e.g., `3.14159l`. They can also be created using the `BigFloat` constructor:

```javascript
let x = BigFloat(123);      // From Number
let y = BigFloat("3.14");   // From String
let z = BigFloat(456n);     // From BigInt
```

Sources: [jsbignum.html:250-253]()

## Floating Point Environment

BigFloat operations are controlled by a floating point environment (`BigFloatEnv`), which specifies:

- `prec`: Precision (number of bits in the mantissa)
- `expBits`: Number of bits for the exponent
- Rounding mode
- Flags for handling subnormal numbers
- Status flags (overflow, underflow, etc.)

### Global Environment

If no environment is explicitly provided, operations use the global environment, which has:

- Default precision of 113 bits
- Default exponent size of 15 bits
- Fixed rounding mode of `RNDN` (round to nearest, ties to even)

The global environment can be temporarily modified for function calls but always returns to its default state afterwards.

### Rounding Modes

The following rounding modes are supported:

- `RNDN`: Round to nearest with ties to even (default)
- `RNDZ`: Round toward zero
- `RNDD`: Round toward negative infinity
- `RNDU`: Round toward positive infinity
- `RNDA`: Round away from zero

The rounding mechanism is implemented in the `bf_get_rnd_add` function which determines what should be added during rounding based on the selected mode.

Sources: [jsbignum.html:207-231](), [libbf.c:412-463]()

## Operations and Methods

Both BigInt and BigFloat support standard arithmetic operations (`+`, `-`, `*`, `/`, `%`, `**`) and comparisons. In addition, the `BigFloat` object provides methods for operations with custom environments:

```javascript
// Create a custom environment with 200-bit precision
let env = new BigFloatEnv(200);
env.rndMode = BigFloatEnv.RNDN;  // Set rounding mode

// Perform operation with custom environment
let z = BigFloat.add(x, y, env);

// Check for special conditions
if (env.status & BigFloatEnv.STATUS_OVERFLOW) {
    console.log("Overflow occurred");
}
```

Sources: [jsbignum.html:234-248]()

## Diagrams

### Numeric Types in QuickJS

```mermaid
graph TD
    NumericTypes["QuickJS Numeric Types"] --> Number["Number (JS native)"]
    NumericTypes --> BigInt["BigInt (ECMAScript + extensions)"]
    NumericTypes --> BigFloat["BigFloat (arbitrary precision float)"]
    NumericTypes --> BigDecimal["BigDecimal (decimal float)"]
    
    BigInt --> LibBF["libbf library (integer mode)"]
    BigFloat --> LibBF
    BigDecimal --> LibBF
```

Sources: [README.md:71-72](), [README.md:91-93](), [README.md:746-747]()

### BigFloat Internal Structure

```mermaid
graph LR
    BFStructure["bf_t structure"] --> Sign["sign (0 or 1)"]
    BFStructure --> Expn["expn (exponent or special value)"]
    BFStructure --> Tab["tab (mantissa limbs array)"]
    BFStructure --> Len["len (number of limbs)"]
    
    SpecialValues["Special expn values"] --> Zero["BF_EXP_ZERO (zero value)"]
    SpecialValues --> Inf["BF_EXP_INF (infinity)"]
    SpecialValues --> NaN["BF_EXP_NAN (not a number)"]
```

Sources: [libbf.c:200-208](), [libbf.c:280-300]()

### Floating Point Environment and Rounding

```mermaid
graph TD
    BFEnv["BigFloatEnv"] --> Prec["prec (precision bits)"]
    BFEnv --> ExpBits["expBits (exponent bits)"]
    BFEnv --> RndMode["rndMode (rounding mode)"]
    BFEnv --> Status["status (status flags)"]
    
    Status --> Overflow["STATUS_OVERFLOW"]
    Status --> Underflow["STATUS_UNDERFLOW"]
    Status --> DivZero["STATUS_DIVIDE_ZERO"]
    Status --> Inexact["STATUS_INEXACT"]
    Status --> Invalid["STATUS_INVALID"]
    
    Operation["Floating Point Operation"] --> Compute["Compute with infinite precision"]
    Compute --> Round["Round according to environment"]
    Round --> Result["Return rounded result"]
    Round --> SetFlags["Set status flags"]
```

Sources: [jsbignum.html:207-231](), [libbf.c:412-463]()

### Rounding Modes

```mermaid
graph LR
    RoundModes["Rounding Modes"] --> RNDN["RNDN (nearest, ties to even)"]
    RoundModes --> RNDZ["RNDZ (toward zero)"]
    RoundModes --> RNDD["RNDD (toward -infinity)"]
    RoundModes --> RNDU["RNDU (toward +infinity)"]
    RoundModes --> RNDA["RNDA (away from zero)"]
    
    RNDN --> RoundingBehavior["bf_get_rnd_add function"]
    RNDZ --> RoundingBehavior
    RNDD --> RoundingBehavior
    RNDU --> RoundingBehavior
    RNDA --> RoundingBehavior
```

Sources: [libbf.c:412-463]()

## Examples

### BigInt Example

```javascript
// Create and operate with BigInt values
let a = 123456789n;
let b = 987654321n;
let product = a * b;
console.log(product);  // 121932631112635269n

// Use extended division methods
let quotient = BigInt.fdiv(product, 1000000n);
console.log(quotient);  // 121932631112n

// Square root
let sqrt = BigInt.sqrt(product);
console.log(sqrt);  // 11042308n
```

### BigFloat Example

```javascript
// Create BigFloat values
let pi = BigFloat("3.14159265358979323846264338327950288");
let radius = 2.5l;  // BigFloat literal

// Calculate area using default environment
let area = pi * radius * radius;
console.log(area.toString());  // ≈ 19.6349...

// Use custom environment with higher precision
let env = new BigFloatEnv(200);  // 200-bit precision
let high_pi = BigFloat.parseFloat("3.14159265358979323846264338327950288", env);
let high_area = BigFloat.mul(high_pi, BigFloat.mul(radius, radius, env), env);
console.log(high_area.toString());  // Higher precision result
```

Sources: [README.md:133-141](), [jsbignum.html:236-247]()

## Practical Applications

The BigInt and BigFloat extensions are particularly useful for:

1. Scientific computing requiring high precision
2. Financial calculations where rounding errors must be minimized
3. Cryptographic operations on large integers
4. Mathematical simulations and modeling

The `qjscalc` application, which is a superset of the `qjsbn` command line interpreter, implements a calculator with arbitrary precision numbers, fractions, complex numbers, polynomials, and matrices, demonstrating practical use of these extensions.

Sources: [README.md:234-236]()

This covers the main aspects of BigInt and BigFloat in QuickJS. For more information about other mathematical extensions like BigDecimal, see [BigDecimal](#6.2), and for using these types in mathematical expressions, see [Math Mode](#6).

---

# Page: BigDecimal

# BigDecimal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [libbf.c](libbf.c)
- [readme.txt](readme.txt)

</details>



BigDecimal in QuickJS provides arbitrary precision decimal floating-point arithmetic, allowing exact representation of decimal numbers with unlimited precision. Unlike BigFloat which uses binary (base-2) representation, BigDecimal uses base-10 representation, making it ideal for financial calculations and other applications requiring exact decimal arithmetic. For binary floating-point arithmetic, see [BigFloat and BigInt](#6.1).

## Overview

BigDecimal is part of QuickJS's mathematical extensions and implements arbitrary-precision decimal numbers based on the TC39 proposal for BigDecimal. It complements the other numeric types in QuickJS by providing exact decimal arithmetic without the rounding errors inherent in binary floating point representations.

```mermaid
graph TD
    classDef default stroke-width:1px

    subgraph "QuickJS Number System"
        Number["Number (64-bit binary float)"]
        BigInt["BigInt (arbitrary precision integer)"]
        BigFloat["BigFloat (arbitrary precision binary float)"]
        BigDecimal["BigDecimal (arbitrary precision decimal float)"]
    end

    User["Application Code"] --> Number
    User --> BigInt
    User --> BigFloat
    User --> BigDecimal

    BigDecimal --> MathOps["Mathematical Operations"]
    MathOps --> Result["Precise Results"]
    MathOps --> Rounding["Rounding (if needed)"]
```

Sources: [README.md:71-72](). [doc/jsbignum.html:70-80]().

## Implementation Details

The BigDecimal implementation in QuickJS relies on the underlying `libbf` library (same as used for BigFloat), but with a decimal representation. BigDecimal objects store both the numeric value and information about precision/rounding.

```mermaid
flowchart TD
    subgraph "BigDecimal Implementation"
        BD["BigDecimal Object"]
        BD --> M["Significand (mantissa)"]
        BD --> E["Exponent"]
        BD --> P["Precision"]
    end

    subgraph "Operation Process"
        IN["Input BigDecimals"] --> OP["Operation"]
        OP --> EXACT["Exact Result"]
        EXACT --> ROUND["Apply Rounding"]
        ROUND --> OUT["Output BigDecimal"]
    end

    subgraph "Internal Storage"
        M --> LimbArray["Array of Limbs (base 2^30 or 2^60)"]
        E --> EXPO["Decimal Exponent"]
        P --> PREC["Number of Significant Digits"]
    end
```

Sources: [libbf.c:91-92](). [README.md:745-747]().

## Literals and Type Conversion

BigDecimal literals are written as decimal numbers with a trailing 'd'. This syntax provides a convenient way to create BigDecimal values directly in code.

| Syntax | Example | Description |
|--------|---------|-------------|
| Regular decimal | `123.45d` | Regular decimal notation |
| Scientific | `1.2345e2d` | Scientific notation |
| Integer | `123d` | Integer with decimal precision |
| Conversion | `BigDecimal("123.45")` | String conversion |
| | `BigDecimal(123)` | Number conversion |

When converting from strings, the exact decimal value is preserved. When converting from Number types, the value might be affected by the binary-to-decimal conversion.

Sources: [doc/jsbignum.html:70-80]().

## Operators

BigDecimal supports all standard arithmetic operators, with computations performed at infinite precision and then rounded according to the specified precision and rounding mode.

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `1.1d + 2.2d // exactly 3.3d` |
| `-` | Subtraction | `1.0d - 0.1d // exactly 0.9d` |
| `*` | Multiplication | `0.1d * 0.1d // exactly 0.01d` |
| `/` | Division | `1.0d / 3.0d // rounded according to precision` |
| `**` | Exponentiation | `2.0d ** 3d // 8.0d` |
| `%` | Remainder | `10.0d % 3.0d // 1.0d` |
| `==`, `!=` | Equality | `0.1d + 0.2d == 0.3d // true (unlike binary float)` |
| `<`, `>`, etc. | Comparison | `0.3d > 0.2d // true` |

The operators maintain exact decimal representation where possible, avoiding the rounding issues commonly encountered with binary floating point (e.g., `0.1 + 0.2 !== 0.3` with regular JavaScript numbers).

Sources: [doc/jsbignum.html:70-80]().

## BigDecimal API

### Constructor and Creation Methods

The BigDecimal constructor creates new BigDecimal values:

```javascript
// Different ways to create a BigDecimal
const a = 123.45d;                        // Literal syntax
const b = BigDecimal("123.45");           // From string
const c = BigDecimal(123.45);             // From Number
const d = BigDecimal.fromBigInt(123n);    // From BigInt
```

### Object Properties and Methods

The BigDecimal object has static methods, and BigDecimal instances have prototype methods:

| Static Methods | Description |
|----------------|-------------|
| `BigDecimal.precision` | Default precision (34) |
| `BigDecimal.add(a, b, {options})` | Add two BigDecimals |
| `BigDecimal.subtract(a, b, {options})` | Subtract b from a |
| `BigDecimal.multiply(a, b, {options})` | Multiply two BigDecimals |
| `BigDecimal.divide(a, b, {options})` | Divide a by b |

| Prototype Methods | Description |
|-------------------|-------------|
| `bd.toString()` | Convert to string |
| `bd.toFixed(dp)` | Format with fixed decimal places |
| `bd.toPrecision(p)` | Format with specified precision |
| `bd.valueOf()` | Convert to primitive |

| Rounding Modes | Description |
|----------------|-------------|
| `ROUND_DOWN` | Toward zero |
| `ROUND_UP` | Away from zero |
| `ROUND_HALF_EVEN` | To nearest, ties to even (default) |
| `ROUND_HALF_UP` | To nearest, ties away from zero |

Sources: [doc/jsbignum.html:75-80]().

## Rounding Control

BigDecimal operations can be controlled with precision and rounding mode options:

```javascript
// Division with specific precision and rounding
const result = BigDecimal.divide(1d, 3d, {
    precision: 10,
    roundingMode: BigDecimal.ROUND_HALF_UP
});
// result = 0.3333333333d
```

The default precision is 34 digits, which is sufficient for most applications. Custom precision can be specified with options objects passed to arithmetic functions.

## BigDecimal vs Other Numeric Types

```mermaid
graph TD
    subgraph "Numeric Types Comparison"
        N["Number"]
        BI["BigInt"]
        BF["BigFloat"]
        BD["BigDecimal"]
    end

    N --> NP["`
    - 64-bit IEEE 754
    - Binary representation
    - Limited precision (53 bits)
    - Has rounding errors for decimals
    `"]

    BI --> BIP["`
    - Arbitrary precision
    - Integer only
    - No decimal part
    - Exact integer operations
    `"]

    BF --> BFP["`
    - Arbitrary precision
    - Binary representation
    - Can have rounding errors for decimals
    - IEEE 754-like semantics
    `"]

    BD --> BDP["`
    - Arbitrary precision
    - Decimal representation
    - Exact decimal representation
    - Controlled rounding
    `"]
```

Sources: [doc/jsbignum.html:70-80](). [README.md:71-72](). [README.md:745-747]().

## Use Cases for BigDecimal

BigDecimal is particularly useful for:

1. **Financial calculations** - Exact representation of monetary values
2. **Scientific computing** - When exact decimal results are required
3. **User input/output** - When displaying decimal numbers exactly as entered
4. **Decimal-sensitive applications** - Where binary floating-point rounding is problematic

## Math Mode and BigDecimal

In math mode (enabled with `"use math"` directive), BigDecimal becomes the default for decimal literals, simplifying code that requires precise decimal arithmetic:

```javascript
"use math";

// In math mode, these are automatically BigDecimal
const price = 19.99;  // BigDecimal
const tax = price * 0.08;  // Exact multiplication
const total = price + tax;  // Exact addition
```

This integration makes it easier to work with exact decimal arithmetic throughout your application.

Sources: [README.md:295-301](). [doc/jsbignum.html:81-87]().

## Performance Considerations

BigDecimal operations are more computationally expensive than native Number operations but provide exact results. For performance-critical code that doesn't require exact decimal representation, standard Number types may be more appropriate.

The implementation uses base 10 internally, which means operations like division and square root require more computational resources than their binary counterparts.

Sources: [libbf.c:91-92](). [README.md:745-747]().

---

# Page: Operator Overloading

# Operator Overloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [readme.txt](readme.txt)

</details>



This wiki page documents QuickJS's operator overloading system, which allows developers to override the behavior of JavaScript operators for custom objects. Operator overloading is one of QuickJS's mathematical extensions, which also include BigInt extensions (see [BigInt and BigFloat](#6.1)) and BigDecimal (see [BigDecimal](#6.2)). While the Math Mode (see [Math Mode](#6)) relies on operator overloading, you can use operator overloading independently from other mathematical extensions.

## Overview and Architecture

QuickJS implements operator overloading inspired by the TC39 proposal, but with several simplifications to make the implementation more straightforward. Unlike the TC39 proposal, operator overloading in QuickJS is always enabled (no `with operators from` syntax) and uses dynamic property lookup instead of static fields.

### Relationship to Other Mathematical Extensions

The following diagram shows how operator overloading relates to other mathematical extensions in QuickJS:

```mermaid
graph TD
    subgraph "Mathematical Extensions"
        OpOver["Operator Overloading"] 
        BigInt["BigInt Extensions"]
        BigFloat["BigFloat Type"]
        BigDecimal["BigDecimal Type"]
        MathMode["Math Mode"]
    end
    
    OpOver --- BigInt
    OpOver --- BigFloat
    OpOver --- BigDecimal
    
    MathMode -->|"relies on"| OpOver
    MathMode -->|"relies on"| BigFloat
```

Sources: [README.md:91-94](), [doc/jsbignum.html:90-109]()

## Implementation Mechanism

QuickJS implements operator overloading through a dynamic dispatch mechanism that looks for the `Symbol.operatorSet` property on objects. When an operator is applied to objects that have the same operator set, the implementation from that operator set is used instead of the default JavaScript behavior.

```mermaid
graph TD
    subgraph "Operator Overloading Implementation"
        SymbolOperatorSet["Symbol.operatorSet"] -->|"property lookup"| OperatorSet["Operator Set Object"]
        OperatorsCreate["Operators.create()"] -->|"creates"| OperatorSet
        OperatorSet -->|"contains"| OperatorImplementations["Operator Implementation Functions"]
        OperatorImplementations -->|"like"| Add["add(a, b)"]
        OperatorImplementations -->|"like"| Sub["sub(a, b)"]
        OperatorImplementations -->|"like"| Mul["mul(a, b)"]
    end
    
    subgraph "Operator Dispatch"
        Expression["a + b expression"] -->|"triggers"| DispatchLogic["Operator Dispatch Logic"]
        DispatchLogic -->|"looks up"| SymbolOperatorSet
        DispatchLogic -->|"calls"| Add
    end
```

Sources: [doc/jsbignum.html:110-132]()

## Differences from TC39 Proposal

QuickJS's implementation differs from the TC39 operator overloading proposal in several key ways:

| Feature | TC39 Proposal | QuickJS Implementation |
|---------|--------------|------------------------|
| Activation | Uses `with operators from` syntax | Always enabled |
| Operator set lookup | Static `[[OperatorSet]]` field | Dynamic `Symbol.operatorSet` property lookup |
| Creation | Complex mechanisms | Simple `Operators.create(...dictionaries)` |
| `[]` operator | Can be overloaded | Cannot be overloaded |
| Math mode integration | N/A | Special `Operators.updateBigIntOperators()` |

Sources: [doc/jsbignum.html:113-132]()

## Operator Dispatch Process

When an expression using an operator (like `a + b`) is evaluated, the following process takes place:

```mermaid
sequenceDiagram
    participant Expr as "Expression (a + b)"
    participant Dispatch as "Dispatch Logic"
    participant ObjA as "Object a"
    participant ObjB as "Object b"
    participant OpSet as "OperatorSet"
    
    Expr->>Dispatch: Evaluate
    Dispatch->>ObjA: Get Symbol.operatorSet
    ObjA-->>Dispatch: Return OperatorSet or undefined
    Dispatch->>ObjB: Get Symbol.operatorSet
    ObjB-->>Dispatch: Return OperatorSet or undefined
    
    alt "Same OperatorSet"
        Dispatch->>OpSet: Call add(a, b)
        OpSet-->>Expr: Return result
    else "Different OperatorSets or undefined"
        Dispatch-->>Expr: Use default operator behavior
    end
```

Sources: [doc/jsbignum.html:110-132]()

## Creating and Using Custom Operators

To use operator overloading in QuickJS, you need to:

1. Create an operator set using `Operators.create()`
2. Assign the operator set to objects via the `Symbol.operatorSet` property
3. The operator set will be used when objects with the same operator set interact through operators

### Example Setup

```javascript
// Create an operator set
const myOperators = Operators.create({
    '+': (a, b) => { /* custom addition logic */ },
    '-': (a, b) => { /* custom subtraction logic */ },
    '*': (a, b) => { /* custom multiplication logic */ },
    '/': (a, b) => { /* custom division logic */ }
});

// Create a class with custom operators
class MyClass {
    constructor(value) {
        this.value = value;
    }
}

// Assign the operator set to the prototype
MyClass.prototype[Symbol.operatorSet] = myOperators;
```

Sources: [doc/jsbignum.html:110-132]()

## Math Mode Integration

In math mode, BigInt division and power operators can be overloaded to provide different behaviors. For example, in math mode, the division operator can return a fraction instead of performing integer division.

```mermaid
graph TD
    OpOverload["Operator Overloading System"] --> StandardOps["Standard Operators (+,-,*,/,**)"]
    OpOverload --> MathExtension["Math Mode Extensions"]
    
    MathExtension --> DivOverload["Division (/) returns fraction"]
    MathExtension --> PowerOverload["Power (**) special behavior"]
    MathExtension --> XorOverload["^^ for XOR (^ becomes power)"]
    
    OpOverload --> OperatorsCreate["Operators.create()"]
    MathExtension --> UpdateBigInt["Operators.updateBigIntOperators()"]
    
    OperatorsCreate --> UserOperatorSets["Custom OperatorSet Objects"]
    UserOperatorSets --> SymbolOperatorSet["Symbol.operatorSet property"]
```

To customize BigInt operators in math mode, use `Operators.updateBigIntOperators()` with a dictionary of operator implementations.

Sources: [doc/jsbignum.html:129-131](), [doc/jsbignum.html:101-109]()

## Limitations

- The `[]` operator cannot be overloaded
- Operator overloading only works when both objects share the same operator set
- Unlike the TC39 proposal, there's no `with operators from` syntax to selectively enable operator overloading

Sources: [doc/jsbignum.html:128-129]()

## Use Cases

Operator overloading in QuickJS is primarily used in these scenarios:

1. Supporting mathematical extensions like BigFloat and BigDecimal
2. Implementing the Math mode functionality
3. Creating custom numeric types with natural operator syntax
4. Implementing vector/matrix mathematics with intuitive operators

Sources: [README.md:90-95](), [doc/jsbignum.html:90-109]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [bench.md](bench.md)
- [readme.txt](readme.txt)

</details>



The QuickJS build system is responsible for compiling, packaging, and installing the QuickJS JavaScript engine and its associated tools. This document covers the configuration options, build process, cross-compilation capabilities, and installation procedures for QuickJS. For information about embedding QuickJS in your applications, see [Embedding QuickJS](#7.3).

## Overview

QuickJS uses a GNU Make-based build system that supports multiple platforms, configurations, and optimization levels. The build system generates the core interpreter (`qjs`), compiler (`qjsc`), calculator (`qjscalc`), and library files (`libquickjs.a`).

```mermaid
graph TD
    Start["Build Process"] --> Config["Configure Build Options"]
    Config --> Compile["Compile Source Files"]
    Compile --> Link["Link Executables/Libraries"]
    Link --> Install["Install (Optional)"]
    
    subgraph "Configuration Options"
        Platform["Platform Options"]
        Optimization["Optimization Options"]
        Features["Feature Options"]
        Debug["Debug Options"]
    end
    
    Config --> Platform
    Config --> Optimization
    Config --> Features
    Config --> Debug
    
    subgraph "Build Artifacts"
        QJS["qjs interpreter"]
        QJSC["qjsc compiler"]
        QJSCALC["qjscalc calculator"]
        LIB["libquickjs.a"]
    end
    
    Link --> QJS
    Link --> QJSC
    Link --> QJSCALC
    Link --> LIB
```

Sources: [Makefile:1-50](), [README.md:103-111]()

## Configuration Options

The build system provides numerous configuration options that can be enabled by editing the Makefile directly or by setting environment variables. The following table lists the main configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| CONFIG_DARWIN | Auto-detected | Enabled for macOS builds |
| CONFIG_WIN32 | Disabled | Windows cross-compilation support |
| CONFIG_LTO | Enabled | Link Time Optimization for smaller/faster executables |
| CONFIG_WERROR | Disabled | Treat warnings as errors |
| CONFIG_M32 | Disabled | Force 32-bit build for some utilities |
| CONFIG_COSMO | Disabled | Cosmopolitan build support |
| CONFIG_PROFILE | Disabled | Enable gprof profiler |
| CONFIG_ASAN | Disabled | Enable Address Sanitizer |
| CONFIG_BIGNUM | Enabled | Include BigFloat/BigDecimal, math mode, faster large integers |
| PREFIX | /usr/local | Installation directory prefix |

### Compiler Selection

The build system automatically selects the appropriate compiler based on the platform and configuration:

```mermaid
flowchart TD
    start["Compiler Selection"]
    clang{"CONFIG_CLANG?"}
    cosmo{"CONFIG_COSMO?"}
    gcc["Use GCC"]
    
    start --> clang
    clang -- Yes --> useClang["Use Clang"]
    clang -- No --> cosmo
    cosmo -- Yes --> useCosmo["Use Cosmocc"]
    cosmo -- No --> gcc
    
    subgraph "Compiler Flags"
        common["Common Flags:
        -g -Wall -fwrapv"]
        opt["Optimization Flags:
        -O0 (Debug)
        -Os (Small)
        -O2 (Default)"]
        lto{"CONFIG_LTO?"}
        ltoFlags["LTO Flags:
        -flto"]
    end
    
    useClang --> common
    useCosmo --> common
    gcc --> common
    common --> opt
    opt --> lto
    lto -- Yes --> ltoFlags
```

Sources: [Makefile:69-108]()

## Build Targets

The QuickJS build system provides several main targets:

### Core Targets

- `all`: Builds all main executables and libraries
- `qjs`: Command-line interpreter (REPL)
- `qjsc`: JavaScript compiler
- `qjscalc`: Calculator application
- `libquickjs.a`: Static library
- `clean`: Removes all build artifacts

### Special Targets

- `test`: Runs the built-in test suite
- `bench-v8`: Runs the V8 benchmark suite
- `build_doc`: Builds the documentation
- `install`: Installs QuickJS to the system

Sources: [Makefile:157-169](), [Makefile:397-435]()

## Building QuickJS

### Basic Build

To build QuickJS with the default configuration:

1. Clone or download the QuickJS repository
2. Run `make` in the repository root directory

This will build the main executables (`qjs`, `qjsc`) and libraries.

### Customizing the Build

To customize the build, edit the Makefile and uncomment or modify the desired configuration options at the top of the file, then run `make`.

For example, to enable Windows cross-compilation:

1. Uncomment `#CONFIG_WIN32=y` in the Makefile
2. Run `make`

### Library Variants

The build system creates different library variants depending on the configuration:

1. `libquickjs.a`: Standard library (or non-LTO version when LTO is enabled)
2. `libquickjs.lto.a`: LTO-optimized library (when CONFIG_LTO is enabled)

These libraries can be linked into your applications that embed QuickJS.

Sources: [Makefile:249-255]()

## Cross-Compilation

QuickJS supports cross-compilation for different platforms, particularly Windows.

### Windows Cross-Compilation

To cross-compile QuickJS for Windows from a Linux host:

1. Ensure you have the MinGW cross-compiler installed
2. Uncomment `#CONFIG_WIN32=y` in the Makefile
3. Run `make`

The build system will use the appropriate cross-compiler prefix (`i686-w64-mingw32-` for 32-bit or `x86_64-w64-mingw32-` for 64-bit) and generate Windows executables with `.exe` extensions.

```mermaid
flowchart TD
    start["Cross-Compilation"]
    win32{"CONFIG_WIN32?"}
    m32{"CONFIG_M32?"}
    
    start --> win32
    win32 -- No --> native["Native Build"]
    win32 -- Yes --> m32
    
    m32 -- Yes --> win32_32["Use i686-w64-mingw32- prefix"]
    m32 -- No --> win32_64["Use x86_64-w64-mingw32- prefix"]
    
    win32_32 --> windows["Windows Build"]
    win32_64 --> windows
    
    windows --> qjsExe["qjs.exe"]
    windows --> qjscExe["qjsc.exe"]
    windows --> libWin["libquickjs.a for Windows"]
```

Sources: [Makefile:56-67]()

### Cross-Compilation Special Handling

When cross-compiling, the build system needs to generate a `qjsc` compiler that runs on the host system to compile JavaScript code during the build process. The build system handles this by building a host-specific version (`host-qjsc`) alongside the target version.

Sources: [Makefile:158-165](), [Makefile:217-222]()

## Feature Configuration

QuickJS allows disabling specific JavaScript features to reduce the executable size. These options are especially useful when compiling JavaScript to standalone executables with `qjsc`.

### Available Feature Flags

- `-fno-eval`: Remove support for the `eval()` function
- `-fno-string-normalize`: Remove string normalization
- `-fno-regexp`: Remove regular expression support
- `-fno-json`: Remove JSON support
- `-fno-proxy`: Remove Proxy object support
- `-fno-map`: Remove Map/Set support
- `-fno-typedarray`: Remove TypedArray support
- `-fno-promise`: Remove Promise support

Example of feature configuration for minimal size (used in the hello example):

```
HELLO_OPTS=-fno-string-normalize -fno-map -fno-promise -fno-typedarray \
           -fno-typedarray -fno-regexp -fno-json -fno-eval -fno-proxy \
           -fno-date -fno-module-loader -fno-bigint
```

Sources: [Makefile:338-340](), [Makefile:230-232]()

## Installation

To install QuickJS on your system:

1. Build QuickJS with `make`
2. Run `sudo make install` to install to the default location (`/usr/local`)

To change the installation directory, set the `PREFIX` environment variable:

```
PREFIX=/opt/quickjs make install
```

### Installation Structure

The installation creates the following directory structure:

```
$PREFIX/
├── bin/
│   ├── qjs           # Interpreter
│   ├── qjsc          # Compiler
│   └── qjscalc       # Calculator (symlink to qjs)
├── include/quickjs/
│   ├── quickjs.h     # Main QuickJS header
│   └── quickjs-libc.h # Libc integration header
└── lib/quickjs/
    ├── libquickjs.a       # Standard library
    └── libquickjs.lto.a   # LTO library (if CONFIG_LTO enabled)
```

Sources: [Makefile:320-331]()

## Examples and Testing

The build system includes several examples that demonstrate how to use QuickJS, including:

1. Static compilation of JavaScript to C code and then to executables
2. Using modules
3. Creating and using native C modules

### Building and Running Examples

To build the examples:

```
make examples/hello
make examples/hello_module
make examples/test_fib
```

The build system also provides comprehensive testing capabilities:

- `make test`: Run basic tests
- `make test2`: Run Test262 conformance tests
- `make microbench`: Run microbenchmarks

Sources: [Makefile:336-371](), [Makefile:397-435]()

## Relationship to Other Components

The build system interacts with various components of the QuickJS engine:

```mermaid
flowchart TD
    build["Build System"]
    
    subgraph "Core Components"
        core["JS Core"]
        libc["QuickJS LibC"]
        unicode["Unicode Library"]
        regexp["RegExp Engine"]
        bf["BigNum Library"]
    end
    
    subgraph "Tools & Executables"
        qjs["qjs Interpreter"]
        qjsc["qjsc Compiler"]
        qjscalc["qjscalc Calculator"]
    end
    
    subgraph "Libraries & Modules"
        libquickjs["libquickjs.a"]
        modules["Native Modules"]
    end
    
    build --> core
    build --> libc
    build --> unicode
    build --> regexp
    build --> bf
    
    build --> qjs
    build --> qjsc
    build --> qjscalc
    
    build --> libquickjs
    build --> modules
    
    core --> libquickjs
    libc --> libquickjs
    unicode --> libquickjs
    regexp --> libquickjs
    bf --> libquickjs
    
    libquickjs --> qjs
    libquickjs --> qjsc
    libquickjs --> qjscalc
```

Sources: [Makefile:190-196]()

## Conclusion

The QuickJS build system provides a flexible and powerful way to build, configure, and install the QuickJS JavaScript engine. By understanding the various configuration options and build targets, users can customize QuickJS to meet their specific needs, from minimal embedded systems to full-featured development environments.

For more detailed information about specific aspects of QuickJS, refer to the following related pages:

- [Compilation Options](#7.1) for more details on specific compiler flags and optimizations
- [Cross-compilation](#7.2) for advanced cross-compilation scenarios
- [Embedding QuickJS](#7.3) for information on integrating QuickJS into your own applications

---

# Page: Compilation Options

# Compilation Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO](TODO)
- [bench.md](bench.md)
- [readme.txt](readme.txt)

</details>



This document details the various compilation options and configurations available for the QuickJS JavaScript engine. These options allow you to customize the build process to suit your specific requirements, from optimizing binary size to enabling or disabling specific JavaScript features. For information about cross-compilation for different platforms, see [Cross-compilation](#7.2). For details on embedding QuickJS in other applications, see [Embedding QuickJS](#7.3).

## Overview of Build System

QuickJS uses a Makefile-based build system that provides extensive customization options. The build process can be configured by editing options at the top of the Makefile or by setting environment variables when invoking make.

```mermaid
flowchart TD
    A["Makefile Configuration"] --> B["Configure Options"]
    B --> C["Platform Options"]
    B --> D["Optimization Options"]
    B --> E["Feature Toggles"]
    B --> F["Compiler Selection"]
    
    C --> G["Build Process"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Compiled Binaries"]
    H --> I["qjs Interpreter"]
    H --> J["qjsc Compiler"]
    H --> K["QuickJS Libraries"]
```

Sources: [Makefile:25-47]()

## Platform-Specific Options

QuickJS can be compiled for different platforms by enabling specific configuration options.

| Option | Description | Default |
|--------|-------------|---------|
| `CONFIG_DARWIN` | Build for macOS | Auto-detected |
| `CONFIG_WIN32` | Cross-compile for Windows from Linux | Disabled |
| `CONFIG_M32` | Force 32-bit build for some utilities | Disabled |
| `CONFIG_COSMO` | Cosmopolitan build | Disabled |

When `CONFIG_DARWIN` is enabled, the build system automatically uses Clang instead of GCC and the default AR tool.

For Windows cross-compilation, you need to set the appropriate cross-compiler prefix:

```
CONFIG_WIN32=y
CROSS_PREFIX=x86_64-w64-mingw32-
```

Sources: [Makefile:25-37](), [Makefile:57-67]()

## Optimization Options

QuickJS offers several optimization options that affect binary size and performance.

```mermaid
flowchart TD
    A["Optimization Options"] --> B["CONFIG_LTO"]
    A --> C["CONFIG_PROFILE"]
    A --> D["CONFIG_ASAN"]
    
    B["CONFIG_LTO\n(Link Time Optimization)"] --> E["Smaller Executables"]
    B --> F["Better Performance"]
    B --> G["Slower Build"]
    
    C["CONFIG_PROFILE\n(gprof Profiling)"] --> H["Performance Analysis"]
    
    D["CONFIG_ASAN\n(Address Sanitizer)"] --> I["Memory Error Detection"]
```

| Option | Description | Impact |
|--------|-------------|--------|
| `CONFIG_LTO` | Enable link time optimization | Smaller and faster executables, but slower build time |
| `CONFIG_PROFILE` | Use gprof profiler | Adds profiling information for performance analysis |
| `CONFIG_ASAN` | Use address sanitizer | Helps detect memory errors during development |

The build system defines different sets of compilation flags:

- `CFLAGS_DEBUG`: Optimization level 0 (`-O0`), good for debugging
- `CFLAGS_SMALL`: Size optimization (`-Os`), for smaller binaries
- `CFLAGS_OPT`: Performance optimization (`-O2`), for better runtime performance

Sources: [Makefile:31-45](), [Makefile:123-144]()

## Feature Configuration

One of the key capabilities of QuickJS is the ability to selectively enable or disable JavaScript features to customize the engine for your specific needs.

### Math Extensions

The `CONFIG_BIGNUM` option enables support for arbitrary precision arithmetic:

```
CONFIG_BIGNUM=y
```

When enabled, this option adds support for:
- BigInt: Arbitrary precision integers
- BigFloat: Arbitrary precision floating-point numbers
- BigDecimal: Arbitrary precision decimal numbers
- Operator overloading

This option increases the binary size but is required for the `qjscalc` calculator application.

Sources: [Makefile:47](), [README.md:70-92]()

### Feature Disabling Flags

The QuickJS compiler (`qjsc`) allows selective disabling of JavaScript features to reduce the size of compiled executables. These flags can be particularly useful for embedded systems or when certain features are not needed.

| Flag | Description | Impact |
|------|-------------|--------|
| `-fno-eval` | Disable `eval()` and `new Function()` | Smaller code, can't evaluate strings as code |
| `-fno-string-normalize` | Disable string normalization | Smaller code, Unicode normalization unsupported |
| `-fno-regexp` | Disable regular expressions | Significantly smaller code, no RegExp support |
| `-fno-json` | Disable JSON parser | Smaller code, no JSON.parse support |
| `-fno-proxy` | Disable Proxy objects | Smaller code, no Proxy support |
| `-fno-map` | Disable Map/Set objects | Smaller code, no Map/Set support |
| `-fno-typedarray` | Disable TypedArray | Smaller code, no TypedArray support |
| `-fno-promise` | Disable Promise | Smaller code, no Promise support |

These flags are used in the Makefile for examples like the `hello` application:

```
HELLO_OPTS=-fno-string-normalize -fno-map -fno-promise -fno-typedarray \
           -fno-typedarray -fno-regexp -fno-json -fno-eval -fno-proxy \
           -fno-date -fno-module-loader -fno-bigint
```

Sources: [Makefile:230-232](), [Makefile:338-340](), [README.md:225-232]()

## Compiler Selection and Flags

QuickJS supports building with different compilers, primarily GCC and Clang. The compiler selection affects the build process and the resulting binaries.

```mermaid
flowchart TD
    A["Compiler Selection"] --> B["CONFIG_CLANG"]
    A --> C["Default (GCC)"]
    A --> D["CONFIG_COSMO"]
    
    B --> E["clang Compiler\nWarning Flags"]
    C --> F["gcc Compiler\nWarning Flags"]
    D --> G["cosmocc Compiler\nMinimal Flags"]
    
    E --> H["Build Process"]
    F --> H
    G --> H
    
    H --> I["QuickJS Binaries"]
```

The build system sets appropriate compiler flags based on the selected compiler:

- For Clang: `-Wextra`, `-Wno-sign-compare`, `-Wno-missing-field-initializers`, etc.
- For GCC: `-Wno-array-bounds`, `-Wno-format-truncation`, etc.
- Common flags: `-fwrapv` to ensure expected behavior for signed overflows

When `CONFIG_WERROR` is enabled, warnings are treated as errors, which is useful during development to maintain code quality.

Sources: [Makefile:69-108](), [Makefile:111-113]()

## QJSC Compiler Options

The QuickJS compiler (`qjsc`) has several options for generating code from JavaScript files.

| Option | Description |
|--------|-------------|
| `-c` | Only output C file with bytecode, don't generate executable |
| `-e` | Output C file with `main()` and bytecode |
| `-o output` | Set output filename (default is out.c or a.out) |
| `-N cname` | Set C name for generated data |
| `-m` | Compile as JavaScript module (default for .mjs extension) |
| `-M module_name[,cname]` | Add initialization code for external C module |
| `-x` | Byte-swap output (for cross-compilation) |
| `-flto` | Enable link-time optimization |
| `-fno-[feature]` | Disable specific language features |

Sources: [README.md:192-232]()

## Installation Options

The installation directory can be configured using the `PREFIX` variable (default is `/usr/local`):

```
make PREFIX=/usr install
```

When running `make install`, QuickJS installs:
- Executables (`qjs`, `qjsc`) in `$(PREFIX)/bin`
- Libraries (`libquickjs.a`, `libquickjs.lto.a` if LTO is enabled) in `$(PREFIX)/lib/quickjs`
- Header files (`quickjs.h`, `quickjs-libc.h`) in `$(PREFIX)/include/quickjs`

Sources: [Makefile:40](), [Makefile:320-331]()

## Common Build Configurations

Here are some common build configurations for different use cases:

### Minimal Size Build

For embedded systems or situations where binary size is critical:

```
CONFIG_LTO=y
make CFLAGS_OPT="-Os -flto" qjs
```

The QuickJS compiler can then be used with feature-disabling flags:

```
./qjsc -fno-eval -fno-regexp -fno-json -fno-proxy -fno-map -o myapp app.js
```

### Debug Build

For development and debugging:

```
CONFIG_LTO= CONFIG_WERROR=y CONFIG_ASAN=y
make CFLAGS="-O0 -g3 -fsanitize=address"
```

### High-Performance Build

For optimal runtime performance:

```
CONFIG_LTO=y
make CFLAGS_OPT="-O3 -flto"
```

### Mathematical Extensions Build

To enable BigInt, BigFloat, and other mathematical extensions:

```
CONFIG_BIGNUM=y
make
```

This will build both `qjs` and `qjsbn` executables, with the latter including mathematical extensions.

Sources: [Makefile:25-47](), [README.md:130-143]()

## Cross-Platform Development Notes

When developing for multiple platforms, be aware of the following:

1. For Windows builds:
   - The `CONFIG_WIN32` option must be enabled
   - `CROSS_PREFIX` should be set to the appropriate cross-compiler prefix
   - Windows-specific defines are added automatically

2. For 32-bit builds:
   - Enable `CONFIG_M32` to build 32-bit versions of utilities
   - The build system will generate both 64-bit and 32-bit executables

3. For macOS builds:
   - `CONFIG_DARWIN` is auto-detected when running on macOS
   - Clang is used as the compiler instead of GCC

Sources: [Makefile:25-37](), [Makefile:57-67](), [Makefile:119-120]()

## Relationship to Runtime Features

The compilation options directly affect which features are available at runtime. The following diagram illustrates this relationship:

```mermaid
graph TD
    subgraph "Compilation Options"
        A["CONFIG_BIGNUM"]
        B["Feature Disabling Flags\n(-fno-*)"]
        C["CONFIG_LTO"]
    end
    
    subgraph "Runtime Features"
        D["BigInt/BigFloat Support"]
        E["Regular Expressions"]
        F["eval() Function"]
        G["JSON Parser"]
        H["Proxy Objects"]
        I["Type System Features"]
        J["Performance"]
    end
    
    A -->|"Enables"| D
    B -->|"Disables"| E
    B -->|"Disables"| F
    B -->|"Disables"| G
    B -->|"Disables"| H
    B -->|"Reduces"| I
    C -->|"Improves"| J
```

Understanding this relationship helps in making informed decisions about which compilation options to use based on your specific requirements.

Sources: [Makefile:47](), [Makefile:230-232](), [README.md:225-232]()

## Advanced Usage

### Custom Memory Allocation

While not directly a compilation option, QuickJS supports custom memory allocation through its API. When embedding QuickJS, you can use `JS_NewRuntime2()` to provide custom memory allocation functions, and `JS_SetMemoryLimit()` to set a global memory allocation limit.

### Execution Controls

QuickJS allows setting execution timeouts and interrupt handlers through its API. These can be useful when embedding QuickJS in applications where you need to limit script execution time.

Sources: [README.md:638-649]()

---

# Page: Cross-compilation

# Cross-compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [bench.md](bench.md)
- [readme.txt](readme.txt)

</details>



This document explains how to cross-compile QuickJS for different target platforms and architectures. Cross-compilation allows you to build QuickJS on one system (the host) to run on a different system (the target), which is essential for embedded systems development, creating Windows binaries from Linux, or building 32-bit versions on 64-bit systems.

For information on general compilation options, see [Compilation Options](#7.1). For embedding QuickJS in other applications, see [Embedding QuickJS](#7.3).

## Overview of Cross-compilation in QuickJS

QuickJS supports cross-compilation through configuration options in its Makefile. The build system is designed to handle several cross-compilation scenarios, including Windows builds from Linux hosts and 32-bit builds on 64-bit systems.

### Cross-compilation Process

The diagram below illustrates the QuickJS cross-compilation process:

```mermaid
flowchart TD
    subgraph "Host System"
        HS["Host Source Files"]
        HC["Host Compiler"]
        HQC["Host qjsc Compiler"]
    end
    
    subgraph "Cross-compilation Toolchain"
        CROSS["Cross Compiler (CROSS_PREFIX)"]
        DEFINES["Target-specific Defines"]
    end
    
    subgraph "Target Binaries"
        TQC["Target qjsc"]
        TQJ["Target qjs"]
        TLIB["Target libquickjs.a"]
    end
    
    HS --> HC
    HC --> HQC
    HQC --"Compiles JS to C"--> TQC
    CROSS --"Compiles C to target binaries"--> TQC
    CROSS --> TQJ
    CROSS --> TLIB
```

Sources: [Makefile:157-222]()

## Configuration for Cross-compilation

Cross-compilation is configured through several options in the Makefile.

### Key Configuration Options

```
# Windows cross compilation from Linux
#CONFIG_WIN32=y
# force 32 bit build for some utilities
#CONFIG_M32=y
# cosmopolitan build
#CONFIG_COSMO=y
```

To enable any of these options, uncomment the respective line in the Makefile or set the variable when invoking make.

Sources: [Makefile:25-37]()

### Cross-compiler Toolchain Setup

The Makefile determines the appropriate cross-compiler prefix based on configuration options:

```mermaid
flowchart TD
    START["Cross-compilation Configuration"] 
    WIN{"CONFIG_WIN32?"}
    BIT32{"CONFIG_M32?"}
    WIN32["CROSS_PREFIX=i686-w64-mingw32-\nEXE=.exe"]
    WIN64["CROSS_PREFIX=x86_64-w64-mingw32-\nEXE=.exe"]
    NATIVE["CROSS_PREFIX=\nEXE="]
    
    START --> WIN
    WIN -->|"Yes"| BIT32
    WIN -->|"No"| NATIVE
    BIT32 -->|"Yes"| WIN32
    BIT32 -->|"No"| WIN64
```

Sources: [Makefile:57-67]()

## Cross-compiling for Windows

QuickJS supports building Windows executables from a Linux host using the MinGW cross-compiler toolchain.

### Required Tools

Before cross-compiling for Windows, install the MinGW toolchain:

```
# For 64-bit Windows targets
sudo apt-get install mingw-w64

# For 32-bit Windows targets
sudo apt-get install gcc-mingw-w64-i686
```

### Building Windows Binaries

To build Windows binaries:

1. Edit the Makefile to uncomment:
   ```
   CONFIG_WIN32=y
   ```
   
2. For 32-bit Windows targets, also uncomment:
   ```
   CONFIG_M32=y
   ```
   
3. Run the build:
   ```
   make clean
   make
   ```

This produces Windows executables with `.exe` extension that can run on Windows systems.

### Windows-specific Considerations

- The build system automatically adds the `.exe` extension to executables
- Windows-specific defines are added: `__USE_MINGW_ANSI_STDIO` for standard snprintf behavior
- For 32-bit Windows builds, the cross-compiler prefix is set to `i686-w64-mingw32-`
- For 64-bit Windows builds, the cross-compiler prefix is set to `x86_64-w64-mingw32-`

Sources: [Makefile:57-67](), [Makefile:118-120](), [Makefile:145-149]()

## Building 32-bit Binaries

QuickJS supports building 32-bit binaries on 64-bit systems using the `CONFIG_M32=y` option.

### Configuration and Build

1. Edit the Makefile to uncomment:
   ```
   CONFIG_M32=y
   ```
   
2. Build:
   ```
   make clean
   make
   ```

This produces:
- `qjs32`: 32-bit version of the qjs interpreter
- `qjs32_s`: Size-optimized 32-bit version of the qjs interpreter

### Compiler and Linker Flags

When building 32-bit binaries, the Makefile adds the `-m32` flag to compiler and linker commands:

| Target | Compilation Flags |
|--------|-------------------|
| qjs32 | $(CC) -m32 $(LDFLAGS) $(LDEXPORT) |
| qjs32_s | $(CC) -m32 $(LDFLAGS) -Os |

Sources: [Makefile:233-238](), [Makefile:294-298]()

## Special Handling for qjsc Compiler

When cross-compiling, QuickJS builds a host-native version of the qjsc compiler first, which is then used to generate C code from JavaScript for the target platform.

```mermaid
flowchart LR
    subgraph "Host Build Process"
        HC["Host Compiler"] --> HQJSC["host-qjsc"]
    end
    
    subgraph "Target Build Process"
        HQJSC --"Generates C from JS"--> JSC["JavaScript to C"]
        CROSS["Cross Compiler"] --"Compiles"--> JSC
        CROSS --> TQJS["Target qjs"]
        CROSS --> TQJSC["Target qjsc"]
    end
```

The Makefile differentiates between host and target builds:

```
ifneq ($(CROSS_PREFIX),)
QJSC_CC=gcc
QJSC=./host-qjsc
PROGS+=$(QJSC)
else
QJSC_CC=$(CC)
QJSC=./qjsc$(EXE)
endif
```

Different compiler definitions are used for host vs. target qjsc:

```
QJSC_DEFINES:=-DCONFIG_CC=\"$(QJSC_CC)\" -DCONFIG_PREFIX=\"$(PREFIX)\"
QJSC_HOST_DEFINES:=-DCONFIG_CC=\"$(HOST_CC)\" -DCONFIG_PREFIX=\"$(PREFIX)\"
```

Sources: [Makefile:157-165](), [Makefile:216-231]()

## Platform-specific Considerations

### Darwin (macOS)

For macOS (Darwin) builds, the Makefile automatically sets:
- `CONFIG_DARWIN=y`
- Uses clang instead of gcc
- Uses the default ar tool

### Cosmopolitan

[Cosmopolitan](https://github.com/jart/cosmopolitan) builds create executables that can run on multiple platforms:
- Set with `CONFIG_COSMO=y`
- Uses `cosmocc` compiler and `cosmoar` for archiving
- Disables LTO (Link Time Optimization)

### Byte Order Considerations

When cross-compiling for platforms with different endianness, use the `-x` option with qjsc:

```
./qjsc -x -o output.c input.js
```

This enables byte-swapping in the output.

Sources: [Makefile:25-37](), [Makefile:51-55](), [Makefile:90-97](), [Makefile:222-223]()

## Testing Cross-compiled Binaries

QuickJS includes test targets for cross-compiled binaries:

```
ifdef CONFIG_M32
test: qjs32
	./qjs32 tests/test_closure.js
	./qjs32 tests/test_language.js
	./qjs32 tests/test_builtin.js
	./qjs32 tests/test_loop.js
	./qjs32 tests/test_std.js
	./qjs32 tests/test_worker.js
```

For thorough testing of cross-compiled binaries, use:

```
make testall-32    # Tests 32-bit binaries
make testall       # Tests native binaries
make testall-complete  # Tests both native and 32-bit binaries
```

Sources: [Makefile:401-479]()

## Troubleshooting

### Missing Cross-compiler

If you see errors like:
```
error: i686-w64-mingw32-gcc: command not found
```

Ensure you have the MinGW cross-compiler installed:
```
sudo apt-get install mingw-w64
```

### Executable Size Issues

If cross-compiled executables are too large, consider disabling unused JavaScript features:

```
./qjsc -fno-eval -fno-string-normalize -fno-map -fno-promise -o output.c input.js
```

This reduces the size of the generated code by excluding unused features.

Sources: [Makefile:229-233](), [Makefile:338-340]()

## Summary

QuickJS provides flexible cross-compilation capabilities through its Makefile system. By setting the appropriate configuration options, you can build QuickJS for various target platforms, including Windows and 32-bit systems, from different host environments.

The key to successful cross-compilation is understanding the relationship between the host compiler (for building tools needed during compilation) and the cross-compiler (for building the final target binaries).

Sources: [Makefile](), [README.md:105-111]()

---

# Page: Embedding QuickJS

# Embedding QuickJS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [examples/test_fib.js](examples/test_fib.js)
- [examples/test_point.js](examples/test_point.js)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



This page explains how to integrate the QuickJS JavaScript engine into your C/C++ applications. It covers the core API, initialization process, JavaScript evaluation, memory management, and exposing C functions and objects to the JavaScript environment.

For information about using the standalone QuickJS command-line tools, see [Command-line Tools](#4). For details on compiling QuickJS itself, see [Build System](#7).

## Table of Contents

- [Core Embedding Architecture](#core-embedding-architecture)
- [Basic Embedding Workflow](#basic-embedding-workflow)
- [Memory Management](#memory-management)
- [Error Handling](#error-handling)
- [Exposing C Functions to JavaScript](#exposing-c-functions-to-javascript)
- [Defining Custom JavaScript Classes](#defining-custom-javascript-classes)
- [Module System Integration](#module-system-integration)
- [Advanced Configuration](#advanced-configuration)

## Core Embedding Architecture

QuickJS is designed for easy embedding with a straightforward C API defined in `quickjs.h`. The architecture revolves around three fundamental structures:

- **JSRuntime**: The JavaScript runtime environment containing the object heap and garbage collector
- **JSContext**: A JavaScript execution context with its own global object and built-in objects
- **JSValue**: Representation of JavaScript values with reference counting for memory management

```mermaid
graph TD
    subgraph "Host Application"
        A["Host Code"]
        B["QuickJS API Calls"]
    end
    
    subgraph "QuickJS Engine"
        C["JSRuntime"]
        D["JSContext"]
        E["JSValue Objects"]
        F["Memory Manager"]
        G["Bytecode Interpreter"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> G
    D --> E
    G --> E
```

A single `JSRuntime` can have multiple `JSContext` instances, which is useful for isolating different scripts while sharing the same memory space. Values can be passed between contexts within the same runtime, but not between different runtimes.

Sources: [quickjs.h:48-64](), [README.md:596-599]()

## Basic Embedding Workflow

### Initialization

The typical embedding process begins with creating a runtime and context:

```mermaid
sequenceDiagram
    participant "Host Application" as Host
    participant "QuickJS Engine" as QJS
    
    Host->>QJS: JS_NewRuntime()
    QJS-->>Host: JSRuntime*
    Host->>QJS: JS_NewContext(runtime)
    QJS-->>Host: JSContext*
    Host->>QJS: JS_SetContextOpaque(ctx, user_data)
    Host->>QJS: Add required intrinsics/modules
    Note over Host,QJS: Runtime ready for script execution
```

A minimal initialization example:

1. Create a runtime
2. Create a context
3. Add intrinsic objects as needed

Depending on your needs, you can add specific JavaScript intrinsics to minimize memory usage. Without adding any intrinsics, the context will be minimal. For a standard-compliant environment, add all intrinsics.

Sources: [quickjs.h:334-345](), [quickjs.h:353-358](), [quickjs.h:365-382]()

### Script Evaluation

After initialization, you can evaluate JavaScript code using `JS_Eval()` or other execution functions:

```mermaid
flowchart TD
    A["Initialize QuickJS"] --> B["Prepare JS code string"]
    B --> C["Call JS_Eval()"]
    C --> D{"Check for exception"}
    D -->|"Exception"| E["Handle error (JS_GetException)"]
    D -->|"Success"| F["Process result (JSValue)"]
    F --> G["Free result (JS_FreeValue)"]
    E --> G
```

The `JS_Eval()` function accepts flags to control the evaluation mode (module vs. script), strictness, compilation-only mode, etc.

Sources: [quickjs.h:295-312](), [quickjs.h:784-789](), [README.md:615-622]()

### Cleanup

Proper cleanup is essential to avoid memory leaks:

1. Free any JSValue objects you've created
2. Free the context
3. Free the runtime

```mermaid
sequenceDiagram
    participant "Host Application" as Host
    participant "QuickJS Engine" as QJS
    
    Host->>QJS: JS_FreeValue(ctx, value)
    Host->>QJS: JS_FreeContext(ctx)
    Host->>QJS: JS_FreeRuntime(runtime)
    Note over Host,QJS: All resources released
```

Sources: [quickjs.h:354-355](), [quickjs.h:646-654](), [quickjs.h:345-346]()

## Memory Management

QuickJS uses reference counting for memory management with cycle detection for handling circular references. Understanding how to properly manage JSValue objects is crucial for embedding:

### Reference Counting

Every JSValue object with a reference count (objects, strings, etc.) needs to be properly managed:

- When you receive a JSValue from most API functions, you own a reference to it
- Use `JS_DupValue()` to create a new reference (increases ref count)
- Use `JS_FreeValue()` to release a reference (decreases ref count)
- When the reference count reaches zero, the value is freed

```mermaid
stateDiagram-v2
    [*] --> "New JSValue" : JS_NewXXX()
    "New JSValue" --> "Ref Count++" : JS_DupValue()
    "New JSValue" --> "Ref Count--" : JS_FreeValue()
    "Ref Count++" --> "Ref Count++" : JS_DupValue()
    "Ref Count++" --> "Ref Count--" : JS_FreeValue()
    "Ref Count--" --> "Ref Count++" : JS_DupValue()
    "Ref Count--" --> "Ref Count--" : JS_FreeValue()
    "Ref Count--" --> [*] : "When count = 0"
```

### Custom Memory Allocation

You can customize memory allocation by providing custom allocator functions when creating a runtime:

- Use `JS_NewRuntime2()` with custom `JSMallocFunctions`
- Set memory limits with `JS_SetMemoryLimit()`
- Set GC threshold with `JS_SetGCThreshold()`

Sources: [quickjs.h:318-330](), [quickjs.h:334-344](), [quickjs.h:645-664](), [quickjs.h:387-400](), [README.md:638-642]()

## Error Handling

Proper error handling is essential when embedding QuickJS. Most API functions can return exceptions that need to be checked:

1. Check for exceptions using `JS_IsException(val)`
2. If an exception occurred, retrieve it with `JS_GetException(ctx)`
3. Process the exception (convert to string, check properties, etc.)

```mermaid
flowchart TD
    A["Call QuickJS API function"] --> B["Check return value"]
    B --> C{"Is exception?"}
    C -->|"Yes"| D["Get exception with JS_GetException()"]
    C -->|"No"| E["Process normal result"]
    D --> F["Handle exception in host code"]
    F --> G["Reset or propagate exception"]
```

QuickJS provides helper functions for throwing common exceptions from C code:
- `JS_ThrowSyntaxError()`
- `JS_ThrowTypeError()`
- `JS_ThrowReferenceError()`
- `JS_ThrowRangeError()`
- `JS_ThrowInternalError()`

Sources: [quickjs.h:633-643](), [quickjs.h:608-611](), [README.md:612-614]()

## Exposing C Functions to JavaScript

One of the main purposes of embedding QuickJS is to expose host functionality to JavaScript code. This can be done by creating and registering C functions:

### Function Types

QuickJS supports three types of C function callbacks:

1. `JSCFunction`: Standard callback with fixed parameters
2. `JSCFunctionMagic`: Includes an additional integer parameter for function variants
3. `JSCFunctionData`: Includes additional data values and magic integer

### Registering Functions

You can register functions as global functions or as object methods:

```mermaid
flowchart TD
    A["Define C function"] --> B["Create JSValue for function using JS_NewCFunction()"]
    B --> C{"Add as global or method?"}
    C -->|"Global"| D["Set as property of global object"]
    C -->|"Method"| E["Set as property of target object"]
    D --> F["Function accessible from JS"]
    E --> F
```

Example workflow:

1. Define your C function with the right signature
2. Create a function object with `JS_NewCFunction()`
3. Add the function to the global object or another object

Sources: [quickjs.h:314-316](), [README.md:605-610]()

## Defining Custom JavaScript Classes

QuickJS allows you to define custom JavaScript classes backed by C data structures:

```mermaid
flowchart TD
    A["Define JSClassDef"] --> B["Register class with JS_NewClass()"]
    B --> C["Create prototype object"]
    C --> D["Set prototype with JS_SetClassProto()"]
    D --> E["Create instances with JS_NewObjectClass()"]
    E --> F["Set/get opaque pointer with JS_SetOpaque/JS_GetOpaque"]
```

### Class Definition Process

1. Define a unique `JSClassID` with `JS_NewClassID()`
2. Create a `JSClassDef` structure with:
   - Class name
   - Finalizer function (called when object is freed)
   - GC marking function (for tracing references)
   - Call function (for making objects callable)
   - Exotic methods (for customizing object behavior)
3. Register the class with `JS_NewClass()`
4. Create a prototype object and set it with `JS_SetClassProto()`

### Instance Handling

1. Create instances with `JS_NewObjectClass()`
2. Store your C data with `JS_SetOpaque()`
3. Retrieve your C data with `JS_GetOpaque()`

Sources: [quickjs.h:435-500](), [quickjs.h:501-504](), [quickjs.h:804-806](), [README.md:624-637]()

## Module System Integration

QuickJS supports both JavaScript ES modules and C native modules:

### Native C Modules

You can create C modules that can be imported from JavaScript using the `import` statement:

```mermaid
flowchart TD
    A["Create module initialization function"] --> B["Define module functions/classes"]
    B --> C["Build as shared library (.so)"]
    C --> D["Import in JS with 'import { ... } from './module.so''"]
```

The example files show how C modules can be imported and used:

```javascript
// Importing a C function
import { fib } from "./fib.so";
console.log("fib(10)=", fib(10));

// Importing a C class
import { Point } from "./point.so";
let pt = new Point(2, 3);
```

Sources: [examples/test_fib.js:1-7](), [examples/test_point.js:1-40](), [README.md:303-309](), [README.md:634-635]()

## Advanced Configuration

### Execution Control

- Set maximum stack size with `JS_SetMaxStackSize()`
- Set an interrupt handler with `JS_SetInterruptHandler()` for implementing timeouts or cancellation
- Update stack top value with `JS_UpdateStackTop()` when changing threads

### Feature Customization

When embedding QuickJS, you can selectively include only the features you need:

- Start with a minimal context using `JS_NewContextRaw()`
- Add only required intrinsics using `JS_AddIntrinsicXXX()` functions
- When compiling JavaScript to executables with `qjsc`, use `-fno-XXX` flags to exclude features

This approach allows for a smaller memory footprint and potentially better performance for specialized use cases.

Sources: [quickjs.h:340-343](), [README.md:229-232](), [README.md:645-646]()

## Conclusion

Embedding QuickJS provides a lightweight way to add JavaScript capabilities to your C/C++ applications. Its small footprint, comprehensive ES2020 support, and flexible API make it suitable for a wide range of embedded use cases from simple script evaluation to complex application extensions.

For practical examples, refer to the test cases and examples in the QuickJS source code.

Sources: [README.md:85-94]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



This page provides a comprehensive reference of the QuickJS API for developers who want to embed the QuickJS JavaScript engine in their applications or extend it with native modules. This covers both the C API for embedding and the JavaScript API extensions provided by QuickJS.

If you're looking for information about using the command-line tools like `qjs` or `qjsc`, see [Command-line Tools](#4). For details on embedding QuickJS in your own applications, see [Embedding QuickJS](#7.3).

## Core API Architecture

The QuickJS API is designed to be simple and efficient, with a small memory footprint. It centers around three main concepts: Runtime, Context, and Values.

```mermaid
flowchart TB
    subgraph "Core Components"
        direction TB
        JSRuntime["JSRuntime"] --> |"contains"| JSContext["JSContext"]
        JSContext --> |"contains"| JSValues["JSValue objects"]
    end

    subgraph "Memory Management"
        RefCount["Reference Counting"]
        GC["Cycle Removal GC"]
        Malloc["Memory Allocator"]
    end

    subgraph "Value Types"
        JSValues -.- Primitives["Primitive Values\n(Number, String, Bool, etc.)"]
        JSValues -.- Objects["JS Objects"]
        JSValues -.- Functions["JS Functions"]
    end

    JSRuntime --- RefCount
    JSRuntime --- GC
    JSRuntime --- Malloc

    Objects --> |"references"| Properties["Properties"]
    Objects --> |"has"| Prototype["Prototype Chain"]
    Functions --> |"are"| CallableObj["Callable Objects"]
```

Sources: [quickjs.h:49-55](), [quickjs.h:597-631](), [README.md:597-616]()

### Runtime and Context Model

The QuickJS engine uses a hierarchical structure with runtimes containing contexts, which in turn contain JavaScript values and objects.

```mermaid
flowchart TB
    JSRuntime["JSRuntime (memory pool)"] --> JSContext1["JSContext (realm 1)"]
    JSRuntime --> JSContext2["JSContext (realm 2)"]
    JSRuntime --> |"shared"| AtomTable["Atom Table"]
    JSRuntime --> |"shared"| ShapeCache["Shape Cache"]
    JSRuntime --> |"manages"| MemMgmt["Memory Management"]
    
    JSContext1 --> GlobalObj1["Global Object 1"]
    JSContext1 --> Prototypes1["Standard Prototypes"]
    JSContext2 --> GlobalObj2["Global Object 2"]
    JSContext2 --> Prototypes2["Standard Prototypes"]
    
    GlobalObj1 --> Properties1["Properties"]
    GlobalObj2 --> Properties2["Properties"]
```

Sources: [quickjs.h:333-358](), [README.md:597-599]()

## C API Reference

### Runtime Management

The JSRuntime represents a JavaScript runtime corresponding to an object heap. Multiple runtimes can exist in parallel but cannot exchange objects.

```c
// Create a new runtime
JSRuntime *JS_NewRuntime(void);

// Set memory limit for a runtime
void JS_SetMemoryLimit(JSRuntime *rt, size_t limit);

// Set garbage collection threshold
void JS_SetGCThreshold(JSRuntime *rt, size_t gc_threshold);

// Free a runtime
void JS_FreeRuntime(JSRuntime *rt);

// Run garbage collection
void JS_RunGC(JSRuntime *rt);
```

Sources: [quickjs.h:333-351](), [README.md:597-599]()

### Context Management

A JSContext represents a JavaScript context (or realm). Each JSContext has its own global objects and standard objects. Several JSContexts can share the same JSRuntime.

```c
// Create a new context
JSContext *JS_NewContext(JSRuntime *rt);

// Free a context
void JS_FreeContext(JSContext *ctx);

// Duplicate a context
JSContext *JS_DupContext(JSContext *ctx);

// Get the runtime from a context
JSRuntime *JS_GetRuntime(JSContext *ctx);
```

Sources: [quickjs.h:353-360](), [README.md:599]()

### JSValue System

The JSValue type represents a JavaScript value which can be a primitive type or an object. It uses reference counting for memory management.

```mermaid
flowchart TB
    JSValue["JSValue"] --> Tag["Tag field\n(identifies the type)"]
    JSValue --> ValueUnion["Value union\n(stores the actual value)"]

    Tag --> |"tag=0"| INT["Integer"]
    Tag --> |"tag=1"| BOOL["Boolean"]
    Tag --> |"tag=2"| NULL["Null"]
    Tag --> |"tag=3"| UNDEFINED["Undefined"]
    Tag --> |"tag=7"| FLOAT64["Float64"]
    Tag --> |"tag<0"| RefCountedTypes["Reference-counted types"]
    
    RefCountedTypes --> |"tag=-1"| OBJECT["Object"]
    RefCountedTypes --> |"tag=-7"| STRING["String"]
    RefCountedTypes --> |"tag=-8"| SYMBOL["Symbol"]
    RefCountedTypes --> |"tag=-10"| BIGINT["BigInt"]
```

Sources: [quickjs.h:67-87](), [quickjs.h:196-245](), [README.md:602-604]()

Key operations on JSValues:

```c
// Create values of different types
JSValue JS_NewBool(JSContext *ctx, JS_BOOL val);
JSValue JS_NewInt32(JSContext *ctx, int32_t val);
JSValue JS_NewFloat64(JSContext *ctx, double d);
JSValue JS_NewString(JSContext *ctx, const char *str);

// Reference counting
JSValue JS_DupValue(JSContext *ctx, JSValueConst v);
void JS_FreeValue(JSContext *ctx, JSValue v);

// Type checking and conversion
JS_BOOL JS_IsNumber(JSValueConst v);
JS_BOOL JS_IsBool(JSValueConst v);
JS_BOOL JS_IsNull(JSValueConst v);
JS_BOOL JS_IsUndefined(JSValueConst v);
JS_BOOL JS_IsString(JSValueConst v);
JS_BOOL JS_IsObject(JSValueConst v);

int JS_ToInt32(JSContext *ctx, int32_t *pres, JSValueConst val);
int JS_ToInt64(JSContext *ctx, int64_t *pres, JSValueConst val);
int JS_ToFloat64(JSContext *ctx, double *pres, JSValueConst val);
const char *JS_ToCString(JSContext *ctx, JSValueConst val1);
```

Sources: [quickjs.h:507-615](), [quickjs.h:684-712](), [README.md:602-604]()

### Object Operations

QuickJS provides functions to create, manipulate and access properties of JavaScript objects:

```c
// Object creation
JSValue JS_NewObject(JSContext *ctx);
JSValue JS_NewObjectProto(JSContext *ctx, JSValueConst proto);
JSValue JS_NewArray(JSContext *ctx);

// Property access
JSValue JS_GetProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop);
JSValue JS_GetPropertyStr(JSContext *ctx, JSValueConst this_obj, const char *prop);
JSValue JS_GetPropertyUint32(JSContext *ctx, JSValueConst this_obj, uint32_t idx);

// Property setting
int JS_SetProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop, JSValue val);
int JS_SetPropertyStr(JSContext *ctx, JSValueConst this_obj, const char *prop, JSValue val);
int JS_SetPropertyUint32(JSContext *ctx, JSValueConst this_obj, uint32_t idx, JSValue val);

// Property definition with attributes
int JS_DefineProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop, JSValueConst val,
                     JSValueConst getter, JSValueConst setter, int flags);
```

Sources: [quickjs.h:714-753](), [quickjs.h:793-803]()

### Function Calls and Script Evaluation

QuickJS provides a way to call JavaScript functions from C and evaluate script code:

```c
// Function calls
JSValue JS_Call(JSContext *ctx, JSValueConst func_obj, JSValueConst this_obj,
               int argc, JSValueConst *argv);
JSValue JS_Invoke(JSContext *ctx, JSValueConst this_val, JSAtom atom,
                  int argc, JSValueConst *argv);
JSValue JS_CallConstructor(JSContext *ctx, JSValueConst func_obj,
                           int argc, JSValueConst *argv);

// Script evaluation
JSValue JS_Eval(JSContext *ctx, const char *input, size_t input_len,
                const char *filename, int eval_flags);
```

Sources: [quickjs.h:773-785](), [README.md:616-622]()

### Error and Exception Handling

QuickJS uses a specific JSValue to represent exceptions:

```c
// Throw an exception
JSValue JS_Throw(JSContext *ctx, JSValue obj);

// Get the current exception
JSValue JS_GetException(JSContext *ctx);

// Predefined exception creators
JSValue JS_ThrowSyntaxError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowTypeError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowReferenceError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowRangeError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowInternalError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowOutOfMemory(JSContext *ctx);
```

Sources: [quickjs.h:633-643](), [README.md:612-614]()

### C Functions in JavaScript

You can define C functions that can be called from JavaScript:

```c
// C function type definitions
typedef JSValue JSCFunction(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv);
typedef JSValue JSCFunctionMagic(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv, int magic);
typedef JSValue JSCFunctionData(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv, int magic, JSValue *func_data);

// Create a function object
JSValue JS_NewCFunction(JSContext *ctx, JSCFunction *func, const char *name, int length);
JSValue JS_NewCFunctionMagic(JSContext *ctx, JSCFunctionMagic *func, const char *name, int length, int magic);
```

Sources: [quickjs.h:314-316](), [README.md:606-610]()

### JS Classes and C Opaque Data

QuickJS allows attaching C opaque data to JavaScript objects through a class system:

```c
// Define a class ID
JSClassID JS_NewClassID(JSClassID *pclass_id);

// Register a class with the runtime
int JS_NewClass(JSRuntime *rt, JSClassID class_id, const JSClassDef *class_def);

// Create an object of a given class
JSValue JS_NewObjectClass(JSContext *ctx, int class_id);

// Set and get the opaque data of an object
void JS_SetOpaque(JSValue obj, void *opaque);
void *JS_GetOpaque(JSValueConst obj, JSClassID class_id);
```

Sources: [quickjs.h:479-506](), [README.md:624-631]()

### Memory Management

QuickJS provides functions to manage memory allocation and set limits:

```c
// Set the maximum stack size
void JS_SetMaxStackSize(JSRuntime *rt, size_t stack_size);

// Memory allocation functions for use by application code
void *js_malloc(JSContext *ctx, size_t size);
void js_free(JSContext *ctx, void *ptr);
void *js_realloc(JSContext *ctx, void *ptr, size_t size);
char *js_strdup(JSContext *ctx, const char *str);
```

Sources: [quickjs.h:339-348](), [quickjs.h:387-400](), [README.md:638-644]()

## JavaScript API Extensions

QuickJS provides several JavaScript API extensions beyond the standard ECMAScript specification.

### Standard Library Modules

QuickJS includes two main modules: `std` and `os`.

```mermaid
flowchart TB
    subgraph "Standard Library"
        STD["std module"] --- FileOps["File Operations"]
        STD --- Utilities["String/Array Utilities"]
        STD --- Eval["Script Evaluation"]
        
        OS["os module"] --- Process["Process Management"]
        OS --- Signals["Signal Handling"]
        OS --- Timer["Timers"]
        OS --- Workers["Worker Threads"]
        OS --- LowLevelIO["Low-level File I/O"]
    end
```

Sources: [README.md:310-489]()

#### std Module

The `std` module provides wrappers for standard C library functions:

```javascript
// Import the std module
import * as std from "std";

// File operations
let file = std.open("file.txt", "r");
let content = file.readAsString();
file.close();

// Console output
std.puts("Hello, world!");
std.printf("Value: %d\n", 42);

// Global eval
std.evalScript("console.log('Dynamic code');");
```

Sources: [README.md:329-479]()

#### os Module

The `os` module provides operating system-specific functionality:

```javascript
// Import the os module
import * as os from "os";

// Low-level file operations
let fd = os.open("file.txt", os.O_RDONLY);
let buffer = new Uint8Array(100);
let bytesRead = os.read(fd, buffer.buffer, 0, 100);
os.close(fd);

// Timers
let timerID = os.setTimeout(() => {
    console.log("Timeout occurred");
}, 1000);
os.clearTimeout(timerID);
```

Sources: [README.md:481-589]()

### Mathematical Extensions

QuickJS provides mathematical extensions in the `qjsbn` version:

```mermaid
flowchart LR
    Math["Math Extensions"] --> BigInt["BigInt\n(arbitrary precision integers)"]
    Math --> BigFloat["BigFloat\n(arbitrary precision floating point)"]
    Math --> BigDecimal["BigDecimal\n(decimal floating point)"]
    Math --> Operators["Operator Overloading"]
    Math --> Modes["Special Modes"]
    
    Modes --> BigIntMode["BigInt Mode\n('use bigint')"]
    Modes --> MathMode["Math Mode\n('use math')"]
```

Sources: [README.md:292-301]()

## Module System

QuickJS supports ES6 modules with both JavaScript and C implementations:

```mermaid
flowchart TB
    ModuleSystem["Module System"] --> ESModules["ES6 Modules"]
    ModuleSystem --> NativeModules["Native C Modules"]
    ModuleSystem --> DynamicModules["Dynamically Loaded Modules (.so)"]
    
    ESModules --> |"import * from 'x'"| ImportSyntax["ES6 Import Syntax"]
    NativeModules --> |"linked at compile time"| StaticLinking["Static C Modules"]
    DynamicModules --> |"loaded at runtime"| DynamicLinking["Dynamic Libraries"]
```

Sources: [README.md:303-309](), [README.md:634-636]()

## API Use Cases

### Embedding QuickJS in Applications

The typical workflow for embedding QuickJS in an application:

```mermaid
sequenceDiagram
    participant App as Application
    participant RT as JSRuntime
    participant CTX as JSContext
    participant Code as JavaScript Code
    
    App->>RT: JS_NewRuntime()
    App->>CTX: JS_NewContext(runtime)
    App->>CTX: Add intrinsic objects (JS_AddIntrinsicBaseObjects, etc.)
    App->>CTX: Register C functions/modules
    App->>Code: JS_Eval() to execute code
    Code->>App: Call back through registered C functions
    App->>CTX: Process results
    App->>CTX: JS_FreeContext()
    App->>RT: JS_FreeRuntime()
```

Sources: [quickjs.h:333-376](), [README.md:597-631]()

### Creating Native Modules

The process for creating native C modules in QuickJS:

```c
// Define module initialization function
JSModuleDef *js_init_module(JSContext *ctx, const char *module_name) {
    JSModuleDef *m;
    m = JS_NewCModule(ctx, module_name, js_my_module_init);
    if (!m)
        return NULL;
    
    // Add exports
    JS_AddModuleExport(ctx, m, "myFunction");
    return m;
}

// Initialize module and define exported functions
static int js_my_module_init(JSContext *ctx, JSModuleDef *m) {
    // Define exported functions
    JS_SetModuleExport(ctx, m, "myFunction",
                      JS_NewCFunction(ctx, js_my_function, "myFunction", 1));
    return 0;
}

// Implementation of exported function
static JSValue js_my_function(JSContext *ctx, JSValueConst this_val,
                           int argc, JSValueConst *argv) {
    // Function implementation
    return JS_NewInt32(ctx, 42);
}
```

Sources: [README.md:634-636]()

## API Best Practices

1. **Reference Counting**: Always balance calls to `JS_DupValue()` and `JS_FreeValue()` to avoid memory leaks.
2. **Exception Handling**: Check for `JS_IsException()` after API calls that can return exceptions.
3. **Memory Management**: Set appropriate memory limits for constrained environments.
4. **Context Lifetime**: Ensure contexts are properly freed after use.
5. **GC Pressure**: Be aware of object creation patterns that may affect garbage collection.

Sources: [quickjs.h:645-664]()

## Related Documentation

For more detailed information about specific aspects of QuickJS:

- [Runtime and Memory Management](#2.3) - Details of QuickJS memory management and garbage collection
- [Module System](#3.4) - Information about the module system implementation
- [Mathematical Extensions](#6) - Comprehensive documentation of the mathematical extensions

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



The QuickJS C API provides a comprehensive interface for embedding the QuickJS JavaScript engine in C applications and extending it with native functionality. This page documents the C API functions, data structures, and usage patterns for developers who want to integrate JavaScript capabilities into their C/C++ applications.

For information about the JavaScript API extensions provided by QuickJS, see [JavaScript API](#8.2).

## Core Runtime Components

The QuickJS C API is centered around three fundamental structures:

```mermaid
graph TD
    subgraph "Core Runtime Components"
        JSR["JSRuntime"] --> JSC["JSContext"]
        JSC --> JSV["JSValue"]
    end
    
    subgraph "Memory Management"
        JSR --> MM["Memory Allocator"]
        MM --> GC["Garbage Collection"]
    end
    
    subgraph "C Integration"
        JSV --> CF["C Functions"]
        JSV --> CO["C Opaque Data"]
        JSV --> CL["Custom JS Classes"]
    end
```

### JSRuntime

The `JSRuntime` represents the JavaScript runtime environment. It manages memory allocation and garbage collection for all JavaScript objects. Multiple `JSContext` instances can share a single runtime.

Key functions for managing `JSRuntime`:

- `JS_NewRuntime()`: Create a new runtime
- `JS_FreeRuntime()`: Destroy a runtime
- `JS_SetMemoryLimit()`: Set the memory allocation limit
- `JS_SetMaxStackSize()`: Set maximum stack size

Each runtime maintains its own independent heap for JavaScript objects and isolates memory between different runtime instances.

Sources: [quickjs.h:334-358](quickjs.h:334-358), [README.md:597-599](README.md:597-599)

### JSContext

The `JSContext` represents a JavaScript execution context (or realm). Each context has its own global object and built-in objects.

Key functions for managing `JSContext`:

- `JS_NewContext()`: Create a new context within a runtime
- `JS_FreeContext()`: Destroy a context
- `JS_GetRuntime()`: Get the runtime associated with a context
- `JS_GetGlobalObject()`: Get the global object of a context

Multiple contexts within the same runtime can share objects, similar to how same-origin frames in a web browser can share JavaScript objects.

Sources: [quickjs.h:353-360](quickjs.h:353-360), [README.md:599-599](README.md:599-599)

### JSValue

The `JSValue` type represents any JavaScript value: primitive types (undefined, null, boolean, number, string, symbol, bigint) or objects.

```mermaid
graph TD
    JSV["JSValue"] --> Prim["Primitive Values"]
    JSV --> Obj["Objects"]
    
    Prim --> Num["Number (int/float)"]
    Prim --> Bool["Boolean"]
    Prim --> Str["String"]
    Prim --> BigI["BigInt"]
    Prim --> Sym["Symbol"]
    Prim --> Und["Undefined"]
    Prim --> Nul["Null"]
    
    Obj --> FObj["Function Objects"]
    Obj --> AObj["Array Objects"]
    Obj --> OObj["Ordinary Objects"]
    Obj --> CObj["C Custom Objects"]
```

QuickJS uses NaN-boxing or a union/tag combination to represent values depending on the platform. The API provides functions to manipulate these values without knowing their internal representation.

Sources: [quickjs.h:90-252](quickjs.h:90-252), [README.md:602-603](README.md:602-603)

## Value Handling

### Creating Values

```c
// Create primitive values
JSValue num = JS_NewInt32(ctx, 42);
JSValue flt = JS_NewFloat64(ctx, 3.14);
JSValue str = JS_NewString(ctx, "hello");
JSValue obj = JS_NewObject(ctx);
```

The API provides various functions to create JavaScript values from C types:

- `JS_NewBool()`: Create boolean values
- `JS_NewInt32()`, `JS_NewUint32()`, `JS_NewInt64()`: Create integer values
- `JS_NewFloat64()`: Create floating-point values
- `JS_NewString()`: Create string values
- `JS_NewObject()`: Create empty objects
- `JS_NewArray()`: Create array objects

Sources: [quickjs.h:508-567](quickjs.h:508-567)

### Reference Counting

QuickJS uses reference counting for memory management. When manipulating JavaScript values in C code, you need to manage reference counts:

- `JS_DupValue()`: Increment reference count (take ownership)
- `JS_FreeValue()`: Decrement reference count (release ownership)

```c
// Example of reference counting
JSValue val = JS_GetPropertyStr(ctx, obj, "myProp");
// Use val...
JS_FreeValue(ctx, val);  // Release when done

// When storing a value
my_struct->stored_val = JS_DupValue(ctx, val);  // Increment ref count
```

Sources: [quickjs.h:646-682](quickjs.h:646-682)

### Type Conversion

The API provides functions to convert between JavaScript values and C types:

- `JS_ToBool()`: Convert to boolean
- `JS_ToInt32()`, `JS_ToInt64()`, `JS_ToIndex()`: Convert to integers
- `JS_ToFloat64()`: Convert to double
- `JS_ToString()`: Convert to string
- `JS_ToCString()`: Convert to C string (must be freed with `JS_FreeCString()`)

Sources: [quickjs.h:684-712](quickjs.h:684-712)

## Working with Objects

### Property Access

Objects can be manipulated using property functions:

- `JS_GetPropertyStr(ctx, obj, "prop")`: Get property by name
- `JS_SetPropertyStr(ctx, obj, "prop", val)`: Set property by name
- `JS_DefinePropertyValue()`: Define property with attributes

For integer indices (e.g., for arrays):
- `JS_GetPropertyUint32(ctx, obj, idx)`: Get property by index
- `JS_SetPropertyUint32(ctx, obj, idx, val)`: Set property by index

Sources: [quickjs.h:729-761](quickjs.h:729-761)

### Example: Working with Objects

```c
// Create object and set properties
JSValue obj = JS_NewObject(ctx);
JS_SetPropertyStr(ctx, obj, "name", JS_NewString(ctx, "QuickJS"));
JS_SetPropertyStr(ctx, obj, "version", JS_NewInt32(ctx, 2020));

// Read properties
JSValue name = JS_GetPropertyStr(ctx, obj, "name");
const char *name_str = JS_ToCString(ctx, name);
printf("Name: %s\n", name_str);
JS_FreeCString(ctx, name_str);
JS_FreeValue(ctx, name);

// Free object when done
JS_FreeValue(ctx, obj);
```

## Function Integration

### Defining C Functions for JavaScript

To expose C functions to JavaScript, define a function with the signature:

```c
JSValue my_c_function(JSContext *ctx, JSValueConst this_val, 
                      int argc, JSValueConst *argv)
{
    // Function implementation
    return JS_NewInt32(ctx, 42);
}
```

Then register it with JavaScript:

```c
// Create a function object
JSValue func = JS_NewCFunction(ctx, my_c_function, "myFunction", 1);

// Add it to the global object
JSValue global = JS_GetGlobalObject(ctx);
JS_SetPropertyStr(ctx, global, "myFunction", func);
JS_FreeValue(ctx, global);
// func is now owned by the global object
```

There's also a "magic" variant that accepts an additional integer parameter:

```c
JSValue my_c_function_magic(JSContext *ctx, JSValueConst this_val,
                           int argc, JSValueConst *argv, int magic)
{
    // Function implementation using the magic value
    return JS_UNDEFINED;
}
```

Sources: [quickjs.h:314-316](quickjs.h:314-316), [README.md:605-611](README.md:605-611)

### Calling JavaScript from C

```c
// Calling a JavaScript function from C
JSValue func_obj = JS_GetPropertyStr(ctx, obj, "callback");
JSValue args[2];
args[0] = JS_NewInt32(ctx, 1);
args[1] = JS_NewInt32(ctx, 2);
JSValue result = JS_Call(ctx, func_obj, JS_UNDEFINED, 2, args);
JS_FreeValue(ctx, args[0]);
JS_FreeValue(ctx, args[1]);
JS_FreeValue(ctx, func_obj);
// Handle result...
JS_FreeValue(ctx, result);
```

Key functions:
- `JS_Call()`: Call a function with arguments
- `JS_Invoke()`: Call a method on an object
- `JS_CallConstructor()`: Call a function as a constructor (with `new`)

Sources: [quickjs.h:774-781](quickjs.h:774-781)

## Exception Handling

In QuickJS, exceptions are represented by special JSValue objects. Most API functions return a value that must be checked for exceptions:

```c
JSValue result = JS_Eval(ctx, script, script_len, filename, 0);
if (JS_IsException(result)) {
    JSValue exception = JS_GetException(ctx);
    // Handle exception...
    JS_FreeValue(ctx, exception);
}
JS_FreeValue(ctx, result);
```

Key functions:
- `JS_IsException()`: Check if a value is an exception
- `JS_GetException()`: Get the actual exception object
- `JS_Throw()`: Throw an exception from C code
- `JS_ThrowSyntaxError()`, `JS_ThrowTypeError()`, etc.: Throw specific errors

Sources: [quickjs.h:633-643](quickjs.h:633-643), [README.md:612-614](README.md:612-614)

## Script Evaluation

The API provides functions to evaluate JavaScript code:

```c
// Evaluate script
const char *script = "1 + 2";
JSValue result = JS_Eval(ctx, script, strlen(script), "<input>", 0);
// Check result...
JS_FreeValue(ctx, result);
```

Key functions:
- `JS_Eval()`: Evaluate a script or module
- `JS_EvalBinary()`: Execute precompiled bytecode

Evaluation flags:
- `JS_EVAL_TYPE_GLOBAL`: Evaluate as global code (default)
- `JS_EVAL_TYPE_MODULE`: Evaluate as a module
- `JS_EVAL_FLAG_STRICT`: Force strict mode
- `JS_EVAL_FLAG_COMPILE_ONLY`: Compile but don't execute

Sources: [quickjs.h:784-794](quickjs.h:784-794), [README.md:616-622](README.md:616-622)

## Custom JS Classes

```mermaid
graph TD
    subgraph "C Code"
        CD["JSClassDef"] --> |"JS_NewClass()"| CR["Register Class"]
        CR --> JC["JSClassID"]
        CB["C Callbacks"] --> CD
    end
    
    subgraph "JavaScript"
        JC --> |"JS_NewObjectClass()"| JO["JS Object"]
        JO <--> |"JS_Get/SetOpaque()"| CO["C Opaque Data"]
    end
```

QuickJS allows defining custom JavaScript classes backed by C data and methods:

1. Define a class ID and definition
2. Register the class with the runtime
3. Create objects of that class
4. Associate C data with the objects

```c
// Class ID
JSClassID my_class_id;
JS_NewClassID(&my_class_id);

// Class definition
JSClassDef my_class_def = {
    "MyClass",          // Class name
    .finalizer = my_finalizer,  // Called when object is freed
    .gc_mark = my_gc_mark,     // For cycle collector
    .call = my_call,           // If object is callable
    .exotic = &my_exotic       // For custom property behavior
};

// Register class
JS_NewClass(rt, my_class_id, &my_class_def);

// Set class prototype
JSValue proto = JS_NewObject(ctx);
// Add methods to prototype
JS_SetClassProto(ctx, my_class_id, proto);

// Create instance
JSValue obj = JS_NewObjectClass(ctx, my_class_id);
// Associate C data
MyData *data = js_malloc(ctx, sizeof(MyData));
// Initialize data...
JS_SetOpaque(obj, data);
```

The opaque C data can be retrieved with:
```c
MyData *data = JS_GetOpaque(obj, my_class_id);
```

Sources: [quickjs.h:436-505](quickjs.h:436-505), [README.md:623-632](README.md:623-632)

## Native Modules

QuickJS supports native modules written in C that can be loaded by JavaScript code.

There are two ways to create C modules:

1. Static linking: The module is compiled with the application
2. Dynamic loading: The module is compiled as a shared library (.so)

```c
// Example module initialization
JSModuleDef *js_init_module(JSContext *ctx, const char *module_name)
{
    JSModuleDef *m;
    m = JS_NewCModule(ctx, module_name, js_module_init);
    if (!m)
        return NULL;
    JS_AddModuleExport(ctx, m, "myExport");
    return m;
}

// Module initialization function
static int js_module_init(JSContext *ctx, JSModuleDef *m)
{
    // Define and export values/functions
    JS_SetModuleExport(ctx, m, "myExport", 
                       JS_NewCFunction(ctx, my_function, "myFunction", 1));
    return 0;
}
```

For dynamic loading, compile as a shared library with the entry point:
```c
void js_init_module_mymodule(JSContext *ctx, JSModuleDef *m) {
    // Initialize and export functions
}
```

Then import in JavaScript: `import { myExport } from "mymodule";`

Sources: [README.md:634-635](README.md:634-635)

## Memory Management

```mermaid
graph TD
    subgraph "Memory Management System"
        JSR["JSRuntime"] --> MM["Memory Allocator"]
        MM --> RC["Reference Counting"]
        MM --> CG["Cycle GC"]
        RC --> |"count=0"| FO["Free Object"]
        RC --> |"count>0"| KO["Keep Object"]
        CG --> |"detect cycles"| FO
    end
    
    subgraph "API Functions"
        UF["User Functions"] --> |"JS_NewRuntime2()"| CF["Custom Allocator"]
        UF --> |"JS_SetMemoryLimit()"| ML["Memory Limit"]
        UF --> |"JS_SetMaxStackSize()"| MS["Stack Size"]
    end
    
    CF --> MM
    ML --> MM
    MS --> JSR
```

QuickJS uses reference counting as the primary memory management mechanism, with an additional cycle removal algorithm. Key memory management functions:

- `JS_SetMemoryLimit(rt, limit)`: Set the memory allocation limit
- `JS_NewRuntime2()`: Create runtime with custom memory allocators
- `JS_SetMaxStackSize(rt, size)`: Set maximum stack size
- `JS_ComputeMemoryUsage(rt, stats)`: Get memory usage statistics

Memory allocation functions for C code:
- `js_malloc(ctx, size)`: Allocate memory
- `js_free(ctx, ptr)`: Free memory
- `js_realloc(ctx, ptr, size)`: Resize allocation
- `js_mallocz(ctx, size)`: Allocate zeroed memory

Sources: [quickjs.h:325-332](quickjs.h:325-332), [quickjs.h:387-400](quickjs.h:387-400), [README.md:638-644](README.md:638-644)

## Execution Control

### Timeouts and Interrupts

QuickJS provides mechanisms to handle long-running scripts:

```c
// Set interrupt handler
JS_SetInterruptHandler(rt, interrupt_handler, opaque);

// Interrupt handler function
static int interrupt_handler(JSRuntime *rt, void *opaque)
{
    // Return non-zero to interrupt execution
    return should_interrupt ? 1 : 0;
}
```

The interrupt handler is called regularly during JavaScript execution, allowing you to implement timeouts or respond to external events (like Ctrl+C in the command-line interpreter).

Sources: [README.md:646-650](README.md:646-650)

## Example: Complete Embedding

Here's an example of embedding QuickJS in a C application:

```c
#include "quickjs.h"

static JSValue hello_func(JSContext *ctx, JSValueConst this_val,
                          int argc, JSValueConst *argv)
{
    const char *str;
    size_t len;
    
    if (argc < 1)
        return JS_ThrowSyntaxError(ctx, "not enough arguments");
    
    str = JS_ToCStringLen(ctx, &len, argv[0]);
    if (!str)
        return JS_EXCEPTION;
    
    printf("Hello %s!\n", str);
    JS_FreeCString(ctx, str);
    
    return JS_UNDEFINED;
}

int main(int argc, char **argv)
{
    JSRuntime *rt;
    JSContext *ctx;
    JSValue global_obj, hello_func_val;
    
    // Create runtime and context
    rt = JS_NewRuntime();
    if (!rt)
        return 1;
    
    ctx = JS_NewContext(rt);
    if (!ctx) {
        JS_FreeRuntime(rt);
        return 1;
    }
    
    // Create and register hello() function
    global_obj = JS_GetGlobalObject(ctx);
    hello_func_val = JS_NewCFunction(ctx, hello_func, "hello", 1);
    JS_SetPropertyStr(ctx, global_obj, "hello", hello_func_val);
    JS_FreeValue(ctx, global_obj);
    
    // Run script
    const char *script = "hello('world');";
    JSValue val = JS_Eval(ctx, script, strlen(script), "<input>", 0);
    if (JS_IsException(val)) {
        JSValue exception = JS_GetException(ctx);
        const char *str = JS_ToCString(ctx, exception);
        printf("Exception: %s\n", str);
        JS_FreeCString(ctx, str);
        JS_FreeValue(ctx, exception);
    }
    JS_FreeValue(ctx, val);
    
    // Cleanup
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    
    return 0;
}
```

## Best Practices

1. **Always manage references**: Use `JS_DupValue()` when storing values and `JS_FreeValue()` when done with them.

2. **Check for exceptions**: Most API functions can return exceptions - always check with `JS_IsException()`.

3. **Avoid long-running JavaScript**: Use interrupts for long operations to keep your application responsive.

4. **Use memory limits**: Set appropriate memory limits for your application with `JS_SetMemoryLimit()`.

5. **Clean up resources**: Free contexts and runtimes when no longer needed to avoid memory leaks.

6. **Thread safety**: The QuickJS runtime is not thread-safe - do not use the same runtime or context from multiple threads without synchronization.

7. **Careful with C strings**: Always free strings obtained with `JS_ToCString()` using `JS_FreeCString()`.

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



This page documents the JavaScript API extensions provided by QuickJS, focusing on the JavaScript-accessible objects, functions, and modules that extend the standard ECMAScript functionality. For information about embedding QuickJS in C applications, see [C API](#8.1). For information about creating modules, see [Module API](#8.3).

## Overview of JavaScript API Extensions

QuickJS extends the standard JavaScript environment with several additional APIs and features:

1. Global objects and functions for console operations and runtime access
2. Standard library modules (`std` and `os`) for system integration
3. Mathematical extensions (BigInt, BigFloat, BigDecimal)
4. Language extensions and directives

### JavaScript API Architecture

```mermaid
flowchart TD
    subgraph "QuickJS JavaScript API"
        G["Global Objects"] --> GA["scriptArgs"]
        G --> GP["print()"]
        G --> GC["console"]
        
        STD["std Module"] --> STD_FS["File System"]
        STD --> STD_EVAL["Script Evaluation"]
        STD --> STD_ENV["Environment Access"]
        
        OS["os Module"] --> OS_FS["Low-level File Access"]
        OS --> OS_SIG["Signals"]
        OS --> OS_TIM["Timers"]
        OS --> OS_ASYNC["Async I/O"]
        
        MATH["Mathematical Extensions"] --> BIGINT["BigInt"]
        MATH --> BIGFLOAT["BigFloat"]
        MATH --> BIGDEC["BigDecimal"]
        MATH --> OPOVER["Operator Overloading"]
        
        LANG["Language Extensions"] --> DIRECTIVES["Directives"]
        LANG --> MOD["Module System"]
    end
```

Sources: [README.md:310-443](). This diagram shows the main components of the QuickJS JavaScript API.

## Global Objects and Functions

QuickJS provides several global objects and functions that are available by default in the command line interpreter.

### `scriptArgs`

An array containing the command line arguments. The first element is the script name.

### `print(...args)`

Prints the arguments to stdout, separated by spaces and followed by a newline.

### `console.log(...args)`

Same as `print()`.

Sources: [README.md:315-326]()

## Standard Library Modules

QuickJS includes two main modules in its standard library: `std` and `os`.

### Relationship Between Standard Modules

```mermaid
flowchart TB
    subgraph "Standard Library Modules"
        STD["std Module"] --> STDLIB["stdlib.h Wrappers"]
        STD --> STDIO["stdio.h Wrappers"]
        STD --> UTILS["Utilities"]
        
        OS["os Module"] --> OS_FS["Low-level File API"]
        OS --> OS_PROC["Process Functions"]
        OS --> OS_SIG["Signal Handling"]
        OS --> OS_TIM["Timer Functions"]
        OS --> OS_WORK["Worker Threads"]
        
        APP["Application"] --> STD
        APP --> OS
    end
```

Sources: [README.md:310-443]()

### `std` Module

The `std` module provides wrappers for libc stdlib.h and stdio.h, plus additional utilities.

#### Key Functions

| Function | Description |
|----------|-------------|
| `exit(n)` | Exit the process with code `n` |
| `evalScript(str, options = undefined)` | Evaluate string as a script (global eval) |
| `loadScript(filename)` | Evaluate file as a script (global eval) |
| `loadFile(filename)` | Load file and return as string |
| `Error(errno)` | Error constructor with errno and message |
| `open(filename, flags)` | Open a file, throws `std.Error` on failure |
| `tmpfile()` | Open a temporary file |
| `puts(str)` | Output string to stdout |
| `printf(fmt, ...args)` | Formatted output to stdout |
| `sprintf(fmt, ...args)` | Return formatted string |
| `gc()` | Manually trigger garbage collection |
| `getenv(name)` | Get environment variable |

#### File Handling

The `std` module provides a FILE prototype with the following methods:

| Method | Description |
|--------|-------------|
| `close()` | Close file |
| `puts(str)` | Output string to file |
| `printf(fmt, ...args)` | Formatted output to file |
| `flush()` | Flush file buffer |
| `seek(offset, whence)` | Seek to position |
| `tell()` | Get current position |
| `eof()` | Check for end of file |
| `read(buffer, position, length)` | Read bytes into buffer |
| `write(buffer, position, length)` | Write bytes from buffer |
| `getline()` | Read next line |
| `getByte()` | Read next byte |
| `putByte(c)` | Write byte |

Sources: [README.md:328-397]()

### `os` Module

The `os` module provides operating system specific functionality.

#### File System Operations

| Function | Description |
|----------|-------------|
| `open(filename, flags, mode = 0o666)` | Open file, return handle |
| `close(fd)` | Close file handle |
| `seek(fd, offset, whence)` | Seek file position |
| `read(fd, buffer, offset, length)` | Read from file handle |
| `write(fd, buffer, offset, length)` | Write to file handle |
| `remove(filename)` | Delete file |
| `rename(oldname, newname)` | Rename file |
| `ttyGetWinSize(fd)` | Get terminal size |
| `ttySetRaw(fd)` | Set terminal to raw mode |

#### Asynchronous I/O and Event Handling

| Function | Description |
|----------|-------------|
| `setReadHandler(fd, func)` | Set read event handler |
| `setWriteHandler(fd, func)` | Set write event handler |
| `signal(signal, func)` | Set signal handler |
| `setTimeout(func, delay)` | Run function after delay |
| `clearTimer(handle)` | Cancel timer |

#### System Information

| Function | Description |
|----------|-------------|
| `platform` | Return platform string (e.g., "linux", "darwin", "win32") |
| `isatty(fd)` | Check if file descriptor is a TTY |

Sources: [README.md:399-448]()

## Mathematical Extensions

QuickJS provides mathematical extensions that are fully backward compatible with standard JavaScript. These extensions include BigInt support (as per ECMAScript standard), BigFloat for arbitrary-precision binary floating point, and BigDecimal for arbitrary-precision decimal floating point.

### Extension Relationships

```mermaid
flowchart TD
    JS["JavaScript Standard"] --> BIGINT["BigInt (ES standard)"]
    
    subgraph "QuickJS Math Extensions"
        BIGFLOAT["BigFloat"] --> BIGNUM["Arbitrary Precision Binary"]
        BIGDEC["BigDecimal"] --> BIGDEC_NUM["Arbitrary Precision Decimal"]
        OPOVER["Operator Overloading"] --> OPFUNC["Custom Operator Functions"]
        
        DIR["Directives"] --> USE_BI["use bigint"]
        DIR --> USE_MATH["use math"]
    end
    
    BIGINT -.-> OPOVER
    BIGFLOAT -.-> OPOVER
    BIGDEC -.-> OPOVER
```

Sources: [README.md:273-301](), [doc/jsbignum.html:89-109]()

### BigInt Extensions

QuickJS implements the standard ECMAScript BigInt type and adds some extensions to it.

### BigFloat

The `BigFloat` type represents arbitrary precision binary floating point numbers.

#### Key Features

- IEEE 754 semantics
- Configurable precision and rounding mode
- Multiple rounding modes (nearest ties to even, toward zero, etc.)
- Full set of mathematical operations

#### Usage Example

```javascript
// Enable math mode with "use math" directive
"use math";

// Now floating point literals are BigFloat by default
const a = 1.5; // BigFloat
const b = 2.5; // BigFloat
const c = a + b; // Uses BigFloat addition

// Access to the BigFloat constructor
const d = BigFloat("1.2345e-10");
```

### BigDecimal

The `BigDecimal` type represents arbitrary precision decimal floating point numbers.

#### Key Features

- Base-10 representation
- Exact representation of decimal fractions
- Used for financial calculations with exact decimal representation
- Configurable precision and rounding mode

### Operator Overloading

QuickJS implements operator overloading for mathematical types, allowing them to work with the standard JavaScript operators.

#### Key Features

- Custom operator behavior for user-defined types
- Dispatch logic based on the `Symbol.operatorSet` property
- Compatible with BigInt, BigFloat, and BigDecimal types

Sources: [README.md:273-301](), [doc/jsbignum.html:89-109]()

## Language Extensions and Directives

QuickJS adds several language extensions and directives that modify the JavaScript runtime behavior.

### Directives

| Directive | Description |
|-----------|-------------|
| `"use strict"` | Standard ECMAScript strict mode |
| `"use strip"` | Strip debug info (including function source) to save memory |
| `"use bigint"` | Integers are `BigInt` by default |
| `"use math"` | Division and power operators on integers produce fractions<br>Floating point literals are `BigFloat` by default<br>Integers are `BigInt` by default |

### Module System Extensions

QuickJS extends the standard ES6 module system with additional name resolution rules:

- Module names with leading `.` or `..` are relative to the current module path
- Module names without leading `.` or `..` are system modules (like `std` or `os`)
- Module names ending with `.so` are native modules using the QuickJS C API

Sources: [README.md:273-301](), [README.md:303-309]()

## Integration with the Runtime

The JavaScript API integrates with the QuickJS runtime to provide a comprehensive environment for JavaScript execution.

### Runtime Integration

```mermaid
flowchart TD
    subgraph "Runtime"
        JS_RUNTIME["JSRuntime"] --> JS_CONTEXT["JSContext"]
        JS_CONTEXT --> GLOBAL["Global Object"]
    end
    
    subgraph "JavaScript API"
        GLOBAL --> GLOBALS["Global Objects/Functions"]
        GLOBAL --> STD_MODULE["std Module"]
        GLOBAL --> OS_MODULE["os Module"]
        GLOBAL --> MATH_EXT["Math Extensions"]
    end
    
    JS_RUNTIME -.-> NATIVE["Native Modules (.so)"]
    NATIVE -.-> STD_MODULE
    NATIVE -.-> OS_MODULE
```

Sources: [README.md:597-602]()

## Usage Examples

### Basic Script Evaluation

```javascript
// Access command line arguments
console.log("Script name:", scriptArgs[0]);

// Print output
print("Hello from QuickJS!");

// Use std module
import * as std from "std";
std.puts("Writing to stdout");

// Read a file
const content = std.loadFile("example.txt");
print("File content:", content);
```

### File Operations with std Module

```javascript
import * as std from "std";

// Open a file for writing
const file = std.open("example.txt", "w");
file.puts("Hello world!");
file.close();

// Read the file line by line
const readFile = std.open("example.txt", "r");
let line;
while ((line = readFile.getline()) !== null) {
    std.puts(line);
}
readFile.close();
```

### OS Module Example

```javascript
import * as os from "os";

// Platform detection
print("Running on platform:", os.platform);

// Set a timer
const timerId = os.setTimeout(() => {
    print("Timer fired after 1000ms");
}, 1000);

// File operations
const fd = os.open("example.txt", os.O_RDONLY);
const buffer = new Uint8Array(100);
const bytesRead = os.read(fd, buffer.buffer, 0, buffer.length);
os.close(fd);
```

### BigNum Mathematics

```javascript
// Enable math mode
"use math";

// Now we can use arbitrary precision mathematics
const a = 1.5; // BigFloat
const b = 2.5; // BigFloat
print(a + b); // 4.0 (BigFloat)

// BigDecimal for financial calculations
const price = BigDecimal("19.99");
const quantity = 3;
const total = price * quantity;
print(total.toString()); // "59.97"

// Large integer calculations
const bigNum = 2n ** 100n;
print(bigNum); // 1267650600228229401496703205376n
```

Sources: [README.md:114-149](), [README.md:315-590]()

---

# Page: Module API

# Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [examples/test_fib.js](examples/test_fib.js)
- [examples/test_point.js](examples/test_point.js)
- [readme.txt](readme.txt)

</details>



The Module API in QuickJS provides comprehensive support for ECMAScript modules (ES6 modules), allowing developers to organize code into reusable, encapsulated units. This page documents how to create, import, and use modules in QuickJS, including both JavaScript modules and native C modules.

For information about the C API for embedding QuickJS, see [C API](#8.1).

## 1. Module System Overview

The QuickJS module system fully implements the ES6 module specification with additional features for integrating with native C code. The module system handles module loading, compilation, and execution within the QuickJS runtime.

```mermaid
flowchart TD
    subgraph "QuickJS Module System"
        A["Module Loader"] --> B["ES6 Modules (.js, .mjs)"]
        A --> C["Native Modules (.so)"]
        A --> D["System Modules (std, os)"]
        
        B --> E["JavaScript Code"]
        C --> F["C Code with QuickJS C API"]
        D --> G["Built-in Functionality"]
        
        E --> H["Module Registry"]
        F --> H
        G --> H
    end
```

Sources: [README.md:303-309]()

## 2. ES6 Module Support

QuickJS implements full ES6 module support, including:

- Static import and export declarations
- Dynamic imports using `import()`
- Default and named exports
- Module namespaces
- Circular dependencies between modules

### 2.1 Module File Extensions

By default, files with the `.mjs` extension are treated as ES6 modules. Files with the `.js` extension can also be treated as modules when specified with the `-m` or `--module` flag in the QuickJS command line interpreter.

```mermaid
flowchart LR
    A["Module Source File"] --> B{"File Extension?"}
    B -->|".mjs"| C["Treated as ES6 Module"]
    B -->|".js"| D{"Command Line Flag?"}
    D -->|"-m or --module"| C
    D -->|"no flag"| E["Treated as Script"]
```

Sources: [README.md:175-176](), [README.md:303-309]()

## 3. Module Name Resolution

QuickJS follows specific rules for resolving module specifiers:

| Module Specifier Pattern | Resolution Method | Example |
|--------------------------|-------------------|---------|
| Starts with `./` or `../` | Relative to current module | `import { func } from './utils.js'` |
| No leading `./` or `../` | System module | `import { readFile } from 'std'` |
| Ends with `.so` | Native C module | `import { Point } from './point.so'` |

### 3.1 Import Resolution Process

```mermaid
flowchart TD
    A["import Statement"] --> B{"Specifier Starts With\n./ or ../?"}
    B -->|"Yes"| C["Resolve Path\nRelative to Current Module"]
    B -->|"No"| D{"Specifier Ends\nWith .so?"}
    D -->|"Yes"| E["Load as Native C Module"]
    D -->|"No"| F["Look for System Module\n(std, os, etc.)"]
    
    C --> G["Load JavaScript Module"]
    E --> H["Dynamic Library Loading"]
    F --> I["Load Built-in Module"]
    
    G --> J["Parse and Execute Module"]
    H --> J
    I --> J
```

Sources: [README.md:303-309]()

## 4. Native C Modules

QuickJS supports importing C modules directly from JavaScript. This allows developers to create high-performance extensions or integrate with system libraries.

### 4.1 Types of Native Modules

There are two ways to integrate C modules with QuickJS:

1. **Dynamic modules** - Compiled as shared libraries (`.so` files) that are loaded at runtime
2. **Static modules** - Linked directly into the QuickJS executable

```mermaid
flowchart TD
    subgraph "Native C Module Integration"
        A["C Module Implementation"] --> B["Compile as Shared Library (.so)"]
        A --> C["Link into QuickJS Executable"]
        
        B --> D["Dynamic Loading\n(import from .so)"]
        C --> E["Static Loading\n(registered at startup)"]
        
        D --> F["JavaScript Runtime"]
        E --> F
    end
```

Sources: [README.md:635-636](), [examples/test_fib.js:1-7](), [examples/test_point.js:1-41]()

## 5. Creating JavaScript Modules

### 5.1 Basic Module Structure

JavaScript modules in QuickJS follow the standard ES6 module syntax:

```javascript
// Export declaration
export function myFunction() {
    // Function implementation
}

// Export variable declaration
export const myConstant = 42;

// Default export
export default class MyClass {
    // Class implementation
}

// Re-export from another module
export { someFunction } from './another-module.js';
```

### 5.2 Importing Modules

```javascript
// Named imports
import { functionName, ClassName } from './module.js';

// Default import
import DefaultExport from './module.js';

// Import entire module namespace
import * as myModule from './module.js';

// Dynamic import (returns a Promise)
import('./dynamic-module.js').then(module => {
    // Use module here
});
```

Sources: [README.md:303-309]()

## 6. Creating Native C Modules

Native C modules allow you to extend QuickJS with C code that can be imported directly from JavaScript. This is useful for performance-critical code or for interfacing with system libraries.

### 6.1 C Module Structure

A native C module must export a function named `js_init_module` that initializes the module and defines its exports:

```c
// Module initialization function
JSModuleDef *js_init_module(JSContext *ctx, const char *module_name)
{
    JSModuleDef *m;
    
    // Create module
    m = JS_NewCModule(ctx, module_name, js_module_init);
    if (!m)
        return NULL;
    
    // Add export functions
    JS_AddModuleExport(ctx, m, "functionName");
    
    return m;
}

// Module initialization callback
static int js_module_init(JSContext *ctx, JSModuleDef *m)
{
    // Define module exports
    JS_SetModuleExport(ctx, m, "functionName", 
                      JS_NewCFunction(ctx, js_function_impl, "functionName", 1));
    return 0;
}

// Implementation of exported function
static JSValue js_function_impl(JSContext *ctx, JSValueConst this_val,
                              int argc, JSValueConst *argv)
{
    // Function implementation
    // ...
    return JS_NewInt32(ctx, result);
}
```

### 6.2 Module Export Types

Native C modules can export various types to JavaScript:

| Export Type | Description | Example |
|-------------|-------------|---------|
| Functions | C functions callable from JavaScript | `fib()` in test_fib.js |
| Classes | C objects with methods and properties | `Point` in test_point.js |
| Constants | Numeric or string constants | Version numbers, feature flags |
| Objects | Complex data structures | Configuration objects |

Sources: [README.md:635-636](), [examples/test_fib.js:1-7](), [examples/test_point.js:1-41]()

## 7. Module Loading Process

The module loading process in QuickJS involves several steps, from resolving the module specifier to evaluating the module code:

```mermaid
sequenceDiagram
    participant JS as JavaScript Code
    participant ML as Module Loader
    participant MR as Module Registry
    participant CM as C Module System
    
    JS->>ML: import { x } from "module"
    ML->>MR: Check if module is registered
    
    alt Module already loaded
        MR-->>JS: Return exported values
    else Module not loaded
        ML->>ML: Resolve module specifier
        
        alt JavaScript Module
            ML->>ML: Load and parse source code
            ML->>ML: Execute module top-level code
            ML->>MR: Register module and exports
        else Native C Module
            ML->>CM: Load shared library
            CM->>CM: Call js_init_module()
            CM->>MR: Register module and exports
        end
        
        MR-->>JS: Return exported values
    end
```

Sources: [README.md:303-309](), [README.md:635-636]()

## 8. Examples

### 8.1 JavaScript Module Example

```javascript
// math.js - A JavaScript module
export function add(a, b) {
    return a + b;
}

export function subtract(a, b) {
    return a - b;
}

export const PI = 3.14159265359;

export default class Calculator {
    multiply(a, b) {
        return a * b;
    }
    
    divide(a, b) {
        if (b === 0) throw new Error("Division by zero");
        return a / b;
    }
}
```

```javascript
// Using the math module
import Calculator, { add, PI } from './math.js';

const calc = new Calculator();
console.log(add(5, 3));         // Output: 8
console.log(calc.multiply(4, 2)); // Output: 8
console.log(PI);                // Output: 3.14159265359
```

### 8.2 Native C Module Example

The following example demonstrates importing a C module that provides a `fib` function:

```javascript
// Importing a C module
import { fib } from "./fib.so";

console.log("fib(10) =", fib(10)); // Output: fib(10) = 55
```

Another example shows importing a `Point` class from a C module:

```javascript
// Importing a C class
import { Point } from "./point.so";

// Creating an instance of the C class
const pt = new Point(2, 3);
console.log(pt.x); // Output: 2
console.log(pt.y); // Output: 3
console.log(pt.norm()); // Output: 5 (sqrt(2^2 + 3^2))

// Extending a C class with JavaScript
class ColorPoint extends Point {
    constructor(x, y, color) {
        super(x, y);
        this.color = color;
    }
    
    get_color() {
        return this.color;
    }
}

const colorPt = new ColorPoint(4, 3, 0xff0000);
console.log(colorPt.norm()); // Output: 5 (inherited from Point)
console.log(colorPt.color);  // Output: 16711680 (0xff0000)
```

Sources: [examples/test_fib.js:1-7](), [examples/test_point.js:1-41]()

## 9. Compiling Modules with qjsc

The QuickJS compiler (`qjsc`) can compile modules into C code or standalone executables. To compile a file as a module, use the `-m` flag:

```
./qjsc -m -o my_module my_module.js
```

You can also combine multiple modules into a single executable:

```
./qjsc -m module1.js -m module2.js -o myapp main.js
```

For C modules, you can include them using the `-M` flag:

```
./qjsc -M mymodule,my_c_module -o myapp main.js
```

Sources: [README.md:217-221]()

## 10. Best Practices

- Use `.mjs` extension for ES6 modules to make the module type explicit
- Use relative paths (`./` or `../`) for local modules
- Use system module names (`std`, `os`) for built-in functionality
- Organize related functionality into cohesive modules
- Use proper error handling when loading modules, especially for dynamic imports
- When creating C modules, properly manage memory and reference counting
- Document the API of your modules, including types and possible errors

Sources: [README.md:303-309](), [README.md:175-176]()