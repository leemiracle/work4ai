<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 1 Introduction to Binaryen · fetched 2026-11-17 -->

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

