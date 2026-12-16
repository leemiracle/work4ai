<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 3 JavaScript Compilation Pipeline · fetched 2026-11-17 -->

# JavaScript Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/baseline/baseline-batch-compiler.cc](src/baseline/baseline-batch-compiler.cc)
- [src/baseline/baseline-compiler.cc](src/baseline/baseline-compiler.cc)
- [src/builtins/builtins-internal-gen.cc](src/builtins/builtins-internal-gen.cc)
- [src/codegen/compiler.cc](src/codegen/compiler.cc)
- [src/codegen/compiler.h](src/codegen/compiler.h)
- [src/codegen/pending-optimization-table.cc](src/codegen/pending-optimization-table.cc)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc](src/compiler-dispatcher/optimizing-compile-dispatcher.cc)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.h](src/compiler-dispatcher/optimizing-compile-dispatcher.h)
- [src/compiler/bytecode-graph-builder.cc](src/compiler/bytecode-graph-builder.cc)
- [src/compiler/code-assembler.cc](src/compiler/code-assembler.cc)
- [src/compiler/code-assembler.h](src/compiler/code-assembler.h)
- [src/compiler/common-operator.cc](src/compiler/common-operator.cc)
- [src/compiler/common-operator.h](src/compiler/common-operator.h)
- [src/compiler/graph-assembler.cc](src/compiler/graph-assembler.cc)
- [src/compiler/graph-assembler.h](src/compiler/graph-assembler.h)
- [src/compiler/js-generic-lowering.cc](src/compiler/js-generic-lowering.cc)
- [src/compiler/js-intrinsic-lowering.cc](src/compiler/js-intrinsic-lowering.cc)
- [src/compiler/js-operator.cc](src/compiler/js-operator.cc)
- [src/compiler/js-operator.h](src/compiler/js-operator.h)
- [src/compiler/js-typed-lowering.cc](src/compiler/js-typed-lowering.cc)
- [src/compiler/operator-properties.cc](src/compiler/operator-properties.cc)
- [src/compiler/raw-machine-assembler.cc](src/compiler/raw-machine-assembler.cc)
- [src/compiler/raw-machine-assembler.h](src/compiler/raw-machine-assembler.h)
- [src/compiler/turbofan-typer.cc](src/compiler/turbofan-typer.cc)
- [src/deoptimizer/deoptimizer.cc](src/deoptimizer/deoptimizer.cc)
- [src/deoptimizer/deoptimizer.h](src/deoptimizer/deoptimizer.h)
- [src/execution/tiering-manager.cc](src/execution/tiering-manager.cc)
- [src/interpreter/interpreter-assembler.cc](src/interpreter/interpreter-assembler.cc)
- [src/interpreter/interpreter-assembler.h](src/interpreter/interpreter-assembler.h)
- [src/interpreter/interpreter.cc](src/interpreter/interpreter.cc)
- [src/objects/elements-kind.cc](src/objects/elements-kind.cc)
- [src/objects/elements-kind.h](src/objects/elements-kind.h)
- [src/objects/elements.h](src/objects/elements.h)
- [src/objects/js-function-inl.h](src/objects/js-function-inl.h)
- [src/objects/js-function.cc](src/objects/js-function.cc)
- [src/objects/js-function.h](src/objects/js-function.h)
- [src/runtime/runtime-compiler.cc](src/runtime/runtime-compiler.cc)
- [src/runtime/runtime-test.cc](src/runtime/runtime-test.cc)
- [src/runtime/runtime.cc](src/runtime/runtime.cc)
- [test/mjsunit/call-intrinsic-fuzzing.js](test/mjsunit/call-intrinsic-fuzzing.js)
- [test/mjsunit/compiler/efficiency-mode-limits-tiering.js](test/mjsunit/compiler/efficiency-mode-limits-tiering.js)
- [test/mjsunit/regress-383854199.js](test/mjsunit/regress-383854199.js)
- [test/mjsunit/regress/regress-382867816.js](test/mjsunit/regress/regress-382867816.js)
- [test/mjsunit/regress/regress-397720949.js](test/mjsunit/regress/regress-397720949.js)
- [test/mjsunit/regress/regress-499667401.js](test/mjsunit/regress/regress-499667401.js)
- [test/mjsunit/sandbox/regress/regress-501626906.js](test/mjsunit/sandbox/regress/regress-501626906.js)
- [test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc](test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc)
- [test/unittests/objects/dictionary-unittest.cc](test/unittests/objects/dictionary-unittest.cc)

</details>



## Purpose and Scope

This document describes V8's multi-tier JavaScript compilation pipeline, from initial bytecode interpretation through progressive optimization stages. It covers the architecture of:

- **Ignition**: Bytecode interpreter that executes JavaScript immediately.
- **Sparkplug**: Fast baseline compiler generating unoptimized machine code.
- **Maglev**: Mid-tier optimizing compiler with graph-based IR and speculative optimizations.
- **TurboFan/Turboshaft**: Top-tier optimizing compiler with aggressive optimizations.

The document explains tier-up decisions, feedback collection, the reducer architecture used in optimization, and deoptimization mechanisms.

**Related Pages:**
- For details on phases, see [Compilation Strategy and Pipeline Phases](#3.1).
- For the mid-tier compiler, see [Maglev Mid-Tier Compiler](#3.2).
- For the top-tier compiler, see [Turboshaft Optimizing Compiler](#3.3).
- For the bailout mechanism, see [Deoptimizer](#3.4).

## Compilation Pipeline Overview

V8 employs a progressive compilation strategy that balances startup time and peak performance. JavaScript functions begin executing in the interpreter, and hot code paths are progressively compiled to more optimized tiers based on runtime feedback.

### Tiered Compilation Architecture

```mermaid
graph TD
    Source["JavaScript Source"]
    Parser["Parser<br/>src/parsing/parser.cc"]
    AST["Abstract Syntax Tree"]
    BytecodeGen["BytecodeGenerator<br/>src/interpreter/bytecode-generator.cc"]
    Bytecode["BytecodeArray<br/>src/objects/bytecode-array.h"]
    
    Ignition["Ignition Interpreter<br/>src/interpreter/interpreter.cc"]
    Feedback["FeedbackVector<br/>src/objects/feedback-vector.h"]
    
    TieringManager["TieringManager<br/>src/execution/tiering-manager.cc"]
    
    Sparkplug["Sparkplug Compiler<br/>src/baseline/baseline-compiler.cc"]
    Maglev["Maglev Compiler<br/>src/maglev/maglev.cc"]
    Turbo["Turboshaft Compiler<br/>src/compiler/pipeline.cc"]
    
    Deopt["Deoptimizer<br/>src/deoptimizer/deoptimizer.cc"]
    
    Source --> Parser
    Parser --> AST
    AST --> BytecodeGen
    BytecodeGen --> Bytecode
    Bytecode --> Ignition
    
    Ignition --> Feedback
    Feedback --> TieringManager
    
    TieringManager --> Sparkplug
    TieringManager --> Maglev
    TieringManager --> Turbo
    
    Maglev -.-> Deopt
    Turbo -.-> Deopt
    Deopt --> Ignition
```

**Sources:**
- [src/codegen/compiler.cc:81-110]()
- [src/execution/tiering-manager.cc:1-100]()
- [src/objects/js-function-inl.h:63-70]()

### Tier Characteristics

| Tier | Compilation Speed | Code Quality | Key Classes |
|------|------------------|--------------|-------------|
| **Ignition** | N/A (interpreted) | Low | `Interpreter`, `BytecodeGenerator` |
| **Sparkplug** | Very fast | Medium-low | `BaselineCompiler` |
| **Maglev** | Fast | Medium-high | `MaglevGraphBuilder`, `MaglevReducer` |
| **Turboshaft** | Slow | Very high | `Pipeline`, `TurbofanCompilationJob` |

**Sources:**
- [src/baseline/baseline-compiler.cc:63-82]()
- [src/codegen/compiler.cc:165-175]()
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc:147-171]()

## Ignition Interpreter

Ignition is V8's bytecode interpreter that executes JavaScript immediately after parsing with minimal compilation overhead. It generates compact bytecode and collects runtime feedback for optimizing compilers.

### Bytecode Generation

The `BytecodeGenerator` converts the AST into a `BytecodeArray`. Each bytecode instruction operates on interpreter registers and may reference the `FeedbackVector`. Functions are initially compiled lazily via `Runtime_CompileLazy`.

**Sources:**
- [src/runtime/runtime-compiler.cc:139-164]()
- [src/compiler/bytecode-graph-builder.cc:41-57]()

### Feedback Collection

During execution, Ignition updates the `FeedbackVector` associated with the `JSFunction`. This feedback includes type information for property accesses and call targets. The `JSFunction` class manages the transition between bytecode and optimized code through the `JSDispatchTable`.

**Sources:**
- [src/objects/js-function-inl.h:36-50]()
- [src/objects/js-function-inl.h:95-111]()

## Sparkplug Baseline Compiler

Sparkplug is a non-optimizing compiler that translates bytecode directly into native code. It is designed to be extremely fast, often referred to as a "one-pass" compiler.

### Compilation Strategy

Sparkplug achieves its speed by avoiding an Intermediate Representation (IR). The `BaselineCompiler` iterates over the `BytecodeArray` and emits machine code using the `BaselineAssembler`. It supports architecture-specific backends for x64, ARM64, and others.

```mermaid
graph LR
    Bytecode["BytecodeArray<br/>src/objects/bytecode-array.h"]
    Compiler["BaselineCompiler<br/>src/baseline/baseline-compiler.cc"]
    Assembler["BaselineAssembler<br/>src/baseline/baseline-assembler.h"]
    NativeCode["Native Code"]
    
    Bytecode --> Compiler
    Compiler --> Assembler
    Assembler --> NativeCode
```

**Sources:**
- [src/baseline/baseline-compiler.cc:37-59]()
- [src/baseline/baseline-compiler.cc:73-82]()
- [src/runtime/runtime-compiler.cc:166-173]()

## Maglev Mid-Tier Optimizer

Maglev provides a middle ground between Sparkplug and Turboshaft. It uses a graph-based IR but performs fewer and faster optimization passes than the top tier.

### Graph Building and Dispatch

Maglev uses the `MaglevConcurrentDispatcher` to handle background compilation. It generates code that includes speculative checks; if these checks fail, the function deoptimizes back to interpreted code.

**Sources:**
- [src/codegen/compiler.cc:76-79]()
- [src/codegen/compiler.cc:98-107]()
- [src/runtime/runtime-test.cc:100-101]()

## Turboshaft Optimizing Compiler

Turboshaft is V8's top-tier compiler, replacing the older TurboFan sea-of-nodes IR. It achieves peak performance through a sophisticated pipeline of reducers and low-level machine optimizations.

### Optimization Pipeline

The compilation is managed by `TurbofanCompilationJob`. Background compilation is orchestrated by the `OptimizingCompileTaskExecutor`, which dequeues jobs and executes them on worker threads.

```mermaid
graph TD
    Queue["input_queue_<br/>src/compiler-dispatcher/optimizing-compile-dispatcher.h"]
    Executor["OptimizingCompileTaskExecutor<br/>src/compiler-dispatcher/optimizing-compile-dispatcher.cc"]
    Job["TurbofanCompilationJob<br/>src/codegen/compiler.h"]
    RCS["RuntimeCallStats<br/>src/logging/runtime-call-stats.h"]
    
    Queue --> Executor
    Executor --> Job
    Job --> RCS
```

**Sources:**
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc:29-83]()
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc:147-171]()
- [src/compiler/code-assembler.cc:167-188]()

## Tier-Up and Deoptimization

### Tier-Up Decisions

The `TieringManager` tracks function hotness. When a function reaches a specific threshold, it is scheduled for optimization. The `JSFunction`'s `dispatch_handle` is updated to point to the new, more optimized code.

**Sources:**
- [src/execution/tiering-manager.cc:1-100]()
- [src/objects/js-function-inl.h:171-180]()

### Deoptimization

If an optimized function's speculative assumptions are violated, the `Deoptimizer` is invoked. It reconstructs the interpreted frame state from the optimized stack frame using `TranslatedState`.

**Sources:**
- [src/deoptimizer/deoptimizer.cc:55-117]()
- [src/deoptimizer/deoptimizer.cc:127-150]()
- [src/runtime/runtime-compiler.cc:14-21]()

For more details on specific components, refer to the child pages:
- [Compilation Strategy and Pipeline Phases](#3.1)
- [Maglev Mid-Tier Compiler](#3.2)
- [Turboshaft Optimizing Compiler](#3.3)
- [Deoptimizer](#3.4)

---

