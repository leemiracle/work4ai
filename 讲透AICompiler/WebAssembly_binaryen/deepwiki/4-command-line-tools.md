<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 4 Command-line Tools · fetched 2026-11-17 -->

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

