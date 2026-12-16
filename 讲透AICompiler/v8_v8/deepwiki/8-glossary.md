<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [BUILD.gn](BUILD.gn)
- [DEPS](DEPS)
- [gni/v8.gni](gni/v8.gni)
- [include/v8-callbacks.h](include/v8-callbacks.h)
- [include/v8-isolate.h](include/v8-isolate.h)
- [include/v8-metrics.h](include/v8-metrics.h)
- [include/v8-sandbox.h](include/v8-sandbox.h)
- [src/DEPS](src/DEPS)
- [src/api/api.cc](src/api/api.cc)
- [src/base/platform/condition-variable.cc](src/base/platform/condition-variable.cc)
- [src/base/platform/condition-variable.h](src/base/platform/condition-variable.h)
- [src/base/platform/mutex.cc](src/base/platform/mutex.cc)
- [src/base/platform/mutex.h](src/base/platform/mutex.h)
- [src/builtins/array-join.tq](src/builtins/array-join.tq)
- [src/builtins/base.tq](src/builtins/base.tq)
- [src/builtins/builtins-ic-gen.cc](src/builtins/builtins-ic-gen.cc)
- [src/builtins/builtins-object-gen.cc](src/builtins/builtins-object-gen.cc)
- [src/builtins/cast.tq](src/builtins/cast.tq)
- [src/builtins/js-to-wasm.tq](src/builtins/js-to-wasm.tq)
- [src/builtins/wasm-to-js.tq](src/builtins/wasm-to-js.tq)
- [src/builtins/wasm.tq](src/builtins/wasm.tq)
- [src/codegen/code-stub-assembler.cc](src/codegen/code-stub-assembler.cc)
- [src/codegen/code-stub-assembler.h](src/codegen/code-stub-assembler.h)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/common/globals.h](src/common/globals.h)
- [src/common/operation.h](src/common/operation.h)
- [src/common/segmented-table-inl.h](src/common/segmented-table-inl.h)
- [src/common/segmented-table.h](src/common/segmented-table.h)
- [src/compiler/js-type-hint-lowering.cc](src/compiler/js-type-hint-lowering.cc)
- [src/compiler/turboshaft/builtin-call-descriptors.h](src/compiler/turboshaft/builtin-call-descriptors.h)
- [src/compiler/turboshaft/turbolev-graph-builder.cc](src/compiler/turboshaft/turbolev-graph-builder.cc)
- [src/execution/isolate.cc](src/execution/isolate.cc)
- [src/execution/isolate.h](src/execution/isolate.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
- [src/heap/evacuation-verifier.cc](src/heap/evacuation-verifier.cc)
- [src/heap/gc-tracer.cc](src/heap/gc-tracer.cc)
- [src/heap/gc-tracer.h](src/heap/gc-tracer.h)
- [src/heap/heap-controller.cc](src/heap/heap-controller.cc)
- [src/heap/heap-controller.h](src/heap/heap-controller.h)
- [src/heap/heap-inl.h](src/heap/heap-inl.h)
- [src/heap/heap-verifier.cc](src/heap/heap-verifier.cc)
- [src/heap/heap.cc](src/heap/heap.cc)
- [src/heap/heap.h](src/heap/heap.h)
- [src/heap/mark-compact-inl.h](src/heap/mark-compact-inl.h)
- [src/heap/mark-compact.cc](src/heap/mark-compact.cc)
- [src/heap/mark-compact.h](src/heap/mark-compact.h)
- [src/heap/minor-mark-sweep.cc](src/heap/minor-mark-sweep.cc)
- [src/heap/scavenger.cc](src/heap/scavenger.cc)
- [src/heap/scavenger.h](src/heap/scavenger.h)
- [src/heap/weak-object-worklists.cc](src/heap/weak-object-worklists.cc)
- [src/heap/weak-object-worklists.h](src/heap/weak-object-worklists.h)
- [src/ic/accessor-assembler.cc](src/ic/accessor-assembler.cc)
- [src/ic/accessor-assembler.h](src/ic/accessor-assembler.h)
- [src/ic/handler-configuration-inl.h](src/ic/handler-configuration-inl.h)
- [src/ic/handler-configuration.cc](src/ic/handler-configuration.cc)
- [src/ic/handler-configuration.h](src/ic/handler-configuration.h)
- [src/ic/ic.cc](src/ic/ic.cc)
- [src/ic/ic.h](src/ic/ic.h)
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/maglev/maglev-basic-block.h](src/maglev/maglev-basic-block.h)
- [src/maglev/maglev-compiler.cc](src/maglev/maglev-compiler.cc)
- [src/maglev/maglev-graph-builder.cc](src/maglev/maglev-graph-builder.cc)
- [src/maglev/maglev-graph-builder.h](src/maglev/maglev-graph-builder.h)
- [src/maglev/maglev-graph-optimizer.cc](src/maglev/maglev-graph-optimizer.cc)
- [src/maglev/maglev-graph-optimizer.h](src/maglev/maglev-graph-optimizer.h)
- [src/maglev/maglev-graph.h](src/maglev/maglev-graph.h)
- [src/maglev/maglev-inlining.cc](src/maglev/maglev-inlining.cc)
- [src/maglev/maglev-inlining.h](src/maglev/maglev-inlining.h)
- [src/maglev/maglev-interpreter-frame-state.cc](src/maglev/maglev-interpreter-frame-state.cc)
- [src/maglev/maglev-interpreter-frame-state.h](src/maglev/maglev-interpreter-frame-state.h)
- [src/maglev/maglev-ir.cc](src/maglev/maglev-ir.cc)
- [src/maglev/maglev-ir.h](src/maglev/maglev-ir.h)
- [src/maglev/maglev-phi-representation-selector.cc](src/maglev/maglev-phi-representation-selector.cc)
- [src/maglev/maglev-phi-representation-selector.h](src/maglev/maglev-phi-representation-selector.h)
- [src/maglev/maglev-post-hoc-optimizations-processors.h](src/maglev/maglev-post-hoc-optimizations-processors.h)
- [src/maglev/maglev-reducer-inl.h](src/maglev/maglev-reducer-inl.h)
- [src/maglev/maglev-reducer.h](src/maglev/maglev-reducer.h)
- [src/objects/feedback-vector-inl.h](src/objects/feedback-vector-inl.h)
- [src/objects/feedback-vector.cc](src/objects/feedback-vector.cc)
- [src/objects/feedback-vector.h](src/objects/feedback-vector.h)
- [src/objects/js-array.tq](src/objects/js-array.tq)
- [src/objects/literal-objects-inl.h](src/objects/literal-objects-inl.h)
- [src/objects/literal-objects.h](src/objects/literal-objects.h)
- [src/objects/literal-objects.tq](src/objects/literal-objects.tq)
- [src/objects/prototype-info-inl.h](src/objects/prototype-info-inl.h)
- [src/objects/prototype-info.h](src/objects/prototype-info.h)
- [src/objects/prototype-info.tq](src/objects/prototype-info.tq)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [src/runtime/runtime-wasm.cc](src/runtime/runtime-wasm.cc)
- [src/runtime/runtime.h](src/runtime/runtime.h)
- [src/sandbox/code-pointer-table-inl.h](src/sandbox/code-pointer-table-inl.h)
- [src/sandbox/code-pointer-table.cc](src/sandbox/code-pointer-table.cc)
- [src/sandbox/code-pointer-table.h](src/sandbox/code-pointer-table.h)
- [src/sandbox/cppheap-pointer-table-inl.h](src/sandbox/cppheap-pointer-table-inl.h)
- [src/sandbox/cppheap-pointer-table.cc](src/sandbox/cppheap-pointer-table.cc)
- [src/sandbox/cppheap-pointer-table.h](src/sandbox/cppheap-pointer-table.h)
- [src/sandbox/external-entity-table-inl.h](src/sandbox/external-entity-table-inl.h)
- [src/sandbox/external-entity-table.h](src/sandbox/external-entity-table.h)
- [src/sandbox/external-pointer-table-inl.h](src/sandbox/external-pointer-table-inl.h)
- [src/sandbox/external-pointer-table.cc](src/sandbox/external-pointer-table.cc)
- [src/sandbox/external-pointer-table.h](src/sandbox/external-pointer-table.h)
- [src/sandbox/indirect-pointer-tag.h](src/sandbox/indirect-pointer-tag.h)
- [src/sandbox/js-dispatch-table-inl.h](src/sandbox/js-dispatch-table-inl.h)
- [src/sandbox/js-dispatch-table.cc](src/sandbox/js-dispatch-table.cc)
- [src/sandbox/js-dispatch-table.h](src/sandbox/js-dispatch-table.h)
- [src/sandbox/tagged-payload.h](src/sandbox/tagged-payload.h)
- [src/sandbox/trusted-pointer-scope.cc](src/sandbox/trusted-pointer-scope.cc)
- [src/sandbox/trusted-pointer-scope.h](src/sandbox/trusted-pointer-scope.h)
- [src/sandbox/trusted-pointer-table-inl.h](src/sandbox/trusted-pointer-table-inl.h)
- [src/sandbox/trusted-pointer-table.cc](src/sandbox/trusted-pointer-table.cc)
- [src/sandbox/trusted-pointer-table.h](src/sandbox/trusted-pointer-table.h)
- [src/torque/ast.h](src/torque/ast.h)
- [src/torque/constants.h](src/torque/constants.h)
- [src/torque/declarable.cc](src/torque/declarable.cc)
- [src/torque/declarable.h](src/torque/declarable.h)
- [src/torque/declaration-visitor.cc](src/torque/declaration-visitor.cc)
- [src/torque/declaration-visitor.h](src/torque/declaration-visitor.h)
- [src/torque/declarations.cc](src/torque/declarations.cc)
- [src/torque/declarations.h](src/torque/declarations.h)
- [src/torque/implementation-visitor.cc](src/torque/implementation-visitor.cc)
- [src/torque/torque-compiler.h](src/torque/torque-compiler.h)
- [src/torque/torque-parser.cc](src/torque/torque-parser.cc)
- [src/torque/type-oracle.h](src/torque/type-oracle.h)
- [src/torque/type-visitor.cc](src/torque/type-visitor.cc)
- [src/torque/types.h](src/torque/types.h)
- [src/wasm/c-api.cc](src/wasm/c-api.cc)
- [src/wasm/module-instantiate.cc](src/wasm/module-instantiate.cc)
- [src/wasm/wasm-builtin-list.h](src/wasm/wasm-builtin-list.h)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [src/wasm/wasm-js.cc](src/wasm/wasm-js.cc)
- [src/wasm/wasm-objects-inl.h](src/wasm/wasm-objects-inl.h)
- [src/wasm/wasm-objects.cc](src/wasm/wasm-objects.cc)
- [src/wasm/wasm-objects.h](src/wasm/wasm-objects.h)
- [src/wasm/wasm-objects.tq](src/wasm/wasm-objects.tq)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-allocation.cc](test/cctest/test-allocation.cc)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/js-perf-test/Array/run.js](test/js-perf-test/Array/run.js)
- [test/mjsunit/array-concat-to-holey-double.js](test/mjsunit/array-concat-to-holey-double.js)
- [test/mjsunit/array-natives-elements.js](test/mjsunit/array-natives-elements.js)
- [test/mjsunit/array-tostring-stack-overflow.js](test/mjsunit/array-tostring-stack-overflow.js)
- [test/mjsunit/baseline/loadic-transition-elements.js](test/mjsunit/baseline/loadic-transition-elements.js)
- [test/mjsunit/equals-feedback.js](test/mjsunit/equals-feedback.js)
- [test/mjsunit/es6/typedarray-proto.js](test/mjsunit/es6/typedarray-proto.js)
- [test/mjsunit/loadic-transition-elements.js](test/mjsunit/loadic-transition-elements.js)
- [test/mjsunit/maglev/truncate-int32-many-uses.js](test/mjsunit/maglev/truncate-int32-many-uses.js)
- [test/mjsunit/maglev/truncate-int32.js](test/mjsunit/maglev/truncate-int32.js)
- [test/mjsunit/sandbox/regress/regress-501115746.js](test/mjsunit/sandbox/regress/regress-501115746.js)
- [test/mjsunit/undefined-double.js](test/mjsunit/undefined-double.js)
- [test/mjsunit/wasm/wasm-to-js-i32-cond.js](test/mjsunit/wasm/wasm-to-js-i32-cond.js)
- [test/test262/local-tests/test/staging/features.txt](test/test262/local-tests/test/staging/features.txt)
- [test/test262/test262.status](test/test262/test262.status)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [test/unittests/torque/torque-unittest.cc](test/unittests/torque/torque-unittest.cc)
- [tools/torque/format-torque.py](tools/torque/format-torque.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts essential for navigating the V8 source code.

## Core Concepts

### Isolate
An `Isolate` is an independent instance of the V8 engine, containing its own heap and state. It represents a single execution environment. Two isolates cannot access each other's objects directly. Isolates are often grouped into an `IsolateGroup` to share resources like the pointer compression cage or the V8 sandbox.
*   **Definition:** [src/execution/isolate.h:236-238]()
*   **Implementation:** [src/execution/isolate.cc:201-220]()
*   **Key Class:** `v8::internal::Isolate` [src/execution/isolate.h:572-574]()

### Context
A `Context` (or `v8::Context`) is a global execution scope that allows separate, unrelated JavaScript applications to run in a single instance of V8. It contains the global object and built-in functions.
*   **Definition:** [src/objects/contexts.h:20-25]()
*   **Native Context:** The internal representation of a context containing all built-in objects and the global proxy. [src/objects/contexts.h:350-355]()

### Handle
A `Handle` is a pointer to a location in a metadata table (the Handle Storage) that points to an object on the heap. This indirection allows the Garbage Collector to move objects without breaking C++ references.
*   **Local Handle:** Managed by `HandleScope`, typically used on the stack. [include/v8-internal.h:450-455]()
*   **Persistent Handle:** Lives across multiple `HandleScope` lifetimes, used for long-lived references managed by `GlobalHandles`. [src/handles/global-handles.h:20-25]()

---

## Compilation Pipeline

### Ignition
V8’s bytecode interpreter. It generates bytecode from the AST and executes it using a register-based architecture.
*   **Bytecode Array:** The sequence of instructions generated for a function, including a constant pool and source position table. [src/objects/bytecode-array.h:25-30]()
*   **Interpreter:** The core logic responsible for dispatching bytecodes. [src/interpreter/interpreter.h:20-25]()

### Sparkplug
A non-optimizing "baseline" compiler that converts Ignition bytecode directly into machine code. It is designed to be extremely fast by avoiding heavy analysis, essentially "threading" the bytecode.
*   **Enable Flag:** `v8_enable_sparkplug` [src/flags/flag-definitions.h:175-179]()
*   **Batch Compilation:** Managed by `BaselineBatchCompiler`. [src/execution/isolate.cc:37-37]()

### Maglev
The mid-tier optimizing compiler. It uses a Static Single Assignment (SSA) based intermediate representation (Maglev IR) to perform optimizations like type inference and inlining with lower overhead than Turboshaft.
*   **Graph Builder:** The `MaglevGraphBuilder` class iterates over bytecode to produce the Maglev graph. [src/maglev/maglev-graph-builder.cc:112-116]()
*   **IR Nodes:** SSA nodes representing operations (e.g., `Int32Add`, `Float64Abs`). [src/maglev/maglev-ir.h:128-167]()
*   **Phi Nodes:** Represent values at merge points in the control flow graph. [src/maglev/maglev-ir.cc:66-68]()

### Turboshaft
The modern optimizing compiler framework replacing the older Turbofan. It utilizes a type-centric IR and a "reducer" pattern for optimizations.
*   **Pipeline:** Orchestrates the transition from bytecode/Maglev to highly optimized machine code. [src/compiler/pipeline.cc:15-30]()
*   **Wasm Integration:** Uses `TurboshaftGraphBuildingInterface` for WebAssembly optimization. [src/wasm/turboshaft-graph-interface.cc:10-30]()

### Natural Language to Code Entity Mapping: Compilation
The following diagram maps high-level compilation stages to their primary classes and files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Parse["Parsing"]
        Interp["Interpretation"]
        MidTier["Mid-Tier JIT"]
        TopTier["Optimizing JIT"]
    end

    subgraph "Code Entity Space"
        ParserClass["Parser (src/parsing/parser.h)"]
        Ignition["Interpreter (src/interpreter/interpreter.h)"]
        MaglevBuilder["MaglevGraphBuilder (src/maglev/maglev-graph-builder.h)"]
        Turboshaft["Pipeline (src/compiler/pipeline.cc)"]
    end

    Parse --> ParserClass
    Interp --> Ignition
    MidTier --> MaglevBuilder
    TopTier --> Turboshaft
```
Sources: [src/parsing/parser.h:1-20](), [src/interpreter/interpreter.h:1-20](), [src/maglev/maglev-graph-builder.h:112-114](), [src/compiler/pipeline.cc:1-30]()

---

## Memory Management

### Heap
The memory region where all JavaScript objects are allocated. It is managed by the `Heap` class and divided into spaces based on object lifecycle and type.
*   **New Space:** For young objects, typically collected via the Scavenger. [src/heap/heap.h:129-130]()
*   **Old Space:** For objects that have survived garbage collection in the New Space. [src/heap/heap.h:121-122]()
*   **Code Space:** Specifically for executable code objects, often isolated for security (W^X). [src/heap/heap.h:89-90]()
*   **Implementation:** The central coordinator for allocation and GC. [src/heap/heap.cc:148-160]()

### Garbage Collector (GC)
*   **Scavenger:** A generational collector for the young generation. [src/heap/scavenger.cc:10-25]()
*   **Mark-Compact:** A full collector that performs marking, sweeping, and optional compaction. [src/heap/mark-compact.cc:10-30]()
*   **GCTracer:** Records performance metrics for GC cycles. [src/heap/heap.h:95-95]()

### Write Barrier
A mechanism to maintain the "generational hypothesis" by tracking pointers from old-generation objects to new-generation objects.
*   **Verification:** Enabled via `v8_enable_verify_write_barriers`. [BUILD.gn:55-56]()
*   **Implementation:** Fast-path logic usually inlined in generated code. [src/heap/heap-write-barrier-inl.h:5-15]()

---

## WebAssembly (Wasm)

### Liftoff
The baseline compiler for WebAssembly, prioritizing compilation speed to enable near-instant startup of Wasm modules.
*   **Implementation:** [src/wasm/baseline/liftoff-compiler.cc:10-25]()

### Wasm Object Model
*   **WasmModuleObject:** The JS wrapper for a compiled Wasm module. [src/wasm/wasm-objects.h:20-30]()
*   **WasmTrustedInstanceData:** Internal, sensitive state for a Wasm instance, kept outside the main sandbox. [src/wasm/wasm-objects.h:159-162]()
*   **WasmDispatchTable:** Manages indirect function calls in Wasm. [src/wasm/wasm-objects.cc:10-30]()

### Mapping Wasm Concepts to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        WasmModule["Wasm Module"]
        WasmInst["Wasm Instance"]
        WasmEngine["Wasm Engine"]
    end

    subgraph "Code Entity Space"
        WasmModuleObject["WasmModuleObject (src/wasm/wasm-objects.h)"]
        WasmInstanceObject["WasmInstanceObject (src/wasm/wasm-objects.h)"]
        WasmEngineClass["WasmEngine (src/wasm/wasm-engine.h)"]
    end

    WasmModule --> WasmModuleObject
    WasmInst --> WasmInstanceObject
    WasmEngine --> WasmEngineClass
```
Sources: [src/wasm/wasm-objects.h:1-100](), [src/wasm/wasm-engine.h:1-50]()

---

## Build and Tooling

### Flags
V8's behavior is highly configurable via flags defined in `flag-definitions.h`.
*   **Implications:** A system where one flag can automatically enable or disable others (e.g., `--future` enables experimental features). [src/flags/flag-definitions.h:15-30]()
*   **Macros:** Use of `DEFINE_BOOL`, `DEFINE_INT`, and `DEFINE_IMPLICATION` to register flags. [src/flags/flag-definitions.h:63-75]()

### Torque
A domain-specific language for writing V8 built-ins. It provides strong typing and generates CodeStubAssembler (CSA) code.
*   **Build Integration:** Torque files are processed during the build to generate C++ and CSA headers. [BUILD.bazel:21-22]()

### Status Files (`.status`)
Configuration files used by the V8 test runner to manage test expectations across different architectures and build modes.
*   **Syntax:** Lists test names followed by expected outcomes like `FAIL`, `SKIP`, or `PASS`. [test/test262/test262.status:28-48]()

---

## Abbreviations Table

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **AST** | Abstract Syntax Tree | The intermediate tree representation produced by the parser. | [src/parsing/parser.h:125-130]() |
| **CSA** | CodeStubAssembler | A C++ API for generating machine code via a portable assembly-like layer. | [src/codegen/code-stub-assembler.h:1-20]() |
| **SFI** | SharedFunctionInfo | Metadata shared between multiple function instances (closures). | [src/objects/shared-function-info.h:20-30]() |
| **Smi** | Small Integer | Immediate integer values stored directly in a tagged pointer. | [src/objects/smi.h:15-20]() |
| **MAP** | Hidden Class | Internal object that describes the shape/properties of a JS object. | [src/objects/map.h:20-40]()

Sources: [src/parsing/parser.h:1-200](), [src/codegen/code-stub-assembler.h:1-20](), [src/objects/shared-function-info.h:1-50](), [src/objects/smi.h:1-30](), [src/objects/map.h:1-100]()