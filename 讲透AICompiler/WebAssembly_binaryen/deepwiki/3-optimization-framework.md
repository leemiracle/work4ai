<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 3 Optimization Framework · fetched 2026-11-17 -->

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

