<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 1 V8 Overview · fetched 2026-11-17 -->

# V8 Overview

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
- [src/DEPS](src/DEPS)
- [src/api/api.cc](src/api/api.cc)
- [src/base/platform/condition-variable.cc](src/base/platform/condition-variable.cc)
- [src/base/platform/condition-variable.h](src/base/platform/condition-variable.h)
- [src/base/platform/mutex.cc](src/base/platform/mutex.cc)
- [src/base/platform/mutex.h](src/base/platform/mutex.h)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/common/globals.h](src/common/globals.h)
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
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-allocation.cc](test/cctest/test-allocation.cc)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/mjsunit/es6/typedarray-proto.js](test/mjsunit/es6/typedarray-proto.js)
- [test/test262/local-tests/test/staging/features.txt](test/test262/local-tests/test/staging/features.txt)
- [test/test262/test262.status](test/test262/test262.status)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)

</details>



This page introduces the V8 JavaScript engine repository at a high level, covering its major subsystems, the relationships between key components, the supported CPU architectures, and how the repository is organized. Detailed treatment of individual subsystems is covered in their respective wiki pages: for the compilation pipeline see [JavaScript Compilation Pipeline](#3), for memory management see [Memory Management](#5), for WebAssembly see [WebAssembly Support](#6), for the public API see [Public API and Isolates](#2.1), and for the build system see [Build System and Dependencies](#1.1).

---

## What is V8?

V8 is an embeddable JavaScript and WebAssembly engine written in C++. It is used in Google Chrome, Node.js, Deno, and many other runtimes. It compiles JavaScript to native machine code using a multi-tier JIT pipeline, manages heap memory with a generational garbage collector, and supports the full WebAssembly specification. Embedders interact with it through the stable C++ API exposed in the `include/` directory.

The top-level namespace for internal engine code is `v8::internal` (abbreviated `i::` in public-facing code). The public API lives in the `v8::` namespace.

---

## Repository Layout

| Directory | Contents |
|---|---|
| `include/` | Public C++ API headers (`v8-isolate.h`, `v8-context.h`, etc.) |
| `src/` | Engine implementation (compiler, heap, runtime, builtins, etc.) |
| `src/api/` | Implementation of the public API (`api.cc`) |
| `src/compiler/` | Turbofan and Turboshaft optimizing compilers |
| `src/compiler/turboshaft/` | Turboshaft IR, pipelines, reducers |
| `src/maglev/` | Maglev mid-tier compiler |
| `src/interpreter/` | Ignition bytecode interpreter |
| `src/baseline/` | Sparkplug baseline compiler |
| `src/heap/` | Garbage collector, heap spaces, allocators |
| `src/init/` | `Isolate` initialization, `Bootstrapper` |
| `src/execution/` | `Isolate`, execution frames, `TieringManager` |
| `src/codegen/` | `MacroAssembler`, `CodeStubAssembler`, assembler base |
| `src/objects/` | Heap object definitions (Map, JSObject, String, etc.) |
| `src/builtins/` | Built-in function implementations |
| `src/runtime/` | Runtime functions called from generated code |
| `src/flags/` | Flag system (`flag-definitions.h`) |
| `src/sandbox/` | Pointer tables, sandbox infrastructure |
| `test/` | Test suites: `cctest/`, `mjsunit/`, `unittests/` |
| `tools/` | Developer tools, `d8` shell, profiling, Torque |
| `third_party/` | External dependencies (ICU, zlib, googletest, etc.) |
| `BUILD.gn` | Primary GN build file |
| `BUILD.bazel` | Bazel build file |
| `DEPS` | gclient dependency manifest |

Sources: [BUILD.gn:1-50](), [DEPS:1-10](), [src/execution/isolate.h:1-80]()

---

## Core Architecture

The engine is organized around three central concepts:

- **`v8::internal::Isolate`** — one independent engine instance, owning its heap, compiler state, and execution context. Defined in [src/execution/isolate.h:260-270]().
- **`v8::internal::Context`** — a JavaScript execution environment (global object, built-in prototypes) within an `Isolate`. Multiple contexts share one `Isolate`. Defined in [src/objects/contexts.h:1-50]().
- **`v8::internal::Heap`** — manages all JavaScript objects, with generational spaces and a garbage collector. Defined in [src/heap/heap.h:1-100]().

**V8 subsystem ownership diagram**

```mermaid
graph TD
  Embedder["Embedder (Chrome / Node.js)"]
  PublicAPI["v8:: Public API\n(include/)"]
  Isolate["internal::Isolate\n(src/execution/isolate.h)"]
  Heap["internal::Heap\n(src/heap/heap.h)"]
  Bootstrapper["internal::Bootstrapper\n(src/init/bootstrapper.h)"]
  Context["internal::Context\n(src/objects/contexts.h)"]
  CompilePipeline["Compilation Pipeline\n(Ignition / Sparkplug / Maglev / Turboshaft)"]
  WasmEngine["wasm::WasmEngine\n(src/wasm/wasm-engine.h)"]
  Runtime["Runtime functions\n(src/runtime/)"]
  Builtins["Builtins\n(src/builtins/)"]

  Embedder --> PublicAPI
  PublicAPI --> Isolate
  Isolate --> Heap
  Isolate --> Bootstrapper
  Isolate --> CompilePipeline
  Isolate --> WasmEngine
  Bootstrapper --> Context
  CompilePipeline --> Builtins
  CompilePipeline --> Runtime
  Heap --> Context
```

Sources: [src/execution/isolate.h:260-1500](), [src/api/api.cc:1-200](), [src/init/bootstrapper.h:1-50]()

---

## Compilation Pipeline

V8 uses a **tiered JIT** model. Functions are initially compiled to bytecode by **Ignition**, then progressively promoted to faster tiers based on call frequency and type feedback.

**Compilation tier diagram**

```mermaid
graph LR
  Source["JavaScript Source"]
  Parser["Parser\n(src/parsing/parser.h)"]
  AST["AST"]
  Ignition["Ignition Bytecode\n(src/interpreter/interpreter.h)"]
  Sparkplug["Sparkplug\n(src/baseline/)"]
  Maglev["Maglev\n(src/maglev/)"]
  Turboshaft["Turboshaft / Turbofan\n(src/compiler/)"]
  NativeCode["Native Machine Code"]

  Source --> Parser
  Parser --> AST
  AST --> Ignition
  Ignition --> Sparkplug
  Sparkplug --> Maglev
  Maglev --> Turboshaft
  Ignition --> Turboshaft
  Sparkplug --> Turboshaft
  Turboshaft --> NativeCode
```

| Tier | Component | Key File |
|---|---|---|
| Bytecode | Ignition | `src/interpreter/interpreter.h` |
| Baseline JIT | Sparkplug | `src/baseline/baseline-batch-compiler.h` |
| Mid-tier JIT | Maglev | `src/maglev/maglev-concurrent-dispatcher.h` |
| Optimizing JIT | Turboshaft / Turbofan | `src/compiler/turboshaft/pipelines.h`, `src/compiler/pipeline.cc` |

The `TieringManager` class in [src/execution/tiering-manager.h]() decides when to promote a function to the next tier. Tiering decisions are governed by invocation counts and type feedback stored in `FeedbackVector` objects.

**Feature flags** control which tiers are compiled in:
- `v8_enable_sparkplug` — enables Sparkplug [src/flags/flag-definitions.h:175-179]()
- `v8_enable_maglev` — enables Maglev (x64, ARM64, ARM, S390X, PPC64, RISC-V64, LoongArch64) [BUILD.gn:618-630]()
- `v8_enable_turbofan` — enables Turbofan (required for Maglev) [BUILD.bazel:229-231]()

Sources: [src/compiler/pipeline.cc:1-50](), [src/execution/isolate.cc:149-151](), [BUILD.gn:618-650](), [src/flags/flag-definitions.h:611-650]()

---

## Memory Management

The `Heap` class in `src/heap/heap.h` owns all JavaScript objects. It is divided into spaces:

| Space | Purpose |
|---|---|
| `NewSpace` | Young generation; objects recently allocated |
| `OldSpace` | Long-lived objects promoted from new space |
| `CodeSpace` / `CodeRange` | JIT-compiled code objects |
| `LargeObjectSpace` | Objects too large for regular pages |
| `ReadOnlySpace` | Immutable built-in objects (roots, maps) |

V8 uses two GC strategies:
- **Scavenger** (minor GC) — collects the young generation [src/heap/scavenger.cc:5-10]()
- **MarkCompactCollector** (major GC) — full heap collection with compaction [src/heap/mark-compact.cc:5-10]()

Pointer compression reduces heap pointer size to 32 bits within a 4 GB "cage", enabled by default on 64-bit platforms. The **sandbox** wraps the cage in additional isolation using external pointer tables and trusted pointer tables.

Memory allocation for zones (short-lived, arena-style) uses `Zone` and `AccountingAllocator` from `src/zone/`.

Sources: [src/execution/isolate.h:40-55](), [BUILD.gn:347-395](), [src/flags/flag-definitions.h:478-534](), [src/heap/heap.h:1-100]()

---

## WebAssembly

WebAssembly support is gated by `V8_ENABLE_WEBASSEMBLY` / `v8_enable_webassembly`. The key components are:

| Component | Role | Key File |
|---|---|---|
| `WasmEngine` | Main entry point for Wasm compilation and caching | `src/wasm/wasm-engine.h` |
| `WasmModuleObject` | JS-facing Wasm module representation | `src/wasm/wasm-objects.h` |
| `WasmTrustedInstanceData` | Internal per-instance data | `src/wasm/wasm-objects.h` |
| Liftoff | Baseline Wasm compiler | `src/wasm/baseline/liftoff-compiler.h` |
| Turboshaft Wasm | Optimizing Wasm compiler | `src/compiler/turboshaft/` |
| `WasmCodeManager` | Manages lifecycle of compiled Wasm code | `src/wasm/wasm-code-manager.h` |

Wasm modules follow the same tiering model as JavaScript: Liftoff produces initial code quickly; Turboshaft recompiles hot functions with optimization.

Sources: [src/execution/isolate.cc:153-167](), [src/api/api.cc:150-160]()

---

## Supported CPU Architectures

V8 supports the following target architectures. Each has a dedicated subdirectory under `src/codegen/` and `src/compiler/backend/`.

| Architecture | Build Variable | Maglev Support |
|---|---|---|
| x64 | `v8_current_cpu == "x64"` | Yes |
| ARM64 | `v8_current_cpu == "arm64"` | Yes |
| ARM (32-bit) | `v8_current_cpu == "arm"` | Yes |
| IA32 | `v8_current_cpu == "x86"` | No |
| RISC-V 64 | `v8_current_cpu == "riscv64"` | Yes |
| RISC-V 32 | `v8_current_cpu == "riscv32"` | No |
| PPC64 | `v8_current_cpu == "ppc64"` | Yes |
| S390X | `v8_current_cpu == "s390x"` | Yes |
| LoongArch64 | `v8_current_cpu == "loong64"` | Yes |
| MIPS64 | `v8_current_cpu == "mips64"` | No |

When the host architecture differs from the target, V8 uses a **software simulator** (`USE_SIMULATOR`) defined in [src/common/globals.h]().

Sources: [BUILD.gn:621-628](), [src/common/globals.h:46-71]()

---

## Flag System

V8's runtime behavior is controlled by **flags** defined in [src/flags/flag-definitions.h](). Flags are stored in the `FlagValues` struct (globally as `v8_flags`) and can be set via:
- `V8::SetFlagsFromString()` / `V8::SetFlagsFromCommandLine()` at the API level [src/api/api.cc:459-471]()
- Command-line arguments to `d8`
- Build-time `#define` constants that become `FLAG_READONLY` entries

The flag file uses a template-style include pattern; it is included multiple times with different `FLAG_MODE_*` macros defined to generate declarations, defaults, metadata tables, and implication handling. Key macro families:

| Macro | Effect |
|---|---|
| `DEFINE_BOOL(name, default, comment)` | Declares a boolean flag |
| `DEFINE_BOOL_READONLY(name, default, comment)` | Compile-time constant flag |
| `DEFINE_IMPLICATION(cond, thenflag)` | Sets `thenflag=true` when `cond` is true [src/flags/flag-definitions.h:15-16]() |
| `DEFINE_NEG_IMPLICATION(cond, thenflag)` | Sets `thenflag=false` when `cond` is true [src/flags/flag-definitions.h:26-27]() |

For more details, see [Flag System and Configuration](#1.2).

Sources: [src/flags/flag-definitions.h:15-115](), [src/api/api.cc:459-471]()

---

## Public API Entry Points

Embedders interact with V8 through the headers in `include/`. The primary objects are:

**Key public API types and their internal counterparts**

```mermaid
graph LR
  vIsolate["v8::Isolate\n(include/v8-isolate.h)"]
  iIsolate["internal::Isolate\n(src/execution/isolate.h)"]
  vContext["v8::Context\n(include/v8-context.h)"]
  iContext["internal::Context\n(src/objects/contexts.h)"]
  vValue["v8::Value\n(include/v8-value.h)"]
  iObject["internal::Object\n(src/objects/objects.h)"]
  vScript["v8::Script"]
  iScript["internal::Script\n(src/objects/script.h)"]

  vIsolate -- "reinterpret_cast" --> iIsolate
  vContext -- "Utils::OpenHandle" --> iContext
  vValue -- "Utils::OpenHandle" --> iObject
  vScript -- "Utils::OpenHandle" --> iScript
```

The conversion between public `v8::*` handles and internal `i::*` objects is done via the `Utils` helper class in `src/api/api.h`. The main implementation file is [src/api/api.cc]().

Sources: [src/api/api.cc:1-200](), [include/v8-isolate.h:1-100]()

---

## Build System

V8 supports two build systems:

- **GN** (primary): `BUILD.gn` at the repo root, with shared configuration in `gni/v8.gni`. Dependencies are fetched via `gclient` using the `DEPS` file.
- **Bazel** (secondary): `BUILD.bazel` at the repo root, using custom macros like `v8_library`, `v8_binary`, `v8_flag`.

Key build-time feature toggles (declared in `BUILD.gn`):

| GN Variable | Effect |
|---|---|
| `v8_enable_turbofan` | Compiles Turbofan optimizer |
| `v8_enable_maglev` | Compiles Maglev compiler |
| `v8_enable_webassembly` | Includes WebAssembly engine |
| `v8_enable_pointer_compression` | 32-bit pointers within 4 GB cage |
| `v8_enable_sandbox` | Enables V8 sandbox isolation |
| `v8_jitless` | Disables all JIT compilers |
| `v8_enable_sparkplug` | Compiles Sparkplug baseline JIT |

For more details on the build system, see [Build System and Dependencies](#1.1).

Sources: [BUILD.gn:35-508](), [DEPS:123-548](), [gni/v8.gni:1-100]()

---

## Key Component Relationships

**Code entity map: Isolate initialization and execution**

```mermaid
graph TD
  V8Init["v8::V8::Initialize()\n(src/init/v8.h)"]
  IsolateNew["v8::Isolate::New()\n(src/api/api.cc)"]
  IsolateInit["internal::Isolate::Init()\n(src/execution/isolate.cc)"]
  HeapSetup["Heap::SetUp()\n(src/heap/heap.cc)"]
  Bootstrap["Bootstrapper::CreateEnvironment()\n(src/init/bootstrapper.cc)"]
  ContextCreate["Context::New()\n(src/api/api.cc)"]
  ScriptCompile["Script::Compile()\n→ Compiler::GetSharedFunctionInfoForScript()"]
  ScriptRun["Script::Run()\n→ Execution::Call()"]
  Ignition2["Interpreter::Run()\nbytecode dispatch"]
  TieringMgr["TieringManager::OnInterruptBudgetExhausted()\n(src/execution/tiering-manager.cc)"]

  V8Init --> IsolateNew
  IsolateNew --> IsolateInit
  IsolateInit --> HeapSetup
  IsolateInit --> Bootstrap
  Bootstrap --> ContextCreate
  ContextCreate --> ScriptCompile
  ScriptCompile --> ScriptRun
  ScriptRun --> Ignition2
  Ignition2 --> TieringMgr
  TieringMgr --> ScriptCompile
```

Sources: [src/execution/isolate.cc:1-200](), [src/api/api.cc:378-450]()

---

## Sub-Topic Detail Pages

For more technical details on the following topics, please refer to their dedicated pages:

- [Build System and Dependencies](#1.1) — Detailed GN/Bazel configuration and `DEPS`.
- [Flag System and Configuration](#1.2) — Deep dive into `flag-definitions.h` and implications.
- [Testing Framework](#1.3) — Documentation for `mjsunit`, `cctest`, and test status files.
- [Threading and Synchronization](#1.4) — Base platform primitives and thread safety.
- [d8 Shell](#1.5) — The command-line JavaScript shell and worker support.

---

