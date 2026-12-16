<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 8 Glossary · fetched 2026-11-17 -->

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