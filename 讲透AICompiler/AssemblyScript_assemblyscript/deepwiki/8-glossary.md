<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 8 Glossary · fetched 2026-11-17 -->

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