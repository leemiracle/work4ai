<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 6 JavaScript Engine (LibJS) · fetched 2026-12-07 -->

# JavaScript Engine (LibJS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AK/LsanSuppressions.h](AK/LsanSuppressions.h)
- [Libraries/LibJS/Flap/tests/interpreter-assembly/aarch64.S](Libraries/LibJS/Flap/tests/interpreter-assembly/aarch64.S)
- [Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S](Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S)
- [Libraries/LibJS/Flap/tests/interpreter-layout.conf](Libraries/LibJS/Flap/tests/interpreter-layout.conf)
- [Libraries/LibJS/Interpreter/interpreter.flap](Libraries/LibJS/Interpreter/interpreter.flap)
- [Libraries/LibJS/JIT/ARCHITECTURE.md](Libraries/LibJS/JIT/ARCHITECTURE.md)
- [Libraries/LibJS/JIT/Rust/src/builder/arguments.rs](Libraries/LibJS/JIT/Rust/src/builder/arguments.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/caches.rs](Libraries/LibJS/JIT/Rust/src/builder/caches.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/checks.rs](Libraries/LibJS/JIT/Rust/src/builder/checks.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/handling.rs](Libraries/LibJS/JIT/Rust/src/builder/handling.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/inlining.rs](Libraries/LibJS/JIT/Rust/src/builder/inlining.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/intrinsics.rs](Libraries/LibJS/JIT/Rust/src/builder/intrinsics.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/mod.rs](Libraries/LibJS/JIT/Rust/src/builder/mod.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/osr.rs](Libraries/LibJS/JIT/Rust/src/builder/osr.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/property_access.rs](Libraries/LibJS/JIT/Rust/src/builder/property_access.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/property_additions.rs](Libraries/LibJS/JIT/Rust/src/builder/property_additions.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/speculation.rs](Libraries/LibJS/JIT/Rust/src/builder/speculation.rs)
- [Libraries/LibJS/JIT/Rust/src/builder/tests.rs](Libraries/LibJS/JIT/Rust/src/builder/tests.rs)
- [Libraries/LibJS/JIT/Rust/src/bytecode/cfg.rs](Libraries/LibJS/JIT/Rust/src/bytecode/cfg.rs)
- [Libraries/LibJS/JIT/Rust/src/bytecode/liveness.rs](Libraries/LibJS/JIT/Rust/src/bytecode/liveness.rs)
- [Libraries/LibJS/JIT/Rust/src/bytecode/mod.rs](Libraries/LibJS/JIT/Rust/src/bytecode/mod.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/call.rs](Libraries/LibJS/JIT/Rust/src/codegen/call.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/call_stub.rs](Libraries/LibJS/JIT/Rust/src/codegen/call_stub.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/mod.rs](Libraries/LibJS/JIT/Rust/src/codegen/mod.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/probes.rs](Libraries/LibJS/JIT/Rust/src/codegen/probes.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/probes/keyed.rs](Libraries/LibJS/JIT/Rust/src/codegen/probes/keyed.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/probes/megamorphic.rs](Libraries/LibJS/JIT/Rust/src/codegen/probes/megamorphic.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/probes/property.rs](Libraries/LibJS/JIT/Rust/src/codegen/probes/property.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/tests.rs](Libraries/LibJS/JIT/Rust/src/codegen/tests.rs)
- [Libraries/LibJS/JIT/Rust/src/codegen/tests/lowerings.rs](Libraries/LibJS/JIT/Rust/src/codegen/tests/lowerings.rs)
- [Libraries/LibJS/JIT/Rust/src/ir/dump.rs](Libraries/LibJS/JIT/Rust/src/ir/dump.rs)
- [Libraries/LibJS/JIT/Rust/src/ir/mod.rs](Libraries/LibJS/JIT/Rust/src/ir/mod.rs)
- [Libraries/LibJS/JIT/Rust/src/passes/verify.rs](Libraries/LibJS/JIT/Rust/src/passes/verify.rs)
- [Libraries/LibJS/JIT/Rust/src/regalloc/mod.rs](Libraries/LibJS/JIT/Rust/src/regalloc/mod.rs)
- [Libraries/LibJS/JIT/Rust/src/snapshot.rs](Libraries/LibJS/JIT/Rust/src/snapshot.rs)
- [Libraries/LibJS/Runtime/ExecutionContext.h](Libraries/LibJS/Runtime/ExecutionContext.h)
- [Libraries/LibJS/Rust/generate/layout_header.rs](Libraries/LibJS/Rust/generate/layout_header.rs)
- [Libraries/LibJS/Rust/generate/layout_table.rs](Libraries/LibJS/Rust/generate/layout_table.rs)
- [Libraries/LibJS/Rust/generate/ops.rs](Libraries/LibJS/Rust/generate/ops.rs)
- [Libraries/LibJS/Rust/src/bytecode/constant_fold.rs](Libraries/LibJS/Rust/src/bytecode/constant_fold.rs)
- [Libraries/LibJS/Rust/src/bytecode/encoding.rs](Libraries/LibJS/Rust/src/bytecode/encoding.rs)
- [Libraries/LibJS/Rust/src/bytecode/executable.rs](Libraries/LibJS/Rust/src/bytecode/executable.rs)
- [Libraries/LibJS/Rust/src/bytecode/mod.rs](Libraries/LibJS/Rust/src/bytecode/mod.rs)
- [Libraries/LibJS/Rust/src/bytecode/property_access.rs](Libraries/LibJS/Rust/src/bytecode/property_access.rs)
- [Libraries/LibJS/Rust/src/bytecode/reference_text.rs](Libraries/LibJS/Rust/src/bytecode/reference_text.rs)
- [Libraries/LibJS/Rust/src/bytecode/source_map.rs](Libraries/LibJS/Rust/src/bytecode/source_map.rs)
- [Libraries/LibJS/Rust/src/frontend_host.rs](Libraries/LibJS/Rust/src/frontend_host.rs)
- [Libraries/LibJS/Rust/src/host.rs](Libraries/LibJS/Rust/src/host.rs)
- [Libraries/LibJS/Rust/src/interpreter/execution_context.rs](Libraries/LibJS/Rust/src/interpreter/execution_context.rs)
- [Libraries/LibJS/Rust/src/interpreter/run.rs](Libraries/LibJS/Rust/src/interpreter/run.rs)
- [Libraries/LibJS/Rust/src/interpreter/slow_paths/bindings.rs](Libraries/LibJS/Rust/src/interpreter/slow_paths/bindings.rs)
- [Libraries/LibJS/Rust/src/interpreter/slow_paths/calls.rs](Libraries/LibJS/Rust/src/interpreter/slow_paths/calls.rs)
- [Libraries/LibJS/Rust/src/interpreter/slow_paths/feedback.rs](Libraries/LibJS/Rust/src/interpreter/slow_paths/feedback.rs)
- [Libraries/LibJS/Rust/src/interpreter/slow_paths/mod.rs](Libraries/LibJS/Rust/src/interpreter/slow_paths/mod.rs)
- [Libraries/LibJS/Rust/src/interpreter/slow_paths/property_access.rs](Libraries/LibJS/Rust/src/interpreter/slow_paths/property_access.rs)
- [Libraries/LibJS/Rust/src/interpreter/vm.rs](Libraries/LibJS/Rust/src/interpreter/vm.rs)
- [Libraries/LibJS/Rust/src/jit/calls.rs](Libraries/LibJS/Rust/src/jit/calls.rs)
- [Libraries/LibJS/Rust/src/jit/runtime_info.rs](Libraries/LibJS/Rust/src/jit/runtime_info.rs)
- [Libraries/LibJS/Rust/src/jit/snapshot.rs](Libraries/LibJS/Rust/src/jit/snapshot.rs)
- [Libraries/LibJS/Rust/src/layout/execution_context.rs](Libraries/LibJS/Rust/src/layout/execution_context.rs)
- [Libraries/LibJS/Rust/src/layout/function_object.rs](Libraries/LibJS/Rust/src/layout/function_object.rs)
- [Libraries/LibJS/Rust/src/layout/property_lookup_cache.rs](Libraries/LibJS/Rust/src/layout/property_lookup_cache.rs)
- [Libraries/LibJS/Rust/src/lib.rs](Libraries/LibJS/Rust/src/lib.rs)
- [Libraries/LibJS/Rust/src/runtime/abstract_operations.rs](Libraries/LibJS/Rust/src/runtime/abstract_operations.rs)
- [Libraries/LibJS/Rust/src/runtime/big_int_algorithms.rs](Libraries/LibJS/Rust/src/runtime/big_int_algorithms.rs)
- [Libraries/LibJS/Rust/src/runtime/ecmascript_function_object.rs](Libraries/LibJS/Rust/src/runtime/ecmascript_function_object.rs)
- [Libraries/LibJS/Rust/src/runtime/function_object.rs](Libraries/LibJS/Rust/src/runtime/function_object.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/collator.rs](Libraries/LibJS/Rust/src/runtime/intl/collator.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/date_time_format.rs](Libraries/LibJS/Rust/src/runtime/intl/date_time_format.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/display_names.rs](Libraries/LibJS/Rust/src/runtime/intl/display_names.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/duration_format.rs](Libraries/LibJS/Rust/src/runtime/intl/duration_format.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/list_format.rs](Libraries/LibJS/Rust/src/runtime/intl/list_format.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/number_format.rs](Libraries/LibJS/Rust/src/runtime/intl/number_format.rs)
- [Libraries/LibJS/Rust/src/runtime/intl/relative_time_format.rs](Libraries/LibJS/Rust/src/runtime/intl/relative_time_format.rs)
- [Libraries/LibJS/Rust/src/runtime/math_object.rs](Libraries/LibJS/Rust/src/runtime/math_object.rs)
- [Libraries/LibJS/Rust/src/runtime/native_function.rs](Libraries/LibJS/Rust/src/runtime/native_function.rs)
- [Libraries/LibJS/Rust/src/runtime/object.rs](Libraries/LibJS/Rust/src/runtime/object.rs)
- [Libraries/LibJS/Rust/src/runtime/shape.rs](Libraries/LibJS/Rust/src/runtime/shape.rs)
- [Libraries/LibJS/Rust/src/runtime/shared_function_instance_data.rs](Libraries/LibJS/Rust/src/runtime/shared_function_instance_data.rs)
- [Libraries/LibJS/Rust/src/runtime/value_conversions.rs](Libraries/LibJS/Rust/src/runtime/value_conversions.rs)
- [Libraries/LibJS/Rust/src/test_host.rs](Libraries/LibJS/Rust/src/test_host.rs)
- [Tests/LibJS/Runtime/builtins/BigInt/BigInt.asUintN.js](Tests/LibJS/Runtime/builtins/BigInt/BigInt.asUintN.js)
- [Tests/LibJS/Runtime/builtins/BigInt/BigInt.js](Tests/LibJS/Runtime/builtins/BigInt/BigInt.js)
- [Tests/LibJS/Runtime/builtins/BigInt/bigint-basic.js](Tests/LibJS/Runtime/builtins/BigInt/bigint-basic.js)
- [Tests/LibJS/Runtime/builtins/Math/Math.hypot.js](Tests/LibJS/Runtime/builtins/Math/Math.hypot.js)
- [Tests/LibJS/Runtime/classes/class-super-call-paths.js](Tests/LibJS/Runtime/classes/class-super-call-paths.js)
- [Tests/LibJS/Runtime/exponentiation-basic.js](Tests/LibJS/Runtime/exponentiation-basic.js)
- [Tests/LibJS/Runtime/to-number-basic.js](Tests/LibJS/Runtime/to-number-basic.js)

</details>



## Purpose and scope

LibJS is Ladybird’s JavaScript engine. Its Rust implementation includes a bytecode runtime and interpreter, an optimizing JIT, and the JavaScript object model. The interpreter’s instruction semantics are described in Flap, which generates platform-specific assembly. The engine also exposes host hooks for embedding behavior. This parent page maps the main components; for subsystem details, see the child pages below. [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-57](), [Libraries/LibJS/Rust/src/runtime/object.rs:15-60](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S:1-16]()

Sources: [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-57](), [Libraries/LibJS/Rust/src/runtime/object.rs:15-60](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S:1-16]()

## 1. Architecture Overview

LibJS connects bytecode execution to JavaScript runtime services and, for sufficiently hot code, to an optimizing JIT. Interpreter feedback and property lookup caches are part of the bridge between execution and optimization: the JIT snapshots executable state and feedback, then compiles from that snapshot. [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/JIT/ARCHITECTURE.md:11-35](), [Libraries/LibJS/JIT/Rust/src/snapshot.rs:51-95]()

The Rust VM also provides host hooks for embedding-specific behavior, including code retrieval for `eval`, promise-job handling, and private-element checks. For detailed coverage of each subsystem, see [Bytecode Compilation and Interpretation](#6.1), [Runtime, Objects and Builtins](#6.2), [JIT Compiler](#6.3), and [Regular Expression Engine (LibRegex)](#6.4). [Libraries/LibJS/Rust/src/interpreter/vm.rs:129-158]()

Sources: [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/JIT/ARCHITECTURE.md:11-35](), [Libraries/LibJS/JIT/Rust/src/snapshot.rs:51-95](), [Libraries/LibJS/Rust/src/interpreter/vm.rs:129-158]()

### Execution flow: system concepts mapped to code entities

**Diagram 1. From JavaScript execution to LibJS components**

```mermaid
flowchart LR
    Source["JavaScript source"] --> Runtime["Vm"]
    Runtime --> Executable["Executable"]
    Executable --> Interpreter["interpreter.flap"]
    Interpreter --> Feedback["ExecutableFeedback"]
    Feedback --> Snapshot["SnapshotBuilder"]
    Snapshot --> Compiler["libjs_jit compiler"]
    Compiler --> Codegen["codegen::mod"]
    Codegen --> Native["Compiled code"]
```

The diagram summarizes the relationship between the runtime, executable data, Flap interpreter semantics, and JIT compilation. [Libraries/LibJS/Rust/src/interpreter/vm.rs:22-34](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/JIT/ARCHITECTURE.md:13-35](), [Libraries/LibJS/JIT/Rust/src/snapshot.rs:105-125](), [Libraries/LibJS/JIT/Rust/src/codegen/mod.rs:7-25]()

Sources: [Libraries/LibJS/Rust/src/interpreter/vm.rs:22-34](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/JIT/ARCHITECTURE.md:13-35](), [Libraries/LibJS/JIT/Rust/src/snapshot.rs:105-125](), [Libraries/LibJS/JIT/Rust/src/codegen/mod.rs:7-25]()

### Runtime concepts mapped to code entities

**Diagram 2. JavaScript values, objects, and execution state**

```mermaid
flowchart TD
    VM["Vm"] --> Context["ExecutionContext"]
    VM --> Realm["Realm"]
    Context --> Function["EcmascriptFunctionObject"]
    Function --> Executable["Executable"]
    Executable --> Cache["PropertyLookupCache"]
    Object["Object"] --> Shape["Shape"]
    Object --> Value["Value"]
    Object --> Cache
```

The Rust runtime’s code references these entities together: `Vm` imports execution-context, realm, function-object, object, value, and executable types; object property-access metadata and executable cache structures connect object operations to lookup caching. [Libraries/LibJS/Rust/src/interpreter/vm.rs:22-57](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:33-60](), [Libraries/LibJS/Rust/src/runtime/object.rs:15-60]()

Sources: [Libraries/LibJS/Rust/src/interpreter/vm.rs:22-57](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:33-60](), [Libraries/LibJS/Rust/src/runtime/object.rs:15-60]()

## 2. Bytecode Compilation and Interpretation (#6.1)

The bytecode layer represents executable code and its supporting metadata, including constants, exception handlers, source-map entries, feedback, and property lookup caches. The Flap DSL describes interpreter instruction semantics; generated assembly includes a dispatch table of handlers. [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S:9-25]()

For details on parsing, bytecode generation, executable layout, interpreter dispatch, slow paths, Flap, and debugger utilities, see [Bytecode Compilation and Interpretation](#6.1). [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4]()

Sources: [Libraries/LibJS/Rust/src/bytecode/executable.rs:17-26](), [Libraries/LibJS/Interpreter/interpreter.flap:1-4](), [Libraries/LibJS/Flap/tests/interpreter-assembly/x86_64.S:9-25]()

## 3. Runtime, Objects and Builtins (#6.2)

The Rust runtime defines the JavaScript object model and operations around `Object`, `Shape`, `Value`, functions, realms, and property keys. Property-access metadata distinguishes cacheable own-property, prototype-chain, and missing-property cases; executable structures hold lookup-cache entries used by runtime code. [Libraries/LibJS/Rust/src/runtime/object.rs:15-60](), [Libraries/LibJS/Rust/src/runtime/object.rs:80-123](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:70-84]()

`Vm` brings together execution state, runtime services, and host hooks. The repository also has a C++ `ExecutionContext` header; details of how that layer relates to the Rust runtime are covered in the child page. For details on objects, strings, realms, builtins, and the remaining C++ Runtime classes, see [Runtime, Objects and Builtins](#6.2). [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-57](), [Libraries/LibJS/Runtime/ExecutionContext.h:1-1]()

Sources: [Libraries/LibJS/Rust/src/runtime/object.rs:15-60](), [Libraries/LibJS/Rust/src/runtime/object.rs:80-123](), [Libraries/LibJS/Rust/src/bytecode/executable.rs:70-84](), [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-57](), [Libraries/LibJS/Runtime/ExecutionContext.h:1-1]()

## 4. JIT Compiler (#6.3)

LibJS has an interpreter tier and an optimizing JIT, with no baseline compiler tier. The interpreter gathers per-site caches and feedback; when an executable uses its tier-up budget, the runtime snapshots relevant state and compiles it on a compile thread while interpretation continues. Compiled code is installed when the job completes, subject to its dependencies remaining valid. [Libraries/LibJS/JIT/ARCHITECTURE.md:13-24](), [Libraries/LibJS/JIT/ARCHITECTURE.md:25-35]()

The JIT builds SSA IR, applies optimization passes, allocates registers, and generates machine code. Its runtime supports entry, exits, and translation back to interpreter state. For details on profiling, IR construction, optimization, code generation, and deoptimization, see [JIT Compiler](#6.3). [Libraries/LibJS/JIT/ARCHITECTURE.md:25-35](), [Libraries/LibJS/JIT/Rust/src/ir/mod.rs:7-16]()

Sources: [Libraries/LibJS/JIT/ARCHITECTURE.md:13-35](), [Libraries/LibJS/JIT/Rust/src/ir/mod.rs:7-16]()

## 5. Regular Expression Engine (LibRegex) (#6.4)

Regular-expression support is a separate child topic in this documentation hierarchy. The provided source excerpts do not show its implementation or its integration points, so this overview leaves those details to the child page. For details on LibRegex and its integration with LibJS, see [Regular Expression Engine (LibRegex)](#6.4).

Sources: [Libraries/LibJS/Rust/src/runtime/object.rs:15-60]()

## 6. LibWeb Integration and Runtime Layer

The Rust VM exposes an `Embedder` hook interface and host callbacks for behaviors such as `eval` code retrieval, promise-job scheduling, and private-element checks. These are the engine-side points where host behavior can be supplied. [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-34](), [Libraries/LibJS/Rust/src/interpreter/vm.rs:129-158]()

The supplied sources identify a C++ `ExecutionContext` header alongside the Rust runtime, but do not show the LibWeb embedding call sites or the C++ `Runtime` implementation in enough detail to describe their control flow here. For those details, see [Runtime, Objects and Builtins](#6.2). [Libraries/LibJS/Runtime/ExecutionContext.h:1-1]()

Sources: [Libraries/LibJS/Rust/src/interpreter/vm.rs:31-34](), [Libraries/LibJS/Rust/src/interpreter/vm.rs:129-158](), [Libraries/LibJS/Runtime/ExecutionContext.h:1-1]()

---

