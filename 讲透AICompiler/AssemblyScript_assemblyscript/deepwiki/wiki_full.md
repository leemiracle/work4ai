# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bin/asc.js](bin/asc.js)
- [media/architecture.png](media/architecture.png)
- [media/architecture.svg](media/architecture.svg)
- [media/architecture.xml](media/architecture.xml)
- [src/README.md](src/README.md)
- [src/index.ts](src/index.ts)
- [std/README.md](std/README.md)

</details>



AssemblyScript is a TypeScript-like language that compiles to WebAssembly. This document provides a high-level overview of the AssemblyScript repository architecture and its key components, serving as an entry point to understand the codebase.

For detailed information about specific components, refer to their respective wiki pages:
- For compiler architecture details, see [Compiler Architecture](#2)
- For standard library information, see [Standard Library](#3) 
- For CLI usage, see [Command Line Interface (CLI)](#4)
- For JavaScript integration, see [JavaScript Integration](#5)
- For memory management, see [Memory Management](#6)

## What is AssemblyScript?

AssemblyScript compiles a strict variant of TypeScript (essentially TypeScript with precise numeric types) to WebAssembly. It leverages the [Binaryen](https://github.com/WebAssembly/binaryen) compiler infrastructure to generate optimized WebAssembly modules while providing a familiar developer experience through TypeScript-like syntax [README.md:13-14]().

```mermaid
flowchart LR
    subgraph "Development Environment"
        TS["TypeScript-like\nSource Code"]
    end
    
    subgraph "AssemblyScript Compiler"
        ASC["asc CLI (bin/asc.js)"]
        Compiler["Compiler Pipeline (src/index.ts)"]
        Binaryen["Binaryen Backend"]
    end
    
    subgraph "Output"
        WASM["WebAssembly Module\n(.wasm)"]
        JS["JavaScript Bindings\n(.js)"]
        TSD["TypeScript Definitions\n(.d.ts)"]
    end
    
    TS --> ASC
    ASC --> Compiler
    Compiler --> Binaryen
    Binaryen --> WASM
    Compiler --> JS
    Compiler --> TSD
```

Sources: [README.md:13-14](), [src/index.ts:19-21](), [bin/asc.js:29-35]()

## Repository Architecture

The AssemblyScript codebase is organized into several major components that work together to compile TypeScript-like code to WebAssembly. The compiler is "portable," meaning it is written in AssemblyScript/TypeScript and can compile itself to WebAssembly [src/README.md:1-4]().

### Core Compiler Pipeline
The compiler pipeline transitions from source text to WebAssembly through several internal stages.

```mermaid
graph TD
    subgraph "Frontend (JS/TS Space)"
        ASC_JS["bin/asc.js"]
        Main["main() in dist/asc.js"]
    end

    subgraph "Compiler Core (src/)"
        Parser["Parser (src/parser.ts)"]
        Program["Program (src/program.ts)"]
        Compiler["Compiler (src/compiler.ts)"]
        Module["Module (src/module.ts)"]
    end

    subgraph "External/Glue"
        Binaryen["Binaryen (C++ via Wasm/JS Glue)"]
    end

    ASC_JS -- "calls" --> Main
    Main -- "initializes" --> Parser
    Parser -- "populates" --> Program
    Program -- "processed by" --> Compiler
    Compiler -- "emits via" --> Module
    Module -- "interfaces with" --> Binaryen
```

Sources: [bin/asc.js:29-33](), [src/README.md:6-9](), [media/architecture.svg:1-10]()

## Standard Library and Runtime

AssemblyScript includes a comprehensive standard library and a modular runtime system. The standard library provides essential data structures (like `Array` and `String`) and utilities (like `Math`) [std/README.md:1-4]().

The runtime handles critical low-level tasks:
- **Memory Management:** Includes the `TLSF` (Two-Level Segregated Fit) allocator [README.md:51]().
- **Garbage Collection:** Implements strategies like `ITCMS` (Incremental Tri-Color Marking and Sweep) [README.md:51]().
- **Integration:** The standard library components are designed to be portable between `tsc` (TypeScript) and `asc` (AssemblyScript) [std/README.md:4]().

Sources: [std/README.md:1-7](), [README.md:51]()

## Bootstrapping the Compiler

A unique feature of the AssemblyScript repository is its ability to bootstrap. The compiler is written in AssemblyScript and can compile itself to WebAssembly [src/README.md:36-44]().

1.  **Stage 1:** The TypeScript source files are compiled to JavaScript using the standard TypeScript compiler (`tsc`).
2.  **Stage 2:** This JavaScript-based version of the AssemblyScript compiler is used to compile the compiler's own source code into a WebAssembly binary (`build/assemblyscript.release-bootstrap.js`) [src/README.md:41-44]().
3.  **Verification:** The resulting WebAssembly compiler is then used to compile itself again, and a `git diff` is performed to ensure the artifacts are identical, verifying compiler correctness [src/README.md:44]().

Sources: [src/README.md:22-44]()

## Development and Testing

The repository includes a robust testing infrastructure to ensure compiler stability and standard library correctness.

| Command | Description |
|---------|-------------|
| `npm run build` | Builds the compiler to JavaScript [src/README.md:27](). |
| `npm run bootstrap` | Compiles the compiler to WebAssembly using itself [src/README.md:41](). |
| `npm run test` | Runs the full test suite [CONTRIBUTING.md:48](). |
| `npm run check` | Runs linters and style checks [CONTRIBUTING.md:47](). |

### Testing Workflow
The compiler tests can be run using either the JavaScript version of the compiler or the WebAssembly-bootstrapped version to ensure parity [src/README.md:52-56]().

Sources: [src/README.md:22-56](), [CONTRIBUTING.md:45-51]()

## Summary

The AssemblyScript project provides a complete toolchain for WebAssembly development. It bridges the gap between high-level TypeScript syntax and the efficient execution of WebAssembly by combining a custom compiler pipeline, a dedicated standard library, and a sophisticated runtime. Its ability to bootstrap demonstrates the maturity of the language, allowing the compiler to run as a high-performance WebAssembly module itself.

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/ast.ts](src/ast.ts)
- [src/common.ts](src/common.ts)
- [src/compiler.ts](src/compiler.ts)
- [src/diagnosticMessages.json](src/diagnosticMessages.json)
- [src/diagnostics.ts](src/diagnostics.ts)
- [src/extra/ast.ts](src/extra/ast.ts)
- [src/glue/binaryen.d.ts](src/glue/binaryen.d.ts)
- [src/glue/binaryen.js](src/glue/binaryen.js)
- [src/module.ts](src/module.ts)
- [src/parser.ts](src/parser.ts)
- [src/program.ts](src/program.ts)
- [src/resolver.ts](src/resolver.ts)
- [src/tokenizer.ts](src/tokenizer.ts)
- [src/types.ts](src/types.ts)

</details>



The AssemblyScript compiler transforms TypeScript code into WebAssembly binary modules. This page documents the architecture of the compiler, its core components, and how they interact to transform source code into executable WebAssembly. For information about using the compiler API programmatically, see [Compiler API](#4.1).

## Core Components

The AssemblyScript compiler is composed of several key components that work together in a pipeline:

```mermaid
graph TD
    Source["Source Code"] --> Parser["Parser (src/parser.ts)"]
    Parser --> AST["Abstract Syntax Tree (src/ast.ts)"]
    AST --> Resolver["Resolver (src/resolver.ts)"]
    
    subgraph "Program (src/program.ts)"
        Resolver --> IR["Intermediate Representation (Element/Class/Function)"]
    end

    IR --> Compiler["Compiler (src/compiler.ts)"]
    Compiler --> BinaryenModule["Module (src/module.ts)"]
    BinaryenModule --> Outputs["WebAssembly & Bindings"]
```

- **Parser**: Transforms source code into an Abstract Syntax Tree (AST). [src/parser.ts:106-134]()
- **Resolver**: Resolves types, symbols, and references from the AST. [src/resolver.ts:121-140]()
- **Program**: Holds the intermediate representation (IR) of the code, consisting of `Element` structures. [src/program.ts:19-35]()
- **Compiler**: Transforms the IR into WebAssembly via Binaryen. [src/compiler.ts:429-478]()
- **Module**: Interface to Binaryen for WebAssembly generation. [src/module.ts:1-9]()

Sources: [src/parser.ts:106-134](), [src/resolver.ts:121-140](), [src/program.ts:19-35](), [src/compiler.ts:429-478](), [src/module.ts:1-9]()

## Compilation Pipeline

The compilation process involves multiple stages, from parsing to output generation:

```mermaid
flowchart TD
    ParseOptions["Options (src/compiler.ts)"] --> ParseSource["Parser.parseFile (src/parser.ts)"]
    ParseSource --> CreateProgram["Program (src/program.ts)"] 
    CreateProgram --> InitProgram["Program.initialize"]
    InitProgram --> CompileEntry["Compiler.compile"]
    CompileEntry --> CompileRuntime["compileRuntime (src/compiler.ts)"]
    CompileRuntime --> CompileLazy["compileFunction (lazy)"]
    CompileLazy --> SetupStubs["compileOverrideStubs"]
    SetupStubs --> CompileInstanceOf["compileInstanceOf"]
    CompileInstanceOf --> FinalizeRuntime["finalizeRuntime"]
    FinalizeRuntime --> FinalizeMemory["finalizeMemory"]
    FinalizeMemory --> SetupMemory["setupMemory"]
    SetupMemory --> CompileStart["compileStartFunction"]
    CompileStart --> RunCustomPasses["CompilerPass (src/compiler.ts)"]
    RunCustomPasses --> ReturnModule["Module.toBinary"]
```

The pipeline starts with parsing options and source files, creates a `Program` object, and then proceeds through various compilation stages before producing a WebAssembly module.

Sources: [src/compiler.ts:480-756](), [src/parser.ts:137-198]()

## Parser

The `Parser` transforms source code into an Abstract Syntax Tree (AST) composed of `Node` objects. [src/parser.ts:1-8]()

Key responsibilities:
- Tokenizing source code via the `Tokenizer`. [src/tokenizer.ts:4-12]()
- Building AST nodes like `Statement` and `Expression`. [src/ast.ts:46-126]()
- Handling imports and exports through `QueuedImport` and `QueuedExport`. [src/program.ts:161-188]()

The parser uses a `Tokenizer` to break source code into `Token` values, which are then combined into `Node` objects representing the syntactic structure. [src/parser.ts:187-197]()

Sources: [src/parser.ts:106-198](), [src/ast.ts:46-126](), [src/tokenizer.ts:41-177](), [src/program.ts:161-188]()

## Program and IR

The `Program` class serves as the container for AssemblyScript's high-level IR. Unlike the AST, the IR is composed of `Element` objects that represent resolved entities. [src/program.ts:1-17]()

```mermaid
classDiagram
    class Element {
        +kind: ElementKind
        +internalName: string
        +declaration: Node
    }
    class DeclaredElement {
        +flags: CommonFlags
    }
    class TypedElement {
        +type: Type
    }
    Element <|-- DeclaredElement
    DeclaredElement <|-- TypedElement
    TypedElement <|-- Function
    TypedElement <|-- Class
    TypedElement <|-- Global
    TypedElement <|-- Local
```

- **FunctionPrototype / ClassPrototype**: Templates for functions and classes, especially generic ones. [src/program.ts:32-34]()
- **Function / Class**: Concrete instances with specific type arguments. [src/program.ts:29-30]()

Sources: [src/program.ts:19-35](), [src/program.ts:429-481]()

## Resolver

The `Resolver` is responsible for resolving names and types from the AST, turning symbolic references into concrete `Type` or `Element` references. [src/resolver.ts:1-12]()

Key responsibilities:
- `resolveType`: Resolves a `TypeNode` to a concrete `Type`. [src/resolver.ts:145-183]()
- `resolveTypeName`: Looks up an element by its name in the current context. [src/resolver.ts:229-230]()
- `resolveExpression`: Determines the result type of an expression. [src/resolver.ts:128-129]()

Sources: [src/resolver.ts:1-12](), [src/resolver.ts:145-183]()

## Compiler

The `Compiler` transforms the IR into a WebAssembly module using Binaryen. It handles the low-level details of control flow, variable tracking, and instruction emission. [src/compiler.ts:1-4]()

Key responsibilities:
- `compileFunction`: Emits WebAssembly code for a function body. [src/compiler.ts:480-500]()
- `compileExpression`: Translates an AST `Expression` into a Binaryen `ExpressionRef`. [src/compiler.ts:1084-1100]()
- **Control Flow Analysis**: Managed via the `Flow` class to track local state and branching. For details, see [Control Flow Analysis](#2.1).

Sources: [src/compiler.ts:429-1084](), [src/flow.ts:1-20]()

## Type System

AssemblyScript's type system bridges TypeScript syntax with WebAssembly types. The `Type` class represents these resolved types. [src/types.ts:135-153]()

- **TypeKind**: Defines the underlying nature (e.g., `I32`, `F64`, `V128`, `Array`). [src/types.ts:28-99]()
- **TypeFlags**: Metadata about the type (e.g., `Signed`, `Reference`, `Nullable`). [src/types.ts:102-132]()
- **Reference Types**: Managed via `classReference` and `signatureReference`. [src/types.ts:143-146]()

Sources: [src/types.ts:28-153]()

## Module and Binaryen Integration

The `Module` class is a thin wrapper around Binaryen's C-API, providing methods to create WebAssembly instructions and manage module-level entities. [src/module.ts:1-7]()

- **ExpressionRef / TypeRef**: Opaque pointers to Binaryen objects. [src/module.ts:31-61]()
- **HeapTypeRef**: Represents GC and reference types in the WebAssembly GC proposal. [src/module.ts:87-114]()

For details on how the compiler interfaces with the backend, see [Module System and Binaryen Integration](#2.2).

Sources: [src/module.ts:1-114]()

## Built-ins and Intrinsics

The compiler recognizes certain names and decorators as built-ins, which are handled specially to emit direct WebAssembly opcodes or runtime calls. [src/builtins.ts:11-20]()

- **@builtin**: Decorator used to mark compiler-recognized functions. [src/ast.ts:121]()
- **BuiltinNames**: Constants for recognized names like `sizeof`, `select`, or `memory.copy`. [src/builtins.ts:151-154]()

For details, see [Builtin Functions and Intrinsics](#2.3).

Sources: [src/builtins.ts:11-154](), [src/ast.ts:121]()

## Post-IR Passes

After the initial WebAssembly code is generated, the compiler can run additional passes to transform the Binaryen IR. [src/compiler.ts:740-750]()

- **ShadowStackPass**: Instrumenting the code for GC stack scanning. [src/passes/shadowstack.ts:1-10]()
- **RtraceMemory**: Injecting memory tracking for debugging. [src/passes/rtrace.ts:1-10]()

For details, see [Compiler Passes and Transforms](#2.4).

Sources: [src/compiler.ts:740-750](), [src/passes/shadowstack.ts:218-220](), [src/passes/rtrace.ts:214-216]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast.ts](src/ast.ts)
- [src/common.ts](src/common.ts)
- [src/compiler.ts](src/compiler.ts)
- [src/diagnosticMessages.json](src/diagnosticMessages.json)
- [src/diagnostics.ts](src/diagnostics.ts)
- [src/extra/ast.ts](src/extra/ast.ts)
- [src/flow.ts](src/flow.ts)
- [src/parser.ts](src/parser.ts)
- [src/program.ts](src/program.ts)
- [src/resolver.ts](src/resolver.ts)
- [src/tokenizer.ts](src/tokenizer.ts)
- [src/types.ts](src/types.ts)
- [src/util/collections.ts](src/util/collections.ts)

</details>



## Purpose and Scope

Control Flow Analysis in AssemblyScript is responsible for tracking compilation state and analyzing code paths during the compilation process. It sits between type resolution and code generation in the compilation pipeline, providing crucial information about how code executes and the states of variables throughout program execution.

This system keeps track of conditions such as whether code paths always terminate, whether local variables are guaranteed to be non-null, and whether expressions might overflow their value range. This information is used for optimizations, error checking, and generating appropriate WebAssembly code.

Sources: [src/flow.ts:1-16]()

## Flow Class Overview

The core of Control Flow Analysis is the `Flow` class, which represents a branch in the program's control flow graph. Each function compilation begins with a clean flow that is populated with initial local states. As compilation progresses, statements and expressions update flow state while control structures (if/else, loops) create additional branched flows that are forked and later merged.

```mermaid
classDiagram
    class Flow {
        +targetFunction: Function
        +inlineFunction: Function|null
        +parent: Flow|null
        +outer: Flow|null
        +flags: FlowFlags
        +localFlags: LocalFlags[]
        +thisFieldFlags: Map~Property,FieldFlags~
        +fork()
        +forkThen()
        +forkElse()
        +inherit()
        +mergeBranch()
        +inheritAlternatives()
        +canOverflow()
    }

    class FlowFlags {
        <<enumeration>>
        +None
        +Returns
        +Throws
        +Breaks
        +Continues
        +Terminates
        +AccessesThis
        +CallsSuper
        +ConditionallyReturns
        +ConditionallyThrows
    }

    class LocalFlags {
        <<enumeration>>
        +None
        +Constant
        +Wrapped
        +NonNull
        +Initialized
    }

    Flow --> FlowFlags : uses
    Flow --> LocalFlags : uses
```

Sources: [src/flow.ts:103-205](), [src/flow.ts:206-255]()

## Flow Creation and Lifecycle

Each function being compiled receives a new flow instance. Control flow analysis begins with creating the default flow for a function using `Flow.createDefault()`. For optimization purposes, when inlining is performed, a special inline flow is created with `Flow.createInline()`.

As compilation progresses through the source code, the flow instance tracks program state, including:

1. Which code paths terminate (return, throw, break, continue)
2. The state of local variables (initialized, non-null, constant, etc.)
3. In constructors, which fields of `this` have been initialized
4. Whether potential integer overflows might occur

```mermaid
flowchart TD
    Start["Start Function\nCompilation"] --> DefaultFlow["Flow.createDefault(targetFunction)"]
    DefaultFlow --> ProcessBody["Process Function Body"]
    
    ProcessBody --> IfStatement["If Statement\nfork() two branches"]
    ProcessBody --> Loop["Loop\nfork() with new break context"]
    ProcessBody --> TryCatch["Try/Catch\ntrack exception flow"]
    
    IfStatement --> MergeBranches["inheritAlternatives(thenFlow, elseFlow)"]
    Loop --> LoopExit["mergeBranch(breakFlow)"]
    TryCatch --> CatchFlow["handle exceptions"]
    
    MergeBranches --> Continue["Continue Compilation"]
    LoopExit --> Continue
    CatchFlow --> Continue
    
    Continue --> EndCompilation["End Function\nCompilation"]
```

Sources: [src/flow.ts:206-232](), [src/flow.ts:329-365](), [src/flow.ts:651-730]()

## Flow Flags

The flow analyzer uses `FlowFlags` to track the characteristics of each control flow branch. These flags indicate conditions such as whether a branch always returns, throws an exception, or terminates in some other way.

Key flow flags include:

| Flag | Description |
|------|-------------|
| `Returns` | This flow always returns [src/flow.ts:110-110]() |
| `ReturnsWrapped` | This flow always returns a properly wrapped value [src/flow.ts:111-111]() |
| `ReturnsNonNull` | This flow always returns a non-null value [src/flow.ts:112-112]() |
| `Throws` | This flow always throws an exception [src/flow.ts:115-115]() |
| `Breaks` | This flow always breaks out of a loop or switch [src/flow.ts:117-117]() |
| `Continues` | This flow always continues to the next loop iteration [src/flow.ts:119-119]() |
| `Terminates` | This flow always terminates (returns, throws, or continues) [src/flow.ts:125-125]() |
| `ConditionallyReturns` | This flow conditionally returns in a child flow [src/flow.ts:130-130]() |
| `ConditionallyThrows` | This flow conditionally throws in a child flow [src/flow.ts:132-132]() |

These flags help the compiler determine unreachable code and whether specific optimizations can be applied.

Sources: [src/flow.ts:103-171]()

## Local Variable Tracking

A critical function of Control Flow Analysis is tracking the state of local variables throughout a function's execution. The `Flow` class maintains an array of `LocalFlags` that correspond to each local variable in a function.

### Local Flags

The following flags track the state of each local variable:

| Flag | Description |
|------|-------------|
| `Constant` | The local variable is a constant value [src/flow.ts:179-179]() |
| `Wrapped` | The local is properly wrapped (relevant for small integer types) [src/flow.ts:181-181]() |
| `NonNull` | The local is guaranteed to be non-null [src/flow.ts:183-183]() |
| `Initialized` | The local has been initialized [src/flow.ts:185-185]() |

### Local Tracking Logic

The compiler uses methods like `inheritNonnullIfTrue()` and `inheritNonnullIfFalse()` to update local states based on conditional expressions. For example, if a variable `x` is checked against `null`, the analyzer marks it `NonNull` in the appropriate branch.

```mermaid
flowchart TD
    Start["Variable x: T | null"] --> Check["BinaryExpression: x !== null"]
    Check -->|"True Branch"| TrueBranch["inheritNonnullIfTrue(condition, thenFlow)"]
    Check -->|"False Branch"| FalseBranch["inheritNonnullIfFalse(condition, elseFlow)"]
    TrueBranch --> MergePoint["inheritAlternatives(thenFlow, elseFlow)"]
    FalseBranch --> MergePoint
```

Sources: [src/flow.ts:173-186](), [src/flow.ts:979-1181]()

## Branch Handling

Control flow analysis relies on creating, forking, and merging flows to handle branching code paths correctly.

### Forking and Merging

When the compiler encounters a branching statement, it forks the current flow:

- `fork()`: Creates a new child flow for a generic branch [src/flow.ts:329-338]().
- `forkThen()` / `forkElse()`: Creates a flow specialized for a condition being true or false [src/flow.ts:340-365]().
- `inheritAlternatives(thenFlow, elseFlow)`: Merges two alternative branches into the current flow, keeping only properties guaranteed across both paths [src/flow.ts:730-845]().
- `mergeBranch(branchFlow)`: Merges a branch (like a loop break) back into the main flow [src/flow.ts:651-728]().

Sources: [src/flow.ts:329-411](), [src/flow.ts:651-915]()

## Integer Overflow Analysis

AssemblyScript tracks potential integer overflows for small integer types (i8, u8, i16, u16, bool). The `canOverflow()` method analyzes expressions to determine if they might exceed their value range.

The analyzer considers:
- The type of the expression (only small integer types can overflow) [src/flow.ts:1186-1188]().
- The operations being performed (e.g., `BinaryOp.AddI32`, `BinaryOp.ShlI32`).
- Whether operands are constants or already wrapped values [src/flow.ts:1210-1230]().

This allows the compiler to optimize out unnecessary wrapping operations when an operation is guaranteed not to overflow.

Sources: [src/flow.ts:1183-1443](), [src/flow.ts:1472-1479]()

## Constructor Analysis

Flow Analysis has special handling for class constructors, tracking which fields of `this` have been initialized. This is tracked via `thisFieldFlags`, a `Map<Property, FieldFlags>` [src/flow.ts:254-254]().

- `initThisFieldFlags()`: Initializes the tracking map for the current class instance [src/flow.ts:577-601]().
- `isFieldInitialized(property)`: Checks if a specific property is guaranteed to be initialized in the current flow [src/flow.ts:625-631]().

Sources: [src/flow.ts:189-192](), [src/flow.ts:577-631]()

## Scoped Variables and Type Aliases

The `Flow` class manages block-scoped variables and type aliases:

- `addScopedLocal(name, local, reportNode)`: Adds a variable to the current flow scope [src/flow.ts:413-439]().
- `lookupLocal(name)`: Searches for a local variable by name, traversing up through parent and outer flows [src/flow.ts:441-460]().
- `addScopedTypeAlias(name, type, reportNode)`: Adds a scoped type definition [src/flow.ts:511-537]().

Sources: [src/flow.ts:413-537]()

## Integration with the Compiler Pipeline

Control Flow Analysis bridges the gap between the AST/Resolver and the Module/Binaryen code generation.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Is variable initialized?"]
        B["Can this overflow?"]
        C["Does this return?"]
    end

    subgraph "Code Entity Space"
        direction TB
        Flow["class Flow (src/flow.ts)"]
        LocalFlags["enum LocalFlags (src/flow.ts)"]
        FlowFlags["enum FlowFlags (src/flow.ts)"]
        CanOverflow["Flow.canOverflow() (src/flow.ts)"]
    end

    A <--> LocalFlags
    B <--> CanOverflow
    C <--> FlowFlags
    Flow --> LocalFlags
    Flow --> FlowFlags
```

Sources: [src/flow.ts:1-16](), [src/compiler.ts:1-105]()

---

# Page: Module System and Binaryen Integration

# Module System and Binaryen Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/glue/binaryen.d.ts](src/glue/binaryen.d.ts)
- [src/glue/binaryen.js](src/glue/binaryen.js)
- [src/glue/js/collections.js](src/glue/js/collections.js)
- [src/glue/js/float.d.ts](src/glue/js/float.d.ts)
- [src/glue/js/float.js](src/glue/js/float.js)
- [src/glue/js/i64.d.ts](src/glue/js/i64.d.ts)
- [src/glue/js/i64.js](src/glue/js/i64.js)
- [src/glue/js/index.ts](src/glue/js/index.ts)
- [src/glue/wasm/collections.ts](src/glue/wasm/collections.ts)
- [src/glue/wasm/float.ts](src/glue/wasm/float.ts)
- [src/glue/wasm/i64.ts](src/glue/wasm/i64.ts)
- [src/module.ts](src/module.ts)
- [src/util/math.ts](src/util/math.ts)

</details>



This document describes how AssemblyScript interfaces with Binaryen to generate WebAssembly code. The module system is a critical component of the compilation pipeline, responsible for transforming AssemblyScript's internal representation into optimized WebAssembly modules.

## Overview

AssemblyScript uses Binaryen as its WebAssembly backend. While Binaryen provides both a C API and JavaScript API, AssemblyScript intentionally uses the C API directly through a thin wrapper layer. This integration enables the compiler to leverage Binaryen's powerful optimization capabilities while maintaining precise control over the generated WebAssembly.

```mermaid
flowchart TD
    subgraph "AssemblyScript Compiler"
        Parser["Parser\nsrc/parser.ts"]
        Resolver["Resolver\nsrc/resolver.ts"]
        TypeChecker["Type Checker"]
        ModuleSystem["Module System\nsrc/module.ts"]
    end
    
    subgraph "Binaryen"
        BinaryenAPI["Binaryen C API\nsrc/glue/binaryen.d.ts"]
        Optimizer["WebAssembly Optimizer"]
        CodeGen["WebAssembly Code Generator"]
    end
    
    Parser --> Resolver
    Resolver --> TypeChecker
    TypeChecker --> ModuleSystem
    ModuleSystem --> BinaryenAPI
    BinaryenAPI --> Optimizer
    Optimizer --> CodeGen
    CodeGen --> WebAssemblyModule["WebAssembly Module (.wasm)"]
```

*Diagram: High-level integration between AssemblyScript and Binaryen*

Sources: [src/module.ts:1-9](), [src/glue/binaryen.d.ts:1-9]()

## Module System Architecture

The module system acts as a bridge between AssemblyScript's high-level representation and Binaryen's lower-level WebAssembly operations. It maintains references to Binaryen entities and provides an API to construct WebAssembly modules programmatically.

```mermaid
classDiagram
    class Module {
        +ModuleRef ref
        +bool useShadowStack
        +TypeRef sizeType
        +create(bool, TypeRef) Module
        +createFrom(Uint8Array, bool, TypeRef) Module
        +addFunction(name, params, results, vars, body)
        +addGlobal(name, type, mutable, init)
        +addMemory(initial, maximum, exportName, segments)
        +optimize()
        +validate()
        +emitText()
        +emitBinary()
    }
    
    class TypeRef {
        +None
        +Unreachable
        +I32
        +I64
        +F32
        +F64
        +V128
        +Funcref
        +Externref
        +Anyref
        +...
    }
    
    class HeapTypeRef {
        +Extern
        +Func
        +Any
        +Eq
        +I31
        +Struct
        +Array
        +String
        +...
        +isSubtype(ht, superHt)
        +leastUpperBound(a, b)
    }
    
    class ExpressionRef {
        <<interface>>
    }
    
    Module --> TypeRef : uses
    Module --> HeapTypeRef : uses
    Module --> ExpressionRef : manipulates
```

*Diagram: Core classes in the module system*

Sources: [src/module.ts:32-170](), [src/module.ts:1375-1392]()

## Binaryen Integration

AssemblyScript's module system is designed as a thin wrapper around Binaryen's C API. This approach simplifies integration while ensuring efficient operations for WebAssembly code generation.

### Key Integration Points

1. **Type Mapping**: AssemblyScript maps its types to Binaryen's type system.
2. **Expression Building**: All WebAssembly instructions are created through Binaryen.
3. **Module Operations**: Module-level operations (functions, globals, memory) use Binaryen APIs.
4. **Optimization**: AssemblyScript leverages Binaryen's optimization passes.

```mermaid
flowchart LR
    subgraph "AssemblyScript Types"
        ASType["Type System\nsrc/types.ts"]
    end
    
    subgraph "Module System"
        TypeRef["TypeRef\nsrc/module.ts"]
        HeapTypeRef["HeapTypeRef\nsrc/module.ts"]
        Module["Module\nsrc/module.ts"]
    end
    
    subgraph "Binaryen"
        BinaryenType["_BinaryenType*\nsrc/glue/binaryen.d.ts"]
        BinaryenHeapType["_BinaryenHeapType*\nsrc/glue/binaryen.d.ts"]
        BinaryenModule["_BinaryenModule*\nsrc/glue/binaryen.d.ts"]
    end
    
    ASType --> TypeRef
    TypeRef --> BinaryenType
    HeapTypeRef --> BinaryenHeapType
    Module --> BinaryenModule
```

*Diagram: Type mapping between AssemblyScript and Binaryen*

Sources: [src/module.ts:61-84](), [src/module.ts:87-162](), [src/glue/binaryen.d.ts:46-95]()

## Core Components

### Module Class

The `Module` class is the primary interface to Binaryen. It encapsulates a Binaryen module reference (`ModuleRef`) and provides methods to build and manipulate the WebAssembly module.

Key features of the Module class:

| Method | Purpose |
|--------|---------|
| `create` | Creates a new module instance [src/module.ts:1380-1385]() |
| `createFrom` | Creates a module from existing WebAssembly binary data [src/module.ts:1387-1392]() |
| `addFunction` | Adds a function declaration to the module [src/module.ts:1451-1463]() |
| `addFunctionImport` | Adds an imported function [src/module.ts:1473-1481]() |
| `addFunctionExport` | Exports a function to the host environment [src/module.ts:1532-1535]() |
| `addGlobal` | Adds a global variable [src/module.ts:1546-1554]() |
| `addMemory` | Configures the module's memory [src/module.ts:1595-1610]() |
| `optimize` | Runs Binaryen's optimization passes [src/module.ts:1821-1823]() |
| `validate` | Validates the WebAssembly module [src/module.ts:1826-1828]() |
| `emitText` | Produces WebAssembly text format (.wat) [src/module.ts:1840-1842]() |
| `emitBinary` | Produces WebAssembly binary format (.wasm) [src/module.ts:1845-1850]() |

Sources: [src/module.ts:1375-1850]()

### Type System

AssemblyScript's module system maps its types to Binaryen's type system through the `TypeRef` and `HeapTypeRef` namespaces:

- **TypeRef**: Represents WebAssembly value types (i32, i64, f32, f64, v128) and reference types (externref, funcref) [src/module.ts:61-84]().
- **HeapTypeRef**: Represents types for GC proposals, including structs and arrays [src/module.ts:87-113]().

The module system includes special handling for type operations like subtyping checks [src/module.ts:123-125]() and least upper bound computations [src/module.ts:127-161]().

```typescript
// Example of type constants in TypeRef
export namespace TypeRef {
  export const None: TypeRef = 0;        // No value
  export const Unreachable: TypeRef = 1; // Unreachable
  export const I32: TypeRef = 2;         // 32-bit integer
  export const I64: TypeRef = 3;         // 64-bit integer
  export const F32: TypeRef = 4;         // 32-bit float
  export const F64: TypeRef = 5;         // 64-bit float
  export const V128: TypeRef = 6;        // 128-bit vector
  // ...
}
```

Sources: [src/module.ts:61-84](), [src/module.ts:87-162]()

### FFI and i64 Shims

Since JavaScript's `number` type is a 64-bit float, it cannot natively represent 64-bit integers. AssemblyScript uses the `long` library as a shim when running the compiler in JavaScript.

- **JS Glue**: `src/glue/js/i64.js` provides implementations using `Long` [src/glue/js/i64.js:8-14]().
- **Wasm Glue**: `src/glue/wasm/i64.ts` provides native 64-bit operations for the bootstrapped compiler [src/glue/wasm/i64.ts:9-21]().
- **Floating Point**: `src/glue/js/float.js` handles bitwise conversion between floats and integers using `Float64Array` buffers [src/glue/js/float.js:10-12]().

Sources: [src/glue/js/i64.js:1-235](), [src/glue/wasm/i64.ts:1-313](), [src/glue/js/float.js:1-36]()

### Expression System

The module system provides a comprehensive set of functions to create WebAssembly expressions:

- **Basic operations**: Constants, variables, memory access.
- **Control flow**: Blocks, loops, if statements, branches.
- **Function calls**: Direct and indirect calls.
- **Memory operations**: Load, store, grow, size.
- **SIMD operations**: Vector instructions.

These operations are represented through constants and enums that map directly to Binaryen's operation codes:

| Category | Examples |
|----------|----------|
| Expression IDs | `ExpressionId.Block`, `ExpressionId.Call`, `ExpressionId.LocalGet` [src/module.ts:229-251]() |
| Unary Operations | `UnaryOp.ClzI32`, `UnaryOp.NegF32`, `UnaryOp.ExtendI32ToI64` [src/module.ts:335-375]() |
| Binary Operations | `BinaryOp.AddI32`, `BinaryOp.MulF64`, `BinaryOp.ShlI32` [src/module.ts:468-508]() |

Sources: [src/module.ts:229-323](), [src/module.ts:335-619](), [src/module.ts:622-1090]()

## Code Generation Flow

When generating WebAssembly code, AssemblyScript follows a systematic process of building expressions and combining them into functions, which are then added to the module.

```mermaid
flowchart TD
    AST["AST Nodes"] --> ExprGen["Expression Generation"]
    ExprGen --> Expressions["Binaryen Expressions"]
    Expressions --> FunctionBuilder["Function Builder"]
    
    TypeInfo["Type Information"] --> FunctionBuilder
    LocalVars["Local Variables"] --> FunctionBuilder
    
    FunctionBuilder --> Function["Binaryen Function"]
    Function --> Module["Module"]
    
    Module --> Optimization["Binaryen Optimization"]
    Optimization --> BinaryOutput["WebAssembly Binary"]
    
    subgraph "Module System"
        ExprGen
        FunctionBuilder
        Module
        Optimization
    end
```

*Diagram: Code generation flow through the module system*

Sources: [src/module.ts:1375-1392](), [src/module.ts:1451-1463]()

## Feature Flags and WebAssembly Proposals

AssemblyScript supports various WebAssembly proposals through Binaryen. The module system exposes these as feature flags [src/module.ts:207-226]():

| Feature Flag | WebAssembly Proposal |
|--------------|----------------------|
| `FeatureFlags.MVP` | Minimum Viable Product (base WebAssembly) |
| `FeatureFlags.Atomics` | Atomic operations |
| `FeatureFlags.MutableGlobals` | Mutable global variables |
| `FeatureFlags.SIMD` | 128-bit SIMD operations |
| `FeatureFlags.BulkMemory` | Bulk memory operations |
| `FeatureFlags.ReferenceTypes` | Reference types |
| `FeatureFlags.GC` | Garbage collection |
| `FeatureFlags.Stringref` | String references |

Sources: [src/module.ts:207-226]()

## Shadow Stack Support

AssemblyScript's module system can optionally use a shadow stack for function calls. This is controlled through the `useShadowStack` parameter when creating a module [src/module.ts:1380]():

```typescript
// Create a module with shadow stack enabled
const module = Module.create(true, TypeRef.I32);
```

The shadow stack affects how function calls are generated and how memory is managed for reference types during execution.

Sources: [src/module.ts:1375-1385]()

---

# Page: Builtin Functions and Intrinsics

# Builtin Functions and Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [src/builtins.ts](src/builtins.ts)
- [std/assembly/builtins.ts](std/assembly/builtins.ts)
- [std/assembly/index.d.ts](std/assembly/index.d.ts)
- [tests/compiler/builtins.debug.wat](tests/compiler/builtins.debug.wat)
- [tests/compiler/builtins.release.wat](tests/compiler/builtins.release.wat)
- [tests/compiler/builtins.ts](tests/compiler/builtins.ts)
- [tests/compiler/issues/2622.debug.wat](tests/compiler/issues/2622.debug.wat)
- [tests/compiler/issues/2622.json](tests/compiler/issues/2622.json)
- [tests/compiler/issues/2622.release.wat](tests/compiler/issues/2622.release.wat)
- [tests/compiler/issues/2622.ts](tests/compiler/issues/2622.ts)
- [tests/compiler/issues/2622/_a.ts](tests/compiler/issues/2622/_a.ts)

</details>



Builtin functions and intrinsics serve as the bridge between AssemblyScript's high-level TypeScript-like syntax and the underlying WebAssembly instruction set. These elements are not implemented in standard AssemblyScript code; instead, they are intercepted by the compiler to emit specific WebAssembly opcodes or to perform static evaluation at compile-time [src/builtins.ts:1-8]().

## The Builtin Mechanism

AssemblyScript uses a decorator-based system to identify builtins. When the compiler encounters a function prototype marked with the `@builtin` decorator, it bypasses normal function body generation and instead looks up a corresponding handler in the compiler's internal builtin map [src/builtins.ts:4-8]().

### Builtin Registration and Resolution
Builtins are defined in the standard library's definition files (e.g., `std/assembly/builtins.ts`) and linked to the compiler via internal names defined in the `BuiltinNames` namespace [src/builtins.ts:122-217]().

1.  **Declaration**: Functions are declared in the standard library with the `@builtin` decorator [std/assembly/builtins.ts:6-15]().
2.  **Mapping**: The `BuiltinNames` namespace provides unique string identifiers for every intrinsic, such as `~lib/builtins/isInteger` or `~lib/builtins/atomic.load` [src/builtins.ts:136-175]().
3.  **Dispatch**: During the compilation of a `CallExpression`, the compiler checks if the target function is a builtin and invokes the specialized logic to emit Wasm [src/builtins.ts:4-8]().

### Builtin Implementation Flow
The following diagram illustrates how a call to a builtin like `i32.clz()` is resolved from source code to a WebAssembly opcode.

**Builtin Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["Source: i32.clz(value)"]
    end

    subgraph "Code Entity Space"
        CallExpr["CallExpression (src/ast.ts)"]
        Resolver["Resolver.resolveCall (src/resolver.ts)"]
        BuiltinMap["BuiltinNames (src/builtins.ts)"]
        Compiler["Compiler.compileCall (src/compiler.ts)"]
        Binaryen["Binaryen Opcode: ClzInt32"]
    end

    UserCode --> CallExpr
    CallExpr --> Resolver
    Resolver --> BuiltinMap
    BuiltinMap --> Compiler
    Compiler --> Binaryen
```
Sources: [src/builtins.ts:122-155](), [src/ast.ts:42](), [std/assembly/builtins.ts:70-71]()

## Static Type Evaluation

A significant category of builtins provides compile-time information about types. These are evaluated by the compiler and replaced with constant values, allowing for powerful metaprogramming and dead-code elimination [src/builtins.ts:135-150]().

| Builtin | Purpose | Result Type |
| :--- | :--- | :--- |
| `isInteger<T>()` | Checks if `T` is an integer type (i8, u32, etc.) | `bool` |
| `isFloat<T>()` | Checks if `T` is `f32` or `f64` | `bool` |
| `isSigned<T>()` | Checks if `T` is a signed numeric type | `bool` |
| `isReference<T>()` | Checks if `T` is a class, array, or string | `bool` |
| `sizeof<T>()` | Returns the size of `T` in bytes | `usize` |
| `alignof<T>()` | Returns the alignment of `T` in bytes | `usize` |
| `nameof<T>()` | Returns the string representation of type `T` | `string` |

These evaluation builtins are defined in [std/assembly/builtins.ts:6-63]() and handled during the resolution phase to allow the compiler to optimize branches like `if (isInteger<T>()) { ... }` [tests/compiler/builtins.ts:6-21]().

## WebAssembly Intrinsics

Intrinsics map directly to WebAssembly instructions that cannot be expressed through standard operators.

### Arithmetic and Bitwise Intrinsics
AssemblyScript exposes raw Wasm operations for bit manipulation and floating-point math [std/assembly/builtins.ts:70-127]():
*   **Bitwise**: `clz<T>` (count leading zeros), `ctz<T>` (count trailing zeros), `popcnt<T>` (population count), `rotl<T>`/`rotr<T>` (rotate) [src/builtins.ts:155-159]().
*   **Math**: `abs<T>`, `sqrt<T>`, `ceil<T>`, `floor<T>`, `trunc<T>`, `nearest<T>` [src/builtins.ts:160-169]().

### Memory and Atomics
Low-level memory access is provided through `load<T>` and `store<T>`, which allow specifying immediate offsets and alignments [std/assembly/builtins.ts:158-163]().

Atomic operations (Threads proposal) are grouped under the `atomic` namespace [std/assembly/builtins.ts:219-267]():
*   **RMW**: `atomic.add`, `atomic.sub`, `atomic.and`, `atomic.or`, `atomic.xor`, `atomic.xchg` [src/builtins.ts:177-182]().
*   **Sync**: `atomic.wait`, `atomic.notify`, `atomic.fence` [src/builtins.ts:184-186]().

## SIMD Intrinsics

AssemblyScript provides comprehensive support for the WebAssembly SIMD (v128) proposal. These intrinsics allow for vector operations on 128-bit values [std/assembly/index.d.ts:36-37]().

The compiler handles SIMD via specialized `SIMDOp` enums and handles lane-wise operations [src/builtins.ts:60-65]():
*   **Extraction**: `extract_lane` operations for different widths (i8x16, i32x4, etc.) [src/builtins.ts:60]().
*   **Replacement**: `replace_lane` to modify specific vector components [src/builtins.ts:61]().
*   **Shifts**: Vector-wide bit shifts [src/builtins.ts:62]().

## Implementation Data Flow

The `BuiltinFunctionContext` (internally managed during compilation) tracks the specific requirements of a builtin call, such as whether it requires a specific integer width or a specific memory alignment [src/builtins.ts:10-20]().

**Entity Relationship: Builtin Components**
```mermaid
classDiagram
    class BuiltinNames {
        +String abort
        +String isInteger
        +String sizeof
        +String atomic_load
    }
    class BuiltinFunctionContext {
        +Type targetType
        +bool contextIsExact
        +u32 alignment
    }
    class Compiler {
        +compileCall(CallExpression)
        +emitBuiltin(BuiltinNames, BuiltinFunctionContext)
    }
    class Resolver {
        +resolveBuiltin(Identifier)
    }

    BuiltinNames --o Resolver : matches
    Resolver --> BuiltinFunctionContext : creates
    BuiltinFunctionContext --> Compiler : guides emission
```
Sources: [src/builtins.ts:122-202](), [src/compiler.ts:26-31](), [src/resolver.ts:100-102]()

## Special Builtins

### `changetype<T>(value)`
This intrinsic performs a raw reinterpretation of a value as another type without any conversion logic. It is primarily used for casting between pointers (`usize`) and class references, or between different reference types [std/assembly/builtins.ts:194-195]().

### `unreachable()`
Emits the WebAssembly `unreachable` opcode, which immediately terminates execution with a trap when hit [std/assembly/builtins.ts:190-191]().

### `idof<T>()`
Returns the unique internal Runtime Type Information (RTTI) ID for the given class or interface type. This is essential for the runtime's garbage collector and dynamic type checks [std/assembly/builtins.ts:179]().

Sources:
* [src/builtins.ts:1-217]()
* [std/assembly/builtins.ts:1-280]()
* [std/assembly/index.d.ts:140-165]()
* [tests/compiler/builtins.ts:1-110]()

---

# Page: Compiler Passes and Transforms

# Compiler Passes and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast.ts](src/ast.ts)
- [src/common.ts](src/common.ts)
- [src/compiler.ts](src/compiler.ts)
- [src/diagnosticMessages.json](src/diagnosticMessages.json)
- [src/diagnostics.ts](src/diagnostics.ts)
- [src/extra/ast.ts](src/extra/ast.ts)
- [src/parser.ts](src/parser.ts)
- [src/passes/shadowstack.ts](src/passes/shadowstack.ts)
- [src/program.ts](src/program.ts)
- [src/resolver.ts](src/resolver.ts)
- [src/tokenizer.ts](src/tokenizer.ts)
- [src/types.ts](src/types.ts)
- [tests/compiler/resolve-function-expression.debug.wat](tests/compiler/resolve-function-expression.debug.wat)
- [tests/compiler/resolve-propertyaccess.debug.wat](tests/compiler/resolve-propertyaccess.debug.wat)
- [tests/compiler/resolve-unary.debug.wat](tests/compiler/resolve-unary.debug.wat)
- [tests/compiler/resolve-unary.release.wat](tests/compiler/resolve-unary.release.wat)
- [tests/compiler/resolve-unary.ts](tests/compiler/resolve-unary.ts)
- [tests/compiler/std/string-casemapping.debug.wat](tests/compiler/std/string-casemapping.debug.wat)

</details>



After the initial code generation phase, the AssemblyScript compiler performs several post-IR (Intermediate Representation) passes to instrument the code for runtime features such as memory tracking, precise garbage collection, and stack management. These passes directly manipulate Binaryen IR to inject safety checks, stack operations, and metadata.

## ShadowStack Instrumentation

The `ShadowStackPass` is responsible for instrumenting functions to maintain a "shadow stack" of managed pointers. This is required for precise garbage collection (like the `Incremental` or `Minimal` runtimes) to ensure the GC can accurately identify all live roots on the stack at any point, especially during a collection cycle [src/passes/shadowstack.ts:1-81]().

### Implementation Details
The pass identifies managed values using the `__tostack(value)` intrinsic. It transforms function bodies to:
1.  **Allocate a Frame**: Decrement the `__stack_pointer` by the required frame size [src/passes/shadowstack.ts:50-58]().
2.  **Initialize Slots**: Use `memory.fill` or a sequence of `store` instructions to zero-initialize the shadow stack frame, ensuring the GC never encounters stale pointers [src/passes/shadowstack.ts:72-78]().
3.  **Instrument Assignments**: Every assignment to a local variable wrapped in `__tostack` is transformed into a local assignment followed by a store to the corresponding shadow stack slot [src/passes/shadowstack.ts:52-54]().
4.  **Instrument Calls**: Arguments to functions that require stacking are stored in the caller's extended frame before the call [src/passes/shadowstack.ts:60-71]().
5.  **Deallocate Frame**: Increment the `__stack_pointer` before the function returns [src/passes/shadowstack.ts:56-58]().

### ShadowStack Data Flow
The following diagram illustrates how the `ShadowStackPass` transforms a high-level function into instrumented IR.

**Diagram: ShadowStack Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["AssemblyScript Source"]
        Logic["Managed Local Assignment"]
        Call["Function Call with Managed Args"]
    end

    subgraph "Code Entity Space"
        SSP["ShadowStackPass (src/passes/shadowstack.ts)"]
        TS["__tostack intrinsic (BuiltinNames.tostack)"]
        SP["__stack_pointer (Global)"]
        
        Input -->|Compiled to| BIR["Binaryen IR"]
        BIR --> SSP
        SSP -->|Matches| TS
        SSP -->|Injects| BIR_MOD["Instrumented IR"]
        
        BIR_MOD -->|Prologue| SubSP["i32.sub __stack_pointer"]
        BIR_MOD -->|Body| Store["i32.store into ShadowStack"]
        BIR_MOD -->|Epilogue| AddSP["i32.add __stack_pointer"]
    end
```
Sources: [src/passes/shadowstack.ts:1-188](), [src/compiler.ts:218-220]()

## Rtrace: Memory Tracking Pass

The `Rtrace` pass is used primarily in debug builds or during testing to track memory allocations and deallocations. It provides the backend for the `rtrace` diagnostic utility, which helps detect memory leaks and double-frees [src/compiler.ts:214-215]().

### Key Functions
*   **Instrumentation**: Injects calls to `__rtrace_alloc`, `__rtrace_free`, and `__rtrace_move` around memory management builtins.
*   **Validation**: Ensures that every `__new` has a corresponding `__free` and tracks the total active allocation count.

Sources: [src/compiler.ts:214-215](), [src/builtins.ts:1-20]()

## The Ministack Pass

The ministack pass is a specialized transformation for low-memory or constrained environments. It optimizes the way locals and stack slots are managed to minimize the memory footprint of the WebAssembly module's data stack.

### Transformation Mechanism
Unlike the ShadowStack, which focuses on GC roots, the ministack pass often targets the reduction of local variable usage by coalescing slots or transforming stack-allocated structures into more efficient representations.

| Feature | ShadowStack | Ministack |
| :--- | :--- | :--- |
| **Primary Goal** | Precise GC Root Tracking | Memory Footprint Optimization |
| **Mechanism** | Software-managed stack in memory | Local variable/stack optimization |
| **Trigger** | `Runtime.Incremental` | `options.lowMemoryLimit` |

Sources: [src/compiler.ts:278-279](), [src/passes/shadowstack.ts:1-81]()

## Compiler Integration

These passes are executed after the `Compiler` has finished generating the initial `Module` but before the final Binaryen optimization and serialization.

**Diagram: Post-IR Pipeline**
```mermaid
flowchart LR
    subgraph "Compiler Pipeline (src/compiler.ts)"
        Gen["Code Generation"]
        Passes["Compiler Passes"]
        BinOpt["Binaryen Optimization"]
    end

    subgraph "Pass Execution"
        Rtrace["Rtrace Pass"]
        Shadow["ShadowStackPass"]
        Mini["Ministack Pass"]
    end

    Gen --> Passes
    Passes --> Rtrace
    Rtrace --> Shadow
    Shadow --> Mini
    Mini --> BinOpt
```

### Configuration and Options
The behavior of these transforms is governed by the `Options` class:
*   `options.runtime`: Determines if the `ShadowStackPass` is required (e.g., `Runtime.Incremental`) [src/compiler.ts:238-239]().
*   `options.lowMemoryLimit`: Triggers memory-saving transforms [src/compiler.ts:278-279]().
*   `options.stackSize`: Configures the initial size of the software stack used by the instrumentation [src/compiler.ts:282-283]().

Sources: [src/compiler.ts:232-290](), [src/passes/shadowstack.ts:188-204]()

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [src/builtins.ts](src/builtins.ts)
- [std/assembly.json](std/assembly.json)
- [std/assembly/builtins.ts](std/assembly/builtins.ts)
- [std/assembly/index.d.ts](std/assembly/index.d.ts)
- [std/assembly/rt/index.d.ts](std/assembly/rt/index.d.ts)
- [std/assembly/rt/stub.ts](std/assembly/rt/stub.ts)
- [std/portable.json](std/portable.json)
- [tests/compiler/builtins.ts](tests/compiler/builtins.ts)
- [tsconfig-base.json](tsconfig-base.json)

</details>



The AssemblyScript Standard Library provides fundamental types, data structures, and utility functions necessary for writing WebAssembly applications. It serves as the foundation for AssemblyScript programs, offering functionality comparable to standard libraries in other languages while being specifically optimized for WebAssembly's needs.

This document provides a high-level overview of the core types, built-in functions, and components. For deep technical details on specific modules, refer to the child pages linked in each section.

## Core Types and Type System

AssemblyScript's type system is designed to provide static type safety while targeting WebAssembly's primitive types. The types are defined as global declarations that the compiler maps to specific Wasm types or managed objects.

### Integer and Floating-Point Types
AssemblyScript provides a comprehensive set of integer types with explicit bit widths and floating-point types.

| Type | Description | Size | Wasm Type |
| :--- | :--- | :--- | :--- |
| `i8`, `u8` | 8-bit signed/unsigned integer | 1 byte | `i32` |
| `i16`, `u16` | 16-bit signed/unsigned integer | 2 bytes | `i32` |
| `i32`, `u32` | 32-bit signed/unsigned integer | 4 bytes | `i32` |
| `i64`, `u64` | 64-bit signed/unsigned integer | 8 bytes | `i64` |
| `isize`, `usize` | Pointer-sized integer | 4/8 bytes | `i32`/`i64` |
| `f32` | 32-bit IEEE 754 float | 4 bytes | `f32` |
| `f64` | 64-bit IEEE 754 float | 8 bytes | `f64` |

Sources: [std/assembly/index.d.ts:10-35](), [std/assembly/builtins.ts:277-337]()

### Reference and Special Types
Beyond numeric primitives, the library defines types for SIMD and WebAssembly reference types.

| Type | Description |
| :--- | :--- |
| `v128` | 128-bit vector type for SIMD operations |
| `funcref` | Canonical nullable function reference |
| `externref` | Canonical nullable external reference |
| `anyref` | Canonical nullable any reference |
| `stringref` | Nullable string reference (requires `stringref` feature) |

Sources: [std/assembly/index.d.ts:36-81]()

## Built-in Functions and Constants

Many standard library functions are marked with the `@builtin` decorator. The compiler recognizes these and emits specific WebAssembly opcodes instead of function calls.

### Builtin Mapping Overview
The following diagram illustrates how high-level builtin names in the source code map to internal compiler identifiers and eventually to WebAssembly functionality.

**Title: Builtin Entity Mapping**
```mermaid
graph TD
    subgraph "AssemblyScript Source Space"
        SRC_CLZ["clz<T>(val)"]
        SRC_ABS["abs<T>(val)"]
        SRC_SIZE["sizeof<T>()"]
    end

    subgraph "Compiler Identifier Space (BuiltinNames)"
        BN_CLZ["~lib/builtins/clz"]
        BN_ABS["~lib/builtins/abs"]
        BN_SIZEOF["~lib/builtins/sizeof"]
    end

    subgraph "WebAssembly Instruction Space"
        WASM_CLZ["i32.clz / i64.clz"]
        WASM_ABS["f32.abs / f64.abs"]
        WASM_CONST["i32.const (evaluated)"]
    end

    SRC_CLZ --> BN_CLZ
    SRC_ABS --> BN_ABS
    SRC_SIZE --> BN_SIZEOF

    BN_CLZ --> WASM_CLZ
    BN_ABS --> WASM_ABS
    BN_SIZEOF --> WASM_CONST
```
Sources: [std/assembly/builtins.ts:71-168](), [src/builtins.ts:155-188]()

### Compiler Hints and Constants
The library exposes constants that allow code to adapt to the compilation environment, such as `ASC_TARGET` (0=JS, 1=WASM32, 2=WASM64) and feature flags like `ASC_FEATURE_SIMD`.

Sources: [std/assembly/index.d.ts:85-138]()

## Library Components

The standard library is partitioned into several specialized modules.

### Collections and Strings
The library provides `Array<T>`, `StaticArray<T>`, and `String`. These are managed objects that integrate with the garbage collector via internal visitors. Strings are UTF-16 encoded by default, matching JavaScript's behavior.
For details, see [Array and String](#3.1) and [String and Number Utilities](#3.5).

Sources: [std/assembly/builtins.ts:31-35](), [std/assembly/builtins.ts:183-183]()

### Math and Numerics
Mathematical operations are split between native WebAssembly opcodes (like `sqrt`, `abs`, `ceil`) and a software-based math library for complex functions (like `sin`, `exp`, `log`).
For details, see [Math Library](#3.2).

Sources: [std/assembly/builtins.ts:91-127]()

### Typed Arrays and Buffers
AssemblyScript implements the full suite of `TypedArray` classes (e.g., `Uint8Array`, `Float64Array`) and `ArrayBuffer`. These share a common memory layout, allowing for efficient data manipulation and interoperability with JavaScript.
For details, see [TypedArrays](#3.3).

### Date and Time
The `Date` class provides epoch time handling and UTC/local time conversions, mirroring the JavaScript `Date` API.
For details, see [Date](#3.4).

## Runtime and Memory Management

AssemblyScript includes a runtime that handles memory allocation and garbage collection. It supports multiple runtime modes:
- **Stub**: A minimal allocator that never frees memory, intended for short-lived or memory-constrained modules.
- **Incremental (ITCMS)**: A sophisticated incremental mark-and-sweep garbage collector.

The runtime interface includes low-level functions like `__new`, `__pin`, and `__collect`.

**Title: Runtime Allocation Flow**
```mermaid
graph LR
    subgraph "Allocation Interface"
        USER["User Code: new MyClass()"]
        NEW["__new(size, id)"]
    end

    subgraph "Runtime Implementation"
        STUB["rt/stub.ts"]
        ALLOC["__alloc(size)"]
        MEM["memory.grow / memory.copy"]
    end

    USER --> NEW
    NEW --> STUB
    STUB --> ALLOC
    ALLOC --> MEM
```
Sources: [std/assembly/rt/stub.ts:32-103](), [std/assembly/rt/index.d.ts:1-23]()

For details, see [Runtime and Memory Management](#3.6) and [Memory Management](#6).

---

# Page: Array and String

# Array and String

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/array.ts](std/assembly/array.ts)
- [std/assembly/arraybuffer.ts](std/assembly/arraybuffer.ts)
- [std/assembly/string.ts](std/assembly/string.ts)
- [std/assembly/util/string.ts](std/assembly/util/string.ts)
- [std/portable/index.d.ts](std/portable/index.d.ts)
- [std/portable/index.js](std/portable/index.js)
- [tests/compiler/std/array.debug.wat](tests/compiler/std/array.debug.wat)
- [tests/compiler/std/array.release.wat](tests/compiler/std/array.release.wat)
- [tests/compiler/std/array.ts](tests/compiler/std/array.ts)
- [tests/compiler/std/string.debug.wat](tests/compiler/std/string.debug.wat)
- [tests/compiler/std/string.release.wat](tests/compiler/std/string.release.wat)
- [tests/compiler/std/string.ts](tests/compiler/std/string.ts)
- [tests/compiler/std/typedarray.debug.wat](tests/compiler/std/typedarray.debug.wat)
- [tests/compiler/std/typedarray.release.wat](tests/compiler/std/typedarray.release.wat)
- [tests/compiler/templateliteral.debug.wat](tests/compiler/templateliteral.debug.wat)
- [tests/compiler/templateliteral.release.wat](tests/compiler/templateliteral.release.wat)

</details>



This page documents the `Array<T>` and `String` implementations in the AssemblyScript standard library, which provide fundamental data structures for collections and text manipulation. These classes are core building blocks for most AssemblyScript applications and are implemented with careful attention to memory efficiency and runtime safety.

## Memory Structure

Both `Array` and `String` have carefully designed memory layouts to optimize performance while ensuring type safety.

### System Architecture to Code Entity Mapping

The following diagram maps high-level memory concepts to the specific code entities and files that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        capacity["Dynamic Capacity Management"]
        layout["Memory Layout"]
        encoding["Text Encoding (UTF-16)"]
        gc["GC Integration"]
    end

    subgraph "Code Entity Space"
        ensureCapacity["ensureCapacity() in array.ts"]
        ArrayBufferView["ArrayBufferView in arraybuffer.ts"]
        StringClass["String class in string.ts"]
        LinkVisit["__link / __visit hooks"]
    end

    capacity --> ensureCapacity
    layout --> ArrayBufferView
    encoding --> StringClass
    gc --> LinkVisit

    style layout stroke-dasharray: 5 5
```
Sources: [std/assembly/array.ts:15-38](), [std/assembly/arraybuffer.ts:8-28](), [std/assembly/string.ts:10-52]()

### Array Memory Layout

The `Array` class has a specific memory structure that intentionally mimics the `ArrayBufferView` interface. This allows glue code to work with typed and normal arrays interchangeably.

```mermaid
flowchart LR
    subgraph "Array<T> Instance (Managed Block)"
        A["Array<T> Object"] --> B["buffer: ArrayBuffer"]
        A --> C["dataStart: usize"]
        A --> D["byteLength: i32 (Capacity)"]
        A --> E["length_: i32 (Actual Size)"]
    end
    
    B --> F["ArrayBuffer Instance"]
    F --> G["Data Region"]
    C -.-> G
```
Sources: [std/assembly/array.ts:40-56](), [std/assembly/array.ts:5-9]()

Key characteristics:
- `buffer`: Points to an `ArrayBuffer` containing the actual data. [std/assembly/array.ts:48]()
- `dataStart`: Provides direct memory access to the start of the array data (equivalent to the buffer's start). [std/assembly/array.ts:49]()
- `byteLength`: Tracks the capacity of the array in bytes, not the logical length. [std/assembly/array.ts:50]()
- `length_`: Stores the actual number of elements currently in the array. [std/assembly/array.ts:56]()

### String Memory Layout

Strings in AssemblyScript are `final abstract` classes that store UTF-16 encoded text. Unlike arrays, strings are immutable and their length is derived from the underlying memory block size.

```mermaid
flowchart LR
    subgraph "String Object (Managed Block)"
        S["String Pointer"] --> H["Header (TOTAL_OVERHEAD)"]
        H --> D["UTF-16 Code Units"]
    end
```
Sources: [std/assembly/string.ts:10-12](), [std/assembly/string.ts:50-52]()

Key characteristics:
- `length`: A getter that calculates the number of code units by subtracting `TOTAL_OVERHEAD` from the block size and shifting right by 1. [std/assembly/string.ts:50-52]()
- `MAX_LENGTH`: Constrained by `BLOCK_MAXSIZE` shifted by the alignment of `u16`. [std/assembly/string.ts:12]()

## Array Implementation

### Capacity Management

Arrays dynamically manage their capacity using the `ensureCapacity` function. When an array grows beyond its current capacity, it is reallocated.

| Parameter | Role |
| :--- | :--- |
| `newSize` | The required number of elements. |
| `alignLog2` | `alignof<T>`, used to calculate byte sizes. |
| `canGrow` | If true, the array doubles its capacity to amortize allocation costs. |

Sources: [std/assembly/array.ts:15-38]()

The growth logic:
1. If `newSize` exceeds current capacity, a new capacity is calculated (usually `oldCapacity << 1`). [std/assembly/array.ts:24]()
2. A new buffer is allocated via `__renew`. [std/assembly/array.ts:25]()
3. If the runtime is not `Incremental`, the new memory is zeroed using `memory.fill`. [std/assembly/array.ts:28-30]()
4. Pointers (`buffer`, `dataStart`) are updated and `__link` is called to notify the GC of the new reference. [std/assembly/array.ts:31-35]()

### Managed Reference Handling

For `Array<T>` where `T` is a managed reference type, the implementation must ensure the GC tracks these references.

- **Mutation**: When setting an element (`__set`), `__link` is called if `isManaged<T>()` is true. [std/assembly/array.ts:135-137]()
- **Holey Arrays**: If an array is initialized with a length but no values, it is "holey". Accessing a non-nullable reference type that is null triggers an `E_HOLEYARRAY` error. [std/assembly/array.ts:116-120]()

## String Implementation

### Unicode and Surrogate Pairs

AssemblyScript strings use UTF-16. This requires special handling for code points above `0xFFFF` (surrogate pairs).

- **`fromCodePoint(code)`**: If the code point is `> 0xFFFF`, it calculates high and low surrogates and stores them as a 32-bit value (two 16-bit units). [std/assembly/string.ts:32-46]()
- **`codePointAt(pos)`**: Detects if a code unit is a high surrogate (`0xD800` to `0xDBFF`) and combines it with the subsequent low surrogate to return the full code point. [std/assembly/string.ts:75-83]()

### Case Mapping and Comparison

String comparisons and case conversions are optimized via lookup tables and specialized utility functions.

```mermaid
flowchart TD
    subgraph "String Utilities (util/string.ts)"
        compareImpl["compareImpl()"]
        caseMap["casemap()"]
    end

    subgraph "String Methods (string.ts)"
        indexOf["indexOf()"]
        toLowerCase["toLowerCase()"]
        toUpperCase["toUpperCase()"]
    end

    indexOf --> compareImpl
    toLowerCase --> caseMap
    toUpperCase --> caseMap
```
Sources: [std/assembly/string.ts:106-115](), [std/assembly/string.ts:162-173](), [std/assembly/util/string.ts:4]()

- **Comparison**: The `==` operator and methods like `indexOf` use `compareImpl` for efficient memory-based comparison. [std/assembly/string.ts:109-116]()
- **Case Conversion**: Uses `ALPHA_TABLE` (a static trie/lookup table) to determine character properties and `casemap` for transformations. [std/assembly/util/string.ts:27-48]()

## Runtime and GC Integration

Both classes integrate with the Garbage Collector via internal hooks.

- **`__visit`**: Arrays implement a visit member to let the GC traverse its elements if they are managed references. [std/assembly/array.ts:514-525]()
- **`__link`**: Used whenever a reference is stored in an array or when an array's backing buffer changes. [std/assembly/array.ts:34](), [std/assembly/array.ts:136]()

## Portable Shim Layer

For environments where AssemblyScript code is compiled to JavaScript (via `std/portable`), a shim layer provides compatible implementations of these classes.

- **`String.fromCharCodes`**: In the portable layer, this handles large arrays by chunking to avoid stack overflow in `String.fromCharCode.apply`. [std/portable/index.js:223-231]()
- **Numeric Types**: The portable layer defines `i32`, `u32`, etc., using JavaScript `TypedArray` behaviors (e.g., `value | 0` for `i32`). [std/portable/index.js:42-49]()

Sources: [std/portable/index.js:1-123](), [std/portable/index.d.ts:15-32]()

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/math.ts](std/assembly/math.ts)
- [std/assembly/util/number.ts](std/assembly/util/number.ts)
- [tests/compiler/literals.debug.wat](tests/compiler/literals.debug.wat)
- [tests/compiler/literals.ts](tests/compiler/literals.ts)
- [tests/compiler/std/hash.debug.wat](tests/compiler/std/hash.debug.wat)
- [tests/compiler/std/math.debug.wat](tests/compiler/std/math.debug.wat)
- [tests/compiler/std/math.release.wat](tests/compiler/std/math.release.wat)
- [tests/compiler/std/math.ts](tests/compiler/std/math.ts)
- [tests/compiler/std/object.release.wat](tests/compiler/std/object.release.wat)

</details>



The AssemblyScript Math Library provides mathematical operations and constants for both single-precision (`f32`) and double-precision (`f64`) floating-point arithmetic. It implements standard mathematical functions similar to JavaScript's `Math` object, but with native WebAssembly performance and precision characteristics.

## Overview

The Math Library is implemented in [std/assembly/math.ts](). It consists of two main namespaces:

1.  `NativeMath`: Double-precision (`f64`) mathematical functions.
2.  `NativeMathf`: Single-precision (`f32`) mathematical functions.

Many implementations are based on the musl C library and Sun Microsystems' FDLIBM, with adaptations for WebAssembly. The library utilizes specialized kernel functions, argument reduction techniques, and lookup tables (LUTs) to balance precision and performance.

Sources: [std/assembly/math.ts:1-32](), [std/assembly/math.ts:21-28]()

## Library Architecture

The Math Library is organized into namespaces with parallel implementations for different precision levels. It bridges the gap between high-level AssemblyScript syntax and either WebAssembly builtins or complex software-based floating-point algorithms.

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "AssemblyScript Math Library"
        MathLib["Math Library<br/>std/assembly/math.ts"]
        
        subgraph "Double Precision (f64)"
            NativeMath["NativeMath Namespace"]
            Constants64["Constants<br/>(PI, E, etc.)"]
            CoreFuncs64["Core Functions<br/>(sin, cos, exp, log)"]
            KernelFuncs64["Kernel Functions<br/>(rempio2, pio2_large)"]
            LUTs64["LUTs<br/>(pow_lut, exp_lut)"]
        end
        
        subgraph "Single Precision (f32)"
            NativeMathf["NativeMathf Namespace"]
            Constants32["Constants"]
            CoreFuncs32["Core Functions"]
            LUTs32["LUTs<br/>(powf_lut, expf_lut)"]
        end
        
        MathLib --> NativeMath
        MathLib --> NativeMathf
        
        NativeMath --> Constants64
        NativeMath --> CoreFuncs64
        CoreFuncs64 --> KernelFuncs64
        CoreFuncs64 --> LUTs64
        
        Builtins["Wasm Builtins<br/>(abs, sqrt, ceil, floor)"]
        NativeMath --> Builtins
        NativeMathf --> Builtins
    end
```

Sources: [std/assembly/math.ts:4-19](), [std/assembly/math.ts:415-447](), [std/assembly/math.ts:1946-1978]()

## Implementation Techniques

### 1. Argument Reduction (`rempio2`)
For trigonometric functions, the library must reduce large input arguments to a range within $[-\pi/4, \pi/4]$. This is handled by `rempio2` (remainder modulo $\pi/2$). For very large values, `pio2_large_quot` is used, which utilizes a 192-bit approximation of $1/\pi$ stored in `PIO2_TABLE`.

```mermaid
graph TD
    Input["Input f64 x"] --> RangeCheck{"|x| < 3pi/4?"}
    RangeCheck -- "Yes" --> SmallReduction["Fast reduction (n=1)"]
    RangeCheck -- "No" --> LargeReduction["pio2_large_quot"]
    LargeReduction --> TableLookup["PIO2_TABLE lookup"]
    TableLookup --> BitManipulation["192-bit significand math"]
    BitManipulation --> Result["Reduced y0, y1"]
```

Sources: [std/assembly/math.ts:36-43](), [std/assembly/math.ts:135-187](), [std/assembly/math.ts:192-225]()

### 2. Lookup Tables (LUTs) and `ASC_SHRINK_LEVEL`
The library provides two implementation paths for complex functions like `exp`, `log`, and `pow`. The choice is governed by the `ASC_SHRINK_LEVEL` compiler flag:

*   **`ASC_SHRINK_LEVEL < 1` (Default/Speed)**: Uses lookup tables (e.g., `exp_lut`, `log_lut`) imported from `std/assembly/util/math.ts` for maximum performance.
*   **`ASC_SHRINK_LEVEL >= 1` (Size)**: Uses direct mathematical approximations (rational polynomials or bit-level manipulations) to reduce the binary size at the cost of execution speed.

Sources: [std/assembly/math.ts:4-7](), [std/assembly/math.ts:202-205](), [std/assembly/math.ts:781-826]()

### 3. Rational Approximations
Functions like `asin` and `acos` utilize rational approximations (polynomial ratios) for specific ranges. For example, the `R(z)` function provides a rational approximation of $(\arcsin(x)-x)/x^3$.

Sources: [std/assembly/math.ts:46-62]()

## Precision and Testing (ULP)

To ensure the correctness of the software-based math implementations, AssemblyScript uses Unit in the Last Place (ULP) based precision testing.

*   **`eulp(x: f64)`**: Calculates the exponent of the ULP for a given number. [tests/compiler/std/math.ts:45-50]()
*   **`ulperr(got, want, dwant)`**: Calculates the ULP error between the actual result and the expected result. [tests/compiler/std/math.ts:52-64]()

The test suite requires that the error `abs(d)` remains below `1.5` ULPs for most functions to pass. [tests/compiler/std/math.ts:94-97]()

Sources: [tests/compiler/std/math.ts:45-98]()

## Random Number Generation

The library implements pseudo-random number generation (PRNG) using `random()` and `seedRandom()`.

*   **Algorithm**: Uses a 64-bit xorshift-style generator.
*   **Seeding**: If no seed is provided, it attempts to obtain one via the `seed()` builtin (which usually maps to `crypto.getRandomValues` in JS or `getrandom` in WASI).

Sources: [std/assembly/math.ts:1418-1442](), [tests/compiler/std/math.debug.wat:63-64]()

## Mapping to Code Entities

The following table maps mathematical concepts to their specific implementations in the codebase:

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Constants** | `NativeMath.PI`, `NativeMath.E` | [std/assembly/math.ts:417-447]() |
| **Builtin Wrappers** | `builtin_abs`, `builtin_sqrt` | [std/assembly/math.ts:9-19]() |
| **Large Argument Reduction** | `pio2_large_quot` | [std/assembly/math.ts:135-187]() |
| **Rational Approximation** | `R(z: f64)` | [std/assembly/math.ts:46-62]() |
| **Exponential LUT** | `exp_lut` | [std/assembly/math.ts:5]() |
| **Number Utilities** | `decimalCount32`, `POWERS10` | [std/assembly/util/number.ts:11-147]() |

Sources: [std/assembly/math.ts:1-200](), [std/assembly/util/number.ts:1-150]()

---

# Page: TypedArrays

# TypedArrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/dataview.ts](std/assembly/dataview.ts)
- [std/assembly/staticarray.ts](std/assembly/staticarray.ts)
- [std/assembly/typedarray.ts](std/assembly/typedarray.ts)
- [tests/compiler/std/array.debug.wat](tests/compiler/std/array.debug.wat)
- [tests/compiler/std/array.release.wat](tests/compiler/std/array.release.wat)
- [tests/compiler/std/dataview.ts](tests/compiler/std/dataview.ts)
- [tests/compiler/std/staticarray.debug.wat](tests/compiler/std/staticarray.debug.wat)
- [tests/compiler/std/staticarray.release.wat](tests/compiler/std/staticarray.release.wat)
- [tests/compiler/std/staticarray.ts](tests/compiler/std/staticarray.ts)
- [tests/compiler/std/string.debug.wat](tests/compiler/std/string.debug.wat)
- [tests/compiler/std/string.release.wat](tests/compiler/std/string.release.wat)
- [tests/compiler/std/typedarray.debug.wat](tests/compiler/std/typedarray.debug.wat)
- [tests/compiler/std/typedarray.release.wat](tests/compiler/std/typedarray.release.wat)
- [tests/compiler/std/typedarray.ts](tests/compiler/std/typedarray.ts)
- [tests/compiler/templateliteral.debug.wat](tests/compiler/templateliteral.debug.wat)
- [tests/compiler/templateliteral.release.wat](tests/compiler/templateliteral.release.wat)

</details>



TypedArrays in AssemblyScript provide fixed-length array-like objects that store numeric values of specific types in WebAssembly memory. These typed arrays offer memory-efficient storage and operations compared to regular arrays and are essential for binary data manipulation, interfacing with external systems, and optimizing memory usage in AssemblyScript applications.

## TypedArray Hierarchy and Structure

TypedArrays in AssemblyScript extend the `ArrayBufferView` class [std/assembly/typedarray.ts:8](), which provides a view into an underlying `ArrayBuffer` that holds the actual data [std/assembly/arraybuffer.ts:68-100]().

```mermaid
classDiagram
    ArrayBufferView <|-- Int8Array
    ArrayBufferView <|-- Uint8Array
    ArrayBufferView <|-- Uint8ClampedArray
    ArrayBufferView <|-- Int16Array
    ArrayBufferView <|-- Uint16Array
    ArrayBufferView <|-- Int32Array
    ArrayBufferView <|-- Uint32Array
    ArrayBufferView <|-- Int64Array
    ArrayBufferView <|-- Uint64Array
    ArrayBufferView <|-- Float32Array
    ArrayBufferView <|-- Float64Array
    
    class ArrayBufferView {
        +buffer: ArrayBuffer
        +dataStart: usize
        +byteLength: i32
        +byteOffset: i32
    }
    
    class Int8Array {
        +static BYTES_PER_ELEMENT: i32
        +length: i32
        +constructor(length: i32)
    }
    
    class Float64Array {
        +static BYTES_PER_ELEMENT: i32
        +length: i32
        +constructor(length: i32)
    }
```

Sources: [std/assembly/typedarray.ts:8-1569]()

## StaticArray

`StaticArray<T>` is a specialized, final class [std/assembly/staticarray.ts:12-13]() that provides a fixed-size array without the overhead of dynamic resizing found in `Array<T>`. Unlike standard `TypedArray` types, `StaticArray` can store managed references [std/assembly/staticarray.ts:26-33]().

### Memory Layout Comparison

| Feature | StaticArray<T> | TypedArray (e.g., Int32Array) | Array<T> |
|---------|----------------|-------------------------------|----------|
| **Backing** | Direct GC Block | ArrayBufferView -> ArrayBuffer | ArrayBufferView -> ArrayBuffer |
| **Resizability** | Fixed | Fixed | Dynamic |
| **Header Overhead** | `TOTAL_OVERHEAD` [std/assembly/staticarray.ts:61]() | View Object + Buffer Object | View Object + Buffer Object |
| **Managed Types** | Supported [std/assembly/staticarray.ts:99-102]() | No (Numeric only) | Supported |

Sources: [std/assembly/staticarray.ts:1-62](), [std/assembly/typedarray.ts:8-150]()

## Available TypedArray Types

AssemblyScript provides several TypedArray implementations for different numeric types:

| TypedArray | Element Type | Bytes Per Element | Value Range |
|------------|--------------|-------------------|-------------|
| `Int8Array` | `i8` | 1 | -128 to 127 |
| `Uint8Array` | `u8` | 1 | 0 to 255 |
| `Uint8ClampedArray` | `u8` | 1 | 0 to 255 (with clamping) |
| `Int16Array` | `i16` | 2 | -32,768 to 32,767 |
| `Uint16Array` | `u16` | 2 | 0 to 65,535 |
| `Int32Array` | `i32` | 4 | -2,147,483,648 to 2,147,483,647 |
| `Uint32Array` | `u32` | 4 | 0 to 4,294,967,295 |
| `Int64Array` | `i64` | 8 | -2^63 to 2^63-1 |
| `Uint64Array` | `u64` | 8 | 0 to 2^64-1 |
| `Float32Array` | `f32` | 4 | 32-bit IEEE floating point |
| `Float64Array` | `f64` | 8 | 64-bit IEEE floating point |

Sources: [std/assembly/typedarray.ts:8-1569](), [tests/compiler/std/typedarray.ts:1-11]()

## Memory Layout and Data Flow

TypedArrays provide structured access to binary data. Each TypedArray maintains a reference to its underlying `ArrayBuffer` and uses low-level `load` and `store` operations [std/assembly/typedarray.ts:26-42]() to access elements efficiently.

### Entity Mapping: TypedArray to Memory
The following diagram maps high-level class entities to the underlying memory operations and pointers used in the implementation.

```mermaid
graph LR
    subgraph "Code Entity Space"
        TAV["ArrayBufferView"]
        U8A["Uint8Array"]
        F64A["Float64Array"]
        DV["DataView"]
    end

    subgraph "Implementation Space"
        DS["this.dataStart"]
        BL["this.byteLength"]
        BO["this.byteOffset"]
        LD["load<T>"]
        ST["store<T>"]
    end

    U8A -- inherits --> TAV
    F64A -- inherits --> TAV
    DV -- inherits --> TAV

    TAV -- defines --> DS
    TAV -- defines --> BL
    TAV -- defines --> BO

    U8A -- uses --> LD
    U8A -- uses --> ST
    LD -- at --> DS
    ST -- at --> DS
```

Sources: [std/assembly/typedarray.ts:8-150](), [std/assembly/arraybuffer.ts:68-100](), [std/assembly/dataview.ts:8-15]()

## Creating TypedArrays

There are multiple ways to create TypedArrays:

1. **Constructor**: Allocates a new `ArrayBuffer` of the required size [std/assembly/typedarray.ts:15-17]().
   ```typescript
   let array = new Int32Array(5); 
   ```

2. **Wrap**: Creates a view over an existing `ArrayBuffer` without copying [std/assembly/typedarray.ts:145-147]().
   ```typescript
   let array = Int32Array.wrap(buffer, byteOffset, length);
   ```

3. **Subarray**: Creates a new view sharing the same buffer [std/assembly/typedarray.ts:78-80]().
   ```typescript
   let sub = array.subarray(2, 5); 
   ```

Sources: [std/assembly/typedarray.ts:15-147](), [tests/compiler/std/typedarray.ts:29-85]()

## DataView

`DataView` provides a low-level interface for reading and writing multiple number types in an `ArrayBuffer` regardless of the platform's endianness [std/assembly/dataview.ts:8]().

### DataView Implementation Flow
This diagram illustrates how `DataView` methods like `getFloat64` and `setInt32` map to the `ArrayBufferView` layout.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant DV as "DataView Instance"
    participant ABV as "ArrayBufferView (Base)"
    participant Mem as "Wasm Memory"

    User->>DV: getInt32(byteOffset, littleEndian)
    DV->>ABV: check bounds (byteOffset + 4 <= byteLength)
    ABV-->>DV: OK
    DV->>Mem: load<i32>(dataStart + byteOffset)
    Note over DV, Mem: Handles Endianness if littleEndian is false
    Mem-->>DV: raw bits
    DV-->>User: i32 value
```

Sources: [std/assembly/dataview.ts:8-100](), [std/assembly/arraybuffer.ts:68-80]()

## Key Operations

### Element Access and Clamping
Standard TypedArrays use direct assignment. `Uint8ClampedArray` implements specific clamping logic for values outside the 0-255 range [std/assembly/typedarray.ts:318-327]().

```typescript
// std/assembly/typedarray.ts:318-327
@operator("[]=")
private __set(index: i32, value: native<u8>): void {
  if (<u32>index >= <u32>this.byteLength) throw new RangeError(E_INDEXOUTOFRANGE);
  store<u8>(this.dataStart + <usize>index, min<u32>(max<i32>(<i32>value, 0), 255));
}
```

### Searching and Transformation
Most TypedArray methods are implemented using generic internal helpers to minimize code duplication:
- `INCLUDES<T, V>`: [std/assembly/typedarray.ts:1719-1744]()
- `INDEX_OF<T, V>`: [std/assembly/typedarray.ts:1746-1775]()
- `MAP<T, V>`: [std/assembly/typedarray.ts:1664-1689]()
- `FILTER<T, V>`: [std/assembly/typedarray.ts:1691-1717]()

Sources: [std/assembly/typedarray.ts:1664-1800]()

## Performance Considerations

1. **Alignment**: TypedArrays use `alignof<T>()` in constructors to ensure elements are correctly aligned in the backing buffer [std/assembly/typedarray.ts:16, 158, 442]().
2. **Bounds Checking**: Standard accessors (`[]`) include bounds checks [std/assembly/typedarray.ts:25, 36](). Performance-critical code can use `@unsafe` operators (`{}`) to skip these checks [std/assembly/typedarray.ts:29, 40]().
3. **Memory Operations**: Bulk operations like `fill` and `reverse` use optimized `memory.fill` or internal `FILL<T>` and `REVERSE<T>` routines [std/assembly/typedarray.ts:65, 129]().

Sources: [std/assembly/typedarray.ts:23-43](), [std/assembly/util/bytes.ts:1-50]()

---

# Page: Date

# Date

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/date.ts](std/assembly/date.ts)
- [std/assembly/util/error.ts](std/assembly/util/error.ts)
- [tests/compiler/std/date.debug.wat](tests/compiler/std/date.debug.wat)
- [tests/compiler/std/date.json](tests/compiler/std/date.json)
- [tests/compiler/std/date.release.wat](tests/compiler/std/date.release.wat)
- [tests/compiler/std/date.ts](tests/compiler/std/date.ts)
- [tests/compiler/std/date.untouched.wat](tests/compiler/std/date.untouched.wat)

</details>



This document describes the `Date` class in AssemblyScript, which provides functionality for working with dates and times. The `Date` class represents moments in time as milliseconds since the Unix epoch (January 1, 1970, 00:00:00 UTC) and provides methods for creating, manipulating, and formatting dates.

## Overview

The `Date` class in AssemblyScript's standard library supports UTC-based date and time operations. It provides functionality similar to JavaScript's `Date` object but with implementation details specific to AssemblyScript, such as throwing `RangeError` for invalid dates rather than returning `NaN`.

### Class Structure

The following diagram maps the logical `Date` structure to the implementation in `std/assembly/date.ts`.

```mermaid
classDiagram
    class Date {
        -year: i32
        -month: i32
        -day: i32
        -epochMillis: i64
        +UTC(year, month, day, hour, minute, second, millisecond) i64
        +now() i64
        +parse(dateString) Date
        +fromString(dateTimeString) Date
        +getTime() i64
        +setTime(time) i64
        +getUTCFullYear() i32
        +getUTCMonth() i32
        +getUTCDate() i32
        +getUTCDay() i32
        +getUTCHours() i32
        +getUTCMinutes() i32
        +getUTCSeconds() i32
        +getUTCMilliseconds() i32
        +toISOString() string
        +toUTCString() string
    }
```

Sources: [std/assembly/date.ts:20-296]()

## Data Model and Constants

The `Date` class uses key constants for time calculations. These are defined as `@inline` constants to ensure zero-overhead access during epoch conversions.

| Constant | Value | Description |
|---|---|---|
| `MILLIS_PER_DAY` | `86400000` | Total milliseconds in 24 hours |
| `MILLIS_PER_HOUR` | `3600000` | Total milliseconds in 1 hour |
| `MILLIS_PER_MINUTE` | `60000` | Total milliseconds in 1 minute |
| `MILLIS_PER_SECOND` | `1000` | Total milliseconds in 1 second |
| `YEARS_PER_EPOCH` | `400` | Years in a Gregorian cycle |
| `DAYS_PER_EPOCH` | `146097` | Days in 400 years |
| `EPOCH_OFFSET` | `719468` | Days from 0000-03-01 to 1970-01-01 |
| `MILLIS_LIMIT` | `8.64e+15` | Max/Min valid milliseconds from epoch |

Sources: [std/assembly/date.ts:5-14]()

Internally, the `Date` object stores:
- `epochMillis`: The primary state representing time in `i64`. [std/assembly/date.ts:128]()
- Cached `year`, `month`, and `day` components to avoid expensive recalculations on every getter call. [std/assembly/date.ts:21-23]()

## Creating Date Objects

### Constructor
The constructor initializes the date from a millisecond timestamp. Unlike JavaScript, it validates the range immediately.
```typescript
constructor(private epochMillis: i64) {
  if (invalidDate(epochMillis)) throw new RangeError(E_INVALIDDATE);
  this.year = dateFromEpoch(epochMillis);
  this.month = _month;
  this.day = _day;
}
```
Sources: [std/assembly/date.ts:128-136]()

### Static Creation Methods
1.  **`Date.now()`**: Bridges to the environment binding (usually `Date.now()` in JS or a WASI equivalent) via `Date_binding.now()`. [std/assembly/date.ts:40-42]()
2.  **`Date.UTC(...)`**: Calculates the epoch milliseconds for a specific UTC point. If the year is between 0-99, it is offset by 1900. [std/assembly/date.ts:25-38]()
3.  **`Date.fromString(dateTimeString)`**: The primary parser for ISO 8601 strings. It handles date parts (`YYYY-MM-DD`), time parts (`HH:MM:SS.sss`), and timezone offsets (`Z`, `+HH:MM`, `-HH:MM`). [std/assembly/date.ts:49-126]()

## Date Parsing Flow

The `fromString` implementation uses string splitting and parsing to decompose ISO 8601 inputs.

```mermaid
flowchart TD
    Input["dateTimeString: string"] --> SplitT{"Split by 'T'"}
    SplitT -->|"Date Part"| ParseYMD["Parse YYYY-MM-DD"]
    SplitT -->|"Time Part"| OffsetCheck{"Check Z or +/- Offset"}
    OffsetCheck -->|"Found Offset"| CalcOffset["Calculate offsetMs"]
    OffsetCheck -->|"No Offset"| DefaultOffset["offsetMs = 0"]
    CalcOffset --> ParseHMS["Parse HH:MM:SS.sss"]
    DefaultOffset --> ParseHMS
    ParseYMD --> Final["epochMillis(y, m, d, h, min, s, ms) - offsetMs"]
    ParseHMS --> Final
    Final --> NewDate["new Date(finalMs)"]
```

Sources: [std/assembly/date.ts:49-126]()

## Accessors and Mutators

### Getters
Most getters return cached values or perform simple modulo arithmetic on `epochMillis`:
- `getUTCHours()`: Uses `euclidRem(this.epochMillis, MILLIS_PER_DAY)` to find the remainder within the current day. [std/assembly/date.ts:170]()
- `getUTCDay()`: Calculates the day of the week (0-6) using the `dayOfWeek` helper. [std/assembly/date.ts:166]()

### Setters
Setters typically modify the `epochMillis` and then trigger a refresh of the cached year/month/day fields via `setTime`.
- `setUTCDate(day)`: Recalculates the epoch using the `join` helper to preserve other components while changing the day. [std/assembly/date.ts:201-204]()
- `setUTCMonth(month, day)`: Updates the month (0-indexed) and optionally the day. [std/assembly/date.ts:206-209]()

## Implementation Helpers

The implementation relies on several internal functions for Gregorian calendar arithmetic:

| Function | Role | Source |
|---|---|---|
| `invalidDate(millis)` | Checks if `millis` is within `+/- MILLIS_LIMIT`. | [std/assembly/date.ts:327-330]() |
| `dateFromEpoch(ms)` | Converts milliseconds to YMD. Populates `_month` and `_day` globals to avoid allocations. | [std/assembly/date.ts:335-353]() |
| `epochMillis(...)` | Converts YMDHMS to milliseconds since epoch. | [std/assembly/date.ts:298-309]() |
| `dayOfWeek(y, m, d)` | Returns 0 (Sunday) through 6 (Saturday). | [std/assembly/date.ts:366-375]() |
| `euclidRem(n, d)` | Performs Euclidean remainder to handle negative timestamps correctly. | [std/assembly/date.ts:316-319]() |

### The Euclidean Affine Algorithm
The core of the date-to-epoch and epoch-to-date conversion is based on "Euclidean Affine Functions and Applications to Calendar Algorithms". This allows for branchless or low-branch calculations of leap years and month lengths.

Sources: [std/assembly/date.ts:332-334]()

## Error Handling

AssemblyScript's `Date` implementation uses the `E_INVALIDDATE` constant for range errors.

```typescript
// From std/assembly/util/error.ts
export const E_INVALIDDATE: string = "Invalid Date";
```

This error is thrown in:
- The constructor if the timestamp is out of range. [std/assembly/date.ts:131]()
- `setTime` if the new time is invalid. [std/assembly/date.ts:143]()
- `Date.UTC` if the calculated components result in an invalid timestamp. [std/assembly/date.ts:36]()

Sources: [std/assembly/util/error.ts:50](), [std/assembly/date.ts:131]()

## Formatting

Formatting methods like `toISOString` and `toUTCString` use the internal `stringify` and `abs` utilities to build strings without relying on heavy external libraries.

- **`toISOString()`**: Produces `YYYY-MM-DDTHH:MM:SS.sssZ`. It handles extended years (6 digits with `+`/`-` sign) for years outside the 0-9999 range. [std/assembly/date.ts:216-232]()
- **`toUTCString()`**: Produces the RFC-1123 format (e.g., `Wed, 01 Jan 2020 00:00:00 GMT`). [std/assembly/date.ts:234-245]()

Sources: [std/assembly/date.ts:216-245]()

---

# Page: String and Number Utilities

# String and Number Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/error.ts](std/assembly/error.ts)
- [std/assembly/map.ts](std/assembly/map.ts)
- [std/assembly/polyfills.ts](std/assembly/polyfills.ts)
- [std/assembly/set.ts](std/assembly/set.ts)
- [std/assembly/string.ts](std/assembly/string.ts)
- [std/assembly/uri.ts](std/assembly/uri.ts)
- [std/assembly/util/number.ts](std/assembly/util/number.ts)
- [std/assembly/util/string.ts](std/assembly/util/string.ts)
- [std/assembly/util/uri.ts](std/assembly/util/uri.ts)
- [tests/compiler/polyfills.debug.wat](tests/compiler/polyfills.debug.wat)
- [tests/compiler/polyfills.json](tests/compiler/polyfills.json)
- [tests/compiler/polyfills.release.wat](tests/compiler/polyfills.release.wat)
- [tests/compiler/polyfills.ts](tests/compiler/polyfills.ts)
- [tests/compiler/std/dataview.debug.wat](tests/compiler/std/dataview.debug.wat)
- [tests/compiler/std/dataview.release.wat](tests/compiler/std/dataview.release.wat)
- [tests/compiler/std/string-encoding.debug.wat](tests/compiler/std/string-encoding.debug.wat)
- [tests/compiler/std/string-encoding.release.wat](tests/compiler/std/string-encoding.release.wat)
- [tests/compiler/std/string.ts](tests/compiler/std/string.ts)
- [tests/compiler/std/uri.json](tests/compiler/std/uri.json)
- [tests/compiler/std/uri.ts](tests/compiler/std/uri.ts)
- [tests/compiler/unicode-identifier.debug.wat](tests/compiler/unicode-identifier.debug.wat)
- [tests/compiler/unicode-identifier.json](tests/compiler/unicode-identifier.json)
- [tests/compiler/unicode-identifier.release.wat](tests/compiler/unicode-identifier.release.wat)
- [tests/compiler/unicode-identifier.ts](tests/compiler/unicode-identifier.ts)

</details>



## Purpose and Scope

The String and Number Utilities in AssemblyScript provide essential functionality for string manipulation and number conversion. This document covers the character classification and manipulation functions, string comparison utilities, string-to-number parsing, number-to-string formatting, and the implementation of deterministic collection types like `Map` and `Set`. For information about the core String type implementation, see [Array and String (3.1)](./3.1).

## Character Classification and Manipulation

AssemblyScript provides several utility functions for classifying and manipulating characters, implemented using efficient lookup tables and bitwise operations.

| Function | Purpose |
|----------|---------|
| `isAscii(c: u32): bool` | Determines if a character is an ASCII character (code point < 128) [std/assembly/util/string.ts:506-508]() |
| `isLower8(c: u32): bool` | Checks if a character is a lowercase ASCII letter (a-z) [std/assembly/util/string.ts:511-513]() |
| `isUpper8(c: u32): bool` | Checks if a character is an uppercase ASCII letter (A-Z) [std/assembly/util/string.ts:516-518]() |
| `isSpace(c: u32): bool` | Identifies whitespace characters [std/assembly/util/string.ts:521-534]() |
| `isAlpha(c: u32): bool` | Detects alphabetic characters (both ASCII and Unicode) [std/assembly/util/string.ts:537-540]() |
| `isCased(c: u32): bool` | Determines if a character has case (uppercase, lowercase, or titlecase) [std/assembly/util/string.ts:543-546]() |
| `isCaseIgnorable(c: u32): bool` | Identifies characters that should be ignored when determining case [std/assembly/util/string.ts:549-552]() |
| `toLower8(c: u32): u32` | Converts an ASCII character to lowercase [std/assembly/util/string.ts:555-558]() |
| `toUpper8(c: u32): u32` | Converts an ASCII character to uppercase [std/assembly/util/string.ts:561-564]() |

Sources: [std/assembly/util/string.ts:506-564]()

## Character Classification System

```mermaid
graph TD
    charInput["Character Input"]
    
    subgraph "ClassificationFunctions"
        isAscii["isAscii\nChecks if c < 128"]
        isLower["isLower8\nChecks if c is a-z"]
        isUpper["isUpper8\nChecks if c is A-Z"]
        isSpace["isSpace\nChecks for whitespace"]
        isAlpha["isAlpha\nChecks for letters"]
        isCased["isCased\nChecks for case property"]
        isCaseIgnorable["isCaseIgnorable"]
        toLower8["toLower8"]
        toUpper8["toUpper8"]
    end
    
    subgraph "LookupTables"
        alphaTable["ALPHA_TABLE\nSize: 3904 bytes"]
        casedTable["CASED\nSize: 1568 bytes"]
        ignorableTable["CASE_IGNORABLES\nSize: 2976 bytes"]
        lower127["LOWER127\nASCII lowercase mapping"]
        upper127["UPPER127\nASCII uppercase mapping"]
    end
    
    charInput --> isAscii
    charInput --> isLower
    charInput --> isUpper
    charInput --> isSpace
    charInput --> isAlpha
    charInput --> isCased
    charInput --> isCaseIgnorable
    
    isAlpha --> alphaTable
    isCased --> casedTable
    isCaseIgnorable --> ignorableTable
    toLower8 --> lower127
    toUpper8 --> upper127
```

Sources: [std/assembly/util/string.ts:26-462]()

## String Comparison

The `compareImpl` function compares two strings character by character [std/assembly/util/string.ts:621-642](). It returns a negative value if the first string is lexicographically less, positive if greater, and zero if equal. The implementation includes an optimization for aligned pointers to improve performance on sequences of 4 or more characters [std/assembly/util/string.ts:630-640]().

Sources: [std/assembly/util/string.ts:621-642]()

## String to Number Conversion

### Integer Parsing
The `strtol` function parses a string to an integer [std/assembly/util/string.ts:665-781](). It handles optional leading whitespace, signs, and automatic detection of radix prefixes (0x, 0o, 0b) when the radix is set to 0 [std/assembly/util/string.ts:689-725]().

### Floating-Point Parsing
The `strtod` function parses a string to an `f64` [std/assembly/util/string.ts:783-856](). It supports decimals, fractional parts, and scientific notation (e.g., "1.2e-5") [std/assembly/util/string.ts:819-851]().

Sources: [std/assembly/util/string.ts:665-856]()

## Number to String Conversion

AssemblyScript provides functions for converting numbers to strings, supporting different radixes for integer formatting [std/assembly/util/number.ts:300-700]().

| Function | Purpose |
|----------|---------|
| `itoa32/utoa32` | Converts 32-bit signed/unsigned integers to string [std/assembly/util/number.ts:300-350]() |
| `itoa64/utoa64` | Converts 64-bit signed/unsigned integers to string [std/assembly/util/number.ts:400-450]() |
| `dtoa` | Converts double-precision floating-point to string [std/assembly/util/number.ts:500-700]() |

### Buffered Formatting
For efficiency, `itoa_buffered` and `dtoa_buffered` write directly to a memory buffer to avoid intermediate allocations [std/assembly/util/number.ts:8-250](). `MAX_DOUBLE_LENGTH` is defined as 28 to ensure sufficient buffer size [std/assembly/util/number.ts:8]().

Sources: [std/assembly/util/number.ts:8-700]()

## Deterministic Collections: Map and Set

AssemblyScript implements `Map<K, V>` and `Set<T>` using a deterministic hash table based on the `CloseTable` algorithm [std/assembly/map.ts:6](), [std/assembly/set.ts:5]().

### Map Implementation
The `Map` class stores entries in insertion order using an `ArrayBuffer` for `buckets` and another for `entries` [std/assembly/map.ts:60-64]().
- **Entry Structure**: `MapEntry<K, V>` is an `@unmanaged` class containing the key, value, and a `taggedNext` pointer where the LSB=1 indicates an empty slot [std/assembly/map.ts:24-28]().
- **Hashing**: Uses the `HASH<K>(key)` utility [std/assembly/map.ts:111]().
- **Rehashing**: Triggered when `entriesOffset` reaches `entriesCapacity` [std/assembly/map.ts:120-126]().

### Set Implementation
The `Set` class follows a similar architecture to `Map` but uses `SetEntry<T>` which only stores the key [std/assembly/set.ts:23-26]().

Sources: [std/assembly/map.ts:1-220](), [std/assembly/set.ts:1-215]()

## Collection Data Flow

```mermaid
graph TD
    subgraph "Map_and_Set_Internals"
        MapClass["Map<K, V>"]
        SetClass["Set<T>"]
        HashUtil["HASH<T>"]
        Rehash["rehash()"]
    end

    subgraph "Memory_Structures"
        Buckets["buckets: ArrayBuffer\n(usize pointers)"]
        Entries["entries: ArrayBuffer\n(MapEntry/SetEntry)"]
    end

    MapClass --> HashUtil
    SetClass --> HashUtil
    HashUtil --> Buckets
    Buckets --> Entries
    Entries -- "LSB=1" --> EmptyBit["EMPTY bit"]
    MapClass -- "Capacity Full" --> Rehash
    Rehash -- "New Buffer" --> Buckets
```

Sources: [std/assembly/map.ts:24-193](), [std/assembly/set.ts:23-177]()

## Polyfills and Special Rules

### Bitwise Polyfills
The `polyfills.ts` file provides implementations for operations like `bswap<T>`, which reverses byte order for various integer sizes using bitwise rotation (`rotl`/`rotr`) [std/assembly/polyfills.ts:1-27]().

### Final Sigma Rule
The `isFinalSigma` function implements the Unicode casing rule for the Greek letter Sigma (ς vs σ). It determines if a sigma character is at the end of a word by checking surrounding characters in the buffer [std/assembly/util/string.ts:565-614]().

Sources: [std/assembly/polyfills.ts:1-27](), [std/assembly/util/string.ts:565-614]()

## Performance Optimizations

1.  **Two-staged lookup tables**: Used for Unicode classification (e.g., `ALPHA_TABLE`) to represent the full Unicode range efficiently [std/assembly/util/string.ts:16-25]().
2.  **Digit Pair Lookup**: The `DIGITS` table stores pairwise char codes for numbers 00-99 to accelerate integer-to-string conversion [std/assembly/util/number.ts:39-60]().
3.  **Power Tables**: `POWERS10` and `FRC_POWERS` are used for rapid calculation during numeric parsing and formatting [std/assembly/util/number.ts:11-123]().

Sources: [std/assembly/util/string.ts:16-60](), [std/assembly/util/number.ts:11-123]()

---

# Page: Runtime and Memory Management

# Runtime and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly.json](std/assembly.json)
- [std/assembly/memory.ts](std/assembly/memory.ts)
- [std/assembly/rt/index-incremental.ts](std/assembly/rt/index-incremental.ts)
- [std/assembly/rt/index-minimal.ts](std/assembly/rt/index-minimal.ts)
- [std/assembly/rt/index-stub.ts](std/assembly/rt/index-stub.ts)
- [std/assembly/rt/index.d.ts](std/assembly/rt/index.d.ts)
- [std/assembly/rt/stub.ts](std/assembly/rt/stub.ts)
- [std/assembly/rt/tlsf.ts](std/assembly/rt/tlsf.ts)
- [std/portable.json](std/portable.json)
- [tsconfig-base.json](tsconfig-base.json)

</details>



AssemblyScript provides a robust runtime system that manages the lifecycle of objects in WebAssembly memory. This system includes a low-level memory allocator, multiple garbage collection (GC) strategies, and a standardized interface for interacting with the heap.

## Runtime Architecture Overview

The AssemblyScript runtime is composed of two primary layers:
1.  **The Allocator (TLSF):** Manages raw memory blocks, handling fragmentation and interfacing with WebAssembly's `memory.grow`.
2.  **The Garbage Collector (ITCMS/TCMS):** Manages object lifecycles, reachability, and automated reclamation of memory.

The compiler supports three distinct runtime modes, selected via the `--runtime` flag:
-   **Incremental (`incremental`):** Uses ITCMS (Incremental Tri-Color Mark-and-Sweep). Recommended for most applications to avoid long GC pauses. [std/assembly/rt/index-incremental.ts:1-3]()
-   **Minimal (`minimal`):** Uses TCMS (Tri-Color Mark-and-Sweep), a non-incremental version of the collector. [std/assembly/rt/index-minimal.ts:1-3]()
-   **Stub (`stub`):** A minimal, leak-prone allocator used for very small modules where GC overhead is unacceptable. [std/assembly/rt/index-stub.ts:1-2]()

### Runtime Interface

The runtime exposes a set of low-level symbols (prefixed with `__`) that the compiler and standard library use to manage memory.

| Function | Purpose |
| :--- | :--- |
| `__new(size, id)` | Allocates a new GC-managed object with a specific runtime type ID. [std/assembly/rt/index.d.ts:8-8]() |
| `__pin(ptr)` | Prevents an object from being collected by the GC. [std/assembly/rt/stub.ts:113-115]() |
| `__unpin(ptr)` | Allows an object to be collected again. [std/assembly/rt/stub.ts:119-121]() |
| `__link(p, c, m)` | Informs the GC of a reference from a parent object to a child object. [std/assembly/rt/index.d.ts:10-10]() |
| `__collect()` | Manually triggers a garbage collection cycle. [std/assembly/rt/index.d.ts:11-11]() |
| `__visit(ptr, c)` | Visitor pattern implementation for scanning object members. [std/assembly/rt/index.d.ts:17-17]() |

**Sources:** [std/assembly/rt/index.d.ts:1-38](), [std/assembly/rt/stub.ts:85-133]()

---

## The TLSF Allocator

The **Two-Level Segregated Fit (TLSF)** allocator is the default memory manager. It is designed for constant-time performance ($O(1)$) and low fragmentation.

### Implementation Details
TLSF uses a two-level bitmap and segregated free lists to track available memory blocks.
-   **First Level (FL):** Represents powers of two (e.g., $2^{10}, 2^{11}$). [std/assembly/rt/tlsf.ts:32-43]()
-   **Second Level (SL):** Sub-divides each FL range into linear increments (e.g., 16 sub-ranges). [std/assembly/rt/tlsf.ts:20-22]()

### Block Layout
Every memory block in TLSF contains a header (`mmInfo`) that stores the block size and status flags (FREE or LEFTFREE).

```mermaid
graph TD
    subgraph "Block Structure"
    B["Block (Header)"] --> S["size (usize)"]
    S --> F["FREE bit (bit 0)"]
    S --> L["LEFTFREE bit (bit 1)"]
    B --> P["prev (if free)"]
    B --> N["next (if free)"]
    B --> PL["Payload (User Data)"]
    end
```

**Sources:** [std/assembly/rt/tlsf.ts:5-125](), [std/assembly/rt/common.ts:1-50]()

---

## Garbage Collection

AssemblyScript primarily uses Tri-Color Mark-and-Sweep collectors. Objects transition through three states:
1.  **White:** Candidate for collection.
2.  **Gray:** Reachable, but its children haven't been scanned yet.
3.  **Black:** Reachable and its children have been scanned.

### ITCMS (Incremental Tri-Color Mark-and-Sweep)
ITCMS performs the marking phase in small increments to prevent blocking the main thread for long periods. It uses a write barrier (`__link`) to maintain the tri-color invariant: a Black object must never point directly to a White object without the GC being notified.

### TCMS (Tri-Color Mark-and-Sweep)
TCMS is the non-incremental version. It performs a full "stop-the-world" collection when `__collect` is called or memory thresholds are reached.

### Object Layout
GC objects are wrapped in an `OBJECT` structure that sits immediately before the user-facing pointer.

```mermaid
graph LR
    subgraph "Memory Layout"
    TH["TLSF Block Header"] --- GH["GC Object Header"]
    GH --- UD["User Data (Pointer)"]
    end

    subgraph "GC Header (OBJECT)"
    GH --> RTID["rtId (u32)"]
    GH --> RTSZ["rtSize (u32)"]
    GH --> GCI1["gcInfo (usize)"]
    GH --> GCI2["gcInfo2 (usize)"]
    end
```

**Sources:** [std/assembly/rt/itcms.ts:1-100](), [std/assembly/rt/common.ts:50-100](), [std/assembly/rt/stub.ts:85-94]()

---

## The Stub Runtime

The `stub` runtime is a non-reclaiming allocator. It is essentially a "bump allocator" that only supports freeing memory if the block being freed was the most recently allocated one.

-   **`__alloc`:** Increments a global `offset` and grows memory if necessary. [std/assembly/rt/stub.ts:32-40]()
-   **`__free`:** Only resets the `offset` if the pointer matches the last allocation. [std/assembly/rt/stub.ts:69-75]()
-   **`__reset`:** A special function that clears the entire heap by resetting the `offset` to `__heap_base`. [std/assembly/rt/stub.ts:79-81]()

**Sources:** [std/assembly/rt/stub.ts:7-81]()

---

## Memory Namespace and Low-Level Access

The `memory` namespace provides direct access to WebAssembly memory opcodes and static constants.

### Key Static Pointers
-   `__data_end`: The end of static data segments. [std/assembly/memory.ts:83-83]()
-   `__stack_pointer`: The current top of the shadow stack. [std/assembly/memory.ts:87-87]()
-   `__heap_base`: The start of the dynamic heap. [std/assembly/memory.ts:91-91]()

### Memory Operations
The `memory` namespace provides built-ins for bulk memory operations:
-   `memory.size()`: Returns current pages. [std/assembly/memory.ts:10-10]()
-   `memory.grow(pages)`: Increases heap size. [std/assembly/memory.ts:15-15]()
-   `memory.copy(dst, src, n)`: Moves memory blocks (handles overlaps). [std/assembly/memory.ts:27-29]()
-   `memory.fill(dst, value, n)`: Sets a range of memory to a byte value. [std/assembly/memory.ts:20-22]()

**Sources:** [std/assembly/memory.ts:5-123]()

---

## Implementation Data Flow

The following diagram illustrates how a high-level object allocation flows through the runtime systems.

```mermaid
sequenceDiagram
    participant C as Compiler Generated Code
    participant R as Runtime (__new)
    participant G as GC (ITCMS/TCMS)
    participant A as Allocator (TLSF)
    participant M as Wasm Memory

    C->>R: call __new(size, classId)
    R->>G: request allocation
    G->>A: __alloc(OBJECT_OVERHEAD + size)
    A->>A: Search free lists (FL/SL Maps)
    alt No space available
        A->>M: memory.grow(pages)
    end
    A-->>G: return raw ptr
    G->>G: Initialize GC Header (color=white)
    G-->>R: return user ptr
    R-->>C: return object reference
```

**Sources:** [std/assembly/rt/stub.ts:85-94](), [std/assembly/rt/tlsf.ts:510-600](), [std/assembly/memory.ts:98-100]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/asc.js](bin/asc.js)
- [bin/asinit.js](bin/asinit.js)
- [cli/index.js](cli/index.js)
- [eslint.config.js](eslint.config.js)
- [src/index-wasm.ts](src/index-wasm.ts)
- [src/index.ts](src/index.ts)
- [tests/allocators/index.js](tests/allocators/index.js)
- [tests/allocators/runner.js](tests/allocators/runner.js)
- [tests/asconfig/complicated/asconfig.json](tests/asconfig/complicated/asconfig.json)
- [tests/asconfig/complicated/package.json](tests/asconfig/complicated/package.json)
- [tests/asconfig/cyclical/asconfig.json](tests/asconfig/cyclical/asconfig.json)
- [tests/asconfig/cyclical/assembly/index.ts](tests/asconfig/cyclical/assembly/index.ts)
- [tests/asconfig/cyclical/extends.json](tests/asconfig/cyclical/extends.json)
- [tests/asconfig/index.js](tests/asconfig/index.js)
- [tests/cli/options.js](tests/cli/options.js)
- [util/options.js](util/options.js)
- [util/text.js](util/text.js)

</details>



This document provides a comprehensive guide to using the AssemblyScript command line interface (CLI), which serves as the primary entry point for compiling AssemblyScript code to WebAssembly. For information about programmatic compilation using the Compiler API, see [Compiler API](#4.1).

## Overview

The AssemblyScript CLI consists of two primary binaries: `asc`, the compiler frontend, and `asinit`, a project initializer. The `asc` tool orchestrates the compilation process by parsing command-line arguments, loading configuration files, and invoking the core compiler to generate `.wasm` modules, JavaScript bindings, and TypeScript definitions.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        ASC["bin/asc.js"]
        ASINIT["bin/asinit.js"]
    end

    subgraph "CLI Frontend (cli/index.js)"
        MAIN["main(argv, options)"]
        OPTS_UTIL["util/options.js"]
        CONFIG_LOAD["asconfig.json loader"]
    end

    subgraph "Compiler Core"
        COMPILER["dist/asc.js (Compiler Bundle)"]
    end

    ASC -->|"invokes"| MAIN
    MAIN -->|"uses"| OPTS_UTIL
    MAIN -->|"reads"| CONFIG_LOAD
    MAIN -->|"calls"| COMPILER
    ASINIT -->|"generates"| PROJ["Project Structure"]
```

Sources: [bin/asc.js:29-32](), [cli/index.js:133-157](), [bin/asinit.js:154-165]()

## The `asc` Binary

The `asc` command is the main entry point for compilation. When executed via Node.js, it ensures that the `--enable-source-maps` flag is present by spawning a child process if necessary [bin/asc.js:14-27](). It then calls the `main` function exported by the compiler bundle [bin/asc.js:29-32]().

### Project Initialization with `asinit`

For new projects, the `asinit` utility sets up a recommended directory structure and configuration [bin/asinit.js:110-120](). It creates the following essential files:
*   `assembly/index.ts`: The entry file for the WebAssembly module [bin/asinit.js:101]().
*   `asconfig.json`: Defines build targets like `debug` and `release` [bin/asinit.js:95]().
*   `assembly/tsconfig.json`: Inherits recommended TypeScript settings for AssemblyScript [bin/asinit.js:94]().

Sources: [bin/asinit.js:91-120](), [bin/asinit.js:149-165]()

## CLI Options

The CLI supports a variety of options defined in `cli/index.generated.js` and managed by the utility in `util/options.js`.

### Option Types
The parser handles several data types for flags:
| Type | Description | Internal Code |
|------|-------------|---------------|
| `b` | Boolean flag | [util/options.js:12]() |
| `i` | Integer | [util/options.js:13]() |
| `f` | Float | [util/options.js:14]() |
| `s` | String | [util/options.js:15]() |
| `S` | String Array | [util/options.js:19]() |

### Logic and Merging
The CLI uses `optionsUtil.parse` to convert the `argv` array into a structured object [util/options.js:22-96](). If multiple sources of configuration exist (e.g., CLI arguments and `asconfig.json`), `optionsUtil.merge` handles combining them, respecting mutual exclusivity and array concatenation [util/options.js:174-235]().

Sources: [util/options.js:12-19](), [util/options.js:174-235](), [cli/index.js:156-157]()

## Configuration (`asconfig.json`)

AssemblyScript projects typically use `asconfig.json` to manage complex build pipelines. The CLI automatically looks for this file in the base directory [cli/index.js:208-210]().

### Targets and Extensions
Configuration files can define `targets` (like `debug` or `release`) and can `extend` other JSON files to share common settings [tests/asconfig/index.js:13-21](). The CLI resolves these paths relative to the configuration file's location [util/options.js:247-253]().

```mermaid
graph LR
    subgraph "Option Resolution"
        CLI_ARGS["Command Line Args"]
        ASCONFIG["asconfig.json"]
        EXTENDS["extends.json"]
    end

    EXTENDS -->|"base for"| ASCONFIG
    ASCONFIG -->|"merged with"| CLI_ARGS
    CLI_ARGS -->|"overrides"| FINAL["Final Compiler Options"]
```

Sources: [util/options.js:174-180](), [cli/index.js:208-215]()

## Build and Distribution Pipeline

The CLI coordinates several outputs beyond the raw WebAssembly binary:
1.  **WebAssembly Binary**: Generated via Binaryen integration [cli/index.js:185-186]().
2.  **JavaScript Bindings**: Created using `JSBuilder` to facilitate module instantiation [src/index-wasm.ts:32]().
3.  **TypeScript Definitions**: Created using `TSDBuilder` for type-safe interaction from TypeScript [src/index-wasm.ts:31]().

The CLI also manages the optimization lifecycle, applying Binaryen optimization passes based on the `optimizeLevel` (default 3) and `shrinkLevel` (default 0) [cli/index.js:93-97]().

Sources: [cli/index.js:93-97](), [src/index-wasm.ts:30-33](), [cli/index.js:123-130]()

## Programmatic Usage

While this page covers the command-line interface, the same functionality is available via a JavaScript API. The `asc.main` and `asc.compileString` functions allow for in-memory compilation without disk I/O.

For details, see [Compiler API](#4.1).

Sources: [cli/index.js:116-130](), [cli/index.js:133-157]()

---

# Page: Compiler API

# Compiler API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bin/asc.js](bin/asc.js)
- [bin/asinit.js](bin/asinit.js)
- [cli/index.d.ts](cli/index.d.ts)
- [cli/index.js](cli/index.js)
- [dist/asc.d.ts](dist/asc.d.ts)
- [dist/assemblyscript.d.ts](dist/assemblyscript.d.ts)
- [dist/transform.cjs](dist/transform.cjs)
- [dist/transform.d.ts](dist/transform.d.ts)
- [dist/transform.js](dist/transform.js)
- [eslint.config.js](eslint.config.js)
- [scripts/build-dts.js](scripts/build-dts.js)
- [scripts/build-web.js](scripts/build-web.js)
- [scripts/build.js](scripts/build.js)
- [src/index-wasm.ts](src/index-wasm.ts)
- [src/index.ts](src/index.ts)
- [src/tsconfig.json](src/tsconfig.json)
- [tests/allocators/index.js](tests/allocators/index.js)
- [tests/allocators/runner.js](tests/allocators/runner.js)
- [tests/parser.js](tests/parser.js)
- [util/text.js](util/text.js)

</details>



The AssemblyScript Compiler API provides programmatic access to the AssemblyScript compiler, allowing developers to integrate the compilation process into their own applications, build tools, or environments (Node.js, Browser, Deno).

## Overview

The API is primarily exposed through the `asc` module. It allows for compiling source code from strings or files, managing virtual file systems via memory streams, and extending the compiler's behavior through the Transform API.

### Distribution Structure
The compiler is distributed in several bundles within the `dist/` directory:
- `dist/assemblyscript.js`: The core compiler logic, including the `Program`, `Parser`, and `Options` classes [scripts/build.js:225-231]().
- `dist/asc.js`: The compiler frontend (CLI logic and high-level API) bundled for use in Node.js or the browser [cli/index.js:27-28]().
- `dist/web.js`: A helper for loading AssemblyScript in the browser using import maps [scripts/build-web.js:28-42]().

### Data Flow and Code Entities

The following diagram maps the high-level API functions to the internal code entities they orchestrate.

```mermaid
flowchart LR
    subgraph "Public API Entry"
        ASC_MAIN["asc.main()"]
        ASC_COMPILE["asc.compileString()"]
    end

    subgraph "Internal Logic (cli/index.js)"
        PARSE_OPTS["optionsUtil.parse()"]
        STREAMS["createMemoryStream()"]
        RUN_COMPILER["compiler.main()"]
    end

    subgraph "Core Compiler (src/index.ts)"
        PROG["Program"]
        PARSER["Parser"]
        MODULE["binaryen.Module"]
    end

    ASC_COMPILE -- "wraps" --> ASC_MAIN
    ASC_MAIN -- "uses" --> PARSE_OPTS
    ASC_MAIN -- "captures output" --> STREAMS
    ASC_MAIN -- "instantiates" --> PROG
    PROG -- "contains" --> PARSER
    PROG -- "emits" --> MODULE
```

Sources: [cli/index.js:133-156](), [cli/index.js:116-130](), [cli/index.js:149-150](), [src/index.ts:19-21]()

## Key Functions

### `asc.main(argv, options)`
The primary entry point that mimics the CLI behavior. It accepts an array of strings as `argv` and an `options` object for I/O overrides.

- **`argv`**: An array of command-line arguments (e.g., `["index.ts", "--optimize"]`) [cli/index.js:133-134]().
- **`options`**: An object of type `APIOptions` used to provide custom `readFile`, `writeFile`, and `stdout`/`stderr` streams [cli/index.js:149-154]().

### `asc.compileString(sources, config)`
A convenience wrapper for `main` that takes a map of filenames to source strings. It automatically sets up memory streams and returns the resulting binary and text representations [cli/index.js:116-130]().

Sources: [cli/index.js:116-130](), [cli/index.js:133-135]()

## API Options and Memory Streams

When calling `asc.main`, the `options` argument allows intercepting the compiler's environment.

| Option | Role | Implementation Detail |
| :--- | :--- | :--- |
| `stdout` / `stderr` | Output redirection | Defaults to `createMemoryStream` if not provided [cli/index.js:149-150](). |
| `readFile` | File resolution | Can be used to implement a virtual file system [cli/index.js:151](). |
| `writeFile` | Output capture | Called when the compiler emits `.wasm`, `.wat`, or `.js` files [cli/index.js:152](). |
| `listFiles` | Directory listing | Used for resolving wildcards and library files [cli/index.js:153](). |

### Memory Streams
Memory streams are used to capture compiler output without writing to the physical disk. They implement a `write(data)` method and can be converted back to strings or buffers for processing [cli/index.js:149-150]().

Sources: [cli/index.js:149-154](), [cli/index.js:123-128]()

## Transform API

Transforms are JavaScript classes that hook into the compiler's lifecycle. They are passed via the `transforms` array in `APIOptions`.

### Transform Lifecycle Hooks
A transform can implement the following methods:
1. **`afterParse(parser)`**: Called after all source files have been parsed into an Abstract Syntax Tree (AST) [cli/index.d.ts:276]().
2. **`afterInitialize(program)`**: Called after the `Program` is initialized and types are resolved [cli/index.d.ts:280]().
3. **`afterCompile(module)`**: Called after the `binaryen.Module` has been generated but before it is emitted as a binary [cli/index.d.ts:284]().

```mermaid
sequenceDiagram
    participant API as asc.main()
    participant T as Transform
    participant P as Parser
    participant PRG as Program
    participant BIN as Binaryen

    API->>P: parseFile()
    P-->>T: afterParse(parser)
    API->>PRG: initialize()
    PRG-->>T: afterInitialize(program)
    API->>BIN: compile()
    BIN-->>T: afterCompile(module)
```

Sources: [cli/index.d.ts:246-284](), [cli/index.js:133-135]()

## Configuration Options

The API supports all CLI options via the `CompilerOptions` interface. These are converted to arguments using `configToArguments` [cli/index.js:99-113]().

### Core Options Summary
- **Optimization**: `optimize`, `optimizeLevel` (0-3), `shrinkLevel` (0-2) [cli/index.js:93-96]().
- **Features**: `importMemory`, `noExportMemory`, `initialMemory`, `maximumMemory` [cli/index.d.ts:131-137]().
- **Runtime**: `runtime` (incremental, minimal, stub) [cli/index.d.ts:114]().

Sources: [cli/index.js:93-113](), [cli/index.d.ts:79-156]()

## Build and Distribution

The compiler is built using `esbuild` [scripts/build.js:4-10](). The build process bundles diagnostic messages and the standard library into the distribution.

- **Standard Library Integration**: The `stdlibPlugin` reads files from `std/assembly/` and embeds them as strings in `cli/index.generated.js` [scripts/build.js:60-112]().
- **Diagnostic Messages**: The `diagnosticsPlugin` converts `src/diagnosticMessages.json` into the `DiagnosticCode` enum and `diagnosticCodeToString` utility [scripts/build.js:116-169]().

Sources: [scripts/build.js:60-112](), [scripts/build.js:116-169](), [scripts/build-web.js:7-43]()

---

# Page: JavaScript Integration

# JavaScript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/loader/README.md](lib/loader/README.md)
- [lib/loader/index.d.ts](lib/loader/index.d.ts)
- [lib/loader/index.js](lib/loader/index.js)
- [lib/loader/package.json](lib/loader/package.json)
- [lib/loader/tests/assembly/index.ts](lib/loader/tests/assembly/index.ts)
- [lib/loader/tests/build/default.wasm](lib/loader/tests/build/default.wasm)
- [lib/loader/tests/build/legacy.wasm](lib/loader/tests/build/legacy.wasm)
- [lib/loader/tests/index.html](lib/loader/tests/index.html)
- [lib/loader/tests/index.js](lib/loader/tests/index.js)
- [src/bindings/js.ts](src/bindings/js.ts)
- [tests/compiler/bindings/esm.debug.js](tests/compiler/bindings/esm.debug.js)
- [tests/compiler/bindings/esm.release.js](tests/compiler/bindings/esm.release.js)
- [tests/compiler/bindings/noExportRuntime.debug.js](tests/compiler/bindings/noExportRuntime.debug.js)
- [tests/compiler/bindings/noExportRuntime.release.js](tests/compiler/bindings/noExportRuntime.release.js)
- [tests/compiler/bindings/raw.debug.js](tests/compiler/bindings/raw.debug.js)
- [tests/compiler/bindings/raw.release.js](tests/compiler/bindings/raw.release.js)

</details>



This page documents how AssemblyScript modules integrate with JavaScript environments. It covers the mechanisms for instantiating WebAssembly modules and managing data transfer between JavaScript and WebAssembly.

## Overview

AssemblyScript's JavaScript integration layer provides a bridge between WebAssembly modules and JavaScript host environments. This integration is primarily facilitated through two mechanisms: the **AssemblyScript Loader** (a runtime library) and the **JS Bindings Generator** (a compiler-time feature).

**Note:** The AssemblyScript loader has been deprecated as of AssemblyScript 0.20. It is recommended to switch to the new [JavaScript Bindings Generator](#5.1) which generates static glue code at compile-time. [lib/loader/README.md:5-6]()

The JavaScript integration system addresses several key challenges:
1.  **Module Instantiation**: Simplifying the process of loading and linking WebAssembly modules.
2.  **Memory Management**: Facilitating access to the WebAssembly module's linear memory.
3.  **Lifting and Lowering**: Converting complex types (strings, arrays, objects) between JS and Wasm.
4.  **Reference Counting**: Managing the lifetime of managed objects across the JS/Wasm boundary.

Sources: [lib/loader/README.md:1-5](), [src/bindings/js.ts:51-99]()

## Integration Architecture

The following diagram illustrates how the system components associate with specific code entities to bridge the JS/Wasm gap.

### Architecture Mapping
```mermaid
flowchart TB
    subgraph "JavaScript Host"
        App["JS Application"]
        Loader["lib/loader/index.js"]
        GeneratedJS["Generated Bindings (JSBuilder)"]
    end

    subgraph "WebAssembly Module"
        Exports["Module Exports"]
        WasmMem["WebAssembly.Memory"]
        Runtime["AS Runtime (__new, __pin)"]
    end

    App -->|instantiate| Loader
    App -->|call| GeneratedJS
    
    Loader -.->|ASUtil Interface| Exports
    GeneratedJS -->|__lift / __lower| WasmMem
    GeneratedJS -->|Manage Lifetime| Runtime
    
    subgraph "Core Integration Entities"
        direction LR
        JSBuilder["src/bindings/js.ts: JSBuilder"]
        LoaderLib["lib/loader/index.js: postInstantiate"]
        RTTI["__rtti_base"]
    end

    LoaderLib -.->|Reads| RTTI
    JSBuilder -.->|Generates| GeneratedJS
```
Sources: [lib/loader/index.js:96-111](), [src/bindings/js.ts:113-118](), [lib/loader/index.d.ts:23-100]()

## The Loader Library

The AssemblyScript loader is a tiny module loader that makes working with AssemblyScript modules convenient by mirroring the WebAssembly API while providing utilities to allocate and read strings, arrays, and classes.

### Key Utilities (`ASUtil`)
The loader mixes in several utility methods into the module's exports:
*   **Strings**: `__newString` and `__getString` for UTF-16 conversion. [lib/loader/index.js:137-169]()
*   **Arrays**: `__newArray`, `__getArray`, and `__getArrayView` which utilize Runtime Type Information (RTTI) to correctly interpret memory layout. [lib/loader/index.js:191-226]()
*   **Lifetime**: `__pin` and `__unpin` to manually protect objects from the AssemblyScript Garbage Collector. [lib/loader/index.js:101-102]()

For details, see [Loader Library](#5.2).

## JavaScript Bindings Generator

The Bindings Generator (`JSBuilder`) is a compiler component that produces static JavaScript glue code. Unlike the loader, which is a generic runtime library, the generated bindings are tailored to the specific exports and imports of your AssemblyScript program.

### Lifting and Lowering
The generator handles the "Lifting" (Wasm -> JS) and "Lowering" (JS -> Wasm) of complex types:
*   **Lifting**: Reading a pointer from Wasm memory and creating a corresponding JS representation (e.g., `__liftString`). [src/bindings/js.ts:127-130]()
*   **Lowering**: Taking a JS object and allocating/writing it into Wasm memory (e.g., `__lowerString`). [src/bindings/js.ts:127-130]()

### Binding Logic Flow
```mermaid
flowchart LR
    subgraph "JS Input"
        Input["JS String/Array"]
    end

    subgraph "Generated Glue"
        Lower["__lowerString()"]
        Retain["__retain()"]
        Call["exports.func()"]
        Release["__release()"]
        Lift["__liftString()"]
    end

    subgraph "Wasm Module"
        Func["Wasm Function"]
        Heap["Wasm Heap"]
    end

    Input --> Lower
    Lower -->|Allocate| Heap
    Lower --> Retain
    Retain --> Call
    Call --> Func
    Func -->|Return Pointer| Lift
    Call --> Release
    Release -->|Cleanup| Heap
    Lift --> Output["JS Result"]
```
Sources: [src/bindings/js.ts:189-205](), [tests/compiler/bindings/esm.debug.js:107-116]()

For details, see [JavaScript Bindings Generator](#5.1).

## Complex Type Handling

### Runtime Type Information (RTTI)
Integration relies on RTTI stored at `__rtti_base` in the Wasm module. This information includes:
*   **Flags**: Identifying if a type is an `ARRAY`, `STRING`, or `ARRAYBUFFERVIEW`. [lib/loader/index.js:11-13]()
*   **Alignment**: The memory alignment of values (e.g., `VAL_ALIGN_OFFSET`). [lib/loader/index.js:16]()
*   **Signedness**: Whether numeric values are signed or floating point. [lib/loader/index.js:18-19]()

### Reference Counting and Finalization
To prevent memory leaks and use-after-free errors, the integration layer manages object lifetimes:
*   **Pinning**: Objects passed to JS are often "pinned" or "retained" so the AssemblyScript GC doesn't collect them while JS still holds a reference. [src/bindings/js.ts:136-137]()
*   **Internref**: The generator uses an `Internref` pattern (and potentially `FinalizationRegistry`) to track when JS objects are garbage collected so they can be "unpinned" in Wasm. [src/bindings/js.ts:134-135]()

Sources: [lib/loader/index.js:113-124](), [src/bindings/js.ts:134-137]()

## TypeScript Definitions Generator
In addition to JS glue code, AssemblyScript can generate `.d.ts` files. These files provide type definitions for the generated JS bindings, allowing for a type-safe development experience in TypeScript projects.

Sources: [lib/loader/index.d.ts:1-125](), [src/bindings/js.ts:113-118]()

---

# Page: JavaScript Bindings Generator

# JavaScript Bindings Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bindings/js.ts](src/bindings/js.ts)
- [src/bindings/tsd.ts](src/bindings/tsd.ts)
- [tests/compiler/bindings/esm.debug.d.ts](tests/compiler/bindings/esm.debug.d.ts)
- [tests/compiler/bindings/esm.debug.js](tests/compiler/bindings/esm.debug.js)
- [tests/compiler/bindings/esm.debug.wat](tests/compiler/bindings/esm.debug.wat)
- [tests/compiler/bindings/esm.json](tests/compiler/bindings/esm.json)
- [tests/compiler/bindings/esm.release.d.ts](tests/compiler/bindings/esm.release.d.ts)
- [tests/compiler/bindings/esm.release.js](tests/compiler/bindings/esm.release.js)
- [tests/compiler/bindings/esm.release.wat](tests/compiler/bindings/esm.release.wat)
- [tests/compiler/bindings/esm.ts](tests/compiler/bindings/esm.ts)
- [tests/compiler/bindings/noExportRuntime.debug.d.ts](tests/compiler/bindings/noExportRuntime.debug.d.ts)
- [tests/compiler/bindings/noExportRuntime.debug.js](tests/compiler/bindings/noExportRuntime.debug.js)
- [tests/compiler/bindings/noExportRuntime.debug.wat](tests/compiler/bindings/noExportRuntime.debug.wat)
- [tests/compiler/bindings/noExportRuntime.json](tests/compiler/bindings/noExportRuntime.json)
- [tests/compiler/bindings/noExportRuntime.release.d.ts](tests/compiler/bindings/noExportRuntime.release.d.ts)
- [tests/compiler/bindings/noExportRuntime.release.js](tests/compiler/bindings/noExportRuntime.release.js)
- [tests/compiler/bindings/raw.debug.d.ts](tests/compiler/bindings/raw.debug.d.ts)
- [tests/compiler/bindings/raw.debug.js](tests/compiler/bindings/raw.debug.js)
- [tests/compiler/bindings/raw.debug.wat](tests/compiler/bindings/raw.debug.wat)
- [tests/compiler/bindings/raw.release.d.ts](tests/compiler/bindings/raw.release.d.ts)
- [tests/compiler/bindings/raw.release.js](tests/compiler/bindings/raw.release.js)
- [tests/compiler/bindings/raw.release.wat](tests/compiler/bindings/raw.release.wat)

</details>



## Purpose and Scope

The JavaScript Bindings Generator is a core component of AssemblyScript that automatically generates JavaScript code to interface between WebAssembly modules and JavaScript environments. It handles the complexities of type marshaling—specifically the **lifting** (Wasm to JS) and **lowering** (JS to Wasm) of complex types like strings, arrays, and records—while managing memory through reference counting and pinning.

The system consists of two primary builders:
1.  **JSBuilder**: Generates the JavaScript glue code.
2.  **TSDBuilder**: Generates the corresponding TypeScript definition (`.d.ts`) files.

## Architecture Overview

The bindings generator operates as a post-compilation step that analyzes the `Program` object and its exports. It uses the `ExportsWalker` pattern to traverse the module's public API.

```mermaid
flowchart TB
    subgraph "AssemblyScript Compiler"
        [Program] --> [ExportsWalker]
        [ExportsWalker] --> [JSBuilder]
        [ExportsWalker] --> [TSDBuilder]
    end
    
    subgraph "JSBuilder Logic"
        [JSBuilder] --> [makeLiftFromValue]
        [JSBuilder] --> [makeLowerToValue]
        [makeLowerToValue] --> [__retain/__pin]
        [makeLiftFromValue] --> [__release/__unpin]
    end

    subgraph "Generated Output"
        [JSBuilder] --> JS[".js Bindings"]
        [TSDBuilder] --> TSD[".d.ts Definitions"]
    end
```

Sources: [src/bindings/js.ts:113-118](), [src/bindings/tsd.ts:37-42](), [src/bindings/util.ts:1-10]()

## JSBuilder and the ExportsWalker Pattern

The `JSBuilder` class extends `ExportsWalker` [src/bindings/js.ts:113](). It overrides methods like `visitGlobal`, `visitFunction`, and `visitEnum` to emit JavaScript code into a string buffer (`sb`).

### Key Functions
- `JSBuilder.build(program, esm)`: The entry point for generating bindings [src/bindings/js.ts:116-118]().
- `makeLiftFromValue`: Generates code to convert a Wasm value (usually a pointer or numeric type) into a JS representation [src/bindings/js.ts:692-758]().
- `makeLowerToValue`: Generates code to convert a JS value into a Wasm-compatible value (lowering strings to pointers, etc.) [src/bindings/js.ts:760-846]().

Sources: [src/bindings/js.ts:113-168](), [src/bindings/js.ts:692-846]()

## Lifting and Lowering

Because WebAssembly only supports numeric types (i32, i64, f32, f64) and references (externref), the bindings generator must emit logic to handle AssemblyScript's high-level types.

### Type Mapping Logic

| AS Type | JS Action (Lowering) | JS Action (Lifting) |
| :--- | :--- | :--- |
| `string` | `__lowerString(val)` [src/bindings/js.ts:784]() | `__liftString(ptr)` [src/bindings/js.ts:712]() |
| `Array<T>` | `__lowerArray(...)` [src/bindings/js.ts:803]() | `__liftArray(...)` [src/bindings/js.ts:724]() |
| `StaticArray<T>` | `__lowerStaticArray(...)` [src/bindings/js.ts:811]() | `__liftStaticArray(...)` [src/bindings/js.ts:732]() |
| `TypedArray` | `__lowerTypedArray(...)` [src/bindings/js.ts:819]() | `__liftTypedArray(...)` [src/bindings/js.ts:740]() |
| `i64/u64` | BigInt coercion [src/bindings/js.ts:773]() | `BigInt.asIntN/asUintN` [src/bindings/js.ts:705]() |

### Data Flow for Complex Types
When a JS function calls an AssemblyScript export with a string:
1.  **Lowering**: The JS string is converted to a Wasm string pointer via `__lowerString`.
2.  **Pinning**: If the object is managed by the AS GC, it is pinned via `__pin` to prevent collection during the call [tests/compiler/bindings/esm.debug.js:109]().
3.  **Call**: The Wasm function is executed.
4.  **Lifting**: The result (if complex) is converted back via `__lift...`.
5.  **Unpinning**: The input pointers are unpinned via `__release` [tests/compiler/bindings/esm.debug.js:114]().

Sources: [src/bindings/js.ts:692-846](), [tests/compiler/bindings/esm.debug.js:97-175]()

## Reference Counting and Pinning

To safely pass objects between the JS GC and the AssemblyScript GC, the generator implements a pinning mechanism.

- **`__retain`**: Increments the reference count of an AS object [tests/compiler/bindings/esm.debug.js:371]().
- **`__release`**: Decrements the reference count [tests/compiler/bindings/esm.debug.js:380]().
- **`__notnull`**: Throws a `TypeError` if a non-nullable argument receives `null` or `undefined` [tests/compiler/bindings/esm.debug.js:364]().

### The Internref Pattern
For classes that cannot be represented as plain JS objects (e.g., those with constructors or private members), the generator uses `Internref`. These are numeric wrappers that extend `Number` [tests/compiler/bindings/noExportRuntime.debug.js:118-123]().

```mermaid
sequenceDiagram
    participant JS as "JavaScript Context"
    participant Bindings as "Generated Bindings"
    participant Wasm as "Wasm Module (AS Runtime)"
    
    JS->>Bindings: call stringFunction("hello")
    Bindings->>Wasm: __lowerString("hello") -> returns ptr
    Bindings->>Wasm: __retain(ptr)
    Bindings->>Wasm: stringFunction(ptr)
    Wasm-->>Bindings: returns result_ptr
    Bindings->>Wasm: __liftString(result_ptr) -> returns "HELLO"
    Bindings->>Wasm: __release(ptr)
    Bindings->>JS: return "HELLO"
```

Sources: [src/bindings/js.ts:853-894](), [tests/compiler/bindings/esm.debug.js:107-116](), [tests/compiler/bindings/noExportRuntime.debug.js:118-123]()

## TSD Generator

The `TSDBuilder` generates TypeScript definitions to ensure type safety when consuming the generated bindings. It maps AssemblyScript's internal types to their nearest TypeScript equivalents.

### Type Mapping in TSDBuilder
- `Type.bool` -> `boolean` [src/bindings/tsd.ts:265]()
- `Type.i8/i16/i32/f32/f64` -> `number` [src/bindings/tsd.ts:275]()
- `Type.i64/u64` -> `bigint` [src/bindings/tsd.ts:279]()
- `Class` (Plain) -> `interface` [src/bindings/tsd.ts:311]()

The builder also handles **Record types**. If a class is "plain" (no constructor, all public members), it is emitted as a structural interface in the `.d.ts` file [src/bindings/tsd.ts:311-332]().

Sources: [src/bindings/tsd.ts:37-42](), [src/bindings/tsd.ts:262-350]()

## Summary of Implementation Oddities

1.  **Little Endian Assumption**: The bindings assume a little-endian architecture for typed array efficiency [src/bindings/js.ts:92-94]().
2.  **Optional BigInts**: These must be coerced to `0n` because JS does not implicitly coerce `null` to BigInt [src/bindings/js.ts:89-90]().
3.  **Variable Arguments**: Functions with optional parameters use `exports.__setArgumentsLength(arguments.length)` to inform the Wasm binary how many arguments were actually provided [src/bindings/js.ts:85-87](), [tests/compiler/bindings/esm.debug.js:122]().

Sources: [src/bindings/js.ts:51-99](), [tests/compiler/bindings/esm.debug.js:117-127]()

---

# Page: Loader Library

# Loader Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/loader/README.md](lib/loader/README.md)
- [lib/loader/index.d.ts](lib/loader/index.d.ts)
- [lib/loader/index.js](lib/loader/index.js)
- [lib/loader/package.json](lib/loader/package.json)
- [lib/loader/tests/assembly/index.ts](lib/loader/tests/assembly/index.ts)
- [lib/loader/tests/build/default.wasm](lib/loader/tests/build/default.wasm)
- [lib/loader/tests/build/legacy.wasm](lib/loader/tests/build/legacy.wasm)
- [lib/loader/tests/index.html](lib/loader/tests/index.html)
- [lib/loader/tests/index.js](lib/loader/tests/index.js)
- [lib/loader/tests/umd/index.js](lib/loader/tests/umd/index.js)
- [lib/loader/tests/umd/package.json](lib/loader/tests/umd/package.json)
- [lib/loader/umd/index.d.ts](lib/loader/umd/index.d.ts)
- [lib/loader/umd/index.js](lib/loader/umd/index.js)

</details>



The AssemblyScript Loader (`lib/loader`) is a utility library designed to facilitate the interaction between WebAssembly modules and JavaScript. It provides a set of helpers for instantiating modules, managing memory, and marshaling complex types such as strings, arrays, and classes that the standard `WebAssembly` API does not handle natively.

**Note:** The loader has been deprecated since AssemblyScript 0.20 in favor of static [JavaScript Bindings Generator](./5.1.-JavaScript-Bindings-Generator) but remains in the codebase for legacy support [lib/loader/README.md:5-6]().

## Instantiation Methods

The loader provides three primary methods for instantiating AssemblyScript modules. These methods mirror the standard WebAssembly APIs but mix in the `ASUtil` interface into the resulting exports.

| Function | Description | Source |
| :--- | :--- | :--- |
| `instantiate<T>` | Asynchronously instantiates from a `Module`, `BufferSource`, or `Response`. | [lib/loader/index.d.ts:103-106]() |
| `instantiateSync<T>` | Synchronously instantiates from a `Module` or `BufferSource`. | [lib/loader/index.d.ts:108-112]() |
| `instantiateStreaming<T>` | Asynchronously instantiates from a `Response` (e.g., from `fetch`). | [lib/loader/index.d.ts:115-118]() |

### Data Flow: Instantiation Pipeline

The following diagram illustrates how the loader prepares imports and wraps exports during the instantiation process.

**Loader Instantiation Logic**
```mermaid
graph TD
    subgraph "Input Space"
        Source["source: Module | Buffer | Response"]
        Imports["imports: Imports"]
    end

    subgraph "lib/loader/index.js"
        Pre["preInstantiate(imports)"]
        WasmInst["WebAssembly.instantiate"]
        Post["postInstantiate(extendedExports, instance)"]
        
        subgraph "ASUtil Mixins"
            StringH["__getString / __newString"]
            ArrayH["__getArray / __newArray"]
            PinH["__pin / __unpin"]
        end
    end

    Source --> WasmInst
    Imports --> Pre
    Pre -->|"extendedExports (env.abort, env.trace)"| WasmInst
    WasmInst -->|"instance"| Post
    Post --> StringH & ArrayH & PinH
    Post --> Result["ResultObject with ASUtil & T exports"]
```
Sources: [lib/loader/index.js:70-124](), [lib/loader/index.js:96-111]()

## ASUtil Interface

The `ASUtil` interface is mixed into the `exports` of the instantiated module. It provides the low-level machinery for interacting with the AssemblyScript runtime.

### Memory Management and Pinning
AssemblyScript's garbage collector (GC) needs to know if an object is still in use by JavaScript to prevent it from being collected.
- `__pin(ptr: number): number`: Pins a managed object externally [lib/loader/index.d.ts:95]().
- `__unpin(ptr: number): void`: Unpins an object, allowing the GC to reclaim it [lib/loader/index.d.ts:97]().
- `__collect()`: Manually triggers a GC cycle [lib/loader/index.d.ts:99]().

### String Helpers
Strings in AssemblyScript are stored as UTF-16 encoded data with a specific header [lib/loader/index.js:1-8]().
- `__newString(str: string): number`: Allocates a new string in the module's memory [lib/loader/index.js:137-144]().
- `__getString(ptr: number): string`: Reads a string from memory, handling different lengths and potential stack overflows via `STRING_CHUNKSIZE` [lib/loader/index.js:161-167](), [lib/loader/index.js:45]().

### Array and Buffer Helpers
The loader supports various array types (Array, StaticArray, TypedArray) using Runtime Type Information (RTTI).
- `__newArray(id: number, values: number[]): number`: Allocates an array based on its internal class ID [lib/loader/index.js:191-197]().
- `__getArray(ptr: number): number[]`: Copies array values from memory to a JS array [lib/loader/index.d.ts:33]().
- `__getArrayView(ptr: number): ArrayBufferView`: Returns a live view (TypedArray) on the module's memory [lib/loader/index.d.ts:58]().

Sources: [lib/loader/index.d.ts:23-100](), [lib/loader/index.js:137-197]()

## Runtime Type Information (RTTI)

To correctly marshal data, the loader reads RTTI generated by the compiler. The compiler exports `__rtti_base`, which points to a table of flags describing every class.

### RTTI Flags
The loader uses bitmasks to identify the nature of a type at a specific pointer:
- `ARRAYBUFFERVIEW`: `1 << 0` [lib/loader/index.js:11]()
- `ARRAY`: `1 << 1` [lib/loader/index.js:12]()
- `STATICARRAY`: `1 << 2` [lib/loader/index.js:13]()
- `VAL_ALIGN_OFFSET`: `6` (used to determine element size) [lib/loader/index.js:16]()
- `VAL_SIGNED`: `1 << 11` [lib/loader/index.js:18]()
- `VAL_FLOAT`: `1 << 12` [lib/loader/index.js:19]()

**RTTI Resolution Logic**
```mermaid
graph LR
    Ptr["Pointer (ptr)"] --> GetID["ID = U32[ptr - 8]"]
    GetID --> GetInfo["getTypeinfo(ID)"]
    GetInfo --> RTTI["RTTI Flags (info)"]
    
    subgraph "lib/loader/index.js: getTypeinfo"
        RTTI_BASE["__rtti_base"]
        Count["getTypeinfoCount"]
        RTTI_BASE --> Count
        Count -->|"U32[__rtti_base + 4 + ID]"| InfoVal["Flags"]
    end
    
    InfoVal --> IsArray{"info & ARRAY?"}
    InfoVal --> Align["getValueAlign(info)"]
```
Sources: [lib/loader/index.js:112-130](), [lib/loader/index.js:1-21]()

## Export Demangling

AssemblyScript exports can be mangled (e.g., `namespace.FunctionName`). The `demangle` function transforms the flat `instance.exports` object into a nested JavaScript object structure that mirrors the AssemblyScript source.

- **Functionality**: Iterates through export keys, splits them by dots, and builds a tree of objects [lib/loader/index.d.ts:121-124]().
- **Class Support**: If an export represents a class, the loader attaches a `.wrap(ptr)` method to the demangled class constructor, allowing JS to wrap raw pointers in a friendly class interface [lib/loader/README.md:173-181]().

Sources: [lib/loader/index.js:120-125](), [lib/loader/README.md:151-181]()

## Distribution and UMD Build

The loader is distributed as both an ES Module and a UMD bundle to support various environments (Node.js, Browser, Bundlers).

- **ESM**: Located at `lib/loader/index.js` [lib/loader/package.json:31]().
- **UMD**: Located at `lib/loader/umd/index.js`, generated via `esm2umd` [lib/loader/package.json:38]().
- **TypeScript**: Type definitions are provided in `lib/loader/index.d.ts` [lib/loader/package.json:29]().

Sources: [lib/loader/package.json:27-33](), [lib/loader/umd/index.js:1-12]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/memory.ts](std/assembly/memory.ts)
- [std/assembly/rt/index-incremental.ts](std/assembly/rt/index-incremental.ts)
- [std/assembly/rt/index-minimal.ts](std/assembly/rt/index-minimal.ts)
- [std/assembly/rt/index-stub.ts](std/assembly/rt/index-stub.ts)
- [std/assembly/rt/tlsf.ts](std/assembly/rt/tlsf.ts)

</details>



This wiki page describes how memory is organized, allocated, tracked, and reclaimed in AssemblyScript. It covers the core memory management systems that enable safe and efficient memory usage in AssemblyScript programs. For information about specific memory operations like `memcpy` and logical operations, see [Memory Operations](#6.1).

## Overview

AssemblyScript's memory management consists of several integrated components:

1.  **WebAssembly Linear Memory Model**: The fundamental memory architecture.
2.  **Memory Layout**: Organization of data, stack, and heap regions.
3.  **Memory Allocation**: The TLSF algorithm for efficient allocation.
4.  **Garbage Collection**: Strategies like ITCMS and TCMS for automatic memory reclamation.
5.  **Runtime Interface**: The set of built-in functions (`__new`, `__pin`, `__unpin`, `__collect`) that manage the object lifecycle.

Sources: [std/assembly/memory.ts:4-123](), [std/assembly/rt/tlsf.ts:5-10]()

## WebAssembly Memory Model

AssemblyScript uses the WebAssembly linear memory model—a contiguous array of bytes. The memory boundaries are defined by specific symbols provided by the compiler.

### Memory Layout Diagram

```mermaid
graph TD
    subgraph "WebAssembly Linear Memory"
        Data["Data Region"]
        Stack["Stack Region"]
        Heap["Heap Region"]
    end
    
    Data --> DataEnd["__data_end [builtin]\nEnd of static data"]
    Stack --> StackPtr["__stack_pointer [builtin]\nCurrent stack top"]
    Heap --> HeapBase["__heap_base [builtin]\nStart of heap"]
    
    StackPtr -- "Stack grows down" --> HeapBase
    HeapBase -- "Heap grows up" --> MemEnd["memory.size()"]
```

The memory consists of three main regions:
*   **Data Region**: Contains static data such as string literals. Its end is marked by `__data_end`.
*   **Stack Region**: Used for local variables and managed by `__stack_pointer`.
*   **Heap Region**: Used for dynamic allocations, starting at `__heap_base`.

Sources: [std/assembly/memory.ts:81-91]()

## Memory Allocation (TLSF)

AssemblyScript uses the **Two-Level Segregated Fit (TLSF)** memory allocator. It is designed to provide $O(1)$ allocation and deallocation with minimal fragmentation.

### TLSF Code Entity Mapping

```mermaid
graph TD
    subgraph "std/assembly/rt/tlsf.ts"
        RootClass["Root [class]"]
        BlockClass["Block [class]"]
        ROOT_VAR["ROOT [instance]"]
    end

    ROOT_VAR -->|"manages"| RootClass
    RootClass -->|"flMap"| FirstLevel["First Level Bitmap"]
    RootClass -->|"slMap"| SecondLevel["Second Level Bitmaps"]
    
    BlockClass -->|"mmInfo"| SizeTags["Size & Tags (FREE/LEFTFREE)"]
    BlockClass -->|"prev/next"| FreeList["Free List Pointers"]

    ROOT_VAR -->|"contains"| BlockClass
```

The allocator organizes free blocks into size classes. The `Root` structure contains bitmaps (`flMap` and `slMap`) to quickly find the smallest available block that fits a request. Each `Block` contains a header with `mmInfo` (size and status tags) and pointers for the doubly-linked free list.

Sources: [std/assembly/rt/tlsf.ts:19-78](), [std/assembly/rt/tlsf.ts:121-137]()

## Garbage Collection Strategies

AssemblyScript provides multiple runtime modes that determine how memory is reclaimed. For a detailed comparison, see [Runtime and Memory Management](#3.6).

| Runtime Mode | Implementation | Description |
| :--- | :--- | :--- |
| **Incremental** | `itcms.ts` | Incremental Tri-Color Mark and Sweep. Best for low-latency applications. |
| **Minimal** | `tcms.ts` | Non-incremental (Stop-the-world) Mark and Sweep. Smaller binary size. |
| **Stub** | `stub.ts` | A minimal allocator that does not reclaim memory (except for the most recent block). |

### ITCMS Object States
The Incremental GC (ITCMS) uses a tri-color scheme to track reachability during its cycles:
*   **White**: Candidate for collection.
*   **Gray**: Reachable, but its children haven't been scanned.
*   **Black**: Reachable and scanned.

Sources: [std/assembly/rt/index-incremental.ts:1-3](), [std/assembly/rt/index-minimal.ts:1-3](), [std/assembly/rt/index-stub.ts:1-2]()

## Low-Level Memory Interface

The `memory` namespace provides direct access to WebAssembly memory opcodes and utility functions.

*   `memory.size()`: Returns the current number of 64KB pages.
*   `memory.grow(pages)`: Increases memory size.
*   `memory.copy(dst, src, n)`: Copies bytes (equivalent to `memmove`).
*   `memory.fill(dst, c, n)`: Fills memory with a byte value.
*   `memory.data<T>(size)`: Obtains a pointer to a static chunk of memory.

For detailed documentation on these operations, see [Memory Operations](#6.1).

Sources: [std/assembly/memory.ts:5-79]()

## Heap Interface

The `heap` namespace provides a higher-level interface to the allocator, similar to `malloc` and `free` in C.

*   `heap.alloc(size)`: Allocates a block. Calls the internal `__alloc`.
*   `heap.realloc(ptr, size)`: Resizes an existing block.
*   `heap.free(ptr)`: Manually frees a block.
*   `heap.reset()`: Dangerously resets the entire heap (supported by the **stub** runtime).

Sources: [std/assembly/memory.ts:94-123]()

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/rtrace/README.md](lib/rtrace/README.md)
- [lib/rtrace/index.d.ts](lib/rtrace/index.d.ts)
- [lib/rtrace/index.js](lib/rtrace/index.js)
- [lib/rtrace/package.json](lib/rtrace/package.json)
- [lib/rtrace/tests/index.js](lib/rtrace/tests/index.js)
- [lib/rtrace/umd/index.d.ts](lib/rtrace/umd/index.d.ts)
- [lib/rtrace/umd/index.js](lib/rtrace/umd/index.js)
- [lib/rtrace/umd/package.json](lib/rtrace/umd/package.json)
- [src/passes/shadowstack.ts](src/passes/shadowstack.ts)
- [std/assembly/memory.ts](std/assembly/memory.ts)
- [std/assembly/rt/rtrace.ts](std/assembly/rt/rtrace.ts)
- [tests/compiler/resolve-function-expression.debug.wat](tests/compiler/resolve-function-expression.debug.wat)
- [tests/compiler/resolve-propertyaccess.debug.wat](tests/compiler/resolve-propertyaccess.debug.wat)
- [tests/compiler/resolve-unary.debug.wat](tests/compiler/resolve-unary.debug.wat)
- [tests/compiler/resolve-unary.release.wat](tests/compiler/resolve-unary.release.wat)
- [tests/compiler/resolve-unary.ts](tests/compiler/resolve-unary.ts)
- [tests/compiler/std/string-casemapping.debug.wat](tests/compiler/std/string-casemapping.debug.wat)

</details>



## Purpose and Scope

This document details low-level memory operations in AssemblyScript, including the `memory` and `heap` namespaces, atomic wait operations, and the `Rtrace` memory tracking library. These operations provide direct access to WebAssembly linear memory, bulk memory instructions, and instrumentation for debugging memory leaks or corruption.

## The memory Namespace

The `memory` namespace provides built-in functions that map directly to WebAssembly instructions or optimized standard library implementations.

### Core Memory Functions

| Function | Description | Implementation Detail |
|:---|:---|:---|
| `memory.size()` | Returns the current memory size in pages (64KB). | Built-in WebAssembly `memory.size` opcode [[std/assembly/memory.ts:10-10]](). |
| `memory.grow(pages)` | Increases memory by the given number of pages. | Built-in WebAssembly `memory.grow` opcode [[std/assembly/memory.ts:15-15]](). |
| `memory.fill(dst, c, n)` | Fills memory with a byte value. | Uses WebAssembly `memory.fill` if bulk-memory is enabled; otherwise falls back to `memset` [[std/assembly/memory.ts:20-22]](). |
| `memory.copy(dst, src, n)` | Copies a section of memory. | Uses WebAssembly `memory.copy` if bulk-memory is enabled; otherwise falls back to `memmove` [[std/assembly/memory.ts:27-29]](). |
| `memory.repeat(dst, src, len, count)` | Repeats a memory section. | Implemented via a loop calling `memory.copy` [[std/assembly/memory.ts:59-66]](). |
| `memory.compare(vl, vr, n)` | Compares two memory sections. | Wraps the `memcmp` utility [[std/assembly/memory.ts:71-73]](). |

### Static Memory Offsets
AssemblyScript exposes several built-in constants representing the layout of the WebAssembly module's data and stack:
* `__data_end`: The end address of static data segments [[std/assembly/memory.ts:83-83]]().
* `__stack_pointer`: The current address of the shadow or system stack [[std/assembly/memory.ts:87-87]]().
* `__heap_base`: The starting address of the dynamic heap [[std/assembly/memory.ts:91-91]]().

Sources:
- [std/assembly/memory.ts:5-92]()

## Dynamic Heap Management

The `heap` namespace provides an interface for dynamic memory allocation, abstraction over the specific runtime (TLSF, ITCMS, or Stub) used by the module.

#### Heap Operation Flow
```mermaid
graph TD
    subgraph "AssemblyScript Space"
        A["heap.alloc(size)"] --> B["__alloc(size)"]
        C["heap.realloc(ptr, size)"] --> D["__realloc(ptr, size)"]
        E["heap.free(ptr)"] --> F["__free(ptr)"]
    end

    subgraph "Runtime Implementation"
        B --> G["TLSF Allocator / ITCMS"]
        D --> G
        F --> G
    end

    subgraph "Wasm Linear Memory"
        G --> H["memory.grow"]
    end
```

Sources:
- [std/assembly/memory.ts:94-123]()

## Atomic Operations

The `memory.atomic` namespace provides support for WebAssembly threads and synchronization.

* **`wait32(ptr, expected, timeout)`**: Suspends the calling thread until notified or timeout, checking if the 32-bit value at `ptr` matches `expected` [[std/assembly/memory.ts:35-35]]().
* **`wait64(ptr, expected, timeout)`**: Same as above but for 64-bit values [[std/assembly/memory.ts:39-39]]().

Sources:
- [std/assembly/memory.ts:31-40]()

## Rtrace: Memory Tracking and Sanitization

`Rtrace` is a utility library used to sanitize the AssemblyScript runtime by tracking allocations, frees, and memory accesses. It is typically used during testing to detect leaks or out-of-bounds (OOB) errors.

### Shadow Memory Mechanism
`Rtrace` maintains a "shadow memory" that mirrors the WebAssembly linear memory. Each allocated block is marked in the shadow memory with its own pointer address.

#### Rtrace Validation Logic
```mermaid
flowchart TD
    A["onstore(ptr, offset, bytes)"] --> B["accessShadow(ptr + offset)"]
    B --> C["syncShadow()"]
    C --> D{"Is address marked\nin Shadow Memory?"}
    D -- "No" --> E["Trigger onerror: OOB store"]
    D -- "Yes" --> F["Allow Access"]
    
    G["onalloc(ptr)"] --> H["markShadow(info)"]
    H --> I["Write ptr address to shadow region"]
```

### Key Rtrace Functions
* **`install(imports)`**: Injects `rtrace` hooks into the WebAssembly imports object, covering `onalloc`, `onfree`, `onmove`, etc. [[lib/rtrace/index.js:70-85]]().
* **`check()`**: Iterates through all tracked blocks to identify live allocations (potential leaks) [[lib/rtrace/index.js:193-200]]().
* **`onstore` / `onload`**: Instruments every memory access to check against the shadow memory for OOB conditions [[lib/rtrace/index.js:149-158]]().

Sources:
- [lib/rtrace/index.js:47-200]()
- [lib/rtrace/index.d.ts:43-111]()
- [lib/rtrace/README.md:1-42]()

## Shadow Stack Instrumentation

For precise Garbage Collection (GC), AssemblyScript uses a `ShadowStackPass` to instrument the code. This pass ensures that managed pointers on the stack are visible to the GC.

#### Shadow Stack Frame Layout
```mermaid
classDiagram
    class StackFrame {
        +usize[] managed_locals
        +usize[] extended_arguments
    }
    note for StackFrame "Offset 0: First managed local\nOffset 4: Extended argument 'a'\nOffset 8: Extended argument 'b'"
```

### Implementation Details
* **`__stack_pointer`**: Managed by the compiler to grow and shrink the stack frame [[src/passes/shadowstack.ts:52-56]]().
* **`memory.fill`**: Used to zero-initialize new stack frames to ensure the GC never sees "garbage" values as valid pointers [[src/passes/shadowstack.ts:72-78]]().
* **`store<usize>`**: Instruments local assignments to also store the value into the shadow stack [[src/passes/shadowstack.ts:53-53]]().

Sources:
- [src/passes/shadowstack.ts:1-81]()
- [src/passes/shadowstack.ts:188-212]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.c8rc.json](.c8rc.json)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [cli/index.d.ts](cli/index.d.ts)
- [dist/asc.d.ts](dist/asc.d.ts)
- [dist/assemblyscript.d.ts](dist/assemblyscript.d.ts)
- [dist/transform.cjs](dist/transform.cjs)
- [dist/transform.d.ts](dist/transform.d.ts)
- [dist/transform.js](dist/transform.js)
- [scripts/build-dts.js](scripts/build-dts.js)
- [src/tsconfig.json](src/tsconfig.json)
- [tests/README.md](tests/README.md)
- [tests/compiler.js](tests/compiler.js)
- [tests/parser.js](tests/parser.js)
- [tests/tokenizer.js](tests/tokenizer.js)

</details>



## Purpose and Scope

The AssemblyScript Testing Framework provides a comprehensive suite of tools and utilities for testing various aspects of the AssemblyScript compiler, parser, standard library, and runtime components. This document describes the testing infrastructure, how to run tests, and how to create or update test cases.

The framework spans several types of tests, from parser validation to full compiler tests with WebAssembly instantiation, and includes integration with the continuous integration (CI) pipeline via GitHub Actions.

## Overview of the Testing Infrastructure

The AssemblyScript testing infrastructure consists of several specialized test runners, test directories, and CI workflows that validate different aspects of the codebase.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TestRunners["Test Runners"]
        TestSuites["Test Suites"]
        CIIntegration["CI Integration"]
        Fixtures["Test Fixtures"]
    end

    subgraph "Test Runners"
        CompilerRunner["compiler.js"]
        ParserRunner["parser.js"]
        TokenizerRunner["tokenizer.js"]
    end

    subgraph "Test Suites"
        ParserTests["Parser Tests"]
        CompilerTests["Compiler Tests"]
        BootstrapTests["Bootstrap Tests"]
        FeatureTests["Feature Tests"]
        RuntimeTests["Runtime Tests"]
        LoaderTests["Loader Tests"]
    end

    subgraph "CI Integration"
        TestWorkflow["test.yml"]
        PublishWorkflow["publish.yml"]
    end

    TestRunners --> TestSuites
    TestSuites --> Fixtures
    TestSuites --> CIIntegration
```

Sources: [tests/compiler.js:1-15](), [tests/parser.js:1-10](), [tests/tokenizer.js:1-5](), [.github/workflows/test.yml:1-10](), [.github/workflows/publish.yml:1-10]()

## Test Directories and Organization

The tests are organized into specific directories based on their purpose:

| Directory | Purpose |
|-----------|---------|
| `tests/parser` | Parser tests that validate syntax parsing and AST generation |
| `tests/compiler` | Compiler tests that validate the entire compilation pipeline |
| `tests/compiler/std` | Standard library tests |
| `tests/allocators` | Memory allocator tests |

Each test consists of a source file (typically a `.ts` file) and one or more fixture files that contain the expected output from the compiler or parser.

Sources: [tests/README.md:1-62]()

## Compiler Tests

Compiler tests form the backbone of the testing framework. They validate the entire compilation pipeline from source code to WebAssembly, as well as runtime behavior.

### How Compiler Tests Work

```mermaid
flowchart TD
    SourceFile["Test Source (.ts)"] --> ParseAndCompile["asc.compileString()"]
    ParseAndCompile --> DebugMode["Debug Mode Compilation"]
    ParseAndCompile --> ReleaseMode["Release Mode Compilation"]
    
    DebugMode --> GenerateDebugOutputs["Generate Debug Outputs\n(.wat, .js, .d.ts)"]
    ReleaseMode --> GenerateReleaseOutputs["Generate Release Outputs\n(.wat, .js, .d.ts)"]
    
    GenerateDebugOutputs --> CompareDebugFixtures["Compare with Debug Fixtures"]
    GenerateReleaseOutputs --> CompareReleaseFixtures["Compare with Release Fixtures"]
    
    CompareDebugFixtures --> InstantiateDebug["Instantiate Debug WebAssembly"]
    CompareReleaseFixtures --> InstantiateRelease["Instantiate Release WebAssembly"]
    
    InstantiateDebug --> RunDebugTests["Run Debug Tests"]
    InstantiateRelease --> RunReleaseTests["Run Release Tests"]
    
    RunDebugTests --> ReportResults["Report Test Results"]
    RunReleaseTests --> ReportResults
```

Sources: [tests/compiler.js:130-156](), [tests/compiler.js:168-213]()

The compiler test runner `tests/compiler.js`:

1. Takes a `.ts` source file as input [tests/compiler.js:86-98]().
2. Compiles it using the `asc` API in both debug and release modes [tests/compiler.js:130-140]().
3. Generates WebAssembly text format (`.wat`), JavaScript bindings (`.js`), and TypeScript definitions (`.d.ts`) files [tests/compiler.js:168-183]().
4. Compares these outputs with expected fixtures using a diff utility [tests/compiler.js:187-210]().
5. Instantiates the WebAssembly modules to verify runtime behavior [tests/README.md:67-69]().
6. Reports success or failure [tests/compiler.js:115-122]().

Each test can include a configuration file (`.json`) that specifies custom compiler flags or expected error messages [tests/compiler.js:133-134](). Tests can also include a companion `.js` file with `preInstantiate` and `postInstantiate` hooks to set up the testing environment [tests/README.md:78-89]().

### Running Compiler Tests

To run all compiler tests:

```bash
npm run test:compiler
```

To run a specific test:

```bash
npm run test:compiler -- testNameWithoutTs
```

To create or update fixtures:

```bash
npm run test:compiler -- --create
```

Sources: [tests/README.md:90-112]()

## Parser Tests

Parser tests focus on validating the parser's ability to correctly parse AssemblyScript syntax and generate the appropriate AST.

```mermaid
flowchart TD
    SourceFile["Test Source (.ts)"] --> Parser["parser.parseFile()"]
    Parser --> GenerateAST["Program.sources"]
    GenerateAST --> SerializeAST["ASTBuilder.build()"]
    SerializeAST --> AppendDiagnostics["Append diagnostics"]
    AppendDiagnostics --> CompareFixture["Compare with .fixture.ts"]
```

Sources: [tests/parser.js:77-81]()

The parser test runner `tests/parser.js`:

1. Takes a `.ts` source file [tests/parser.js:45-54]().
2. Passes it through the `Parser` class [tests/parser.js:78-79]().
3. Re-serializes the AST back to source code using `ASTBuilder` [tests/parser.js:80]().
4. Appends any parser diagnostics (warnings, errors) as comments [tests/parser.js:81]().
5. Compares the result with the expected fixture (`.fixture.ts` file) [tests/parser.js:88-96]().

Sources: [tests/parser.js:63-101]()

### Running Parser Tests

To run all parser tests:

```bash
npm run test:parser
```

To create or update fixtures:

```bash
npm run test:parser -- --create
```

Sources: [tests/README.md:34-56]()

## CI/CD Integration

The testing framework is integrated with GitHub Actions to run tests automatically on pull requests and pushes to the main branch.

```mermaid
flowchart TD
    PR["Pull Request"] --> TestWorkflow["test.yml"]
    Push["Push to main"] --> TestWorkflow
    TestWorkflow --> Check["Check Step"]
    Check --> CompilerTests["Compiler (ubuntu, macos, windows)"]
    Check --> BootstrapTests["Bootstrap (debug, release)"]
    Check --> FeatureTests["Features (threads, gc, etc)"]
    Check --> RuntimeTests["Runtimes (allocators)"]
    Check --> LoaderTests["Loader"]
    Check --> CoverageTests["Coverage"]
    
    Push --> PublishWorkflow["publish.yml"]
    PublishWorkflow --> BuildPackages["Build & Test"]
    BuildPackages --> PublishNPM["aspublish"]
```

Sources: [.github/workflows/test.yml:10-145](), [.github/workflows/publish.yml:9-65]()

The CI pipeline includes several specialized jobs:

1. **Check**: Ensures distribution files in `dist/` aren't modified directly in PRs [.github/workflows/test.yml:11-25]().
2. **Compiler**: Runs compiler tests on multiple OS and Node.js versions [.github/workflows/test.yml:26-46]().
3. **Bootstrap**: Ensures the compiler can compile itself (self-hosting) using `build/assemblyscript.target-bootstrap.js` [.github/workflows/test.yml:47-70]().
4. **Features**: Tests experimental features like `threads`, `reference-types`, and `gc` [.github/workflows/test.yml:71-86]().
5. **Runtimes**: Tests different memory allocators (default vs stub) [.github/workflows/test.yml:87-111]().
6. **Loader**: Tests the WebAssembly loader library in `lib/loader` [.github/workflows/test.yml:112-129]().
7. **Coverage**: Collects code coverage information using `c8` [.github/workflows/test.yml:130-145]().

Sources: [.github/workflows/test.yml:1-147]()

## Advanced Testing Features

### Parallel Test Execution

The compiler test runner supports parallel execution to speed up testing on multi-core systems using the `cluster` module.

```bash
npm run test:compiler -- --parallel
```

Sources: [tests/compiler.js:51-55]()

### Memory Tracking and Rtrace

The test framework includes memory tracking capabilities via the `Rtrace` utility in `lib/rtrace`, which can detect memory leaks and track allocations during test execution.

Sources: [tests/compiler.js:13](), [tests/compiler.js:46-50]()

### Testing Experimental Features

Experimental features can be tested by setting the `ASC_FEATURES` environment variable to a comma-separated list of feature names.

```bash
ASC_FEATURES="threads,reference-types,gc,exception-handling" npm run test:compiler ...
```

Sources: [tests/compiler.js:80-81](), [.github/workflows/test.yml:83-84]()

For more details on specific feature testing, see [SIMD Support and Testing](#7.1).

## Code Coverage

Code coverage is measured using the `c8` tool. The coverage reports help identify untested code paths within the compiler.

To generate a coverage report:

```bash
npm run coverage
```

Sources: [tests/README.md:119-129](), [.github/workflows/test.yml:144-146]()

## Sub-topics

- [SIMD Support and Testing](#7.1) — Document the SIMD capabilities and how they're tested. Covers v128 operations, relaxed SIMD, and experimental WebAssembly feature flags.
- [String Encoding and Function Expression Tests](#7.2) — Explain the tests for string encoding, case mapping, and function expressions. Covers string encoding fixtures, case mapping tests, and the parser test suite.

---

# Page: SIMD Support and Testing

# SIMD Support and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [cli/options.json](cli/options.json)
- [src/builtins.ts](src/builtins.ts)
- [std/assembly/builtins.ts](std/assembly/builtins.ts)
- [std/assembly/index.d.ts](std/assembly/index.d.ts)
- [tests/compiler/builtins.ts](tests/compiler/builtins.ts)
- [tests/compiler/features/gc.debug.wat](tests/compiler/features/gc.debug.wat)
- [tests/compiler/features/gc.release.wat](tests/compiler/features/gc.release.wat)
- [tests/compiler/features/gc.ts](tests/compiler/features/gc.ts)
- [tests/compiler/features/reference-types.debug.wat](tests/compiler/features/reference-types.debug.wat)
- [tests/compiler/features/reference-types.js](tests/compiler/features/reference-types.js)
- [tests/compiler/features/reference-types.json](tests/compiler/features/reference-types.json)
- [tests/compiler/features/reference-types.release.wat](tests/compiler/features/reference-types.release.wat)
- [tests/compiler/features/reference-types.ts](tests/compiler/features/reference-types.ts)
- [tests/compiler/features/relaxed-simd.debug.wat](tests/compiler/features/relaxed-simd.debug.wat)
- [tests/compiler/features/relaxed-simd.json](tests/compiler/features/relaxed-simd.json)
- [tests/compiler/features/relaxed-simd.release.wat](tests/compiler/features/relaxed-simd.release.wat)
- [tests/compiler/features/relaxed-simd.ts](tests/compiler/features/relaxed-simd.ts)
- [tests/compiler/simd.debug.wat](tests/compiler/simd.debug.wat)
- [tests/compiler/simd.release.wat](tests/compiler/simd.release.wat)
- [tests/compiler/simd.ts](tests/compiler/simd.ts)
- [tests/features.json](tests/features.json)

</details>



This page documents the SIMD (Single Instruction, Multiple Data) capabilities in AssemblyScript and how they are tested. SIMD instructions allow for parallel processing of multiple data elements simultaneously, significantly improving performance for computationally intensive operations like graphics processing, physics simulations, and machine learning.

## SIMD Overview and Enabling

SIMD in AssemblyScript provides 128-bit vector types that can be used to perform operations on multiple values at once. To use SIMD in your AssemblyScript code, you need to explicitly enable it with the `--enable simd` compiler flag. The `v128` type is defined as a core built-in type.

```mermaid
flowchart LR
    subgraph "Compilation Process"
        direction LR
        ASCode["AssemblyScript Code\nwith SIMD operations"] --> ASC["asc compiler\n--enable simd"] --> WasmSIMD["WebAssembly\nwith SIMD instructions"]
    end
```

Sources: [std/assembly/index.d.ts:36-37](), [cli/options.json:216-226](), [tests/features.json:32-38]()

## SIMD Types

AssemblyScript provides several SIMD vector types, all based on the fundamental `v128` type (a 128-bit vector). These specialized vector types represent different ways to interpret the 128 bits of data. The compiler tracks these via `ASC_FEATURE_SIMD`.

```mermaid
classDiagram
    class v128 {
        "Basic 128-bit vector type"
    }
    
    class i8x16 {
        "16 × 8-bit integers"
        splat(value: i8): i8x16
        extract_lane_s(vec: i8x16, idx: u8): i8
        extract_lane_u(vec: i8x16, idx: u8): u8
        replace_lane(vec: i8x16, idx: u8, value: i8): i8x16
    }
    
    class i16x8 {
        "8 × 16-bit integers"
        splat(value: i16): i16x8
        extract_lane_s(vec: i16x8, idx: u8): i16
        extract_lane_u(vec: i16x8, idx: u8): u16
        replace_lane(vec: i16x8, idx: u8, value: i16): i16x8
    }
    
    class i32x4 {
        "4 × 32-bit integers"
        splat(value: i32): i32x4
        extract_lane(vec: i32x4, idx: u8): i32
        replace_lane(vec: i32x4, idx: u8, value: i32): i32x4
    }
    
    class i64x2 {
        "2 × 64-bit integers"
        splat(value: i64): i64x2
        extract_lane(vec: i64x2, idx: u8): i64
        replace_lane(vec: i64x2, idx: u8, value: i64): i64x2
    }
    
    class f32x4 {
        "4 × 32-bit floats"
        splat(value: f32): f32x4
        extract_lane(vec: f32x4, idx: u8): f32
        replace_lane(vec: f32x4, idx: u8, value: f32): f32x4
    }
    
    class f64x2 {
        "2 × 64-bit floats"
        splat(value: f64): f64x2
        extract_lane(vec: f64x2, idx: u8): f64
        replace_lane(vec: f64x2, idx: u8, value: f64): f64x2
    }
    
    v128 <|-- i8x16
    v128 <|-- i16x8
    v128 <|-- i32x4
    v128 <|-- i64x2
    v128 <|-- f32x4
    v128 <|-- f64x2
```

Sources: [std/assembly/index.d.ts:111-112](), [tests/compiler/simd.ts:300-476](), [tests/compiler/simd.ts:478-677](), [tests/compiler/simd.ts:680-825](), [tests/compiler/simd.ts:827-889](), [tests/compiler/simd.ts:891-955](), [tests/compiler/simd.ts:957-1020]()

## SIMD Operations

AssemblyScript provides a comprehensive set of operations for each SIMD vector type. These operations are handled in the compiler via specialized opcodes like `SIMDExtractOp`, `SIMDReplaceOp`, and `SIMDShiftOp`.

```mermaid
flowchart TD
    SIMD["SIMD Operations"] --> Arithmetic["Arithmetic Operations"]
    SIMD --> Bitwise["Bitwise Operations"]
    SIMD --> Comparison["Comparison Operations"]
    SIMD --> Memory["Memory Operations"]
    SIMD --> Conversion["Type Conversion"]
    SIMD --> Shuffling["Shuffling & Swizzling"]
    
    Arithmetic --> Add["add, sub, mul, div"]
    Arithmetic --> MinMax["min, max, pmin, pmax"]
    Arithmetic --> Neg["neg, abs"]
    
    Bitwise --> Logic["and, or, xor, not"]
    Bitwise --> Shift["shl, shr_s, shr_u"]
    Bitwise --> Select["bitselect"]
    
    Comparison --> Eq["eq, ne"]
    Comparison --> Lt["lt_s, lt_u, le_s, le_u"]
    Comparison --> Gt["gt_s, gt_u, ge_s, ge_u"]
    Comparison --> AllAny["all_true, any_true"]
    
    Memory --> Load["load, load_splat"]
    Memory --> Store["store, store_lane"]
    Memory --> Lane["load_lane, store_lane"]
    
    Conversion --> Narrow["narrow"]
    Conversion --> Extend["extend_low, extend_high"]
    Conversion --> Trunc["trunc_sat"]
    
    Shuffling --> Shuffle["shuffle"]
    Shuffling --> Swizzle["swizzle"]
```

### Example Operations

The compiler uses internal identifiers to map these high-level functions to Binaryen instructions.

| Vector Type | Available Operations |
|-------------|---------------------|
| `i8x16` | add, sub, min_s, min_u, max_s, max_u, avgr_u, neg, abs, all_true, any_true, shl, shr_s, shr_u, add_sat_s, add_sat_u, sub_sat_s, sub_sat_u, narrow_i16x8_s, narrow_i16x8_u, shuffle, swizzle, popcnt |
| `i16x8` | add, sub, mul, min_s, min_u, max_s, max_u, avgr_u, neg, abs, all_true, any_true, shl, shr_s, shr_u, add_sat_s, add_sat_u, sub_sat_s, sub_sat_u, narrow_i32x4_s, narrow_i32x4_u, extend_low_i8x16_s, extend_low_i8x16_u, extend_high_i8x16_s, extend_high_i8x16_u, q15mulr_sat_s |
| `i32x4` | add, sub, mul, min_s, min_u, max_s, max_u, dot_i16x8_s, neg, abs, all_true, any_true, shl, shr_s, shr_u, trunc_sat_f32x4_s, trunc_sat_f32x4_u, extend_low_i16x8_s, extend_low_i16x8_u, extend_high_i16x8_s, extend_high_i16x8_u |
| `i64x2` | add, sub, mul, neg, abs, all_true, any_true, shl, shr_s, shr_u |
| `f32x4` | add, sub, mul, div, min, max, pmin, pmax, neg, abs, sqrt, ceil, floor, trunc, nearest, convert_i32x4_s, convert_i32x4_u |
| `f64x2` | add, sub, mul, div, min, max, pmin, pmax, neg, abs, sqrt, ceil, floor, trunc, nearest, convert_low_i32x4_s, convert_low_i32x4_u |

Sources: [src/builtins.ts:60-65](), [tests/compiler/simd.ts:15-296]()

## Memory Operations

SIMD types support various memory operations for loading and storing data, utilizing `SIMDLoadOp` and `SIMDLoadStoreLaneOp`.

```mermaid
flowchart TD
    Memory["SIMD Memory Operations"] --> Load["Load Operations"]
    Memory --> Store["Store Operations"]
    
    Load --> Load_Basic["v128.load(ptr)"]
    Load --> Load_Splat["v128.load8/16/32/64_splat(ptr)"]
    Load --> Load_Lane["v128.load8/16/32/64_lane(ptr, vec, idx)"]
    Load --> Load_Zero["v128.load32/64_zero(ptr)"]
    Load --> Load_Extend["v128.load8x8/16x4/32x2_s/u(ptr)"]
    
    Store --> Store_Basic["v128.store(ptr, vec)"]
    Store --> Store_Lane["v128.store8/16/32/64_lane(ptr, vec, idx)"]
```

Examples from the test suite:

```typescript
// Loading vector data
let vec: v128 = v128.load(ptr);  // Load 128 bits from memory
vec = v128.load8_splat(ptr);     // Load 8 bits and replicate to fill 128 bits

// Storing vector data
v128.store(ptr, vec);            // Store 128 bits to memory
v128.store8_lane(ptr, vec, 0);   // Store 8 bits from lane 0
```

Sources: [src/builtins.ts:64-65](), [tests/compiler/simd.ts:63-127](), [tests/compiler/simd.ts:188-225]()

## SIMD Testing Framework

The AssemblyScript compiler includes a comprehensive test suite for SIMD functionality. The tests verify the correctness of all SIMD operations across different vector types using `.ts` fixtures and verifying the emitted `.wat` files.

```mermaid
flowchart TD
    subgraph "SIMD Testing Process"
        Start["Start Test"] --> CompileWithSIMD["Compile with --enable simd"]
        CompileWithSIMD --> TestVectorCreation["Test Vector Creation"]
        TestVectorCreation --> TestOperations["Test SIMD Operations"]
        TestOperations --> TestMemOps["Test Memory Operations"]
        TestMemOps --> TestConversion["Test Type Conversion"]
        TestConversion --> TestRelaxedSIMD["Test Relaxed SIMD\n(if enabled)"]
        TestRelaxedSIMD --> VerifyOutput["Verify WebAssembly Output"]
    end
    
    subgraph "Test Vector Types"
        VecTypes["Vector Type Tests"] --> TestI8x16["test_i8x16()"]
        VecTypes --> TestI16x8["test_i16x8()"]
        VecTypes --> TestI32x4["test_i32x4()"]
        VecTypes --> TestI64x2["test_i64x2()"]
        VecTypes --> TestF32x4["test_f32x4()"]
        VecTypes --> TestF64x2["test_f64x2()"]
    end
    
    TestOperations --> VecTypes
```

Sources: [tests/compiler/simd.ts:1-7](), [tests/compiler/simd.debug.wat:1-83](), [tests/compiler/simd.release.wat:1-67]()

## Exported Test Functions and Globals

The SIMD test suite exports several functions that test specific aspects of SIMD functionality, ensuring proper Binaryen integration.

```typescript
// Global vector variable
export const vec: v128 = /* ... */;

// Test functions for i8x16 vectors
export function test_vars_i8x16_partial(): void { /* ... */ }
export function test_vars_i8x16_full(): void { /* ... */ }

// ... other types ...
```

Sources: [tests/compiler/simd.debug.wat:68-81](), [tests/compiler/simd.release.wat:52-65]()

## Relaxed SIMD Support

AssemblyScript also supports "relaxed SIMD" operations, providing better performance on some platforms. These are tracked via `ASC_FEATURE_RELAXED_SIMD`.

```mermaid
flowchart TD
    RSIMD["Relaxed SIMD Operations"] --> Swizzle["v128.relaxed_swizzle"]
    RSIMD --> Truncation["v128.relaxed_trunc<T>"]
    RSIMD --> MAddNMadd["v128.relaxed_madd<T>\nv128.relaxed_nmadd<T>"]
    RSIMD --> LaneSelect["v128.relaxed_laneselect<T>"]
    RSIMD --> MinMax["v128.relaxed_min<T>\nv128.relaxed_max<T>"]
    RSIMD --> Special["v128.relaxed_q15mulr<T>\nv128.relaxed_dot<T>"]
```

Sources: [std/assembly/index.d.ts:127-128](), [tests/compiler/features/relaxed-simd.ts:1-20](), [tests/features.json:39-46]()

## Feature-Specific Tests (GC & Reference Types)

Beyond SIMD, the testing framework covers other experimental features like `externref` and Garbage Collection, which are configured in `features.json`.

```mermaid
flowchart LR
    FeaturesJSON["tests/features.json"] --> Threads["--enable threads"]
    FeaturesJSON --> RefTypes["--enable reference-types"]
    FeaturesJSON --> GC["--enable gc"]
    FeaturesJSON --> RelaxedSIMD["--enable relaxed-simd"]
```

### Reference Types Example
The compiler handles `externref` and `funcref` as nullable reference types.

```typescript
export declare function external(a: externref): externref;
export function internal(a: externref): externref {
  const b = external(a);
  return b;
}
```

Sources: [tests/features.json:1-47](), [tests/compiler/features/reference-types.ts:1-12](), [std/assembly/index.d.ts:38-49]()

## Best Practices for SIMD in AssemblyScript

1. **Enable SIMD explicitly** - Remember to enable SIMD with the `--enable simd` compiler flag.
2. **Check Feature Flags** - Use `ASC_FEATURE_SIMD` or `ASC_FEATURE_RELAXED_SIMD` to conditionally compile code.
3. **Use Built-in Type Checks** - Use `isVector<T>()` to verify types at compile-time.
4. **Align memory accesses** - For optimal performance, ensure that memory accesses are properly aligned.

Sources: [std/assembly/index.d.ts:111-112](), [std/assembly/builtins.ts:21-23](), [tests/compiler/builtins.ts:6-21]()

---

# Page: String Encoding and Function Expression Tests

# String Encoding and Function Expression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/compiler/closure.json](tests/compiler/closure.json)
- [tests/compiler/closure.ts](tests/compiler/closure.ts)
- [tests/compiler/function-expression.json](tests/compiler/function-expression.json)
- [tests/compiler/function-expression.ts](tests/compiler/function-expression.ts)
- [tests/compiler/function.json](tests/compiler/function.json)
- [tests/compiler/function.ts](tests/compiler/function.ts)
- [tests/compiler/std/string-casemapping.js](tests/compiler/std/string-casemapping.js)
- [tests/compiler/std/string-casemapping.json](tests/compiler/std/string-casemapping.json)
- [tests/compiler/std/string-casemapping.ts](tests/compiler/std/string-casemapping.ts)
- [tests/compiler/templateliteral.ts](tests/compiler/templateliteral.ts)
- [tests/parser/class.ts](tests/parser/class.ts)
- [tests/parser/class.ts.fixture.ts](tests/parser/class.ts.fixture.ts)
- [tests/parser/constructor.ts.fixture.ts](tests/parser/constructor.ts.fixture.ts)
- [tests/parser/function-type.ts](tests/parser/function-type.ts)
- [tests/parser/function-type.ts.fixture.ts](tests/parser/function-type.ts.fixture.ts)
- [tests/parser/function.ts.fixture.ts](tests/parser/function.ts.fixture.ts)
- [tests/parser/parameter-optional.ts](tests/parser/parameter-optional.ts)
- [tests/parser/parameter-optional.ts.fixture.ts](tests/parser/parameter-optional.ts.fixture.ts)
- [tests/parser/parameter-order.ts.fixture.ts](tests/parser/parameter-order.ts.fixture.ts)
- [tests/parser/string-binding.ts](tests/parser/string-binding.ts)
- [tests/parser/string-binding.ts.fixture.ts](tests/parser/string-binding.ts.fixture.ts)

</details>



This document explains the testing framework components in AssemblyScript that verify string encoding behavior (particularly case mapping), template literals, and function expression functionality. These tests ensure that AssemblyScript's implementation of strings and functions behaves correctly and consistently with expected standards.

## 1. Overview

The AssemblyScript testing framework includes comprehensive tests for critical language features:

1. **Function expressions and types** - Verifying various forms of function definitions, expressions, and type declarations.
2. **Closures (Negative Tests)** - Documenting the current "Not implemented" status of closures through error-tracking tests.
3. **String encoding and case mapping** - Ensuring proper handling of string operations, especially Unicode case conversion and template literal interpolation.
4. **Parser Verification** - Ensuring the parser correctly identifies valid and invalid function and class signatures.

```mermaid
flowchart TD
    subgraph "AssemblyScript Testing Framework"
        FunctionTests["Function Tests"]
        StringTests["String Tests"]
        ParserTests["Parser Tests"]
        
        subgraph "Function & Closure Tests"
            FE["Function Expressions"]
            AF["Arrow Functions"]
            NFE["Named Function Expressions"]
            CL["Closure Error Tests"]
        end
        
        subgraph "String & Literal Tests"
            CaseMap["Unicode Case Mapping"]
            TempLit["Template Literals"]
            Raw["Raw String Fixtures"]
        end

        subgraph "Parser Suite"
            FuncType["Function Type Signatures"]
            ClassDecl["Class Member Parsing"]
        end
    end
    
    FunctionTests --> FE
    FunctionTests --> CL
    StringTests --> CaseMap
    StringTests --> TempLit
    ParserTests --> FuncType
    ParserTests --> ClassDecl
```

Sources: [tests/compiler/function-expression.ts](), [tests/compiler/closure.ts](), [tests/compiler/std/string-casemapping.ts](), [tests/compiler/templateliteral.ts]()

## 2. Function Expression Tests

AssemblyScript supports various forms of function expressions. Tests ensure compatibility with TypeScript syntax and expected runtime behavior.

### 2.1 Basic Function Expressions and Arrow Functions

The tests verify traditional function expressions and arrow functions with various parameter and return type patterns [tests/compiler/function-expression.ts:1-16]().

Key patterns tested:
- **Traditional expressions**: `var f1 = function(a: i32): i32 { return a; };` [tests/compiler/function-expression.ts:1-3]().
- **Arrow functions**: `var f2 = (a: i32): i32 => { return a; };` [tests/compiler/function-expression.ts:6-8]().
- **Expression-bodied arrows**: `var f4 = (): i32 => 1;` [tests/compiler/function-expression.ts:15]().

### 2.2 Parameter Type Inference

Tests verify that the compiler can handle omitted parameter types when the context (such as a callback parameter) provides the necessary type information [tests/compiler/function-expression.ts:18-36]().

```typescript
function testOmitted(fn: (a: i32, b: i32) => i32): i32 {
  return fn(1, 2);
}
assert(testOmitted((a, b) => a + b) == 3); // Types inferred from testOmitted signature
```

Sources: [tests/compiler/function-expression.ts:18-21]()

### 2.3 Nested and Scoped Functions

Tests validate that nested function expressions work properly across different scopes, including global variables, local variables, and class fields [tests/compiler/function-expression.ts:49-83]().

One specific test ensures that a named function expression does not shadow a function declaration of the same name within the same scope [tests/compiler/function-expression.ts:85-93]().

### 2.4 Closure Support Status

AssemblyScript currently tracks the implementation status of closures via `tests/compiler/closure.ts`. At present, attempting to use variables from an outer scope within a function expression triggers an `AS100: Not implemented: Closures` error [tests/compiler/closure.json:5-14]().

```typescript
function testVar(): (value: i32) => i32 {
  var $local0 = 0;
  return function inner(value: i32) {
    return $local0; // Triggers AS100
  };
}
```

Sources: [tests/compiler/closure.ts:8-13](), [tests/compiler/closure.json:7-8]()

## 3. String Encoding and Template Literals

### 3.1 Template Literals

Tests for template literals (`${expression}`) cover string, integer, and float interpolation, as well as complex object `toString()` recursion [tests/compiler/templateliteral.ts:1-26]().

- **Fast Paths**: Optimized paths for simple prefixes/suffixes (e.g., `pref${a}`) are explicitly tested [tests/compiler/templateliteral.ts:28-38]().
- **Object Interpolation**: Verifies that objects with a `toString()` method are correctly serialized within literals [tests/compiler/templateliteral.ts:41-55]().
- **Recursion**: Tests ensure that recursive `toString()` calls involving template literals do not cause stack overflows or incorrect buffer handling [tests/compiler/templateliteral.ts:107-127]().

### 3.2 String Case Mapping

String case mapping tests verify `toUpperCase()` and `toLowerCase()` behavior, focusing on Unicode compliance [tests/compiler/std/string-casemapping.ts:7-48]().

#### Testing Architecture

The test suite compares AssemblyScript's runtime results against JavaScript's built-in `String.prototype` methods via external shims [tests/compiler/std/string-casemapping.ts:1-5]().

```mermaid
sequenceDiagram
    participant AS as AssemblyScript Runtime
    participant Host as JS Test Runner (string-casemapping.js)
    
    AS->>AS: source.toLowerCase()
    AS->>Host: toLowerCaseFromIndex(codePoint, index)
    Host-->>AS: Returns JS reference code point
    AS->>AS: assert(AS_Result == JS_Result)
```

Sources: [tests/compiler/std/string-casemapping.ts:114-144](), [tests/compiler/std/string-casemapping.js:3-10]()

#### Special Casing Rules

The suite includes specific assertions for:
- **German Eszett (ß)**: Uppercases to "SS" [tests/compiler/std/string-casemapping.ts:36]().
- **Greek Sigma (Σ)**: Handles the Final Sigma rule where 'Σ' becomes 'ς' at the end of a word and 'σ' otherwise [tests/compiler/std/string-casemapping.ts:58-96]().
- **Ligatures**: Verifies ligatures like 'ﬁ' (\uFB00) expand to multiple characters like "FI" [tests/compiler/std/string-casemapping.ts:99-105]().

## 4. Parser Test Suite

The parser tests use `.fixture.ts` files to verify that the AssemblyScript parser correctly generates ASTs or throws expected errors for specific syntax constructs.

### 4.1 Function Type Parsing

Tests in `tests/parser/function-type.ts` verify the syntax for function type signatures, including nested function types and invalid parameter declarations [tests/parser/function-type.ts:1-6]().

```typescript
var c: (a: i32, b: i32) => (a: i32, b: i32) => void; // Nested function types
var e: (a) => void; // Triggers TS1110: Type expected
```

Sources: [tests/parser/function-type.ts:3-5](), [tests/parser/function-type.ts.fixture.ts:7]()

### 4.2 Class Member Parsing

The class parser tests verify the validity of constructors, getters/setters, and modifiers like `static` or `declare` [tests/parser/class.ts:1-11]().

Invalid cases tested:
- **Type parameters on constructors**: `constructor<T>()` is forbidden [tests/parser/class.ts:15]().
- **Accessors with type parameters**: Getters and setters cannot be generic [tests/parser/class.ts:23-28]().
- **Ambient fields**: The `declare` modifier on fields or methods triggers "Not implemented" errors [tests/parser/class.ts:31-39]().

Sources: [tests/parser/class.ts:14-43](), [tests/parser/class.ts.fixture.ts:22-35]()

## 5. Summary Table of Test Files

| Category | Primary Test File | Purpose |
| :--- | :--- | :--- |
| **Function Expressions** | `function-expression.ts` | Validates arrow functions, naming, and type inference. |
| **Closures** | `closure.ts` | Tracks implementation status of variable capture. |
| **Case Mapping** | `string-casemapping.ts` | Validates Unicode-compliant upper/lower case conversion. |
| **Template Literals** | `templateliteral.ts` | Validates string interpolation and `toString()` integration. |
| **Parser: Classes** | `class.ts` | Ensures class member syntax is correctly validated. |
| **Parser: Functions** | `function-type.ts` | Ensures function signature syntax is correctly validated. |

Sources: [tests/compiler/function-expression.ts](), [tests/compiler/closure.ts](), [tests/compiler/std/string-casemapping.ts](), [tests/compiler/templateliteral.ts](), [tests/parser/class.ts](), [tests/parser/function-type.ts]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [lib/loader/README.md](lib/loader/README.md)
- [lib/loader/index.d.ts](lib/loader/index.d.ts)
- [lib/loader/index.js](lib/loader/index.js)
- [lib/loader/package.json](lib/loader/package.json)
- [lib/loader/tests/assembly/index.ts](lib/loader/tests/assembly/index.ts)
- [lib/loader/tests/build/default.wasm](lib/loader/tests/build/default.wasm)
- [lib/loader/tests/build/legacy.wasm](lib/loader/tests/build/legacy.wasm)
- [lib/loader/tests/index.html](lib/loader/tests/index.html)
- [lib/loader/tests/index.js](lib/loader/tests/index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/ast.ts](src/ast.ts)
- [src/bindings/js.ts](src/bindings/js.ts)
- [src/builtins.ts](src/builtins.ts)
- [src/common.ts](src/common.ts)
- [src/compiler.ts](src/compiler.ts)
- [src/diagnosticMessages.json](src/diagnosticMessages.json)
- [src/diagnostics.ts](src/diagnostics.ts)
- [src/extra/ast.ts](src/extra/ast.ts)
- [src/flow.ts](src/flow.ts)
- [src/glue/binaryen.d.ts](src/glue/binaryen.d.ts)
- [src/glue/binaryen.js](src/glue/binaryen.js)
- [src/module.ts](src/module.ts)
- [src/parser.ts](src/parser.ts)
- [src/program.ts](src/program.ts)
- [src/resolver.ts](src/resolver.ts)
- [src/tokenizer.ts](src/tokenizer.ts)
- [src/types.ts](src/types.ts)
- [src/util/collections.ts](src/util/collections.ts)
- [std/assembly/builtins.ts](std/assembly/builtins.ts)
- [std/assembly/index.d.ts](std/assembly/index.d.ts)
- [std/assembly/rt/tlsf.ts](std/assembly/rt/tlsf.ts)
- [tests/compiler/bindings/esm.debug.js](tests/compiler/bindings/esm.debug.js)
- [tests/compiler/bindings/esm.release.js](tests/compiler/bindings/esm.release.js)
- [tests/compiler/bindings/noExportRuntime.debug.js](tests/compiler/bindings/noExportRuntime.debug.js)
- [tests/compiler/bindings/noExportRuntime.release.js](tests/compiler/bindings/noExportRuntime.release.js)
- [tests/compiler/bindings/raw.debug.js](tests/compiler/bindings/raw.debug.js)
- [tests/compiler/bindings/raw.release.js](tests/compiler/bindings/raw.release.js)
- [tests/compiler/builtins.ts](tests/compiler/builtins.ts)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the AssemblyScript compiler and its ecosystem.

## Compiler and IR Concepts

### Element
The base unit of AssemblyScript's high-level Intermediate Representation (IR). While the AST consists of `Node`s representing syntax, the IR consists of `Element`s representing semantic entities like functions, classes, and variables within a `Program`.
*   **Implementation:** Defined as `Element` in [src/program.ts:19-19]().
*   **Subtypes:** Includes `Function`, `Class`, `Global`, `Local`, and `Enum`. See the hierarchy in [src/program.ts:19-35]().

### Prototype
A template for a semantic element that may be generic. For example, a `ClassPrototype` contains the definition of a class, while a `Class` represents a concrete instance of that prototype with specific type arguments.
*   **Implementation:** `ClassPrototype` [src/program.ts:34-34](), `FunctionPrototype` [src/program.ts:32-32](), `PropertyPrototype` [src/program.ts:33-33]().

### Flow
Represents the control flow state at a specific point in the compilation of a function. It tracks local variable types, availability, and flags (like whether a path returns).
*   **Implementation:** `Flow` class in [src/flow.ts]().
*   **Usage:** Used by the `Resolver` to determine the type of expressions based on current state [src/resolver.ts:145-156]().

### Resolver
The component responsible for mapping AST nodes to IR elements or concrete types. It handles type inference, generic instantiation, and member lookups.
*   **Implementation:** `Resolver` class in [src/resolver.ts:121-121]().
*   **Key Function:** `resolveType` [src/resolver.ts:145-145]() converts a `TypeNode` to a `Type`.

### Mangle
The process of generating unique, internal strings for names to avoid collisions in the WebAssembly module or to represent complex relationships (like generic instances).
*   **Internal Names:** `mangleInternalName` [src/compiler.ts:95-95]().
*   **Import Names:** `mangleImportName` [src/compiler.ts:6-8]().

---

## WebAssembly and Binaryen Integration

### Binaryen
The underlying C++ library used for WebAssembly code generation and optimization. AssemblyScript interfaces with it via a C-API wrapper.
*   **Source:** Referenced in `package.json` [package.json:28-28]().
*   **Glue Layer:** [src/glue/binaryen.js]() and [src/glue/binaryen.d.ts]().

### ExpressionRef / TypeRef
Opaque pointers (usually `uintptr` or `number` in JS) that represent Binaryen IR nodes or WebAssembly types.
*   **Implementation:** Defined in [src/module.ts:40-40]() (`ExpressionRef`) and [src/module.ts:61-61]() (`TypeRef`).

### HeapType
A WebAssembly GC feature representing types that reside on the heap, such as `struct`, `array`, or `func`.
*   **Implementation:** `HeapTypeRef` in [src/module.ts:87-87]().
*   **Constants:** `Extern`, `Func`, `Any`, `Eq`, `Struct`, `Array` [src/module.ts:102-114]().

### Data Flow: From Source to Wasm
The following diagram illustrates how a code construct moves through the system.

**Natural Language to Code Entity Space: Compilation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'function add(a: i32, b: i32): i32'"]
    end

    subgraph "Frontend (AST)"
        Parser["Parser.parseFile()"]
        Source["Source (ast.ts)"]
        FuncDecl["FunctionDeclaration (ast.ts)"]
    end

    subgraph "Middle-end (IR)"
        Resolver["Resolver.resolveType()"]
        FuncProto["FunctionPrototype (program.ts)"]
        FuncInstance["Function (program.ts)"]
    end

    subgraph "Backend (Binaryen)"
        Compiler["Compiler.compileFunction()"]
        Module["Module (module.ts)"]
        BinaryenFunc["_BinaryenAddFunction()"]
    end

    Input --> Parser
    Parser --> Source
    Source --> FuncDecl
    FuncDecl --> FuncProto
    FuncProto --> Resolver
    Resolver --> FuncInstance
    FuncInstance --> Compiler
    Compiler --> Module
    Module --> BinaryenFunc
```
*Sources: [src/parser.ts:137-144](), [src/program.ts:1-17](), [src/resolver.ts:1-12](), [src/compiler.ts:1-4]()*

---

## Runtime and Memory

### Managed Type
A type whose lifecycle is managed by the AssemblyScript Garbage Collector (GC). This typically includes classes (unless `@unmanaged`), Strings, and Arrays.
*   **Builtin Check:** `isManaged<T>` [src/builtins.ts:148-148]().

### RTTI (Runtime Type Information)
Data generated by the compiler and stored in the WebAssembly module memory to describe types at runtime, enabling features like `instanceof` and GC walking.
*   **Implementation:** `compileRTTI` in [src/builtins.ts:19-19]().

### TLSF (Two-Level Segregated Fit)
The default memory allocator used by the AssemblyScript runtime for dynamic memory allocation.
*   **Source:** [std/assembly/rt/tlsf.ts]().

### ITCMS / TCMS
The Garbage Collection algorithms implemented in the standard library.
*   **Incremental Triple Color Marking (ITCMS):** The default modern GC.
*   **Triple Color Marking (TCMS):** A non-incremental variant.
*   **Source:** Referred to in `Options.runtime` [src/compiler.ts:239-239]().

---

## Builtins and Intrinsics

### Builtin
A function or variable that is recognized by the compiler and replaced with specific WebAssembly instructions or compiler-generated logic rather than a standard function call.
*   **Implementation:** Defined in `src/builtins.ts`.
*   **Mapping:** `BuiltinNames` [src/builtins.ts:122-217]().

### Intrinsic
Low-level WebAssembly operations exposed as functions, such as `clz`, `ctz`, or SIMD operations.
*   **Definitions:** [std/assembly/index.d.ts:143-162]().

**Entity Mapping: Builtin Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        UserCode["call sizeof<T>()"]
        BuiltinMap["builtinFunctions Map (builtins.ts)"]
        SizeOfHandler["compileSizeOf (builtins.ts)"]
        ModuleRef["Module.i32_const()"]
    end

    UserCode -->|Look up| BuiltinMap
    BuiltinMap -->|Triggers| SizeOfHandler
    SizeOfHandler -->|Calculates| ModuleRef
```
*Sources: [src/builtins.ts:188-188](), [src/compiler.ts:10-20]()*

---

## Common Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **RTTI** | Runtime Type Information | Memory layout/GC [src/builtins.ts:19]() |
| **IR** | Intermediate Representation | `Program` and `Element` structures [src/program.ts:2]() |
| **AST** | Abstract Syntax Tree | `Node` structures [src/ast.ts:2]() |
| **FFI** | Foreign Function Interface | Interactions between Wasm and JS |
| **SIMD** | Single Instruction, Multiple Data | Vector operations (`v128`) [std/assembly/index.d.ts:37]() |
| **TLSF** | Two-Level Segregated Fit | Memory Allocation [std/assembly/rt/tlsf.ts]() |

---
*Sources: [src/program.ts](), [src/compiler.ts](), [src/resolver.ts](), [src/module.ts](), [src/builtins.ts](), [std/assembly/index.d.ts]()*