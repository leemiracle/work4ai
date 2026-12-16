# Page: Introduction to Binaryen

# Introduction to Binaryen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/cost.h](src/ir/cost.h)
- [src/literal.h](src/literal.h)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)

</details>



Binaryen is a compiler and toolchain infrastructure library for WebAssembly (Wasm), written in C++. It is designed to make compiling to WebAssembly **easy, fast, and effective**. It serves as a core component in major toolchains such as Emscripten, wasm-pack (Rust), and Kotlin/Wasm.

## Purpose and Scope

Binaryen provides a suite of tools and a library for manipulating, optimizing, and transforming WebAssembly code. Unlike many compilers that operate on a low-level machine representation, Binaryen operates on a custom internal representation (IR) that is essentially a structured subset of WebAssembly itself [README.md:21-25]().

Key capabilities include:
*   **Parsing and Emission**: Handling of WebAssembly binary format and S-expression text format (WAT) [src/wasm-binary.h:18-19]().
*   **Optimization**: A comprehensive framework with dozens of passes to improve code size and execution speed [src/passes/pass.cpp:92-200]().
*   **Interpretation**: An internal interpreter for executing Wasm IR, used for spec testing and compile-time evaluation (e.g., in the `Precompute` pass) [src/wasm-interpreter.h:18-25]().
*   **Validation**: Ensuring modules conform to the WebAssembly specification and feature flags [src/wasm-validator.cpp:36-37]().

Sources: [README.md:10-32](), [src/wasm-binary.h:18-19](), [src/wasm-interpreter.h:18-25]()

## System Architecture

Binaryen is architected around a central `Module` class that holds the IR. The system uses a "Pass Runner" to orchestrate transformations and a "Builder" to construct IR nodes.

### High-Level Component Interaction

```mermaid
graph TD
    subgraph "Core Entities"
        Module["wasm::Module (src/wasm.h)"]
        Builder["wasm::Builder (src/wasm-builder.h)"]
        Validator["wasm::WasmValidator (src/wasm-validator.cpp)"]
    end

    subgraph "I/O Layer"
        Reader["wasm::WasmBinaryReader (src/wasm-binary.h)"]
        Writer["wasm::WasmBinaryWriter (src/wasm-binary.h)"]
        SParser["S-Expression Parser (src/gen-s-parser.inc)"]
    end

    subgraph "Transformation Layer"
        PassRunner["wasm::PassRunner (src/passes/pass.cpp)"]
        PassRegistry["wasm::PassRegistry (src/passes/pass.cpp)"]
        Interpreter["wasm::ModuleInstance (src/wasm-interpreter.h)"]
    end

    Reader --> Module
    SParser --> Module
    Module --> PassRunner
    PassRunner --> PassRegistry
    PassRunner --> Validator
    Module --> Writer
    Module --> Interpreter
    Builder --> Module
```
Sources: [src/wasm.h:48](), [src/wasm-binary.h:351](), [src/passes/pass.cpp:90](), [src/wasm-interpreter.h:2184]()

## Core Components

### WebAssembly Intermediate Representation (IR)
The Binaryen IR is a tree-based representation where each instruction is an `Expression`. Unlike the Wasm binary format, which is a stack machine, Binaryen IR uses hierarchical structures (e.g., a `Block` contains a list of `Expression*`) [README.md:78-82]().

*   **Module**: The `wasm::Module` class is the top-level container for functions, globals, tables, memories, and exports [src/wasm.h:48]().
*   **Expressions**: Every Wasm instruction is a subclass of `Expression` (e.g., `Binary`, `Call`, `LocalSet`) [src/wasm.cpp:145-157]().
*   **Types**: Binaryen uses a sophisticated `Type` system that handles basic types (i32, i64), tuples, and complex Heap Types for GC [src/wasm.h:44]().

### Binary Format Handling
The `WasmBinaryReader` and `WasmBinaryWriter` classes manage the conversion between the on-disk `.wasm` format and the in-memory `Module` [src/wasm-binary.h:351-1634]().
*   **Stack IR**: While the primary IR is a tree, Binaryen can optionally generate `StackIR` to represent the stack-machine nature of Wasm more directly, which is useful for certain optimizations and precise text output [README.md:83-85]().

### Validation
The `WasmValidator` class ensures that the IR is well-formed according to the Wasm spec. It checks for type consistency, valid branching, and feature-specific constraints (like GC or SIMD) [src/wasm/wasm-validator.cpp:76-134]().

Sources: [src/wasm.h:48](), [src/wasm/wasm-validator.cpp:76-134](), [README.md:78-85]()

## Optimization Framework

The optimization framework is centered around the `PassRunner`. It manages a sequence of `Pass` objects that are executed on the `Module`.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Pass Registry** | `wasm::PassRegistry` | Singleton that maps pass names (e.g., "dce", "inlining") to creator functions [src/passes/pass.cpp:38-42](). |
| **Pass Runner** | `wasm::PassRunner` | Orchestrates the execution of passes, potentially in parallel across multiple threads for functions [src/passes/pass.cpp:90](). |
| **Standard Passes** | `createDeadCodeEliminationPass` | Removes unreachable code [src/passes/pass.cpp:133](). |
| | `createInliningPass` | Inlines function calls [src/passes/pass.cpp:191](). |
| | `createAsyncifyPass` | Transforms code to allow pausing/resuming (stack switching) [src/passes/pass.cpp:96-98](). |

### Optimization Data Flow
```mermaid
graph LR
    Input["wasm::Module"] --> Runner["wasm::PassRunner::run()"]
    Runner --> Loop["For each Pass in Queue"]
    Loop --> Parallel["ParallelFunctionPass (Optional)"]
    Parallel --> Func1["Function A"]
    Parallel --> Func2["Function B"]
    Loop --> Global["ModulePass (Global Optimization)"]
    Global --> Output["Optimized wasm::Module"]
```
Sources: [src/passes/pass.cpp:90-200](), [src/passes/passes.h:24-50]()

## Command-line Tools

Binaryen provides several specialized tools for different stages of the Wasm lifecycle:

*   **wasm-opt**: The flagship tool. It loads Wasm, runs optimizations, and saves it. It can also run the interpreter (`--fuzz-exec`) [test/lit/help/wasm-opt.test:1-10]().
*   **wasm-dis / wasm-as**: Disassembler and Assembler for converting between `.wasm` binary and `.wat` text [check.py:70-81]().
*   **wasm2js**: Compiles WebAssembly into highly optimized JavaScript, useful for environments without native Wasm support [scripts/test/wasm2js.py:1-20]().
*   **wasm-reduce**: A testcase reducer that automatically shrinks a crashing or mis-optimizing Wasm file while maintaining the bug [check.py:143-160]().
*   **wasm-metadce**: Dead code elimination that uses an external graph of dependencies (e.g., from JavaScript) [check.py:129-141]().

Sources: [CMakeLists.txt:47-48](), [check.py:1-160](), [test/lit/help/wasm-opt.test:1-5]()

## Testing and Quality Assurance

Binaryen maintains high quality through a multi-layered testing strategy:
1.  **check.py**: A Python orchestrator that runs the primary test suite, including spec tests and round-trip tests [check.py:1-23]().
2.  **Fuzzing**: `fuzz_opt.py` uses differential fuzzing to compare execution results between different optimization levels or between Binaryen's interpreter and a Wasm VM like V8 (d8) [scripts/fuzz_opt.py:1-15]().
3.  **CI/CD**: Extensive GitHub Actions workflows build and test Binaryen across Linux, macOS, and Windows, including Emscripten builds for the JS API [CMakeLists.txt:50-60]().

Sources: [check.py:1-23](), [scripts/fuzz_opt.py:1-15](), [CMakeLists.txt:42-44]()

---

# Page: Core Components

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

# Page: WebAssembly Binary Format Handling

# WebAssembly Binary Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/child-typer.h](src/ir/child-typer.h)
- [src/ir/cost.h](src/ir/cost.h)
- [src/literal.h](src/literal.h)
- [src/parser/contexts.h](src/parser/contexts.h)
- [src/parser/parsers.h](src/parser/parsers.h)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm-ir-builder.h](src/wasm-ir-builder.h)
- [src/wasm-stack.h](src/wasm-stack.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-ir-builder.cpp](src/wasm/wasm-ir-builder.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)
- [test/lit/wat-kitchen-sink.wast](test/lit/wat-kitchen-sink.wast)

</details>



This document provides a detailed explanation of how Binaryen parses, validates, and emits WebAssembly binary format. It covers the core components responsible for reading and writing WebAssembly binary files, the LEB128 encoding used extensively in the format, and how Binaryen's IR is transformed to and from binary representation.

## WebAssembly Binary Format Overview

The WebAssembly binary format is a compact, binary encoding of WebAssembly modules. It is designed to be efficiently decoded, validated, and compiled. The format consists of a header followed by a sequence of sections, each containing specific module components.

The basic structure of a WebAssembly binary file is:

```mermaid
graph TD
    subgraph "WebAssembly Binary Structure"
    Header["Magic Number + Version"] --> Sections
    Sections --> CustomSection["Custom Section (0)"]
    Sections --> TypeSection["Type Section (1)"]
    Sections --> ImportSection["Import Section (2)"]
    Sections --> FunctionSection["Function Section (3)"]
    Sections --> TableSection["Table Section (4)"]
    Sections --> MemorySection["Memory Section (5)"]
    Sections --> GlobalSection["Global Section (6)"]
    Sections --> ExportSection["Export Section (7)"]
    Sections --> StartSection["Start Section (8)"]
    Sections --> ElementSection["Element Section (9)"]
    Sections --> CodeSection["Code Section (10)"]
    Sections --> DataSection["Data Section (11)"]
    Sections --> DataCountSection["Data Count Section (12)"]
    Sections --> TagSection["Tag Section (13)"]
    Sections --> StringsSection["Strings Section (14)"]
    end
```

Sources: [src/wasm-binary.h:267-282](), [src/wasm/wasm-binary.cpp:104-107]()

## Core Binary Format Components

Binaryen provides several key components for handling WebAssembly binary format:

```mermaid
classDiagram
    class BufferWithRandomAccess {
        +operator<<(values)
        +writeAt(position, values)
        +writeTo(output)
    }
    
    class LEB {
        +write(buffer)
        +writeAt(buffer, position)
        +read(input)
    }
    
    class WasmBinaryWriter {
        -Module* wasm
        -BufferWithRandomAccess& o
        -PassOptions options
        +write()
        +writeTypes()
        +writeImports()
        +writeFunctions()
        +writeMemories()
        +writeGlobals()
        +writeExports()
    }
    
    class BinaryConsts {
        +enum Section
        +enum MemoryAccess
        +enum SegmentFlag
        +enum ASTNodes
    }
    
    WasmBinaryWriter --> BufferWithRandomAccess : uses
    WasmBinaryWriter --> LEB : uses for encoding
    WasmBinaryWriter --> BinaryConsts : uses constants
```

Sources: [src/wasm-binary.h:162-261](), [src/wasm-binary.h:1203-1372](), [src/wasm-binary.h:263-407]()

### LEB128 Encoding

LEB128 (Little Endian Base 128) is a variable-length encoding used in WebAssembly for integer values. Binaryen implements this encoding through the `LEB` template class in `src/wasm-binary.h` [src/wasm-binary.h:52-150]().

- `U32LEB`: Unsigned 32-bit LEB encoding [src/wasm-binary.h:152-152]().
- `U64LEB`: Unsigned 64-bit LEB encoding [src/wasm-binary.h:153-153]().
- `S32LEB`: Signed 32-bit LEB encoding [src/wasm-binary.h:154-154]().
- `S64LEB`: Signed 64-bit LEB encoding [src/wasm-binary.h:155-155]().

The `read` method handles decoding, including validation for overflow and unused bits [src/wasm-binary.h:102-150]().

### Binary Buffer Management

The `BufferWithRandomAccess` class extends `std::vector<uint8_t>` to provide methods for writing different types of data to a binary buffer. It supports backtracking to write LEB placeholders that are filled once the actual size of a section or block is known [src/wasm-binary.h:162-261]().

Sources: [src/wasm-binary.h:162-261]()

## Writing WebAssembly Binary Format

The `WasmBinaryWriter` class is responsible for converting a Binaryen IR module into WebAssembly binary format.

```mermaid
flowchart TD
    subgraph "WasmBinaryWriter Serialization Pipeline"
    Start["WasmBinaryWriter::write()"] --> Prepare["prepare()"]
    Prepare --> Header["writeHeader()"]
    Header --> Sections["writeTypes(), writeImports(), ..."]
    Sections --> Functions["writeFunctions()"]
    Functions --> Names["writeNames()"]
    Names --> Features["writeFeaturesSection()"]
    end

    subgraph "Function Body Serialization"
    WriteFunc["writeFunctions()"] --> StackIR["Generate StackIR (optional)"]
    StackIR --> BinaryInstWriter["BinaryInstWriter::visit()"]
    BinaryInstWriter --> Buffer["BufferWithRandomAccess"]
    end
```

### Serialization Pipeline
The main entry point is `WasmBinaryWriter::write()` [src/wasm/wasm-binary.cpp:51-101](). It orchestrates the emission of all WebAssembly sections in the order prescribed by the specification.

1.  **Preparation**: `prepare()` collects optimized heap types and builds import information [src/wasm/wasm-binary.cpp:39-49]().
2.  **Section Emission**: Sections are wrapped in `startSection()` and `finishSection()` calls [src/wasm/wasm-binary.cpp:144-196](). `startSection` writes a placeholder for the section size, which `finishSection` retroactively fills using `emitRetroactiveSectionSizeLEB()` [src/wasm-binary.h:255-261]().
3.  **Function Bodies**: Function bodies are serialized in `writeFunctions()` [src/wasm/wasm-binary.cpp:75-75](). This can optionally utilize **Stack IR** for more efficient binary emission.

Sources: [src/wasm/wasm-binary.cpp:39-101](), [src/wasm-binary.h:255-261]()

## Stack IR and Instruction Emission

Binaryen supports a "Stack IR" representation that more closely matches the stack-based nature of the WebAssembly binary format compared to the standard tree-based IR.

- **StackIR Class**: Represents a linear sequence of instructions [src/wasm-stack.h:103-108]().
- **BinaryInstWriter**: A visitor that iterates through Stack IR instructions (or tree IR) and emits binary opcodes [src/wasm-stack.h:32-101]().

For example, `BinaryInstWriter::visitBlock` emits the `BinaryConsts::Block` opcode (0x02) followed by the block's result type [src/wasm/wasm-stack.cpp:35-39]().

Sources: [src/wasm-stack.h:32-108](), [src/wasm/wasm-stack.cpp:35-39]()

## Reading and IR Construction

Reading is handled via the `WasmBinaryReader` (implied by infrastructure in `wasm-binary.h`). It uses `IRBuilder` to reconstruct the tree-based IR from the binary stream.

### IRBuilder
The `IRBuilder` class manages the expression stack during parsing [src/wasm/wasm-ir-builder.cpp:166-195]().
- **Hoisting**: `hoistLastValue` is used to manage stack values when control flow requires stashing values in scratch locals [src/wasm/wasm-ir-builder.cpp:64-108]().
- **Packaging**: `packageHoistedValue` handles tuple types and multi-value blocks by wrapping them in synthetic blocks if necessary [src/wasm/wasm-ir-builder.cpp:110-164]().

Sources: [src/wasm/wasm-ir-builder.cpp:64-195]()

## Validation

Binaryen performs rigorous validation of the module structure and instruction sequences using `WasmValidator`.

- **Parallel Validation**: Binaryen can validate functions in parallel using `ValidationInfo` to coordinate error reporting [src/wasm/wasm-validator.cpp:76-134]().
- **Type Checking**: The validator ensures subtyping rules are respected (e.g., `shouldBeSubType`) and that stack heights are correct [src/wasm/wasm-validator.cpp:220-235]().

Sources: [src/wasm/wasm-validator.cpp:76-235]()

## Mapping of Binary Types and Sections

| Category | Item | Binary Value | Source |
| :--- | :--- | :--- | :--- |
| **Types** | `i32` | `0x7F` | [src/wasm-binary.h:312]() |
| | `i64` | `0x7E` | [src/wasm-binary.h:313]() |
| | `f32` | `0x7D` | [src/wasm-binary.h:314]() |
| | `f64` | `0x7C` | [src/wasm-binary.h:315]() |
| **Sections** | `Type` | `1` | [src/wasm-binary.h:269]() |
| | `Import` | `2` | [src/wasm-binary.h:270]() |
| | `Function` | `3` | [src/wasm-binary.h:271]() |
| | `Code` | `10` | [src/wasm-binary.h:278]() |
| **Opcodes** | `Block` | `0x02` | [src/wasm-binary.h:415]() |
| | `Loop` | `0x03` | [src/wasm-binary.h:416]() |
| | `If` | `0x04` | [src/wasm-binary.h:417]() |

Sources: [src/wasm-binary.h:263-417]()

---

# Page: IR and Module Structure

# IR and Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/ExpressionAnalyzer.cpp](src/ir/ExpressionAnalyzer.cpp)
- [src/ir/ExpressionManipulator.cpp](src/ir/ExpressionManipulator.cpp)
- [src/ir/ReFinalize.cpp](src/ir/ReFinalize.cpp)
- [src/ir/cost.h](src/ir/cost.h)
- [src/ir/utils.h](src/ir/utils.h)
- [src/literal.h](src/literal.h)
- [src/pass.h](src/pass.h)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-delegations-fields.def](src/wasm-delegations-fields.def)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)

</details>



This document explains the core organization of Binaryen's Intermediate Representation (IR) and the Module structure that represents WebAssembly code in memory. The IR serves as Binaryen's fundamental data structure for representing, analyzing, and transforming WebAssembly modules. For information about the binary format handling, see [WebAssembly Binary Format Handling](#2.1). For details on the WebAssembly type system, see [WebAssembly Type System](#2.3).

## Overview

The Binaryen IR is designed to be a faithful in-memory representation of WebAssembly modules that facilitates analysis, optimization, and transformation. The core components consist of:

1. The `Module` class - the container for all module-level components.
2. The `Expression` hierarchy - a class hierarchy representing all WebAssembly instructions.
3. Supporting structures like functions, globals, tables, and memories.

```mermaid
graph TD
    subgraph "Module Structure"
        Module["Module"] --> Functions["Functions"]
        Module --> Globals["Globals"]
        Module --> Tables["Tables"]
        Module --> Memories["Memories"]
        Module --> Types["TypeSystem"]
        Module --> Imports["Imports"]
        Module --> Exports["Exports"]
        Module --> ElementSegments["ElementSegments"]
        Module --> DataSegments["DataSegments"]
        Module --> Tags["Tags"]
        Module --> Start["Start Function"]
    end

    subgraph "Expression Hierarchy"
        Functions --> ExprTree["Expression Trees"]
        ExprTree --> Block["Block"]
        ExprTree --> If["If"]
        ExprTree --> Loop["Loop"]
        ExprTree --> Call["Call"]
        ExprTree --> BinaryOps["Binary Operations"]
        ExprTree --> UnaryOps["Unary Operations"]
        ExprTree --> Control["Control Flow"]
        ExprTree --> Memory["Memory Operations"]
        ExprTree --> Locals["Local Variables"]
        ExprTree --> Globals2["Global Variables"]
    end
```

Sources:
- [src/wasm.h:48-50]()
- [src/wasm/wasm.cpp:97-140]()
- [src/wasm-binary.h:203-230]()

## Module Structure

The `Module` class serves as the top-level container representing a complete WebAssembly module. It contains all the components that make up a module, stored in collections.

```mermaid
classDiagram
    class Module {
        +std::vector~std::unique_ptr~Function~~ functions
        +std::vector~std::unique_ptr~Global~~ globals
        +std::vector~std::unique_ptr~Table~~ tables
        +std::vector~std::unique_ptr~Memory~~ memories
        +std::vector~std::unique_ptr~ElementSegment~~ elementSegments
        +std::vector~std::unique_ptr~DataSegment~~ dataSegments
        +std::vector~std::unique_ptr~Tag~~ tags
        +std::vector~std::unique_ptr~Export~~ exports
        +Name start
        +Features features
    }

    class Function {
        +Type type
        +Name name
        +std::vector~Type~ vars
        +Expression* body
        +imported() bool
    }

    class Global {
        +Type type
        +Name name
        +Expression* init
        +bool mutable_
    }

    class Table {
        +Type type
        +Type addressType
        +Name name
        +Address initial
        +Address max
    }

    class Memory {
        +Address initial
        +Address max
        +bool shared
        +Type addressType
        +Name name
    }

    Module "1" *-- "many" Function : contains
    Module "1" *-- "many" Global : contains
    Module "1" *-- "many" Table : contains
    Module "1" *-- "many" Memory : contains
```

Key points about the Module structure:

- Every module component (function, global, table, etc.) has a unique name within its namespace [src/wasm/wasm.cpp:27-36]().
- Functions contain a `body` Expression, which is the root of an expression tree [src/wasm-builder.h:54-54]().
- The `start` field identifies the optional start function [src/wasm/wasm-binary.cpp:205-212]().
- Module-level components can be either defined in the module or imported from other modules [src/wasm/wasm-binary.cpp:62-63]().
- The `features` field tracks which WebAssembly features the module uses [src/wasm/wasm.cpp:47-83]().

Sources:
- [src/wasm.h:48-50]()
- [src/wasm/wasm.cpp:97-140]()
- [src/wasm-builder.h:46-190]()
- [src/wasm/wasm-binary.cpp:39-101]()

## Expression Hierarchy

Expressions are the building blocks of WebAssembly code in Binaryen IR. The expression hierarchy is implemented as a class hierarchy where specific expression types inherit from the base `Expression` class.

```mermaid
classDiagram
    class Expression {
        +Id _id
        +Type type
        +finalize()
        +is~T~()
        +dynCast~T~()
        +cast~T~()
        +dump()
    }
    
    class Block {
        +Name name
        +ExpressionList list
        +finalize()
    }
    
    class If {
        +Expression* condition
        +Expression* ifTrue
        +Expression* ifFalse
        +finalize()
    }
    
    class Loop {
        +Name name
        +Expression* body
        +finalize()
    }
    
    class Call {
        +ExpressionList operands
        +Name target
        +bool isReturn
    }
    
    class LocalGet {
        +Index index
    }
    
    class LocalSet {
        +Index index
        +Expression* value
    }
    
    Expression <|-- Block
    Expression <|-- If
    Expression <|-- Loop
    Expression <|-- Call
    Expression <|-- LocalGet
    Expression <|-- LocalSet
```

Key points about the Expression hierarchy:

1. **Expression Base Class**:
   - Every expression has an `Id` that identifies its type [src/wasm/wasm.cpp:145-157]().
   - Every expression has a result `Type` [src/wasm.h:70-70]().
   - The base class provides methods for type-safe casting and dumping [src/wasm/wasm.cpp:143-143]().

2. **Expression Types**:
   - **Block**: Contains a list of expressions, optionally with a label [src/wasm/wasm.cpp:214-230]().
   - **If**: Conditional execution with condition, true branch, and optional false branch [src/wasm-stack.cpp:41-48]().
   - **Loop**: Creates a loop with a label that can be targeted by branches [src/wasm-stack.cpp:189-193]().
   - **Call**: Calls a function by name with arguments [src/wasm/wasm.cpp:118-118]().
   - **LocalGet/Set**: Accesses local variables by index [src/passes/Print.cpp:73-82]().

3. **Finalization**:
   - Most expressions implement a `finalize()` method to calculate the expression's type based on its children [src/wasm/wasm.cpp:183-212]().
   - For example, a Block's type is typically the type of its last expression, unless there are branches to it [src/wasm/wasm.cpp:214-221]().

Sources:
- [src/wasm.h:51-143]()
- [src/wasm/wasm.cpp:143-230]()
- [src/wasm-builder.h:192-213]()

## Expression Type Inference and Validation

Binaryen's IR includes mechanisms to infer and validate types for expressions:

1. **Type Inference**:
   - Every expression has a `type` field representing its result type.
   - Types are inferred through the `finalize()` method [src/wasm/wasm.cpp:214-221]().
   - Complex control flow like blocks with branches may have types that depend on their structure [src/wasm/wasm.cpp:197-208]().

2. **Validation**:
   - The `WasmValidator` ensures the IR conforms to WebAssembly specifications [src/wasm/wasm-validator.cpp:76-134]().
   - It checks for type mismatches, invalid branches, and feature violations [src/wasm/wasm-validator.cpp:165-217]().

Example from `Block::finalize()` logic:

```mermaid
graph TD
    Start("Start Block.finalize()") --> HasType{"Explicit type given?"}
    HasType -->|"Yes"| SetType["Set given type"]
    HasType -->|"No"| HasChildrenQ["Block has children?"]
    
    HasChildrenQ -->|"No"| SetNone["Set type = none"]
    HasChildrenQ -->|"Yes"| LastExpr["Get last expression's type"]
    
    LastExpr --> HasLabel{"Block has a label?"}
    HasLabel -->|"No"| SetLastType["Set type = last expr type"]
    HasLabel -->|"Yes"| FindBranches["Find branches to this block"]
    
    BranchesFound -->|"Yes"| FindLUB["Calculate least upper bound"]
    CheckUnreachable --> SetFinalType["Set type = unreachable"]
    
    SetLastType --> End
    SetNone --> End
    SetType --> End
    SetFinalType --> End
    
    End("End finalization")
```

Sources:
- [src/wasm/wasm.cpp:183-221]()
- [src/wasm/wasm-validator.cpp:139-230]()

## Building IR Programmatically

Binaryen provides APIs to construct IR programmatically through the `Builder` class.

### Builder

The `Builder` class provides factory methods to create expressions, functions, and other module components [src/wasm-builder.h:38-42]().

```cpp
// Creating a simple block with if statement
Builder builder(module);
Block* block = builder.makeBlock();
If* ifExpr = builder.makeIf(
  builder.makeLocalGet(0, Type::i32),
  builder.makeNop(),
  builder.makeNop()
);
block->list.push_back(ifExpr);
block->finalize();
```

Key factory methods:
- `makeFunction`: Creates a function definition [src/wasm-builder.h:46-57]().
- `makeBlock`: Creates a block of instructions [src/wasm-builder.h:193-200]().
- `makeLocalGet/Set`: Creates local variable accessors [src/wasm-builder.h:215-220]().
- `makeConstantExpression`: Creates literals (i32.const, etc.) [src/wasm-interpreter.h:107-111]().

Sources:
- [src/wasm-builder.h:38-220]()
- [src/wasm-interpreter.h:107-111]()

## Traversal and Interpretation

The IR supports direct traversal and execution:

1. **Visitor Pattern**: Binaryen uses a visitor pattern for traversing the AST, often via `UnifiedExpressionVisitor` [src/passes/Print.cpp:119-119]().
2. **Interpreter**: The `WasmInterpreter` operates directly on the IR, making it useful for constant folding in the `Precompute` pass [src/wasm-interpreter.h:18-21]().
3. **Flow**: During interpretation, a `Flow` object tracks literals and changes in control flow (like breaks) [src/wasm-interpreter.h:79-115]().

```mermaid
graph LR
    subgraph "Execution Flow"
        Interpreter["WasmInterpreter"] --> Visit["visitLoop / visitIf"]
        Visit --> FlowObj["Flow (Literal or Break)"]
        FlowObj --> Result["Execution Result"]
    end
```

Sources:
- [src/wasm-interpreter.h:18-137]()
- [src/passes/Print.cpp:119-172]()

## Summary

Binaryen's IR and Module structure provide a comprehensive representation of WebAssembly modules:

1. The `Module` class contains all module-level components [src/wasm/wasm.cpp:97-140]().
2. The `Expression` hierarchy represents all WebAssembly instructions [src/wasm/wasm.cpp:145-157]().
3. Types are tracked for all expressions and validated for correctness [src/wasm/wasm-validator.cpp:76-134]().
4. Builder utilities facilitate IR construction [src/wasm-builder.h:38-42]().
5. The design enables sophisticated optimizations and direct interpretation [src/wasm-interpreter.h:18-21]().

Sources:
- [src/wasm.h:1-814]()
- [src/wasm/wasm.cpp:1-318]()
- [src/wasm-builder.h:1-650]()
- [src/wasm-interpreter.h:1-137]()

---

# Page: WebAssembly Type System

# WebAssembly Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/module-utils.cpp](src/ir/module-utils.cpp)
- [src/ir/module-utils.h](src/ir/module-utils.h)
- [src/ir/subtype-exprs.h](src/ir/subtype-exprs.h)
- [src/ir/subtypes.h](src/ir/subtypes.h)
- [src/passes/Unsubtyping.cpp](src/passes/Unsubtyping.cpp)
- [src/tools/fuzzing/heap-types.cpp](src/tools/fuzzing/heap-types.cpp)
- [src/tools/fuzzing/heap-types.h](src/tools/fuzzing/heap-types.h)
- [src/tools/wasm-fuzz-types.cpp](src/tools/wasm-fuzz-types.cpp)
- [src/wasm-type.h](src/wasm-type.h)
- [src/wasm/wasm-type.cpp](src/wasm/wasm-type.cpp)
- [test/gtest/type-builder.cpp](test/gtest/type-builder.cpp)
- [test/gtest/type-test.h](test/gtest/type-test.h)
- [test/lit/fuzz-types.test](test/lit/fuzz-types.test)
- [test/lit/heap-types.wast](test/lit/heap-types.wast)
- [test/lit/isorecursive-good.wast](test/lit/isorecursive-good.wast)
- [test/lit/isorecursive-output-ordering.wast](test/lit/isorecursive-output-ordering.wast)
- [test/lit/isorecursive-singleton-group.wast](test/lit/isorecursive-singleton-group.wast)
- [test/lit/isorecursive-whole-group.wast](test/lit/isorecursive-whole-group.wast)
- [test/lit/parse-bad-supertype.wast](test/lit/parse-bad-supertype.wast)
- [test/lit/parse-bad-tuple-extract-index.wast](test/lit/parse-bad-tuple-extract-index.wast)
- [test/lit/parse-error.wast](test/lit/parse-error.wast)
- [test/lit/passes/gufa-tnh.wast](test/lit/passes/gufa-tnh.wast)
- [test/lit/passes/gufa-vs-cfp.wast](test/lit/passes/gufa-vs-cfp.wast)
- [test/lit/passes/minimize-rec-groups.wast](test/lit/passes/minimize-rec-groups.wast)
- [test/lit/passes/signature-refining-configureAll.wast](test/lit/passes/signature-refining-configureAll.wast)
- [test/lit/passes/signature-refining-isorecursive.wast](test/lit/passes/signature-refining-isorecursive.wast)
- [test/lit/passes/type-generalizing.wast](test/lit/passes/type-generalizing.wast)
- [test/lit/passes/type-refining-isorecursive.wast](test/lit/passes/type-refining-isorecursive.wast)
- [test/lit/passes/unsubtyping-jsinterop.wast](test/lit/passes/unsubtyping-jsinterop.wast)
- [test/lit/passes/unsubtyping-stack-switching.wast](test/lit/passes/unsubtyping-stack-switching.wast)
- [test/lit/passes/unsubtyping.wast](test/lit/passes/unsubtyping.wast)
- [test/lit/subtype-chain.wast](test/lit/subtype-chain.wast)
- [test/lit/subtypes.wast](test/lit/subtypes.wast)

</details>



This document provides a comprehensive overview of Binaryen's type system implementation, focusing on how WebAssembly types are represented, manipulated, and validated in the codebase. For information about how the validator uses these types, see [Validation](#2.4).

## Overview

Binaryen implements WebAssembly's type system with support for primitive types, reference types, heap types (function signatures, structs, arrays), recursive types, and subtyping relationships. The implementation is designed to efficiently handle type checking, canonicalization, and manipulation throughout the toolchain.

```mermaid
graph TD
    subgraph "Type System Components"
        Type["Type"]
        HeapType["HeapType"]
        TypeBuilder["TypeBuilder"]
        RecGroup["RecGroup"]
        
        subgraph "HeapType Implementations"
            Signature["Signature"]
            Struct["Struct"]
            Array["Array"]
            Continuation["Continuation"]
        end
        
        subgraph "Type Operations"
            TypeEquality["Type Equality"]
            Subtyping["Subtyping"]
            LUB["Least Upper Bound"]
            Canonicalization["Canonicalization"]
        end
    end
    
    Type --> HeapType
    HeapType --> Signature
    HeapType --> Struct
    HeapType --> Array
    HeapType --> Continuation
    
    Type --> TypeEquality
    HeapType --> Subtyping
    HeapType --> LUB
    TypeBuilder --> Type
    TypeBuilder --> HeapType
    TypeBuilder --> RecGroup
    Canonicalization --> Type
    Canonicalization --> HeapType
    Canonicalization --> RecGroup
```

*Type System Overview*

Sources: [src/wasm-type.h:41-90](), [src/wasm-type.h:276-557](), [src/wasm-type.h:583-603]()

## Type Representation

Binaryen represents WebAssembly types using a system of classes that efficiently encode type information while maintaining canonical representations.

### Basic Types and Type IDs

All types in Binaryen are uniquely identified using a `TypeID` (a 64-bit integer). This allows for efficient type comparison and storage.

```mermaid
classDiagram
    class Type {
        +uintptr_t id
        +BasicType enum
        +bool isBasic()
        +bool isTuple()
        +bool isRef()
        +TypeID getID()
    }
    
    class HeapType {
        +uintptr_t id
        +BasicHeapType enum
        +bool isBasic()
        +bool isFunction()
        +bool isSignature()
        +bool isStruct()
        +bool isArray()
        +TypeID getID()
    }
    
    Type "1" --> "0..1" HeapType: references
    Type "0..*" --> "0..*" Type: tuple contains
```

*Type ID Representation*

Sources: [src/wasm-type.h:80](), [src/wasm-type.h:276-290](), [src/wasm-type.h:92-111]()

The basic WebAssembly types are encoded directly into the `Type` class:

```
Type::none          - No value
Type::unreachable   - Unreachable code path
Type::i32           - 32-bit integer
Type::i64           - 64-bit integer
Type::f32           - 32-bit float
Type::f64           - 64-bit float
Type::v128          - 128-bit vector (SIMD)
```

Sources: [src/wasm-type.h:300-308]()

### Type Internals and Bit Encoding

Types use a bit encoding scheme to represent various type kinds efficiently. This allows types to be passed by value as small integers/pointers.

```mermaid
graph TD
    subgraph "Type Bit Encoding"
        BasicType["Basic Type: Direct ID"]
        TupleBit["Tuple: Bit 0 set, points to vector"]
        RefBits["Reference: Bits 1-2 for nullability/exactness"] 
    end
    
    subgraph "HeapType Bit Encoding"
        BasicHeapType["Basic HeapType: From enum"]
        NonBasicHeapType["Non-basic: Pointer to HeapTypeInfo"]
        SharedBit["Bit 3 = Sharedness flag"]
    end
```

*Type Internal Representation*

Sources: [src/wasm-type.h:277-297](), [src/wasm-type.h:97-101](), [src/wasm-type.cpp:104-108]()

Type bit encoding:
- **Bit 0**: Set for tuple types (points to a `TypeList`).
- **Bit 1**: Set for nullable reference types.
- **Bit 2**: Set for exact reference types.
- **Basic types**: Represented directly by their enum value.
- **References**: Pointer to `HeapType` (with nullability/exactness bits).

Sources: [src/wasm-type.cpp:362-374](), [src/wasm-type.h:104-108]()

### Heap Types

`HeapType` describes the structures that reference types refer to. They are canonicalized and interned.

```mermaid
classDiagram
    class HeapType {
        +Kind getKind()
        +bool isBasic()
        +bool isFunction()
        +bool isSignature()
        +bool isStruct()
        +bool isArray()
    }
    
    class HeapTypeKind {
        <<enumeration>>
        Basic
        Func
        Struct
        Array
        Cont
    }
    
    class BasicHeapType {
        <<enumeration>>
        func
        ext
        any
        eq
        i31
        struct_
        array
        exn
        string
        none
        nofunc
        noext
        nocont
        noexn
    }
    
    HeapType ..> HeapTypeKind: has kind
    HeapType ..> BasicHeapType: when basic
    
    class HeapTypeInfo {
        +bool isTemp
        +bool isOpen
        +Shareability share
        +HeapTypeInfo* supertype
        +HeapTypeInfo* descriptor
        +HeapTypeInfo* described
        +RecGroupInfo* recGroup
        +size_t recGroupIndex
        +HeapTypeKind kind
        +union { Signature, Struct, Array, Continuation }
    }
    
    HeapType --> HeapTypeInfo: non-basic types
```

*HeapType Structure*

Sources: [src/wasm-type.h:84-90](), [src/wasm-type.h:107-124](), [src/wasm-type.cpp:46-69]()

Basic heap types represent the built-in reference type hierarchies:
- `any`: Top type for all references.
- `eq`: Types supporting equality, parent of data types.
- `func`: Function types.
- `i31`: Small integer references.
- `struct_`: Structural types.
- `array`: Array types.
- `ext`: Externref types.
- `exn`: Exception types.
- `string`: String types.
- Bottom types like `none`, `nofunc`, etc.

Sources: [src/wasm-type.h:107-124](), [src/wasm-type.h:560-575]()

### Type Structures

Complex type structures in WebAssembly include:

#### Signatures (Function Types)

```mermaid
classDiagram
    class Signature {
        +Type params
        +Type results
    }
    
    class Type {
        +bool isTuple()
        +const Tuple& getTuple()
    }
    
    Signature --> Type: params
    Signature --> Type: results
```

*Function Signature Structure*

Sources: [src/wasm-type.h:605-615]()

#### Structs and Fields

```mermaid
classDiagram
    class Struct {
        +FieldList fields
    }
    
    class Field {
        +Type type
        +PackedType packedType
        +Mutability mutable_
        +bool isPacked()
    }
    
    class Mutability {
        <<enumeration>>
        Immutable
        Mutable
    }
    
    Struct "1" --> "0..*" Field: contains
    Field --> Mutability: has mutability
```

*Struct and Field Structure*

Sources: [src/wasm-type.h:627-656](), [src/wasm-type.h:665-678]()

#### Arrays

```mermaid
classDiagram
    class Array {
        +Field element
    }
    
    class Field {
        +Type type
        +PackedType packedType
        +Mutability mutable_
    }
    
    Array "1" --> "1" Field: contains element
```

*Array Structure*

Sources: [src/wasm-type.h:680-690]()

## Isorecursive Type Model

Binaryen implements the isorecursive type model, where types are equivalent if they have the same structure and are part of equivalent recursion groups.

### Recursion Groups

A `RecGroup` is a set of mutually recursive heap types. Structural equivalence is defined across these groups.

```mermaid
graph TD
    subgraph "Recursion Group (RecGroup)"
        HT1["HeapType 1"]
        HT2["HeapType 2"]
        HT3["HeapType 3"]
    end
    
    RecGroupInfo["RecGroupInfo (vector of HeapTypes)"]
    
    RecGroupInfo --> HT1
    RecGroupInfo --> HT2
    RecGroupInfo --> HT3
    
    HT1 --"references"--> HT2
    HT2 --"references"--> HT3
    HT3 --"references"--> HT1
```

*Recursion Group Structure*

Sources: [src/wasm-type.h:583-603](), [src/wasm-type.cpp:1257-1274]()

### Subtyping and Lattice Operations

Binaryen implements subtyping rules, including those for the GC proposal. The `SubTyper` class (internal to `wasm-type.cpp`) determines if one type is a subtype of another.

```mermaid
graph TD
    subgraph "Type Hierarchy"
        Any["any"]
        Eq["eq"]
        I31["i31"]
        Struct["struct"]
        Array["array"]
        Func["func"]
        None["none"]
        NoFunc["nofunc"]
    end
    
    None --> I31
    None --> Struct
    None --> Array
    I31 --> Eq
    Struct --> Eq
    Array --> Eq
    Eq --> Any
    NoFunc --> Func
    Func --> Any
```

*Basic Subtyping Hierarchy*

Sources: [src/wasm-type.cpp:388-462](), [src/wasm-type.cpp:956-994]()

Key lattice operations include:
- `isSubType(left, right)`: Checks if `left` is a subtype of `right`.
- `getLeastUpperBound(a, b)`: Finds the most specific common supertype.
- `getGreatestLowerBound(a, b)`: Finds the most general common subtype.

Sources: [src/wasm-type.cpp:1141-1147](), [src/wasm-type.cpp:762-810](), [src/wasm-type.cpp:813-857]()

## TypeBuilder API

The `TypeBuilder` class is the primary interface for creating new types, especially recursive ones. It allows for creating "temporary" types that can refer to each other before being finalized ("built").

```mermaid
flowchart TD
    subgraph "TypeBuilder Lifecycle"
        CreateBuilder["TypeBuilder builder(n)"]
        DefineTypes["Set builder[i] = Struct/Array/Signature"]
        SetSubtypes["builder[i].subTypeOf(builder[j])"]
        CreateRecGroups["builder.createRecGroup(start, length)"]
        Build["builder.build()"]
        Result["Returns vector of finalized HeapTypes"]
        
        CreateBuilder --> DefineTypes
        DefineTypes --> SetSubtypes
        SetSubtypes --> CreateRecGroups
        CreateRecGroups --> Build
        Build --> Result
    end
```

*TypeBuilder Usage Flow*

Sources: [src/wasm-type.h:699-822](), [test/gtest/type-builder.cpp:164-205]()

### Implementation Detail: Canonicalization

When `build()` is called, Binaryen performs a structural comparison and hashing of the recursion groups. If an identical group already exists in the global type store, the existing types are returned to ensure canonicalization.

Sources: [src/wasm-type.cpp:489-613](), [src/wasm-type.cpp:871-891]()

## Analysis and Utilities

### SubTypes Class
The `SubTypes` utility (defined in `ir/subtypes.h`) provides an efficient way to discover all subtypes of a given type within a module.

```mermaid
classDiagram
    class SubTypes {
        +vector~HeapType~ types
        +getImmediateSubTypes(HeapType)
        +getStrictSubTypes(HeapType)
        +getSubTypes(HeapType)
        +getMaxDepths()
    }
    SubTypes --> ModuleUtils: uses collectHeapTypes
```

Sources: [src/ir/subtypes.h:30-102]()

### Unsubtyping Pass
The `Unsubtyping` pass (in `src/passes/Unsubtyping.cpp`) optimizes the type hierarchy by removing subtype relationships that are not strictly required for the module to validate or maintain behavior.

Sources: [src/passes/Unsubtyping.cpp:53-143]()

### Discovery of Subtyping Relationships
The `SubtypingDiscoverer` (in `ir/subtype-exprs.h`) is a visitor-based utility that walks the IR to find where subtyping is required (e.g., `local.set` requires the value to be a subtype of the local's type).

Sources: [src/ir/subtype-exprs.h:97-161]()

---

# Page: Validation

# Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/cost.h](src/ir/cost.h)
- [src/literal.h](src/literal.h)
- [src/pass.h](src/pass.h)
- [src/passes/OptimizeInstructions.cpp](src/passes/OptimizeInstructions.cpp)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)
- [test/gtest/validator.cpp](test/gtest/validator.cpp)
- [test/lit/basic/custom-descriptors.wast](test/lit/basic/custom-descriptors.wast)
- [test/lit/passes/inlining-optimizing.wast](test/lit/passes/inlining-optimizing.wast)
- [test/lit/passes/legalize-js-interface-exported-helpers.wast](test/lit/passes/legalize-js-interface-exported-helpers.wast)
- [test/lit/passes/optimize-instructions-call_ref.wast](test/lit/passes/optimize-instructions-call_ref.wast)
- [test/lit/passes/optimize-instructions-gc-iit.wast](test/lit/passes/optimize-instructions-gc-iit.wast)
- [test/lit/passes/optimize-instructions-gc-tnh.wast](test/lit/passes/optimize-instructions-gc-tnh.wast)
- [test/lit/passes/optimize-instructions-gc.wast](test/lit/passes/optimize-instructions-gc.wast)
- [test/lit/passes/optimize-instructions-global-effects-idempotent.wast](test/lit/passes/optimize-instructions-global-effects-idempotent.wast)
- [test/lit/passes/optimize-instructions-mvp.wast](test/lit/passes/optimize-instructions-mvp.wast)
- [test/lit/passes/optimize-instructions_branch-hints-fold.wast](test/lit/passes/optimize-instructions_branch-hints-fold.wast)
- [test/lit/passes/optimize-instructions_idempotent.wast](test/lit/passes/optimize-instructions_idempotent.wast)

</details>



The Validation system in Binaryen ensures that WebAssembly modules conform to the WebAssembly specification. It acts as a critical quality gate that verifies the structural integrity, type correctness, and semantic validity of WebAssembly modules before they are optimized, transformed, or compiled to their final form.

## WasmValidator Class

The core component of Binaryen's validation system is the `WasmValidator` class defined in `wasm-validator.h`. This class provides methods to validate entire modules or individual functions. Internally, the implementation in `wasm-validator.cpp` utilizes a helper struct `ValidationInfo` to coordinate validation, especially during parallel execution.

```mermaid
graph TD
    subgraph "WasmValidator"
        ValidateModule["validate(Module&, Flags)"]
        ValidateFunction["validate(Function*, Module&, Flags)"]
        
        subgraph "Validation Flags"
            MinimalFlag["Minimal = 0"]
            WebFlag["Web = 1 << 0"]
            GloballyFlag["Globally = 1 << 1"]
            QuietFlag["Quiet = 1 << 2"]
            ClosedWorldFlag["ClosedWorld = 1 << 3"]
        end
    end

    ValidateModule --> MinimalFlag
    ValidateModule --> WebFlag
    ValidateModule --> GloballyFlag
    ValidateModule --> QuietFlag
    ValidateModule --> ClosedWorldFlag
    ValidateFunction --> MinimalFlag
    ValidateFunction --> WebFlag
    ValidateFunction --> GloballyFlag
    ValidateFunction --> QuietFlag
    ValidateFunction --> ClosedWorldFlag
```

Sources: [src/wasm-validator.h:51-67](), [src/wasm-validator.cpp:76-91]()

The `WasmValidator` class exposes several public methods for validating WebAssembly modules:

```cpp
// Validate an entire module
bool validate(Module& module, Flags flags = Globally);
bool validate(Module& module, const PassOptions& options);

// Validate a specific function
bool validate(Function* func, Module& module, Flags flags = Globally);
```

### Validation Flags

The validator supports several flags that control validation behavior:

| Flag | Description |
|------|-------------|
| `Minimal` | Base validation without additional checks |
| `Web` | Validates for web platform compatibility (no i64 in imports/exports) |
| `Globally` | Validates global module correctness rather than just function internals |
| `Quiet` | Reduces verbosity of error messages |
| `ClosedWorld` | Validates in a closed-world context where all code is known |

Sources: [src/wasm-validator.h:52-59]()

## Validation in the Binaryen Architecture

The validator plays a central role in the Binaryen architecture, providing verification at various points in the WebAssembly processing pipeline. It bridges the gap between the raw IR and a verified, specification-compliant module.

```mermaid
graph TD
    subgraph "Input Processing"
        WasmBinary["WebAssembly Binary (.wasm)"]
        Reader["WasmBinaryReader (wasm-binary.h)"]
        IR["Module (wasm.h)"]
    end

    subgraph "Validation System"
        Validator["WasmValidator (wasm-validator.cpp)"]
        Info["ValidationInfo"]
        Checks["shouldBeSubType\nshouldBeEqual\nshouldBeIntOrUnreachable"]
    end

    subgraph "Optimization Framework"
        PassRunner["PassRunner (pass.h)"]
        OptPasses["Optimization Passes"]
    end

    WasmBinary --> Reader
    Reader --> IR
    
    IR --> Validator
    Validator --> Info
    Info --> Checks
    
    PassRunner -->|"Pre/Post Validation"| Validator
    IR --> PassRunner
    PassRunner --> OptPasses
    OptPasses --> IR
```

Sources: [src/wasm-validator.h:39-48](), [src/wasm-validator.cpp:139-230](), [src/pass.h:102-112](), [src/pass.h:275-398]()

## Implementation and GC Type Validation

Validation of modern WebAssembly features, such as Garbage Collection (GC), requires sophisticated subtyping checks. The `ValidationInfo` struct provides specialized methods like `shouldBeSubType` to ensure that types at junction points (like `br` or `call`) are compatible.

### Key Validation Functions in `wasm-validator.cpp`

*   **`shouldBeSubType(Type left, Type right, ...)`**: Ensures that the `left` type is a valid subtype of `right`. This is essential for GC types where class hierarchies exist [src/wasm-validator.cpp:220-230]().
*   **`shouldBeEqual(S left, S right, ...)`**: A generic equality check used for validating block signatures or function parameters [src/wasm-validator.cpp:165-174]().
*   **`fail(S text, T curr, Function* func)`**: The central error reporting mechanism. It records the failure in a thread-safe manner using a `std::mutex` and an `outputs` map to ensure deterministic error logs [src/wasm-validator.cpp:106-115]().

Sources: [src/wasm-validator.cpp:88-101](), [src/wasm-validator.cpp:219-230]()

## Integration with Pass System

The validation system is tightly integrated with Binaryen's optimization framework through the `PassOptions` and `PassRunner` classes. This integration ensures that module validity is maintained throughout the optimization process.

### PassOptions Configuration

The `PassOptions` class contains validation-related settings:

```cpp
// Whether to run the validator to check for errors
bool validate = true;

// When validating validate globally and not just locally
bool validateGlobally = true;
```

Sources: [src/pass.h:107-110]()

### Pass Runner Validation

The `PassRunner` class uses the validation options to determine when and how to validate modules:

1.  **Pre-validation**: Checking the module before any transformation starts.
2.  **Post-validation**: Verifying that an optimization pass did not violate Wasm semantics.

Sources: [src/pass.h:348-353](), [src/pass.h:275-398]()

## Usage in Binaryen Tools

Validation is used extensively in Binaryen's command-line tools:

### wasm-opt

The `wasm-opt` tool validates modules both before and after optimization. If validation fails, it triggers `exitOnInvalidWasm` to prevent emitting broken binaries.

```cpp
// Pre-optimization validation
if (options.passOptions.validate) {
  if (!WasmValidator().validate(wasm, options.passOptions)) {
    exitOnInvalidWasm("error validating input");
  }
}
```

Sources: [src/tools/wasm-opt.cpp:308-312](), [src/tools/wasm-opt.cpp:371-377]()

### wasm-as

The `wasm-as` tool uses validation to verify that assembled WebAssembly modules are valid before they are written to disk.

```cpp
if (options.extra["validate"] != "none") {
  if (!wasm::WasmValidator().validate(
        wasm,
        WasmValidator::Globally |
          (options.extra["validate"] == "web" ? WasmValidator::Web : 0))) {
    Fatal() << "Error: input module is not valid.\n";
  }
}
```

Sources: [src/tools/wasm-as.cpp:123-128]()

## Validation Process Details

The validation process performs a comprehensive set of checks on WebAssembly modules:

```mermaid
graph TD
    subgraph "Module-Level Validation"
        ModuleStructure["Module Structure"]
        TypeValidation["Type Definitions"]
        ImportValidation["Import Declarations"]
        GlobalValidation["Global Declarations"]
        ExportValidation["Export Declarations"]
        ElementSegments["Element Segments"]
    end

    subgraph "Function-Level Validation"
        TypeChecking["Type Checking (shouldBeSubType)"]
        ControlFlow["Control Flow (Break Targets)"]
        StackValidity["Stack Balance (Stack IR)"]
    end

    subgraph "Internal Mechanics"
        ValInfo["ValidationInfo (wasm-validator.cpp)"]
        Mutex["std::mutex (Thread Safety)"]
    end

    ValInfo --> Mutex
    ValInfo --> TypeChecking
    ValInfo --> ControlFlow
    ModuleStructure --> TypeValidation
    ModuleStructure --> ImportValidation
```

Sources: [src/wasm-validator.cpp:76-115](), [src/wasm-validator.cpp:219-230](), [src/wasm-validator.h:20-37]()

## Conclusion

The validation system in Binaryen is a critical component that ensures WebAssembly modules remain valid throughout the compilation and optimization process. By providing a thread-safe, comprehensive check of IR semantics—including complex GC subtyping and stack balance—Binaryen provides strong guarantees about the correctness of the generated WebAssembly code.

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [src/pass.h](src/pass.h)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/OptimizeInstructions.cpp](src/passes/OptimizeInstructions.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [test/gtest/validator.cpp](test/gtest/validator.cpp)
- [test/lit/basic/custom-descriptors.wast](test/lit/basic/custom-descriptors.wast)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/lit/passes/inlining-optimizing.wast](test/lit/passes/inlining-optimizing.wast)
- [test/lit/passes/legalize-js-interface-exported-helpers.wast](test/lit/passes/legalize-js-interface-exported-helpers.wast)
- [test/lit/passes/optimize-instructions-call_ref.wast](test/lit/passes/optimize-instructions-call_ref.wast)
- [test/lit/passes/optimize-instructions-gc-iit.wast](test/lit/passes/optimize-instructions-gc-iit.wast)
- [test/lit/passes/optimize-instructions-gc-tnh.wast](test/lit/passes/optimize-instructions-gc-tnh.wast)
- [test/lit/passes/optimize-instructions-gc.wast](test/lit/passes/optimize-instructions-gc.wast)
- [test/lit/passes/optimize-instructions-global-effects-idempotent.wast](test/lit/passes/optimize-instructions-global-effects-idempotent.wast)
- [test/lit/passes/optimize-instructions-mvp.wast](test/lit/passes/optimize-instructions-mvp.wast)
- [test/lit/passes/optimize-instructions_branch-hints-fold.wast](test/lit/passes/optimize-instructions_branch-hints-fold.wast)
- [test/lit/passes/optimize-instructions_idempotent.wast](test/lit/passes/optimize-instructions_idempotent.wast)

</details>



The Binaryen Optimization Framework is the engine that powers Binaryen's code transformation capabilities. This page describes the architecture and key components of the optimization pipeline, including how passes are registered, executed, and how they traverse and transform WebAssembly modules.

## Core Architecture

The optimization framework is built around the concept of "passes" - individual transformations that operate on WebAssembly modules. These passes can be run individually or in sequences to optimize code for size, speed, or to implement specific transformations.

### Code-to-System Mapping: Pass Execution Flow

The following diagram bridges the gap between the logical optimization flow and the specific C++ classes that implement it.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Registry["Central Registry"]
        Runner["Execution Engine"]
        Logic["Transformation Logic"]
        Traversal["AST Traversal"]
    end

    subgraph "Code Entity Space"
        PassRegistry["PassRegistry\n[src/pass.h]"]
        PassRunner["PassRunner\n[src/pass.h]"]
        Pass["Pass / WalkerPass\n[src/pass.h]"]
        Walker["PostWalker / Visitor\n[src/wasm-traversal.h]"]
    end

    Registry --- PassRegistry
    Runner --- PassRunner
    Logic --- Pass
    Traversal --- Walker

    PassRegistry -->|creates| Pass
    PassRunner -->|manages| Pass
    Pass -->|inherits/uses| Walker
    PassRunner -->|executes on| Module["Module [src/wasm.h]"]
```
Sources: [src/pass.h:34-65](), [src/pass.h:275-300](), [src/wasm-traversal.h:39-120]()

## PassRegistry and Runner

The `PassRegistry` is a singleton that maintains a catalog of all available optimization passes. It allows passes to be looked up by name and instantiated. The `PassRunner` is the primary interface for executing these passes on a `Module`.

For details, see [Pass Registry and Runner](#3.1).

### Optimization Pipeline Management

The `PassRunner` handles the lifecycle of a pass, including optional validation via `WasmValidator` after each transformation to ensure the IR remains sound.

```mermaid
sequenceDiagram
    participant Runner as PassRunner
    participant Pass as Pass Instance
    participant Val as WasmValidator
    
    Note over Runner: addDefaultOptimizationPasses()
    Runner->>Pass: run(Module*)
    activate Pass
    Note right of Pass: Transformation Logic
    Pass-->>Runner: done
    deactivate Pass
    
    rect rgb(240, 240, 240)
    Note over Runner: If PassOptions.validate is true
    Runner->>Val: validate(Module*)
    Val-->>Runner: status
    end
```
Sources: [src/pass.h:331-350](), [src/passes/pass.cpp:608-650](), [src/wasm-validator.h:51-67]()

## Instruction Optimization

Binaryen performs extensive peephole and instruction-level optimizations. The `OptimizeInstructions` pass combines multiple logic rules to simplify code, such as normalizing `x + (-C)` to `x - C`.

For details, see [Instruction Optimization](#3.2).

| Pass Name | Description | File |
| :--- | :--- | :--- |
| `optimize-instructions` | Peephole optimizations and instruction combinations | [src/passes/OptimizeInstructions.cpp:221-223]() |
| `precompute` | Constant folding and expression simplification | [src/passes/Precompute.cpp]() |
| `vacuum` | Removes obviously unnecessary code | [src/passes/Vacuum.cpp]() |

Sources: [src/passes/OptimizeInstructions.cpp:169-202](), [src/passes/pass.cpp:114-118]()

## Control Flow Optimization

Control flow optimizations target the structure of the WebAssembly code, such as merging adjacent blocks or removing unused branches. These passes often rely on `ControlFlowWalker` to track the nesting of blocks and loops.

For details, see [Control Flow Optimization](#3.3).

Sources: [src/wasm-traversal.h:470-485](), [src/passes/pass.cpp:144-145]()

## Constant Propagation and Value Analysis

Binaryen includes advanced data-flow analyses. The Grand Unified Flow Analysis (GUFA) provides a powerful framework for tracking values across the entire module, enabling more aggressive optimizations than local analysis.

For details, see [Constant Propagation and Value Analysis](#3.4).

Sources: [src/passes/pass.cpp:150-151](), [src/passes/CMakeLists.txt:49-49]()

## Type-Based Optimizations

With the advent of WebAssembly GC, Binaryen has introduced a suite of type-based optimizations. These passes refine function signatures, merge equivalent types, and optimize heap operations into local ones.

For details, see [Type-Based Optimizations](#3.5).

| Pass Name | Description |
| :--- | :--- |
| `abstract-type-refining` | Refines and merges abstract types |
| `global-type-optimization` | Optimizes GC types across the module |
| `heap2local` | Moves heap allocations to locals where possible |

Sources: [src/passes/pass.cpp:109-111](), [src/passes/pass.cpp:211-213]()

## Asyncify Transformation

The Asyncify pass is a unique transformation that allows synchronous WebAssembly code to be paused and resumed. It achieves this by instrumenting the code to save and restore the execution stack.

For details, see [Asyncify Transformation](#3.6).

Sources: [src/passes/pass.cpp:96-98](), [src/passes/Asyncify.cpp]()

## Fuzzing and Quality Assurance

To ensure the correctness of the optimization framework, Binaryen employs a differential fuzzing system. The `fuzz_opt.py` script generates random WebAssembly modules and compares the execution results before and after optimization.

```mermaid
flowchart LR
    Generator["TranslateToFuzz\n[src/tools/wasm-opt.cpp]"] --> Input["Random Wasm"]
    Input --> Before["Interpreter (Before)"]
    Input --> Opt["PassRunner (Optimizations)"]
    Opt --> Output["Optimized Wasm"]
    Output --> After["Interpreter (After)"]
    Before --> Comp["Comparison"]
    After --> Comp
    Comp -->|Mismatch| Bug["Bug Found"]
```
Sources: [scripts/fuzz_opt.py:106-110](), [src/tools/wasm-opt.cpp:174-180]()

---

# Page: Pass Registry and Runner

# Pass Registry and Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [src/analysis/CMakeLists.txt](src/analysis/CMakeLists.txt)
- [src/asmjs/CMakeLists.txt](src/asmjs/CMakeLists.txt)
- [src/cfg/CMakeLists.txt](src/cfg/CMakeLists.txt)
- [src/emscripten-optimizer/CMakeLists.txt](src/emscripten-optimizer/CMakeLists.txt)
- [src/interpreter/CMakeLists.txt](src/interpreter/CMakeLists.txt)
- [src/ir/CMakeLists.txt](src/ir/CMakeLists.txt)
- [src/pass.h](src/pass.h)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/support/CMakeLists.txt](src/support/CMakeLists.txt)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [src/wasm/CMakeLists.txt](src/wasm/CMakeLists.txt)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)

</details>



## Purpose and Scope

This document details the Pass Registry and Runner system in Binaryen, which forms the core of the optimization framework. The Pass Registry is responsible for maintaining a collection of all available transformation and optimization passes, while the Pass Runner executes these passes on WebAssembly modules. Together, they provide the infrastructure for optimizing and transforming WebAssembly code.

For information about specific optimization passes, see [Optimization Framework](#3) and its child pages.

## System Overview

```mermaid
graph TD
    subgraph "Pass Registry Space"
        PR["PassRegistry"] -- "registers" --> PI["PassInfo"]
        PI -- "stores" --> Creator["Pass Creator Functions (e.g., createDAEPass)"]
    end
    
    subgraph "Pass Runner Space"
        Runner["PassRunner"] -- "instantiates via" --> PR
        Runner -- "manages lifecycle of" --> Passes["Pass Instances"]
        Runner -- "applies to" --> Module["wasm::Module"]
    end
    
    subgraph "Implementation Space"
        WalkerPass["WalkerPass&lt;WalkerType&gt;"] -- "traverses" --> WasmIR["Expression IR"]
        CustomPass["Pass::run()"] -- "transforms" --> WasmIR
    end
    
    Module -- "contains" --> WasmIR
    Passes -- "optimize" --> Module
```

Sources: [src/pass.h:34-65](), [src/passes/pass.cpp:36-50](), [src/wasm-traversal.h:119-140]()

## Pass Registry

The `PassRegistry` is a singleton class that maintains a registry of all available passes in Binaryen. It allows for passes to be created by name and provides methods to query information about registered passes.

### Registry Structure

```mermaid
classDiagram
    class PassRegistry {
        -std::map~string, PassInfo~ passInfos
        +static PassRegistry* get()
        +registerPass(char* name, char* description, Creator create)
        +registerTestPass(char* name, char* description, Creator create)
        +createPass(string name)
        +getRegisteredNames()
        +containsPass(string name)
        +getPassDescription(string name)
        +isPassHidden(string name)
    }
    
    class PassInfo {
        +string description
        +Creator create
        +bool hidden
    }
    
    PassRegistry -- PassInfo : manages
```

Sources: [src/pass.h:34-65](), [src/passes/pass.cpp:36-88]()

### Pass Registration

The Pass Registry is implemented as a singleton, with a global static instance accessible via the `get()` method [src/passes/pass.cpp:42](). Passes are registered using the `registerPass` method [src/passes/pass.cpp:44-49](), which maps a name to a `PassInfo` struct containing:
- A description of the pass.
- A creator function (`Creator`) to instantiate the pass [src/pass.h:39]().
- A flag indicating if the pass is hidden (used for internal test passes) [src/pass.h:59]().

The system provides `registerTestPass` for internal testing purposes, which marks passes as hidden so they do not appear in `--help` output [src/passes/pass.cpp:51-56]().

### Pass Creation

When a pass needs to be instantiated, the `createPass` method locates the appropriate creator function by name and uses it to create a new pass instance [src/passes/pass.cpp:58-66]():

```cpp
std::unique_ptr<Pass> PassRegistry::createPass(std::string name) {
  if (passInfos.find(name) == passInfos.end()) {
    Fatal() << "Could not find pass: " << name << "\n";
  }
  std::unique_ptr<Pass> ret;
  ret.reset(passInfos[name].create());
  ret->name = name;
  return ret;
}
```

Sources: [src/passes/pass.cpp:58-66](), [src/pass.h:47]()

## Pass Runner

The `PassRunner` is responsible for executing passes on a WebAssembly module. It maintains a list of passes to run and provides methods to add and execute them.

### Runner Structure

```mermaid
classDiagram
    class PassRunner {
        +Module* wasm
        +MixedArena* allocator
        +vector~unique_ptr~Pass~~ passes
        +PassOptions options
        +addDefaultOptimizationPasses()
        +add(string passName)
        +run()
        +runOnFunction(Function* func)
    }
    
    class Pass {
        +string name
        +virtual run(Module* module)*
        +virtual runOnFunction(Module* module, Function* func)*
        +virtual isFunctionParallel() bool
        +virtual create() unique_ptr~Pass~
    }
    
    class WalkerPass~WalkerType~ {
        +run(Module* module)
        +runOnFunction(Module* module, Function* func)
    }
    
    PassRunner "1" *-- "*" Pass : contains
    Pass <|-- WalkerPass : extends
```

Sources: [src/pass.h:275-398](), [src/pass.h:403-501](), [src/wasm-traversal.h:338-369]()

### Pass Execution Lifecycle

The `PassRunner` executes passes in the following steps:

1.  **Addition**: Passes are added to the runner via `add<T>()` or by name using `add(std::string passName)` [src/pass.h:298-313]().
2.  **Execution**: The `run()` method is called to execute all passes in sequence [src/pass.h:323]().
3.  **Function Parallelism**: If a pass returns `true` for `isFunctionParallel()`, the runner can execute it across all functions in the module in parallel using a thread pool [src/pass.h:425-427]().
4.  **Validation**: After each pass, if `options.validate` is true, the `WasmValidator` is invoked to ensure IR integrity [src/pass.h:143](), [src/wasm-validator.h:51-67]().

Sources: [src/pass.h:323-334](), [src/pass.h:425-427](), [src/wasm-validator.h:61-63]()

### Default Optimization Pipelines

`PassRunner` provides predefined sequences of passes via `addDefaultOptimizationPasses()` [src/pass.h:336](). This includes:
-   **Pre-passes**: Global analyses like `GenerateGlobalEffects` [src/passes/passes.h:61]().
-   **Function-level passes**: Core optimizations like `SimplifyLocals`, `Vacuum`, and `OptimizeInstructions` [src/passes/passes.h:114-165]().
-   **Post-passes**: Cleanup passes like `RemoveUnusedModuleElements` [src/passes/passes.h:145]().

Sources: [src/pass.h:336-340](), [src/passes/pass.cpp:608-702]()

## Pass Implementation Infrastructure

### Base Pass Class

All passes derive from the `Pass` base class [src/pass.h:403](). 
-   `run(Module* module)`: Entry point for module-wide passes.
-   `runOnFunction(Module* module, Function* function)`: Entry point for passes targeting individual functions.
-   `isFunctionParallel()`: Must be overridden to return `true` if the pass can safely run on multiple functions simultaneously [src/pass.h:425]().

### WalkerPass Infrastructure

Most transformation passes utilize the `WalkerPass` template [src/wasm-traversal.h:338](). This bridges the Pass infrastructure with the `Walker` system, which handles the complexities of traversing the nested `Expression` AST.

Common walker types used with `WalkerPass`:
-   `PostWalker`: Visits children before the parent node [src/wasm-traversal.h:377]().
-   `ExpressionStackWalker`: Maintains a stack of parent expressions during traversal [src/wasm-traversal.h:453]().

Sources: [src/wasm-traversal.h:338-369](), [src/wasm-traversal.h:377-448](), [src/wasm-traversal.h:453-511]()

## Pass Options and Configuration

The `PassOptions` struct configures the behavior of the `PassRunner` and individual passes [src/pass.h:137]().

| Option | Description |
| :--- | :--- |
| `optimizeLevel` | 0-4, corresponding to `-O0` through `-O4` [src/pass.h:147](). |
| `shrinkLevel` | 0-2, corresponding to `-O0`, `-Os`, and `-Oz` [src/pass.h:149](). |
| `debug` | Enables extra validation and timing checks [src/pass.h:141](). |
| `validate` | Whether to run the `WasmValidator` after each pass [src/pass.h:143](). |
| `closedWorld` | Assumption that the module is not inspected externally, enabling aggressive GC optimization [src/pass.h:135](). |

Sources: [src/pass.h:137-185](), [src/tools/optimization-options.h:104-177]()

## Global Pass Registration

All standard Binaryen passes are registered in `PassRegistry::registerPasses()` [src/passes/pass.cpp:92](). This method acts as the central link between the command-line pass names (e.g., `"dce"`) and the internal creator functions (e.g., `createDeadCodeEliminationPass`).

```cpp
void PassRegistry::registerPasses() {
  registerPass("alignment-lowering",
               "lower unaligned loads and stores to smaller aligned ones",
               createAlignmentLoweringPass);
  registerPass("asyncify",
               "async/await style transform, allowing pausing and resuming",
               createAsyncifyPass);
  registerPass("dce", "removes unreachable code", createDeadCodeEliminationPass);
  // ...
}
```

Sources: [src/passes/pass.cpp:92-599](), [src/passes/passes.h:24-196]()

## Tool Integration (wasm-opt)

The `wasm-opt` tool uses `OptimizationOptions` to parse command-line arguments and populate the `PassRunner` [src/tools/optimization-options.h:28]().

```mermaid
sequenceDiagram
    participant CLI as wasm-opt CLI
    participant Opts as OptimizationOptions
    participant Registry as PassRegistry
    participant Runner as PassRunner
    
    CLI->>Opts: parse("-O3 --dce")
    Opts->>Registry: getRegisteredNames()
    CLI->>Runner: addDefaultOptimizationPasses()
    CLI->>Runner: add("dce")
    CLI->>Runner: run()
    Runner->>Registry: createPass("dce")
    Registry-->>Runner: unique_ptr~DeadCodeEliminationPass~
```

Sources: [src/tools/wasm-opt.cpp:76-114](), [src/tools/optimization-options.h:28-88](), [src/passes/pass.cpp:58-66]()

---

# Page: Instruction Optimization

# Instruction Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/literal-utils.h](src/ir/literal-utils.h)
- [src/ir/local-utils.h](src/ir/local-utils.h)
- [src/ir/properties.cpp](src/ir/properties.cpp)
- [src/ir/properties.h](src/ir/properties.h)
- [src/passes/CodeFolding.cpp](src/passes/CodeFolding.cpp)
- [src/passes/CodePushing.cpp](src/passes/CodePushing.cpp)
- [src/passes/DeadCodeElimination.cpp](src/passes/DeadCodeElimination.cpp)
- [src/passes/LocalCSE.cpp](src/passes/LocalCSE.cpp)
- [src/passes/OptimizeInstructions.cpp](src/passes/OptimizeInstructions.cpp)
- [src/passes/Precompute.cpp](src/passes/Precompute.cpp)
- [src/passes/Vacuum.cpp](src/passes/Vacuum.cpp)
- [test/gtest/validator.cpp](test/gtest/validator.cpp)
- [test/lit/basic/custom-descriptors.wast](test/lit/basic/custom-descriptors.wast)
- [test/lit/basic/extra-branch-values.wast](test/lit/basic/extra-branch-values.wast)
- [test/lit/exec/strings.wast](test/lit/exec/strings.wast)
- [test/lit/passes/code-folding.wast](test/lit/passes/code-folding.wast)
- [test/lit/passes/code-pushing-atomics.wast](test/lit/passes/code-pushing-atomics.wast)
- [test/lit/passes/code-pushing_into_if.wast](test/lit/passes/code-pushing_into_if.wast)
- [test/lit/passes/code-pushing_tnh.wast](test/lit/passes/code-pushing_tnh.wast)
- [test/lit/passes/inlining-optimizing.wast](test/lit/passes/inlining-optimizing.wast)
- [test/lit/passes/inlining-optimizing_optimize-level=3.wast](test/lit/passes/inlining-optimizing_optimize-level=3.wast)
- [test/lit/passes/inlining_tnh.wat](test/lit/passes/inlining_tnh.wat)
- [test/lit/passes/legalize-js-interface-exported-helpers.wast](test/lit/passes/legalize-js-interface-exported-helpers.wast)
- [test/lit/passes/local-cse.wast](test/lit/passes/local-cse.wast)
- [test/lit/passes/local-cse_all-features.wast](test/lit/passes/local-cse_all-features.wast)
- [test/lit/passes/optimize-instructions-call_ref.wast](test/lit/passes/optimize-instructions-call_ref.wast)
- [test/lit/passes/optimize-instructions-gc-iit.wast](test/lit/passes/optimize-instructions-gc-iit.wast)
- [test/lit/passes/optimize-instructions-gc-tnh.wast](test/lit/passes/optimize-instructions-gc-tnh.wast)
- [test/lit/passes/optimize-instructions-gc.wast](test/lit/passes/optimize-instructions-gc.wast)
- [test/lit/passes/optimize-instructions-global-effects-idempotent.wast](test/lit/passes/optimize-instructions-global-effects-idempotent.wast)
- [test/lit/passes/optimize-instructions-mvp.wast](test/lit/passes/optimize-instructions-mvp.wast)
- [test/lit/passes/optimize-instructions_branch-hints-fold.wast](test/lit/passes/optimize-instructions_branch-hints-fold.wast)
- [test/lit/passes/optimize-instructions_idempotent.wast](test/lit/passes/optimize-instructions_idempotent.wast)
- [test/lit/passes/precompute-gc.wast](test/lit/passes/precompute-gc.wast)
- [test/lit/passes/precompute-strings.wast](test/lit/passes/precompute-strings.wast)
- [test/lit/passes/vacuum-gc.wast](test/lit/passes/vacuum-gc.wast)
- [test/lit/passes/vacuum-tnh-mvp.wast](test/lit/passes/vacuum-tnh-mvp.wast)
- [test/lit/passes/vacuum-tnh.wast](test/lit/passes/vacuum-tnh.wast)
- [test/lit/string.as_wtf16.wast](test/lit/string.as_wtf16.wast)
- [test/passes/Oz_fuzz-exec_all-features.txt](test/passes/Oz_fuzz-exec_all-features.txt)
- [test/passes/Oz_fuzz-exec_all-features.wast](test/passes/Oz_fuzz-exec_all-features.wast)
- [test/passes/remove-unused-names_code-folding.txt](test/passes/remove-unused-names_code-folding.txt)
- [test/passes/remove-unused-names_code-folding.wast](test/passes/remove-unused-names_code-folding.wast)
- [test/stacky.wasm.fromBinary](test/stacky.wasm.fromBinary)
- [test/wasm2js/br_table_to_loop.2asm.js.opt](test/wasm2js/br_table_to_loop.2asm.js.opt)
- [test/wasm2js/br_table_to_loop.wast](test/wasm2js/br_table_to_loop.wast)

</details>



This document describes Binaryen's instruction optimization system, which focuses on optimizing individual WebAssembly instructions and small instruction combinations. Unlike higher-level passes that operate on function scope (see [Control Flow Optimization](#3.3)), instruction optimization works at a more granular level to simplify and improve efficiency of WebAssembly code.

## Overview of the Instruction Optimizer

The instruction optimizer is implemented as a post-walker pass that traverses the WebAssembly IR and applies targeted optimizations to specific instruction patterns. Its primary goal is to replace inefficient instruction sequences with more optimal ones while preserving semantics.

```mermaid
flowchart TD
    subgraph "Optimization Pipeline"
        direction LR
        PassRunner["PassRunner"] --> RegisterPass["Register OptimizeInstructions"]
        RegisterPass --> ExecutePass["Execute pass on module"]
    end
    
    subgraph "OptimizeInstructions Pass"
        direction TB
        Walker["PostWalker"] --> Visit["Visit expressions"]
        Visit --> Match["Pattern matching"]
        Match --> Replace["Replace with optimized instructions"]
    end
    
    ExecutePass --> Walker
```

The optimizer works by:
1. Walking each expression in post-order (children before parents) via `PostWalker`.
2. Applying pattern matching using the `Match` API to identify optimization opportunities.
3. Replacing matched patterns with more efficient instruction sequences using `replaceCurrent`.
4. Recursively optimizing newly created instructions when possible.

Sources: [src/passes/OptimizeInstructions.cpp:221-257](), [src/passes/OptimizeInstructions.cpp:266-292]()

## Key Components

### Main Pass Class

The core of instruction optimization is the `OptimizeInstructions` class, which inherits from `WalkerPass<PostWalker<OptimizeInstructions>>`. This structure follows the visitor pattern, with specialized methods to handle different instruction types.

```mermaid
classDiagram
    class WalkerPass {
        +doWalkFunction()
    }
    class PostWalker {
        +walk()
        +visitBinary()
        +visitUnary()
        +visitBlock()
        +etc...
    }
    class OptimizeInstructions {
        -PassOptions passOptions
        -std::vector~LocalInfo~ localInfo
        +visitBinary(Binary* curr)
        +visitUnary(Unary* curr)
        +replaceCurrent(Expression* rep)
        -optimizeRelational()
        -optimizeWithConstantOnRight()
    }
    
    WalkerPass <|-- OptimizeInstructions
    PostWalker <|-- OptimizeInstructions
```

The optimizer provides specialized visitor methods for different WebAssembly instruction types:
- `visitBinary`: Handles binary operations like add, multiply, compare.
- `visitUnary`: Handles unary operations like eqz, abs, neg.
- `visitLocalSet`: Uses `LocalScanner` to gather bit-width information for better optimization.

Sources: [src/passes/OptimizeInstructions.cpp:89-154](), [src/passes/OptimizeInstructions.cpp:221-257]()

### Pattern Matching System

Binaryen uses a template-based pattern matching system (defined in `ir/match.h`) that allows clear, declarative definitions of instruction patterns.

```mermaid
flowchart LR
    subgraph "Pattern Matching System"
        direction TB
        Code["WebAssembly IR"] --> Matcher["Match::matches()"]
        Matcher --> Patterns["Pattern definitions (e.g., binary, unary, ival)"]
        Patterns --> Actions["Transformation actions"]
        Actions --> Optimized["replaceCurrent()"]
    end
```

For example, `FinalOptimizer` uses these patterns to normalize additions of negative constants into subtractions:

```cpp
Const* c;
if (matches(curr, binary(Add, any(), ival(&c)))) {
  if (c->value.isNegative()) {
    c->value = c->value.neg();
    curr->op = Abstract::getBinary(c->type, Sub);
  }
}
```

Sources: [src/passes/OptimizeInstructions.cpp:158-203](), [src/ir/properties.h:167-175]()

## Constant Folding and Precompute

The `Precompute` pass performs compile-time evaluation of expressions. It replaces code with computed constants using the `wasm-interpreter.h` infrastructure.

### PrecomputingExpressionRunner
This class inherits from `ConstantExpressionRunner`. It handles:
- **Local Propagation**: Tracking values across `local.set` and `local.get` using `GetValues`.
- **GC Data**: Tracking `struct.new` and `array.new` allocations in `HeapValues` to allow precomputing field accesses (`struct.get`) when fields are immutable.
- **Side Effects**: Using `FlagValues::PRESERVE_SIDEEFFECTS` to ensure that if an expression is replaced by a constant, any nested side effects (like a `call` inside an `add`) are preserved via a `block`.

Sources: [src/passes/Precompute.cpp:94-128](), [src/passes/Precompute.cpp:142-177]()

## Vacuum and Dead Code Elimination

These passes remove unneeded or unreachable code to reduce binary size and improve execution speed.

### Vacuum
`Vacuum` removes code that has no effect on the program state.
- **Side Effect Analysis**: Uses `EffectAnalyzer` to check if an expression or its children have unremovable side effects.
- **Trap Assumption**: If `PassOptions::trapsNeverHappen` is set, it can remove code on paths that must reach a trap (e.g., code before an `unreachable` in a `block`).
- **Unused Results**: Replaces expressions whose results are dropped with their children that have side effects.

Sources: [src/passes/Vacuum.cpp:37-143](), [src/passes/Vacuum.cpp:180-195]()

### Dead Code Elimination (DCE)
`DeadCodeElimination` focuses on control flow reachability.
- **Type Propagation**: Uses `TypeUpdater` to maintain IR validity when removing branches.
- **Unreachable Folding**: If a child of an operation (like `i32.add`) is `unreachable`, the entire operation is replaced by a `block` containing the children leading up to the unreachable one.

Sources: [src/passes/DeadCodeElimination.cpp:42-121]()

## Local Optimizations

### LocalCSE (Common Subexpression Elimination)
`LocalCSE` finds identical expression trees within a basic block and saves them to a local to avoid recomputation.
- **Hashing**: Uses `HashedExpression` to quickly identify potential matches.
- **Effect Checking**: Uses a `Checker` phase to ensure that no side effects (like a `store`) invalidate a previously computed value (like a `load`) between the original and the repeat.

Sources: [src/passes/LocalCSE.cpp:137-176](), [src/passes/LocalCSE.cpp:181-209]()

## Configuration and Trap Assumptions

Optimization aggressiveness is often controlled by how Binaryen handles potential traps.

| Option | Effect on Instruction Optimization |
|--------|------------------------------------|
| `trapsNeverHappen` | Allows removing redundant `ref.cast` or `ref.as_non_null` even if they might trap, if the value is used in a way that doesn't care about the cast (e.g., `ref.eq`). |
| `ignoreImplicitTraps` | Allows moving code past potentially trapping instructions like loads/stores. |

Sources: [test/lit/passes/optimize-instructions-gc-tnh.wast:2-57](), [src/passes/Vacuum.cpp:180-195]()

## Abstract Operations

The optimizer uses an abstraction layer to handle different numeric types uniformly. `Abstract::getBinary(Type, Op)` maps abstract operations to concrete WebAssembly opcodes.

```mermaid
flowchart LR
    subgraph "Abstract Layer"
        direction TB
        AbsAdd["Abstract::Add"]
        AbsSub["Abstract::Sub"]
    end
    
    subgraph "Concrete Wasm Opcodes"
        direction TB
        I32Add["AddInt32"]
        I64Add["AddInt64"]
        F32Add["AddFloat32"]
        I32Sub["SubInt32"]
    end
    
    AbsAdd --> I32Add
    AbsAdd --> I64Add
    AbsAdd --> F32Add
    AbsSub --> I32Sub
```

Sources: [src/passes/OptimizeInstructions.cpp:178-196](), [src/ir/properties.h:27-58]()

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `OptimizeInstructions` | `src/passes/OptimizeInstructions.cpp` | Primary pattern-matching optimizer. |
| `PrecomputingExpressionRunner` | `src/passes/Precompute.cpp` | Interpreter-based constant folder. |
| `Vacuum` | `src/passes/Vacuum.cpp` | Removes expressions with no side effects whose results are unused. |
| `DeadCodeElimination` | `src/passes/DeadCodeElimination.cpp` | Removes code rendered unreachable by control flow. |
| `LocalCSE` | `src/passes/LocalCSE.cpp` | Reuses identical values within basic blocks via locals. |
| `TypeUpdater` | `src/ir/type-updating.h` | Helper to maintain IR type consistency during removals. |

Sources: [src/passes/OptimizeInstructions.cpp:221-257](), [src/passes/Precompute.cpp:94-128](), [src/passes/Vacuum.cpp:37-46](), [src/passes/DeadCodeElimination.cpp:42-57](), [src/passes/LocalCSE.cpp:137-176]()

---

# Page: Control Flow Optimization

# Control Flow Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cfg/Relooper.cpp](src/cfg/Relooper.cpp)
- [src/cfg/Relooper.h](src/cfg/Relooper.h)
- [src/cfg/cfg-traversal.h](src/cfg/cfg-traversal.h)
- [src/dataflow/graph.h](src/dataflow/graph.h)
- [src/ir/LocalGraph.cpp](src/ir/LocalGraph.cpp)
- [src/ir/gc-type-utils.h](src/ir/gc-type-utils.h)
- [src/ir/local-graph.h](src/ir/local-graph.h)
- [src/ir/return-utils.cpp](src/ir/return-utils.cpp)
- [src/ir/return-utils.h](src/ir/return-utils.h)
- [src/passes/AvoidReinterprets.cpp](src/passes/AvoidReinterprets.cpp)
- [src/passes/CoalesceLocals.cpp](src/passes/CoalesceLocals.cpp)
- [src/passes/DataFlowOpts.cpp](src/passes/DataFlowOpts.cpp)
- [src/passes/Flatten.cpp](src/passes/Flatten.cpp)
- [src/passes/Inlining.cpp](src/passes/Inlining.cpp)
- [src/passes/LoopInvariantCodeMotion.cpp](src/passes/LoopInvariantCodeMotion.cpp)
- [src/passes/MergeBlocks.cpp](src/passes/MergeBlocks.cpp)
- [src/passes/MergeLocals.cpp](src/passes/MergeLocals.cpp)
- [src/passes/OptimizeAddedConstants.cpp](src/passes/OptimizeAddedConstants.cpp)
- [src/passes/ReReloop.cpp](src/passes/ReReloop.cpp)
- [src/passes/RemoveUnusedBrs.cpp](src/passes/RemoveUnusedBrs.cpp)
- [src/passes/SSAify.cpp](src/passes/SSAify.cpp)
- [src/passes/SimplifyLocals.cpp](src/passes/SimplifyLocals.cpp)
- [src/support/result.h](src/support/result.h)
- [src/wasm/wasm-stack-opts.cpp](src/wasm/wasm-stack-opts.cpp)
- [test/gtest/cast-check.cpp](test/gtest/cast-check.cpp)
- [test/gtest/dataflow.cpp](test/gtest/dataflow.cpp)
- [test/gtest/local-graph.cpp](test/gtest/local-graph.cpp)
- [test/lit/cast-to-basic.wast](test/lit/cast-to-basic.wast)
- [test/lit/ctor-eval/return_call.wast](test/lit/ctor-eval/return_call.wast)
- [test/lit/passes/code-folding-eh.wast](test/lit/passes/code-folding-eh.wast)
- [test/lit/passes/code-pushing-eh.wast](test/lit/passes/code-pushing-eh.wast)
- [test/lit/passes/code-pushing-gc.wast](test/lit/passes/code-pushing-gc.wast)
- [test/lit/passes/inlining-unreachable.wast](test/lit/passes/inlining-unreachable.wast)
- [test/lit/passes/inlining_all-features.wast](test/lit/passes/inlining_all-features.wast)
- [test/lit/passes/inlining_enable-tail-call.wast](test/lit/passes/inlining_enable-tail-call.wast)
- [test/lit/passes/inlining_optimize-level=3.wast](test/lit/passes/inlining_optimize-level=3.wast)
- [test/lit/passes/inlining_splitting.wast](test/lit/passes/inlining_splitting.wast)
- [test/lit/passes/inlining_splitting_basics.wast](test/lit/passes/inlining_splitting_basics.wast)
- [test/lit/passes/licm-atomics.wast](test/lit/passes/licm-atomics.wast)
- [test/lit/passes/licm.wast](test/lit/passes/licm.wast)
- [test/lit/passes/merge-blocks.wast](test/lit/passes/merge-blocks.wast)
- [test/lit/passes/merge-blocks_names.wast](test/lit/passes/merge-blocks_names.wast)
- [test/lit/passes/monomorphize-drop.wast](test/lit/passes/monomorphize-drop.wast)
- [test/lit/passes/optimize-stack-ir-multivalue.wast](test/lit/passes/optimize-stack-ir-multivalue.wast)
- [test/lit/passes/precompute-effects.wast](test/lit/passes/precompute-effects.wast)
- [test/lit/passes/remove-unused-brs-eh.wast](test/lit/passes/remove-unused-brs-eh.wast)
- [test/lit/passes/remove-unused-brs-gc.wast](test/lit/passes/remove-unused-brs-gc.wast)
- [test/lit/passes/remove-unused-brs.wast](test/lit/passes/remove-unused-brs.wast)
- [test/lit/passes/rse-eh.wast](test/lit/passes/rse-eh.wast)
- [test/lit/passes/ssa.wast](test/lit/passes/ssa.wast)
- [test/lit/passes/vacuum-eh.wast](test/lit/passes/vacuum-eh.wast)
- [test/passes/merge-blocks.txt](test/passes/merge-blocks.txt)
- [test/passes/merge-blocks.wast](test/passes/merge-blocks.wast)
- [test/passes/remove-unused-names_merge-blocks_all-features.txt](test/passes/remove-unused-names_merge-blocks_all-features.txt)
- [test/passes/remove-unused-names_merge-blocks_all-features.wast](test/passes/remove-unused-names_merge-blocks_all-features.wast)
- [test/passes/rse_all-features.txt](test/passes/rse_all-features.txt)
- [test/passes/rse_all-features.wast](test/passes/rse_all-features.wast)
- [test/passes/simplify-locals.txt](test/passes/simplify-locals.txt)
- [test/passes/simplify-locals.wast](test/passes/simplify-locals.wast)

</details>



Control flow optimization in Binaryen encompasses a suite of transformations designed to eliminate redundant branches, restructure conditionals, and optimize loops. These optimizations aim to produce more compact and efficient WebAssembly code by simplifying the execution path and reducing the overhead of control structures.

## Purpose and Scope

Control flow optimization is primarily handled by the `RemoveUnusedBrs` and `MergeBlocks` passes, which restructure the AST. Complementary passes like `SimplifyLocals` and `CoalesceLocals` optimize the data flow through these structures, while the `Relooper` infrastructure provides a foundational mechanism for generating structured control flow from arbitrary graphs.

## Core Optimization Passes

### RemoveUnusedBrs
The `RemoveUnusedBrs` pass identifies and removes branches that are redundant or can be replaced with more efficient constructs.

- **Branch Elimination**: Removes a `br` if it targets the immediate parent block and execution would naturally flow there anyway [src/passes/RemoveUnusedBrs.cpp:18-19]().
- **If-to-Br_If Conversion**: Converts an `if` containing a `br` into a `br_if` [src/passes/RemoveUnusedBrs.cpp:68-71](). This requires checking that the condition and the branch value can be safely reordered and that moving the value to execute unconditionally is not too expensive [src/passes/RemoveUnusedBrs.cpp:71-87]().
- **Cost Analysis**: Uses `CostAnalyzer` to prevent moving expensive operations (like atomics, throws, or complex casts) from conditional to unconditional execution [src/passes/RemoveUnusedBrs.cpp:95-105]().

```mermaid
graph TD
    "RemoveUnusedBrs::visitAny"["RemoveUnusedBrs::visitAny"] --> "checkRedundantBr"["Check Redundant Branch"]
    "checkRedundantBr" --> "isRedundant"{"Is target parent?"}
    "isRedundant" -- "Yes" --> "ReplaceWithNop"["Replace with Nop/Value"]
    
    "RemoveUnusedBrs::visitIf"["RemoveUnusedBrs::visitIf"] --> "canTurnIfIntoBrIf"["canTurnIfIntoBrIf()"]
    "canTurnIfIntoBrIf" --> "EffectAnalyzer"["EffectAnalyzer (Check Side Effects)"]
    "canTurnIfIntoBrIf" --> "tooCostly"["tooCostlyToRunUnconditionally()"]
```
Sources: [src/passes/RemoveUnusedBrs.cpp:68-134](), [src/passes/RemoveUnusedBrs.cpp:182-195]()

### MergeBlocks
The `MergeBlocks` pass merges nested blocks into their parents and restructures blocks to enable further merging.

- **Block Flattening**: If a block is a child of another block and has no name (or its name is not targeted), its contents are merged into the parent list [src/passes/MergeBlocks.cpp:18-25]().
- **Operand Sinking**: Moves side-effect-free code out of internal blocks to the exterior to allow the internal block to be removed [src/passes/MergeBlocks.cpp:31-41]().
- **Break Value Dropping**: If a block returns a value that is immediately dropped, `ProblemFinder` and `BreakValueDropper` work together to remove the value from all internal `br` instructions targeting that block [src/passes/MergeBlocks.cpp:91-103](), [src/passes/MergeBlocks.cpp:177-185]().

Sources: [src/passes/MergeBlocks.cpp:18-52](), [src/passes/MergeBlocks.cpp:91-112]()

## Local Variable Optimization

Control flow and local variables are tightly coupled. Optimizing how locals are set and accessed often simplifies the control flow graph.

### SimplifyLocals
This pass sinks `local.set` instructions to their corresponding `local.get` sites [src/passes/SimplifyLocals.cpp:20-22]().
- **Structure Optimization**: It can create block and if return values by merging internal `local.set` instructions into a single result value on the outside [src/passes/SimplifyLocals.cpp:39-41]().
- **Teeing**: Allows sinking a local with multiple uses by converting the first use into a `local.tee` [src/passes/SimplifyLocals.cpp:37-38]().

### CoalesceLocals
Similar to register allocation, this pass reduces the total number of locals by merging those with non-overlapping live ranges [src/passes/CoalesceLocals.cpp:18-20]().
- **Liveness Analysis**: Uses `LivenessWalker` to calculate the interference graph between locals [src/passes/CoalesceLocals.cpp:55-56](), [src/passes/CoalesceLocals.cpp:164-180]().
- **Interference Matrix**: Maintains a `sparse_square_matrix` to track which locals cannot be merged [src/passes/CoalesceLocals.cpp:95-102]().

```mermaid
graph LR
    subgraph "Local Optimization Pipeline"
        "SimplifyLocals"["SimplifyLocals (Sink sets)"] --> "SSAify"["SSAify (Optional)"]
        "SSAify" --> "CoalesceLocals"["CoalesceLocals (Merge indices)"]
    end
    "CoalesceLocals" --> "LivenessWalker"["LivenessWalker"]
    "LivenessWalker" --> "InterferenceMatrix"["sparse_square_matrix"]
```
Sources: [src/passes/SimplifyLocals.cpp:17-47](), [src/passes/CoalesceLocals.cpp:18-38](), [src/passes/CoalesceLocals.cpp:119-134]()

## CFG and Relooper Infrastructure

Binaryen provides infrastructure for analyzing and generating control flow that bridges the gap between high-level ASTs and low-level graphs.

### CFG Traversal
The `CFGWalker` class converts the AST into a Control Flow Graph (CFG) during traversal [src/cfg/cfg-traversal.h:18-23]().
- **Basic Blocks**: Represents code as a series of `BasicBlock` objects with `in` and `out` edges [src/cfg/cfg-traversal.h:44-47]().
- **Reachability**: Automatically handles WebAssembly's structured control flow (loops, ifs, try/catch) to build the graph [src/cfg/cfg-traversal.h:69-74]().

### LocalGraph
The `LocalGraph` tool connects `local.set` and `local.get` instructions across the CFG [src/ir/local-graph.h:26-31]().
- **Eager/Lazy**: Supports both a full eager computation and a `LazyLocalGraph` for on-demand queries [src/ir/local-graph.h:41-45]().
- **SSA Analysis**: Identifies locals that follow SSA properties (single definition, dominates all uses) even though Binaryen IR is not in SSA form [src/ir/local-graph.h:143-162]().

### Relooper
The `Relooper` is a core algorithm for "re-structuring" a general CFG into WebAssembly's structured control flow (blocks, loops, and branches) [src/cfg/Relooper.cpp:20-23]().
- **Shapes**: The algorithm produces a tree of `Shape` objects (Simple, Loop, Multiple) [src/cfg/Relooper.cpp:61-87]().
- **Fusing**: Includes optimizations to "fuse" shapes, such as joining a `SimpleShape` with a following `MultipleShape` to reduce branch overhead [src/cfg/Relooper.cpp:198-204]().

```mermaid
graph TD
    "ArbitraryCFG"["Arbitrary CFG (Blocks/Branches)"] --> "Relooper::Process"["Relooper::Process()"]
    "Relooper::Process" --> "ShapeTree"["Shape Tree (Simple/Loop/Multiple)"]
    "ShapeTree" --> "Shape::Render"["Shape::Render()"]
    "Shape::Render" --> "WasmAST"["Structured Wasm AST"]
```
Sources: [src/cfg/Relooper.cpp:48-105](), [src/cfg/Relooper.cpp:142-162](), [src/cfg/cfg-traversal.h:40-60]()

## Inlining

The `Inlining` pass replaces a `call` instruction with the body of the called function [src/passes/Inlining.cpp:18-20]().

- **Heuristics**: Decides whether to inline based on function size, number of callers (`refs`), and whether the function contains loops or other calls [src/passes/Inlining.cpp:106-117]().
- **Trivial Instructions**: Functions that are just a single instruction (e.g., a getter) are prioritized for inlining as they often shrink the code size [src/passes/Inlining.cpp:78-93]().
- **Split Inlining**: Supports partial inlining patterns to handle complex functions [src/passes/Inlining.cpp:71-74]().

Sources: [src/passes/Inlining.cpp:62-103](), [src/passes/Inlining.cpp:145-186]()

---

# Page: Constant Propagation and Value Analysis

# Constant Propagation and Value Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/just_flow_stuff.pdf](media/just_flow_stuff.pdf)
- [src/analysis/cfg.cpp](src/analysis/cfg.cpp)
- [src/analysis/cfg.h](src/analysis/cfg.h)
- [src/analysis/lattice.h](src/analysis/lattice.h)
- [src/analysis/lattices/abstraction.h](src/analysis/lattices/abstraction.h)
- [src/analysis/lattices/array.h](src/analysis/lattices/array.h)
- [src/analysis/lattices/bool.h](src/analysis/lattices/bool.h)
- [src/analysis/lattices/conetype.h](src/analysis/lattices/conetype.h)
- [src/analysis/lattices/flat.h](src/analysis/lattices/flat.h)
- [src/analysis/lattices/int.h](src/analysis/lattices/int.h)
- [src/analysis/lattices/inverted.h](src/analysis/lattices/inverted.h)
- [src/analysis/lattices/lift.h](src/analysis/lattices/lift.h)
- [src/analysis/lattices/shared.h](src/analysis/lattices/shared.h)
- [src/analysis/lattices/stack.h](src/analysis/lattices/stack.h)
- [src/analysis/lattices/tuple.h](src/analysis/lattices/tuple.h)
- [src/analysis/lattices/valtype.h](src/analysis/lattices/valtype.h)
- [src/analysis/lattices/vector.h](src/analysis/lattices/vector.h)
- [src/analysis/liveness-transfer-function.h](src/analysis/liveness-transfer-function.h)
- [src/analysis/monotone-analyzer-impl.h](src/analysis/monotone-analyzer-impl.h)
- [src/analysis/monotone-analyzer.h](src/analysis/monotone-analyzer.h)
- [src/analysis/reaching-definitions-transfer-function.h](src/analysis/reaching-definitions-transfer-function.h)
- [src/analysis/transfer-function.h](src/analysis/transfer-function.h)
- [src/analysis/visitor-transfer-function.h](src/analysis/visitor-transfer-function.h)
- [src/ir/possible-contents.cpp](src/ir/possible-contents.cpp)
- [src/ir/possible-contents.h](src/ir/possible-contents.h)
- [src/ir/properties.h](src/ir/properties.h)
- [src/passes/GUFA.cpp](src/passes/GUFA.cpp)
- [src/passes/GlobalStructInference.cpp](src/passes/GlobalStructInference.cpp)
- [src/passes/Precompute.cpp](src/passes/Precompute.cpp)
- [src/support/hash.h](src/support/hash.h)
- [src/tools/wasm-fuzz-lattices.cpp](src/tools/wasm-fuzz-lattices.cpp)
- [test/gtest/cfg.cpp](test/gtest/cfg.cpp)
- [test/gtest/lattices.cpp](test/gtest/lattices.cpp)
- [test/gtest/possible-contents.cpp](test/gtest/possible-contents.cpp)
- [test/gtest/print-test.h](test/gtest/print-test.h)
- [test/lit/basic/extra-branch-values.wast](test/lit/basic/extra-branch-values.wast)
- [test/lit/ctor-eval/gc-desc.wast](test/lit/ctor-eval/gc-desc.wast)
- [test/lit/exec/strings.wast](test/lit/exec/strings.wast)
- [test/lit/passes/gsi-desc.wast](test/lit/passes/gsi-desc.wast)
- [test/lit/passes/gsi-nontype.wast](test/lit/passes/gsi-nontype.wast)
- [test/lit/passes/gsi-to-desc-cast.wast](test/lit/passes/gsi-to-desc-cast.wast)
- [test/lit/passes/gsi.wast](test/lit/passes/gsi.wast)
- [test/lit/passes/gsi_vacuum_precompute.wast](test/lit/passes/gsi_vacuum_precompute.wast)
- [test/lit/passes/gto_and_cfp_in_O.wast](test/lit/passes/gto_and_cfp_in_O.wast)
- [test/lit/passes/gufa-cast-all-exact.wast](test/lit/passes/gufa-cast-all-exact.wast)
- [test/lit/passes/gufa-closed-open.wast](test/lit/passes/gufa-closed-open.wast)
- [test/lit/passes/gufa-eh-null-type.wast](test/lit/passes/gufa-eh-null-type.wast)
- [test/lit/passes/gufa-extern.wast](test/lit/passes/gufa-extern.wast)
- [test/lit/passes/gufa-refs.wast](test/lit/passes/gufa-refs.wast)
- [test/lit/passes/gufa-ssa.wast](test/lit/passes/gufa-ssa.wast)
- [test/lit/passes/gufa-tables.wast](test/lit/passes/gufa-tables.wast)
- [test/lit/passes/gufa.wast](test/lit/passes/gufa.wast)
- [test/lit/passes/precompute-gc.wast](test/lit/passes/precompute-gc.wast)
- [test/lit/passes/precompute-strings.wast](test/lit/passes/precompute-strings.wast)
- [test/lit/string.as_wtf16.wast](test/lit/string.as_wtf16.wast)
- [test/passes/Oz_fuzz-exec_all-features.txt](test/passes/Oz_fuzz-exec_all-features.txt)
- [test/passes/Oz_fuzz-exec_all-features.wast](test/passes/Oz_fuzz-exec_all-features.wast)
- [test/stacky.wasm.fromBinary](test/stacky.wasm.fromBinary)

</details>



This page documents the constant propagation and value analysis systems in Binaryen. These systems analyze WebAssembly code to identify constant values, propagate them through the program, and optimize code based on this knowledge. The scope includes compile-time computation of constant expressions, propagation of constants across local variables and references, and the underlying infrastructure for value analysis, including the monotone analysis framework.

## Overview of Constant Propagation and Value Analysis

Constant propagation is a compiler optimization technique that identifies values that are constant at compile time and replaces variable references with these constants. In Binaryen, this optimization is primarily implemented through the `Precompute` pass, which has two main variants:
- The basic variant which computes constant expressions at compile time.
- The "propagate" variant which also propagates constants across local variable sets and gets [src/passes/Precompute.cpp:21-23]().

Value analysis is the broader process of determining what possible values can exist at each program location. This process underlies constant propagation but also supports other optimizations by inferring type information, detecting unreachable code, and enabling advanced optimizations like Grand Unified Flow Analysis (GUFA) [src/passes/GUFA.cpp:18-29]().

```mermaid
flowchart TD
    subgraph "Value Analysis Systems"
        PossibleContents["PossibleContents\n(represents possible values)"]
        ContentOracle["ContentOracle\n(tracks content throughout program)"]
        PrecomputePass["PrecomputePass\n(optimizes constants)"]
        GUFAPass["GUFA Pass\n(Grand Unified Flow Analysis)"]
    end
    
    PossibleContents --> ContentOracle
    ContentOracle --> GUFAPass
    PossibleContents --> PrecomputePass
    PrecomputePass --> Optimizations["Code Optimizations\n- Replace with constants\n- Remove unreachable code\n- Propagate across locals"]
    GUFAPass --> AdvancedOptimizations["Advanced Optimizations\n- Type refinement\n- Unreachability detection\n- Reference optimization"]
```

Sources:
- [src/passes/Precompute.cpp:17-28]()
- [src/ir/possible-contents.h:32-64]()
- [src/passes/GUFA.cpp:18-43]()

## The Precompute Pass

The `Precompute` pass identifies expressions whose values can be determined at compile time and replaces them with computed constants [src/passes/Precompute.cpp:18-19]().

### Implementation Mechanism

The pass traverses the WebAssembly IR and evaluates expressions using `PrecomputingExpressionRunner`. This runner is based on the `ConstantExpressionRunner` template, which effectively acts as a compile-time interpreter for WebAssembly instructions [src/passes/Precompute.cpp:94-97]().

```mermaid
flowchart TD
    Start["Start Precompute Pass"] --> WalkFunction["Walk Function IR"]
    WalkFunction --> VisitExpr["Visit Expression"]
    VisitExpr --> isConstant{"Already\nconstant?"}
    isConstant -- "Yes" --> NextExpr["Next Expression"]
    isConstant -- "No" --> TryPrecompute["Try to precompute\nusing runner"]
    TryPrecompute --> Success{"Success?"}
    Success -- "Yes" --> ReplaceWithConstant["Replace with\nconstant expression"]
    Success -- "No" --> PartialPrecompute{"Can partially\nprecompute?"}
    PartialPrecompute -- "Yes" --> OptimizePart["Optimize part\nof expression"]
    PartialPrecompute -- "No" --> NextExpr
    ReplaceWithConstant --> NextExpr
    OptimizePart --> NextExpr
    
    subgraph "When propagate=true"
        WalkFunction --> PropagateLocals["Propagate through\nlocal variables"]
        PropagateLocals --> BuildLocalGraph["Build local.get/set graph"]
        BuildLocalGraph --> FindConstants["Find constant locals"]
        FindConstants --> PropagateValues["Propagate values\nthrough graph"]
        PropagateValues --> WalkAgain["Walk function again\nwith new constants"]
    end
```

Sources:
- [src/passes/Precompute.cpp:43-128]()
- [src/passes/Precompute.cpp:744-758]()

### PrecomputingExpressionRunner

The `PrecomputingExpressionRunner` extends the standard constant runner with logic for handling local variables and heap data.

| Feature | Implementation Detail |
| :--- | :--- |
| **Local Values** | Uses `GetValues` map to resolve `local.get` to `Literals` [src/passes/Precompute.cpp:48-48](). |
| **Heap Values** | Uses `HeapValues` map to track `GCData` created by `struct.new` or `array.new` [src/passes/Precompute.cpp:74-88](). |
| **Recursion Limit** | `MAX_DEPTH = 50` to prevent stack overflows [src/passes/Precompute.cpp:109-109](). |
| **Loop Limit** | `MAX_LOOP_ITERATIONS = 1` to avoid infinite compile-time loops [src/passes/Precompute.cpp:115-115](). |

Sources:
- [src/passes/Precompute.cpp:94-128]()
- [src/passes/Precompute.cpp:130-139]()

## Value Analysis Infrastructure: PossibleContents

The `PossibleContents` class represents the lattice-based state of a value at a specific program point [src/ir/possible-contents.h:32-35]().

### The Lattice Model

`PossibleContents` uses a non-distributive lattice to represent value knowledge [src/ir/possible-contents.h:65-82]().

1.  **None**: No possible value (bottom of the lattice) [src/ir/possible-contents.h:39-39]().
2.  **Literal**: A specific constant value (e.g., `i32.const 42`) [src/ir/possible-contents.h:41-41]().
3.  **Global**: An immutable global or an imported function [src/ir/possible-contents.h:43-47]().
4.  **ConeType**: A type and a "cone" depth. Depth 0 is an exact type; depth -1 is the type and all its subtypes [src/ir/possible-contents.h:49-54]().
5.  **Many**: Any possible value (top of the lattice) [src/ir/possible-contents.h:61-63]().

### Key Lattice Operations

The system provides standard lattice operations to propagate information:
- **`combine` (Join)**: Merges two `PossibleContents` into their Least Upper Bound (LUB) [src/ir/possible-contents.cpp:53-152]().
- **`intersect` (Meet)**: Refines `PossibleContents` by finding the Greatest Lower Bound (GLB) [src/ir/possible-contents.cpp:154-197]().

Sources:
- [src/ir/possible-contents.h:84-123]()
- [src/ir/possible-contents.cpp:53-152]()

## Monotone Analysis Framework

Binaryen includes a generic monotone analysis framework for dataflow problems. This framework is defined in `src/analysis/lattice.h` and implemented in `src/analysis/monotone-analyzer.h`.

### Architecture

The framework decouples the lattice definition from the transfer functions and the fixed-point iteration algorithm.

```mermaid
classDiagram
    class Lattice {
        <<interface>>
        +getBottom() Element
        +getTop() Element
        +compare(a, b) Comparison
        +join(a, b) bool
    }
    
    class TransferFunction {
        <<interface>>
        +apply(expr, input) Element
    }
    
    class MonotoneAnalyzer {
        -CFG cfg
        -Lattice lattice
        -TransferFunction transfer
        +run()
        +getAt(expr) Element
    }

    MonotoneAnalyzer --> Lattice
    MonotoneAnalyzer --> TransferFunction
```

### Lattice Implementations

Binaryen provides several reusable lattice components in `src/analysis/lattices/`:
- **`Flat`**: A standard flat lattice for constants [src/analysis/lattices/flat.h]().
- **`Bool`**: A simple boolean lattice [src/analysis/lattices/bool.h]().
- **`ConeType`**: Specifically for WebAssembly GC type hierarchies [src/analysis/lattices/conetype.h]().
- **`Stack`**: For analyzing values on the WebAssembly expression stack [src/analysis/lattices/stack.h]().

Sources:
- [src/analysis/lattice.h]()
- [src/analysis/monotone-analyzer.h]()
- [test/gtest/lattices.cpp:46-142]()

## Grand Unified Flow Analysis (GUFA)

GUFA is a whole-program analysis that uses `PossibleContents` to optimize code based on precise value flow [src/passes/GUFA.cpp:18-29]().

### Analysis Pipeline

1.  **ContentOracle**: GUFA builds a `ContentOracle` which maps every `Expression` and `Local` to its `PossibleContents` [src/passes/GUFA.cpp:63-63]().
2.  **Inference**: It propagates values through calls (inter-procedural), globals, and heap operations [src/passes/GUFA.cpp:20-28]().
3.  **Optimization**: The `GUFAOptimizer` uses the oracle to replace expressions with constants or `unreachable` if the oracle proves only one value (or no value) is possible [src/passes/GUFA.cpp:132-170]().

### GUFA Transformations

| Condition | Action |
| :--- | :--- |
| `contents.getType() == Type::unreachable` | Replace with `unreachable` [src/passes/GUFA.cpp:138-143](). |
| `contents.isLiteral()` | Replace with `Const` or `RefNull` [src/passes/GUFA.cpp:148-160](). |
| `contents.isGlobal()` | Replace with `global.get` [src/passes/GUFA.cpp:148-160](). |

Sources:
- [src/passes/GUFA.cpp:18-52]()
- [src/passes/GUFA.cpp:107-170]()

## Global Struct Inference

`GlobalStructInference` is a specialized analysis for WebAssembly GC that identifies structs created only in immutable globals [src/passes/GlobalStructInference.cpp:18-20]().

### Optimization Pattern

If a struct type `$foo` is only ever created in two immutable globals `$g1` and `$g2`, a `struct.get` can be transformed into a `select` based on a reference comparison [src/passes/GlobalStructInference.cpp:21-33]().

```wasm
;; Original
(struct.get $foo 0 (local.get $ref))

;; Transformed
(select
  (global.get $val_from_g1)
  (global.get $val_from_g2)
  (ref.eq (local.get $ref) (global.get $g1))
)
```

Sources:
- [src/passes/GlobalStructInference.cpp:18-53]()
- [src/passes/GlobalStructInference.cpp:119-189]()

---

# Page: Type-Based Optimizations

# Type-Based Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test/fuzzing.py](scripts/test/fuzzing.py)
- [src/ir/branch-utils.h](src/ir/branch-utils.h)
- [src/ir/glbs.h](src/ir/glbs.h)
- [src/ir/js-utils.h](src/ir/js-utils.h)
- [src/ir/localize.h](src/ir/localize.h)
- [src/ir/lubs.cpp](src/ir/lubs.cpp)
- [src/ir/lubs.h](src/ir/lubs.h)
- [src/ir/ordering.h](src/ir/ordering.h)
- [src/ir/parents.h](src/ir/parents.h)
- [src/ir/struct-utils.h](src/ir/struct-utils.h)
- [src/ir/type-updating.cpp](src/ir/type-updating.cpp)
- [src/ir/type-updating.h](src/ir/type-updating.h)
- [src/passes/AbstractTypeRefining.cpp](src/passes/AbstractTypeRefining.cpp)
- [src/passes/ConstantFieldPropagation.cpp](src/passes/ConstantFieldPropagation.cpp)
- [src/passes/DeadArgumentElimination.cpp](src/passes/DeadArgumentElimination.cpp)
- [src/passes/ExtractFunction.cpp](src/passes/ExtractFunction.cpp)
- [src/passes/GlobalRefining.cpp](src/passes/GlobalRefining.cpp)
- [src/passes/GlobalTypeOptimization.cpp](src/passes/GlobalTypeOptimization.cpp)
- [src/passes/Heap2Local.cpp](src/passes/Heap2Local.cpp)
- [src/passes/LocalSubtyping.cpp](src/passes/LocalSubtyping.cpp)
- [src/passes/NameTypes.cpp](src/passes/NameTypes.cpp)
- [src/passes/RemoveUnusedModuleElements.cpp](src/passes/RemoveUnusedModuleElements.cpp)
- [src/passes/SignaturePruning.cpp](src/passes/SignaturePruning.cpp)
- [src/passes/SignatureRefining.cpp](src/passes/SignatureRefining.cpp)
- [src/passes/TypeMerging.cpp](src/passes/TypeMerging.cpp)
- [src/passes/TypeRefining.cpp](src/passes/TypeRefining.cpp)
- [src/passes/TypeSSA.cpp](src/passes/TypeSSA.cpp)
- [src/passes/param-utils.cpp](src/passes/param-utils.cpp)
- [src/passes/param-utils.h](src/passes/param-utils.h)
- [src/wasm-type-ordering.h](src/wasm-type-ordering.h)
- [test/gtest/glbs.cpp](test/gtest/glbs.cpp)
- [test/lit/basic/struct-cmpxchg-shared-expected.wast](test/lit/basic/struct-cmpxchg-shared-expected.wast)
- [test/lit/merge/chain.wat](test/lit/merge/chain.wat)
- [test/lit/passes/O3_inline-functions-with-loops_flexible-inline-max-function-size=30.wast](test/lit/passes/O3_inline-functions-with-loops_flexible-inline-max-function-size=30.wast)
- [test/lit/passes/abstract-type-refining-desc.wast](test/lit/passes/abstract-type-refining-desc.wast)
- [test/lit/passes/abstract-type-refining-tnh-exact-casts.wast](test/lit/passes/abstract-type-refining-tnh-exact-casts.wast)
- [test/lit/passes/abstract-type-refining.wast](test/lit/passes/abstract-type-refining.wast)
- [test/lit/passes/cfp-desc.wast](test/lit/passes/cfp-desc.wast)
- [test/lit/passes/cfp-reftest-desc.wast](test/lit/passes/cfp-reftest-desc.wast)
- [test/lit/passes/cfp-reftest.wast](test/lit/passes/cfp-reftest.wast)
- [test/lit/passes/cfp-rmw.wast](test/lit/passes/cfp-rmw.wast)
- [test/lit/passes/cfp.wast](test/lit/passes/cfp.wast)
- [test/lit/passes/dae-gc-refine-params.wast](test/lit/passes/dae-gc-refine-params.wast)
- [test/lit/passes/dae-gc-refine-return.wast](test/lit/passes/dae-gc-refine-return.wast)
- [test/lit/passes/dae-gc.wast](test/lit/passes/dae-gc.wast)
- [test/lit/passes/dae_all-features.wast](test/lit/passes/dae_all-features.wast)
- [test/lit/passes/dae_tnh.wast](test/lit/passes/dae_tnh.wast)
- [test/lit/passes/extract-function.wast](test/lit/passes/extract-function.wast)
- [test/lit/passes/global-refining.wast](test/lit/passes/global-refining.wast)
- [test/lit/passes/gto-desc.wast](test/lit/passes/gto-desc.wast)
- [test/lit/passes/gto-mutability.wast](test/lit/passes/gto-mutability.wast)
- [test/lit/passes/gto-removals.wast](test/lit/passes/gto-removals.wast)
- [test/lit/passes/heap2local-desc.wast](test/lit/passes/heap2local-desc.wast)
- [test/lit/passes/heap2local-rmw.wast](test/lit/passes/heap2local-rmw.wast)
- [test/lit/passes/heap2local.wast](test/lit/passes/heap2local.wast)
- [test/lit/passes/local-subtyping-nn.wast](test/lit/passes/local-subtyping-nn.wast)
- [test/lit/passes/local-subtyping.wast](test/lit/passes/local-subtyping.wast)
- [test/lit/passes/name-types.wast](test/lit/passes/name-types.wast)
- [test/lit/passes/optimize-instructions-desc.wast](test/lit/passes/optimize-instructions-desc.wast)
- [test/lit/passes/precompute-desc.wast](test/lit/passes/precompute-desc.wast)
- [test/lit/passes/remove-unused-module-elements-refs.wast](test/lit/passes/remove-unused-module-elements-refs.wast)
- [test/lit/passes/remove-unused-module-elements_all-features.wast](test/lit/passes/remove-unused-module-elements_all-features.wast)
- [test/lit/passes/remove-unused-module-elements_tnh.wast](test/lit/passes/remove-unused-module-elements_tnh.wast)
- [test/lit/passes/remove-unused-types.wast](test/lit/passes/remove-unused-types.wast)
- [test/lit/passes/roundtrip-gc-types.wast](test/lit/passes/roundtrip-gc-types.wast)
- [test/lit/passes/signature-pruning.wast](test/lit/passes/signature-pruning.wast)
- [test/lit/passes/signature-refining.wast](test/lit/passes/signature-refining.wast)
- [test/lit/passes/signature-refining_gto.wat](test/lit/passes/signature-refining_gto.wat)
- [test/lit/passes/type-merging-desc.wast](test/lit/passes/type-merging-desc.wast)
- [test/lit/passes/type-merging-exact.wast](test/lit/passes/type-merging-exact.wast)
- [test/lit/passes/type-merging-tnh.wast](test/lit/passes/type-merging-tnh.wast)
- [test/lit/passes/type-merging.wast](test/lit/passes/type-merging.wast)
- [test/lit/passes/type-refining-exact.wast](test/lit/passes/type-refining-exact.wast)
- [test/lit/passes/type-refining-gufa-exact.wast](test/lit/passes/type-refining-gufa-exact.wast)
- [test/lit/passes/type-refining-gufa.wast](test/lit/passes/type-refining-gufa.wast)
- [test/lit/passes/type-refining.wast](test/lit/passes/type-refining.wast)
- [test/lit/passes/type-ssa-shared.wast](test/lit/passes/type-ssa-shared.wast)
- [test/lit/passes/type-ssa.wast](test/lit/passes/type-ssa.wast)
- [test/lit/passes/type-ssa_and_merging.wast](test/lit/passes/type-ssa_and_merging.wast)
- [test/lit/passes/types-ssa-generalized-exact.wast](test/lit/passes/types-ssa-generalized-exact.wast)
- [test/lit/passes/unsubtyping-desc-tnh.wast](test/lit/passes/unsubtyping-desc-tnh.wast)
- [test/lit/passes/unsubtyping-desc.wast](test/lit/passes/unsubtyping-desc.wast)
- [test/lit/passes/vacuum-desc.wast](test/lit/passes/vacuum-desc.wast)
- [test/lit/tail-call.wast](test/lit/tail-call.wast)
- [test/metadce/threaded.wast.dced](test/metadce/threaded.wast.dced)
- [test/metadce/threaded_cycle.wast.dced](test/metadce/threaded_cycle.wast.dced)
- [test/passes/remove-unused-nonfunction-module-elements_all-features.txt](test/passes/remove-unused-nonfunction-module-elements_all-features.txt)
- [test/spec/descriptors.wast](test/spec/descriptors.wast)
- [test/wasm2js/dot_import.2asm.js](test/wasm2js/dot_import.2asm.js)
- [test/wasm2js/dot_import.2asm.js.opt](test/wasm2js/dot_import.2asm.js.opt)

</details>



This page covers Binaryen's type-based optimization passes that leverage WebAssembly's GC type system to produce more efficient code. Type-based optimizations analyze and transform the WebAssembly type hierarchy to eliminate redundant types, refine abstract types, and enable further optimizations.

## Overview

WebAssembly's GC extensions provide a rich hierarchical type system with nominal subtyping. This creates optimization opportunities where certain types can be merged, refined, or transformed to improve both code size and performance while preserving program semantics.

The main type-based optimizations in Binaryen include:

1.  **Type Merging** - Combines structurally identical types to reduce type section size.
2.  **Type Refining** - Specializes field types based on the actual values written to them.
3.  **Signature Refining** - Specializes function parameters and return types based on call site values.
4.  **Global Type Optimization (GTO)** - Removes unread fields and makes fields immutable across the module.
5.  **Abstract Type Refining** - Optimizes types that are never instantiated.
6.  **Heap2Local** - Lowers non-escaping heap allocations into locals.
7.  **Type Updating Infrastructure** - Core utilities that support safe type transformation.

## Type System Architecture

```mermaid
graph TD
    subgraph "Type System Components"
        TypeBuilder["TypeBuilder (creates types)"]
        HeapType["HeapType (func/struct/array)"]
        TypeHierarchy["Type Hierarchy (subtyping)"]
        RecGroups["Recursion Groups"]
    end

    subgraph "Type-Based Optimizations"
        TypeMerging["TypeMerging Pass"]
        AbstractTypeRefining["AbstractTypeRefining Pass"]
        GlobalTypeRewriter["GlobalTypeRewriter Infrastructure"]
        GTO["GlobalTypeOptimization Pass"]
    end

    TypeBuilder --> HeapType
    HeapType --> TypeHierarchy
    HeapType --> RecGroups
    
    TypeHierarchy --> TypeMerging
    TypeHierarchy --> AbstractTypeRefining
    TypeHierarchy --> GTO
    TypeMerging --> GlobalTypeRewriter
    AbstractTypeRefining --> GlobalTypeRewriter
    GTO --> GlobalTypeRewriter
```

Sources: [src/passes/TypeMerging.cpp:17-23](), [src/passes/AbstractTypeRefining.cpp:16-35](), [src/ir/type-updating.h:17-26](), [src/passes/GlobalTypeOptimization.cpp:17-23]()

## Type Merging

Type Merging identifies and combines types that are structurally equivalent and don't need to be distinguished at runtime. This optimization reduces the type section size and can enable function merging and other downstream optimizations.

### How Type Merging Works

```mermaid
flowchart TD
    A["Collect Private Types"] --> B["Identify Cast Types (CastFinder)"]
    B --> C["Group Types by Structure"]
    C --> D["Build DFA State Machine"]
    D --> E["Refine Partitions (DFA::minimization)"]
    E --> F["Split Unrelated Types"]
    F --> G["Map Old Types to New Types (TypeMapper)"]
    G --> H["Apply Type Updates"]
```

The `TypeMerging` pass works by:
1.  Identifying private types that can be safely modified.
2.  Using `CastFinder` to find all types distinguished by cast instructions (`ref.test`, `ref.cast`, `br_on_cast`) [src/passes/TypeMerging.cpp:76-121]().
3.  Partitioning types based on their structure and supertypes.
4.  Using DFA minimization to refine partitions, treating the type graph as a partitioned DFA where types are states [src/passes/TypeMerging.cpp:140-145]().
5.  Merging types within the same partition using the `TypeMapper` [src/passes/TypeMerging.cpp:162-169]().

Sources: [src/passes/TypeMerging.cpp:17-23](), [src/passes/TypeMerging.cpp:76-121](), [src/passes/TypeMerging.cpp:140-145]()

## Global Type Optimization (GTO)

GTO optimizes types at the global level by altering fields based on module-wide usage analysis. It requires a closed-world assumption [src/passes/GlobalTypeOptimization.cpp:156-158]().

### Key Optimizations in GTO
*   **Immutability**: If a field is never targeted by a `struct.set`, it is marked immutable [src/passes/GlobalTypeOptimization.cpp:21-23]().
*   **Field Removal**: Fields that are never read from are removed entirely [src/passes/GlobalTypeOptimization.cpp:22-23]().
*   **JS Interface Analysis**: It analyzes the JS interface to ensure fields holding prototypes reflected in JS are not removed [src/passes/GlobalTypeOptimization.cpp:172-175]().

Sources: [src/passes/GlobalTypeOptimization.cpp:17-23](), [src/passes/GlobalTypeOptimization.cpp:44-69](), [src/passes/GlobalTypeOptimization.cpp:152-160]()

## Type and Signature Refining

These passes refine types to be more specific (subtypes), which provides better information to the optimizer.

### Type Refining
`TypeRefining` applies more specific subtypes to struct/array fields where all writes in the program allow it [src/passes/TypeRefining.cpp:18-21]().
*   **GUFA Variant**: Can use the Grand Unified Flow Analysis (GUFA) to infer types more precisely than simple struct operation scanning [src/passes/TypeRefining.cpp:23-26]().
*   **LUB Tracking**: Uses `LUBFinder` to track the Least Upper Bound of all types written to a field [src/passes/TypeRefining.cpp:43-45]().

### Signature Refining
`SignatureRefining` specializes function parameters and return types [src/passes/SignatureRefining.cpp:17-21]().
*   If a function parameter is always called with a specific subtype, the function's signature is updated to use that subtype [test/lit/passes/signature-refining.wast:4-8]().
*   This triggers `GlobalTypeRewriter` to update the module's heap types [test/lit/passes/signature-refining.wast:10-17]().

Sources: [src/passes/TypeRefining.cpp:18-26](), [src/passes/TypeRefining.cpp:43-45](), [test/lit/passes/signature-refining.wast:4-17]()

## Heap2Local

`Heap2Local` finds heap allocations that never escape the current function and lowers them into locals [src/passes/Heap2Local.cpp:18-20]().

### Analysis and Transformation
1.  **Escape Analysis**: Uses `EscapeAnalyzer` to follow value flow and determine if an allocation "escapes" via calls, globals, or returns [src/passes/Heap2Local.cpp:203-207]().
2.  **Exclusivity**: Ensures the allocation is used "exclusively" (not mixed with other allocations in a `select` or `phi` equivalent) [src/passes/Heap2Local.cpp:105-111]().
3.  **Lowering**: Replaces `struct.new` with a set of locals (one for each field) and replaces `struct.get`/`struct.set` with `local.get`/`local.set` [src/passes/Heap2Local.cpp:22-31]().

Sources: [src/passes/Heap2Local.cpp:18-31](), [src/passes/Heap2Local.cpp:99-111](), [src/passes/Heap2Local.cpp:203-210]()

## Type Updating Infrastructure

Binaryen provides robust infrastructure for modifying types across the entire module.

### GlobalTypeRewriter
The `GlobalTypeRewriter` class is the primary mechanism for large-scale type changes [src/ir/type-updating.cpp:29-30]().
*   It collects heap types and determines visibility (Public vs. Private) [src/ir/type-updating.cpp:31-39]().
*   It uses `TopologicalSort` to ensure supertypes are processed before subtypes during rebuilding [src/ir/type-updating.cpp:93-100]().
*   It utilizes `TypeBuilder` to construct a new recursion group containing the updated types [src/ir/type-updating.cpp:138-145]().

### TypeUpdater
`TypeUpdater` tracks dependencies between IR nodes to update types incrementally as code is removed or altered [src/ir/type-updating.h:30-32]().
*   It maintains a map of parents to propagate unreachability upwards [src/ir/type-updating.h:68-69]().
*   It tracks `BlockInfo` to handle cases where removing a break makes a block unreachable [src/ir/type-updating.h:58-64]().

Sources: [src/ir/type-updating.cpp:29-51](), [src/ir/type-updating.cpp:93-100](), [src/ir/type-updating.h:30-32](), [src/ir/type-updating.h:58-69]()

## Summary Table of Type Optimizations

| Pass | Level | Primary Goal | Requirement |
| :--- | :--- | :--- | :--- |
| `TypeMerging` | Module | Reduce Type Section size | `--closed-world` |
| `GlobalTypeOptimization` | Module | Remove unused fields, set immutability | `--closed-world` |
| `TypeRefining` | Module | Specialize field types | `--closed-world` |
| `SignatureRefining` | Module | Specialize function signatures | `--closed-world` |
| `Heap2Local` | Function | Remove heap allocations | GC Features |
| `AbstractTypeRefining` | Module | Refine types that are never instantiated | `--closed-world` |

Sources: [src/passes/TypeMerging.cpp:17-23](), [src/passes/GlobalTypeOptimization.cpp:156-158](), [src/passes/TypeRefining.cpp:148-150](), [src/passes/Heap2Local.cpp:18-20]()

---

# Page: Asyncify Transformation

# Asyncify Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/passes/Asyncify.cpp](src/passes/Asyncify.cpp)
- [src/passes/StringLifting.cpp](src/passes/StringLifting.cpp)
- [src/support/json.cpp](src/support/json.cpp)
- [src/support/json.h](src/support/json.h)
- [src/support/string.cpp](src/support/string.cpp)
- [src/support/string.h](src/support/string.h)
- [test/gtest/json.cpp](test/gtest/json.cpp)
- [test/lit/exec/cont_export.wast](test/lit/exec/cont_export.wast)
- [test/lit/exec/cont_export_throw.wast](test/lit/exec/cont_export_throw.wast)
- [test/lit/exec/cont_many_unhandled_2.wast](test/lit/exec/cont_many_unhandled_2.wast)
- [test/lit/exec/cont_return_call.wast](test/lit/exec/cont_return_call.wast)
- [test/lit/exec/cont_simple.wast](test/lit/exec/cont_simple.wast)
- [test/lit/exec/cont_through_js.wast](test/lit/exec/cont_through_js.wast)
- [test/lit/passes/string-lifting-section-erase.wast](test/lit/passes/string-lifting-section-erase.wast)
- [test/lit/passes/string-lifting-section.wast](test/lit/passes/string-lifting-section.wast)
- [test/lit/passes/string-lifting-validation.wast](test/lit/passes/string-lifting-validation.wast)
- [test/lit/passes/string-lifting-wrong-type.wast](test/lit/passes/string-lifting-wrong-type.wast)
- [test/lit/passes/string-lowering.js](test/lit/passes/string-lowering.js)
- [test/lit/passes/string-lowering.wast](test/lit/passes/string-lowering.wast)
- [test/unit/test_asyncify.py](test/unit/test_asyncify.py)

</details>



Asyncify is a comprehensive WebAssembly code transformation implemented in Binaryen that enables synchronous-style code to be paused and resumed asynchronously. This transformation is critical for supporting `async/await`-like semantics, coroutines, generators, blocking operations, and similar constructs in environments such as JavaScript where native blocking is undesirable or impossible.

## 1. Overview

The core idea behind Asyncify is to rewrite WebAssembly code so that it can "unwind" its stack on a blocking operation and later "rewind" it to resume execution exactly where it left off, maintaining the illusion of synchronous code flow.

Asyncify manages three principal execution states to track and control this behavior:

```mermaid
graph TD
    subgraph "Asyncify Execution States"
        Normal["Normal Execution (0)"] -->|"asyncify_start_unwind()"| Unwinding["Unwinding (Pause) (1)"]
        Unwinding -->|"asyncify_stop_unwind()"| Normal
        Normal -->|"asyncify_start_rewind()"| Rewinding["Rewinding (Resume) (2)"]
        Rewinding -->|"asyncify_stop_rewind()"| Normal
    end
```

- **Normal (0)**: Regular execution.
- **Unwinding (1)**: Pausing and saving execution state.
- **Rewinding (2)**: Resuming and restoring saved execution state.

These states are stored in a global integer `__asyncify_state` accessed by the transformed code to determine its control flow paths.

Sources: [src/passes/Asyncify.cpp:17-104]()

## 2. Key Concepts and Data Structures

### 2.1 Asyncify Data Structure and Stack

Asyncify uses a specialized data structure accessed via the global `__asyncify_data` pointer. This structure maintains information to manage stack unwinding and rewinding:

```mermaid
graph TD
    AsyncifyData["__asyncify_data (pointer)"] --> DataStruct["Asyncify Data Struct"]
    DataStruct --> StackPos["Current Stack Location (offset 0)"]
    DataStruct --> StackEnd["Stack End (offset 4 or 8)"]
    StackPos --> AsyncifyStack["Asyncify Stack (call indexes + saved locals)"]
    AsyncifyStack --> CallIndexes["Call Indexes"]
    AsyncifyStack --> SavedLocals["Saved Local Variables"]
```

All pointers are aligned per the Wasm target (4-byte for wasm32, 8-byte for wasm64). The *stack* is a list of call indexes representing the call frame. When unwinding, call indexes get pushed on to represent the path of calls leading to suspension; when rewinding, these are popped off in reverse.

This stack also stores saved local variables, crucial for restoring function state during rewinding.

Sources: [src/passes/Asyncify.cpp:106-136]()

### 2.2 Transformation Strategy

The Asyncify pass is a third-generation design improving on earlier approaches:

- **Old Asyncify (LLVM IR)** rewrote control flow and saved many SSA registers, causing large code size increases.
- **Emterpreter-Async** interpreted wasm bytecode for async support, incurring speed overhead but no code blowup.
- **New Asyncify** works at the Wasm IR level in Binaryen:
  - Saves only wasm locals (less overhead than LLVM SSA).
  - Adds structured control flow conditions to skip or unwind call frames without massive rewriting.
  - Accepts some overhead during rewinding but keeps normal execution fast.

The transformed code conceptually looks like:

```mermaid
graph TD
    CodeBlock["Function foo(x) in original:"] -->|
    Original| Transformed["function foo(x) {
      if (rewinding) loadLocals();
      if (normal) {
        x = x+1;
      }
      if (normal or check_call_index(0)) { // call to bar
        bar(x);
        if (unwinding) {
          saveLocals();
          return;
        }
      }
      if (normal) {
        // more code
      }
    }"]
```

Control flow is gated by checks on the asyncify state:

- When rewinding, code that already executed is skipped.
- When unwinding, calls save state and return early.
- Locals are saved/restored to preserve execution context.

Sources: [src/passes/Asyncify.cpp:27-98]()

## 3. Transformation Components

The transformation follows these aspects:

| Component             | Description                                                            |
|-----------------------|------------------------------------------------------------------------|
| Control Flow Pass     | Injects if-condition wrappers around code blocks and calls.            |
| Locals Management     | Saves/restores local variables during unwinding and rewinding.          |
| Call Site Instrumentation | Adds bookkeeping for call indexes in the asyncify stack.            |

This modular approach allows the transformation to be fine-grained and apply selectively to reduce overhead.

Sources: [src/passes/Asyncify.cpp:894-8980]()

## 4. Implementation Architecture

### 4.1 Relationship of Key Classes and Passes

```mermaid
graph TD
    Module["Wasm Module"] --> Analyzer["Asyncify::ModuleAnalyzer"]
    Analyzer --> FlowPass["AsyncifyFlow (control flow instrumentation)"]
    Analyzer --> LocalsPass["AsyncifyLocalsSupport (local variable tracking)"]
    FlowPass --> TransformedModule["Transformed Module"]
    LocalsPass --> TransformedModule
    Builder["AsyncifyBuilder (helper builder)"] --> FlowPass
    Builder --> LocalsPass
    FakeGlobals["FakeGlobalHelper"] --> LocalsPass
    PatternMatcher["PatternMatcher"] --> Analyzer
```

- **ModuleAnalyzer** scans the whole module to decide which functions should be instrumented.
- **AsyncifyFlow** applies control flow modifications based on analysis.
- **AsyncifyLocalsSupport** handles local variables preserving/restoring.
- **AsyncifyBuilder** assists these passes providing utility functions.
- **FakeGlobalHelper** manages ancillary globals to track return values for calls.
- **PatternMatcher** helps detect patterns in code useful for analysis.

Sources: [src/passes/Asyncify.cpp:511-837](), [src/ir/module-utils.h:332-447]()

### 4.2 ModuleAnalyzer

This class performs global analysis and:

- Finds functions that can start unwind/rewind.
- Identifies runtime and intrinsic functions.
- Parses and applies user-configured include/exclude function lists.
- Marks functions as "asyncified" or not based on criteria.

Sources: [src/passes/Asyncify.cpp:511-837]()

### 4.3 AsyncifyFlow

This pass rewrites function bodies by:

- Adding conditionals `(if (rewinding))` to load locals.
- Wrapping calls with `(if (normal or check_call_index(i)))` guards.
- Injecting local save and unwind logic on call returns.

It ensures control flow skips or performs unwinding/rewinding according to the current asyncify state.

Sources: [src/passes/Asyncify.cpp:894-5487]()

### 4.4 FakeGlobalHelper

A utility class that synthesizes temporary globals holding call return values for indirect calls and complex scenarios. This supports correct state tracking.

Sources: [src/passes/Asyncify.cpp:372-443]()

## 5. API Functions Added

Asyncify creates five global functions exposed to client code to manage asyncify state transitions:

| Function                    | Purpose                                                         |
|-----------------------------|-----------------------------------------------------------------|
| `asyncify_start_unwind(dataPtr: iPTR)` | Start the unwinding phase, dataPtr points to asyncify data. |
| `asyncify_stop_unwind()`               | Mark the end of unwinding.                                 |
| `asyncify_start_rewind(dataPtr: iPTR)`| Start rewinding from the saved state.                      |
| `asyncify_stop_rewind()`               | Mark the end of rewinding.                                 |
| `asyncify_get_state()`                 | Returns current asyncify state (0 = normal, 1 = unwind, 2 = rewind). |

These functions control the lifecycle of async operations: start unwinding to pause, return to host, start rewinding to resume, then return to normal.

Sources: [src/passes/Asyncify.cpp:140-165]()

## 6. Usage Patterns

A typical asyncify workflow inside a WebAssembly environment is:

1. Start unwinding with `asyncify_start_unwind` and the data struct set up.
2. Let the host (e.g. JavaScript) await async work.
3. When async work completes, start rewinding with `asyncify_start_rewind`.
4. Call the original function again to resume execution from pause.
5. Asyncify transitions back to normal state when finished.

This model enables asynchronous operations that syntactically appear synchronous in Wasm.

Sources: [src/passes/Asyncify.cpp:176-190]()

## 7. Configuration and Options

### 7.1 Import Control

- `asyncify-imports`: Specify import functions that may unwind/rewind.
- `asyncify-ignore-imports`: Disable instrumentation of imports except asyncify.*.
- `asyncify-memory`: Specified memory index for asyncify stack.

### 7.2 Function Selection Lists

- `asyncify-removelist`: Functions to exclude from asyncify.
- `asyncify-addlist`: Additional functions to instrument.
- `asyncify-onlylist`: Instrument *only* these functions.
- `asyncify-propagate-addlist`: Instrument callers of addlist functions as well.

These lists refine which parts of code are transformed to minimize overhead.

### 7.3 Indirect Call Handling

- `asyncify-ignore-indirect`: If set, indirect calls are assumed not to unwind, reducing overhead.

Sources: [src/passes/Asyncify.cpp:207-301]()

## 8. Performance Considerations

Asyncify adds runtime checks and state tracking that increase binary size and execution cost, mostly due to:

- Extra conditionals gating code execution.
- Additional local saves/restores.
- Instrumentation of all async-if-call sites.

To optimize:

- Use selective function lists (`onlylist`, `addlist`) to minimize instrumentation.
- Ignore imports that cannot unwind.
- Use `asyncify-ignore-indirect` when safe.

This balances code size and runtime overhead with asynchronous features.

Sources: [src/passes/Asyncify.cpp:46-50]()

## 9. Internal Implementation Details

### 9.1 Call Index Tracking Stack

- Functions identify calls with unique indexes.
- On unwinding, call indexes are pushed onto the asyncify stack.
- On rewinding, call indexes are popped to know where to continue.
- Locals are saved/restored alongside call indexes.

### 9.2 Error Checking

Asyncify verifies stack index bounds compared to the configured stack end to detect overflow.

### 9.3 Runtime API Implementation

Functions such as `asyncify_start_unwind` exist as module internal functions or exported functions depending on usage context.

Sources: [src/passes/Asyncify.cpp:116-201](), [src/passes/Asyncify.cpp:166-175]()

## 10. String Lifting and Lowering Integration

Asyncify sometimes interacts with string-related transformations that handle lifting JS strings into wasm strings or lowering them back:

- The **StringLifting** pass lifts JS string imports into wasm IR for optimization.
- Binaryen IR then can be optimized before lowering strings back via **StringLowering**.
- Asyncify supports this by correctly transforming functions containing lifted strings.

This integration ensures compatibility with asyncify when using strings in WebAssembly modules.

Sources: [src/passes/StringLifting.cpp:17-182](), [test/lit/passes/string-lowering.wast]()

---

# Summary Diagram: Major Components of Asyncify Transformation

```mermaid
graph TD
    A[ModuleAnalyzer] -->|analyze calls and functions| B[AsyncifyFlow (Control Flow Injection)]
    A -->|identify locals and states| C[AsyncifyLocalsSupport (Local Management)]

    B --> D[Function Transformed with State Checks]
    C --> D

    D --> E{Instrumented Calls with}
    E -->|Save Locals| F[Locals Saved on Asyncify Stack]
    E -->|Call Indexes| G[Asyncify Stack Tracks Call Indexes]

    D --> H[Add asyncify API Functions]
    H --> I[asyncify_start_unwind, stop_unwind, start_rewind, stop_rewind]

    style A fill:#f9f,stroke:#333,stroke-width:1px
    style B fill:#bbf,stroke:#333,stroke-width:1px
    style C fill:#bbf,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fbf,stroke:#333,stroke-width:1px
    style H fill:#bbf,stroke:#333,stroke-width:1px
```

# Summary Diagram: Asyncify States and Runtime Flow

```mermaid
stateDiagram-v2
    [*] --> Normal: Initial
    Normal --> Unwinding: asyncify_start_unwind(data)
    Unwinding --> Normal: asyncify_stop_unwind()
    Normal --> Rewinding: asyncify_start_rewind(data)
    Rewinding --> Normal: asyncify_stop_rewind()
```

---

# References

- [src/passes/Asyncify.cpp:1-8980]()
- [src/passes/StringLifting.cpp:1-182]()
- [test/lit/passes/string-lowering.wast:1-60]()

# Notes

For testing Asyncify, unit tests can be found showing various usage scenarios including JS integration, pure wasm, handling large locals, and error cases under:

- `test/unit/test_asyncify.py`  
- wasm-opt tool integration tests  

These tests verify the transform correctness and robustness.

---

This page covers the detailed technical design, implementation, and usage of the Asyncify transformation within the Binaryen codebase, enabling advanced asynchronous programming support in WebAssembly.

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [src/pass.h](src/pass.h)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/tool-options.h](src/tools/tool-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-features.h](src/wasm-features.h)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [test/lit/help/wasm-as.test](test/lit/help/wasm-as.test)
- [test/lit/help/wasm-ctor-eval.test](test/lit/help/wasm-ctor-eval.test)
- [test/lit/help/wasm-dis.test](test/lit/help/wasm-dis.test)
- [test/lit/help/wasm-emscripten-finalize.test](test/lit/help/wasm-emscripten-finalize.test)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm-reduce.test](test/lit/help/wasm-reduce.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/passes/strip-target-features_roundtrip_print-features_all-features.txt](test/passes/strip-target-features_roundtrip_print-features_all-features.txt)
- [test/unit/test_features.py](test/unit/test_features.py)

</details>



This page documents the command-line tools provided by Binaryen, which allow users to manipulate WebAssembly modules through a terminal interface. For information about programmatic APIs for similar functionality, see [APIs](#5).

## Overview

Binaryen provides a suite of command-line tools for manipulating WebAssembly modules. These tools share common infrastructure for parsing WebAssembly, applying transformations, and emitting the results.

```mermaid
flowchart TD
    subgraph "Command-line Tools"
        wasmOpt["wasm-opt"]
        wasmAs["wasm-as"]
        wasmDis["wasm-dis"]
        wasm2js["wasm2js"]
        wasmEmFinalize["wasm-emscripten-finalize"]
        wasmMetaDCE["wasm-metadce"]
        wasmMerge["wasm-merge"]
    end

    subgraph "Core Components"
        wasmIR["Wasm IR"]
        binaryFormat["Binary Format"]
        typeSystem["Type System"]
        validation["Validation"]
    end

    subgraph "Optimization"
        passRunner["Pass Runner"]
        passes["Optimization Passes"]
    end

    wasmInput["WebAssembly Input\n(.wasm, .wat)"]
    wasmOutput["WebAssembly Output\n(.wasm, .wat)"]
    jsOutput["JavaScript Output\n(.js)"]

    wasmInput --> wasmAs & wasmOpt & wasmDis & wasm2js & wasmMetaDCE & wasmMerge
    wasmAs --> wasmOutput
    wasmOpt --> wasmOutput
    wasmDis --> wasmOutput
    wasm2js --> jsOutput
    wasmMetaDCE --> wasmOutput
    wasmMerge --> wasmOutput
    wasmEmFinalize --> wasmOutput

    wasmAs & wasmOpt & wasmDis & wasm2js & wasmMetaDCE & wasmMerge --> wasmIR
    wasmIR --> binaryFormat
    wasmIR --> typeSystem
    wasmIR --> validation
    wasmIR --> passRunner
    passRunner --> passes
```

Sources: [src/tools/wasm-opt.cpp:1-40](), [src/tools/wasm-as.cpp:1-30](), [src/tools/wasm-metadce.cpp:1-30](), [src/tools/wasm-dis.cpp:1-30]()

## Common Tool Architecture

Binaryen's command-line tools share a common architecture. They typically follow this pattern:

```mermaid
flowchart TD
    commandLineArgs["Command-line Arguments"]
    inputFile["Input File (.wasm/.wat)"]
    optionsParser["OptimizationOptions / ToolOptions"]
    moduleReader["ModuleReader"]
    wasmModule["wasm::Module"]
    transformation["PassRunner / Transformations"]
    moduleValidator["wasm::WasmValidator"]
    moduleWriter["ModuleWriter / WasmBinaryWriter"]
    outputFile["Output File (.wasm/.wat/.js)"]

    commandLineArgs --> optionsParser
    inputFile --> moduleReader
    optionsParser --> moduleReader
    moduleReader --> wasmModule
    wasmModule --> transformation
    transformation --> moduleValidator
    moduleValidator --> moduleWriter
    moduleWriter --> outputFile
```

Sources: [src/tools/wasm-opt.cpp:76-114](), [src/tools/optimization-options.h:28-88](), [src/wasm-validator.h:51-67]()

The main components involved in most tools:

1.  **Option Parsing**: Uses the `Options`, `ToolOptions`, and `OptimizationOptions` classes to parse command-line arguments [src/tools/optimization-options.h:28-88]().
2.  **Module Reading**: Reads WebAssembly in binary or text format.
3.  **Transformation**: Applies specific transformations or optimization passes via the `PassRunner` [src/passes/pass.cpp:90-110]().
4.  **Validation**: Ensures the output module is valid using `WasmValidator` [src/wasm-validator.h:62-63]().
5.  **Module Writing**: Outputs the WebAssembly module in binary or text format.

## Primary Tools

### wasm-opt: The WebAssembly Optimizer

The main optimization tool for WebAssembly modules. It can load a WebAssembly module, run optimization passes on it, and output the optimized result. It supports advanced features like fuzzing integration and StackIR optimization.

**Key Features:**
*   Multiple optimization levels (`-O1`, `-O2`, `-O3`, `-O4`, `-Os`, `-Oz`) [src/tools/optimization-options.h:113-177]().
*   `--converge`: Runs passes until the binary size stops decreasing [src/tools/wasm-opt.cpp:132-137]().
*   Fuzzing support via `--translate-to-fuzz` and `--fuzz-exec` [src/tools/wasm-opt.cpp:138-180]().

For details, see [wasm-opt: The WebAssembly Optimizer](#4.1).

Sources: [src/tools/wasm-opt.cpp:101-251](), [src/tools/optimization-options.h:28-43](), [test/lit/help/wasm-opt.test:1-114]()

### wasm-as and wasm-dis

`wasm-as` converts WebAssembly text format (`.wat`) into binary format (`.wasm`), while `wasm-dis` performs the reverse disassembly.

**Key Features:**
*   `wasm-as` handles validation and can emit source maps [src/tools/wasm-as.cpp:32-60]().
*   `wasm-dis` provides human-readable output of binary modules.

Sources: [src/tools/wasm-as.cpp:1-50](), [src/tools/wasm-dis.cpp:1-50]()

### wasm2js: WebAssembly to JavaScript

Converts WebAssembly to JavaScript, allowing WebAssembly to run in environments without native Wasm support by targeting an `asm.js`-like subset of JS.

For details, see [wasm2js: WebAssembly to JavaScript](#4.3).

Sources: [test/lit/help/wasm2js.test:1-41]()

## Emscripten Integration Tools

Binaryen provides specialized tools that act as a post-processor for the Emscripten compiler.

*   **wasm-emscripten-finalize**: Prepares the Wasm binary for Emscripten's JS glue code, handling imports, exports, and memory initialization.
*   **LegalizeJSInterface**: A pass often used in these tools to ensure Wasm types (like `i64`) are compatible with JavaScript's `Number` [src/passes/pass.cpp:61]().

For details, see [Emscripten Integration Tools](#4.2).

Sources: [src/passes/pass.cpp:180-186](), [src/passes/pass.cpp:128-130]()

## Specialized Tools

Binaryen includes several other tools for specific developer workflows:

*   **wasm-metadce**: Performs dead code elimination across the Wasm/JS boundary using a reachability graph [src/tools/wasm-metadce.cpp:1-20]().
*   **wasm-ctor-eval**: Evaluates WebAssembly global constructors at compile-time to reduce startup latency.
*   **wasm-split**: Splits a Wasm module into multiple files for deferred loading.
*   **wasm-merge**: Merges multiple Wasm modules into one [src/tools/wasm-merge.cpp:1-20]().
*   **wasm-reduce**: A test-case reducer that finds the smallest Wasm module that still triggers a specific bug or crash.

For details, see [Specialized Tools](#4.4).

Sources: [test/lit/help/wasm-metadce.test:1-18](), [src/tools/wasm-opt.cpp:1-40]()

## Common Optimization Passes

Tools that inherit from `OptimizationOptions` (like `wasm-opt`) have access to the full `PassRegistry`.

| Pass Name | Description | Source |
| :--- | :--- | :--- |
| `dce` | Removes unreachable code | [src/passes/pass.cpp:132-133]() |
| `inlining` | Inlines functions based on size thresholds | [src/passes/pass.cpp:141-143]() |
| `asyncify` | Allows pausing and resuming Wasm execution | [src/passes/pass.cpp:96-98]() |
| `coalesce-locals` | Reduces the number of locals by merging them | [src/passes/pass.cpp:112-114]() |
| `vacuum` | Removes obviously unnecessary instructions | [src/passes/pass.cpp:243-244]() |

Sources: [src/passes/pass.cpp:92-250](), [src/passes/passes.h:25-200]()

## Fuzzing Infrastructure

Binaryen includes a robust fuzzing system, primarily driven by `scripts/fuzz_opt.py`. This script uses `wasm-opt` with the `--translate-to-fuzz` (`-ttf`) flag to generate random valid modules and compare execution results across different optimization levels or between Binaryen's interpreter and a JS engine like V8.

```mermaid
flowchart LR
    fuzzOpt["scripts/fuzz_opt.py"]
    genInput["make_random_input"]
    ttf["wasm-opt -ttf"]
    execResults["ExecutionResults"]
    v8["V8 / D8 Shell"]
    
    fuzzOpt --> genInput
    genInput --> ttf
    ttf --> execResults
    execResults --> v8
    v8 -- "Compare" --> execResults
```

Sources: [scripts/fuzz_opt.py:1-26](), [scripts/fuzz_opt.py:106-109](), [src/tools/wasm-opt.cpp:173-180]()

---

# Page: wasm-opt: The WebAssembly Optimizer

# wasm-opt: The WebAssembly Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.h.in](config.h.in)
- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [src/pass.h](src/pass.h)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/support/command-line.cpp](src/support/command-line.cpp)
- [src/support/command-line.h](src/support/command-line.h)
- [src/support/file.cpp](src/support/file.cpp)
- [src/support/file.h](src/support/file.h)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/tool-options.h](src/tools/tool-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-features.h](src/wasm-features.h)
- [src/wasm-io.h](src/wasm-io.h)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [src/wasm/wasm-io.cpp](src/wasm/wasm-io.cpp)
- [test/lit/help/wasm-as.test](test/lit/help/wasm-as.test)
- [test/lit/help/wasm-ctor-eval.test](test/lit/help/wasm-ctor-eval.test)
- [test/lit/help/wasm-dis.test](test/lit/help/wasm-dis.test)
- [test/lit/help/wasm-emscripten-finalize.test](test/lit/help/wasm-emscripten-finalize.test)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm-reduce.test](test/lit/help/wasm-reduce.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/passes/strip-target-features_roundtrip_print-features_all-features.txt](test/passes/strip-target-features_roundtrip_print-features_all-features.txt)
- [test/unit/test_features.py](test/unit/test_features.py)

</details>



This page provides detailed technical documentation for `wasm-opt`, the primary command-line tool in the Binaryen toolchain. It is used for loading, optimizing, and transforming WebAssembly modules.

## Overview

`wasm-opt` is a comprehensive tool that serves as the main driver for Binaryen's optimization infrastructure. It can read both WebAssembly binary (`.wasm`) and text (`.wat`) formats, apply a sequence of optimization passes, and emit the result in either format.

Key responsibilities include:
- **Orchestration**: Managing the lifecycle of a `Module` from parsing to emission [src/tools/wasm-opt.cpp:17-20]().
- **Optimization**: Providing a high-level interface to the `PassRunner` and predefined optimization levels [src/tools/optimization-options.h:33-44]().
- **Validation**: Ensuring module integrity via `WasmValidator` at various stages of the pipeline [src/wasm-validator.h:51-67]().
- **Fuzzing Support**: Providing specialized modes like `--translate-to-fuzz` and `--fuzz-exec` for toolchain testing [src/tools/wasm-opt.cpp:138-215]().

Sources: [src/tools/wasm-opt.cpp:17-20](), [src/tools/optimization-options.h:33-44](), [src/wasm-validator.h:51-67](), [src/tools/wasm-opt.cpp:138-215]()

## Command-line Interface

### Optimization Levels
`wasm-opt` uses `OptimizationOptions` to map standard flags (like `-O3`) to specific `PassOptions` and default pass sequences.

| Flag | Description | Implementation Detail |
| :--- | :--- | :--- |
| `-O0` | No optimizations | Sets `optimizeLevel = 0`, `shrinkLevel = 0` [src/tools/optimization-options.h:104-112]() |
| `-O1` | Quick & useful opts | Sets `optimizeLevel = 1`, `shrinkLevel = 0` [src/tools/optimization-options.h:113-123]() |
| `-O2` | Standard opts | Sets `optimizeLevel = 2`, `shrinkLevel = 0` [src/tools/optimization-options.h:124-134]() |
| `-O3` | Aggressive opts | Sets `optimizeLevel = 3`, `shrinkLevel = 0` [src/tools/optimization-options.h:135-145]() |
| `-Os` | Focus on size | Sets `optimizeLevel = 2`, `shrinkLevel = 1` [src/tools/optimization-options.h:158-167]() |
| `-Oz` | Aggressive size | Sets `optimizeLevel = 2`, `shrinkLevel = 2` [src/tools/optimization-options.h:168-177]() |

### Specialized Flags
- `--converge` (`-c`): Continues running the pass sequence as long as the binary size decreases [src/tools/wasm-opt.cpp:132-137]().
- `--generate-stack-ir`: Enabled automatically at `-O2` or `-Os` to use Binaryen's StackIR for smaller binary output [src/tools/optimization-options.h:38-43]().
- `--closed-world`: Informs the optimizer that the module is not inspected by outside code, enabling aggressive GC and type optimizations [src/pass.h:112-135]().

Sources: [src/tools/optimization-options.h:33-177](), [src/tools/wasm-opt.cpp:132-137](), [src/pass.h:112-135]()

## Architecture and Data Flow

The `wasm-opt` execution flow transitions from raw input to an in-memory `Module` object, which is then processed by a `PassRunner`.

**Diagram: wasm-opt Internal Data Flow**

```mermaid
flowchart TD
    subgraph "Input Space"
        IN["Input File (.wasm/.wat)"] --> MR["ModuleReader"]
    end

    subgraph "Core Entity Space"
        MR --> MOD["wasm::Module"]
        MOD --> PR["wasm::PassRunner"]
        PR --> REG["wasm::PassRegistry"]
        REG -- "createPass()" --> P["wasm::Pass"]
        P -- "runOnFunction() / run()" --> MOD
    end

    subgraph "Validation & Analysis"
        MOD -- "validate()" --> VAL["wasm::WasmValidator"]
        MOD -- "execute()" --> INT["wasm::ModuleInstance (Interpreter)"]
    end

    subgraph "Output Space"
        MOD --> MW["ModuleWriter"]
        MW --> OUT["Output File"]
    end
```

Sources: [src/tools/wasm-opt.cpp:76-100](), [src/pass.h:34-65](), [src/wasm-validator.h:51-67](), [src/tools/optimization-options.h:28-68]()

## Pass Management

### The PassRegistry
The `PassRegistry` is a singleton that maintains a mapping of CLI strings to pass creator functions. All available optimizations must be registered here [src/pass.h:34-65]().

- `registerPass`: Standard registration for optimizations [src/passes/pass.cpp:44-49]().
- `registerTestPass`: Registers internal passes that are hidden from `--help` [src/passes/pass.cpp:51-56]().

### The PassRunner
The `PassRunner` is responsible for the actual execution of passes. It handles:
- **Parallelism**: Running function-parallel passes across multiple threads [src/pass.h:403-501]().
- **Lifecycle**: Managing `PassOptions` (like `optimizeLevel` and `shrinkLevel`) which passes query during execution [src/pass.h:137-251]().
- **StackIR**: Converting the IR to StackIR form for final optimizations before binary emission [src/tools/optimization-options.h:38-43]().

**Diagram: Pass Execution Hierarchy**

```mermaid
classDiagram
    class Pass {
        <<abstract>>
        +name: String
        +run(Module*)
        +runOnFunction(Module*, Function*)
        +isFunctionParallel() bool
    }
    class WalkerPass {
        <<template>>
        +walk(Expression*)
    }
    class PassRunner {
        +wasm: Module*
        +options: PassOptions
        +add(passName: String)
        +run()
    }
    class PassRegistry {
        -passInfos: Map
        +get() PassRegistry*
        +createPass(name: String) Pass*
    }

    Pass <|-- WalkerPass
    PassRunner o-- Pass : executes
    PassRegistry ..> Pass : instantiates
```

Sources: [src/pass.h:34-65](), [src/passes/pass.cpp:36-90](), [src/pass.h:137-251](), [src/tools/optimization-options.h:38-43]()

## wasm-metadce: Dead Code Elimination

While `wasm-opt` handles internal module optimization, `wasm-metadce` performs elimination across the host-module boundary.

- **Purpose**: DCE for a combined graph of WebAssembly and external entities (like JavaScript functions) [test/lit/help/wasm-metadce.test:5-14]().
- **Graph Format**: Accepts a JSON-like graph description where nodes represent imports, exports, or external roots [test/lit/help/wasm-metadce.test:19-47]().
- **Reachability**: It maps internal module dependencies to external names to identify exports that are never reachable from any external root [test/lit/help/wasm-metadce.test:10-14]().

Sources: [test/lit/help/wasm-metadce.test:1-47](), [src/tools/wasm-metadce.cpp:1-50]()

## Fuzzing and Testing Integration

`wasm-opt` includes significant infrastructure for differential fuzzing and automated bug finding, primarily driven by `scripts/fuzz_opt.py`.

- **Translate-to-Fuzz (`-ttf`)**: Generates a valid, random WebAssembly module from arbitrary input data [src/tools/wasm-opt.cpp:174-180]().
- **Fuzz Execution (`--fuzz-exec`)**: Executes the module using Binaryen's internal interpreter both before and after optimization to ensure no semantic regressions occurred [src/tools/wasm-opt.cpp:145-153]().
- **Differential Testing**: `fuzz_opt.py` compares the execution results of `wasm-opt` optimized code against engines like V8 (d8) or other WebAssembly runtimes [scripts/fuzz_opt.py:16-25]().

Sources: [src/tools/wasm-opt.cpp:145-180](), [scripts/fuzz_opt.py:1-100]()

---

# Page: Emscripten Integration Tools

# Emscripten Integration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/wasm2js.js](scripts/wasm2js.js)
- [src/passes/FuncCastEmulation.cpp](src/passes/FuncCastEmulation.cpp)
- [src/passes/InstrumentLocals.cpp](src/passes/InstrumentLocals.cpp)
- [src/passes/InstrumentMemory.cpp](src/passes/InstrumentMemory.cpp)
- [src/passes/LegalizeJSInterface.cpp](src/passes/LegalizeJSInterface.cpp)
- [src/passes/LogExecution.cpp](src/passes/LogExecution.cpp)
- [src/passes/PostEmscripten.cpp](src/passes/PostEmscripten.cpp)
- [src/passes/SafeHeap.cpp](src/passes/SafeHeap.cpp)
- [src/tools/wasm-emscripten-finalize.cpp](src/tools/wasm-emscripten-finalize.cpp)
- [src/wasm-emscripten.h](src/wasm-emscripten.h)
- [src/wasm/wasm-emscripten.cpp](src/wasm/wasm-emscripten.cpp)
- [test/lit/node/fuzz_shell_numeric_export.wast](test/lit/node/fuzz_shell_numeric_export.wast)
- [test/lit/passes/instrument-memory-gc.wast](test/lit/passes/instrument-memory-gc.wast)
- [test/lit/passes/legalize-and-prune-js-interface.wast](test/lit/passes/legalize-and-prune-js-interface.wast)
- [test/lit/passes/log-execution_arg.wast](test/lit/passes/log-execution_arg.wast)
- [test/lit/passes/post-emscripten-side-module.wast](test/lit/passes/post-emscripten-side-module.wast)
- [test/lit/passes/post-emscripten.wast](test/lit/passes/post-emscripten.wast)
- [test/passes/post-emscripten.txt](test/passes/post-emscripten.txt)
- [test/passes/post-emscripten.wast](test/passes/post-emscripten.wast)
- [test/passes/safe-heap_disable-simd.txt](test/passes/safe-heap_disable-simd.txt)
- [test/passes/safe-heap_disable-simd.wast](test/passes/safe-heap_disable-simd.wast)
- [test/passes/safe-heap_start-function.passes](test/passes/safe-heap_start-function.passes)
- [test/passes/safe-heap_start-function.txt](test/passes/safe-heap_start-function.txt)
- [test/passes/safe-heap_start-function.wast](test/passes/safe-heap_start-function.wast)

</details>



This document describes the tools and components in Binaryen that facilitate integration with the Emscripten compiler toolchain. These tools perform Emscripten-specific transformations on WebAssembly modules, including handling stack pointers, generating dynamic calls, legalizing the JavaScript interface, and instrumenting code for debugging or safety.

## Overview

Binaryen provides specialized tools and passes that prepare WebAssembly modules for optimal execution in Emscripten's runtime environment. These tools bridge the gap between raw compiler output and the requirements of the Emscripten JavaScript glue code.

### Relationship to Other Binaryen Components

**Diagram: Emscripten Integration Position in Binaryen Architecture**

```mermaid
graph TD
    subgraph "BinaryenCore"
        IR["Wasm IR (wasm.h)"]
        PassFramework["Optimization Framework (pass.cpp)"]
    end
    
    subgraph "EmscriptenIntegrationTools"
        EmscriptenFinalize["wasm-emscripten-finalize Tool"]
        GlueGenerator["EmscriptenGlueGenerator Class"]
        PostEmscripten["PostEmscripten Pass"]
        LegalizeJS["LegalizeJSInterface Pass"]
    end
    
    subgraph "External"
        Emscripten["Emscripten Compiler"]
        WebOutput["Web Application (JS+Wasm)"]
    end
    
    IR --> PassFramework
    IR --> GlueGenerator
    PassFramework --> EmscriptenFinalize
    GlueGenerator --> EmscriptenFinalize
    PostEmscripten --> PassFramework
    LegalizeJS --> PassFramework
    
    Emscripten -- "generates Wasm" --> EmscriptenFinalize
    EmscriptenFinalize -- "finalized Wasm" --> WebOutput
```

Sources: [src/wasm-emscripten.h:30-49](), [src/tools/wasm-emscripten-finalize.cpp:18-19](), [src/passes/PostEmscripten.cpp:208-210]()

## The wasm-emscripten-finalize Tool

The `wasm-emscripten-finalize` tool is a command-line utility used as the final step in the Emscripten compilation pipeline to perform transformations that are only valid for or required by Emscripten output.

### Command-line Options

The tool supports numerous options to control how WebAssembly modules are processed:

| Option | Description |
|--------|-------------|
| `--output` (`-o`) | Specify output file |
| `--debuginfo` (`-g`) | Emit names section in WebAssembly binary |
| `--dwarf` | Update DWARF debug info |
| `--emit-text` (`-S`) | Emit text format instead of binary |
| `--side-module` | Process input as an Emscripten side module |
| `--no-legalize-javascript-ffi` (`-nj`) | Skip legalization of JavaScript FFI |
| `--bigint` (`-bi`) | Assume JS will use WebAssembly/JS BigInt integration |
| `--check-stack-overflow` | Add stack overflow checks |
| `--standalone-wasm` | Emit a WebAssembly file with minimal JS dependencies |
| `--minimize-wasm-changes` | Modify the wasm as little as possible |
| `--no-dyncalls` | Don't generate dynamic call handling |
| `--dyncalls-i64` | Only generate i64 dynamic calls |

Sources: [src/tools/wasm-emscripten-finalize.cpp:61-181]()

## Key Integration Passes

### LegalizeJSInterface

Since JavaScript does not natively support WebAssembly `i64` values (without BigInt), this pass transforms `i64` parameters and results in imports and exports into pairs of `i32`.

- **Exports**: For each illegal export, a legalized stub is created that takes/returns `i32` pairs and thunks to the original function. [src/passes/LegalizeJSInterface.cpp:69-98]()
- **Imports**: Illegal imports are replaced with calls to legalized stubs. The pass also handles `ref.func` references to these imports. [src/passes/LegalizeJSInterface.cpp:108-158]()
- **TempRet0**: Uses `setTempRet0` and `getTempRet0` to handle the high 32 bits of a 64-bit return value. [src/passes/LegalizeJSInterface.cpp:47-55]()

### PostEmscripten

This pass performs miscellaneous optimizations and cleanups specific to Emscripten.

- **Invoke Optimization**: Optimizes `invoke_*` imports (used for C++ exception handling) by devirtualizing them if the target is known and safe. [src/passes/PostEmscripten.cpp:41-43]()
- **EM_JS Cleanup**: Removes `__em_js__` and `__em_lib_deps_` exports after they have been processed by the Emscripten toolchain. [src/passes/PostEmscripten.cpp:187-204]()
- **Data Segment Removal**: Can remove specific data segments between provided start and end symbols. [src/passes/PostEmscripten.cpp:144-185]()

### SafeHeap

Instruments the module to check for incorrect heap access, such as null pointer dereferences or unaligned access.

- **Instrumentation**: Replaces `load` and `store` instructions with calls to helper functions like `SAFE_HEAP_LOAD_*` and `SAFE_HEAP_STORE_*`. [src/passes/SafeHeap.cpp:97-124]()
- **Exclusion**: Avoids instrumenting the module `start` function and functions it calls to prevent issues during memory initialization. [src/passes/SafeHeap.cpp:169-171]()

## Implementation Details

### EmscriptenGlueGenerator

The `EmscriptenGlueGenerator` class is the primary engine for generating the "glue" required for Emscripten runtime compatibility.

**Diagram: EmscriptenGlueGenerator Data Flow**

```mermaid
graph TD
    Module["Module (wasm.h)"] --> EGG["EmscriptenGlueGenerator"]
    Options["Finalize Options"] --> EGG
    
    subgraph "Core Logic"
        EGG --> SP["getStackPointerGlobal()"]
        EGG --> INV["fixInvokeFunctionNames()"]
    end
    
    subgraph "Code Entities"
        SP -- "finds" --> STACK_POINTER["STACK_POINTER Global"]
        INV -- "modifies" --> InvokeImports["invoke_* Function Imports"]
    end
```

Sources: [src/wasm-emscripten.h:30-49](), [src/wasm-emscripten.cpp:42-51]()

### StringConstantTracker

A utility class used to find data for `ASM`/`EM_JS` constants within the module's data segments.

- **Implementation**: It calculates segment offsets by traversing `memory.init` instructions (for bulk memory) or checking constant offsets. [src/wasm-emscripten.cpp:108-160]()
- **Functionality**: `stringAtAddr(Address address)` returns the raw character data at a specific memory address by mapping it to the correct `DataSegment`. [src/wasm-emscripten.cpp:92-103]()

### FuncCastEmulation

This pass instruments indirect calls (`call_indirect`) to work even if a function pointer was cast incorrectly (e.g., calling a function with 2 params as if it had 3).

- **ABI**: It enforces a fixed ABI where all indirect calls use a specific number of `i64` parameters and return an `i64`. [src/passes/FuncCastEmulation.cpp:18-29]()
- **Thunks**: Generates thunk functions for every function in the table to convert between the actual function signature and the emulated ABI. [src/passes/FuncCastEmulation.cpp:191-210]()

## Code Entity Mapping

**Diagram: System Names to Code Entities**

```mermaid
graph LR
    subgraph "Logic Space"
        JS_Legalization["JS Legalization"]
        Heap_Safety["Heap Safety Checks"]
        Local_Instrumentation["Local Monitoring"]
        String_Tracking["String/Metadata Tracking"]
    end

    subgraph "Code Entity Space"
        JS_Legalization --> LegalizeJSInterface["LegalizeJSInterface (LegalizeJSInterface.cpp)"]
        Heap_Safety --> SafeHeap["SafeHeap (SafeHeap.cpp)"]
        Local_Instrumentation --> InstrumentLocals["InstrumentLocals (InstrumentLocals.cpp)"]
        String_Tracking --> StringConstantTracker["StringConstantTracker (wasm-emscripten.cpp)"]
    end
```

Sources: [src/passes/LegalizeJSInterface.cpp:57](), [src/passes/SafeHeap.cpp:154](), [src/passes/InstrumentLocals.cpp:70](), [src/wasm-emscripten.cpp:88]()

### Utility Functions Summary

| Function | File | Purpose |
|----------|------|---------|
| `getStackPointerGlobal` | `wasm-emscripten.cpp` | Finds the global used for the stack pointer. |
| `addExportedFunction` | `wasm-emscripten.cpp` | Helper to add and export a function. |
| `escape` | `wasm-emscripten.cpp` | Escapes strings for inclusion in JS code. |
| `toABI` / `fromABI` | `FuncCastEmulation.cpp` | Converts values to/from the emulated `i64` ABI. |

Sources: [src/wasm-emscripten.cpp:36-51](), [src/wasm-emscripten.cpp:55-86](), [src/passes/FuncCastEmulation.cpp:42-113]()

---

# Page: wasm2js: WebAssembly to JavaScript

# wasm2js: WebAssembly to JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/abi/js.h](src/abi/js.h)
- [src/asmjs/shared-constants.cpp](src/asmjs/shared-constants.cpp)
- [src/asmjs/shared-constants.h](src/asmjs/shared-constants.h)
- [src/emscripten-optimizer/optimizer-shared.cpp](src/emscripten-optimizer/optimizer-shared.cpp)
- [src/emscripten-optimizer/optimizer.h](src/emscripten-optimizer/optimizer.h)
- [src/emscripten-optimizer/parser.cpp](src/emscripten-optimizer/parser.cpp)
- [src/emscripten-optimizer/parser.h](src/emscripten-optimizer/parser.h)
- [src/emscripten-optimizer/simple_ast.cpp](src/emscripten-optimizer/simple_ast.cpp)
- [src/emscripten-optimizer/simple_ast.h](src/emscripten-optimizer/simple_ast.h)
- [src/ir/effects.cpp](src/ir/effects.cpp)
- [src/ir/effects.h](src/ir/effects.h)
- [src/support/safe_integer.cpp](src/support/safe_integer.cpp)
- [src/support/safe_integer.h](src/support/safe_integer.h)
- [src/tools/wasm2js.cpp](src/tools/wasm2js.cpp)
- [src/wasm2js.h](src/wasm2js.h)
- [test/lit/passes/simplify-locals-atomic-effects.wast](test/lit/passes/simplify-locals-atomic-effects.wast)
- [test/lit/passes/vacuum-gc-atomics.wast](test/lit/passes/vacuum-gc-atomics.wast)
- [test/passes/remove-non-js-ops.txt](test/passes/remove-non-js-ops.txt)
- [test/wasm2js/atomics_32.2asm.js](test/wasm2js/atomics_32.2asm.js)
- [test/wasm2js/atomics_32.2asm.js.opt](test/wasm2js/atomics_32.2asm.js.opt)
- [test/wasm2js/atomics_32.wast](test/wasm2js/atomics_32.wast)
- [test/wasm2js/br.2asm.js](test/wasm2js/br.2asm.js)
- [test/wasm2js/br_table.2asm.js](test/wasm2js/br_table.2asm.js)
- [test/wasm2js/br_table_temp.2asm.js](test/wasm2js/br_table_temp.2asm.js)
- [test/wasm2js/bulk-memory.2asm.js](test/wasm2js/bulk-memory.2asm.js)
- [test/wasm2js/bulk-memory.2asm.js.opt](test/wasm2js/bulk-memory.2asm.js.opt)
- [test/wasm2js/deterministic.2asm.js](test/wasm2js/deterministic.2asm.js)
- [test/wasm2js/deterministic.2asm.js.opt](test/wasm2js/deterministic.2asm.js.opt)
- [test/wasm2js/dynamicLibrary.2asm.js](test/wasm2js/dynamicLibrary.2asm.js)
- [test/wasm2js/dynamicLibrary.2asm.js.opt](test/wasm2js/dynamicLibrary.2asm.js.opt)
- [test/wasm2js/emscripten-grow-no.2asm.js](test/wasm2js/emscripten-grow-no.2asm.js)
- [test/wasm2js/emscripten-grow-no.2asm.js.opt](test/wasm2js/emscripten-grow-no.2asm.js.opt)
- [test/wasm2js/emscripten-grow-no.wast](test/wasm2js/emscripten-grow-no.wast)
- [test/wasm2js/emscripten-grow-yes.2asm.js](test/wasm2js/emscripten-grow-yes.2asm.js)
- [test/wasm2js/emscripten-grow-yes.2asm.js.opt](test/wasm2js/emscripten-grow-yes.2asm.js.opt)
- [test/wasm2js/emscripten-grow-yes.wast](test/wasm2js/emscripten-grow-yes.wast)
- [test/wasm2js/emscripten.2asm.js](test/wasm2js/emscripten.2asm.js)
- [test/wasm2js/emscripten.2asm.js.opt](test/wasm2js/emscripten.2asm.js.opt)
- [test/wasm2js/emscripten.wast](test/wasm2js/emscripten.wast)
- [test/wasm2js/endianness.2asm.js](test/wasm2js/endianness.2asm.js)
- [test/wasm2js/f32.2asm.js](test/wasm2js/f32.2asm.js)
- [test/wasm2js/fac.2asm.js](test/wasm2js/fac.2asm.js)
- [test/wasm2js/float_misc.2asm.js](test/wasm2js/float_misc.2asm.js)
- [test/wasm2js/func-ptr-offset.2asm.js](test/wasm2js/func-ptr-offset.2asm.js)
- [test/wasm2js/func_ptrs.2asm.js](test/wasm2js/func_ptrs.2asm.js)
- [test/wasm2js/grow-memory-tricky.2asm.js](test/wasm2js/grow-memory-tricky.2asm.js)
- [test/wasm2js/grow_memory.2asm.js](test/wasm2js/grow_memory.2asm.js)
- [test/wasm2js/i32.2asm.js](test/wasm2js/i32.2asm.js)
- [test/wasm2js/i64-ctz.2asm.js](test/wasm2js/i64-ctz.2asm.js)
- [test/wasm2js/int_exprs.2asm.js](test/wasm2js/int_exprs.2asm.js)
- [test/wasm2js/labels.2asm.js](test/wasm2js/labels.2asm.js)
- [test/wasm2js/left-to-right.2asm.js](test/wasm2js/left-to-right.2asm.js)
- [test/wasm2js/stack-modified.2asm.js](test/wasm2js/stack-modified.2asm.js)
- [test/wasm2js/switch.2asm.js](test/wasm2js/switch.2asm.js)
- [test/wasm2js/traps.2asm.js](test/wasm2js/traps.2asm.js)
- [test/wasm2js/unaligned.2asm.js](test/wasm2js/unaligned.2asm.js)
- [test/wasm2js/unary-ops.2asm.js](test/wasm2js/unary-ops.2asm.js)

</details>



## Purpose and Scope

This document describes the wasm2js system, a tool that translates WebAssembly (wasm) modules into JavaScript. It provides a fallback mechanism for environments where WebAssembly isn't supported, allowing wasm code to run by converting it to functionally equivalent JavaScript. The tool aims to produce JavaScript that closely resembles asm.js style code with a focus on performance.

wasm2js is part of the Binaryen toolchain and is designed to work both as a standalone command-line tool and as a component that can be integrated into other tools like Emscripten.

Sources: [src/wasm2js.h:17-20](), [src/tools/wasm2js.cpp:17-20]()

## System Overview

### Architecture of wasm2js

```mermaid
graph TD
    subgraph "wasm2js System"
        Input["WebAssembly Module\n(.wasm/.wat)"] --> Preprocessing
        Preprocessing --> IRTransformation["IR Transformation"]
        IRTransformation --> JSGeneration["JS Generation"]
        JSGeneration --> Optimization
        Optimization --> Output["JavaScript Output\n(.js)"]
    end

    subgraph "Preprocessing"
        OptimizeForJS["OptimizeForJS Pass\n(SubInt32 -> AddInt32)"]
        LowerNonJSOps["Lower Non-JS Operations"]
        Flatten["Flatten Control Flow"]
        I64ToI32["Convert i64 to i32"]
        OptimizeForJS --> LowerNonJSOps
        LowerNonJSOps --> Flatten
        Flatten --> I64ToI32
    end

    subgraph "IR Transformation"
        Wasm2JSBuilder["Wasm2JSBuilder\nProcesses Module/Functions"]
        ProcessExpressions["Process Expressions"]
        NameMangling["Name Mangling\n(fromName)"]
        Wasm2JSBuilder --> ProcessExpressions
        Wasm2JSBuilder --> NameMangling
    end

    subgraph "Optimization"
        OptimizeJS["optimizeJS\n(Post-process Ref AST)"]
        RemoveOrZero["removeOrZero"]
        RemovePlus["removePlus"]
        OptimizeHeap["optimizeHeapAccess"]
        OptimizeJS --> RemoveOrZero
        RemoveOrZero --> RemovePlus
        RemovePlus --> OptimizeHeap
    end
```

Sources: [src/wasm2js.h:148-202](), [src/tools/wasm2js.cpp:36-63](), [src/tools/wasm2js.cpp:144-244]()

### Core Components

The wasm2js system consists of several key components that work together to transform WebAssembly code into JavaScript. It utilizes the `cashew` library for JavaScript AST manipulation, specifically the `Ref` and `Value` types.

```mermaid
classDiagram
    class Wasm2JSBuilder {
        +Flags flags
        +PassOptions options
        +processWasm(Module*, Name) Ref
        +processFunction(Module*, Function*, bool) Ref
        +processExpression(Expression*, Module*, Function*, bool) Ref
        +fromName(Name, NameScope) IString
        +getTemp(Type, Function*) IString
        -addBasics(Ref, Module*)
        -addTable(Ref, Module*)
        -addExports(Ref, Module*)
    }
    
    class Flags {
        +bool debug
        +bool pedantic
        +bool allowAsserts
        +bool emscripten
        +bool deterministic
        +std::string symbolsFile
    }
    
    class NameScope {
        <<enumeration>>
        Export
        Top
        Local
        Label
    }
    
    class ValueBuilder {
        +makeNum(double) Ref
        +makeName(IString) Ref
        +makeBinary(Ref, IString, Ref) Ref
        +makeCall(IString, ...) Ref
    }
    
    Wasm2JSBuilder -- Flags : contains
    Wasm2JSBuilder -- NameScope : uses
    Wasm2JSBuilder ..> ValueBuilder : uses for AST
```

Sources: [src/wasm2js.h:139-170](), [src/wasm2js.h:207-225](), [src/emscripten-optimizer/simple_ast.h:52-78](), [src/emscripten-optimizer/optimizer-shared.cpp:33-101]()

## Conversion Process

### Preprocessing WebAssembly for JavaScript Conversion

Before translation, wasm2js applies several preprocessing steps. A notable internal pass is `OptimizeForJS`, which converts operations like `x - -c` to `x + c` because JavaScript source is smaller for the latter, whereas WebAssembly prefers negative LEB128 constants.

Sources: [src/tools/wasm2js.cpp:37-63]()

### Translation Process

The `Wasm2JSBuilder` class handles the translation from WebAssembly IR to JavaScript AST (represented as `cashew::Ref`). The translation logic specifically sets `options.targetJS = true` and `options.ignoreImplicitTraps = true` when optimization is enabled to prevent cycles in lowering.

Sources: [src/wasm2js.h:174-185](), [src/wasm2js.h:187-198]()

### JavaScript Output Structure

The generated JavaScript follows a structure that mimics asm.js. It includes scratch buffers for type reinterpretation (e.g., `i32ScratchView`, `f64ScratchView`) and helper functions for memory initialization using base64 decoding.

Sources: [test/wasm2js/left-to-right.2asm.js:4-27](), [test/wasm2js/emscripten.2asm.js:12-26]()

## Key Translation Components

### Name Management

The `NameScope` enum ensures that identifiers are unique within their context while remaining consistent.

| NameScope | Purpose | Implementation Detail |
|-----------|---------|-----------------------|
| `Export` | Module exports | Mangled via `asmangle` |
| `Top` | Functions and globals | Tracked in `topNames` |
| `Local` | Function locals | Tracked in `localNames` |
| `Label` | Control flow labels | Tracked in `labelNames` |

Sources: [src/wasm2js.h:139-146](), [src/wasm2js.h:245-301]()

### Memory and Table Handling

Memory is handled via a set of `TypedArray` views on a single `ArrayBuffer`.
* **Buffer Views**: `HEAP8`, `HEAP16`, `HEAP32`, `HEAPU8`, `HEAPU16`, `HEAPU32`, `HEAPF32`, `HEAPF64`.
* **Legalization**: The tool uses `ABI::wasm2js` helpers for scratch loads and stores to handle operations that require bit-level reinterpretation (e.g., `SCRATCH_LOAD_I32`).

Sources: [src/wasm2js.h:107-127](), [src/asmjs/shared-constants.cpp:104-123](), [test/wasm2js/left-to-right.2asm.js:30-40]()

### Expression Translation

Expression translation is performed by `processExpression`. It handles:
1. **Temps**: Managed via `getTemp(Type type, Function* func)` and `freeTemp`.
2. **Coercions**: Uses `makeJsCoercion` to ensure correct JavaScript semantics (e.g., `| 0` for integers, `+` prefix for doubles, `Math.fround` for floats).
3. **Signing**: `makeSigning` applies `| 0` for signed integers and `>>> 0` for unsigned.

Sources: [src/wasm2js.h:207-232](), [src/emscripten-optimizer/optimizer-shared.cpp:108-140]()

## Optimization Techniques

### Post-translation JavaScript Optimizations

The `optimizeJS` function in `src/tools/wasm2js.cpp` performs a recursive traversal of the `cashew` AST to clean up the generated code:

* **Coercion Removal**: `removeOrZero` and `removePlus` strip redundant `| 0` and `+` markers when the context already guarantees the type (e.g., inside a bitwise AND).
* **Heap Access Folding**: `optimizeHeapAccess` identifies patterns like `HEAP32[index >> 2]` and optimizes the indexing logic.
* **Math Folding**: Simplifies nested `Math.fround` calls.

Sources: [src/tools/wasm2js.cpp:146-244](), [src/tools/wasm2js.cpp:251-293]()

## Command-line Tool

The `wasm2js` tool (defined in `src/tools/wasm2js.cpp`) provides a CLI for the conversion process.

| Option | Description |
|--------|-------------|
| `--emscripten` | Generates `asmFunc` wrapper and Emscripten-specific markers. |
| `--deterministic` | Ensures predictable trapping and initialization. |
| `--symbols-file` | Maps JS identifiers back to original Wasm names. |

Sources: [src/tools/wasm2js.cpp:843-910]()

## Emscripten Integration

When the `emscripten` flag is active, `Wasm2JSBuilder` emits code tailored for the Emscripten loader:
* **Function Markers**: Emits `// EMSCRIPTEN_START_FUNCS` and `// EMSCRIPTEN_END_FUNCS`.
* **Memory Initialization**: Emits `initActiveSegments` which uses `base64DecodeToExistingUint8Array` to populate the `bufferView`.
* **Traps**: Emits `wasm2js_trap` which throws a JavaScript `Error`.

Sources: [src/wasm2js.h:521-542](), [test/wasm2js/emscripten.2asm.js:23-27](), [test/wasm2js/emscripten.2asm.js:53-207]()

---

# Page: Specialized Tools

# Specialized Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/module-splitting.cpp](src/ir/module-splitting.cpp)
- [src/ir/module-splitting.h](src/ir/module-splitting.h)
- [src/parser/CMakeLists.txt](src/parser/CMakeLists.txt)
- [src/parser/context-decls.cpp](src/parser/context-decls.cpp)
- [src/parser/context-defs.cpp](src/parser/context-defs.cpp)
- [src/parser/lexer.h](src/parser/lexer.h)
- [src/parser/wast-parser.cpp](src/parser/wast-parser.cpp)
- [src/parser/wat-parser.cpp](src/parser/wat-parser.cpp)
- [src/parser/wat-parser.h](src/parser/wat-parser.h)
- [src/shell-interface.h](src/shell-interface.h)
- [src/support/delta_debugging.h](src/support/delta_debugging.h)
- [src/support/timing.h](src/support/timing.h)
- [src/tools/CMakeLists.txt](src/tools/CMakeLists.txt)
- [src/tools/wasm-ctor-eval.cpp](src/tools/wasm-ctor-eval.cpp)
- [src/tools/wasm-merge.cpp](src/tools/wasm-merge.cpp)
- [src/tools/wasm-reduce/CMakeLists.txt](src/tools/wasm-reduce/CMakeLists.txt)
- [src/tools/wasm-reduce/wasm-reduce.cpp](src/tools/wasm-reduce/wasm-reduce.cpp)
- [src/tools/wasm-shell.cpp](src/tools/wasm-shell.cpp)
- [src/tools/wasm-split/instrumenter.cpp](src/tools/wasm-split/instrumenter.cpp)
- [src/tools/wasm-split/instrumenter.h](src/tools/wasm-split/instrumenter.h)
- [src/tools/wasm-split/split-options.cpp](src/tools/wasm-split/split-options.cpp)
- [src/tools/wasm-split/split-options.h](src/tools/wasm-split/split-options.h)
- [src/tools/wasm-split/wasm-split.cpp](src/tools/wasm-split/wasm-split.cpp)
- [test/example/module-splitting.cpp](test/example/module-splitting.cpp)
- [test/example/module-splitting.txt](test/example/module-splitting.txt)
- [test/gtest/CMakeLists.txt](test/gtest/CMakeLists.txt)
- [test/gtest/delta_debugging.cpp](test/gtest/delta_debugging.cpp)
- [test/gtest/leaves.cpp](test/gtest/leaves.cpp)
- [test/gtest/wat-lexer.cpp](test/gtest/wat-lexer.cpp)
- [test/lit/help/wasm-merge.test](test/lit/help/wasm-merge.test)
- [test/lit/help/wasm-split.test](test/lit/help/wasm-split.test)
- [test/lit/merge/start-return.wat](test/lit/merge/start-return.wat)
- [test/lit/merge/start-return.wat.second](test/lit/merge/start-return.wat.second)
- [test/lit/merge/start3.wat](test/lit/merge/start3.wat)
- [test/lit/merge/start3.wat.second](test/lit/merge/start3.wat.second)
- [test/lit/merge/start3.wat.third](test/lit/merge/start3.wat.third)
- [test/lit/wasm-reduce/reduce-validation-error.wast](test/lit/wasm-reduce/reduce-validation-error.wast)
- [test/lit/wasm-split/basic.wast](test/lit/wasm-split/basic.wast)
- [test/lit/wasm-split/exact.wast](test/lit/wasm-split/exact.wast)
- [test/lit/wasm-split/global-reffunc.wast](test/lit/wasm-split/global-reffunc.wast)
- [test/lit/wasm-split/global-reffunc2.wast](test/lit/wasm-split/global-reffunc2.wast)
- [test/lit/wasm-split/instrument-in-secondary-memory-custom-names.wast](test/lit/wasm-split/instrument-in-secondary-memory-custom-names.wast)
- [test/lit/wasm-split/instrument-in-secondary-memory.wast](test/lit/wasm-split/instrument-in-secondary-memory.wast)
- [test/lit/wasm-split/multi-split-escape-names.wast](test/lit/wasm-split/multi-split-escape-names.wast)
- [test/lit/wasm-split/multi-split-options.wast](test/lit/wasm-split/multi-split-options.wast)
- [test/lit/wasm-split/multi-split.wast](test/lit/wasm-split/multi-split.wast)
- [test/lit/wasm-split/no-placeholders.wast](test/lit/wasm-split/no-placeholders.wast)
- [test/lit/wasm-split/passive.wast](test/lit/wasm-split/passive.wast)
- [test/lit/wasm-split/ref.func.wast](test/lit/wasm-split/ref.func.wast)
- [test/lit/wasm-split/segments.wast](test/lit/wasm-split/segments.wast)
- [test/lit/wasm-split/split-module-items.wast](test/lit/wasm-split/split-module-items.wast)
- [test/lit/wasm-split/table64-const-offset.wast](test/lit/wasm-split/table64-const-offset.wast)
- [test/lit/wasm-split/table64-global-offset.wast](test/lit/wasm-split/table64-global-offset.wast)
- [test/lit/wasm-split/trampoline.wast](test/lit/wasm-split/trampoline.wast)
- [test/lit/wasm-split/transitive-globals.wast](test/lit/wasm-split/transitive-globals.wast)
- [test/lit/wasm-split/trapping-global.wast](test/lit/wasm-split/trapping-global.wast)
- [test/reduce/gc.wast](test/reduce/gc.wast)
- [test/reduce/gc.wast.txt](test/reduce/gc.wast.txt)

</details>



Binaryen includes a suite of specialized command-line tools designed for advanced WebAssembly manipulation tasks such as compile-time execution, module partitioning, merging, and test case reduction. These tools leverage the core IR and optimization infrastructure to provide high-level transformations.

## wasm-ctor-eval: Compile-time Evaluation

`wasm-ctor-eval` executes WebAssembly functions at compile time and captures their side effects (specifically memory and global state changes) into the module. This is primarily used to speed up application startup by pre-calculating global constructors.

### Implementation and Data Flow

The tool uses the `wasm-interpreter.h` infrastructure to execute code. It defines an `EvallingModuleRunner` [src/tools/wasm-ctor-eval.cpp:182-190]() which inherits from `ModuleRunnerBase`.

1.  **Import Handling**: It uses `EvallingImportResolver` [src/tools/wasm-ctor-eval.cpp:69-71]() to handle external dependencies.
2.  **State Capture**: If evaluation is successful, the tool serializes the modified memory and global values back into the `wasm::Module` [src/tools/wasm-ctor-eval.cpp:20-22]().
3.  **Limitations**: Evaluation fails if the code attempts to call imported functions (except known stubs), access imported tables, or perform non-deterministic operations [src/tools/wasm-ctor-eval.cpp:81-84]().

**Entity Mapping: wasm-ctor-eval Execution**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Constructor Functions"]
        B["Compile-time Interpreter"]
        C["Module State Update"]
    end

    subgraph "Code Entity Space"
        A1["wasm::Function"]
        B1["wasm::EvallingModuleRunner"]
        B2["wasm::ModuleRunnerBase"]
        C1["wasm::MemoryUtils"]
        C2["wasm::Global"]
    end

    A --> A1
    B --> B1
    B1 -- "inherits" --> B2
    C --> C1
    C --> C2
    B1 -- "evaluates" --> A1
    B1 -- "updates" --> C2
```
Sources: [src/tools/wasm-ctor-eval.cpp:18-24](), [src/tools/wasm-ctor-eval.cpp:182-201]()

## wasm-split: Module Partitioning

`wasm-split` is used to split a single WebAssembly module into a **primary** module and one or more **secondary** modules. This allows for deferred loading of code that is not needed during initial startup.

### Splitting Process
The logic is encapsulated in `src/ir/module-splitting.cpp`. The process follows these technical steps:
1.  **Deferred Function Migration**: Functions identified as "secondary" are moved to new `Module` instances [src/ir/module-splitting.cpp:21-22]().
2.  **Trampoline Generation**: For every secondary function exported by the primary, a trampoline is created in the primary module that performs an indirect call [src/ir/module-splitting.cpp:24-27]().
3.  **Table Slot Management**: The `TableSlotManager` class manages the allocation of slots in the dispatch table to allow the primary module to call into secondary modules once they are loaded [src/ir/module-splitting.cpp:104-124]().
4.  **Placeholder Injection**: Direct calls from primary to secondary functions are rewritten as indirect calls to placeholder functions [src/ir/module-splitting.cpp:37-40]().

### Instrumentation Mode
`wasm-split` can also instrument a module to generate a profile. It uses an `Instrumenter` pass [src/tools/wasm-split/wasm-split.cpp:133-134]() to add code that records which functions are executed. This profile is later used to guide the actual splitting process [src/tools/wasm-split/wasm-split.cpp:174-178]().

**Logic Flow: Module Splitting**

```mermaid
sequenceDiagram
    participant P as Primary Module
    participant TSM as TableSlotManager
    participant S as Secondary Module
    
    Note over P, S: wasm::ModuleSplitting::split()
    P->>S: Move defined functions [src/ir/module-splitting.cpp:21]
    TSM->>P: Allocate Table Slots [src/ir/module-splitting.cpp:129]
    P->>P: Replace Direct Calls with Indirect [src/ir/module-splitting.cpp:37]
    S->>S: Create Dispatch Segments [src/ir/module-splitting.cpp:46]
    Note over P, S: Restore semantics via Table mutation at runtime
```
Sources: [src/ir/module-splitting.cpp:17-49](), [src/tools/wasm-split/wasm-split.cpp:112-140]()

## wasm-merge: Module Bundling

`wasm-merge` connects multiple WebAssembly modules by "fusing" imports in one module to exports in another at compile time [src/tools/wasm-merge.cpp:17-22]().

### Key Features
*   **Fusing**: If module A imports `foo.bar` and module B (named `foo`) exports `bar`, the import is replaced with a direct reference to the internal function in B [src/tools/wasm-merge.cpp:37-41]().
*   **Conflict Resolution**: It supports different `ExportMergeMode` settings: `ErrorOnExportConflicts`, `RenameExportConflicts`, or `SkipExportConflicts` [src/tools/wasm-merge.cpp:129-145]().
*   **Start Functions**: If multiple modules have start functions, they are collected and executed in the order the modules were merged [src/tools/wasm-merge.cpp:85-88]().

Sources: [src/tools/wasm-merge.cpp:1-109]()

## wasm-reduce: Test Case Reduction

`wasm-reduce` implements a "delta debugging" algorithm to find the smallest possible WebAssembly module that still triggers a specific behavior (e.g., a crash or a specific output) [src/tools/wasm-reduce/wasm-reduce.cpp:18-23]().

### Reduction Loop
1.  **Execution**: It runs a user-provided command on the current module and captures the `ProgramResult` (exit code and stdout) [src/tools/wasm-reduce/wasm-reduce.cpp:90-96]().
2.  **Transformation**: It applies various reduction passes (removing functions, simplifying expressions, reducing global initializers) [src/tools/wasm-reduce/wasm-reduce.cpp:18-24]().
3.  **Validation**: After each reduction, it checks if the `ProgramResult` matches the original "interesting" result [src/tools/wasm-reduce/wasm-reduce.cpp:200-205]().

Sources: [src/tools/wasm-reduce/wasm-reduce.cpp:18-47](), [src/tools/wasm-reduce/wasm-reduce.cpp:90-211]()

## wasm-shell: Execution Environment

`wasm-shell` is a standalone WebAssembly interpreter shell. It is primarily used for running spec tests and debugging the `wasm-interpreter.h` implementation.

### Architecture
*   **WAST Scripting**: It parses `.wast` files containing assertions and actions using `WASTScript` [src/tools/wasm-shell.cpp:58-60]().
*   **External Interface**: It implements `ShellExternalInterface` [src/shell-interface.h:36](), which provides the interpreter with host-side capabilities like memory management and `spectest` imports [src/shell-interface.h:99-102]().
*   **Module Linkage**: It maintains a map of `linkedInstances` to allow modules to import from one another during execution [src/tools/wasm-shell.cpp:49-50]().

**Entity Mapping: wasm-shell Components**

```mermaid
graph LR
    subgraph "Natural Language Space"
        S["Script Runner"]
        I["Interpreter Core"]
        E["Host Environment"]
    end

    subgraph "Code Entity Space"
        S1["wasm::Shell"]
        I1["wasm::ModuleRunner"]
        E1["wasm::ShellExternalInterface"]
        P1["wasm::WATParser::WASTScript"]
    end

    S --> S1
    I --> I1
    E --> E1
    S1 -- "executes" --> P1
    S1 -- "instantiates" --> I1
    I1 -- "calls into" --> E1
```
Sources: [src/tools/wasm-shell.cpp:41-56](), [src/shell-interface.h:36-63](), [src/tools/wasm-shell.cpp:171-197]()

---

# Page: APIs

# APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binaryen-c.cpp](src/binaryen-c.cpp)
- [src/binaryen-c.h](src/binaryen-c.h)
- [src/js/binaryen.js-post.js](src/js/binaryen.js-post.js)
- [test/binaryen.js/expressions.js](test/binaryen.js/expressions.js)
- [test/binaryen.js/expressions.js.txt](test/binaryen.js/expressions.js.txt)
- [test/binaryen.js/kitchen-sink.js](test/binaryen.js/kitchen-sink.js)
- [test/binaryen.js/kitchen-sink.js.txt](test/binaryen.js/kitchen-sink.js.txt)
- [test/example/c-api-kitchen-sink.c](test/example/c-api-kitchen-sink.c)
- [test/example/c-api-kitchen-sink.txt](test/example/c-api-kitchen-sink.txt)

</details>



This page provides a detailed overview of Binaryen's programming interfaces, which enable developers to programmatically create, manipulate, and optimize WebAssembly modules. These APIs serve as the foundation for integrating Binaryen's powerful WebAssembly toolchain capabilities into other systems and applications.

For information about Binaryen's internal module representation and IR structure, see [IR and Module Structure](#2.2). If you're looking for information about the command-line tools built on top of these APIs, refer to [Command-line Tools](#4) instead.

## API Architecture

Binaryen provides two main APIs:

1.  **C API**: A comprehensive low-level interface defined in `binaryen-c.h` and implemented in `binaryen-c.cpp`. [src/binaryen-c.h:18-40](), [src/binaryen-c.cpp:17-40]()
2.  **JavaScript API**: A higher-level interface for web and Node.js environments, built on top of the C API and exposed via Emscripten bindings. [src/js/binaryen.js-post.js:3-28]()

The following diagram illustrates how these APIs fit into the overall Binaryen architecture:

```mermaid
graph TD
    subgraph "Binaryen Architecture"
        Core["Core IR (wasm.h)"]
        Binary["Binary Format (wasm-binary.h)"]
        Passes["Optimization Passes (pass.h)"]
        
        subgraph "APIs"
            CAPI["C API (binaryen-c.cpp/h)"]
            JSAPI["JavaScript API (binaryen.js)"]
        end
        
        subgraph "Tools"
            CLI["Command-line Tools"]
            ExternalTools["External Toolchains"]
        end
    end
    
    Core --> CAPI
    Binary --> CAPI
    Passes --> CAPI
    CAPI --> JSAPI
    CAPI --> CLI
    CAPI --> ExternalTools
    JSAPI --> ExternalTools
```

Sources: [src/binaryen-c.cpp:23-37](), [src/binaryen-c.h:1-42]()

## C API

The C API provides a complete interface for working with WebAssembly modules. It is designed to be thread-safe for most operations: expressions can be created in parallel, and `BinaryenAddFunction` is thread-safe, allowing for concurrent function generation. [src/binaryen-c.h:32-39]()

For details, see [C API](#5.1).

### Core Data Types and Entity Mapping

The C API maps high-level WebAssembly concepts to opaque pointer types or specific numeric identifiers.

| C API Type | Description |
| :--- | :--- |
| `BinaryenModuleRef` | Pointer to a `wasm::Module` instance. [src/binaryen-c.h:74-76]() |
| `BinaryenExpressionRef` | Pointer to a `wasm::Expression` AST node. [src/binaryen-c.h:74-76]() |
| `BinaryenType` | A `uintptr_t` representing a `wasm::Type`. [src/binaryen-c.h:96]() |
| `BinaryenHeapType` | A `uintptr_t` representing a `wasm::HeapType`. [src/binaryen-c.h:141]() |
| `BinaryenLiteral` | A C-compatible struct matching `wasm::Literal`. [src/binaryen-c.cpp:49-51]() |

### System to Code Entity Space: C API

The following diagram maps high-level system operations to specific C API functions and their underlying C++ implementation types.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Create["Create Module"]
        AddFunc["Add Function"]
        Optim["Run Optimizer"]
    end

    subgraph "Code Entity Space (C API)"
        BinaryenModuleCreate["BinaryenModuleCreate()"]
        BinaryenAddFunction["BinaryenAddFunction()"]
        BinaryenModuleOptimize["BinaryenModuleOptimize()"]
    end

    subgraph "Underlying Core (C++)"
        wasm_Module["class wasm::Module"]
        wasm_Function["class wasm::Function"]
        wasm_PassRunner["class wasm::PassRunner"]
    end

    Create -.-> BinaryenModuleCreate
    AddFunc -.-> BinaryenAddFunction
    Optim -.-> BinaryenModuleOptimize

    BinaryenModuleCreate --- wasm_Module
    BinaryenAddFunction --- wasm_Function
    BinaryenModuleOptimize --- wasm_PassRunner
```

Sources: [src/binaryen-c.h:84-250](), [src/binaryen-c.cpp:45-111](), [test/example/c-api-kitchen-sink.c:186-210]()

## JavaScript API

The JavaScript API provides a JavaScript-friendly interface. It includes a `Module` class that wraps the C API's module management and provides namespaces for expression building (e.g., `module.i32.add`). [src/js/binaryen.js-post.js:52-149]()

For details, see [JavaScript API](#5.2).

### Type System and Constants

The JavaScript API initializes constants that correspond to Binaryen's internal IDs for types, expression kinds, and features. [src/js/binaryen.js-post.js:29-51]()

```javascript
// Types are accessed as properties of the binaryen object
const i32 = binaryen.i32; // Maps to BinaryenTypeInt32()
const v128 = binaryen.v128; // Maps to BinaryenTypeVec128()
```

Sources: [src/js/binaryen.js-post.js:52-60](), [test/binaryen.js/kitchen-sink.js:49-83]()

### Expression IDs and Features

The JS API exposes internal identifiers and feature flags used for validation and module configuration.

| Category | JS Code Entity | Source |
| :--- | :--- | :--- |
| **Expression IDs** | `binaryen.BlockId`, `binaryen.IfId`, etc. | [src/js/binaryen.js-post.js:63-149]() |
| **Features** | `binaryen.Features.SIMD128`, `binaryen.Features.GC` | [src/js/binaryen.js-post.js:172-201]() |
| **External Kinds** | `binaryen.ExternalFunction`, `binaryen.ExternalMemory` | [src/js/binaryen.js-post.js:152-160]() |

Sources: [test/binaryen.js/kitchen-sink.js:85-174](), [test/binaryen.js/kitchen-sink.js.txt:19-116]()

### System to Code Entity Space: JS API

The following diagram maps high-level JavaScript usage to the underlying Emscripten-generated bindings.

```mermaid
graph LR
    subgraph "JS Developer Space"
        JS_Module["new binaryen.Module()"]
        JS_i32_const["module.i32.const(val)"]
        JS_optimize["module.optimize()"]
    end

    subgraph "Emscripten Binding Space"
        _BinaryenModuleCreate["_BinaryenModuleCreate"]
        _BinaryenConst["_BinaryenConst"]
        _BinaryenModuleOptimize["_BinaryenModuleOptimize"]
    end

    JS_Module --> _BinaryenModuleCreate
    JS_i32_const --> _BinaryenConst
    JS_optimize --> _BinaryenModuleOptimize
```

Sources: [src/js/binaryen.js-post.js:52-169](), [test/binaryen.js/expressions.js:11-27]()

## Common Usage Patterns

The typical workflow involves module creation, expression building, function definition, and finally optimization or serialization.

```mermaid
graph TD
    subgraph "Typical Binaryen API Workflow"
        A["Create Module"] --> B["Define Types"]
        B --> C["Build Expressions (AST)"]
        C --> D["Add Functions/Globals"]
        D --> E["Validate Module"]
        E --> F["Optimize Module"]
        F --> G1["Emit Binary (Wasm)"]
        F --> G2["Emit Text (WAT)"]
    end
```

### Advanced Features

Both APIs support modern WebAssembly extensions, including:
*   **SIMD**: Vector operations via `BinaryenSIMD*` functions. [test/example/c-api-kitchen-sink.c:115-158]()
*   **GC**: Garbage collection types (structs/arrays) via `BinaryenHeapType`. [src/binaryen-c.h:141-178]()
*   **Atomic Operations**: Thread-safe memory access and synchronization. [src/js/binaryen.js-post.js:88-92]()
*   **Stringref**: Specialized string handling for GC. [src/binaryen-c.h:111]()

Sources: [src/binaryen-c.h:141-178](), [test/example/c-api-kitchen-sink.c:115-182](), [test/binaryen.js/kitchen-sink.js:138-148]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binaryen-c.cpp](src/binaryen-c.cpp)
- [src/binaryen-c.h](src/binaryen-c.h)
- [src/js/binaryen.js-post.js](src/js/binaryen.js-post.js)
- [test/binaryen.js/expressions.js](test/binaryen.js/expressions.js)
- [test/binaryen.js/expressions.js.txt](test/binaryen.js/expressions.js.txt)
- [test/binaryen.js/kitchen-sink.js](test/binaryen.js/kitchen-sink.js)
- [test/binaryen.js/kitchen-sink.js.txt](test/binaryen.js/kitchen-sink.js.txt)
- [test/example/c-api-kitchen-sink.c](test/example/c-api-kitchen-sink.c)
- [test/example/c-api-kitchen-sink.txt](test/example/c-api-kitchen-sink.txt)
- [test/example/c-api-relooper-unreachable-if.cpp](test/example/c-api-relooper-unreachable-if.cpp)
- [test/example/c-api-unused-mem.cpp](test/example/c-api-unused-mem.cpp)
- [test/example/relooper-fuzz.c](test/example/relooper-fuzz.c)
- [test/example/relooper-fuzz1.c](test/example/relooper-fuzz1.c)

</details>



The Binaryen C API provides a comprehensive interface for creating, manipulating, optimizing, and analyzing WebAssembly (Wasm) modules programmatically. This C interface serves as the foundation for both the Binaryen command-line tools and the JavaScript API.

## Overview

The C API is defined in `binaryen-c.h` and implemented in `binaryen-c.cpp`. It serves as a bridge between C/C++ code and Binaryen's core functionality, allowing developers to create and transform WebAssembly modules programmatically.

### Data Flow and Architecture

The following diagram illustrates how the C API bridges external applications to the core Binaryen IR and optimization infrastructure.

**C API System Integration**
```mermaid
graph TD
    subgraph "External Applications"
        UserCode["User C/C++ Code"]
        JSBridge["binaryen.js (Emscripten)"]
        CLITools["wasm-opt / wasm-shell"]
    end
    
    subgraph "Binaryen C API Layer [binaryen-c.cpp]"
        CAPI["C API Exports (extern 'C')"]
        LiteralUtils["to/fromBinaryenLiteral"]
    end
    
    subgraph "Binaryen Core [C++]"
        Module["wasm::Module"]
        Builder["wasm::Builder"]
        Passes["wasm::PassRunner"]
        TypeSystem["wasm::Type / wasm::HeapType"]
    end
    
    UserCode --> CAPI
    JSBridge --> CAPI
    CLITools --> CAPI
    
    CAPI --> Builder
    CAPI --> Module
    CAPI --> Passes
    CAPI --> TypeSystem
    LiteralUtils -.-> Module
```
Sources: [src/binaryen-c.h:17-41](), [src/binaryen-c.cpp:17-45](), [src/js/binaryen.js-post.js:51-60]()

### API Design Principles

The C API follows several key design principles:
1.  **Opaque pointer references**: Uses types like `BinaryenModuleRef` and `BinaryenExpressionRef` to represent Wasm entities [src/binaryen-c.h:70-77]().
2.  **Value-based literals**: Passes literal values using the `BinaryenLiteral` struct [src/binaryen-c.h:257-267]().
3.  **Thread-safety for key operations**: Expression creation and function addition are thread-safe. A global `BinaryenFunctionMutex` is used to protect module-level function additions [src/binaryen-c.cpp:170-171]().
4.  **Module ownership**: Modules own all expressions created within them. When `BinaryenModuleDispose` is called, all associated expressions are freed [src/binaryen-c.h:32-36]().

## Key Data Types

The C API revolves around several core data types that map directly to internal C++ classes.

| C API Type | Internal C++ Class | Description |
| :--- | :--- | :--- |
| `BinaryenModuleRef` | `wasm::Module` | The top-level container for a Wasm module [src/binaryen-c.h:74](). |
| `BinaryenExpressionRef` | `wasm::Expression` | A node in the Abstract Syntax Tree (AST) [src/binaryen-c.h:74](). |
| `BinaryenFunctionRef` | `wasm::Function` | A WebAssembly function definition [src/binaryen-c.h:74](). |
| `BinaryenType` | `wasm::Type` | Represents value types (i32, v128, etc.) [src/binaryen-c.h:96](). |
| `BinaryenHeapType` | `wasm::HeapType` | Represents GC heap types (struct, array) [src/binaryen-c.h:141](). |

### Type Mapping
The C API uses `uintptr_t` for `BinaryenType` and `BinaryenHeapType`, which internally correspond to the IDs of the `wasm::Type` and `wasm::HeapType` objects [src/binaryen-c.cpp:184-213]().

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "C API Entity [binaryen-c.h]"
        C_Mod["BinaryenModuleRef"]
        C_Expr["BinaryenExpressionRef"]
        C_Type["BinaryenType"]
        C_Heap["BinaryenHeapType"]
    end

    subgraph "Core Entity [wasm.h]"
        CPP_Mod["wasm::Module"]
        CPP_Expr["wasm::Expression"]
        CPP_Type["wasm::Type"]
        CPP_Heap["wasm::HeapType"]
    end

    C_Mod -- "wraps" --> CPP_Mod
    C_Expr -- "wraps" --> CPP_Expr
    C_Type -- "maps to ID of" --> CPP_Type
    C_Heap -- "maps to ID of" --> CPP_Heap
```
Sources: [src/binaryen-c.h:70-77](), [src/binaryen-c.cpp:49-55](), [src/binaryen-c.cpp:113-115]()

## Module Lifecycle Management

### Creation and Validation
Modules are initialized via `BinaryenModuleCreate` and should be validated before serialization.

```cpp
BinaryenModuleRef module = BinaryenModuleCreate(); // [src/binaryen-c.cpp:496]()
// ... build module ...
bool isValid = BinaryenModuleValidate(module); // [src/binaryen-c.cpp:1113]()
BinaryenModuleDispose(module); // [src/binaryen-c.cpp:520]()
```

### Serialization and Parsing
Binaryen supports reading and writing both binary (`.wasm`) and text (`.wat`) formats.
-   `BinaryenModuleWrite`: Writes the module to a provided buffer [src/binaryen-c.cpp:1124]().
-   `BinaryenModuleRead`: Parses a binary Wasm buffer into a module [src/binaryen-c.cpp:500]().
-   `BinaryenModuleParseWat`: Parses WebAssembly text format [src/binaryen-c.cpp:513]().

## Expression Building

The C API provides a vast array of functions to construct Wasm expressions, largely acting as a wrapper around `wasm::Builder`.

### Control Flow Expressions
-   **Blocks**: `BinaryenBlock(module, name, children, numChildren, type)` [src/binaryen-c.cpp:660]().
-   **If**: `BinaryenIf(module, condition, ifTrue, ifFalse)` [src/binaryen-c.cpp:684]().
-   **Loop**: `BinaryenLoop(module, name, body)` [src/binaryen-c.cpp:695]().
-   **Break**: `BinaryenBreak(module, name, condition, value)` [src/binaryen-c.cpp:703]().

### Memory and Global Operations
-   **Load/Store**: `BinaryenLoad` and `BinaryenStore` support all Wasm memory operations, including atomics [src/binaryen-c.cpp:848-888]().
-   **Globals**: `BinaryenGlobalGet` and `BinaryenGlobalSet` manage access to global variables [src/binaryen-c.cpp:826-833]().

### Constants and Literals
Literals are passed using the `BinaryenLiteral` structure. Helper functions convert these to internal `wasm::Literal` objects [src/binaryen-c.cpp:113-164]().

```c
BinaryenExpressionRef c = BinaryenConst(module, BinaryenLiteralInt32(42)); // [test/example/c-api-kitchen-sink.c:87]()
```

Sources: [src/binaryen-c.cpp:660-888](), [test/example/c-api-kitchen-sink.c:21-105]()

## Type Building

The C API exposes Binaryen's advanced type system, including support for GC and the isorecursive type model.

### Basic and Tuple Types
Basic types like `BinaryenTypeInt32()` are static [src/binaryen-c.cpp:185](). Multi-value (tuple) types are created via `BinaryenTypeCreate` [src/binaryen-c.cpp:226]().

### GC and Heap Types
Users can define complex heap types:
-   **Structs**: `BinaryenStructTypeCreate` [src/binaryen-c.cpp:328]().
-   **Arrays**: `BinaryenArrayTypeCreate` [src/binaryen-c.cpp:350]().
-   **Signatures**: `BinaryenSignatureTypeCreate` [src/binaryen-c.cpp:369]().

Sources: [src/binaryen-c.cpp:184-233](), [src/binaryen-c.cpp:328-389]()

## Optimization and Passes

The C API provides access to the full suite of Binaryen optimization passes via the `PassRunner`.

### Execution
-   `BinaryenModuleOptimize(module)`: Runs the default optimization pipeline [src/binaryen-c.cpp:1159]().
-   `BinaryenModuleRunPasses(module, passes, numPasses)`: Runs a custom list of passes [src/binaryen-c.cpp:1164]().

### Configuration
Global optimization settings can be adjusted:
-   `BinaryenSetOptimizeLevel(level)`: Sets the optimization level (0-4) [src/binaryen-c.cpp:1208]().
-   `BinaryenSetShrinkLevel(level)`: Sets the shrink level (0-2) [src/binaryen-c.cpp:1212]().
-   `BinaryenSetLowMemoryMunge(munge)`: Configures optimizations for low-memory environments [src/binaryen-c.cpp:1220]().

Sources: [src/binaryen-c.cpp:1159-1224](), [src/binaryen-c.h:2882-2915]()

## Thread Safety

The C API is designed to support parallel module construction, particularly for functions.

1.  **Expression Creation**: Functions like `BinaryenBinary`, `BinaryenConst`, etc., are thread-safe as they do not modify global state or shared module structures [src/binaryen-c.h:32-33]().
2.  **Function Addition**: `BinaryenAddFunction` is thread-safe, allowing multiple threads to define different functions for the same module simultaneously [src/binaryen-c.h:33-36](). This is implemented using a `std::mutex` in `src/binaryen-c.cpp` [src/binaryen-c.cpp:170-171]().
3.  **Module-level Operations**: Adding imports, exports, or modifying global module state (like memory or tables) is **not** thread-safe and should be synchronized by the caller [src/binaryen-c.h:37-39]().

Sources: [src/binaryen-c.h:30-41](), [src/binaryen-c.cpp:166-171]()

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/binaryen-c.cpp](src/binaryen-c.cpp)
- [src/binaryen-c.h](src/binaryen-c.h)
- [src/js/binaryen.js-post.js](src/js/binaryen.js-post.js)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [test/binaryen.js/expressions.js](test/binaryen.js/expressions.js)
- [test/binaryen.js/expressions.js.txt](test/binaryen.js/expressions.js.txt)
- [test/binaryen.js/kitchen-sink.js](test/binaryen.js/kitchen-sink.js)
- [test/binaryen.js/kitchen-sink.js.txt](test/binaryen.js/kitchen-sink.js.txt)
- [test/example/c-api-kitchen-sink.c](test/example/c-api-kitchen-sink.c)
- [test/example/c-api-kitchen-sink.txt](test/example/c-api-kitchen-sink.txt)

</details>



The JavaScript API for Binaryen (often referred to as `binaryen.js`) provides a comprehensive interface to Binaryen's WebAssembly compiler infrastructure. It is implemented as an Emscripten-based wrapper around the [C API](5.1), allowing developers to create, optimize, and transform WebAssembly modules directly within Node.js or browser environments [README.md:16-19]().

## Architecture and Data Flow

The JavaScript API acts as a high-level orchestration layer that communicates with the C++ core via an intermediate C layer.

Title: JavaScript API Data Flow
```mermaid
graph TD
    subgraph "JavaScript Environment"
        JS_App["JS Application"]
        BJ_Wrapper["binaryen.js (Emscripten Wrapper)"]
        BJ_Post["binaryen.js-post.js (API Sugaring)"]
    end

    subgraph "Wasm/C++ Core"
        C_API["C API (src/binaryen-c.cpp)"]
        Wasm_Builder["WasmBuilder (src/wasm-builder.h)"]
        Wasm_Module["wasm::Module (src/wasm.h)"]
        Optimization["PassRunner (src/pass.h)"]
    end

    JS_App --> BJ_Post
    BJ_Post --> BJ_Wrapper
    BJ_Wrapper -- "Embind/FFI" --> C_API
    C_API --> Wasm_Builder
    Wasm_Builder --> Wasm_Module
    Wasm_Module --> Optimization
```

Sources: [src/binaryen-c.cpp:18-37](), [src/js/binaryen.js-post.js:1-10]()

## Core API Components

The API is exposed via the `binaryen` global object (or module export). It includes several namespaces and classes that mirror the internal C++ structure.

### Module Class
The central entity for WebAssembly manipulation. It manages the lifecycle of functions, globals, and memory.
*   **Creation**: `new binaryen.Module()` calls `BinaryenModuleCreate` in the C API [src/binaryen-c.cpp:553-556]().
*   **Validation**: `module.validate()` checks for spec compliance [src/binaryen-c.cpp:1115-1118]().
*   **Optimization**: `module.optimize()` runs the standard optimization pipeline [src/binaryen-c.cpp:1081-1084]().

### Expression Namespaces
Binaryen provides sub-objects for creating typed expressions, such as `module.i32.*`, `module.f64.*`, and `module.v128.*`.
*   **Numeric**: `module.i32.add(left, right)` [src/js/binaryen.js-post.js:265-280]().
*   **Atomic**: Support for `MemoryOrder` (Unordered, SeqCst, AcqRel) [src/js/binaryen.js-post.js:163-169]().
*   **SIMD**: Extensive SIMD instructions including `RelaxedSIMD` [CHANGELOG.md:27-34]().

### Type System
The API provides constants and builders for the WebAssembly type system, including support for WasmGC and Reference Types.
*   **Basic Types**: `binaryen.none`, `binaryen.i32`, `binaryen.i64`, `binaryen.f32`, `binaryen.f64`, `binaryen.v128` [src/js/binaryen.js-post.js:31-37]().
*   **Reference Types**: `binaryen.funcref`, `binaryen.externref`, `binaryen.anyref`, `binaryen.eqref`, `binaryen.i31ref` [src/js/binaryen.js-post.js:38-42]().
*   **Tuple Types**: Created via `binaryen.createType([type1, type2])` [test/binaryen.js/kitchen-sink.js:73-74]().

Sources: [src/js/binaryen.js-post.js:29-53](), [src/binaryen-c.cpp:184-225](), [test/binaryen.js/kitchen-sink.js:49-83]()

## Expression IDs and Constants

The API maps internal C++ `Expression::Id` enums to JavaScript constants to allow inspection of the IR.

| JS Constant | C++ Entity | Description |
| :--- | :--- | :--- |
| `binaryen.BlockId` | `BlockId` | Represents a `block` expression [src/js/binaryen.js-post.js:65]() |
| `binaryen.LocalGetId` | `LocalGetId` | Represents a `local.get` [src/js/binaryen.js-post.js:72]() |
| `binaryen.GlobalSetId` | `GlobalSetId` | Represents a `global.set` [src/js/binaryen.js-post.js:75]() |
| `binaryen.AtomicRMWId` | `AtomicRMWId` | Represents an atomic Read-Modify-Write [src/js/binaryen.js-post.js:89]() |

Sources: [src/js/binaryen.js-post.js:63-149](), [test/binaryen.js/kitchen-sink.js.txt:40-116]()

## Memory and Stack Management

Because `binaryen.js` runs in an Emscripten environment, strings and arrays must be moved between the JavaScript heap and the Wasm linear memory.

Title: JS-to-Wasm Memory Mapping
```mermaid
graph LR
    subgraph "JavaScript"
        JS_Str["'my_func'"]
        JS_Arr["[1, 2, 3]"]
    end

    subgraph "Emscripten Stack"
        BJ_Sug["binaryen.js-post.js Utilities"]
        S_Alloc["stackAlloc()"]
        S_Restore["stackRestore()"]
    end

    subgraph "Binaryen Core"
        C_Func["BinaryenAddFunction"]
    end

    JS_Str --> BJ_Sug
    JS_Arr --> BJ_Sug
    BJ_Sug --> S_Alloc
    S_Alloc --> C_Func
    C_Func --> S_Restore
```

Key helper functions in `binaryen.js-post.js` manage this lifecycle:
*   `preserveStack(func)`: Saves the stack pointer, executes the logic, and restores it to prevent leaks [src/js/binaryen.js-post.js:4-11]().
*   `strToStack(str)`: Converts a JS string to a UTF-8 pointer on the Emscripten stack [src/js/binaryen.js-post.js:13-15]().
*   `i32sToStack(i32s)`: Allocates space for an array of 32-bit integers on the stack [src/js/binaryen.js-post.js:17-21]().

Sources: [src/js/binaryen.js-post.js:4-27]()

## Feature Flags

Binaryen supports various WebAssembly proposals. These can be enabled or disabled via the `Features` bitmask.

| Feature Constant | Description |
| :--- | :--- |
| `binaryen.Features.MVP` | Minimum Viable Product features [src/js/binaryen.js-post.js:173]() |
| `binaryen.Features.Atomics` | Threads and atomic operations [src/js/binaryen.js-post.js:174]() |
| `binaryen.Features.GC` | Garbage Collection proposal [src/js/binaryen.js-post.js:184]() |
| `binaryen.Features.RelaxedSIMD` | Non-deterministic SIMD instructions [src/js/binaryen.js-post.js:186]() |
| `binaryen.Features.All` | Enables all supported features [src/js/binaryen.js-post.js:198]() |

Sources: [src/js/binaryen.js-post.js:171-201](), [test/binaryen.js/kitchen-sink.js:85-107]()

## Relooper and Control Flow

The JavaScript API includes the **Relooper** algorithm, which is used to convert arbitrary control flow graphs (CFGs) into structured WebAssembly control flow (blocks and loops).
*   The Relooper is accessible via `new binaryen.Relooper()`.
*   It allows adding blocks and branches programmatically, which Binaryen then "reloops" into valid Wasm IR.

Sources: [src/binaryen-c.cpp:24]() (Note: Relooper is a major part of the C API consumed by JS).

## Usage in Build Systems

Binaryen.js is widely used in toolchains like **AssemblyScript** and **wasm2js**.
*   **wasm2js**: The JS API can invoke the `wasm2js` transformation to emit JS code instead of Wasm binary [README.md:49](), [src/binaryen-c.cpp:37]().
*   **Node.js Integration**: The library can be required as a standard NPM module. It handles 64-bit integers using `BigInt` when `WASM_BIGINT` is enabled [CHANGELOG.md:80-84]().

Sources: [README.md:46-52](), [CHANGELOG.md:75-84]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/binaryen-lit.in](scripts/binaryen-lit.in)
- [scripts/foreach.py](scripts/foreach.py)
- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [scripts/port_passes_tests_to_lit.py](scripts/port_passes_tests_to_lit.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [test/lit/binary/dylink.test](test/lit/binary/dylink.test)
- [test/lit/binary/dylink.test.wasm](test/lit/binary/dylink.test.wasm)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/lit/lit.cfg.py](test/lit/lit.cfg.py)
- [test/lit/passes/merge-similar-functions_recursion.wast](test/lit/passes/merge-similar-functions_recursion.wast)
- [test/lit/passes/remove-unused-brs_all-features.wast](test/lit/passes/remove-unused-brs_all-features.wast)
- [test/lit/passes/untee.wast](test/lit/passes/untee.wast)
- [third_party/CMakeLists.txt](third_party/CMakeLists.txt)

</details>



This page provides an overview of Binaryen's testing and quality assurance infrastructure, which ensures code quality, feature correctness, and performance across all components of the system. The testing framework includes automated test suites, fuzzing tools, and continuous integration.

## Overview of Testing Infrastructure

Binaryen employs a comprehensive testing strategy with several complementary approaches:

1.  **Unit Tests** - Tests for individual components and algorithms.
2.  **Integration Tests** - Tests for interactions between system components.
3.  **Spec Conformance Tests** - Tests for WebAssembly specification compliance.
4.  **Fuzzing** - Automated random testing to find edge cases and bugs.
5.  **Continuous Integration** - Automated testing on code changes via GitHub Actions.

### Testing System Architecture

The following diagram maps the high-level testing concepts to the specific Python orchestrators and C++ entities in the codebase.

**Testing System Mapping**

```mermaid
flowchart TD
    subgraph Orchestration["Test Orchestration (scripts/)"]
        CheckPy["check.py (Main Runner)"]
        SharedPy["test/shared.py (Environment)"]
        FuzzOpt["fuzz_opt.py (Fuzzer)"]
    end

    subgraph BinaryenTools["Binaryen Binaries (src/tools/)"]
        WasmOpt["wasm-opt"]
        WasmDis["wasm-dis"]
        WasmReduce["wasm-reduce"]
    end

    subgraph InternalQA["Internal QA Logic (src/)"]
        Validator["WasmValidator"]
        Interpreter["ModuleRunner / FuzzExec"]
        PassRunner["PassRunner (Optimization Testing)"]
    end

    CheckPy -- "configures" --> SharedPy
    CheckPy -- "invokes" --> WasmOpt
    CheckPy -- "invokes" --> WasmDis
    FuzzOpt -- "drives" --> WasmOpt
    WasmOpt -- "calls" --> PassRunner
    PassRunner -- "validates with" --> Validator
    WasmOpt -- "executes with" --> Interpreter
```

Sources: [check.py:1-31](), [scripts/test/shared.py:33-104](), [scripts/fuzz_opt.py:1-26](), [src/passes/pass.cpp:90-112]()

## Main Test Suite

The central test orchestration is performed by `check.py`, which defines and runs various test suites. It serves as the entry point for executing tests and coordinates different testing strategies.

For detailed information on test categories, running specific tests, and the `lit` infrastructure, see **[Test Suite](#6.1)**.

### Test Categories in `check.py`

The test runner organizes tests into logical suites:

| Test Suite | Purpose | Source Logic |
| :--- | :--- | :--- |
| `wasm-opt` | Tests the WebAssembly optimizer and pass pipeline | [check.py:88-96]() |
| `wasm-dis` | Tests the WebAssembly disassembler (binary to text) | [check.py:70-86]() |
| `spec` | WebAssembly specification conformance tests | [check.py:276-285]() |
| `crash` | Ensures tools do not crash on malformed/tricky inputs | [check.py:88-96]() |
| `gtest` | C++ unit tests for core logic (IR, types, etc.) | [CMakeLists.txt:42-42]() |
| `lit` | LLVM-style "lit" tests for precise output matching | [.github/workflows/ci.yml:123-125]() |

Sources: [check.py:70-347](), [CMakeLists.txt:42-42]()

## Fuzzing System

Binaryen uses a sophisticated fuzzing system to find bugs through random testing. The fuzzer (`fuzz_opt.py`) generates random WebAssembly modules, applies various optimization passes, and verifies that the behavior is consistent across different execution environments.

For detailed documentation on the fuzzer, differential testing, and `TranslateToFuzzReader`, see **[Fuzzing System](#6.2)**.

### Differential Fuzzing Workflow

The fuzzer compares the execution of an unoptimized module against its optimized version, or compares Binaryen's interpreter against external engines like V8.

**Fuzzing Logic Mapping**

```mermaid
flowchart TD
    subgraph Generation["Input Generation"]
        TTF["--translate-to-fuzz (wasm-opt)"]
        FuzzReader["TranslateToFuzzReader"]
    end

    subgraph Execution["Differential Execution"]
        RefExec["Reference Execution (Binaryen Interpreter)"]
        OptExec["Optimized Execution (Binaryen Interpreter)"]
        V8Exec["External Engine (V8/d8)"]
    end

    subgraph Comparison["Verification"]
        ResultComp["ExecutionResults::check()"]
    end

    TTF --> FuzzReader
    FuzzReader --> RefExec
    FuzzReader --> OptExec
    RefExec --> ResultComp
    OptExec --> ResultComp
    V8Exec --> ResultComp
```

Sources: [scripts/fuzz_opt.py:198-215](), [test/lit/help/wasm-opt.test:53-55](), [scripts/fuzz_opt.py:73-79]()

## Continuous Integration (CI)

Binaryen uses GitHub Actions for continuous integration. Every pull request and push to the `main` branch triggers a comprehensive suite of tests across multiple platforms (Linux, macOS, Windows) and configurations (ASAN, TSAN, LTO).

### CI Configurations
*   **Linting**: Runs `ruff` for Python and `clang-format`/`clang-tidy` for C++. [ .github/workflows/ci.yml:18-48 ]()
*   **Sanitizers**: Includes AddressSanitizer (ASAN) to detect memory errors. [ .github/workflows/ci.yml:187-222 ]()
*   **Multi-Platform**: Validates builds on Ubuntu, macOS, and Windows. [ .github/workflows/ci.yml:51-58 ]()
*   **LTO**: Tests Release builds with Link Time Optimization enabled. [ .github/workflows/ci.yml:129-157 ]()

Sources: [.github/workflows/ci.yml:1-226]()

## Quality Assurance Tools

Binaryen provides specialized tools to assist in the QA process:

*   **`wasm-reduce`**: Automatically reduces a large, crashing, or misbehaving Wasm file into the smallest possible reproduction case. [check.py:143-172]()
*   **`WasmValidator`**: A core component used by all tools to ensure that any Wasm module (input or output) conforms to the WebAssembly specification. [src/passes/pass.cpp:32-32]()
*   **`wasm-ctor-eval`**: Evaluates global constructors at compile-time, tested for correctness via dedicated suites. [check.py:112-127]()

Sources: [check.py:143-172](), [src/passes/pass.cpp:32-32]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/binaryen-lit.in](scripts/binaryen-lit.in)
- [scripts/foreach.py](scripts/foreach.py)
- [scripts/fuzz_passes.py](scripts/fuzz_passes.py)
- [scripts/fuzz_passes_wast.py](scripts/fuzz_passes_wast.py)
- [scripts/fuzz_relooper.py](scripts/fuzz_relooper.py)
- [scripts/port_passes_tests_to_lit.py](scripts/port_passes_tests_to_lit.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/support.py](scripts/test/support.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/support/delta_debugging.h](src/support/delta_debugging.h)
- [src/support/timing.h](src/support/timing.h)
- [src/tools/CMakeLists.txt](src/tools/CMakeLists.txt)
- [src/tools/wasm-reduce/CMakeLists.txt](src/tools/wasm-reduce/CMakeLists.txt)
- [src/tools/wasm-reduce/wasm-reduce.cpp](src/tools/wasm-reduce/wasm-reduce.cpp)
- [test/gtest/CMakeLists.txt](test/gtest/CMakeLists.txt)
- [test/gtest/delta_debugging.cpp](test/gtest/delta_debugging.cpp)
- [test/gtest/leaves.cpp](test/gtest/leaves.cpp)
- [test/lit/binary/dylink.test](test/lit/binary/dylink.test)
- [test/lit/binary/dylink.test.wasm](test/lit/binary/dylink.test.wasm)
- [test/lit/lit.cfg.py](test/lit/lit.cfg.py)
- [test/lit/passes/merge-similar-functions_recursion.wast](test/lit/passes/merge-similar-functions_recursion.wast)
- [test/lit/passes/remove-unused-brs_all-features.wast](test/lit/passes/remove-unused-brs_all-features.wast)
- [test/lit/passes/untee.wast](test/lit/passes/untee.wast)
- [test/lit/wasm-reduce/reduce-validation-error.wast](test/lit/wasm-reduce/reduce-validation-error.wast)
- [test/reduce/gc.wast](test/reduce/gc.wast)
- [test/reduce/gc.wast.txt](test/reduce/gc.wast.txt)
- [third_party/CMakeLists.txt](third_party/CMakeLists.txt)

</details>



This page documents Binaryen's comprehensive test suite, which is used to verify the correctness of the WebAssembly compiler and toolchain infrastructure. The test suite covers all major components of Binaryen, ensuring that they function correctly individually and together. For information about fuzzing-based testing specifically, see [Fuzzing System](#6.2).

## Overview of the Test Suite

Binaryen's test system is organized around a central Python test runner `check.py` that orchestrates the execution of various test categories. Each test category focuses on testing a specific component or functionality of Binaryen.

Title: Test Suite Orchestration
```mermaid
flowchart TD
    subgraph "Test Suite Architecture"
        checkpy["check.py<br>(Main Test Runner)"]
        testdir["test/ directory"]
        testutils["Test Utilities<br>(shared.py, support.py)"]
        testcats["Test Categories"]

        checkpy --> testdir
        checkpy --> testutils
        checkpy --> testcats

        subgraph "Component Test Modules"
            wasm_opt["scripts/test/wasm_opt.py"]
            wasm2js["scripts/test/wasm2js.py"]
            binaryenjs["scripts/test/binaryenjs.py"]
            finalize["scripts/test/finalize.py"]
        end

        testcats --> wasm_opt
        testcats --> wasm2js
        testcats --> binaryenjs
        testcats --> finalize
    end
```

Sources: [check.py:1-28](), [scripts/test/shared.py:1-104](), [scripts/test/wasm2js.py:1-13]()

## Running the Test Suite

The test suite is executed via the `check.py` script. It requires Python 3.10 or later [check.py:31-31](). By default, it runs a wide array of tests, but users can specify individual suites or filters.

```bash
# Run the entire test suite
python3 check.py

# Run specific test suites (e.g., wasm-opt and wasm2js)
python3 check.py wasm-opt wasm2js

# List available test suites
python3 check.py --list-suites

# Run with filtering for specific test names
python3 check.py --filter=simd
```

Key arguments in `scripts/test/shared.py` include:
* `--binaryen-bin`: Path to Binaryen executables [scripts/test/shared.py:49-54]().
* `--fail-fast`: Halt on the first error [scripts/test/shared.py:44-47]().
* `--valgrind`: Run tests under Valgrind for memory validation [scripts/test/shared.py:69-72]().

Sources: [check.py:31-31](), [scripts/test/shared.py:33-104]()

## Test Categories

Binaryen's tests are categorized into functional blocks defined in the `TEST_SUITES` dictionary within `check.py`.

Title: Natural Language Space to Code Entity Space (Suites)
```mermaid
flowchart TD
    subgraph "check.py Test Registry"
        suite_opt["'wasm-opt'"] -- "calls" --> func_opt["wasm_opt.test_wasm_opt()"]
        suite_js["'wasm2js'"] -- "calls" --> func_js["wasm2js.test_wasm2js()"]
        suite_binjs["'binaryenjs'"] -- "calls" --> func_binjs["binaryenjs.test_binaryenjs()"]
        suite_dis["'wasm-dis'"] -- "calls" --> func_dis["run_wasm_dis_tests()"]
        suite_spec["'spec'"] -- "calls" --> func_spec["run_spec_tests()"]
    end

    subgraph "File System / Code"
        func_opt --> wasm_opt_file["scripts/test/wasm_opt.py"]
        func_js --> wasm2js_file["scripts/test/wasm2js.py"]
        func_binjs --> binaryenjs_file["scripts/test/binaryenjs.py"]
    end
```

Sources: [check.py:13775-13800]() (Note: Reference to the end of file `TEST_SUITES` mapping).

### 1. Version and Metadata Tests
* **Version Tests**: Verifies that all executables (e.g., `wasm-opt`, `wasm-dis`) report a version string matching `CHANGELOG.md` [check.py:44-68]().
* **Dylink Tests**: Ensures `dylink` sections are emitted correctly at the beginning of the binary [check.py:98-110]().

### 2. Tool-Specific Tests
* **wasm-dis**: Disassembles `.wasm` files and compares them against `.fromBinary` expectation files [check.py:70-80]().
* **wasm-ctor-eval**: Evaluates global constructors at compile time, comparing output against `.out` files [check.py:112-127]().
* **wasm-metadce**: Tests reachability-based dead code elimination using graph files [check.py:129-141]().
* **wasm-reduce**: Verifies that the test case reducer can shrink files while maintaining a crash or specific behavior [check.py:143-175]().

### 3. wasm2js Tests
The `wasm2js` suite translates WebAssembly to JavaScript and verifies the output. It can run the resulting JS in engines like Node.js or SpiderMonkey to validate execution results against expected spec logs [scripts/test/wasm2js.py:60-140]().

### 4. Lit-based Tests
Binaryen uses a `binaryen-lit` orchestrator (inspired by LLVM's `lit`) to run tests that use `FileCheck`-like assertions within the test file itself [check.py:319-331](). These are primarily located in `test/lit/`.

### 5. GTest Unit Tests
Binaryen includes C++ unit tests using the Google Test framework. These are built when `BUILD_TESTS` is enabled in CMake [CMakeLists.txt:42-42]().
* **Location**: `test/gtest/`
* **Coverage**: Internal data structures like `Arena`, `CFG`, `LocalGraph`, and `TypeBuilder` [test/gtest/CMakeLists.txt:8-38]().

### 6. Spec Tests
Spec tests run the official WebAssembly specification suite. `check.py` splits `.wast` files into individual modules and assertions using `support.split_wast` [scripts/test/support.py:24-101](), then executes them via `wasm-shell` [check.py:178-246]().

Sources: [check.py:44-175](), [scripts/test/wasm2js.py:60-140](), [test/gtest/CMakeLists.txt:8-38](), [scripts/test/support.py:24-101]()

## CI Configuration

Binaryen uses GitHub Actions for Continuous Integration. The `ci.yml` workflow defines several jobs:
* **Linting**: Runs `ruff` and `clang-format` [ .github/workflows/ci.yml:18-42]().
* **Multi-platform Builds**: Tests on Ubuntu, macOS, and Windows [ .github/workflows/ci.yml:49-58]().
* **Sanitizers**: Includes AddressSanitizer (ASAN) jobs to catch memory errors [ .github/workflows/ci.yml:187-222]().
* **Alpine Linux**: Tests against `musl` libc, which is used for official release binaries [ .github/workflows/ci.yml:224-226]().

Title: CI Workflow Data Flow
```mermaid
graph LR
    subgraph "GitHub Actions"
        trigger["Push / PR"] --> lint["Job: Lint"]
        trigger --> build["Job: Build & Test"]
        build --> cmake["cmake -G Ninja"]
        cmake --> compile["cmake --build"]
        compile --> test["python check.py"]
        test --> artifact["Upload Install Artifacts"]
    end
```

Sources: [.github/workflows/ci.yml:1-226]()

## Infrastructure Implementation

### check.py Orchestrator
The script uses a `ThreadPool` for parallel test execution [check.py:25-25](). It manages environment variables like `BINARYEN_ROOT` and `BINARYEN_PASS_DEBUG` to ensure tools behave predictably during testing [scripts/test/shared.py:152-152]().

### support.py Utility
Contains the `run_command` function, which is the primary interface for executing Binaryen tools and capturing `stdout`/`stderr` for validation [scripts/test/support.py:138-163]().

### wasm-reduce Integration
The `wasm-reduce` tool [src/tools/wasm-reduce/wasm-reduce.cpp:1-25]() is tested by ensuring it can reduce a file to a specific expected state. It uses a `ProgramResult` struct to capture exit codes and output from the command being reduced [src/tools/wasm-reduce/wasm-reduce.cpp:90-211]().

Sources: [check.py:25-25](), [scripts/test/shared.py:152-152](), [scripts/test/support.py:138-163](), [src/tools/wasm-reduce/wasm-reduce.cpp:90-211]()

---

# Page: Fuzzing System

# Fuzzing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Contributing.md](Contributing.md)
- [scripts/bundle_clusterfuzz.py](scripts/bundle_clusterfuzz.py)
- [scripts/clusterfuzz/extract_wasms.py](scripts/clusterfuzz/extract_wasms.py)
- [scripts/clusterfuzz/run.py](scripts/clusterfuzz/run.py)
- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [scripts/fuzz_shell.js](scripts/fuzz_shell.js)
- [scripts/test/fuzzing.py](scripts/test/fuzzing.py)
- [src/ir/subtypes.h](src/ir/subtypes.h)
- [src/ir/type-updating.cpp](src/ir/type-updating.cpp)
- [src/ir/type-updating.h](src/ir/type-updating.h)
- [src/passes/AbstractTypeRefining.cpp](src/passes/AbstractTypeRefining.cpp)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/PrintBoundary.cpp](src/passes/PrintBoundary.cpp)
- [src/passes/TypeMerging.cpp](src/passes/TypeMerging.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/tools/execution-results.h](src/tools/execution-results.h)
- [src/tools/fuzzing.h](src/tools/fuzzing.h)
- [src/tools/fuzzing/fuzzing.cpp](src/tools/fuzzing/fuzzing.cpp)
- [src/tools/fuzzing/heap-types.cpp](src/tools/fuzzing/heap-types.cpp)
- [src/tools/fuzzing/heap-types.h](src/tools/fuzzing/heap-types.h)
- [src/tools/fuzzing/random.cpp](src/tools/fuzzing/random.cpp)
- [src/tools/fuzzing/random.h](src/tools/fuzzing/random.h)
- [src/tools/wasm-fuzz-types.cpp](src/tools/wasm-fuzz-types.cpp)
- [src/wasm-type-ordering.h](src/wasm-type-ordering.h)
- [src/wasm-type.h](src/wasm-type.h)
- [src/wasm/wasm-type.cpp](src/wasm/wasm-type.cpp)
- [test/gtest/type-builder.cpp](test/gtest/type-builder.cpp)
- [test/gtest/type-test.h](test/gtest/type-test.h)
- [test/lit/exec/fuzzing-api.wast](test/lit/exec/fuzzing-api.wast)
- [test/lit/fuzz-types.test](test/lit/fuzz-types.test)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/lit/node/fuzz_shell_append.wast](test/lit/node/fuzz_shell_append.wast)
- [test/lit/passes/abstract-type-refining-desc.wast](test/lit/passes/abstract-type-refining-desc.wast)
- [test/lit/passes/abstract-type-refining.wast](test/lit/passes/abstract-type-refining.wast)
- [test/lit/passes/gto-desc.wast](test/lit/passes/gto-desc.wast)
- [test/lit/passes/print-boundary.wast](test/lit/passes/print-boundary.wast)
- [test/lit/passes/remove-unused-types.wast](test/lit/passes/remove-unused-types.wast)
- [test/lit/passes/signature-refining_gto.wat](test/lit/passes/signature-refining_gto.wat)
- [test/lit/passes/type-merging-desc.wast](test/lit/passes/type-merging-desc.wast)
- [test/lit/passes/type-merging-exact.wast](test/lit/passes/type-merging-exact.wast)
- [test/lit/passes/type-merging-tnh.wast](test/lit/passes/type-merging-tnh.wast)
- [test/lit/passes/type-merging.wast](test/lit/passes/type-merging.wast)
- [test/lit/passes/unsubtyping-desc-tnh.wast](test/lit/passes/unsubtyping-desc-tnh.wast)
- [test/lit/passes/unsubtyping-desc.wast](test/lit/passes/unsubtyping-desc.wast)
- [test/lit/scripts/extract_wasms.lit](test/lit/scripts/extract_wasms.lit)
- [test/passes/fuzz_metrics_noprint.bin.txt](test/passes/fuzz_metrics_noprint.bin.txt)
- [test/passes/fuzz_metrics_passes_noprint.bin.txt](test/passes/fuzz_metrics_passes_noprint.bin.txt)
- [test/passes/translate-to-fuzz_all-features_metrics_noprint.txt](test/passes/translate-to-fuzz_all-features_metrics_noprint.txt)
- [test/spec/descriptors.wast](test/spec/descriptors.wast)
- [test/unit/test_cluster_fuzz.py](test/unit/test_cluster_fuzz.py)
- [test/unit/test_fuzz_empty_data.py](test/unit/test_fuzz_empty_data.py)

</details>



The Binaryen fuzzing system is a comprehensive framework for finding bugs through random inputs. This document describes the architecture, components, and usage of Binaryen's fuzzer, which is designed to validate the correctness of WebAssembly transformations and optimizations by testing them with randomly generated inputs.

## Overview of the Fuzzing System

Binaryen's fuzzing system primarily revolves around the generation of valid WebAssembly modules from random data, applying various transformations to these modules, and comparing the execution results across different environments to identify discrepancies that may indicate bugs.

```mermaid
flowchart TD
    subgraph FuzzInput["Input Generation"]
        RandomData["Random Raw Data"]
        InitialContent["Initial Content"]
        GenerateWasm["Generate Valid Wasm Module"]
    end

    subgraph FuzzTransform["Transformation"]
        OptPasses["Apply Optimization Passes"]
        TransformWasm["Transform WebAssembly"]
    end
    
    subgraph FuzzVerify["Verification"]
        VMExecution["Execute in VMs"] 
        CompareResults["Compare Results"]
        ValidateBehavior["Validate Behavior"]
    end

    RandomData --> GenerateWasm
    InitialContent --> GenerateWasm
    GenerateWasm --> OptPasses
    OptPasses --> TransformWasm
    TransformWasm --> VMExecution
    VMExecution --> CompareResults
    CompareResults --> ValidateBehavior
    ValidateBehavior -->|"Issues Found"| ReportBug["Report Bug"]
```

Sources: `[scripts/fuzz_opt.py:1-47]()`, `[scripts/fuzz_opt.py:92-114]()`, `[scripts/fuzz_opt.py:316-343]()`

## Core Components

The fuzzing system consists of several key components working together to generate, transform, and validate WebAssembly modules.

```mermaid
classDiagram
    class TranslateToFuzzReader {
        +Module wasm
        +build()
        +pickPasses()
        +setAllowMemory()
        +setAllowOOB()
        +setupHeapTypes()
    }
    
    class FuzzParams {
        +MAX_PARAMS
        +MAX_VARS
        +MAX_GLOBALS
        +HANG_LIMIT
        +MAX_NEW_GC_TYPES
    }
    
    class TestCaseHandler {
        +frequency
        +handle_pair()
        +handle()
    }
    
    class FuzzExec {
        +handle_pair()
    }
    
    class CompareVMs {
        +handle_pair()
        +vms
    }
    
    TestCaseHandler <|-- FuzzExec
    TestCaseHandler <|-- CompareVMs
    TranslateToFuzzReader o-- FuzzParams
```

Sources: `[scripts/fuzz_opt.py:743-772]()`, `[src/tools/fuzzing.h:61-113]()`, `[src/tools/fuzzing.h:117-140]()`, `[src/tools/fuzzing/fuzzing.cpp:64-72]()`

### TranslateToFuzzReader

The `TranslateToFuzzReader` class is the foundation of the fuzzing system, responsible for transforming random data into valid WebAssembly modules. It uses a `Random` helper to consume bytes and a `Builder` to construct IR nodes.

```mermaid
flowchart TD
    subgraph TranslateToFuzzReader["TranslateToFuzzReader (src/tools/fuzzing.h)"]
        Init["Initialize with random data"]
        PickPasses["pickPasses() (src/tools/fuzzing/fuzzing.cpp)"]
        SetupTypes["Set up heap types"]
        SetupMemory["Set up memory"]
        SetupTables["Set up tables"]
        Build["build()"]
    end

    Init --> PickPasses
    PickPasses --> SetupTypes
    SetupTypes --> SetupMemory
    SetupMemory --> SetupTables
    SetupTables --> Build
```

Sources: `[src/tools/fuzzing/fuzzing.cpp:64-130]()`, `[src/tools/fuzzing.h:117-140]()`

### ExecutionResults and Logging

To detect behavioral changes, Binaryen uses `ExecutionResults` to capture the output of WebAssembly execution. The `LoggingExternalInterface` (defined in `src/tools/execution-results.h`) intercepts calls to a special `fuzzing-support` module.

| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `LoggingExternalInterface` | Captures parameters passed to `log-i32`, `log-f64`, etc. | `[src/tools/execution-results.h:105-131]()` |
| `printValue` | Deterministically prints values, handling reference types carefully. | `[src/tools/execution-results.h:64-100]()` |
| `getWasmTag` / `getJsTag` | Provides tags for exception handling fuzzing. | `[src/tools/execution-results.h:37-60]()` |

Sources: `[src/tools/execution-results.h:1-200]()`

## Fuzzing Process

### 1. Input Generation

The system starts with either completely random data or picks from existing WebAssembly modules ("initial contents") to serve as a base for fuzzing. `fuzz_opt.py` randomizes the size and source of input.

Sources: `[scripts/fuzz_opt.py:92-109]()`, `[scripts/fuzz_opt.py:324-417]()`

### 2. Transformation and Pass Randomization

`TranslateToFuzzReader::pickPasses` selects a random sequence of optimization passes. This is distinct from the randomization in `fuzz_opt.py`, as its goal is to "shape" the Wasm to find bugs in other consumers (like VMs).

```mermaid
flowchart TD
    subgraph PassSelection["pickPasses() in src/tools/fuzzing/fuzzing.cpp"]
        EncloseWorld["oneIn(2): add 'enclose-world'"]
        Loop["Loop while < 20 passes"]
        RandSwitch["switch(upTo(42))"]
        DefaultOpt["case 0-4: addDefaultOptPasses()"]
        SpecificPass["case 5-41: coalesce-locals, dce, inlining, etc."]
    end
    
    EncloseWorld --> Loop
    Loop --> RandSwitch
    RandSwitch --> DefaultOpt
    RandSwitch --> SpecificPass
```

Sources: `[src/tools/fuzzing/fuzzing.cpp:131-338]()`

### 3. Verification via Differential Fuzzing

The `CompareVMs` handler in `fuzz_opt.py` executes the module across multiple engines. It compares the results from the Binaryen interpreter (`--fuzz-exec`) against other VMs like V8 (d8) or wasm2c.

Sources: `[scripts/fuzz_opt.py:776-952]()`, `[scripts/fuzz_opt.py:1092-1134]()`

## Integration and Infrastructure

### ClusterFuzz Integration

Binaryen includes scripts for Google's ClusterFuzz. `scripts/bundle_clusterfuzz.py` creates a deployment package, while `scripts/clusterfuzz/run.py` acts as the entry point within the ClusterFuzz environment.

Sources: `[scripts/bundle_clusterfuzz.py:1-12]()`, `[scripts/clusterfuzz/run.py:1-24]()`

### Command-line Tools Support

The `wasm-opt` tool exposes the fuzzing system via several flags:

| Option | Description | Source |
| :--- | :--- | :--- |
| `--translate-to-fuzz` / `-ttf` | Entry point for `TranslateToFuzzReader`. | `[test/lit/help/wasm-opt.test:53-55]()` |
| `--fuzz-exec` / `-fe` | Runs the internal interpreter and logs results. | `[test/lit/help/wasm-opt.test:37-40]()` |
| `--initial-fuzz` / `-if` | Provides base Wasm for `-ttf` mutations. | `[test/lit/help/wasm-opt.test:57-59]()` |
| `--fuzz-against-js` | Enables JS-compatible transformations. | `[test/lit/help/wasm-opt.test:75-77]()` |

Sources: `[test/lit/help/wasm-opt.test:33-81]()`

## Fuzzing Support Module

The system relies on a set of intrinsics and support functions.

- **Hang Limit**: To prevent infinite loops in random code, `TranslateToFuzzReader` adds a global hang limit check (`[src/tools/fuzzing/fuzzing.cpp:102-107]()`).
- **Nondeterminism**: Features like `relaxed-simd` are often disabled in V8 fuzzing because they introduce nondeterminism that breaks differential testing (`[scripts/fuzz_opt.py:168-171]()`).
- **Unfuzzable Tests**: Certain test cases are blacklisted from the fuzzer (e.g., those testing DWARF or experimental features like `fp16`).

Sources: `[scripts/test/fuzzing.py:18-125]()`, `[src/tools/fuzzing/fuzzing.cpp:102-107]()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/binaryen-lit.in](scripts/binaryen-lit.in)
- [scripts/clang-format-diff.sh](scripts/clang-format-diff.sh)
- [scripts/clang-tidy-diff.sh](scripts/clang-tidy-diff.sh)
- [scripts/emcc-tests.sh](scripts/emcc-tests.sh)
- [scripts/foreach.py](scripts/foreach.py)
- [scripts/port_passes_tests_to_lit.py](scripts/port_passes_tests_to_lit.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/analysis/CMakeLists.txt](src/analysis/CMakeLists.txt)
- [src/asmjs/CMakeLists.txt](src/asmjs/CMakeLists.txt)
- [src/cfg/CMakeLists.txt](src/cfg/CMakeLists.txt)
- [src/emscripten-optimizer/CMakeLists.txt](src/emscripten-optimizer/CMakeLists.txt)
- [src/interpreter/CMakeLists.txt](src/interpreter/CMakeLists.txt)
- [src/ir/CMakeLists.txt](src/ir/CMakeLists.txt)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/support/CMakeLists.txt](src/support/CMakeLists.txt)
- [src/wasm/CMakeLists.txt](src/wasm/CMakeLists.txt)
- [test/lit/binary/dylink.test](test/lit/binary/dylink.test)
- [test/lit/binary/dylink.test.wasm](test/lit/binary/dylink.test.wasm)
- [test/lit/lit.cfg.py](test/lit/lit.cfg.py)
- [test/lit/passes/merge-similar-functions_recursion.wast](test/lit/passes/merge-similar-functions_recursion.wast)
- [test/lit/passes/remove-unused-brs_all-features.wast](test/lit/passes/remove-unused-brs_all-features.wast)
- [test/lit/passes/untee.wast](test/lit/passes/untee.wast)
- [third_party/CMakeLists.txt](third_party/CMakeLists.txt)

</details>



This document explains how to build Binaryen from source, the available configuration options, and the structure of the build system itself. It covers the process of configuring, compiling, and packaging the Binaryen compiler and toolchain infrastructure.

## Build System Overview

Binaryen uses CMake as its build system. The build system supports multiple platforms (Linux, macOS, Windows) and can produce both native binaries and WebAssembly/JavaScript libraries.

### System Architecture

The following diagram illustrates the relationship between the CMake configuration files, build options, third-party dependencies, and the resulting build targets.

```mermaid
graph TD
    subgraph "Build Configuration Files"
        CMakeLists["CMakeLists.txt"]
        ConfigH["config.h.in"]
        ThirdPartyCMake["third_party/CMakeLists.txt"]
        SubdirCMake["src/*/CMakeLists.txt"]
    end
    
    subgraph "Build Options"
        CoreOptions["Core Build Options"]
        FeatureOptions["Feature Options"]
        PlatformOptions["Platform-Specific Options"]
        CompilerFlags["Compiler Flags"]
    end
    
    subgraph "Build Targets"
        LibBinaryen["libbinaryen"]
        WasmOpt["wasm-opt"]
        WasmAs["wasm-as"]
        WasmDis["wasm-dis"]
        Wasm2JS["wasm2js"]
        BinaryenJS["binaryen.js/binaryen_wasm"]
        Tests["Test Targets"]
    end
    
    subgraph "Third-Party Dependencies"
        GoogleTest["GoogleTest"]
        LLVMDwarf["LLVM DWARF"]
        FuzzTest["FuzzTest"]
        MiMalloc["MiMalloc"]
    end
    
    CMakeLists --> CoreOptions
    CMakeLists --> FeatureOptions
    CMakeLists --> PlatformOptions
    CMakeLists --> CompilerFlags
    CMakeLists --> ConfigH
    CMakeLists --> ThirdPartyCMake
    CMakeLists --> SubdirCMake
    
    CoreOptions --> LibBinaryen
    FeatureOptions --> LibBinaryen
    PlatformOptions --> LibBinaryen
    
    ThirdPartyCMake --> GoogleTest
    ThirdPartyCMake --> LLVMDwarf
    ThirdPartyCMake --> FuzzTest
    ThirdPartyCMake --> MiMalloc
    
    GoogleTest --> Tests
    FuzzTest --> Tests
    
    LibBinaryen --> WasmOpt
    LibBinaryen --> WasmAs
    LibBinaryen --> WasmDis
    LibBinaryen --> Wasm2JS
    LibBinaryen --> BinaryenJS
    LibBinaryen --> Tests
```

Sources: [CMakeLists.txt:1-113](), [third_party/CMakeLists.txt:1-40]()

## CMake Build System Components

The build system consists of several key files:

1.  **Main CMakeLists.txt**: Defines the project, options, compiler flags, and targets. [CMakeLists.txt:1-113]()
2.  **config.h.in**: Template for generating configuration-specific header. [CMakeLists.txt:113-113]()
3.  **Subdirectory CMakeLists.txt files**: Configure sources for different subsystems. For example, `src/ir/CMakeLists.txt` defines `ir_SOURCES`. [src/ir/CMakeLists.txt:1-32]()
4.  **Helper functions**: Utility functions for consistent configuration. [CMakeLists.txt:122-181]()

### Build Configuration Logic

The build system maps high-level options to specific compiler and linker configurations.

```mermaid
graph LR
    subgraph "Logic Entities"
        OptionAssert["BYN_ENABLE_ASSERTIONS"]
        OptionLTO["BYN_ENABLE_LTO"]
        OptionShared["BUILD_SHARED_LIBS"]
        Standard["REQUIRED_CXX_STANDARD"]
    end

    subgraph "Code Implementation"
        SetAssert["if(BYN_ENABLE_ASSERTIONS)"]
        SetLTO["set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ON)"]
        SetCXX["set(CMAKE_CXX_STANDARD 20)"]
    end

    OptionAssert --> SetAssert
    OptionLTO --> SetLTO
    Standard --> SetCXX
```

Sources: [CMakeLists.txt:14-22](), [CMakeLists.txt:30-40](), [CMakeLists.txt:55-60]()

### Helper Functions

The build system defines several helper functions to manage platform-specific details:

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `add_compile_flag` | Add flags to C/C++ compilation | [CMakeLists.txt:122-132]() |
| `add_debug_compile_flag` | Add debug-only flags | [CMakeLists.txt:134-141]() |
| `add_nondebug_compile_flag` | Add release-only flags | [CMakeLists.txt:143-150]() |
| `add_link_flag` | Add linker flags | [CMakeLists.txt:152-157]() |
| `binaryen_setup_rpath` | Configure RPATH settings | [CMakeLists.txt:159-181]() |

Sources: [CMakeLists.txt:122-181]()

## Build Configuration Options

Binaryen's build system provides numerous configuration options that control features, optimizations, and build targets.

### Core Build Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `REQUIRED_CXX_STANDARD` | 20 | The C++ standard required (C++20). [CMakeLists.txt:14-16]() |
| `BUILD_TOOLS` | ON | Build command-line tools. [CMakeLists.txt:47-47]() |
| `BUILD_TESTS` | ON | Build GTest-based tests. [CMakeLists.txt:42-42]() |
| `INSTALL_LIBS` | ON | Install libraries along with tools. [CMakeLists.txt:71-71]() |
| `CMAKE_BUILD_TYPE` | Release | Build type (Debug, Release, etc.). [CMakeLists.txt:23-26]() |
| `BYN_ENABLE_LTO` | OFF/ON | Build with Link-Time Optimization. [CMakeLists.txt:32-39]() |
| `BYN_ENABLE_ASSERTIONS` | ON | Enable assertions even in release builds. [CMakeLists.txt:30-30]() |
| `BUILD_SHARED_LIBS` | ON | Build using shared libraries (OFF on MSVC/Emscripten). [CMakeLists.txt:55-60]() |

### Feature and Extension Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `BUILD_LLVM_DWARF` | ON | Enable full DWARF support (OFF for Emscripten). [CMakeLists.txt:49-53]() |
| `BUILD_FUZZTEST` | OFF | Build fuzztest-based tests and fuzzers. [CMakeLists.txt:44-44]() |
| `BUILD_MIMALLOC` | OFF | Build with mimalloc allocator for performance. [CMakeLists.txt:68-68]() |
| `BUILD_EMSCRIPTEN_TOOLS_ONLY` | OFF | Build only tools needed by Emscripten. [CMakeLists.txt:74-74]() |

### Emscripten-Specific Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `EMSCRIPTEN_ENABLE_WASM_EH` | OFF | Enable Wasm Exception Handling. [CMakeLists.txt:83-83]() |
| `EMSCRIPTEN_ENABLE_PTHREADS` | OFF | Enable pthreads in Emscripten build. [CMakeLists.txt:88-88]() |
| `EMSCRIPTEN_ENABLE_WASM64` | OFF | Enable memory64 in Emscripten build. [CMakeLists.txt:85-85]() |
| `JS_OF_OCAML` | OFF | Build binaryen.js for js_of_ocaml. [CMakeLists.txt:77-77]() |

Sources: [CMakeLists.txt:14-94]()

## Build Process

The build process is orchestrated through CMake and validated by a Python-based test runner.

### Build Workflow Diagram

```mermaid
graph TD
    subgraph "Configuration Phase"
        CMake["cmake -S . -B out"]
        Detect["Detect OS & Arch"]
        StandardCheck["Check C++20 Support"]
    end
    
    subgraph "Build Phase"
        Compile["cmake --build out"]
        GenParser["scripts/gen-s-parser.py"]
        Link["Link libbinaryen & tools"]
    end
    
    subgraph "Validation Phase"
        CheckPy["python3 check.py"]
        Lit["binaryen-lit"]
        VersionTest["run_version_tests()"]
    end
    
    CMake --> Detect
    Detect --> StandardCheck
    StandardCheck --> Compile
    Compile --> GenParser
    GenParser --> Link
    Link --> CheckPy
    CheckPy --> Lit
    CheckPy --> VersionTest
```

Sources: [CMakeLists.txt:1-113](), [check.py:1-68](), [.github/workflows/ci.yml:49-128]()

### Building Binaryen

#### Prerequisites
- **CMake**: 3.16.3 or later. [CMakeLists.txt:3]()
- **Compiler**: C++20 support is required. [CMakeLists.txt:14](), [scripts/test/shared.py:30]()
- **Python**: 3.10 or later for the test runner. [check.py:31]()

#### Basic Build Steps
1.  **Configure**:
    `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release`
2.  **Build**:
    `cmake --build build`
3.  **Test**:
    `python3 check.py --binaryen-bin=build/bin`

Sources: [CMakeLists.txt:3-26](), [check.py:31](), [.github/workflows/ci.yml:95-128]()

## Library and Tool Targets

The build system organizes source files into logical targets.

### Target Source Organization

| Directory | Content / Role | Citation |
| :--- | :--- | :--- |
| `src/ir/` | IR representation and utilities | [src/ir/CMakeLists.txt:1-32]() |
| `src/wasm/` | Binary format, parsing, and types | [src/wasm/CMakeLists.txt:1-20]() |
| `src/analysis/` | CFG and data flow analysis | [src/analysis/CMakeLists.txt]() |
| `src/passes/` | Optimization and transformation passes | [src/passes/RemoveStart.cpp]() |
| `src/support/` | Common utilities | [src/support/CMakeLists.txt]() |

### Command-Line Tools
The primary tools built are:
- `wasm-opt`: The main optimizer. [scripts/test/wasm_opt.py:24]()
- `wasm-dis`: Disassembler. [check.py:70]()
- `wasm-as`: Assembler. [check.py:154]()
- `wasm2js`: Wasm to JS converter. [scripts/test/wasm2js.py:60]()
- `wasm-reduce`: Test case reducer. [check.py:143]()
- `wasm-metadce`: Meta-DCE tool. [check.py:129]()

Sources: [check.py:70-154](), [scripts/test/wasm_opt.py:24-90](), [scripts/test/wasm2js.py:60-139]()

## Continuous Integration and Release

Binaryen uses GitHub Actions for CI/CD, testing across multiple operating systems and configurations.

### CI Workflows
The `ci.yml` workflow performs:
- **Linting**: Ruff and Clang-format. [.github/workflows/ci.yml:18-42]()
- **Multi-OS Builds**: Ubuntu, macOS, Windows. [.github/workflows/ci.yml:51-58]()
- **Sanitizers**: ASan (AddressSanitizer). [.github/workflows/ci.yml:187-222]()
- **Fuzzing**: Integration with FuzzTest. [.github/workflows/ci.yml:159-184]()

### Release Process
The `create_release.yml` workflow triggers on tags to:
- Build release binaries for x86_64 and arm64. [.github/workflows/create_release.yml:41-42]()
- Build Alpine Linux binaries using `musl` and `mimalloc`. [.github/workflows/create_release.yml:113-153]()
- Package and upload artifacts with SHA256 sums. [.github/workflows/create_release.yml:66-109]()

Sources: [.github/workflows/ci.yml:1-222](), [.github/workflows/create_release.yml:1-184]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [scripts/fuzz_shell.js](scripts/fuzz_shell.js)
- [scripts/gen-s-parser.py](scripts/gen-s-parser.py)
- [scripts/test/fuzzing.py](scripts/test/fuzzing.py)
- [src/binaryen-c.cpp](src/binaryen-c.cpp)
- [src/binaryen-c.h](src/binaryen-c.h)
- [src/gen-s-parser.inc](src/gen-s-parser.inc)
- [src/ir/child-typer.h](src/ir/child-typer.h)
- [src/ir/cost.h](src/ir/cost.h)
- [src/ir/subtypes.h](src/ir/subtypes.h)
- [src/ir/type-updating.cpp](src/ir/type-updating.cpp)
- [src/ir/type-updating.h](src/ir/type-updating.h)
- [src/js/binaryen.js-post.js](src/js/binaryen.js-post.js)
- [src/literal.h](src/literal.h)
- [src/parser/contexts.h](src/parser/contexts.h)
- [src/parser/parsers.h](src/parser/parsers.h)
- [src/pass.h](src/pass.h)
- [src/passes/AbstractTypeRefining.cpp](src/passes/AbstractTypeRefining.cpp)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/Print.cpp](src/passes/Print.cpp)
- [src/passes/TypeMerging.cpp](src/passes/TypeMerging.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [src/tools/execution-results.h](src/tools/execution-results.h)
- [src/tools/fuzzing.h](src/tools/fuzzing.h)
- [src/tools/fuzzing/fuzzing.cpp](src/tools/fuzzing/fuzzing.cpp)
- [src/tools/fuzzing/heap-types.cpp](src/tools/fuzzing/heap-types.cpp)
- [src/tools/fuzzing/heap-types.h](src/tools/fuzzing/heap-types.h)
- [src/tools/fuzzing/random.cpp](src/tools/fuzzing/random.cpp)
- [src/tools/fuzzing/random.h](src/tools/fuzzing/random.h)
- [src/tools/optimization-options.h](src/tools/optimization-options.h)
- [src/tools/wasm-as.cpp](src/tools/wasm-as.cpp)
- [src/tools/wasm-dis.cpp](src/tools/wasm-dis.cpp)
- [src/tools/wasm-fuzz-types.cpp](src/tools/wasm-fuzz-types.cpp)
- [src/tools/wasm-metadce.cpp](src/tools/wasm-metadce.cpp)
- [src/tools/wasm-opt.cpp](src/tools/wasm-opt.cpp)
- [src/wasm-binary.h](src/wasm-binary.h)
- [src/wasm-builder.h](src/wasm-builder.h)
- [src/wasm-interpreter.h](src/wasm-interpreter.h)
- [src/wasm-ir-builder.h](src/wasm-ir-builder.h)
- [src/wasm-traversal.h](src/wasm-traversal.h)
- [src/wasm-type-ordering.h](src/wasm-type-ordering.h)
- [src/wasm-type.h](src/wasm-type.h)
- [src/wasm-validator.h](src/wasm-validator.h)
- [src/wasm.h](src/wasm.h)
- [src/wasm/literal.cpp](src/wasm/literal.cpp)
- [src/wasm/wasm-binary.cpp](src/wasm/wasm-binary.cpp)
- [src/wasm/wasm-ir-builder.cpp](src/wasm/wasm-ir-builder.cpp)
- [src/wasm/wasm-stack.cpp](src/wasm/wasm-stack.cpp)
- [src/wasm/wasm-type.cpp](src/wasm/wasm-type.cpp)
- [src/wasm/wasm-validator.cpp](src/wasm/wasm-validator.cpp)
- [src/wasm/wasm.cpp](src/wasm/wasm.cpp)
- [test/binaryen.js/expressions.js](test/binaryen.js/expressions.js)
- [test/binaryen.js/expressions.js.txt](test/binaryen.js/expressions.js.txt)
- [test/binaryen.js/kitchen-sink.js](test/binaryen.js/kitchen-sink.js)
- [test/binaryen.js/kitchen-sink.js.txt](test/binaryen.js/kitchen-sink.js.txt)
- [test/example/c-api-kitchen-sink.c](test/example/c-api-kitchen-sink.c)
- [test/example/c-api-kitchen-sink.txt](test/example/c-api-kitchen-sink.txt)
- [test/gtest/type-builder.cpp](test/gtest/type-builder.cpp)
- [test/gtest/type-test.h](test/gtest/type-test.h)
- [test/lit/exec/fuzzing-api.wast](test/lit/exec/fuzzing-api.wast)
- [test/lit/fuzz-types.test](test/lit/fuzz-types.test)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/lit/passes/abstract-type-refining-desc.wast](test/lit/passes/abstract-type-refining-desc.wast)
- [test/lit/passes/abstract-type-refining.wast](test/lit/passes/abstract-type-refining.wast)
- [test/lit/passes/gto-desc.wast](test/lit/passes/gto-desc.wast)
- [test/lit/passes/remove-unused-types.wast](test/lit/passes/remove-unused-types.wast)
- [test/lit/passes/signature-refining_gto.wat](test/lit/passes/signature-refining_gto.wat)
- [test/lit/passes/type-merging-desc.wast](test/lit/passes/type-merging-desc.wast)
- [test/lit/passes/type-merging-exact.wast](test/lit/passes/type-merging-exact.wast)
- [test/lit/passes/type-merging-tnh.wast](test/lit/passes/type-merging-tnh.wast)
- [test/lit/passes/type-merging.wast](test/lit/passes/type-merging.wast)
- [test/lit/passes/unsubtyping-desc-tnh.wast](test/lit/passes/unsubtyping-desc-tnh.wast)
- [test/lit/passes/unsubtyping-desc.wast](test/lit/passes/unsubtyping-desc.wast)
- [test/lit/wat-kitchen-sink.wast](test/lit/wat-kitchen-sink.wast)
- [test/passes/fuzz_metrics_noprint.bin.txt](test/passes/fuzz_metrics_noprint.bin.txt)
- [test/passes/fuzz_metrics_passes_noprint.bin.txt](test/passes/fuzz_metrics_passes_noprint.bin.txt)
- [test/passes/translate-to-fuzz_all-features_metrics_noprint.txt](test/passes/translate-to-fuzz_all-features_metrics_noprint.txt)
- [test/spec/descriptors.wast](test/spec/descriptors.wast)
- [test/unit/test_fuzz_empty_data.py](test/unit/test_fuzz_empty_data.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Binaryen project. It serves as a technical reference for engineers to understand the nomenclature used in code, comments, and documentation.

## Core IR Concepts

### Expression
The fundamental unit of Binaryen's Intermediate Representation (IR). Unlike WebAssembly's stack-based binary format, Binaryen IR is primarily an Abstract Syntax Tree (AST). Every instruction is an `Expression`.
*   **Implementation**: `class Expression` in [src/wasm.h:425-465]().
*   **Data Flow**: Expressions are nested to represent the flow of data. For example, a `Binary` expression has two `Expression*` operands.

### Module
The top-level container for all WebAssembly elements including functions, globals, memories, tables, and types.
*   **Implementation**: `class Module` in [src/wasm.h:2076-2245]().

### Literals
A container for a constant value of any WebAssembly type (i32, i64, f32, f64, v128, or references).
*   **Implementation**: `struct Literal` in [src/literal.h:32-250]().
*   **Usage**: Used in the interpreter [src/wasm-interpreter.h:79-137]() and for constant folding.

### Name
A specialized string type used for identifiers (function names, export names, etc.). Binaryen uses a global string pool to make name comparisons efficient (pointer equality).
*   **Implementation**: `struct Name` in [src/support/name.h:35-110]().

---

## Type System Jargon

### HeapType
Represents the underlying definition of a reference type, such as a signature, a struct, or an array.
*   **Implementation**: `class HeapType` in [src/wasm-type.h:130-250]().
*   **Key Functions**: `isSignature()`, `isStruct()`, `isArray()`.

### Isorecursive Types
The type system model used by WebAssembly GC and Binaryen where types are considered identical if their structures are identical, accounting for recursion.
*   **Implementation**: `RecGroup` and `RecGroupHasher` in [src/wasm/wasm-type.cpp:74-147]().
*   **Data Flow**: Binaryen canonicalizes these groups to ensure that equivalent recursive structures share the same representation.

### TypeBuilder
A stateful utility used to create new types, especially recursive ones, by defining temporary types and then "sealing" them into a final `HeapType`.
*   **Implementation**: `class TypeBuilder` in [src/wasm-type.h:550-650]().

---

## Binary Handling & Stack IR

### Stack IR
A linear representation of WebAssembly instructions that closely mirrors the stack-machine nature of the Wasm binary format. Binaryen can generate Stack IR from its AST IR to perform specific optimizations or to speed up binary writing.
*   **Implementation**: `class StackIR` in [src/wasm-stack.h:35-80]().
*   **Logic**: Managed by `StackIRBuilder` [src/wasm-stack.cpp:25-150]().

### LEB128 (Little Endian Base 128)
The variable-length integer encoding used by the WebAssembly binary format.
*   **Implementation**: `struct LEB` in [src/wasm-binary.h:52-150]().
*   **Usage**: `U32LEB`, `S64LEB` etc., used extensively in `WasmBinaryWriter` [src/wasm/wasm-binary.cpp:108-142]().

---

## Optimization & Execution

### Pass / PassRunner
A `Pass` is a discrete optimization or transformation. The `PassRunner` manages the execution of multiple passes, handling parallelization and validation between steps.
*   **Implementation**: `class Pass` in [src/pass.h:50-120]() and `class PassRunner` in [src/pass.h:180-250]().
*   **Registry**: All available passes are registered in `PassRegistry` [src/passes/pass.cpp:38-90]().

### Flow
A concept used within the Binaryen Interpreter to represent the result of an execution, which might be a value (Literal) or a change in control flow (a break/return).
*   **Implementation**: `class Flow` in [src/wasm-interpreter.h:79-137]().

### Grand Unified Flow Analysis (GUFA)
A sophisticated whole-program analysis in Binaryen that tracks the possible values and types that can flow into and out of every expression.
*   **Implementation**: `struct GUFA` in [src/passes/GUFA.cpp:10-150]().

---

## System Architecture Diagrams

### From Natural Language to Code Entities: IR Structure
The following diagram maps high-level WebAssembly concepts to their specific class implementations within Binaryen.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["WebAssembly Module"]
        B["Instruction / AST Node"]
        C["Function Definition"]
        D["Constant Value"]
    end

    subgraph "Code Entity Space (src/wasm.h)"
        A_Code["class Module"]
        B_Code["class Expression"]
        C_Code["class Function"]
        D_Code["struct Literal"]
    end

    A -- "maps to" --> A_Code
    B -- "maps to" --> B_Code
    C -- "maps to" --> C_Code
    D -- "maps to" --> D_Code

    A_Code -->|"contains"| C_Code
    C_Code -->|"body is an"| B_Code
    B_Code -->|"can evaluate to"| D_Code
```
**Sources:** [src/wasm.h:425-465](), [src/wasm.h:1700-1850](), [src/wasm.h:2076-2245](), [src/literal.h:32-100]()

### From Natural Language to Code Entities: Optimization Pipeline
This diagram shows how the conceptual "Optimization Pipeline" is represented by specific classes and control flows in the codebase.

```mermaid
graph LR
    subgraph "Optimization Pipeline"
        Input["Binary Wasm"]
        Reader["Binary Reader"]
        Optimizer["Optimization Passes"]
        Writer["Binary Writer"]
        Output["Optimized Wasm"]
    end

    subgraph "Code Entity Space"
        WBR["class WasmBinaryReader"]
        PR["class PassRunner"]
        P["class Pass"]
        WBW["class WasmBinaryWriter"]
        M["class Module"]
    end

    Input --> WBR
    WBR -->|"parses into"| M
    M --> PR
    PR -->|"executes"| P
    P -->|"transforms"| M
    M --> WBW
    WBW --> Output
```
**Sources:** [src/wasm-binary.h:400-450](), [src/pass.h:180-220](), [src/wasm/wasm-binary.cpp:51-101]()

---

## Miscellaneous Abbreviations

| Abbreviation | Full Name | Definition |
| :--- | :--- | :--- |
| **DCE** | Dead Code Elimination | A pass that removes code that cannot be reached or has no effect [src/passes/pass.cpp:133-134](). |
| **DAE** | Dead Argument Elimination | A pass that removes unused arguments from functions [src/passes/pass.cpp:103-104](). |
| **TTF** | Translate-to-Fuzz | A component that turns random binary data into a valid WebAssembly module for fuzzing [src/tools/fuzzing/fuzzing.cpp:64-130](). |
| **WAT** | WebAssembly Text | The human-readable S-expression format for Wasm. Binaryen uses `WatParser` to load these [src/parser/wat-parser.h](). |
| **RTT** | Run-Time Type | Information used for type checks and casts in Wasm GC. |

**Sources:** [src/passes/pass.cpp:92-200](), [src/tools/fuzzing/fuzzing.cpp:64-130](), [src/binaryen-c.cpp:26-35]()