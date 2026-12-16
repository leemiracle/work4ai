<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 2 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/child-typer.h](src/ir/child-typer.h)
- [src/ir/cost.h](src/ir/cost.h)
- [src/ir/subtypes.h](src/ir/subtypes.h)
- [src/literal.h](src/literal.h)
- [src/parser/contexts.h](src/parser/contexts.h)
- [src/parser/parsers.h](src/parser/parsers.h)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/tools/fuzzing/heap-types.cpp](src/tools/fuzzing/heap-types.cpp)
- [src/tools/fuzzing/heap-types.h](src/tools/fuzzing/heap-types.h)
- [src/tools/wasm-fuzz-types.cpp](src/tools/wasm-fuzz-types.cpp)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm-ir-builder.h](src/wasm-ir-builder.h)
- [src/wasm-type.h](src/wasm-type.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-ir-builder.cpp](src/wasm/wasm-ir-builder.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-type.cpp](src/wasm/wasm-type.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)
- [test/gtest/type-builder.cpp](test/gtest/type-builder.cpp)
- [test/gtest/type-test.h](test/gtest/type-test.h)
- [test/lit/fuzz-types.test](test/lit/fuzz-types.test)
- [test/lit/wat-kitchen-sink.wast](test/lit/wat-kitchen-sink.wast)

</details>



This page provides an overview of the central components that form the foundation of Binaryen's architecture. These core components handle the representation, manipulation, validation, and binary encoding of WebAssembly modules. The components described here are the building blocks upon which the rest of Binaryen's functionality is constructed.

For detailed information about specific core components, see the child pages:
- [WebAssembly Binary Format Handling](#2.1) — Detailed explanation of parsing, validation, and emission.
- [IR and Module Structure](#2.2) — Explanation of Binaryen's Intermediate Representation (IR) and `Module` structure.
- [WebAssembly Type System](#2.3) — Comprehensive overview of basic, heap, and GC types.
- [Validation](#2.4) — How Binaryen ensures modules conform to the specification.

## Core Component Overview

Binaryen's core components work together to provide a complete infrastructure for manipulating WebAssembly modules:

```mermaid
graph TD
    subgraph "Core Components"
        IR["WebAssembly IR (wasm.h)"]
        BinaryFormat["Binary Format Handler (wasm-binary.h/cpp)"]
        TypeSystem["Type System (wasm-type.cpp)"]
        Validator["Validator (wasm-validator.cpp)"]
        Builder["Builder (wasm-builder.h)"]
        Interpreter["Interpreter (wasm-interpreter.h)"]
    end

    IR <--> BinaryFormat
    IR <--> TypeSystem
    IR <--> Validator
    TypeSystem <--> Validator
    Builder --> IR
    IR --> Interpreter
    TypeSystem --> BinaryFormat
```

Sources: [src/wasm.h:17-22](), [src/wasm-binary.h:17-20](), [src/wasm/wasm-type.cpp:37-138](), [src/wasm-validator.cpp:39-40](), [src/wasm-builder.h:38-42](), [src/wasm-interpreter.h:17-26]()

## WebAssembly IR (Intermediate Representation)

The WebAssembly IR is the central data structure in Binaryen, representing WebAssembly modules and their contents in memory. It serves as the in-memory representation that all optimizations, transformations, and analyses operate on.

```mermaid
graph TD
    subgraph "Module Structure [wasm.h]"
        Module["class Module"]
        Functions["vector of Function*"]
        Tables["vector of Table*"]
        Memories["vector of Memory*"]
        Globals["vector of Global*"]
        Types["Type System"]
        Exports["vector of Export*"]
    end

    Module --> Functions
    Module --> Tables
    Module --> Memories
    Module --> Globals
    Module --> Types
    Module --> Exports

    subgraph "Expression Hierarchy [wasm.h]"
        Expression["class Expression"]
        Block["class Block"]
        If["class If"]
        Loop["class Loop"]
        Call["class Call"]
        LocalGet["class LocalGet"]
        Binary["class Binary"]
        Const["class Const"]
    end

    Expression --> Block
    Expression --> If
    Expression --> Loop
    Expression --> Call
    Expression --> LocalGet
    Expression --> Binary
    Expression --> Const
```

The IR structure consists of a `Module` class that serves as the root container for all WebAssembly module components [src/wasm.h:48](). It contains collections of functions, tables, memories, globals, types, exports, and imports. The core of the IR is the expression tree, which represents the actual WebAssembly code. Expression nodes form a hierarchical structure that models the WebAssembly operations and control flow [src/wasm.cpp:145-157]().

Key features of the IR include:
- An object-oriented hierarchy with `Expression` as the base class [src/wasm.h:48]().
- Type information attached to each expression.
- Efficient memory management through arena allocation [src/wasm.h:41]().
- Support for both AST-style IR and a linear `StackIR` [src/wasm/wasm-binary.cpp:33]().

Sources: [src/wasm.h:42-157](), [src/wasm.cpp:145-157](), [src/wasm/wasm-binary.cpp:33-35]()

## Binary Format Handling

The binary format component handles parsing WebAssembly binary files into the IR and serializing the IR back to binary format. It implements the WebAssembly binary encoding specification.

```mermaid
graph LR
    subgraph "Binary Pipeline"
        Reader["WasmBinaryReader"]
        Writer["WasmBinaryWriter"]
        Buffer["BufferWithRandomAccess"]
        LEB["LEB (U32LEB/S32LEB)"]
    end

    Reader -->|"Parses"| IR["Binaryen IR"]
    IR -->|"Serializes"| Writer
    Writer -->|"Writes to"| Buffer
    Writer -->|"Encodes"| LEB
```

Key classes and interfaces:
- `BufferWithRandomAccess`: A specialized buffer for writing WebAssembly binary data with support for random-access modifications [src/wasm-binary.h:162-251]().
- `WasmBinaryWriter`: Handles serializing a `Module` to the binary format [src/wasm/wasm-binary.cpp:39-101]().
- `LEB`: Template for LEB128 encoding/decoding for efficient integer representation [src/wasm-binary.h:52-150]().

The binary format handler implements section-based module structure, type encoding, and custom sections for metadata [src/wasm/wasm-binary.cpp:51-101]().

Sources: [src/wasm-binary.h:52-251](), [src/wasm/wasm-binary.cpp:39-101]()

## Type System

The type system defines and implements WebAssembly's type model, including primitives, references, and structural types. Binaryen uses a sophisticated isorecursive type model [src/wasm/wasm-type.cpp:130-135]().

```mermaid
graph TD
    subgraph "Type System [wasm-type.h]"
        Type["class Type"]
        HeapType["class HeapType"]
        RecGroup["class RecGroup"]
        
        subgraph "BasicHeapType"
            HT_Func["func"]
            HT_Extern["ext"]
            HT_Any["any"]
            HT_Struct["struct"]
        end
    end
    
    Type -->|"References"| HeapType
    HeapType -->|"Belongs to"| RecGroup
    HeapType --> HT_Func
    HeapType --> HT_Extern
    HeapType --> HT_Any
    HeapType --> HT_Struct
```

Key features of the type system:
- Support for WebAssembly primitive types (i32, i64, f32, f64, v128) [src/wasm-type.h:114-130]().
- Reference types with nullability (funcref, externref, anyref, etc.) [src/wasm-type.h:66]().
- Structural types for GC extensions (struct, array) [src/wasm-type.h:91-97]().
- Recursive types using recursion groups (`RecGroup`) [src/wasm-type.h:213]().
- Type canonicalization for efficient comparison [src/wasm/wasm-type.cpp:74-135]().

Sources: [src/wasm-type.h:53-213](), [src/wasm/wasm-type.cpp:74-135]()

## Validator

The validator ensures that WebAssembly modules conform to the WebAssembly specification. It performs static validation of the IR to catch errors before execution [src/wasm/wasm-validator.cpp:36]().

Key features:
- `WasmValidator`: The main entry point for module validation [src/wasm/wasm-validator.cpp:36]().
- `ValidationInfo`: A helper struct for coordination during parallel validation, tracking error streams for each function [src/wasm/wasm-validator.cpp:76-101]().
- Type checking: ensuring expressions have the correct types via `shouldBeSubType` and `shouldBeEqual` [src/wasm/wasm-validator.cpp:165-230]().
- Support for feature flags to validate against specific Wasm proposals [src/wasm/wasm-validator.cpp:23-35]().

Sources: [src/wasm/wasm-validator.cpp:76-230](), [src/wasm-validator.h:16-37]()

## Building and Manipulation Tools

### Builder
The `Builder` class provides a convenient API for creating WebAssembly IR programmatically [src/wasm-builder.h:38](). It offers factory methods for all expression types, such as `makeBlock`, `makeFunction`, and `makeLocalGet` [src/wasm-builder.h:46-206]().

### IRBuilder
A more advanced builder, `IRBuilder`, supports building IR from a stream of instructions, similar to how a binary parser works, and handles stack-based construction [src/wasm/wasm-ir-builder.cpp:56-196]().

### Interpreter
The `WasmInterpreter` allows execution of WebAssembly code directly from the IR [src/wasm-interpreter.h:18-26](). It is used for constant folding in the `Precompute` pass and for finding execution results during fuzzing. It supports advanced features like `SUSPEND_FLOW` for asyncify-like behavior [src/wasm-interpreter.h:75-92]().

Sources: [src/wasm-builder.h:38-206](), [src/wasm/wasm-ir-builder.cpp:56-196](), [src/wasm-interpreter.h:18-92]()

## Printing and Serialization

Binaryen provides facilities to output IR in textual S-expression format (WAT) via the `PrintSExpression` visitor [src/passes/Print.cpp:119-144]().

Key features:
- Support for minified or full output [src/passes/Print.cpp:123-129]().
- Debug information printing (source maps) [src/passes/Print.cpp:135-141]().
- StackIR printing for visualizing the linear representation [src/passes/Print.cpp:49-50]().

Sources: [src/passes/Print.cpp:38-144]()

---

