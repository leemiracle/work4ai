# Page: V8 Overview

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

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [BUILD.gn](BUILD.gn)
- [DEPS](DEPS)
- [MODULE.bazel](MODULE.bazel)
- [bazel/defs.bzl](bazel/defs.bzl)
- [bazel/toolchain/BUILD.bazel](bazel/toolchain/BUILD.bazel)
- [bazel/toolchain/libcxx_repository.bzl](bazel/toolchain/libcxx_repository.bzl)
- [bazel/toolchain/llvm_repository.bzl](bazel/toolchain/llvm_repository.bzl)
- [gni/v8.gni](gni/v8.gni)
- [src/DEPS](src/DEPS)
- [src/base/platform/condition-variable.cc](src/base/platform/condition-variable.cc)
- [src/base/platform/condition-variable.h](src/base/platform/condition-variable.h)
- [src/base/platform/mutex.cc](src/base/platform/mutex.cc)
- [src/base/platform/mutex.h](src/base/platform/mutex.h)
- [src/common/globals.h](src/common/globals.h)
- [src/heap/evacuation-verifier.cc](src/heap/evacuation-verifier.cc)
- [test/cctest/test-allocation.cc](test/cctest/test-allocation.cc)
- [test/mjsunit/es6/typedarray-proto.js](test/mjsunit/es6/typedarray-proto.js)
- [test/test262/local-tests/test/staging/features.txt](test/test262/local-tests/test/staging/features.txt)
- [test/test262/test262.status](test/test262/test262.status)

</details>



This page covers how V8's source tree is checked out, the two supported build systems (GN and Bazel), how external libraries are managed, and the key build-time configuration variables that toggle features like Maglev, Turbofan, WebAssembly, pointer compression, and the sandbox.

For runtime flags passed at process startup (e.g., `--maglev`, `--no-turbofan`), see [Flag System and Configuration](#1.2). For the test infrastructure, see [Testing Framework](#1.3).

---

## Source Checkout and Dependency Management

V8 uses Google's `gclient` tool (part of `depot_tools`) to manage its source checkout. The central file governing the checkout is `DEPS`, located at the repository root.

### The DEPS File

[DEPS:1-134]() specifies four major sections:

| Section | Purpose |
|---|---|
| `vars` | Switches that control optional checkout content; overridable in `.gclient` |
| `deps` | External repositories and packages to check out, with optional conditions |
| `hooks` | Scripts run after `gclient sync` |
| `include_rules` | Allowlist of external headers V8 source files may include |

#### gclient_gn_args

[DEPS:7-10]() declares `gclient_gn_args_file` and `gclient_gn_args`. After sync, `gclient` writes the listed variable values into `build/config/gclient_args.gni`, making them available to GN:

```python
gclient_gn_args_file = 'build/config/gclient_args.gni'
gclient_gn_args = [
  'checkout_src_internal',
]
```

#### Key vars Entries

[DEPS:12-134]() defines the `vars` dictionary. Commonly overridden variables:

| Variable | Default | Purpose |
|---|---|---|
| `build_with_chromium` | `False` | Controls Chromium-specific dep overrides [DEPS:85]() |
| `checkout_fuchsia_boot_images` | `"terminal.x64"` | Which Fuchsia boot images to fetch [DEPS:28]() |
| `checkout_instrumented_libraries` | `False` | Fetch instrumented system libraries for sanitizers [DEPS:31]() |
| `checkout_clang_tidy` | `False` | Fetch `clang-tidy` into the Clang `bin/` directory [DEPS:45]() |
| `checkout_v8_builtins_pgo_profiles` | `False` | Fetch PGO profile data for builtins [DEPS:51]() |
| `download_gcmole` | `False` | Fetch the `gcmole` GC safety static analysis tool [DEPS:56]() |
| `download_prebuilt_bazel` | `False` | Fetch a prebuilt Bazel binary [DEPS:58]() |
| `gn_version` | git revision | Pinned GN binary CIPD version [DEPS:91]() |
| `ninja_version` | version string | Pinned Ninja binary CIPD version [DEPS:95]() |

Sources: [DEPS:7-134]()

---

### Third-Party Dependencies

[DEPS:136-183]() maps local paths to remote sources. V8 utilizes Git for source code, CIPD for binary tools (GN, Ninja, Clang), and GCS for large binary blobs.

**Dependency Hierarchy and Entity Mapping:**

This diagram bridges the high-level dependency categories to the specific code entities and paths defined in the build system.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BuildTooling["Build Infrastructure"]
        ThirdParty["Third Party Libraries"]
        TestSuites["External Test Data"]
    end

    subgraph "CodeEntitySpace"
        DEPS_build["'build' path [DEPS:137]"]
        DEPS_bt["'buildtools' path [DEPS:139]"]
        DEPS_bench["'test/benchmarks/data' [DEPS:182]"]
        
        GNI_v8["gni/v8.gni [gni/v8.gni:1]"]
        BUILD_root["BUILD.gn [BUILD.gn:1]"]
    end

    BuildTooling --- DEPS_build
    BuildTooling --- DEPS_bt
    ThirdParty --- DEPS_bench
    TestSuites --- DEPS_bench

    DEPS_build --- GNI_v8
    GNI_v8 --- BUILD_root
```

Sources: [DEPS:136-183](), [gni/v8.gni:1-20](), [BUILD.gn:1-30]()

---

## Build Systems

V8 supports two build systems: **GN** (primary) and **Bazel** (supported for specific workflows).

### GN Build System

GN is the standard meta-build system for V8. It processes `.gn` and `.gni` files to generate Ninja build files.

#### Configuration File Hierarchy

| File | Role |
|---|---|
| `gni/v8.gni` | Shared `declare_args()` for feature flags [gni/v8.gni:21]() |
| `gni/snapshot_toolchain.gni` | Toolchain for `mksnapshot` [BUILD.gn:18]() |
| `BUILD.gn` | Primary build targets and main `declare_args()` [BUILD.gn:36]() |

Sources: [BUILD.gn:1-36](), [gni/v8.gni:1-21]()

### Bazel Build System

[BUILD.bazel]() provides the Bazel build definition. It uses custom macros loaded from `@v8//:bazel/defs.bzl` [BUILD.bazel:11-22]().

| Macro | Purpose |
|---|---|
| `v8_flag` | Declares a boolean build flag [BUILD.bazel:16]() |
| `v8_int` | Declares an integer build flag [BUILD.bazel:17]() |
| `v8_config` | Generates a configuration target [BUILD.bazel:14]() |
| `v8_binary` | Declares a V8 binary target [BUILD.bazel:12]() |

Sources: [BUILD.bazel:1-22](), [bazel/defs.bzl:35-96]()

---

## Build Configuration Variables

GN `declare_args()` variables translate directly to C preprocessor `#define`s. These defines are consumed throughout the source tree, particularly in [src/common/globals.h]().

**Build Flag Data Flow:**

This diagram illustrates how a build-time configuration (GN Arg) flows into the C++ source code as a macro definition.

```mermaid
graph LR
    subgraph "GNBuildLogic"
        V8_PC["v8_enable_pointer_compression [src/common/globals.h:99]"]
        V8_SB["v8_enable_sandbox [BUILD.gn:159]"]
        V8_MG["v8_enable_maglev [gni/v8.gni:153]"]
    end

    subgraph "CppEntitySpace"
        Macro_PC["V8_COMPRESS_POINTERS [src/common/globals.h:99]"]
        Macro_SB["V8_ENABLE_SANDBOX [src/common/globals.h:159]"]
        Macro_DB["DEBUG_BOOL [src/common/globals.h:88]"]
    end

    V8_PC -- "Generates" --> Macro_PC
    V8_SB -- "Generates" --> Macro_SB
    "is_debug" -- "Generates" --> Macro_DB
```

Sources: [BUILD.gn:36-185](), [gni/v8.gni:21-165](), [src/common/globals.h:87-167]()

### Compiler Feature Flags

| GN Variable | Preprocessor Define | Notes |
|---|---|---|
| `v8_enable_turbofan` | `V8_ENABLE_TURBOFAN` | Turbofan optimizing compiler [gni/v8.gni:149]() |
| `v8_enable_maglev` | `V8_ENABLE_MAGLEV` | Mid-tier compiler [gni/v8.gni:153]() |
| `v8_enable_webassembly` | `V8_ENABLE_WEBASSEMBLY` | Enables Wasm support [gni/v8.gni:160]() |
| `v8_enable_drumbrake` | `V8_ENABLE_DRUMBRAKE` | Wasm interpreter [gni/v8.gni:107]() |

Sources: [gni/v8.gni:107-160]()

### Memory Model Flags

| GN Variable | Preprocessor Define | Purpose |
|---|---|---|
| `v8_enable_pointer_compression` | `V8_COMPRESS_POINTERS` | 32-bit heap pointers on 64-bit systems [src/common/globals.h:99]() |
| `v8_enable_sandbox` | `V8_ENABLE_SANDBOX` | Security sandbox for compressed pointers [src/common/globals.h:159]() |
| `v8_enable_static_roots` | `V8_STATIC_ROOTS` | Pre-computed static heap root values [BUILD.gn:160]() |

Sources: [src/common/globals.h:99-159](), [BUILD.gn:160]()

### Debug and Verification Flags

| GN Variable | Preprocessor Define | Purpose |
|---|---|---|
| `v8_enable_verify_heap` | `VERIFY_HEAP` | Enables heap consistency checks [BUILD.gn:53]() |
| `v8_enable_object_print` | `OBJECT_PRINT` | Enables `Print()` methods on objects [BUILD.gn:170]() |
| `v8_enable_verify_csa` | `ENABLE_VERIFY_CSA` | CSA type-checking at generation time [BUILD.gn:167]() |
| `v8_enable_slow_dchecks` | `ENABLE_SLOW_DCHECKS` | Enables expensive debug assertions [BUILD.gn:125]() |

Sources: [BUILD.gn:53-170]()

---

## Tooling and Simulation

V8 supports running code for non-native architectures via simulators. This is controlled by `USE_SIMULATOR`.

[src/common/globals.h:46-71]() defines `USE_SIMULATOR` if the target architecture does not match the host architecture (e.g., building ARM64 on x64).

```cpp
#if (V8_TARGET_ARCH_ARM64 && !V8_HOST_ARCH_ARM64)
#define USE_SIMULATOR 1
#endif
```

This configuration influences the `V8_DEFAULT_STACK_SIZE_KB` and the use of generic C calls in the simulator [src/common/globals.h:174-204]().

Sources: [src/common/globals.h:46-204]()

---

# Page: Flag System and Configuration

# Flag System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [BUILD.gn](BUILD.gn)
- [DEPS](DEPS)
- [gni/v8.gni](gni/v8.gni)
- [include/v8-metrics.h](include/v8-metrics.h)
- [src/DEPS](src/DEPS)
- [src/base/platform/condition-variable.cc](src/base/platform/condition-variable.cc)
- [src/base/platform/condition-variable.h](src/base/platform/condition-variable.h)
- [src/base/platform/mutex.cc](src/base/platform/mutex.cc)
- [src/base/platform/mutex.h](src/base/platform/mutex.h)
- [src/base/utils/random-number-generator.cc](src/base/utils/random-number-generator.cc)
- [src/base/utils/random-number-generator.h](src/base/utils/random-number-generator.h)
- [src/common/globals.h](src/common/globals.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
- [src/flags/flags.cc](src/flags/flags.cc)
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
- [src/numbers/math-random.cc](src/numbers/math-random.cc)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-allocation.cc](test/cctest/test-allocation.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/mjsunit/ensure-growing-store-learns.js](test/mjsunit/ensure-growing-store-learns.js)
- [test/mjsunit/es6/big-weakmap.js](test/mjsunit/es6/big-weakmap.js)
- [test/mjsunit/es6/typedarray-proto.js](test/mjsunit/es6/typedarray-proto.js)
- [test/mjsunit/random-bit-correlations.js](test/mjsunit/random-bit-correlations.js)
- [test/test262/local-tests/test/staging/features.txt](test/test262/local-tests/test/staging/features.txt)
- [test/test262/test262.status](test/test262/test262.status)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [tools/testrunner/local/command.py](tools/testrunner/local/command.py)
- [tools/testrunner/local/context.py](tools/testrunner/local/context.py)
- [tools/testrunner/objects/testcase.py](tools/testrunner/objects/testcase.py)
- [tools/testrunner/testproc/indicators.py](tools/testrunner/testproc/indicators.py)
- [tools/testrunner/testproc/indicators_test.py](tools/testrunner/testproc/indicators_test.py)
- [tools/testrunner/testproc/resultdb.py](tools/testrunner/testproc/resultdb.py)

</details>



This page covers V8's two-layer flag system:

1.  **Runtime flags** — defined in `src/flags/flag-definitions.h`, parsed from command-line arguments at startup, and stored in the global `v8_flags` instance.
2.  **Build-time flags** — GN variables in `BUILD.gn` / `gni/v8.gni` and Bazel flags in `BUILD.bazel` that are translated to C preprocessor `#define`s, permanently enabling or disabling features at compile time.

For information about how the testing infrastructure uses these flags to configure test variants, see [1.3](). For the build system that processes `BUILD.gn` and `gni/v8.gni`, see [1.1]().

---

## Runtime Flag Infrastructure

### FlagValues and v8_flags

All runtime flag values live in the `FlagValues` struct, declared in `src/flags/flags-impl.h`. A single global instance `v8_flags` is defined in `src/flags/flags.cc`:

```cpp
// src/flags/flags.cc:41
FlagValues v8_flags PERMISSION_MUTABLE_SECTION;
```

The struct is aligned to `kMinimumOSPageSize` so the memory holding it can be write-protected after initialization via `FlagList::FreezeFlags()`. Flag values are accessed throughout the engine as `v8_flags.<flag_name>`, for example `v8_flags.maglev`, `v8_flags.turbofan`, `v8_flags.turbo_stats`.

Sources: [src/flags/flags.cc:40-50](), [src/flags/flags.h:1-20](), [src/common/globals.h:174-198]()

### flag-definitions.h: The Template Include

`src/flags/flag-definitions.h` is intentionally included multiple times with different preprocessor modes. It has no include guard (`PRESUBMIT_INTENTIONALLY_MISSING_INCLUDE_GUARD`). Each inclusion generates different C++ from the same flag declarations.

**Flag Definition Modes**

| Mode Macro | Purpose | What it Generates |
| :--- | :--- | :--- |
| `FLAG_MODE_DECLARE` | Fields in `FlagValues` | `FlagValue<ctype> nam{def};` [src/flags/flag-definitions.h:35-37]() |
| `FLAG_MODE_DEFINE_DEFAULTS` | Default value constants | `static constexpr ctype FLAGDEFAULT_##nam{def};` [src/flags/flag-definitions.h:43-46]() |
| `FLAG_MODE_META` | Metadata table entries | `{Flag::TYPE_##ftype, #nam, &v8_flags.nam, ...}` [src/flags/flag-definitions.h:51-56]() |
| `FLAG_MODE_DEFINE_IMPLICATIONS` | Implication enforcement | Calls to `TriggerImplication(...)` [src/flags/flag-definitions.h:63-65]() |
| `FLAG_MODE_APPLY` | Generic per-flag macro application | User-defined [src/flags/flag-definitions.h:112-114]() |
| `FLAG_MODE_APPLY_NAME` | Generic per-name macro application | User-defined [src/flags/flag-definitions.h:117-120]() |

**Multi-Mode Include Pattern**

Title: Multi-Mode Flag Definition Flow
```mermaid
flowchart TD
    FD["\"src/flags/flag-definitions.h\"\n(no include guard)"]
    FI["\"src/flags/flags-impl.h\""]
    FC["\"src/flags/flags.cc\""]

    FI -- "FLAG_MODE_DECLARE\n→ FlagValues struct fields" --> FD
    FC -- "FLAG_MODE_DEFINE_DEFAULTS\n→ FLAGDEFAULT_* constants" --> FD
    FC -- "FLAG_MODE_META\n→ Flag flags[] entries" --> FD
    FC -- "FLAG_MODE_DEFINE_IMPLICATIONS\n→ TriggerImplication calls" --> FD
```

Sources: [src/flags/flag-definitions.h:32-124](), [src/flags/flags.cc:51-54]()

### Flag Definition Macros

Each flag is declared using one of these convenience macros, which ultimately expand to `FLAG_FULL` or `FLAG_READONLY`:

| Macro | C++ Type | Notes |
| :--- | :--- | :--- |
| `DEFINE_BOOL(nam, def, cmt)` | `bool` | Mutable |
| `DEFINE_BOOL_READONLY(nam, def, cmt)` | `bool` | Compile-time constant; ignored at runtime |
| `DEFINE_MAYBE_BOOL(nam, cmt)` | `std::optional<bool>` | Tri-state |
| `DEFINE_INT`, `DEFINE_UINT`, `DEFINE_UINT64` | integer types | |
| `DEFINE_FLOAT(nam, def, cmt)` | `double` | |
| `DEFINE_SIZE_T(nam, def, cmt)` | `size_t` | |
| `DEFINE_STRING(nam, def, cmt)` | `const char*` | |
| `DEFINE_DEBUG_BOOL(nam, def, cmt)` | `bool` | Mutable in `DEBUG` builds; readonly otherwise |

Sources: [src/flags/flag-definitions.h:171-180](), [src/flags/flag-definitions.h:202-258]()

---

## Flag Implication System

Implications are conditional rules that automatically set one flag when another is set. They are the primary mechanism for enforcing valid flag combinations.

### Implication Macro Reference

| Macro | Semantics |
| :--- | :--- |
| `DEFINE_IMPLICATION(cond, thenflag)` | `cond → thenflag = true` (strong) [src/flags/flag-definitions.h:15-16]() |
| `DEFINE_NEG_IMPLICATION(cond, thenflag)` | `cond → thenflag = false` (strong) [src/flags/flag-definitions.h:26-27]() |
| `DEFINE_VALUE_IMPLICATION(cond, thenflag, val)` | `cond → thenflag = val` (strong) [src/flags/flag-definitions.h:63-65]() |
| `DEFINE_WEAK_IMPLICATION(cond, thenflag)` | Weak version — overridable by strong implications [src/flags/flag-definitions.h:20-21]() |
| `DEFINE_MIN_VALUE_IMPLICATION(flag, min)` | Raise `flag` to at least `min` if below [src/flags/flag-definitions.h:99-102]() |
| `DEFINE_DISABLE_FLAG_IMPLICATION(when, then)` | Set `then = false` with a warning [src/flags/flag-definitions.h:104-109]() |
| `DEFINE_REQUIREMENT(statement)` | Unconditional check; aborts if false [src/flags/flag-definitions.h:76-82]() |

Sources: [src/flags/flag-definitions.h:15-109]()

### SetBy Priority

Each `Flag` tracks how it was most recently set via `Flag::SetBy` enumeration:
`kDefault < kWeakImplication < kImplication < kCommandLine`

**Implication Priority and Contradiction Detection**

Title: SetBy Priority and Contradiction Handling
```mermaid
flowchart LR
    A["\"SetBy::kDefault\""] --> B["\"SetBy::kWeakImplication\""]
    B --> C["\"SetBy::kImplication\""]
    C --> D["\"SetBy::kCommandLine\""]

    subgraph enforcement["\"Flag::CheckFlagChange()\""]
        E["\"compare new SetBy vs existing SetBy\""]
        F["\"contradiction?\n→ FlagError → Abort()\nor ExitProcess()\""]
        G["\"overridable?\n→ update value\""]
        E --> F
        E --> G
    end

    D -. "cannot be overridden" .-> enforcement
    C -. "cannot be overridden by weak" .-> enforcement
```

Sources: [src/flags/flags.cc:166-191](), [src/flags/flags.cc:130-155]()

---

## Build-Time Configuration

### GN and Bazel Build Variables

Build variables are declared with `declare_args()` in `BUILD.gn` and translated to compiler `-D` defines. Bazel uses `v8_flag` targets in `BUILD.bazel`.

**GN Flag to Preprocessor Define Flow**

Title: Build-Time Configuration Data Flow
```mermaid
flowchart TD
    BGN["\"BUILD.gn\"\ndeclare_args():\nv8_enable_maglev\nv8_enable_turbofan\nv8_enable_webassembly\nv8_enable_sandbox\n..."]
    DERIVED["\"BUILD.gn derived defaults\"\ne.g. v8_enable_maglev = v8_enable_turbofan && arch_match"]
    ASSERTS["\"BUILD.gn assert() constraints\""]
    CONFIG["\"v8_config() target\"\ndefines = [ -DV8_ENABLE_MAGLEV,\n-DV8_ENABLE_TURBOFAN, ... ]"]
    GLOBALS["\"src/common/globals.h\"\nCOMPRESS_POINTERS_BOOL\nV8_ENABLE_SANDBOX_BOOL\n..."]
    FLAGDEF["\"src/flags/flag-definitions.h\"\n#if V8_ENABLE_SPARKPLUG\n#define ENABLE_SPARKPLUG_BY_DEFAULT true"]

    BGN --> DERIVED
    DERIVED --> ASSERTS
    DERIVED --> CONFIG
    CONFIG --> GLOBALS
    CONFIG --> FLAGDEF
```

Sources: [BUILD.gn:36-212](), [BUILD.bazel:25-160](), [src/common/globals.h:93-170](), [src/flags/flag-definitions.h:175-179]()

### Key Build Variables

| GN/Bazel Variable | Preprocessor Define | Effect |
| :--- | :--- | :--- |
| `v8_enable_turbofan` | `V8_ENABLE_TURBOFAN` | Enables Turboshaft/Turbofan pipeline [BUILD.bazel:229]() |
| `v8_enable_maglev` | `V8_ENABLE_MAGLEV` | Enables Maglev mid-tier compiler [BUILD.bazel:162]() |
| `v8_enable_webassembly` | `V8_ENABLE_WEBASSEMBLY` | Enables WebAssembly engine [BUILD.bazel:234]() |
| `v8_enable_sandbox` | `V8_ENABLE_SANDBOX` | Sandbox security model [src/common/globals.h:159]() |
| `v8_enable_static_roots` | `V8_STATIC_ROOTS` | Pre-generated static root pointers [BUILD.gn:159]() |

Sources: [BUILD.gn:36-212](), [BUILD.bazel:162-236](), [src/common/globals.h:159-167]()

### Build-Time Feature Dependencies

Key logic in `BUILD.bazel` and `BUILD.gn` enforce constraints. For example, Maglev is only enabled by default on supported architectures like `x64` and `arm64`.

Title: Feature Dependency Constraints
```mermaid
flowchart TD
    TF["\"V8_ENABLE_TURBOFAN\""]
    MG["\"V8_ENABLE_MAGLEV\"\n(requires Turbofan)"]
    PC["\"V8_COMPRESS_POINTERS\""]
    SHC["\"V8_COMPRESS_POINTERS_IN_SHARED_CAGE\"\n(requires PC)"]
    SB["\"V8_ENABLE_SANDBOX\"\n(requires PC + SHC)"]

    TF -- "required by" --> MG
    PC -- "required by" --> SHC
    SHC -- "required by" --> SB
```

Sources: [BUILD.bazel:178-218](), [src/common/globals.h:99-167]()

---

## Flag Lifecycle: From Command Line to Enforcement

Title: Flag Initialization Lifecycle
```mermaid
sequenceDiagram
    participant CLI as "argv / V8::SetFlagsFromString"
    participant FL as "FlagList"
    participant FV as "v8_flags (FlagValues)"
    participant IMPL as "FLAG_MODE_DEFINE_IMPLICATIONS\n(flag-definitions.h)"
    participant OS as "OS page protection"

    CLI ->> FL: "SetFlagsFromCommandLine(argc, argv)"
    FL ->> FV: "Flag::CheckFlagChange(SetBy::kCommandLine)"
    FL ->> FL: "EnforceFlagImplications()"
    loop "until changed == false"
        FL ->> IMPL: "include flag-definitions.h in implications mode"
        IMPL ->> FV: "TriggerImplication() → kImplication"
    end
    FL ->> OS: "FreezeFlags() → mprotect PROT_READ"
```

Sources: [src/flags/flags.cc:41-128](), [src/flags/flag-definitions.h:62-65]()

After `FreezeFlags()`, the page holding `v8_flags` is write-protected. Contradiction handling is governed by `FlagProcessingMode` (e.g., `kExitOnError`, `kAbortOnError`) [src/flags/flags.cc:100-128]().

---

## Accessing Flags in C++ Code

Runtime flags are read via the global `v8_flags` object. For example, the Heap uses flags to decide if predictable verification is needed:

```cpp
// src/heap/heap.cc:152
if (v8_flags.verify_predictable || v8_flags.fuzzer_gc_analysis) { ... }
```

Build-time features use preprocessor guards or `constexpr` bools from `globals.h`:

```cpp
// src/common/globals.h:159
#ifdef V8_ENABLE_SANDBOX
#define V8_ENABLE_SANDBOX_BOOL true
#else
#define V8_ENABLE_SANDBOX_BOOL false
#endif
```

Sources: [src/heap/heap.cc:151-154](), [src/common/globals.h:159-167]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infra/mb/mb_config.pyl](infra/mb/mb_config.pyl)
- [infra/testing/builders.pyl](infra/testing/builders.pyl)
- [src/common/ptr-compr-inl.h](src/common/ptr-compr-inl.h)
- [src/common/ptr-compr.cc](src/common/ptr-compr.cc)
- [src/common/ptr-compr.h](src/common/ptr-compr.h)
- [src/debug/interface-types.h](src/debug/interface-types.h)
- [src/execution/vm-state.h](src/execution/vm-state.h)
- [src/flags/flags.h](src/flags/flags.h)
- [src/heap/code-range.cc](src/heap/code-range.cc)
- [src/heap/code-range.h](src/heap/code-range.h)
- [src/heap/cppgc-js/unified-heap-marking-verifier.h](src/heap/cppgc-js/unified-heap-marking-verifier.h)
- [src/heap/factory-base-inl.h](src/heap/factory-base-inl.h)
- [src/heap/trusted-range.cc](src/heap/trusted-range.cc)
- [src/heap/trusted-range.h](src/heap/trusted-range.h)
- [src/objects/tagged-field-inl.h](src/objects/tagged-field-inl.h)
- [src/sandbox/indirect-pointer.h](src/sandbox/indirect-pointer.h)
- [test/benchmarks/benchmarks.status](test/benchmarks/benchmarks.status)
- [test/cctest/BUILD.gn](test/cctest/BUILD.gn)
- [test/cctest/cctest.status](test/cctest/cctest.status)
- [test/debugger/debugger.status](test/debugger/debugger.status)
- [test/debugger/regress/regress-483851884.js](test/debugger/regress/regress-483851884.js)
- [test/debugger/regress/regress-488130830.js](test/debugger/regress/regress-488130830.js)
- [test/inspector/inspector-test.cc](test/inspector/inspector-test.cc)
- [test/inspector/runtime/internal-properties-prototype-chain-expected.txt](test/inspector/runtime/internal-properties-prototype-chain-expected.txt)
- [test/inspector/runtime/internal-properties-prototype-chain.js](test/inspector/runtime/internal-properties-prototype-chain.js)
- [test/mjsunit/mjsunit.status](test/mjsunit/mjsunit.status)
- [test/unittests/BUILD.gn](test/unittests/BUILD.gn)
- [test/unittests/base/asan-unittest.cc](test/unittests/base/asan-unittest.cc)
- [test/unittests/heap/code-range-unittest.cc](test/unittests/heap/code-range-unittest.cc)
- [test/unittests/testcfg.py](test/unittests/testcfg.py)
- [test/unittests/unittests.status](test/unittests/unittests.status)
- [tools/clusterfuzz/foozzie/v8_fuzz_flags.json](tools/clusterfuzz/foozzie/v8_fuzz_flags.json)
- [tools/clusterfuzz/trials/clusterfuzz_trials_config.json](tools/clusterfuzz/trials/clusterfuzz_trials_config.json)
- [tools/predictable_wrapper.py](tools/predictable_wrapper.py)
- [tools/testrunner/base_runner.py](tools/testrunner/base_runner.py)
- [tools/testrunner/build_config.py](tools/testrunner/build_config.py)
- [tools/testrunner/local/variants.py](tools/testrunner/local/variants.py)
- [tools/testrunner/num_fuzzer.py](tools/testrunner/num_fuzzer.py)
- [tools/testrunner/standard_runner.py](tools/testrunner/standard_runner.py)
- [tools/testrunner/standard_runner_test.py](tools/testrunner/standard_runner_test.py)
- [tools/testrunner/testdata/testroot7/out/build/d8_mocked.py](tools/testrunner/testdata/testroot7/out/build/d8_mocked.py)
- [tools/testrunner/testdata/testroot7/test/sweet/sweet.status](tools/testrunner/testdata/testroot7/test/sweet/sweet.status)
- [tools/testrunner/testdata/testroot7/test/sweet/testcfg.py](tools/testrunner/testdata/testroot7/test/sweet/testcfg.py)
- [tools/testrunner/testdata/testroot8/out/build/d8_mocked.py](tools/testrunner/testdata/testroot8/out/build/d8_mocked.py)
- [tools/testrunner/testdata/testroot8/test/sweet/sweet.status](tools/testrunner/testdata/testroot8/test/sweet/sweet.status)
- [tools/testrunner/testdata/testroot8/test/sweet/testcfg.py](tools/testrunner/testdata/testroot8/test/sweet/testcfg.py)
- [tools/testrunner/testdata/v8_build_config.json](tools/testrunner/testdata/v8_build_config.json)
- [tools/testrunner/testproc/filter.py](tools/testrunner/testproc/filter.py)
- [tools/testrunner/testproc/fuzzer.py](tools/testrunner/testproc/fuzzer.py)
- [tools/testrunner/utils/augmented_options.py](tools/testrunner/utils/augmented_options.py)

</details>



## Purpose and Scope

This document describes V8's comprehensive testing infrastructure, which validates correctness, performance, and stability across multiple platforms, build configurations, and optimization levels. The testing framework encompasses test execution, result tracking, fuzzing, and continuous integration wiring.

V8's test runner is a multi-process system designed to handle tens of thousands of test cases across various "variants" (flag configurations) while managing expected failures and flaky tests via status files.

---

## Test Suite Organization

V8's testing framework organizes tests into multiple suites, each targeting different aspects of the engine. Test suites are defined through configuration files that specify how tests are discovered, executed, and validated.

### Test Suite Architecture

The following diagram shows how suite definitions in the codebase map to the execution logic in the test runner.

```mermaid
graph TB
    subgraph "Test_Suites_Definitions"
        MJSUNIT["mjsunit (JS Tests)"]
        CCTEST["cctest (C++ Internal)"]
        UNITTESTS["unittests (gtest)"]
        INSPECTOR["inspector (DevTools)"]
    end
    
    subgraph "Configuration_Files"
        TESTCFG["testcfg.py<br/>(Suite Logic)"]
        STATUS_FILES["*.status<br/>(Expected Outcomes)"]
        VAR_DEFS["variants.py<br/>(ALL_VARIANT_FLAGS)"]
    end
    
    subgraph "Runner_Core_Entities"
        BTR["BaseTestRunner<br/>(base_runner.py)"]
        PROC_GEN["TestProcProducer<br/>(base.py)"]
        TEST_CASE["TestCase Objects"]
    end
    
    MJSUNIT --> TESTCFG
    CCTEST --> TESTCFG
    UNITTESTS --> TESTCFG
    
    TESTCFG --> BTR
    STATUS_FILES --> BTR
    VAR_DEFS --> BTR
    
    BTR --> PROC_GEN
    PROC_GEN --> TEST_CASE
```
**Sources:** [tools/testrunner/base_runner.py:38-92](), [tools/testrunner/local/variants.py:6-165](), [test/mjsunit/mjsunit.status:28-45](), [test/unittests/BUILD.gn:231-250]()

### Key Test Suites

| Suite | Implementation | Purpose |
|-------|----------------|---------|
| `mjsunit` | JavaScript files in `test/mjsunit/` | Tests core language features and regressions using the `d8` shell. [test/mjsunit/mjsunit.status:28-45]() |
| `cctest` | C++ files in `test/cctest/` | Lower-level tests of internal C++ components and APIs. [test/cctest/cctest.status:28-60]() |
| `unittests` | gtest files in `test/unittests/` | Standard C++ unit tests, often for standalone components like `cppgc`. [test/unittests/BUILD.gn:88-115]() |
| `inspector` | `test/inspector/` | Validates the Chrome DevTools Protocol (CDP) implementation. [tools/testrunner/base_runner.py:45]() |

---

## Test Execution and Variants

V8 uses "variants" to run the same test code under different engine configurations (e.g., different optimization tiers or experimental features).

### Variant Definitions
Variants are defined in `tools/testrunner/local/variants.py` within the `ALL_VARIANT_FLAGS` dictionary. This maps a variant name to a list of command-line flags passed to the test executable.

| Variant | Flags | Description |
|---------|-------|-------------|
| `default` | `[]` | Standard execution. [tools/testrunner/local/variants.py:11]() |
| `jitless` | `["--jitless", ...]` | Disables all runtime allocation of executable memory. [tools/testrunner/local/variants.py:36]() |
| `maglev` | `["--maglev"]` | Enables the mid-tier Maglev compiler. [tools/testrunner/local/variants.py:48]() |
| `turbolev` | `["--turbolev"]` | Uses Maglev as a frontend for the Turboshaft compiler. [tools/testrunner/local/variants.py:103]() |
| `stress` | `["--no-liftoff", ...]` | Forces aggressive optimization and tier-up. [tools/testrunner/local/variants.py:135]() |
| `slow_path` | `["--force-slow-path"]` | Forces execution through C++ runtime slow paths. [tools/testrunner/local/variants.py:134]() |

**Sources:** [tools/testrunner/local/variants.py:6-165]()

---

## The .status File Format

Status files define the "expected" behavior of tests under specific conditions. This allows the CI to distinguish between a "known failure" and a "new regression."

### Syntax and Outcomes
Status files use a Python-like list format where each entry is a list containing a test name pattern and a list of expected outcomes.

```python
[
[ALWAYS, {
  'test-name-pattern': [PASS, FAIL, SLOW],
  'regress/regress-123': [SKIP],
}],
['mode == debug', {
  'large-test': [SLOW, HEAVY],
}],
['arch == arm64', {
  'wasm/*': [SKIP],
}]
]
```
**Sources:** [test/mjsunit/mjsunit.status:28-84](), [test/cctest/cctest.status:28-112]()

### Common Outcome Tokens
*   `PASS`: The test is expected to succeed.
*   `FAIL`: The test is known to fail (e.g., a bug not yet fixed). [test/mjsunit/mjsunit.status:47]()
*   `SKIP`: The test should not be executed at all. [test/mjsunit/mjsunit.status:32]()
*   `SLOW`: Increases the timeout for this specific test. [test/mjsunit/mjsunit.status:69]()
*   `HEAVY`: Indicates high memory usage; the runner may avoid running these in parallel. [test/cctest/cctest.status:114-120]()
*   `NO_VARIANTS`: The test should only run in the `default` configuration. [test/mjsunit/mjsunit.status:87-95]()

---

## Fuzzing Infrastructure

V8 utilizes randomized flag fuzzing to discover edge cases in compiler and runtime interactions. This logic is encapsulated in `FuzzerProc`.

### Fuzzer Pipeline and Flag Selection

The `FuzzerProc` generates multiple sub-tests from a single base test by appending randomized flags from a probability-weighted list.

```mermaid
graph LR
    subgraph "Fuzzing_Logic_Space"
        EF["EXTRA_FLAGS<br/>(Probability, Flag)"]
        GEN["random_extra_flags()"]
        DROP["_drop_contradictory_flags()"]
    end
    
    subgraph "Code_Entities"
        FP["FuzzerProc Class<br/>(fuzzer.py)"]
        RNG["Python RNG"]
        D8["d8 process"]
    end
    
    EF --> GEN
    GEN --> DROP
    DROP --> FP
    RNG --> FP
    FP --> D8
```
**Sources:** [tools/testrunner/testproc/fuzzer.py:13-90](), [tools/testrunner/testproc/fuzzer.py:97-103](), [tools/testrunner/testproc/fuzzer.py:123-148](), [tools/testrunner/testproc/fuzzer.py:187-212]()

### Flag Contradiction Handling
The `_drop_contradictory_flags` function prevents the generation of invalid command lines, such as passing both `--flag` and `--no-flag` simultaneously. It uses `_invert_flag` to identify the negated counterparts of V8 flags.
**Sources:** [tools/testrunner/testproc/fuzzer.py:114-121](), [tools/testrunner/testproc/fuzzer.py:123-148]()

---

## Continuous Integration Wiring

The CI infrastructure (LUCI) uses configuration files to determine which builds to perform and which tests to run on those builds.

### Infrastructure Mapping

1.  **`infra/mb/mb_config.pyl`**: Maps builder names (e.g., `V8 Linux64 - builder`) to specific GN build configurations (e.g., `release_x64_gcmole`). [infra/mb/mb_config.pyl:10-70]()
2.  **`infra/testing/builders.pyl`**: Defines the test suites and variants executed by each builder. It also specifies **sharding**, which splits large suites (like `test262`) across multiple machines to reduce total latency. [infra/testing/builders.pyl:35-62]()

### Sharding and Dimensions
Builders define `swarming_dimensions` (e.g., `os`, `cpu`, `device_type`) to ensure tests run on the correct hardware. Shards are specified per test entry:
```python
{'name': 'test262', 'variant': 'default', 'shards': 12}
```
**Sources:** [infra/testing/builders.pyl:35-46](), [infra/testing/builders.pyl:49-62]()

### Standard Runner
The `BaseTestRunner` in `tools/testrunner/base_runner.py` is the main entry point for CI execution. It handles build configuration loading via `BuildConfig` and test suite discovery.
**Sources:** [tools/testrunner/base_runner.py:136-160](), [tools/testrunner/base_runner.py:183-199]()

---

# Page: Threading and Synchronization

# Threading and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [BUILD.gn](BUILD.gn)
- [DEPS](DEPS)
- [gni/v8.gni](gni/v8.gni)
- [include/v8-platform.h](include/v8-platform.h)
- [src/DEPS](src/DEPS)
- [src/base/emulated-virtual-address-subspace.cc](src/base/emulated-virtual-address-subspace.cc)
- [src/base/emulated-virtual-address-subspace.h](src/base/emulated-virtual-address-subspace.h)
- [src/base/platform/condition-variable.cc](src/base/platform/condition-variable.cc)
- [src/base/platform/condition-variable.h](src/base/platform/condition-variable.h)
- [src/base/platform/mutex.cc](src/base/platform/mutex.cc)
- [src/base/platform/mutex.h](src/base/platform/mutex.h)
- [src/base/platform/platform-fuchsia.cc](src/base/platform/platform-fuchsia.cc)
- [src/base/platform/platform-posix.cc](src/base/platform/platform-posix.cc)
- [src/base/platform/platform-win32.cc](src/base/platform/platform-win32.cc)
- [src/base/platform/platform.h](src/base/platform/platform.h)
- [src/base/sanitizer/lsan-virtual-address-space.cc](src/base/sanitizer/lsan-virtual-address-space.cc)
- [src/base/sanitizer/lsan-virtual-address-space.h](src/base/sanitizer/lsan-virtual-address-space.h)
- [src/base/virtual-address-space.cc](src/base/virtual-address-space.cc)
- [src/base/virtual-address-space.h](src/base/virtual-address-space.h)
- [src/common/globals.h](src/common/globals.h)
- [src/heap/evacuation-verifier.cc](src/heap/evacuation-verifier.cc)
- [test/cctest/test-allocation.cc](test/cctest/test-allocation.cc)
- [test/mjsunit/es6/typedarray-proto.js](test/mjsunit/es6/typedarray-proto.js)
- [test/test262/local-tests/test/staging/features.txt](test/test262/local-tests/test/staging/features.txt)
- [test/test262/test262.status](test/test262/test262.status)
- [test/unittests/base/virtual-address-space-unittest.cc](test/unittests/base/virtual-address-space-unittest.cc)

</details>



This page documents V8's base-level synchronization primitives: `Mutex`, `RecursiveMutex`, and `ConditionVariable`, their platform-specific implementations, and their role in thread-safe access to shared V8 data structures. These primitives provide the foundational safety required for multi-threaded JavaScript execution, background compilation, and concurrent garbage collection.

---

## Synchronization Primitive Hierarchy

V8 abstracts platform-specific synchronization using a hierarchy that wraps native OS primitives. On POSIX systems, this typically maps to `pthread` types ([src/base/platform/platform-posix.cc:11-12]()), while on Windows it uses `SRWLOCK` and `CONDITION_VARIABLE` ([src/base/platform/platform-win32.cc:48-53]()).

**Diagram: Synchronization Class Relationships**

```mermaid
classDiagram
    class "NativeMutex" {
        <<platform-specific>>
        +lock()
        +unlock()
        +try_lock()
    }
    class "NativeCondVar" {
        <<platform-specific>>
        +Wait()
        +Signal()
    }
    class "v8::base::Mutex" {
        -native_handle_ : NativeMutex
        -level_ : int
        +Lock()
        +Unlock()
        +TryLock() bool
        +AssertHeld()
    }
    class "v8::base::RecursiveMutex" {
        -mutex_ : Mutex
        -thread_id_ : int
        -level_ : int
        +Lock()
        +Unlock()
        +TryLock() bool
    }
    class "v8::base::ConditionVariable" {
        -native_handle_ : NativeCondVar
        +Wait(Mutex*)
        +WaitFor(Mutex*, TimeDelta) bool
        +NotifyOne()
        +NotifyAll()
    }
    class "v8::base::LazyMutex" {
        +Pointer() Mutex*
    }
    "v8::base::Mutex" --> "NativeMutex" : wraps
    "v8::base::ConditionVariable" --> "NativeCondVar" : wraps
    "v8::base::RecursiveMutex" --> "v8::base::Mutex" : owns
    "v8::base::LazyMutex" --> "v8::base::Mutex" : lazily constructs
    "v8::base::ConditionVariable" ..> "v8::base::Mutex" : takes reference
```

Sources: [src/base/platform/mutex.h:36-163](), [src/base/platform/condition-variable.h:37-71](), [src/base/platform/mutex.cc:12-77](), [src/base/platform/platform-win32.cc:48-53]()

---

## Core Synchronization Primitives

### Mutex
`v8::base::Mutex` ([src/base/platform/mutex.h:36-92]()) is a non-recursive, exclusive-ownership synchronization primitive. It wraps an `absl::Mutex` as its `native_handle_` ([src/base/platform/mutex.h:91]()).

| Method | Behavior |
|---|---|
| `Lock()` | Acquires the mutex; blocks if already held. Calls `native_handle_.lock()` ([src/base/platform/mutex.cc:62-65]()). |
| `Unlock()` | Releases the mutex. Calls `native_handle_.unlock()` ([src/base/platform/mutex.cc:67-70]()). |
| `TryLock()` | Non-blocking acquire; returns `true` if successful ([src/base/platform/mutex.cc:72-76]()). |

In `DEBUG` builds, a `level_` field is maintained. Accesses to `level_` are designed to trigger ThreadSanitizer (TSan) if the mutex is not held, serving as a runtime verification of lock ownership via `AssertHeld()` ([src/base/platform/mutex.h:58-87]()).

### RecursiveMutex
`v8::base::RecursiveMutex` ([src/base/platform/mutex.h:126-163]()) allows a thread to re-acquire a lock it already owns. It is implemented on top of a plain `v8::base::Mutex` ([src/base/platform/mutex.h:162]()).

Key internal state:
- `mutex_`: The underlying `v8::base::Mutex`.
- `thread_id_`: An `std::atomic<int>` storing the OS thread ID of the current owner ([src/base/platform/mutex.h:160]()).
- `level_`: The current recursion depth ([src/base/platform/mutex.h:161]()).

The implementation uses `v8::base::OS::GetCurrentThreadId()` to detect re-entrancy ([src/base/platform/mutex.cc:17]()). If the calling thread matches `thread_id_`, it increments `level_` and returns immediately ([src/base/platform/mutex.cc:18-21]()).

### ConditionVariable
`v8::base::ConditionVariable` ([src/base/platform/condition-variable.h:37-71]()) provides monitor semantics, allowing threads to wait for predicates while holding a `Mutex`.

| Method | Behavior |
|---|---|
| `Wait(Mutex* mutex)` | Atomically releases `mutex` and blocks; re-acquires on wake ([src/base/platform/condition-variable.h:47]()). |
| `WaitFor(Mutex*, rel_time)` | Blocks with a timeout ([src/base/platform/condition-variable.h:55]()). |
| `NotifyOne()` | Wakes a single waiting thread ([src/base/platform/condition-variable.h:66]()). |
| `NotifyAll()` | Wakes all waiting threads ([src/base/platform/condition-variable.h:70]()). |

---

## Platform-Specific Implementation

V8 provides specialized implementations for different operating systems to ensure optimal performance.

### POSIX Implementation
On POSIX-compliant systems (Linux, macOS, Fuchsia), V8 uses the standard `pthread` library ([src/base/platform/platform-posix.cc:11]()).
- **Memory Allocation**: Uses `mmap` with flags like `MAP_ANONYMOUS`, `MAP_PRIVATE`, and `MAP_JIT` (on macOS) to manage memory permissions ([src/base/platform/platform-posix.cc:131-161]()).
- **Thread ID**: Uses `pthread_t` to identify threads ([src/base/platform/platform-posix.cc:107-112]()).

### Windows Implementation
On Windows, V8 utilizes native Win32 primitives for efficiency ([src/base/platform/platform-win32.cc:20]()).
- **Mapping**: `V8_SRWLOCK` maps to `SRWLOCK` and `V8_CONDITION_VARIABLE` maps to `CONDITION_VARIABLE` ([src/base/platform/platform-win32.cc:48-53]()).
- **Timezone Support**: Implements a `WindowsTimezoneCache` that interacts with `GetTimeZoneInformation` ([src/base/platform/platform-win32.cc:142-178]()).

---

## Initialization and RAII Guards

### Lazy Initialization
To avoid static initializer overhead and ensure thread-safe initialization of global synchronization objects, V8 uses the `LazyStaticInstance` trait.
- `LazyMutex`: Defined using `LAZY_MUTEX_INITIALIZER` ([src/base/platform/mutex.h:103-105]()).
- `LazyRecursiveMutex`: Defined using `LAZY_RECURSIVE_MUTEX_INITIALIZER` ([src/base/platform/mutex.h:176-180]()).

### RAII Guards
V8 strictly enforces the use of RAII (Resource Acquisition Is Initialization) to prevent deadlocks and leaked locks.
- `LockGuard<T>`: A generic scope-based wrapper for any type providing `Lock()` and `Unlock()` ([src/base/platform/mutex.h:182]()).
- `MutexGuard`: A convenience alias for `LockGuard<Mutex>` ([src/base/platform/mutex.h:182]()).

---

## Code Entity Mapping

This table maps high-level synchronization concepts to their specific implementations in the V8 source tree.

| System Name | Code Entity | File Path |
|---|---|---|
| **Exclusive Mutex** | `v8::base::Mutex` | [src/base/platform/mutex.h:36]() |
| **Recursive Mutex** | `v8::base::RecursiveMutex` | [src/base/platform/mutex.h:126]() |
| **Condition Variable** | `v8::base::ConditionVariable` | [src/base/platform/condition-variable.h:37]() |
| **Thread Abstraction** | `v8::base::Thread` | [src/base/platform/platform.h:566]() |
| **Atomic Utilities** | `v8::base::AtomicWord` | [src/common/globals.h:16]() |
| **Platform Random** | `RandomNumberGenerator` | [src/base/platform/platform-posix.cc:115]() |

Sources: [src/base/platform/mutex.h:1-185](), [src/base/platform/condition-variable.h:1-90](), [src/base/platform/platform-posix.cc:1-200](), [src/base/platform/platform-win32.cc:1-100](), [src/common/globals.h:1-110]()

---

# Page: d8 Shell

# d8 Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d8/d8-posix.cc](src/d8/d8-posix.cc)
- [src/d8/d8-windows.cc](src/d8/d8-windows.cc)
- [src/d8/d8.cc](src/d8/d8.cc)
- [src/d8/d8.h](src/d8/d8.h)
- [test/mjsunit/regress/regress-437956096.js](test/mjsunit/regress/regress-437956096.js)
- [test/mjsunit/regress/wasm/regress-11024.js](test/mjsunit/regress/wasm/regress-11024.js)
- [test/mjsunit/regress/wasm/regress-7785.js](test/mjsunit/regress/wasm/regress-7785.js)
- [test/mjsunit/regress/wasm/regress-808848.js](test/mjsunit/regress/wasm/regress-808848.js)
- [test/mjsunit/regress/wasm/regress-808980.js](test/mjsunit/regress/wasm/regress-808980.js)
- [test/mjsunit/regress/wasm/regress-8896.js](test/mjsunit/regress/wasm/regress-8896.js)
- [test/mjsunit/wasm/deopt/deopt-serialized-module.js](test/mjsunit/wasm/deopt/deopt-serialized-module.js)
- [test/mjsunit/wasm/inlining.js](test/mjsunit/wasm/inlining.js)
- [test/mjsunit/wasm/print-code.js](test/mjsunit/wasm/print-code.js)

</details>



The d8 shell is V8's primary command-line JavaScript host. It serves as both a developer tool for running JavaScript files and an interactive REPL, and as the execution harness for V8's test suites (mjsunit, benchmarks, and other JS-level tests). d8 is implemented as an embedder of the public V8 API and exercises nearly every public API surface.

This page covers d8's internal structure: how it compiles and runs scripts, how it manages multiple isolates, how `Worker` threads work, WebAssembly module serialization, OS-integration APIs, and ArrayBuffer allocator strategies.

---

## Core Entry Point and Shell Class

The `Shell` class ([src/d8/d8.h:541-860]()) is declared `AllStatic` — all members are static methods and static state, making it a namespace-like singleton that owns global d8 state. The main entry point is `Shell::Main`, which parses command-line options, initializes V8, and calls `Shell::RunMain` for each isolate group.

**Execution lifecycle diagram:**

```mermaid
flowchart TD
  A["Shell::Main(argc, argv)"] --> B["v8::V8::Initialize()"]
  B --> C["Shell::CreateEvaluationContext(isolate)"]
  C --> D["Shell::RunMain(isolate, last_run)"]
  D --> E{"--shell flag?"}
  E -->|yes| F["Shell::RunShell(isolate)"]
  E -->|no| G["SourceGroup::Execute(isolate)"]
  G --> H["Shell::ExecuteString(isolate, source, name, ...)"]
  H --> I["Shell::CompileString<Script>(...)"]
  I --> J["ScriptCompiler::Compile(...)"]
  J --> K["script->Run(context)"]
  D --> L["Shell::CompleteMessageLoop(isolate)"]
  L --> M["Shell::EmptyMessageQueues(isolate)"]
  M --> N["HandleUnhandledPromiseRejections(isolate)"]
```

**Sources:** [src/d8/d8.cc:154-161](), [src/d8/d8.h:541-600]()

### Script Execution: `ExecuteString`

`Shell::ExecuteString` ([src/d8/d8.cc:946-983]()) is the central method for running a source string. It:

1. Checks for parse-only mode (`--parse-only` flag) and exits early via the parser.
2. Calls `Shell::CompileString<Script>` to compile the source.
3. Calls `script->Run(context)`.
4. Handles exceptions via `TryCatch`.

### Module Execution: `ExecuteModule`

`Shell::ExecuteModule` handles ES module loading. The per-context `ModuleEmbedderData` structure ([src/d8/d8.cc:743-841]()) tracks:

| Field | Type | Purpose |
|---|---|---|
| `module_map` | `map<(specifier, ModuleType), Global<Module>>` | Cache of loaded modules |
| `module_source_map` | `map<(specifier, ModuleType), Global<Object>>` | Source-phase module objects |
| `module_to_specifier_map` | `unordered_map<Global<Module>, string>` | Reverse map for error reporting |
| `json_module_to_parsed_json_map` | `unordered_map<Global<Module>, Global<Value>>` | Parsed JSON for JSON modules |

Module type resolution is handled by `ModuleEmbedderData::ModuleTypeFromImportSpecifierAndAttributes`, which checks `type: "json"` import attributes and `.wasm` file extensions ([src/d8/d8.cc:794-823]()).

**Sources:** [src/d8/d8.cc:743-857](), [src/d8/d8.h:41-41]()

---

## Compilation Modes and Code Cache

`Shell::CompileString` is templated over `Script` or `Module` ([src/d8/d8.cc:697-725]()) and supports three compilation paths:

| Mode | Trigger | Implementation |
|---|---|---|
| Streaming | `--streaming-compile` | `ScriptCompiler::StartStreaming` + `StreamerThread` |
| Consume cache | `--cache=consume` | `LookupCodeCache` + `kConsumeCodeCache` |
| Normal | default | `ScriptCompiler::Compile` |

The code cache is stored in `Shell::cached_code_map_` — a `std::map<string, ScriptCompiler::CachedData*>` guarded by `Shell::cached_code_mutex_` ([src/d8/d8.cc:556-558]()). `LookupCodeCache` and `StoreInCodeCache` access this map.

`StreamerThread` ([src/d8/d8.cc:635-651]()) is a `base::Thread` that runs a `ScriptCompiler::ScriptStreamingTask`. It simulates background streaming compilation for testing.

**Sources:** [src/d8/d8.cc:571-725](), [src/d8/d8.h:482-487]()

---

## ShellOptions

`ShellOptions` ([src/d8/d8.h:397-539]()) holds all parsed command-line flags. Flags are wrapped in `DisallowReassignment<T>` which enforces that conflicting flags cause a `FATAL` error unless the type is `bool` (for which identical re-assignments are allowed).

Key options:

| Option field | Flag | Default | Effect |
|---|---|---|---|
| `interactive_shell` | `--shell` | `false` | Start REPL |
| `stress_runs` | `--stress-runs=N` | `1` | Run scripts N times |
| `compile_options` | `--cache=...` | `kNoCompileOptions` | Code cache mode |
| `streaming_compile` | `--streaming-compile` | `false` | Simulate streaming |
| `num_isolates` | auto | `1` | Number of isolates |
| `mock_arraybuffer_allocator` | `--mock-arraybuffer-allocator` | `false` | Use mock allocator |
| `enable_inspector` | `--enable-inspector` | `false` | Enable inspector harness |
| `wasm_trap_handler` | `--wasm-trap-handler` | `true` | Enable Wasm trap handler |
| `max_serializer_memory` | `--max-serializer-memory` | `1 MB` | Max memory for value serializer |

**Sources:** [src/d8/d8.h:397-539]()

---

## PerIsolateData

`PerIsolateData` ([src/d8/d8.h:300-393]()) is stored in `isolate->SetData(0, ...)` and retrieved with `PerIsolateData::Get(isolate)`. It holds per-isolate mutable state that cannot live in the static `Shell` class.

**Contents:**

| Member | Type | Purpose |
|---|---|---|
| `realms_` | `Global<Context>[]` | Array of active Realm contexts |
| `realm_current_` | `int` | Index of current Realm |
| `unhandled_promises_` | `vector<tuple<...>>` | Tracked unhandled rejections |
| `async_hooks_wrapper_` | `AsyncHooks*` | Async hooks instrumentation |
| `registered_workers_` | `set<shared_ptr<Worker>>` | All registered workers |
| `worker_message_callbacks_` | `map<Worker, (Context, Function)>` | `onmessage` handlers |
| `performance_mark_map_` | `PerformanceMarkMap` | Named timing marks |

`RealmScope` and `ExplicitRealmScope` are RAII guards for entering Realm contexts ([src/d8/d8.h:310-333]()).

**Sources:** [src/d8/d8.h:300-393]()

---

## Multi-Isolate Support: SourceGroup

`SourceGroup` ([src/d8/d8.h:93-141]()) represents a slice of the command-line arguments processed by one isolate. When multiple `--isolate` flags are present, `Shell::RunMain` creates one `SourceGroup` per isolate and runs them concurrently via `IsolateThread` ([src/d8/d8.h:120-128]()).

```mermaid
flowchart LR
  subgraph "Main thread"
    A["Shell::RunMain"]
    A --> B["SourceGroup::StartExecuteInThread()"]
    A --> C["SourceGroup::StartExecuteInThread()"]
    A --> D["SourceGroup::WaitForThread()"]
  end
  subgraph "Isolate Thread 1"
    B --> E["SourceGroup::ExecuteInThread()"]
    E --> F["Isolate 1\n(own heap, context)"]
  end
  subgraph "Isolate Thread 2"
    C --> G["SourceGroup::ExecuteInThread()"]
    G --> H["Isolate 2\n(own heap, context)"]
  end
```

**Sources:** [src/d8/d8.h:93-141](), [src/d8/d8.cc:154-161]()

---

## Worker Support

d8 implements a `Worker` API that resembles the Web Workers API. Workers run JavaScript on dedicated OS threads, each with their own V8 isolate.

### Worker Class

`Worker` ([src/d8/d8.h:192-298]()) manages the lifecycle of a worker thread. It is managed via an `ExternalPointerTag` ([src/d8/d8.h:194]()) to ensure safety within the V8 sandbox.

**State machine:**

```mermaid
stateDiagram-v2
  [*] --> kReady : "Worker constructor"
  kReady --> kPrepareRunning : "StartWorkerThread()"
  kPrepareRunning --> kRunning : "WorkerThread::Run()"
  kRunning --> kTerminating : "Terminate()"
  kTerminating --> kTerminated : "EnterTerminatedState()"
  kRunning --> kTerminated : "script finishes"
```

**Sources:** [src/d8/d8.h:239-245]()

### Message Passing

Communication between the parent and worker uses `SerializationData` and `SerializationDataQueue`:

```mermaid
flowchart LR
  subgraph "Parent Isolate"
    A["Shell::WorkerPostMessage"] --> B["Shell::SerializeValue()"]
    B --> C["SerializationData"]
  end
  subgraph "SerializationDataQueue"
    C --> D["out_queue_\n(mutex protected)"]
  end
  subgraph "Worker Isolate"
    D --> E["Worker::ProcessMessage()"]
    E --> F["Shell::DeserializeValue()"]
    F --> G["worker.onmessage handler"]
  end
```

`SerializationData` ([src/d8/d8.h:143-178]()) wraps:
- Raw serialized bytes (`data_`, `size_`)
- `BackingStore` handles for `ArrayBuffer` transfer
- `CompiledWasmModule` handles for Wasm module transfer
- `SharedValueConveyor` for shared values

`SerializationDataQueue` ([src/d8/d8.h:180-190]()) is a mutex-protected queue of `SerializationData` objects.

### Worker JavaScript API

The following methods are exposed to JavaScript from `Shell`:

| JS-facing name | C++ handler | Description |
|---|---|---|
| `new Worker(script)` | `Shell::WorkerNew` | Create and start worker thread |
| `worker.postMessage(msg)` | `Shell::WorkerPostMessage` | Send message to worker |
| `worker.getMessage()` | `Shell::WorkerGetMessage` | Block until message received |
| `worker.onmessage` getter | `Shell::WorkerOnMessageGetter` | Get message callback |
| `worker.onmessage` setter | `Shell::WorkerOnMessageSetter` | Set message callback |
| `worker.terminate()` | `Shell::WorkerTerminate` | Terminate worker |
| `worker.terminateAndWait()` | `Shell::WorkerTerminateAndWait` | Terminate and join |

Inside a worker, `Worker::PostMessageOut` and `Worker::ImportScripts` are available ([src/d8/d8.h:266-268]()). Worker threads are tracked globally in `Shell::running_workers_` and protected by `Shell::workers_mutex_` ([src/d8/d8.cc:552-553]()).

**Sources:** [src/d8/d8.h:192-298](), [src/d8/d8.cc:441-465]()

---

## WebAssembly Serialization/Deserialization

When compiled with `V8_ENABLE_WEBASSEMBLY`, d8 exposes `d8.wasm.serializeModule` and `d8.wasm.deserializeModule` ([src/d8/d8.h:655-660]()).

```mermaid
flowchart LR
  A["d8.wasm.serializeModule(module)"] --> B["Shell::WasmSerializeModule"]
  B --> C["CompiledWasmModule::Serialize()"]
  C --> D["Uint8Array (serialized bytes)"]

  E["d8.wasm.deserializeModule(bytes, wireBytes)"] --> F["Shell::WasmDeserializeModule"]
  F --> G["WasmSerializer::DeserializeNativeModule()"]
  G --> H["WebAssembly.Module"]
```

This API is used for testing Wasm persistence and deoptimization behavior in serialized modules ([test/mjsunit/wasm/deopt/deopt-serialized-module.js:83-86]()). Serialized module hashes are tracked in `Shell::wasm_serialized_bytes_hashes_` to avoid re-serialization in fuzzing scenarios ([src/d8/d8.cc:561-563]()).

**Sources:** [src/d8/d8.h:655-660](), [src/d8/d8.cc:560-563](), [test/mjsunit/wasm/deopt/deopt-serialized-module.js:83-86]()

---

## OS Integration

When `--enable-os-system` is set, d8 exposes an `os` object with system-level methods. These are primarily implemented in `src/d8/d8-posix.cc` for POSIX systems and stubbed in `src/d8/d8-windows.cc`.

| Method | C++ handler | Description |
|---|---|---|
| `os.system(prog, args, timeout1, timeout2)` | `Shell::System` | Run subprocess, capture stdout |
| `os.chdir(dir)` | `Shell::ChangeDirectory` | Change working directory |
| `os.setenv(var, val)` | `Shell::SetEnvironment` | Set environment variable |
| `os.unsetenv(var)` | `Shell::UnsetEnvironment` | Unset environment variable |
| `os.umask(val)` | `Shell::SetUMask` | Set process umask |
| `os.mkdirp(name, mask)` | `Shell::MakeDirectory` | Create directories recursively |
| `os.rmdir(name)` | `Shell::RemoveDirectory` | Remove directory |

`Shell::System` (POSIX) uses `fork`/`exec` with pipe-based stdout capture and configurable read/total timeouts via `WaitOnFD` ([src/d8/d8-posix.cc:85-112]()).

**Sources:** [src/d8/d8.h:719-751](), [src/d8/d8-posix.cc:85-112](), [src/d8/d8-windows.cc:9-14]()

---

## Realm API

d8 exposes a `Realm` object for creating and switching between multiple JavaScript contexts within one isolate:

| Method | C++ handler | Description |
|---|---|---|
| `Realm.current()` | `Shell::RealmCurrent` | Index of current realm |
| `Realm.create()` | `Shell::RealmCreate` | Create new realm, return index |
| `Realm.dispose(index)` | `Shell::RealmDispose` | Dispose realm by index |
| `Realm.switch(index)` | `Shell::RealmSwitch` | Switch current realm |
| `Realm.eval(index, code)` | `Shell::RealmEval` | Eval code in specific realm |
| `Realm.global(index)` | `Shell::RealmGlobal` | Get global object of realm |

Realm state is tracked in `PerIsolateData::realms_` (an array of `Global<Context>`), with `realm_current_` indices ([src/d8/d8.h:367-371]()).

**Sources:** [src/d8/d8.h:610-628]()

---

## Performance API

d8 exposes a partial `performance` object:

| Method | C++ handler | Description |
|---|---|---|
| `performance.now()` | `Shell::PerformanceNow` | Milliseconds since shell start |
| `performance.mark(name)` | `Shell::PerformanceMark` | Record named timestamp |
| `performance.measure(name, start, end)` | `Shell::PerformanceMeasure` | Compute duration between marks |

Named marks are stored in `PerIsolateData::performance_mark_map_` ([src/d8/d8.h:388]()).

**Sources:** [src/d8/d8.h:596-608](), [src/d8/d8.cc:544]()

---

## ArrayBuffer Allocators

d8 provides several `ArrayBuffer::Allocator` implementations for testing different memory scenarios. The `ArrayBufferAllocatorBase` forwards operations to a default allocator ([src/d8/d8.cc:165-186]()).

| Class | Flag | Description |
|---|---|---|
| `ShellArrayBufferAllocator` | default | Uses `PageAllocator` for allocations ≥ 64 KB ([src/d8/d8.cc:189-227]()) |
| `MockArrayBufferAllocator` | `--mock-arraybuffer-allocator` | Caps all allocations at 10 MB ([src/d8/d8.cc:230-234]()) |

The active allocator is stored in `Shell::array_buffer_allocator` ([src/d8/d8.h:834]()).

**Sources:** [src/d8/d8.cc:163-234](), [src/d8/d8.h:834]()

---

## Counter and Metrics Support

d8 implements `Isolate::CreateParams::counter_lookup_callback` for tracking V8 internal counters:

- `Shell::LookupCounter` — returns a pointer to an `int` for a named counter
- `Shell::CreateHistogram` / `Shell::AddHistogramSample` — histogram sampling
- `Shell::MapCounters(isolate, name)` — memory-maps a `CounterCollection` to a file for external monitoring

`CounterCollection` ([src/d8/d8.h:76-88]()) holds up to 512 `Counter` objects, each with a name (≤ 64 chars), count, and histogram sample total.

**Sources:** [src/d8/d8.h:49-90](), [src/d8/d8.cc:538-543]()

---

## Module Graph: Key Relationships

```mermaid
flowchart TD
  ShellMain["Shell::Main()"] --> InitV8["V8::Initialize()"]
  ShellMain --> CreateCtx["Shell::CreateEvaluationContext()"]
  CreateCtx --> ModEmbData["ModuleEmbedderData\n(per context)"]
  ShellMain --> RunMain["Shell::RunMain()"]
  RunMain --> ExecStr["Shell::ExecuteString()"]
  RunMain --> ExecMod["Shell::ExecuteModule()"]
  ExecStr --> CompileStr["Shell::CompileString()"]
  CompileStr --> ScriptCompiler["v8::ScriptCompiler"]
  ExecMod --> ModResolve["Shell::HostImportModuleDynamically()"]
  RunMain --> WorkerNew["Shell::WorkerNew()"]
  WorkerNew --> Worker["Worker\n(own isolate)"]
  Worker --> SerialQ["SerializationDataQueue\n(out_queue_)"]
  SerialQ --> SerialData["SerializationData\n(bytes + BackingStores)"]
  RunMain --> WasmSer["Shell::WasmSerializeModule()"]
  WasmSer --> WasmNative["CompiledWasmModule::Serialize()"]
```

**Sources:** [src/d8/d8.h:541-860](), [src/d8/d8.cc:537-569]()

---

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-callbacks.h](include/v8-callbacks.h)
- [include/v8-isolate.h](include/v8-isolate.h)
- [src/api/api.cc](src/api/api.cc)
- [src/base/DEPS](src/base/DEPS)
- [src/base/algorithm.h](src/base/algorithm.h)
- [src/base/bits.h](src/base/bits.h)
- [src/base/memcopy.h](src/base/memcopy.h)
- [src/builtins/builtins-definitions.h](src/builtins/builtins-definitions.h)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/codegen/interface-descriptors-inl.h](src/codegen/interface-descriptors-inl.h)
- [src/codegen/interface-descriptors.h](src/codegen/interface-descriptors.h)
- [src/compiler/access-builder.cc](src/compiler/access-builder.cc)
- [src/compiler/access-builder.h](src/compiler/access-builder.h)
- [src/compiler/turboshaft/int64-lowering-reducer.h](src/compiler/turboshaft/int64-lowering-reducer.h)
- [src/compiler/turboshaft/load-store-simplification-reducer.h](src/compiler/turboshaft/load-store-simplification-reducer.h)
- [src/debug/debug-frames.cc](src/debug/debug-frames.cc)
- [src/debug/debug-stack-trace-iterator.cc](src/debug/debug-stack-trace-iterator.cc)
- [src/diagnostics/objects-debug.cc](src/diagnostics/objects-debug.cc)
- [src/diagnostics/objects-printer.cc](src/diagnostics/objects-printer.cc)
- [src/execution/isolate.cc](src/execution/isolate.cc)
- [src/execution/isolate.h](src/execution/isolate.h)
- [src/heap/factory.cc](src/heap/factory.cc)
- [src/heap/factory.h](src/heap/factory.h)
- [src/heap/heap-visitor.h](src/heap/heap-visitor.h)
- [src/heap/setup-heap-internal.cc](src/heap/setup-heap-internal.cc)
- [src/init/bootstrapper.cc](src/init/bootstrapper.cc)
- [src/objects/hash-table-inl.h](src/objects/hash-table-inl.h)
- [src/objects/hash-table.h](src/objects/hash-table.h)
- [src/objects/heap-object.h](src/objects/heap-object.h)
- [src/objects/js-objects.cc](src/objects/js-objects.cc)
- [src/objects/map-inl.h](src/objects/map-inl.h)
- [src/objects/map.cc](src/objects/map.cc)
- [src/objects/map.h](src/objects/map.h)
- [src/objects/object-list-macros.h](src/objects/object-list-macros.h)
- [src/objects/objects-body-descriptors-inl.h](src/objects/objects-body-descriptors-inl.h)
- [src/objects/objects-inl.h](src/objects/objects-inl.h)
- [src/objects/objects.cc](src/objects/objects.cc)
- [src/objects/objects.h](src/objects/objects.h)
- [src/roots/roots.h](src/roots/roots.h)
- [src/utils/memcopy.h](src/utils/memcopy.h)
- [src/utils/utils.cc](src/utils/utils.cc)
- [src/utils/utils.h](src/utils/utils.h)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [src/zone/zone-list-inl.h](src/zone/zone-list-inl.h)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/mjsunit/load-store-address-hoisting.js](test/mjsunit/load-store-address-hoisting.js)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)
- [test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc](test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc)
- [test/unittests/utils/utils-unittest.cc](test/unittests/utils/utils-unittest.cc)

</details>



## Purpose and Scope

This page provides an architectural overview of V8's core runtime: the `Isolate` (the engine instance), `Context` (the sandboxed execution environment), the tagged-pointer object model, and the public C++ API layer. It describes how these components relate to each other and to V8's other subsystems.

Related pages:
- For `v8::Isolate` lifecycle methods and embedder interaction patterns, see [Public API and Isolates](#2.1).
- For initial JavaScript environment setup (global object, built-in installation), see [Engine Initialization and Bootstrapping](#2.2).
- For built-in function definitions and the runtime function bridge, see [Runtime Functions and Builtins](#2.3).
- For the `Map` hidden class system and inline caches, see [JavaScript Object Model](#2.4).
- For heap organization and garbage collection, see [Memory Management](#5).
- For pointer compression and the V8 sandbox, see [Pointer Compression and Sandboxing](#5.4).

---

## High-Level Component Relationships

**Architecture Overview**

```mermaid
flowchart TD
    Embedder["Embedder (Node.js, Chrome, d8)"]
    PublicAPI["Public API\n(include/v8*.h)"]
    Isolate_pub["v8::Isolate\n(include/v8-isolate.h)"]
    Isolate_int["i::Isolate\n(src/execution/isolate.h)"]
    IsolateData["i::IsolateData\n(src/execution/isolate-data.h)"]
    Heap["i::Heap\n(src/heap/heap.h)"]
    Bootstrapper["i::Bootstrapper\n(src/init/bootstrapper.h)"]
    Builtins["i::Builtins\n(src/builtins/builtins.h)"]
    CompPipeline["Compilation Pipeline\n(src/codegen/compiler.h)"]
    Context_pub["v8::Context\n(include/v8-context.h)"]
    NativeContext["i::NativeContext\n(src/objects/contexts.h)"]
    IsolateGroup["i::IsolateGroup\n(src/init/isolate-group.h)"]

    Embedder --> PublicAPI
    PublicAPI --> Isolate_pub
    Isolate_pub -->|"reinterpret_cast"| Isolate_int
    Isolate_int --> IsolateData
    Isolate_int --> Heap
    Isolate_int --> Bootstrapper
    Isolate_int --> Builtins
    Isolate_int --> CompPipeline
    Context_pub -->|"wraps"| NativeContext
    Isolate_int -->|"current context"| NativeContext
    IsolateGroup -->|"owns cage/sandbox"| Isolate_int
```

Sources: [include/v8-isolate.h:21-45](), [src/execution/isolate.h:119-170](), [src/execution/isolate.cc:186-210](), [src/api/api.cc:197-210]()

---

## The Isolate

An `Isolate` is the fundamental runtime unit. It owns an independent heap, compilation cache, garbage collector, stub cache, and all other engine state. Objects from one isolate cannot be used directly in another.

### Public vs. Internal Isolate

| Layer | Type | Location |
|---|---|---|
| Public API | `v8::Isolate` | [include/v8-isolate.h:21]() |
| Internal implementation | `i::Isolate` | [src/execution/isolate.h:187]() |
| Machine-code-accessible data | `i::IsolateData` | [src/execution/isolate-data.h:89]() |

`v8::Isolate` and `i::Isolate` refer to the same memory. The cast `reinterpret_cast<i::Isolate*>(v8_isolate)` is used pervasively throughout [src/api/api.cc]().

### Creating an Isolate

Embedders call `v8::Isolate::New(params)`. The `CreateParams` struct ([include/v8-isolate.h:1000]()) controls initialization:

| Field | Purpose |
|---|---|
| `snapshot_blob` | Startup snapshot for fast context setup |
| `constraints` | Heap size limits via `ResourceConstraints` ([include/v8-isolate.h:65]()) |
| `array_buffer_allocator` | Custom allocator for `ArrayBuffer` backing stores |
| `code_event_handler` | JIT code event notifications |
| `external_references` | External C++ function addresses referenced by snapshot |

### IsolateGroup

`IsolateGroup` ([src/init/isolate-group.h]()) groups isolates that share a pointer-compression cage and sandbox. The cage is a 4 GB aligned virtual memory region (`kPtrComprCageReservationSize`, [include/v8-internal.h:167]()). All isolates default to a single group. Multiple groups can be created when pointer compression is enabled and the embedder needs more than 4 GB of heap across isolates.

### Key Sub-Components of `i::Isolate`

The `i::Isolate` class in [src/execution/isolate.h]() aggregates the entire engine. The most important owned members include:

| Member | Type | Role |
|---|---|---|
| `heap_` | `i::Heap` | GC-managed heap and object allocation |
| `bootstrapper_` | `Bootstrapper*` | Installs built-in objects into a new context |
| `builtins_` | `Builtins` | Registry of pre-compiled built-in code objects |
| `compilation_cache_` | `CompilationCache*` | Script/function code cache |
| `interpreter_` | `Interpreter*` | Ignition bytecode dispatch table |
| `stub_cache_` | `StubCache*` | Inline-cache handler cache |
| `tiering_manager_` | `TieringManager*` | Decides when to promote functions to Maglev/Turboshaft |
| `global_handles_` | `GlobalHandles*` | Long-lived object references |
| `traced_handles_` | `TracedHandles*` | cppgc-traceable references |
| `thread_manager_` | `ThreadManager*` | Multi-thread locking and suspension |
| `debug_` | `Debug*` | Debugger state |
| `logger_` | `V8FileLogger*` | Profiling / tracing output |

Sources: [src/execution/isolate.h:119-170](), [src/execution/isolate.h:491-540]()

### IsolateData — The Root Register Target

`IsolateData` ([src/execution/isolate-data.h:89]()) is a fixed-layout struct at the base of the isolate, pointed to by the CPU's *root register* in all generated code (builtins, bytecode handlers, optimized code). This allows generated code to access isolate state without holding an explicit `Isolate*` pointer.

```mermaid
classDiagram
    class IsolateData {
        +StackGuard stack_guard_
        +uint8_t is_marking_flag_
        +uint8_t is_minor_marking_flag_
        +ThreadLocalTop thread_local_top_
        +RootsTable roots_table_
        +ExternalReferenceTable external_reference_table_
        +Address builtins_table_[]
        +JSBuiltinDispatchHandleRoot js_dispatch_table_root_
        +LinearAllocationArea new_allocation_info_
        +LinearAllocationArea old_allocation_info_
    }
    class ThreadLocalTop {
        +Tagged context_
        +Tagged exception_
        +TryCatch try_catch_handler_
        +Address js_entry_sp_
        +Address c_entry_fp_
    }
    IsolateData --> ThreadLocalTop
```

`ExternalReference` offsets relative to the root register are used by generated code to compute field addresses at compile time.

Sources: [src/execution/isolate-data.h:89-180](), [src/execution/isolate-data.h:134-150]()

---

## Contexts

A `v8::Context` ([include/v8-context.h:48]()) is a sandboxed JavaScript execution environment with its own global object and built-in prototypes. A single isolate can have multiple independent contexts, and contexts can be entered and exited on the current thread.

Internally, a context is an `i::NativeContext`, which is a subtype of `i::Context` ([src/objects/contexts.h]()), holding:
- The global proxy object (`JSGlobalProxy`)
- The global object (`JSGlobalObject`)
- All built-in constructors and prototypes (`Array.prototype`, `Function.prototype`, etc.)
- The `EmbedderDataArray` for per-context embedder storage

### Context Lifecycle

```mermaid
sequenceDiagram
    participant E as "Embedder"
    participant I as "v8::Isolate"
    participant C as "v8::Context"
    participant Impl as "HandleScopeImplementer"
    participant TLT as "ThreadLocalTop"

    E->>I: "HandleScope scope(isolate)"
    E->>C: "Context::New(isolate)"
    I-->>E: "Local<Context> ctx"
    E->>C: "ctx->Enter()"
    C->>Impl: "EnterContext(env)"
    C->>TLT: "set_context(env)"
    E->>I: "(run JavaScript)"
    E->>C: "ctx->Exit()"
    C->>Impl: "LeaveContext()"
    C->>TLT: "set_context(RestoreContext())"
```

The implementation of `Context::Enter()` and `Context::Exit()` is at [src/api/api.cc:898-920](). The current context is stored in `ThreadLocalTop::context_` ([src/execution/isolate-data.h:134]()).

### Embedder Data Slots

`Context::SetEmbedderData(index, value)` and `Context::GetEmbedderData(index)` store per-context embedder data. Internally these access the `EmbedderDataArray` stored in the `NativeContext` ([src/api/api.cc:951-1005]()). The `EmbedderDataSlot` ([src/objects/embedder-data-slot-inl.h]()) abstraction handles tagged and raw pointer storage.

Sources: [include/v8-context.h:48-180](), [src/api/api.cc:898-1005]()

---

## The Object Model and Value Tagging

V8 uses a *tagged pointer* scheme: every JavaScript value fits in a single machine word, with the lowest bit(s) identifying the type.

### Tagged Pointer Encoding

| Bit Pattern (lowest bits) | Type | Description |
|---|---|---|
| `...0` (bit 0 = 0) | `Smi` | Integer encoded directly in the word |
| `...01` (bits 1-0 = 01) | `HeapObject` | Pointer to a GC-managed object |
| `...11` (bits 1-0 = 11) | `WeakHeapObject` | Weak reference to a heap object |

These constants are defined in [include/v8-internal.h:58-74]():
- `kSmiTag = 0`, `kSmiTagSize = 1`
- `kHeapObjectTag = 1`, `kHeapObjectTagSize = 2`

**Smi encoding on 64-bit** (`SmiTagging<8>`, [include/v8-internal.h:135-162]()): The integer value is stored in the upper 32 bits of the word, shifted left by 32 (`kSmiShiftSize = 31`, `kSmiTagSize = 1`).

**HeapObject pointer**: the actual allocation address equals `ptr - kHeapObjectTag`. The first word of every heap object is its `Map` pointer, which determines its type via `InstanceType` ([src/objects/instance-type.h]()).

**Value Tagging Diagram**

```mermaid
flowchart LR
    Word["64-bit Tagged Word"]
    Word -->|"bit0=0"| Smi["Smi\nvalue = word >> 32"]
    Word -->|"bits1:0=01"| HeapObj["HeapObject*\naddr = word - 1"]
    Word -->|"bits1:0=11"| Weak["Weak HeapObject*\naddr = word - 3"]
    HeapObj --> MapField["word 0: Map*\n(InstanceType)"]
    MapField --> JSObject["InstanceType::JS_OBJECT_TYPE"]
    MapField --> JSArray["InstanceType::JS_ARRAY_TYPE"]
    MapField --> JSFunction["InstanceType::JS_FUNCTION_TYPE"]
    MapField --> String["InstanceType::STRING_TYPE"]
```

Sources: [include/v8-internal.h:58-196](), [src/objects/objects.h:5-100]()

### Pointer Compression

When `V8_COMPRESS_POINTERS` is defined, heap pointers within the cage are stored as 32-bit offsets from the cage base. The `IsolateGroup` reserves a 4 GB aligned cage (`kPtrComprCageReservationSize = 1ULL << 32`, [include/v8-internal.h:167]()). This halves the per-pointer memory cost for heap references.

When the V8 sandbox is enabled (`V8_ENABLE_SANDBOX`), the sandbox extends to a larger virtual address space (`kSandboxSize`, [include/v8-internal.h:236]()) with additional guard regions.

---

## Handle System

Handles are the mechanism by which V8 tracks JavaScript object references in C++ code. A handle is a pointer-to-pointer: the outer pointer is stable on the stack or in a table; the inner pointer can be updated by the GC during collection.

### Handle Types

| Type | Declaration | Lifetime | GC treatment |
|---|---|---|---|
| `v8::Local<T>` | `include/v8-local-handle.h` | Bounded to enclosing `HandleScope` | Strong |
| `v8::Persistent<T>` | `include/v8-persistent-handle.h` | Explicit `Reset()` / destructor | Strong or weak |
| `v8::Global<T>` | `include/v8-persistent-handle.h` | Explicit, movable | Strong or weak |
| `v8::TracedReference<T>` | `include/v8-traced-handle.h` | Managed by cppgc heap | Traced |
| `i::Handle<T>` | `src/handles/handles.h` | Bounded to `HandleScope` | Strong |
| `i::DirectHandle<T>` | `src/handles/handles.h` | Stack-only | Conservative |

### HandleScope

`v8::HandleScope` demarcates a block within which `Local<T>` handles are valid. The scope saves the current `HandleScopeData` (stored in `IsolateData`) and restores it on destruction, releasing all handles created within the scope. `HandleScope` must be stack-allocated.

`i::EscapableHandleScope` / `v8::EscapableHandleScope` allow one handle to "escape" to the enclosing scope via `EscapeSlot` ([src/api/api.cc:818-830]()).

Sources: [src/api/api.cc:679-745](), [src/api/api.cc:818-830](), [src/handles/global-handles.cc:1-50]()

---

## Public API Layer

The public API forms the stable contract between V8 and embedders. All public types live in the `v8::` namespace; all are implemented in [src/api/api.cc]().

**Key headers and their contents:**

| Header | Primary Contents |
|---|---|
| `include/v8-isolate.h` | `v8::Isolate`, `IsolateGroup`, `ResourceConstraints` |
| `include/v8-context.h` | `v8::Context`, `ExtensionConfiguration` |
| `include/v8-object.h` | `v8::Object`, property operations, interceptor callbacks |
| `include/v8-primitive.h` | `v8::Primitive`, `Boolean`, `Number`, `String`, `Symbol` |
| `include/v8-function.h` | `v8::Function`, `v8::FunctionTemplate` |
| `include/v8-internal.h` | Tagged pointer constants, Smi encoding, sandbox sizes |
| `include/v8-callbacks.h` | Callback typedefs (`FatalErrorCallback`, `JitCodeEventHandler`, etc.) |
| `include/v8-template.h` | `v8::FunctionTemplate`, `v8::ObjectTemplate` |

### API Call Pattern

Almost every public API method follows this pattern:

**API Call Flow**

```mermaid
flowchart LR
    EmbedderCode["Embedder C++"]
    PublicHeader["v8::Object::Get()\n(include/v8-object.h)"]
    APIImpl["Object::Get() impl\n(src/api/api.cc)"]
    OpenHandle["Utils::OpenDirectHandle()\n(src/api/api-inl.h)"]
    InternalImpl["i::Object::GetProperty()\n(src/objects/objects.cc)"]
    WrapResult["Utils::ToLocal(result)\n-> Local<Value>"]

    EmbedderCode --> PublicHeader
    PublicHeader --> APIImpl
    APIImpl --> OpenHandle
    OpenHandle --> InternalImpl
    InternalImpl --> WrapResult
    WrapResult --> EmbedderCode
```

Sources: [src/api/api.cc:197-250](), [include/v8-object.h:1-100]()

---

## Embedded Blob and Builtins

V8 ships a pre-compiled *embedded blob* containing machine code for all built-in functions. This binary is linked into the V8 binary or loaded from a file, and is shared read-only across all isolates.

Key management points in [src/execution/isolate.cc:201-416]():

| Symbol | Role |
|---|---|
| `v8_Default_embedded_blob_code_` | Address of the statically linked blob code ([src/execution/isolate.cc:181]()) |
| `Isolate::SetEmbeddedBlob()` | Registers a blob with the current isolate |
| `Isolate::CurrentEmbeddedBlobCode()` | Thread-safe access to current blob (atomic) |

All built-ins are *isolate-independent*: they access isolate-specific data only through the root register (pointing to `IsolateData`), never through absolute addresses. This allows the blob to be shared.

Sources: [src/execution/isolate.cc:201-414](), [src/execution/isolate-data.h:89-160]()

---

## Exception Handling

V8 uses a sentinel object stored in `ThreadLocalTop::exception_` to signal that a JavaScript exception is pending. No C++ exception is thrown.

Key macros from [src/execution/isolate.h:207-390]():

| Macro | Used in return type |
|---|---|
| `RETURN_FAILURE_IF_EXCEPTION(isolate)` | `Object` (runtime/builtin functions) |
| `RETURN_VALUE_IF_EXCEPTION(isolate, value)` | Custom return type |
| `RETURN_EXCEPTION_IF_EXCEPTION(isolate)` | `MaybeHandle<T>` |

`v8::TryCatch` ([include/v8-exception.h]()) registers itself in `ThreadLocalTop::try_catch_handler_`. The GC visits the TryCatch chain during stack iteration.

Sources: [src/execution/isolate.h:207-390](), [src/execution/isolate.cc:632-680]()

---

## Component Interaction Summary

**Isolate, Context, and Object Model Together**

```mermaid
flowchart TD
    subgraph Group["IsolateGroup (sandbox + cage)"]
        subgraph Iso["i::Isolate"]
            ID["IsolateData\n(root register target)"]
            H["i::Heap\n(allocator + GC)"]
            B["i::Builtins\n(embedded blob stubs)"]
            subgraph TL["ThreadLocalTop (per thread)"]
                CTX["context_: NativeContext*"]
                EXC["exception_: Tagged"]
                TC["try_catch_handler_: TryCatch*"]
            end
        end
    end

    subgraph NC["NativeContext (per JS realm)"]
        GO["JSGlobalObject"]
        BP["built-in prototypes"]
        ED["EmbedderDataArray"]
    end

    CTX -->|"points to"| NC
    H -->|"allocates"| NC
    B -->|"referenced by"| NC
```

Sources: [src/execution/isolate.h:119-200](), [src/execution/isolate-data.h:89-160](), [src/api/api.cc:898-1005](), [include/v8-context.h:48-180]()

---

# Page: Public API and Isolates

# Public API and Isolates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-callbacks.h](include/v8-callbacks.h)
- [include/v8-context.h](include/v8-context.h)
- [include/v8-function.h](include/v8-function.h)
- [include/v8-internal.h](include/v8-internal.h)
- [include/v8-isolate.h](include/v8-isolate.h)
- [include/v8-message.h](include/v8-message.h)
- [include/v8-object.h](include/v8-object.h)
- [include/v8-template.h](include/v8-template.h)
- [src/api/api.cc](src/api/api.cc)
- [src/builtins/builtins-sharedarraybuffer-gen.cc](src/builtins/builtins-sharedarraybuffer-gen.cc)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/compiler/memory-lowering.cc](src/compiler/memory-lowering.cc)
- [src/compiler/turboshaft/memory-optimization-reducer.h](src/compiler/turboshaft/memory-optimization-reducer.h)
- [src/execution/isolate-data.h](src/execution/isolate-data.h)
- [src/execution/isolate.cc](src/execution/isolate.cc)
- [src/execution/isolate.h](src/execution/isolate.h)
- [src/extensions/externalize-string-extension.cc](src/extensions/externalize-string-extension.cc)
- [src/extensions/gc-extension.cc](src/extensions/gc-extension.cc)
- [src/heap/linear-allocation-area.h](src/heap/linear-allocation-area.h)
- [src/objects/elements.cc](src/objects/elements.cc)
- [src/objects/embedder-data-array-inl.h](src/objects/embedder-data-array-inl.h)
- [src/objects/embedder-data-array.cc](src/objects/embedder-data-array.cc)
- [src/objects/embedder-data-array.h](src/objects/embedder-data-array.h)
- [src/objects/embedder-data-array.tq](src/objects/embedder-data-array.tq)
- [src/objects/embedder-data-slot-inl.h](src/objects/embedder-data-slot-inl.h)
- [src/objects/embedder-data-slot.h](src/objects/embedder-data-slot.h)
- [src/objects/fixed-array-inl.h](src/objects/fixed-array-inl.h)
- [src/objects/fixed-array.h](src/objects/fixed-array.h)
- [src/sandbox/external-strings-cage.cc](src/sandbox/external-strings-cage.cc)
- [src/sandbox/external-strings-cage.h](src/sandbox/external-strings-cage.h)
- [src/sandbox/sandbox.cc](src/sandbox/sandbox.cc)
- [src/sandbox/sandbox.h](src/sandbox/sandbox.h)
- [src/sandbox/testing.cc](src/sandbox/testing.cc)
- [src/strings/owning-external-string-resource.h](src/strings/owning-external-string-resource.h)
- [src/utils/output-stream.cc](src/utils/output-stream.cc)
- [src/utils/output-stream.h](src/utils/output-stream.h)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [test/benchmarks/cpp/bindings.cc](test/benchmarks/cpp/bindings.cc)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/mjsunit/d8-builtins-not-constructors.js](test/mjsunit/d8-builtins-not-constructors.js)
- [test/mjsunit/harmony/atomics.js](test/mjsunit/harmony/atomics.js)
- [test/mjsunit/regress-432143539.js](test/mjsunit/regress-432143539.js)
- [test/mjsunit/sandbox/regress-435630461.js](test/mjsunit/sandbox/regress-435630461.js)
- [test/mjsunit/sandbox/regress-488927521.js](test/mjsunit/sandbox/regress-488927521.js)
- [test/mjsunit/sandbox/regress-499717570.js](test/mjsunit/sandbox/regress-499717570.js)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)
- [test/unittests/sandbox/sandbox-unittest.cc](test/unittests/sandbox/sandbox-unittest.cc)

</details>



## Purpose and Scope

This page describes how embedders (applications that host V8, such as Chrome or Node.js) interact with the engine through V8's public C++ API. It covers the `v8::Isolate` class, its relationship to `v8::Context`, the value type hierarchy, the handle system, and how embedder data is attached to V8 objects.

For how V8 sets up the initial JavaScript environment inside an Isolate (global object, built-in functions, native context), see [Engine Initialization and Bootstrapping](2.2). For heap organization and garbage collection, see [Memory Management](5). For pointer compression and the sandbox model, see [Pointer Compression and Sandboxing](5.4).

---

## The Public API Layer

V8 exposes a stable C++ API through headers in `include/`. The implementation lives primarily in `src/api/api.cc` [src/api/api.cc:1-150](). The public API is a translation layer between embedder-facing types and V8's internal representation.

| Public Type | Internal Type | Location |
|---|---|---|
| `v8::Isolate` | `i::Isolate` | [src/execution/isolate.h:186-210]() |
| `v8::Context` | `i::NativeContext` | [src/objects/contexts.h:1-50]() |
| `v8::Value`, `v8::Object` | `i::Object`, `i::JSObject` | [src/objects/objects.h:1-100]() |
| `v8::Local<T>` | handle pointer in `i::HandleScopeData` | [src/handles/handles.h:139-150]() |

The `Utils` class (defined in `src/api/api-inl.h`) performs conversions between layers via `Utils::ToLocal()` and `Utils::OpenDirectHandle()` [src/api/api-inl.h:1-100]().

**Public API to Internal Implementation Map**

```mermaid
graph LR
  subgraph "include/ (Public API)"
    vIsolate["v8::Isolate"]
    vContext["v8::Context"]
    vObject["v8::Object"]
    vLocal["v8::Local&lt;T&gt;"]
    vPersistent["v8::Persistent&lt;T&gt;"]
    vTracedRef["v8::TracedReference&lt;T&gt;"]
  end
  subgraph "src/api/ (Bridge)"
    Utils["v8::internal::Utils"]
    apicc["src/api/api.cc"]
  end
  subgraph "src/execution/ and src/objects/ (Internal)"
    iIsolate["i::Isolate"]
    iNativeCtx["i::NativeContext"]
    iJSObject["i::JSObject"]
    iGlobalHandles["i::GlobalHandles"]
    iTracedHandles["i::TracedHandles"]
  end
  vIsolate -- "reinterpret_cast" --> iIsolate
  vContext -- "Utils::OpenDirectHandle" --> iNativeCtx
  vObject -- "Utils::OpenDirectHandle" --> iJSObject
  vPersistent -- "api_internal::GlobalizeReference" --> iGlobalHandles
  vTracedRef -- "internal::GlobalizeTracedReference" --> iTracedHandles
  Utils --> apicc
```

Sources: [src/api/api.cc:1-210](), [include/v8-isolate.h:291-350](), [include/v8-context.h:48-200](), [include/v8-object.h:1-80]()

---

## v8::Isolate

`v8::Isolate` (declared in `include/v8-isolate.h`) is the top-level entry point for an embedded V8 instance. Each `Isolate` is an independent JavaScript VM with its own heap, global state, and execution environment [include/v8-isolate.h:291-300](). Objects cannot be shared between Isolates.

### Key Properties

| Property | Detail |
|---|---|
| Thread safety | At most one thread may be active in an Isolate at a time. Use `v8::Locker` for multi-threaded access [include/v8-locker.h:1-50](). |
| Isolation | Completely separate states; objects from one Isolate must not be used in another. |
| Multiplicity | Multiple Isolates can coexist in a process and run on separate threads in parallel. |
| IsolateGroup | Isolates are partitioned into groups sharing a pointer compression cage and sandbox [include/v8-isolate.h:200-210](). |

### CreateParams

Isolates are created with `v8::Isolate::New(const CreateParams&)` [include/v8-isolate.h:500-510](). `CreateParams` (declared in `include/v8-isolate.h`) configures the VM:

| Field | Type | Purpose |
|---|---|---|
| `array_buffer_allocator` | `ArrayBuffer::Allocator*` | Allocates backing stores for ArrayBuffers [include/v8-array-buffer.h:1-50]() |
| `snapshot_blob` | `const StartupData*` | Startup snapshot for faster initialization [include/v8-snapshot.h:1-30]() |
| `constraints` | `ResourceConstraints` | Heap size limits and stack limits [include/v8-isolate.h:65-171]() |
| `code_event_handler` | `JitCodeEventHandler` | Notified when JIT code is added or removed |
| `external_references` | `const intptr_t*` | Table of external C++ function addresses for serialization |

### Isolate Lifecycle

**v8::Isolate State Machine**

```mermaid
stateDiagram-v2
  [*] --> Created: "Isolate::New(CreateParams)"
  Created --> Entered: "isolate->Enter() or v8::Isolate::Scope"
  Entered --> Created: "isolate->Exit()"
  Created --> Disposed: "isolate->Dispose()"
  Disposed --> [*]
```

Sources: [include/v8-isolate.h:291-900](), [src/execution/isolate.cc:544-556]()

### Internal i::Isolate

The public `v8::Isolate*` is a `reinterpret_cast` of `i::Isolate*`. The internal `i::Isolate` (declared in `src/execution/isolate.h`) owns all per-isolate subsystems [src/execution/isolate.h:186-210]():

| Member | Purpose |
|---|---|
| `Heap heap_` | The V8-managed heap [src/heap/heap.h:1-100]() |
| `GlobalHandles* global_handles_` | Long-lived object references [src/handles/global-handles.h:1-50]() |
| `Bootstrapper* bootstrapper_` | Initial JS environment setup [src/init/bootstrapper.h:1-50]() |
| `CompilationCache* compilation_cache_` | Cache of compiled scripts [src/codegen/compilation-cache.h:1-50]() |
| `StringTable* string_table_` | Interned string table [src/objects/string-table.h:1-50]() |
| `TieringManager* tiering_manager_` | JIT tiering decisions [src/execution/tiering-manager.h:1-50]() |

The `ISOLATE_INIT_LIST` macro in `src/execution/isolate.h` enumerates all per-isolate fields initialized in the constructor [src/execution/isolate.h:491-534]().

### IsolateGroup

`v8::IsolateGroup` (declared in `include/v8-isolate.h`) groups Isolates that share a pointer compression cage and sandbox [include/v8-isolate.h:200-281](). This infrastructure allows memory pooling and shared resources like the `ExternalPointerTable` when sandboxing is enabled [src/sandbox/sandbox.cc:141-166]().

**IsolateGroup and Isolation Boundaries**

```mermaid
graph TD
  subgraph "Process"
    subgraph "IsolateGroup_Default"
      IA1["v8::Isolate_A1"]
      IA2["v8::Isolate_A2"]
      CageA["PtrComprCage / Sandbox (4GB)"]
      IA1 --> CageA
      IA2 --> CageA
    end
    subgraph "IsolateGroup_Custom"
      IB1["v8::Isolate_B1"]
      CageB["PtrComprCage / Sandbox (4GB)"]
      IB1 --> CageB
    end
  end
```

Sources: [include/v8-isolate.h:200-281](), [src/init/isolate-group.h:1-50](), [src/sandbox/sandbox.cc:141-166]()

---

## v8::Context

`v8::Context` (declared in `include/v8-context.h`) is a sandboxed JavaScript execution environment [include/v8-context.h:48-50](). It has its own global object and built-in functions.

### Creating and Entering

`v8::Context::New()` triggers bootstrapping to install built-in objects (`Object`, `Array`, etc.) [include/v8-context.h:115-125](). Embedders enter a context using `v8::Context::Scope`:

[src/api/api.cc:898-920]()

**Context, Isolate, and Embedder Data**

```mermaid
graph TD
  Iso["i::Isolate"]
  Iso --> |"context()"| C1["i::NativeContext"]
  C1 --> |"global_proxy()"| GP1["JSGlobalProxy"]
  C1 --> |"embedder_data()"| ED1["i::EmbedderDataArray"]
  ED1 --> S0["i::EmbedderDataSlot[0]"]
  ED1 --> S1["i::EmbedderDataSlot[1]"]
```

Sources: [include/v8-context.h:48-220](), [src/api/api.cc:898-984](), [src/objects/contexts.h:1-100]()

---

## Value Type Hierarchy

All JavaScript values in the public API derive from `v8::Data`. They are accessed via handles as they reside on the GC heap.

**v8::Data Class Hierarchy**

```mermaid
graph TD
  Data["v8::Data"]
  Data --> Value["v8::Value"]
  Data --> Context["v8::Context"]
  Data --> Template["v8::Template"]
  Value --> Primitive["v8::Primitive"]
  Value --> Object["v8::Object"]
  Primitive --> Boolean["v8::Boolean"]
  Primitive --> Name["v8::Name"]
  Primitive --> Number["v8::Number"]
  Name --> String["v8::String"]
  Name --> Symbol["v8::Symbol"]
  Object --> Array["v8::Array"]
  Object --> Function["v8::Function"]
  Object --> Promise["v8::Promise"]
  Object --> ArrayBuffer["v8::ArrayBuffer"]
```

Sources: [include/v8-value.h:1-100](), [include/v8-primitive.h:27-125](), [include/v8-object.h:1-100]()

---

## Handle System

V8 uses handles to safely reference GC-managed heap objects.

| Handle Type | Header | Lifetime |
|---|---|---|
| `v8::Local<T>` | `v8-local-handle.h` | Within `v8::HandleScope` [include/v8-local-handle.h:1-50]() |
| `v8::Persistent<T>` | `v8-persistent-handle.h` | Until `Reset()` [include/v8-persistent-handle.h:1-50]() |
| `v8::Global<T>` | `v8-persistent-handle.h` | Move-only persistent handle |
| `v8::TracedReference<T>` | `v8-traced-handle.h` | For integration with `v8::CppHeap` [include/v8-traced-handle.h:1-50]() |

### HandleScope

`v8::HandleScope` manages a stack frame of `Local` handles. On destruction, it restores the Isolate's handle state, effectively invalidating all `Local` handles created within its scope [src/api/api.cc:749-831]().

**HandleScope Allocation Sequence**

```mermaid
sequenceDiagram
  participant E as "Embedder"
  participant HS as "v8::HandleScope"
  participant HSD as "i::HandleScopeData"
  E->>HS: "HandleScope scope(isolate)"
  HS->>HSD: "Save prev_next_, prev_limit_"
  E->>HSD: "Local<T> h = ... (allocates slot at next++)"
  E->>HS: "~HandleScope()"
  HS->>HSD: "Restore prev_next_, prev_limit_"
```

Sources: [src/api/api.cc:749-815](), [src/handles/handles.h:1-150]()

---

## Embedder Data and Internal Fields

Embedders can attach C++ data to `v8::Context` and `v8::Object`.

### Context Embedder Data
`v8::Context` provides integer-indexed slots [include/v8-context.h:180-200](). Implementation uses `i::EmbedderDataArray` [src/api/api.cc:951-1005](). These slots can store both `v8::Value` objects and raw pointers, handled via `EmbedderDataSlot` [src/objects/embedder-data-slot.h:1-50]().

### Object Internal Fields
`v8::Object` internal fields are defined on `v8::ObjectTemplate` via `SetInternalFieldCount` [include/v8-template.h:1-100](). These fields are used to store state in C++ objects that wrap V8 objects.

### EmbedderDataSlot
The low-level storage unit `i::EmbedderDataSlot` handles both tagged pointers and sandboxed external pointers [src/objects/embedder-data-slot-inl.h:1-100](). When the V8 Sandbox is enabled, raw pointers are stored as indices into an `ExternalPointerTable` to prevent memory corruption [src/sandbox/sandbox.cc:1-100]().

**EmbedderData Storage Path**

```mermaid
graph TD
  API["Context::SetEmbedderData(index, value)"]
  Bridge["src/api/api.cc"]
  EDA["i::EmbedderDataArray"]
  EDS["i::EmbedderDataSlot"]
  Tagged["Tagged heap pointer"]
  EPT["ExternalPointerTable (Sandboxed)"]
  API --> Bridge
  Bridge --> EDA
  EDA --> EDS
  EDS --> Tagged
  EDS --> EPT
```

Sources: [src/api/api.cc:951-1005](), [src/objects/embedder-data-slot-inl.h:1-100](), [src/objects/embedder-data-slot.h:1-50](), [src/sandbox/sandbox.cc:141-166]()

---

## End-to-End Embedder Lifecycle

**Startup to JavaScript Execution**

```mermaid
sequenceDiagram
  participant E as "Embedder"
  participant V8 as "v8::V8"
  participant Iso as "v8::Isolate"
  participant Ctx as "v8::Context"
  participant Script as "v8::Script"

  E->>V8: "InitializePlatform(platform)"
  E->>V8: "Initialize()"
  E->>Iso: "Isolate::New(params)"
  E->>Ctx: "Context::New(isolate)"
  Note over Ctx: "Bootstrapping environment"
  E->>Script: "Compile(ctx, source)"
  E->>Script: "Run(ctx)"
  E->>Iso: "Dispose()"
```

Sources: [src/api/api.cc:898-920](), [src/execution/isolate.cc:544-600](), [src/api/api.cc:1-210]()

---

# Page: Engine Initialization and Bootstrapping

# Engine Initialization and Bootstrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-callbacks.h](include/v8-callbacks.h)
- [include/v8-isolate.h](include/v8-isolate.h)
- [src/api/api.cc](src/api/api.cc)
- [src/builtins/builtins-definitions.h](src/builtins/builtins-definitions.h)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/codegen/interface-descriptors-inl.h](src/codegen/interface-descriptors-inl.h)
- [src/codegen/interface-descriptors.h](src/codegen/interface-descriptors.h)
- [src/compiler/access-builder.cc](src/compiler/access-builder.cc)
- [src/compiler/access-builder.h](src/compiler/access-builder.h)
- [src/compiler/access-info.cc](src/compiler/access-info.cc)
- [src/compiler/access-info.h](src/compiler/access-info.h)
- [src/compiler/compilation-dependencies.cc](src/compiler/compilation-dependencies.cc)
- [src/compiler/compilation-dependencies.h](src/compiler/compilation-dependencies.h)
- [src/compiler/js-context-specialization.cc](src/compiler/js-context-specialization.cc)
- [src/diagnostics/objects-debug.cc](src/diagnostics/objects-debug.cc)
- [src/diagnostics/objects-printer.cc](src/diagnostics/objects-printer.cc)
- [src/execution/isolate.cc](src/execution/isolate.cc)
- [src/execution/isolate.h](src/execution/isolate.h)
- [src/heap/factory.cc](src/heap/factory.cc)
- [src/heap/factory.h](src/heap/factory.h)
- [src/heap/heap-visitor.h](src/heap/heap-visitor.h)
- [src/heap/setup-heap-internal.cc](src/heap/setup-heap-internal.cc)
- [src/init/bootstrapper.cc](src/init/bootstrapper.cc)
- [src/objects/contexts.cc](src/objects/contexts.cc)
- [src/objects/contexts.h](src/objects/contexts.h)
- [src/objects/contexts.tq](src/objects/contexts.tq)
- [src/objects/dependent-code.cc](src/objects/dependent-code.cc)
- [src/objects/dependent-code.h](src/objects/dependent-code.h)
- [src/objects/js-objects.cc](src/objects/js-objects.cc)
- [src/objects/map-inl.h](src/objects/map-inl.h)
- [src/objects/map.cc](src/objects/map.cc)
- [src/objects/map.h](src/objects/map.h)
- [src/objects/object-list-macros.h](src/objects/object-list-macros.h)
- [src/objects/objects-body-descriptors-inl.h](src/objects/objects-body-descriptors-inl.h)
- [src/objects/property-cell-inl.h](src/objects/property-cell-inl.h)
- [src/objects/property-cell.h](src/objects/property-cell.h)
- [src/roots/roots.h](src/roots/roots.h)
- [src/runtime/runtime-internal.cc](src/runtime/runtime-internal.cc)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/mjsunit/regress-module-export-proto-helper.mjs](test/mjsunit/regress-module-export-proto-helper.mjs)
- [test/mjsunit/regress-module-export-proto.mjs](test/mjsunit/regress-module-export-proto.mjs)
- [test/mjsunit/regress/wasm/regress-498814570.js](test/mjsunit/regress/wasm/regress-498814570.js)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)

</details>



This page describes how V8 constructs a JavaScript execution environment from scratch (or from a snapshot), covering the `Bootstrapper` and `Genesis` classes, how the native context is populated with built-in objects and functions, and how extension scripts are installed. It focuses on the `src/init/bootstrapper.cc` implementation and the context object model.

For the public API used by embedders to create contexts, see [Public API and Isolates](2.1). For the built-in function definitions that are installed during bootstrapping, see [Runtime Functions and Builtins](2.3). For how snapshots are serialized and deserialized, see [Snapshot Serialization](7.3).

---

## Overview

When an embedder calls `v8::Context::New()`, V8 must construct a fully initialized JavaScript environment: a global object, all standard built-in constructors (`Object`, `Array`, `Function`, `Promise`, etc.), their prototypes, and the many internal maps needed for fast property access. This setup is performed by the `Bootstrapper` class and its internal helper class `Genesis`.

The same infrastructure handles two distinct paths:

| Path | When used | Description |
|---|---|---|
| **Snapshot deserialization** | Default in production | A pre-serialized heap blob is loaded; only hooks and embedder-specific parts are patched. |
| **From-scratch construction** | When no snapshot is available | All objects, maps, and built-ins are created imperatively in C++. |

Sources: [src/init/bootstrapper.cc:185-220](), [src/execution/isolate.cc:127-128]()

---

## Core Classes

The bootstrapping process is managed by the `Bootstrapper` class, which lives for the lifetime of an `Isolate`. It utilizes `Genesis` for the heavy lifting of context creation.

**Bootstrapper class diagram:**

```mermaid
classDiagram
    class "Bootstrapper" {
        +Initialize(bool create_heap_objects)
        +InitializeOncePerProcess()
        +TearDown()
        +CreateEnvironment(maybe_global_proxy, global_proxy_template, extensions, context_snapshot_index, ...) NativeContext
        -isolate_ Isolate
        -nesting_ int
        -extensions_cache_ SourceCodeCache
    }

    class "Genesis" {
        +Genesis(isolate, maybe_global_proxy, global_proxy_template, context_snapshot_index, ...)
        +result() NativeContext
        -CreateRoots()
        -CreateEmptyFunction() JSFunction
        -InitializeGlobal(global_object, empty_function)
        -InstallExtensions(isolate, native_context, extensions)
        -HookUpGlobalObject(global_object)
        -HookUpGlobalProxy(global_proxy)
        -isolate_ Isolate
        -native_context_ NativeContext
    }

    class "SourceCodeCache" {
        +Initialize(isolate, create_heap_objects)
        +Lookup(isolate, name, handle) bool
        +Add(isolate, name, shared)
        -cache_ FixedArray
        -type_ Script_Type
    }

    "Bootstrapper" "1" *-- "1" "SourceCodeCache" : "extensions_cache_"
    "Bootstrapper" ..> "Genesis" : "instantiates for environment setup"
```
Sources: [src/init/bootstrapper.h:141-145](), [src/init/bootstrapper.cc:141-145](), [src/init/bootstrapper.cc:183-192](), [src/init/bootstrapper.cc:98-102]()

---

## Initialization Lifecycle

There are two distinct initialization scopes: **process-level** (once per process) and **context-level** (once per `v8::Context::New()` call).

**Initialization sequence diagram:**

```mermaid
sequenceDiagram
    participant "v8::V8" as V8API
    participant "v8::internal::Bootstrapper" as Bootstrapper
    participant "v8::internal::Genesis" as Genesis
    participant "v8::internal::Snapshot" as Snapshot

    Note over Bootstrapper: Process-level (once)
    V8API->>Bootstrapper: "InitializeOncePerProcess()"
    Bootstrapper->>Bootstrapper: "Registers GCExtension, StatisticsExtension, etc."

    Note over V8API: Context-level (per context)
    V8API->>Bootstrapper: "CreateEnvironment(...)"
    Bootstrapper->>Genesis: "new Genesis(...)"

    alt "snapshot_index valid"
        Genesis->>Snapshot: "Snapshot::NewContextFromSnapshot()"
        Snapshot-->>Genesis: "deserialized NativeContext"
        Genesis->>Genesis: "HookUpGlobalObject()"
        Genesis->>Genesis: "HookUpGlobalProxy()"
    else "no snapshot"
        Genesis->>Genesis: "CreateRoots()"
        Genesis->>Genesis: "CreateEmptyFunction()"
        Genesis->>Genesis: "InitializeGlobal()"
    end

    Genesis->>Genesis: "InstallExtensions()"
    Genesis-->>Bootstrapper: "NativeContext result"
```
Sources: [src/init/bootstrapper.cc:161-177](), [src/init/bootstrapper.cc:183-220](), [src/api/api.cc:79-82]()

### Process-Level Registration

`Bootstrapper::InitializeOncePerProcess()` registers built-in V8 extensions using `v8::RegisterExtension()`. These extensions provide low-level access to engine internals (like the GC or performance counters) when requested via flags or embedder configuration.

| Extension class | Registered name | Source |
|---|---|---|
| `GCExtension` | `"gc"` (or `v8_flags.expose_gc_as`) | [src/init/bootstrapper.cc:162-162]() |
| `ExternalizeStringExtension` | `"v8/externalize"` | [src/init/bootstrapper.cc:166-166]() |
| `StatisticsExtension` | `"v8/statistics"` | [src/init/bootstrapper.cc:167-167]() |
| `TriggerFailureExtension` | `"v8/trigger-failure"` | [src/init/bootstrapper.cc:168-168]() |
| `CpuTraceMarkExtension` | `v8_flags.expose_cputracemark_as` | [src/init/bootstrapper.cc:170-171]() |
| `FuzzilliExtension` | `"fuzzilli"` (when `V8_FUZZILLI`) | [src/init/bootstrapper.cc:164-164]() |

---

## The Genesis Class

`Genesis` is a private helper class that performs the actual bootstrapping work. It is constructed inside `Bootstrapper::CreateEnvironment()` and its result (a `NativeContext` handle) is extracted before the `Genesis` object is destroyed.

### From-Scratch Context Setup

When no snapshot is used, `Genesis` builds the entire object graph in a fixed order. This is primarily used during development or when snapshots are disabled.

1.  **CreateRoots**: Initializes fundamental heap objects like the `empty_fixed_array`. [src/init/bootstrapper.cc:99-100]()
2.  **CreateEmptyFunction**: Creates the canonical empty function used as a prototype for other functions.
3.  **InitializeGlobal**: Installs standard built-ins (Array, String, etc.) on the global object.
4.  **InstallExtensions**: Compiles and runs any registered extensions. [src/init/bootstrapper.cc:183-220]()

### Snapshot-Based Context Setup

When a snapshot is provided, `Snapshot::NewContextFromSnapshot()` deserializes a `NativeContext` from the embedded blob. `Genesis` then:

1.  Calls `HookUpGlobalObject()` to transfer properties from the deserialized global into the new one.
2.  Calls `HookUpGlobalProxy()` to connect the global proxy.
3.  Configures embedder-defined global properties from `v8::ObjectTemplate`.

Sources: [src/init/bootstrapper.cc:183-220](), [src/execution/isolate.cc:123-128]()

---

## Native Context and Heap Setup

The `NativeContext` is the top-level container for all built-in objects within one JavaScript realm. During bootstrapping, V8 also initializes the `Heap` with essential roots.

### Read-Only Heap Objects
Before mutable objects are created, V8 sets up `ReadOnlyRoots`. This includes symbols, empty arrays, and fundamental maps that never change.

**Selected Heap Initializers:**

| Function | Role |
|---|---|
| `Heap::CreateReadOnlyHeapObjects()` | Allocates permanent roots in `RO_SPACE`. |
| `Heap::CreateMutableHeapObjects()` | Allocates objects that can change but are required for bootstrapping. |
| `SetupIsolateDelegate::SetupHeapInternal()` | Orchestrates the transition from RO to mutable heap setup. |

Sources: [src/execution/isolate.cc:77-81](), [src/heap/factory.cc:163-166]()

### Built-in Function Installation
`Genesis::InitializeGlobal()` installs built-in constructors and functions. SFIs (SharedFunctionInfos) for built-ins are created using the `Builtin` enum.

| Helper function | Role |
|---|---|
| `Factory::NewSharedFunctionInfoForBuiltin()` | Internal factory call for builtin SFIs. |
| `Factory::CodeBuilder::BuildInternal()` | Generates the `InstructionStream` for the builtin. |

Sources: [src/heap/factory.cc:129-152](), [src/builtins/builtins-definitions.h:64-78]()

---

## Extension System

V8 supports user-defined extensions that are automatically compiled and injected into every new context.

The `SourceCodeCache` (`extensions_cache_` in `Bootstrapper`) stores name→`SharedFunctionInfo` pairs so that extension source text is only compiled once per isolate and reused across contexts.

| Method | Description |
|---|---|
| `SourceCodeCache::Lookup()` | Checks if an extension is already compiled. |
| `SourceCodeCache::Add()` | Caches a newly compiled extension `SharedFunctionInfo`. |
| `Bootstrapper::Initialize()` | Sets up the extensions cache. |

Sources: [src/init/bootstrapper.cc:107-119](), [src/init/bootstrapper.cc:121-139](), [src/init/bootstrapper.cc:146-148]()

---

## Memory and Isolate Groups

Bootstrapping is also tied to the initialization of the `IsolateGroup`. The group defines the memory cage (for pointer compression) and the `ReadOnlyHeap` shared by all isolates in that group.

```mermaid
graph TD
    subgraph IsolateGroupSpace ["IsolateGroup (Pointer Cage)"]
        IG["v8::internal::IsolateGroup"]
        ROH["v8::internal::ReadOnlyHeap"]
        MP["v8::internal::MemoryAllocator"]
    end
    
    IG -->|owns| ROH
    IG -->|manages| MP
    Isolate1["v8::internal::Isolate (Context A)"] -.->|belongs to| IG
    Isolate2["v8::internal::Isolate (Context B)"] -.->|belongs to| IG
    
    ContextA["v8::internal::NativeContext"] -->|references| ROH
    ContextB["v8::internal::NativeContext"] -->|references| ROH
```
Sources: [src/execution/isolate.cc:43-48](), [src/heap/factory.cc:106-111]()

---

## Key File Reference

| File | Role |
|---|---|
| `src/init/bootstrapper.cc` | Main implementation of `Bootstrapper` and `Genesis`. |
| `src/init/bootstrapper.h` | Declarations for bootstrapping classes and extension caching. |
| `src/execution/isolate.cc` | Management of `Isolate` lifecycle and context initialization triggers. |
| `src/heap/factory.cc` | Allocation logic for fundamental objects used during bootstrapping. |
| `src/builtins/builtins-definitions.h` | Definitions of all built-in functions installed during bootstrapping. |
| `src/objects/js-objects.cc` | Logic for creating the global proxy and global object. |

---

# Page: Runtime Functions and Builtins

# Runtime Functions and Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/baseline/baseline-batch-compiler.cc](src/baseline/baseline-batch-compiler.cc)
- [src/builtins/array-to-sorted.tq](src/builtins/array-to-sorted.tq)
- [src/builtins/array.tq](src/builtins/array.tq)
- [src/builtins/builtins-definitions.h](src/builtins/builtins-definitions.h)
- [src/builtins/builtins-inl.h](src/builtins/builtins-inl.h)
- [src/builtins/builtins-internal-gen.cc](src/builtins/builtins-internal-gen.cc)
- [src/builtins/builtins.cc](src/builtins/builtins.cc)
- [src/builtins/builtins.h](src/builtins/builtins.h)
- [src/builtins/wasm-interpreter-wrappers.tq](src/builtins/wasm-interpreter-wrappers.tq)
- [src/codegen/interface-descriptors-inl.h](src/codegen/interface-descriptors-inl.h)
- [src/codegen/interface-descriptors.h](src/codegen/interface-descriptors.h)
- [src/codegen/optimized-compilation-info.h](src/codegen/optimized-compilation-info.h)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc](src/compiler-dispatcher/optimizing-compile-dispatcher.cc)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.h](src/compiler-dispatcher/optimizing-compile-dispatcher.h)
- [src/compiler/access-builder.cc](src/compiler/access-builder.cc)
- [src/compiler/access-builder.h](src/compiler/access-builder.h)
- [src/compiler/code-assembler.cc](src/compiler/code-assembler.cc)
- [src/compiler/code-assembler.h](src/compiler/code-assembler.h)
- [src/compiler/js-call-reducer.cc](src/compiler/js-call-reducer.cc)
- [src/compiler/js-call-reducer.h](src/compiler/js-call-reducer.h)
- [src/compiler/raw-machine-assembler.cc](src/compiler/raw-machine-assembler.cc)
- [src/compiler/raw-machine-assembler.h](src/compiler/raw-machine-assembler.h)
- [src/debug/debug-evaluate.cc](src/debug/debug-evaluate.cc)
- [src/diagnostics/objects-debug.cc](src/diagnostics/objects-debug.cc)
- [src/diagnostics/objects-printer.cc](src/diagnostics/objects-printer.cc)
- [src/heap/factory.cc](src/heap/factory.cc)
- [src/heap/factory.h](src/heap/factory.h)
- [src/heap/heap-visitor.h](src/heap/heap-visitor.h)
- [src/heap/setup-heap-internal.cc](src/heap/setup-heap-internal.cc)
- [src/init/bootstrapper.cc](src/init/bootstrapper.cc)
- [src/interpreter/interpreter-assembler.cc](src/interpreter/interpreter-assembler.cc)
- [src/interpreter/interpreter-assembler.h](src/interpreter/interpreter-assembler.h)
- [src/interpreter/interpreter.cc](src/interpreter/interpreter.cc)
- [src/objects/js-array.h](src/objects/js-array.h)
- [src/objects/js-objects.cc](src/objects/js-objects.cc)
- [src/objects/map-inl.h](src/objects/map-inl.h)
- [src/objects/map.cc](src/objects/map.cc)
- [src/objects/map.h](src/objects/map.h)
- [src/objects/object-list-macros.h](src/objects/object-list-macros.h)
- [src/objects/objects-body-descriptors-inl.h](src/objects/objects-body-descriptors-inl.h)
- [src/roots/roots.h](src/roots/roots.h)
- [test/cctest/test-usecounters.cc](test/cctest/test-usecounters.cc)
- [test/cctest/torque/test-torque.cc](test/cctest/torque/test-torque.cc)
- [test/mjsunit/array-sort-inline.js](test/mjsunit/array-sort-inline.js)
- [test/mjsunit/array-sort-stability.js](test/mjsunit/array-sort-stability.js)
- [test/mjsunit/compiler/efficiency-mode-limits-tiering.js](test/mjsunit/compiler/efficiency-mode-limits-tiering.js)
- [test/mjsunit/compiler/string-charAt.js](test/mjsunit/compiler/string-charAt.js)
- [test/mjsunit/regress/regress-502439789.js](test/mjsunit/regress/regress-502439789.js)
- [test/mjsunit/tools/tickprocessor-test-large.log](test/mjsunit/tools/tickprocessor-test-large.log)
- [test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc](test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc)
- [test/unittests/parser/parsing-unittest.cc](test/unittests/parser/parsing-unittest.cc)
- [third_party/v8/builtins/array-sort.tq](third_party/v8/builtins/array-sort.tq)

</details>



## Purpose and Scope

This page describes V8's **builtins system** and **runtime functions**, which provide fundamental operations required by JavaScript execution. Builtins are pre-compiled, highly-optimized code fragments that implement core JavaScript functionality (e.g., `Array.prototype.push`, constructor stubs, IC handlers). Runtime functions are C++ functions callable from generated code for operations that are too complex or infrequently used to justify inline code generation, bridging the gap between high-level JavaScript and the engine's C++ core.

For information about the Code Stub Assembler (CSA), a framework for writing Turbofan-based builtins, see [Code Stub Assembler and Low-Level Code Generation](#2.3.1). For information about the bootstrapping process that installs builtins into contexts, see [Engine Initialization and Bootstrapping](#2.2).

**Sources:** [src/builtins/builtins-definitions.h:1-52](), [src/builtins/builtins.h:1-50]()

---

## Builtins System Overview

Builtins are pre-compiled code fragments stored in the V8 isolate that implement:
- JavaScript built-in functions (e.g., `Array.prototype.push`, `Object.keys`)
- Internal operations (constructor stubs, call/apply trampolines)
- Inline cache (IC) handlers for property access [src/builtins/builtins-definitions.h:96-107]()
- Entry/exit stubs for various frame types
- Deoptimization entry points [src/builtins/builtins-definitions.h:65-68]()
- Bytecode handlers for the Ignition interpreter [src/builtins/builtins-definitions.h:39-40]()

### Core Classes and Data Structures

The builtins system centers around several key components:

- **`Builtins` class** [src/builtins/builtins.h:126-400](): Manages all builtin `Code` objects, providing accessors like `code(Builtin)`, `code_handle(Builtin)`, and `name(Builtin)`.
- **`Builtin` enum** [src/builtins/builtins.h:55-69](): Strongly-typed identifiers for each builtin (e.g., `Builtin::kArrayPrototypePush`).
- **`IsolateData`**: Contains the `builtin_entry_table_`, an array of entry point addresses for fast root-relative access.
- **`Factory::CodeBuilder`** [src/heap/factory.cc:106-128](): Used during initialization to build and register new `Code` objects for builtins.

### Builtin Invocation Logic

The following diagram illustrates how different types of code entities interact with the builtins system:

**Title: Builtin Invocation and Linkage Map**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        JS["JavaScript Source"]
        Ignition["Ignition Bytecode Handler<br/>(BCH)"]
        TF["Turbofan/Turboshaft Code"]
        CPP["C++ Implementation<br/>(BUILTIN macro)"]
    end

    subgraph "BuiltinRegistry (Builtins class)"
        BT["Isolate::builtin_table_<br/>(Array of Code objects)"]
        ET["IsolateData::builtin_entry_table_<br/>(Array of Addresses)"]
    end

    subgraph "LinkageTypes"
        TFJ["TFJ: JS Linkage<br/>(Callable as JS Function)"]
        TFC["TFC: CodeStub Linkage<br/>(Custom Descriptor)"]
        CPP_Link["CPP: Builtin Exit Frame<br/>(C++ Entry)"]
    end

    JS --> |"Direct Call"| TFJ
    Ignition --> |"Tail Call"| TFC
    TF --> |"CallBuiltin"| ET
    CPP_Link --> |"Adaptor"| CPP
    
    TFJ --> BT
    TFC --> BT
    ET --> BT
```

**Sources:** [src/builtins/builtins.h:126-270](), [src/builtins/builtins-definitions.h:1-80](), [src/heap/factory.cc:173-185]()

---

## Builtin Kinds and Classifications

V8 defines several builtin kinds, each with different calling conventions and implementation strategies:

| Kind | Full Name | Description | Entry Mechanism |
|------|-----------|-------------|-----------------|
| **CPP** | C++ Builtin | Implemented in C++, entered via `BUILTIN_EXIT` frame | Via adaptor stub [src/builtins/builtins-definitions.h:29-30]() |
| **TFJ** | Turbofan JS | Turbofan with JS linkage, callable as Javascript function | Direct call with JS calling convention [src/builtins/builtins-definitions.h:31-32]() |
| **TFS** | Turbofan Stub | Turbofan with CodeStub linkage | Internal calls, no frame setup [src/builtins/builtins-definitions.h:33-34]() |
| **TFC** | Turbofan CodeStub | Turbofan with CodeStub linkage and custom descriptor | Via descriptor-specified registers [src/builtins/builtins-definitions.h:35-36]() |
| **TFH** | Handlers | Handlers in Turbofan, with CodeStub linkage | From IC dispatch [src/builtins/builtins-definitions.h:37-38]() |
| **BCH** | Bytecode Handler | Bytecode Handlers, with bytecode dispatch linkage | From interpreter dispatch table [src/builtins/builtins-definitions.h:39-40]() |
| **ASM** | Assembly | Platform-dependent assembly | Architecture-specific convention [src/builtins/builtins-definitions.h:41-42]() |

### Builtin Definition Structure

Builtins are defined in [src/builtins/builtins-definitions.h:64-150]() using macro-based declarations.

**Builtin Tiers:** Builtins are split into tiers (Tier 0 and Tier 1). Tier 0 builtins (e.g., `RecordWriteSaveFP`, `DeoptimizationEntry_Eager`) are guaranteed to be close to the root register for efficient access [src/builtins/builtins-definitions.h:53-78]().

**Sources:** [src/builtins/builtins-definitions.h:29-78]()

---

## Runtime Functions Overview

Runtime functions are C++ functions that implement complex or infrequent operations that are too expensive to inline into generated code. They bridge JavaScript execution to the engine's C++ core.

### Runtime Function Implementation

Runtime functions are implemented using macros that provide an `Isolate*` and `Arguments args`. For example, `JSReceiver::HasProperty` or `JSReceiver::GetOwnPropertyDescriptor` may be called during runtime property lookups [src/objects/js-objects.cc:102-168]().

### Runtime Call Mechanism

The transition from generated code to a C++ runtime function is managed by specialized builtins that set up a `StackFrame::EXIT` frame.

**Title: Runtime Function Bridge (JS to C++)**
```mermaid
graph TD
    subgraph "GeneratedCodeSpace"
        CallSite["CallRuntime(Runtime::kCompileLazy)"]
    end

    subgraph "BuiltinBridge"
        CEntry["Builtin::kCEntry_Return1_ArgvOnStack"]
        ExitFrame["StackFrame::EXIT<br/>(Setup by CEntry)"]
    end

    subgraph "RuntimeImplementationSpace"
        RT_Table["Runtime::FunctionTable<br/>(Metadata Lookup)"]
        RT_Func["Runtime_CompileLazy<br/>(C++ Implementation)"]
    end

    CallSite --> CEntry
    CEntry --> ExitFrame
    ExitFrame --> RT_Table
    RT_Table --> RT_Func
```

**Sources:** [src/objects/js-objects.cc:102-147](), [src/diagnostics/objects-printer.cc:133-159]()

---

## Builtin Code Generation

Builtins are generated using various backends:

### 1. Code Stub Assembler (CSA)
Used for high-performance builtins like `Array.prototype` methods. CSA provides a portable assembly-like interface that generates Turbofan IR. For details, see [Code Stub Assembler and Low-Level Code Generation](#2.3.1).

### 2. Torque
A domain-specific language that generates CSA code. Torque provides type safety and simplifies the definition of complex builtins. Torque files (e.g., `array.tq`, `builtins-promise.h`) define macros and builtins translated to C++ [src/compiler/js-call-reducer.cc:12-13]().

### 3. Turboshaft
The next-generation compiler backend. Some builtins are now defined using Turboshaft Assembler (e.g., `TFJ_TSA`, `TFC_TSA`, `BCH_TSA`) [src/builtins/builtins-definitions.h:44-52]().

### 4. Platform-Specific Assembly
Low-level builtins like `DeoptimizationEntry` or `RecordWrite` are implemented in architecture-specific assembly using the `MacroAssembler` [src/builtins/builtins-definitions.h:64-74]().

**Sources:** [src/builtins/builtins-definitions.h:44-52](), [src/compiler/js-call-reducer.cc:12-13]()

---

## Inline Cache (IC) Handlers

A significant portion of V8's builtins are dedicated to **Inline Cache handlers**. These are specialized `TFH` (Turbofan Handler) builtins that implement fast paths for property loads and stores.

- **LoadIC Handlers:** Generated for various property locations (InObject, OutOfObject) and representations (Double, NonDouble) [src/builtins/builtins-definitions.h:80-107]().
- **Baseline Handlers:** Specialized handlers for the Sparkplug baseline compiler (e.g., `LoadIC...Baseline`) [src/builtins/builtins-definitions.h:109-114]().

**Sources:** [src/builtins/builtins-definitions.h:80-114]()

---

## Related Child Pages
- [Code Stub Assembler and Low-Level Code Generation](#2.3.1) — Describe the CodeStubAssembler used for generating optimized machine code for built-in functions, including how it handles tagged values, memory accesses, and calls to runtime functions via ExternalReference.

---

# Page: Code Stub Assembler and Low-Level Code Generation

# Code Stub Assembler and Low-Level Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/baseline/baseline-batch-compiler.cc](src/baseline/baseline-batch-compiler.cc)
- [src/builtins/array-join.tq](src/builtins/array-join.tq)
- [src/builtins/base.tq](src/builtins/base.tq)
- [src/builtins/builtins-ic-gen.cc](src/builtins/builtins-ic-gen.cc)
- [src/builtins/builtins-internal-gen.cc](src/builtins/builtins-internal-gen.cc)
- [src/builtins/builtins-object-gen.cc](src/builtins/builtins-object-gen.cc)
- [src/builtins/cast.tq](src/builtins/cast.tq)
- [src/codegen/code-stub-assembler.cc](src/codegen/code-stub-assembler.cc)
- [src/codegen/code-stub-assembler.h](src/codegen/code-stub-assembler.h)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.cc](src/compiler-dispatcher/optimizing-compile-dispatcher.cc)
- [src/compiler-dispatcher/optimizing-compile-dispatcher.h](src/compiler-dispatcher/optimizing-compile-dispatcher.h)
- [src/compiler/code-assembler.cc](src/compiler/code-assembler.cc)
- [src/compiler/code-assembler.h](src/compiler/code-assembler.h)
- [src/compiler/js-type-hint-lowering.cc](src/compiler/js-type-hint-lowering.cc)
- [src/compiler/raw-machine-assembler.cc](src/compiler/raw-machine-assembler.cc)
- [src/compiler/raw-machine-assembler.h](src/compiler/raw-machine-assembler.h)
- [src/ic/accessor-assembler.cc](src/ic/accessor-assembler.cc)
- [src/ic/accessor-assembler.h](src/ic/accessor-assembler.h)
- [src/ic/handler-configuration-inl.h](src/ic/handler-configuration-inl.h)
- [src/ic/handler-configuration.cc](src/ic/handler-configuration.cc)
- [src/ic/handler-configuration.h](src/ic/handler-configuration.h)
- [src/ic/ic.cc](src/ic/ic.cc)
- [src/ic/ic.h](src/ic/ic.h)
- [src/interpreter/interpreter-assembler.cc](src/interpreter/interpreter-assembler.cc)
- [src/interpreter/interpreter-assembler.h](src/interpreter/interpreter-assembler.h)
- [src/interpreter/interpreter.cc](src/interpreter/interpreter.cc)
- [src/objects/feedback-vector-inl.h](src/objects/feedback-vector-inl.h)
- [src/objects/feedback-vector.cc](src/objects/feedback-vector.cc)
- [src/objects/feedback-vector.h](src/objects/feedback-vector.h)
- [src/objects/js-array.tq](src/objects/js-array.tq)
- [test/js-perf-test/Array/run.js](test/js-perf-test/Array/run.js)
- [test/mjsunit/array-concat-to-holey-double.js](test/mjsunit/array-concat-to-holey-double.js)
- [test/mjsunit/array-natives-elements.js](test/mjsunit/array-natives-elements.js)
- [test/mjsunit/array-tostring-stack-overflow.js](test/mjsunit/array-tostring-stack-overflow.js)
- [test/mjsunit/baseline/loadic-transition-elements.js](test/mjsunit/baseline/loadic-transition-elements.js)
- [test/mjsunit/compiler/efficiency-mode-limits-tiering.js](test/mjsunit/compiler/efficiency-mode-limits-tiering.js)
- [test/mjsunit/equals-feedback.js](test/mjsunit/equals-feedback.js)
- [test/mjsunit/loadic-transition-elements.js](test/mjsunit/loadic-transition-elements.js)
- [test/mjsunit/sandbox/regress/regress-501115746.js](test/mjsunit/sandbox/regress/regress-501115746.js)
- [test/mjsunit/undefined-double.js](test/mjsunit/undefined-double.js)
- [test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc](test/unittests/compiler-dispatcher/optimizing-compile-dispatcher-unittest.cc)
- [tools/torque/format-torque.py](tools/torque/format-torque.py)

</details>



## Purpose and Scope

This page describes the **Code Stub Assembler (CSA)**, V8's portable, type-safe layer for generating optimized machine code for built-in functions. The CSA sits between the high-level `compiler::CodeAssembler` and architecture-specific `MacroAssembler` implementations. It provides JavaScript-specific abstractions such as tagged value manipulation, heap object access, write barriers, and calls to runtime functions via `ExternalReference`.

This page focuses on CSA as a code generation tool. For the broader context:
- For how builtins are defined and registered, see [Runtime Functions and Builtins](2.3).
- For how architecture-specific `MacroAssembler` backends work, see [MacroAssembler Implementations](4.2).

---

## Architecture Overview

The CSA is positioned in V8’s code generation stack as a JavaScript-specialized layer built on top of the generic compiler infrastructure. It is the principal interface for writing efficient builtins that manipulate JavaScript objects and values without the overhead of C++ runtime calls when possible.

**CSA Positioning in the Compilation Pipeline**
```mermaid
graph TD
    A["Torque (.tq files)\nsrc/builtins/base.tq"] --> B["CodeStubAssembler\nsrc/codegen/code-stub-assembler.h"]
    C["TF_BUILTIN macros\nsrc/builtins/builtins-*-gen.cc"] --> B
    B --> D["compiler::CodeAssembler\nsrc/compiler/code-assembler.h"]
    D --> E["compiler::RawMachineAssembler\nsrc/compiler/raw-machine-assembler.h"]
    E --> F["Turbofan Graph + Instruction Selection"]
    F --> G["MacroAssembler\nsrc/codegen/macro-assembler.h"]
    G --> H["Architecture-specific Machine Code"]
```

Sources: [src/codegen/code-stub-assembler.h:70-72](), [src/compiler/code-assembler.h:185-198]()

---

## The `CodeStubAssembler` Class

Declared in [src/codegen/code-stub-assembler.h:70-72](), `CodeStubAssembler` inherits from two bases:

```cpp
class V8_EXPORT_PRIVATE CodeStubAssembler
    : public compiler::CodeAssembler,
      public TorqueGeneratedExportedMacrosAssembler {
  // ...
};
```

- **`compiler::CodeAssembler`**: Provides generic graph-building primitives like `Load`, `Store`, `Call`, and `Branch` [src/compiler/code-assembler.h:209-230]().
- **`TorqueGeneratedExportedMacrosAssembler`**: A Torque-generated class providing type-safe macro helpers integrated with CSA [src/codegen/code-stub-assembler.h:72]().

The constructor [src/codegen/code-stub-assembler.cc:79-85]() initializes the assembler state. In debug mode, it supports a `v8_flags.csa_trap_on_node` flag to trigger a breakpoint at a specific IR node ID via `HandleBreakOnNode` [src/codegen/code-stub-assembler.cc:87-110]().

### Key Capabilities

CSA provides a rich set of methods specialized for JavaScript code generation:

| Feature | Example Methods |
| :--- | :--- |
| **Tagged value checks** | `TaggedIsSmi`, `TaggedIsNotSmi`, `TaggedIsPositiveSmi` [src/codegen/code-stub-assembler.h:168-183]() |
| **Memory Access** | `LoadObjectField`, `StoreObjectField`, `LoadFeedbackVectorSlot` [src/codegen/code-stub-assembler.cc:192-205]() |
| **Type Conversion** | `SmiUntag`, `SmiTag`, `BitcastTaggedToWord`, `ParameterToIntPtr` [src/codegen/code-stub-assembler.h:97-108]() |
| **Control Flow** | `Branch`, `GotoIf`, `Return`, `TailCallRuntime` [src/codegen/code-stub-assembler.cc:145-190]() |
| **Assertions** | `Check`, `Dcheck`, `FailAssert` [src/codegen/code-stub-assembler.cc:112-167]() |

Sources: [src/codegen/code-stub-assembler.h:70-210](), [src/codegen/code-stub-assembler.cc:79-205]()

---

## The `TNode<T>` Type System

CSA ensures type safety using C++ templated wrappers named `TNode<T>`, representing nodes of a certain type in the underlying compiler graph. This system helps catch type errors at compile time.

**CSA Type Hierarchy Mapping**
```mermaid
graph TD
    MaybeObj["TNode<MaybeObject>"]
    Object["TNode<Object>"]
    Smi["TNode<Smi>"]
    HeapObj["TNode<HeapObject>"]
    JSRecv["TNode<JSReceiver>"]
    JSObj["TNode<JSObject>"]
    String["TNode<String>"]
    Int32["TNode<Int32T>"]
    IntPtr["TNode<IntPtrT>"]
    Bool["TNode<BoolT>"]

    MaybeObj --> Object
    Object --> Smi
    Object --> HeapObj
    HeapObj --> JSRecv
    JSRecv --> JSObj
    HeapObj --> String
```

These are aligned with Torque type declarations in [src/builtins/base.tq:37-134]():
- `type Tagged generates 'TNode<MaybeObject>'` [src/builtins/base.tq:37]()
- `type Smi extends StrongTagged generates 'TNode<Smi>'` [src/builtins/base.tq:40]()
- `type int32 generates 'TNode<Int32T>'` [src/builtins/base.tq:111]()

Sources: [src/codegen/tnode.h:1-100](), [src/builtins/base.tq:37-139]()

---

## Memory Access and Write Barriers

### Object Field Access
CSA offers type-safe memory loads and stores based on object offsets. For example, loading elements from a `JSObject` uses `LoadObjectField` with the constant `JSObject::kElementsOffset` [src/builtins/builtins-internal-gen.cc:41]().

### Write Barriers
Storing heap pointers requires write barriers for GC correctness. CSA allows fine-grained control:
- `StoreObjectField`: Standard store with write barrier.
- `StoreObjectFieldNoWriteBarrier`: Used for Smis or during object initialization.
- `SKIP_WRITE_BARRIER`: An explicit flag used in methods like `StoreFeedbackVectorSlot` when the value is known to be a Smi [src/codegen/code-stub-assembler.cc:203-204]().

**Write Barrier Logic in CSA**
```mermaid
flowchart TD
    Store["StoreObjectField(object, offset, value)"]
    IsMarking["IsMarking() / IsMinorMarking()"]
    NeedsBarrier["Value is HeapObject && Object is OldSpace"]
    SlowPath["Call WriteBarrier builtin / C++"]
    FastPath["Direct Memory Store"]

    Store --> IsMarking
    IsMarking -- "Yes" --> NeedsBarrier
    NeedsBarrier -- "Yes" --> SlowPath
    NeedsBarrier -- "No" --> FastPath
    IsMarking -- "No" --> FastPath
```

Sources: [src/builtins/builtins-internal-gen.cc:121-160](), [src/codegen/code-stub-assembler.cc:192-205]()

---

## ExternalReference: Calling C++ from CSA

`ExternalReference` encapsulates raw addresses of runtime C++ functions or Isolate-specific data that CSA-generated code can call or read.

### Key References
References are defined via macros and used in builtins:
- `debug_break_at_entry_function`: Used in the `DebugBreakTrampoline` [src/builtins/builtins-internal-gen.cc:98]().
- `isolate_address`: Address of the current `Isolate` [src/builtins/builtins-internal-gen.cc:100]().
- `heap_is_marking_flag_address`: Flag indicating if the GC is currently marking [src/builtins/builtins-internal-gen.cc:127-128]().

### Isolate Field Access
CSA uses `IsolateField` to access fields within the `IsolateData` structure efficiently [src/builtins/builtins-internal-gen.cc:149]().

**ExternalReference Resolution**
```mermaid
flowchart LR
    CSA["CodeStubAssembler::ExternalConstant"]
    ExtRef["ExternalReference::address()"]
    IsolateField["IsolateField(IsolateFieldId)"]
    RawAddr["Raw Machine Address"]

    CSA --> ExtRef
    ExtRef -- "Is IsolateField" --> IsolateField
    ExtRef -- "Is Raw" --> RawAddr
```

Sources: [src/builtins/builtins-internal-gen.cc:97-152](), [src/codegen/code-stub-assembler.h:70-210]()

---

## Control Flow and Labels

CSA uses `Label` objects to manage control flow. Labels can be `kDeferred`, signaling to the compiler that the path is unlikely (cold), which optimizes instruction placement [src/codegen/code-stub-assembler.cc:150]().

### Control Flow Primitives
- `BIND(&label)`: Marks the target for jumps [src/codegen/code-stub-assembler.cc:158]().
- `Goto(&label)`: Unconditional jump [src/codegen/code-stub-assembler.cc:182]().
- `Branch(condition, &true_label, &false_label)`: Conditional branch [src/codegen/code-stub-assembler.cc:175]().
- `GotoIf(condition, &label)`: Jump if true [src/codegen/code-stub-assembler.h:168]().

### TVARIABLE
Since CSA generates a SSA (Static Single Assignment) graph via the `RawMachineAssembler` [src/compiler/code-assembler.cc:67-71](), mutable variables are handled via `TVariable<T>`. Assigning to a `TVariable` across different blocks results in the insertion of Phi nodes in the resulting graph.

Sources: [src/codegen/code-stub-assembler.cc:145-190](), [src/compiler/code-assembler.h:188-192](), [src/compiler/code-assembler.cc:67-80]()

---

## Implementation of Builtins

Builtins are often implemented using the `TF_BUILTIN` macro, which provides a `CodeStubAssembler` instance.

**Example: GrowFastDoubleElements** [src/builtins/builtins-internal-gen.cc:48-61]()
1. **Parameters**: Loads `object` and `key` from the `Descriptor` [src/builtins/builtins-internal-gen.cc:49-50]().
2. **Fast Path**: Attempts to grow the elements capacity inline using `TryGrowElementsCapacity` [src/builtins/builtins-internal-gen.cc:54-55]().
3. **Slow Path**: If the fast path fails (e.g., requires complex allocation), it jumps to a `runtime` label which performs a `TailCallRuntime` to `Runtime::kGrowArrayElements` [src/builtins/builtins-internal-gen.cc:59-60]().

Sources: [src/builtins/builtins-internal-gen.cc:48-61](), [src/codegen/code-stub-assembler.h:59-60]()

---

## Debugging and Assertions

CSA provides `Check` and `Dcheck` for runtime verification.
- `Check`: Always active in debug builds [src/codegen/code-stub-assembler.cc:145-167]().
- `Dcheck`: Active only if `v8_flags.debug_code` is enabled [src/codegen/code-stub-assembler.cc:112-132]().

If a check fails, CSA calls `FailAssert`, which gathers a source position stack and aborts execution [src/codegen/code-stub-assembler.cc:163]().

Sources: [src/codegen/code-stub-assembler.cc:112-167]()

---

# Page: JavaScript Object Model

# JavaScript Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-function-callback.h](include/v8-function-callback.h)
- [src/api/api-arguments-inl.h](src/api/api-arguments-inl.h)
- [src/api/api-arguments.h](src/api/api-arguments.h)
- [src/base/DEPS](src/base/DEPS)
- [src/base/algorithm.h](src/base/algorithm.h)
- [src/base/bits.h](src/base/bits.h)
- [src/base/memcopy.h](src/base/memcopy.h)
- [src/builtins/array-join.tq](src/builtins/array-join.tq)
- [src/builtins/base.tq](src/builtins/base.tq)
- [src/builtins/builtins-api.cc](src/builtins/builtins-api.cc)
- [src/builtins/builtins-definitions.h](src/builtins/builtins-definitions.h)
- [src/builtins/builtins-ic-gen.cc](src/builtins/builtins-ic-gen.cc)
- [src/builtins/builtins-object-gen.cc](src/builtins/builtins-object-gen.cc)
- [src/builtins/cast.tq](src/builtins/cast.tq)
- [src/codegen/code-stub-assembler.cc](src/codegen/code-stub-assembler.cc)
- [src/codegen/code-stub-assembler.h](src/codegen/code-stub-assembler.h)
- [src/codegen/interface-descriptors-inl.h](src/codegen/interface-descriptors-inl.h)
- [src/codegen/interface-descriptors.h](src/codegen/interface-descriptors.h)
- [src/compiler/access-builder.cc](src/compiler/access-builder.cc)
- [src/compiler/access-builder.h](src/compiler/access-builder.h)
- [src/compiler/js-type-hint-lowering.cc](src/compiler/js-type-hint-lowering.cc)
- [src/compiler/turboshaft/int64-lowering-reducer.h](src/compiler/turboshaft/int64-lowering-reducer.h)
- [src/compiler/turboshaft/load-store-simplification-reducer.h](src/compiler/turboshaft/load-store-simplification-reducer.h)
- [src/debug/debug-frames.cc](src/debug/debug-frames.cc)
- [src/debug/debug-stack-trace-iterator.cc](src/debug/debug-stack-trace-iterator.cc)
- [src/diagnostics/objects-debug.cc](src/diagnostics/objects-debug.cc)
- [src/diagnostics/objects-printer.cc](src/diagnostics/objects-printer.cc)
- [src/heap/factory.cc](src/heap/factory.cc)
- [src/heap/factory.h](src/heap/factory.h)
- [src/heap/heap-visitor.h](src/heap/heap-visitor.h)
- [src/heap/setup-heap-internal.cc](src/heap/setup-heap-internal.cc)
- [src/ic/accessor-assembler.cc](src/ic/accessor-assembler.cc)
- [src/ic/accessor-assembler.h](src/ic/accessor-assembler.h)
- [src/ic/handler-configuration-inl.h](src/ic/handler-configuration-inl.h)
- [src/ic/handler-configuration.cc](src/ic/handler-configuration.cc)
- [src/ic/handler-configuration.h](src/ic/handler-configuration.h)
- [src/ic/ic.cc](src/ic/ic.cc)
- [src/ic/ic.h](src/ic/ic.h)
- [src/init/bootstrapper.cc](src/init/bootstrapper.cc)
- [src/objects/feedback-vector-inl.h](src/objects/feedback-vector-inl.h)
- [src/objects/feedback-vector.cc](src/objects/feedback-vector.cc)
- [src/objects/feedback-vector.h](src/objects/feedback-vector.h)
- [src/objects/hash-table-inl.h](src/objects/hash-table-inl.h)
- [src/objects/hash-table.h](src/objects/hash-table.h)
- [src/objects/heap-object.h](src/objects/heap-object.h)
- [src/objects/js-array.tq](src/objects/js-array.tq)
- [src/objects/js-objects-inl.h](src/objects/js-objects-inl.h)
- [src/objects/js-objects.cc](src/objects/js-objects.cc)
- [src/objects/js-objects.h](src/objects/js-objects.h)
- [src/objects/keys.cc](src/objects/keys.cc)
- [src/objects/lookup-inl.h](src/objects/lookup-inl.h)
- [src/objects/lookup.cc](src/objects/lookup.cc)
- [src/objects/lookup.h](src/objects/lookup.h)
- [src/objects/map-inl.h](src/objects/map-inl.h)
- [src/objects/map.cc](src/objects/map.cc)
- [src/objects/map.h](src/objects/map.h)
- [src/objects/object-list-macros.h](src/objects/object-list-macros.h)
- [src/objects/objects-body-descriptors-inl.h](src/objects/objects-body-descriptors-inl.h)
- [src/objects/objects-inl.h](src/objects/objects-inl.h)
- [src/objects/objects.cc](src/objects/objects.cc)
- [src/objects/objects.h](src/objects/objects.h)
- [src/roots/roots.h](src/roots/roots.h)
- [src/runtime/runtime-object.cc](src/runtime/runtime-object.cc)
- [src/utils/memcopy.h](src/utils/memcopy.h)
- [src/utils/utils.cc](src/utils/utils.cc)
- [src/utils/utils.h](src/utils/utils.h)
- [src/zone/zone-list-inl.h](src/zone/zone-list-inl.h)
- [test/cctest/test-accessors.cc](test/cctest/test-accessors.cc)
- [test/cctest/test-api-interceptors.cc](test/cctest/test-api-interceptors.cc)
- [test/js-perf-test/Array/run.js](test/js-perf-test/Array/run.js)
- [test/mjsunit/array-concat-to-holey-double.js](test/mjsunit/array-concat-to-holey-double.js)
- [test/mjsunit/array-natives-elements.js](test/mjsunit/array-natives-elements.js)
- [test/mjsunit/array-tostring-stack-overflow.js](test/mjsunit/array-tostring-stack-overflow.js)
- [test/mjsunit/baseline/loadic-transition-elements.js](test/mjsunit/baseline/loadic-transition-elements.js)
- [test/mjsunit/equals-feedback.js](test/mjsunit/equals-feedback.js)
- [test/mjsunit/load-store-address-hoisting.js](test/mjsunit/load-store-address-hoisting.js)
- [test/mjsunit/loadic-transition-elements.js](test/mjsunit/loadic-transition-elements.js)
- [test/mjsunit/sandbox/regress/regress-501115746.js](test/mjsunit/sandbox/regress/regress-501115746.js)
- [test/mjsunit/undefined-double.js](test/mjsunit/undefined-double.js)
- [test/unittests/api/interceptor-unittest.cc](test/unittests/api/interceptor-unittest.cc)
- [test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc](test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc)
- [test/unittests/utils/utils-unittest.cc](test/unittests/utils/utils-unittest.cc)
- [tools/torque/format-torque.py](tools/torque/format-torque.py)

</details>



## Purpose and Scope

This document covers V8's internal JavaScript object model: the in-memory representation of heap objects, the `Map` hidden class system, property storage strategies, the Inline Cache (IC) system for fast property access, handler encoding via `LoadHandler` and `StoreHandler`, the `AccessorAssembler` that generates IC dispatch code, and the `MapUpdater` that manages structural transitions and map deprecation.

For the public C++ API (`v8::Object`, `v8::Value`, `v8::Isolate`), see [Public API and Isolates](#2.1). For the `CodeStubAssembler` used by `AccessorAssembler`, see [Code Stub Assembler and Low-Level Code Generation](#2.3.1). For how Turboshaft uses object type feedback during optimization, see [Turboshaft Optimizing Compiler](#3.3).

---

## Object Hierarchy

Every value on the V8 heap is a `HeapObject`. The first word of every `HeapObject` is a pointer to a `Map`, which encodes the object's type and memory layout. The JavaScript-facing class hierarchy is rooted at `JSReceiver` — anything that can have properties — and branches into `JSObject` (ordinary objects) and `JSProxy`.

The core classes are defined in [src/objects/heap-object.h]() and [src/objects/js-objects.h]().

**Object type hierarchy — class names to code entities:**

```mermaid
classDiagram
    class HeapObjectLayout {
        +TaggedMember~Map~ map_
    }
    class HeapObject {
        +map() Tagged~Map~
        +SizeFromMap() int
    }
    class JSReceiver {
        +properties_or_hash_ Object
        +HasFastProperties() bool
        +property_array() PropertyArray
        +property_dictionary() NameDictionary
    }
    class JSObject {
        +elements_ FixedArrayBase
        +FastPropertyAt() Object
        +MigrateInstance()
        +NormalizeProperties()
    }
    class JSProxy {
        +target_ JSReceiver
        +handler_ JSReceiver
    }
    HeapObjectLayout <|-- HeapObject
    HeapObject <|-- JSReceiver
    JSReceiver <|-- JSObject
    JSReceiver <|-- JSProxy
    JSObject <|-- JSArray
    JSObject <|-- JSFunction
    JSObject <|-- JSGlobalObject
    JSObject <|-- JSGlobalProxy
    JSObject <|-- JSPrimitiveWrapper
    JSObject <|-- JSDate
    JSObject <|-- JSMap
    JSObject <|-- JSSet
```

Sources: [src/objects/heap-object.h:40-148](), [src/objects/js-objects.h:44-200]()

---

## The Map (Hidden Class) System

The `Map` class ([src/objects/map.h](), [src/objects/map.cc]()) is the central metadata object for every heap-allocated value. It is shared among all objects with the same structure, enabling compact representation and fast type checks.

### Map Fields

| Field | Type | Role |
|---|---|---|
| `instance_type` | `InstanceType` (uint16) | Concrete class identity (e.g., `JS_OBJECT_TYPE`, `JS_ARRAY_TYPE`) [src/objects/map.h:155]() |
| `instance_size` | uint32 | Total object size including in-object property slots [src/objects/map.h:158]() |
| `inobject_properties` | uint8 | Number of in-object property slots [src/objects/map.h:160]() |
| `prototype` | `JSPrototype` | Pointer to the prototype object [src/objects/map.h:162]() |
| `instance_descriptors` | `DescriptorArray` | Named property metadata (keys, representations, locations) [src/objects/map.h:165]() |
| `raw_transitions` | `Smi|Map|TransitionArray` | Child maps reachable by adding/changing properties [src/objects/map.h:170]() |
| `back_pointer` | `Map|Undefined` | Parent map in the transition tree [src/objects/map.h:175]() |
| Bit fields | packed | `is_extensible`, `is_deprecated`, `is_stable`, `is_callable`, `elements_kind`, … [src/objects/map.h:180-250]() |

Sources: [src/objects/map.h:155-350](), [src/objects/map-inl.h:45-100]()

### DescriptorArray and PropertyDetails

`instance_descriptors` points to a `DescriptorArray` — a parallel array that stores three values per property:

1. **Key** — an internalized `Name` (string or symbol)
2. **Details** — a `PropertyDetails` Smi encoding kind, location, representation, and attributes [src/objects/objects-inl.h:81-88]()
3. **Value** — field index (for `kField`), an `AccessorPair`, or a constant object (for `kDescriptor`)

`PropertyDetails` bit-fields:

| Field | Values |
|---|---|
| `kind()` | `PropertyKind::kData`, `PropertyKind::kAccessor` [src/objects/property-details.h:10]() |
| `location()` | `PropertyLocation::kField`, `PropertyLocation::kDescriptor` [src/objects/property-details.h:15]() |
| `representation()` | `None`, `Smi`, `Double`, `HeapObject`, `Tagged` [src/objects/property-details.h:20]() |
| `attributes()` | `NONE`, `READ_ONLY`, `DONT_ENUM`, `DONT_DELETE` [src/objects/property-details.h:25]() |

**Map structure — internal fields and DescriptorArray:**

```mermaid
flowchart LR
    subgraph "Map_(HeapObject)"
        IT["instance_type"]
        IS["instance_size"]
        BF["bit_fields"]
        PT["prototype"]
        DA["instance_descriptors"]
        TR["raw_transitions"]
        BP["back_pointer"]
    end
    subgraph "DescriptorArray"
        D0["[0]: key=Name\n    details=PropertyDetails\n    value=field_index"]
        D1["[1]: key=Name\n    details=PropertyDetails\n    value=AccessorPair"]
        Dn["[n]: ..."]
    end
    DA --> D0
    DA --> D1
    DA --> Dn
    TR --> TransitionArray["TransitionArray\nor_weak_Map_ref"]
    BP --> ParentMap["parent_Map"]
```

Sources: [src/objects/map.h:155-300](), [src/objects/map-inl.h:60-120](), [src/objects/objects.cc:214-228]()

---

## Property Storage

A `JSObject` stores its properties in one of two modes.

### Fast Mode

Properties are stored as a struct with a fixed layout defined by the `Map`.

- **In-object properties** — stored directly in the object body, after the standard header fields. The number of slots is in `Map::inobject_properties`.
- **Out-of-object properties** — overflow into a `PropertyArray` pointed to by `properties_or_hash_`. `FieldIndex` (in `src/objects/field-index.h`) encodes whether a slot is in-object or out-of-object and its byte offset [src/objects/field-index.h:10-50]().

**JSObject memory layout:**

```mermaid
flowchart LR
    subgraph "JSObject_body"
        MW["[0] map_ pointer"]
        PH["[1] properties_or_hash_\n(Smi hash | PropertyArray)"]
        EL["[2] elements_\n(FixedArrayBase)"]
        S0["[3] in-object slot 0"]
        S1["[4] in-object slot 1"]
        Sn["[...] more in-object slots"]
    end
    PH --> PA["PropertyArray\n[slot n+0]\n[slot n+1]\n..."]
    EL --> FA["FixedArray / FixedDoubleArray\n/ NumberDictionary\n(depends on elements_kind)"]
```

Sources: [src/objects/js-objects.h:200-400](), [src/objects/js-objects-inl.h:63-80](), [src/objects/js-objects.cc:318-450]()

### Slow (Dictionary) Mode

When the `Map` has `is_dictionary_map` set, named properties are stored in either a `NameDictionary` or `SwissNameDictionary` (selected at build time with `v8_enable_swiss_name_dictionary`) [src/objects/js-objects.cc:450](). Lookup uses a hash-table scan instead of a descriptor array binary search. `JSObject::NormalizeProperties` converts a fast object to dictionary mode [src/objects/js-objects.cc:460]().

Sources: [src/objects/js-objects.cc:450-500](), [src/objects/hash-table.h:1-100]()

### Elements

The `elements_` field always points to an array. The `elements_kind` bit-field in the `Map` tracks the storage format. The `ElementsAccessor` hierarchy in [src/objects/elements.cc]() provides specialized implementations for different element kinds.

| `ElementsKind` | Backing type | Notes |
|---|---|---|
| `PACKED_SMI_ELEMENTS` | `FixedArray` | Only Smi values, no holes [src/objects/elements.cc:116]() |
| `HOLEY_SMI_ELEMENTS` | `FixedArray` | Smi values, may contain holes [src/objects/elements.cc:117]() |
| `PACKED_ELEMENTS` | `FixedArray` | Any tagged values, no holes [src/objects/elements.cc:118]() |
| `HOLEY_ELEMENTS` | `FixedArray` | Any tagged values, may contain holes [src/objects/elements.cc:119]() |
| `PACKED_DOUBLE_ELEMENTS` | `FixedDoubleArray` | Unboxed doubles, no holes [src/objects/elements.cc:120]() |
| `HOLEY_DOUBLE_ELEMENTS` | `FixedDoubleArray` | Unboxed doubles, may contain holes [src/objects/elements.cc:122]() |
| `DICTIONARY_ELEMENTS` | `NumberDictionary` | Sparse arrays, hash-table based [src/objects/elements.cc:134]() |

Sources: [src/objects/elements-kind.h:1-100](), [src/objects/elements.cc:115-150](), [src/objects/js-objects.cc:318-450]()

---

## Inline Caches (ICs)

V8 uses Inline Caches at every property access site to cache the most recently observed object shapes and their corresponding fast-path handlers. The `IC` base class and all IC specializations live in [src/ic/ic.h]() and [src/ic/ic.cc]().

### IC States

Each IC tracks a state from the `InlineCacheState` enum. State is stored in the `FeedbackVector` associated with the enclosing `JSFunction`.

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED : "no feedback yet"
    UNINITIALIZED --> MONOMORPHIC : "first map observed"
    MONOMORPHIC --> RECOMPUTE_HANDLER : "same map, handler stale"
    RECOMPUTE_HANDLER --> MONOMORPHIC : "handler rebuilt"
    MONOMORPHIC --> POLYMORPHIC : "second distinct map"
    POLYMORPHIC --> MEGAMORPHIC : "exceeds max_valid_polymorphic_map_count"
    MEGAMORPHIC --> GENERIC : "fully generic"
    MONOMORPHIC --> MEGADOM : "DOM API object, protector intact"
```

| State | Mark | Description |
|---|---|---|
| `NO_FEEDBACK` | `X` | No `FeedbackVector` at all [src/ic/ic.cc:62]() |
| `UNINITIALIZED` | `0` | No feedback collected [src/ic/ic.cc:64]() |
| `MONOMORPHIC` | `1` | One (map, handler) pair cached [src/ic/ic.cc:66]() |
| `RECOMPUTE_HANDLER` | `^` | Same map but handler must be rebuilt [src/ic/ic.cc:68]() |
| `POLYMORPHIC` | `P` | 2–N (map, handler) pairs in a `WeakFixedArray` [src/ic/ic.cc:70]() |
| `MEGAMORPHIC` | `N` | Too many shapes; uses global stub cache [src/ic/ic.cc:74]() |
| `MEGADOM` | `D` | DOM API specialized via `MegaDomHandler` [src/ic/ic.cc:76]() |
| `GENERIC` | `G` | Fully generic slow path [src/ic/ic.cc:78]() |

Sources: [src/ic/ic.cc:59-82](), [src/ic/ic.cc:286-332]()

### FeedbackVector Storage

Each `JSFunction` has a `FeedbackVector` [src/objects/feedback-vector.h:5](). Each IC call-site occupies one or two `FeedbackSlot`s:

- **Monomorphic** — slot[0] = weak map ref, slot[1] = handler [src/ic/accessor-assembler.cc:70-100]()
- **Polymorphic** — slot[0] = weak map ref (first), slot[1] = `WeakFixedArray` of (map, handler) pairs [src/ic/accessor-assembler.cc:103-145]()
- **Megamorphic** — sentinel Smi; actual dispatch via stub cache [src/ic/ic.cc:74]()

Sources: [src/ic/ic.cc:315-395](), [src/objects/feedback-vector.cc:26-121](), [src/objects/feedback-vector.h:1-100]()

---

## Handler Configuration

When an IC goes monomorphic or polymorphic, it stores a **handler** alongside the observed map. The handler encodes precisely what operation to perform without runtime dispatch. Handlers are one of:

- A **Smi** — bit-packed integer with kind and parameters (fastest; no heap allocation) [src/ic/handler-configuration.h:10-50]()
- A **`DataHandler`** heap object — `LoadHandler` or `StoreHandler` — used when additional pointer payloads are needed [src/ic/accessor-assembler.cc:49-68]()
- A **`Code`** object — a pre-compiled stub for complex paths [src/ic/ic.cc:350]()

Sources: [src/ic/handler-configuration.h:1-400](), [src/ic/handler-configuration.cc:1-300]()

### LoadHandler Kinds

The `LoadHandler::Kind` enum (encoded in `KindBits` of the Smi) selects the load strategy:

| `LoadHandler::Kind` | Description |
|---|---|
| `kField` | In-object or `PropertyArray` field load [src/ic/handler-configuration.h:100]() |
| `kElement` | Elements array access [src/ic/handler-configuration.h:105]() |
| `kConstantFromPrototype` | Constant in descriptor on a prototype [src/ic/handler-configuration.h:110]() |
| `kAccessorFromPrototype` | `AccessorPair` getter on a prototype [src/ic/handler-configuration.h:115]() |
| `kNativeDataProperty` | `AccessorInfo`-backed native getter [src/ic/handler-configuration.h:120]() |
| `kApiGetter` | API getter via `FunctionTemplateInfo` [src/ic/handler-configuration.h:125]() |

Sources: [src/ic/handler-configuration.h:1-200]()

---

## AccessorAssembler

`AccessorAssembler` ([src/ic/accessor-assembler.cc]()) extends `CodeStubAssembler` to generate the machine code for IC builtins at V8 startup.

### Handler Dispatch

The central dispatch logic decodes what kind of handler was stored in the feedback vector and jumps to the appropriate code-generation sub-routine.

```mermaid
flowchart TD
    entry["HandleLoadICHandlerCase(handler)"]
    IsSmi{"TaggedIsSmi(handler)"}
    IsWeak{"IsWeakOrCleared(handler)"}
    IsCode{"IsCode(handler)"}

    entry --> IsSmi
    IsSmi -->|"yes"| SmiCase["HandleLoadICSmiHandlerCase"]
    IsSmi -->|"no"| IsWeak
    IsWeak -->|"yes"| Getter["call AccessorPair getter"]
    IsWeak -->|"no"| IsCode
    IsCode -->|"yes"| CodeCall["ReturnCallStub(code_handler)"]
    IsCode -->|"no"| ProtoHandler["HandleLoadICProtoHandler"]

    SmiCase --> Kind{"LoadHandler::Kind bits"}
    Kind -->|"kField"| HandleLoadField
    Kind -->|"kNativeDataProperty"| HandleLoadCallbackProperty
    Kind -->|"kAccessorFromPrototype"| HandleLoadAccessor
    Kind -->|"kSlow"| TailCallRuntime["TailCallRuntime(kGetProperty)"]
```

Sources: [src/ic/ic.cc:324-385](), [src/ic/accessor-assembler.cc:49-145]()

---

## MapUpdater and Map Transitions

`MapUpdater` ([src/objects/map-updater.cc]()) encapsulates the logic for finding or creating the correct `Map` when an object's structure changes.

### Core Methods

| Method | Description |
|---|---|
| `MapUpdater::Update()` | Locate or build the updated map for the given change [src/objects/map-updater.cc:1-100]() |
| `MapUpdater::Reconfigure()` | Reconfigure property at a descriptor index [src/objects/map-updater.cc:100-200]() |
| `MapUpdater::ConstructNewMap()` | Allocate and initialize a fresh `Map` [src/objects/map-updater.cc:200-300]() |

Sources: [src/objects/map-updater.cc:1-300](), [src/objects/map-updater.h:1-100]()

### Map Deprecation and Instance Migration

When a `Map` is deprecated, existing objects are migrated **lazily**. Migration is triggered in ICs via `MigrateDeprecated`.

```mermaid
sequenceDiagram
    participant LoadIC as "LoadIC::Load()"
    participant MigrateDeprecated as "MigrateDeprecated()"
    participant MigrateInstance as "JSObject::MigrateInstance()"
    participant MapUpdater as "MapUpdater::Update()"

    LoadIC->>MigrateDeprecated: "check object->map()->is_deprecated()"
    MigrateDeprecated->>MigrateInstance: "JSObject::MigrateInstance(isolate, receiver)"
    MigrateInstance->>MapUpdater: "find replacement Map"
    MapUpdater-->>MigrateInstance: "new Map"
    MigrateInstance-->>LoadIC: "object rewritten to new layout"
    LoadIC->>LoadIC: "UpdateState(), continue lookup"
```

Sources: [src/ic/ic.cc:336-344](), [src/objects/js-objects.cc:319-340](), [src/objects/map-updater.cc:1-100]()

---

## End-to-End Flow: Property Read

The diagram below shows how all the subsystems interact during a property read such as `obj.name`:

```mermaid
flowchart TD
    JS["JavaScript: obj.name"]
    ByteCode["Ignition bytecode:\nLdaNamedProperty"]
    FBCheck["FeedbackNexus::ic_state()"]

    Uninit["UNINITIALIZED\nfall through to IC runtime"]
    Mono["MONOMORPHIC\nTryMonomorphicCase() (CSA)\nmap compare + jump"]
    Poly["POLYMORPHIC\nHandlePolymorphicCase() (CSA)\nlinear scan WeakFixedArray"]
    Mega["MEGAMORPHIC\nstub cache lookup"]

    ICRuntime["LoadIC::Load()\n+ LookupIterator traversal\n+ MigrateDeprecated if needed\n+ ComputeHandler()"]
    Handler["handler: LoadHandler Smi or DataHandler"]
    Field["HandleLoadField (AccessorAssembler)\nload at offset from object or PropertyArray"]
    Result["property value"]

    JS --> ByteCode
    ByteCode --> FBCheck
    FBCheck -->|"UNINITIALIZED"| Uninit
    FBCheck -->|"MONOMORPHIC"| Mono
    FBCheck -->|"POLYMORPHIC"| Poly
    FBCheck -->|"MEGAMORPHIC"| Mega
    Uninit --> ICRuntime
    ICRuntime --> Handler
    Handler --> Field
    Mono --> Field
    Poly --> Field
    Mega --> Field
    Field --> Result
```

Sources: [src/ic/ic.cc:397-472](), [src/ic/accessor-assembler.cc:70-145]()

---

# Page: Parsing and AST

# Parsing and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-json.h](include/v8-json.h)
- [src/ast/ast.cc](src/ast/ast.cc)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/prettyprinter.cc](src/ast/prettyprinter.cc)
- [src/ast/scopes.cc](src/ast/scopes.cc)
- [src/ast/scopes.h](src/ast/scopes.h)
- [src/ast/variables.h](src/ast/variables.h)
- [src/builtins/accessors.cc](src/builtins/accessors.cc)
- [src/builtins/accessors.h](src/builtins/accessors.h)
- [src/debug/liveedit.cc](src/debug/liveedit.cc)
- [src/inspector/v8-serialization-duplicate-tracker.cc](src/inspector/v8-serialization-duplicate-tracker.cc)
- [src/interpreter/bytecode-array-builder.cc](src/interpreter/bytecode-array-builder.cc)
- [src/interpreter/bytecode-array-builder.h](src/interpreter/bytecode-array-builder.h)
- [src/interpreter/bytecode-generator.cc](src/interpreter/bytecode-generator.cc)
- [src/interpreter/bytecode-generator.h](src/interpreter/bytecode-generator.h)
- [src/interpreter/bytecodes.h](src/interpreter/bytecodes.h)
- [src/interpreter/prototype-assignment-sequence-builder.cc](src/interpreter/prototype-assignment-sequence-builder.cc)
- [src/interpreter/prototype-assignment-sequence-builder.h](src/interpreter/prototype-assignment-sequence-builder.h)
- [src/json/json-parser.cc](src/json/json-parser.cc)
- [src/json/json-parser.h](src/json/json-parser.h)
- [src/objects/heap-number-inl.h](src/objects/heap-number-inl.h)
- [src/objects/js-data-object-builder-inl.h](src/objects/js-data-object-builder-inl.h)
- [src/objects/js-data-object-builder.cc](src/objects/js-data-object-builder.cc)
- [src/objects/js-data-object-builder.h](src/objects/js-data-object-builder.h)
- [src/objects/property.cc](src/objects/property.cc)
- [src/objects/scope-info-inl.h](src/objects/scope-info-inl.h)
- [src/objects/scope-info.cc](src/objects/scope-info.cc)
- [src/objects/scope-info.h](src/objects/scope-info.h)
- [src/objects/scope-info.tq](src/objects/scope-info.tq)
- [src/objects/shared-function-info-inl.h](src/objects/shared-function-info-inl.h)
- [src/objects/shared-function-info.cc](src/objects/shared-function-info.cc)
- [src/objects/shared-function-info.h](src/objects/shared-function-info.h)
- [src/objects/shared-function-info.tq](src/objects/shared-function-info.tq)
- [src/parsing/parse-info.cc](src/parsing/parse-info.cc)
- [src/parsing/parse-info.h](src/parsing/parse-info.h)
- [src/parsing/parser-base.h](src/parsing/parser-base.h)
- [src/parsing/parser.cc](src/parsing/parser.cc)
- [src/parsing/parser.h](src/parsing/parser.h)
- [src/parsing/preparser.cc](src/parsing/preparser.cc)
- [src/parsing/preparser.h](src/parsing/preparser.h)
- [src/runtime/runtime-classes.cc](src/runtime/runtime-classes.cc)
- [src/runtime/runtime-literals.cc](src/runtime/runtime-literals.cc)
- [test/mjsunit/harmony/for-using-of-await-using-of.js](test/mjsunit/harmony/for-using-of-await-using-of.js)
- [test/mjsunit/harmony/regress/regress-379888466.js](test/mjsunit/harmony/regress/regress-379888466.js)
- [test/mjsunit/json-parser-double-arrays.js](test/mjsunit/json-parser-double-arrays.js)
- [test/mjsunit/regress/regress-440279755.js](test/mjsunit/regress/regress-440279755.js)
- [test/mjsunit/regress/regress-490640045.js](test/mjsunit/regress/regress-490640045.js)
- [test/mjsunit/regress/regress-crbug-488426618.js](test/mjsunit/regress/regress-crbug-488426618.js)
- [test/mjsunit/regress/regress-crbug-489893167.js](test/mjsunit/regress/regress-crbug-489893167.js)
- [test/mjsunit/regress/regress-crbug-490058830.js](test/mjsunit/regress/regress-crbug-490058830.js)
- [test/unittests/deoptimizer/deoptimization-unittest.cc](test/unittests/deoptimizer/deoptimization-unittest.cc)
- [test/unittests/interpreter/bytecode-array-builder-unittest.cc](test/unittests/interpreter/bytecode-array-builder-unittest.cc)
- [test/unittests/interpreter/bytecode_expectations/HoleCheckElision.golden](test/unittests/interpreter/bytecode_expectations/HoleCheckElision.golden)
- [test/unittests/parser/decls-unittest.cc](test/unittests/parser/decls-unittest.cc)

</details>



This page documents V8's JavaScript source parsing pipeline: how source text is tokenized and transformed into an Abstract Syntax Tree (AST), how lexical scopes are constructed and variables resolved, and how the resulting data structures feed into bytecode compilation. For the bytecode generation step itself, see [3.1 - Compilation Strategy and Pipeline Phases](). For the runtime functions that bytecode calls back into, see [2.3 - Runtime Functions and Builtins]().

---

## Overview

Parsing converts raw source text into two parallel in-memory trees:

1.  An **AST** rooted at a `FunctionLiteral` node for the outermost function/script.
2.  A **scope tree** rooted at a `DeclarationScope`, modeling every lexically nested scope.

After parsing, a variable-resolution pass binds unresolved `VariableProxy` nodes to `Variable` objects and assigns each variable to a stack slot or heap context slot. The completed AST and scope tree are consumed by `BytecodeGenerator`, which visits every AST node to emit Ignition bytecode.

---

## Parser Architecture

### ParseInfo — Configuration and Output Container

`ParseInfo` (defined in [src/parsing/parse-info.h:1-20](), implemented in [src/parsing/parse-info.cc:1-30]()) is the coordinator object created before parsing begins. It holds:

*   `UnoptimizedCompileFlags` — compile-time switches (`allow_lazy_compile`, `is_module`, `is_repl_mode`, etc.).
*   `AstValueFactory*` — string interning table shared across all parse zones.
*   The character stream for the source text.
*   The parse output: `script_scope`, source range map, and error handler.

`ParseInfo` is intentionally not stored in `Parser` after construction; the parser references it only during initialization to avoid accidental Isolate access during background parsing.

Sources: [src/parsing/parser.cc:599-641](), [src/parsing/parse-info.h:1-50](), [src/parsing/parse-info.cc:1-30]()

---

### ParserBase — The Shared Grammar Engine

`ParserBase<Impl>` in [src/parsing/parser-base.h:201-208]() implements the complete ECMAScript grammar using the **Curiously Recurring Template Pattern** (CRTP). All grammar methods (`ParseStatement`, `ParseExpression`, `ParseFunctionLiteral`, `ParseClassLiteral`, etc.) are defined here as templates.

The `Impl` type parameter selects which concrete node types are produced:

| `Impl` type | Produces | Defined in |
| :--- | :--- | :--- |
| `Parser` | Full `AstNode*` objects via `AstNodeFactory` | [src/parsing/parser.h:1-60]() |
| `PreParser` | Lightweight stubs (`PreParserExpression`, `PreParserStatement`) | [src/parsing/preparser.h:1-80]() |

A `ParserTypes<Impl>` specialization defines the concrete types for expressions, statements, identifiers, formal parameters, and so on [src/parsing/parser-base.h:150-182](). The grammar code in `ParserBase` is fully type-agnostic.

**Key RAII inner classes of `ParserBase`:**

| Class | Purpose |
| :--- | :--- |
| `BlockState` | Pushes/pops the current `Scope*` onto `scope_` [src/parsing/parser-base.h:344-360]() |
| `FunctionState` | Per-function parse state: `suspend_count`, `loop_nesting_depth`, `target_stack_` for break/continue resolution [src/parsing/parser-base.h:449-553]() |
| `ClassInfo` | Accumulates class body data (members, static initializers, constructor) during class literal parsing [src/parsing/parser-base.h:608-681]() |
| `Target` | Represents a labeled break/continue target on the target stack [src/parsing/parser-base.h:378-418]() |

**Key state flags on `ParserBase`:**

*   `default_eager_compile_hint_` — `kShouldLazyCompile` when lazy parsing is enabled; inner `FunctionLiteral` nodes inherit this hint.
*   `allow_lazy_` — master gate for the PreParser fast-path (set in `Parser` constructor).
*   `info_id_` — a monotonically increasing counter used to assign a unique `function_literal_id` to every `FunctionLiteral` encountered.

Sources: [src/parsing/parser-base.h:1-700]()

---

### Parser and PreParser — Parsing Pipeline Diagram

*Class relationships and data flow from source text to AST*

```mermaid
flowchart TD
    SRC["Source Text\n(UTF-8 char stream)"] --> SC["Scanner\nsrc/parsing/scanner.h"]
    SC -->|"token stream"| PB["ParserBase<Impl>\nsrc/parsing/parser-base.h\nAll grammar rules"]

    subgraph "CRTP Parser Hierarchy"
        PB --> FULL["Parser : ParserBase<Parser>\nsrc/parsing/parser.h\nBuilds AST + Scope tree"]
        PB --> PRE["PreParser : ParserBase<PreParser>\nsrc/parsing/preparser.h\nScope-only, no full AST"]
    end

    FULL -->|"FunctionLiteral*"| AST["AST nodes\nsrc/ast/ast.h"]
    FULL -->|"DeclarationScope*"| SCOPES["Scope tree\nsrc/ast/scopes.h"]
    PRE -->|"PreparseDataBuilder"| PD["PreparseData\nsrc/objects/shared-function-info.h"]

    AST --> BG["BytecodeGenerator\nsrc/interpreter/bytecode-generator.h"]
    SCOPES --> BG
    PD -->|"ConsumedPreparseData on re-parse"| FULL
```

Sources: [src/parsing/parser-base.h:183-277](), [src/parsing/parser.h:1-60](), [src/parsing/parser.cc:599-641](), [src/parsing/preparser.h:1-80]()

### Parser

`Parser` ([src/parsing/parser.h](), [src/parsing/parser.cc]()) extends `ParserBase<Parser>` and owns:

*   A `Scanner` instance constructed from the source character stream.
*   A lazily created `reusable_preparser_` (`PreParser*`) reused across multiple inner function bodies to avoid reallocation overhead.
*   `consumed_preparse_data_` — wraps previously recorded `PreparseData` to guide re-parsing of lazily compiled functions.
*   `source_range_map_` — optional map from AST node IDs to source ranges (for coverage tooling).

The primary entry points are:

*   `Parser::ParseProgram` — parses a complete script or module.
*   `Parser::ParseFunction` — parses a single function body (used when lazily compiling an inner function for the first time).

During parsing, the `Parser` performs **constant folding** at parse time (e.g., folding numeric expressions or adjacent string literals).

### PreParser

`PreParser` ([src/parsing/preparser.h]()) is used for two distinct purposes:

1.  **Inner-function skipping** during the main parse. When `allow_lazy_` is `true`, `Parser` invokes `PreParser` on inner function bodies, recording scope data without building full AST nodes.
2.  **Standalone background pre-parsing** — a full `PreParser` pass can run on a worker thread ahead of compilation, producing `PreparseData` that the main thread uses when the function is actually compiled.

`PreParser` uses stub node types (`PreParserExpression`, `PreParserIdentifier`, `PreParserStatement`) that are cheap to allocate and discard. It still constructs real `Scope` objects because variable allocation data is needed later.

Sources: [src/parsing/preparser.h:28-100](), [src/parsing/parser.cc:611-637]()

---

## AST Node Hierarchy

All AST nodes inherit from `AstNode` ([src/ast/ast.h:100]()). Nodes are allocated in a `Zone` owned by `ParseInfo` and are never individually freed — the entire zone is discarded after bytecode generation completes.

### Core Node Hierarchy

```mermaid
classDiagram
    direction TB

    class AstNode {
        +int position()
        +NodeType node_type()
    }
    class Statement
    class Expression
    class Declaration

    AstNode <|-- Statement
    AstNode <|-- Expression
    AstNode <|-- Declaration

    class Block
    class ReturnStatement
    class ExpressionStatement

    Statement <|-- Block
    Statement <|-- ReturnStatement
    Statement <|-- ExpressionStatement

    class FunctionDeclaration
    class VariableDeclaration
    Declaration <|-- FunctionDeclaration
    Declaration <|-- VariableDeclaration

    class Literal
    class VariableProxy
    class FunctionLiteral
    class ClassLiteral

    Expression <|-- Literal
    Expression <|-- VariableProxy
    Expression <|-- FunctionLiteral
    Expression <|-- ClassLiteral
```

Sources: [src/ast/ast.h:1-300]()

### Key Node Types

| Node type | Key fields | Notes |
| :--- | :--- | :--- |
| `FunctionLiteral` | `DeclarationScope*`, body `StatementList`, param count, `function_literal_id` | AST root of every function; carries `EagerCompileHint`. |
| `VariableProxy` | `AstRawString* raw_name_`, `Variable* var_` | Initially unresolved; `var_` filled during scope analysis. |
| `Variable` | `VariableMode`, `VariableLocation`, scope index | The resolved entity a `VariableProxy` points to [src/ast/variables.h:1-50](). |
| `Literal` | tagged `Value` union (Smi, double, string, bool) | Constant values; may be constant-folded at parse time. |
| `Call` | callee `Expression*`, arg list, `CallType` | `CallType` distinguishes direct eval, super calls, etc. |

### AstValueFactory and AstRawString

All identifiers and string literals are interned through `AstValueFactory`. Each unique string is stored exactly once as an `AstRawString` object; pointer equality is sufficient for name comparison in scope lookups. `AstValueFactory` also pre-constructs internal names such as `".home_object"`, `".new.target"`, `"arguments"`, `"this"`, and `"eval"`.

Sources: [src/ast/ast.h:1-300](), [src/ast/scopes.h:35-47](), [src/ast/scopes.cc:126-150]()

---

## Scope Analysis

The `Scope` hierarchy in [src/ast/scopes.h]() models ECMAScript's lexical scope nesting. Each `Scope` is allocated in the parse `Zone` and forms a tree through `outer_scope_` and `inner_scope_` links.

### Scope Class Hierarchy

```mermaid
classDiagram
    direction TB

    class Scope {
        +ScopeType scope_type_
        +VariableMap variables_
        +Scope outer_scope_
        +Scope inner_scope_
        +UnresolvedList unresolved_list_
        +AllocateVariables()
        +ResolveVariablesRecursively()
    }

    class DeclarationScope {
        +FunctionKind function_kind_
        +Variable receiver_
        +Variable function_
        +Variable arguments_
        +ZoneList params_
    }

    class ModuleScope {
        +SourceTextModuleDescriptor module_descriptor_
    }

    class ClassScope {
        +IsParsingHeritage()
    }

    Scope <|-- DeclarationScope
    DeclarationScope <|-- ModuleScope
    Scope <|-- ClassScope
```

Sources: [src/ast/scopes.h:80-500](), [src/ast/scopes.cc:109-200]()

### Scope Types

| `ScopeType` | Concrete class | When created |
| :--- | :--- | :--- |
| `SCRIPT_SCOPE` | `DeclarationScope` | Top-level script parse [src/ast/scopes.cc:109-113]() |
| `REPL_MODE_SCOPE` | `DeclarationScope` | REPL (d8) evaluation [src/ast/scopes.cc:151-164]() |
| `FUNCTION_SCOPE` | `DeclarationScope` | Every `function` body [src/ast/scopes.cc:166-174]() |
| `MODULE_SCOPE` | `ModuleScope` | ES module top level [src/ast/scopes.cc:175-185]() |
| `BLOCK_SCOPE` | `Scope` | `{ let x; }`, `for`-of body, etc. |
| `CLASS_SCOPE` | `ClassScope` | `class` body |

### VariableMap

Each `Scope` holds a `VariableMap` — a `ZoneHashMap` keyed on `AstRawString*` pointers [src/ast/scopes.h:52-77](). `VariableMap::Declare` ([src/ast/scopes.cc:46-68]()) inserts a new `Variable` or returns the existing binding if the name was already declared.

Sources: [src/ast/scopes.h:52-77](), [src/ast/scopes.cc:40-104]()

---

## Variable Resolution

### VariableProxy Resolution Flow

Post-parse, `Scope::ResolveVariablesRecursively` walks the unresolved list of every scope, searching the scope chain for a matching `Variable`. On success, `VariableProxy::BindTo(Variable*)` is called.

```mermaid
flowchart LR
    subgraph "During Parse"
        E["Identifier encountered"] --> VP["VariableProxy created\n(unresolved)"]
        VP --> UL["Added to Scope::unresolved_list_"]
    end

    subgraph "Post-Parse: ResolveVariablesRecursively"
        UL --> SEARCH["Walk outer_scope_ chain\nVariableMap::Lookup"]
        SEARCH -->|"found"| BIND["VariableProxy::BindTo\nVariable* var set"]
        SEARCH -->|"not found"| GLOB["Declare UNALLOCATED\nglobal reference"]
    end

    subgraph "AllocateVariables"
        BIND --> LOC["Assign location:\nLOCAL / PARAMETER / CONTEXT / MODULE"]
    end
```

### Variable Locations

| `VariableLocation` | Storage | Notes |
| :--- | :--- | :--- |
| `UNALLOCATED` | Global object | Variable not declared in any local scope. |
| `PARAMETER` | Stack frame | Named function parameter. |
| `LOCAL` | Stack frame | Local `var` or simple block variable. |
| `CONTEXT` | Heap `Context` object | Captured by inner function. |
| `MODULE` | Module namespace | ES module export/import variable. |
| `REPL_GLOBAL` | REPL context | REPL-mode top-level bindings [src/ast/scopes.h:121-122](). |

Sources: [src/ast/scopes.h:80-400](), [src/ast/scopes.cc:40-600](), [src/ast/variables.h:1-100]()

---

## Lazy Parsing and PreparseData

When `allow_lazy_` is `true`, the parser uses `PreParser` to skip inner function bodies. For each skipped function, `PreparseData` is attached to the function's `SharedFunctionInfo`.

`PreparseData` ([src/objects/shared-function-info.h:81-134]()) is a heap object that stores variable allocation decisions in a compact byte array, allowing the main parser to avoid re-analysis during the actual compilation pass.

Sources: [src/objects/shared-function-info.h:63-134](), [src/objects/shared-function-info-inl.h:43-91](), [src/parsing/preparser.h:28-80]()

---

## SharedFunctionInfo

`SharedFunctionInfo` (SFI) ([src/objects/shared-function-info.h:262-600]()) represents a JavaScript function's metadata, **shared across all closures**.

### Key SFI Fields

| Field | Before compilation | After compilation |
| :--- | :--- | :--- |
| `name_or_scope_info` | `String` or `Smi(0)` | `ScopeInfo` [src/objects/shared-function-info-inl.h:141-142]() |
| Trusted data | `UncompiledData` | `BytecodeArray` or `Code(BASELINE)` |

`SharedFunctionInfo::GetCode` ([src/objects/shared-function-info.cc:81-155]()) dispatches on the type of trusted data to return the appropriate `Code` object.

Sources: [src/objects/shared-function-info.h:60-260](), [src/objects/shared-function-info.cc:36-170](), [src/objects/shared-function-info-inl.h:93-140]()

---

## ScopeInfo

`ScopeInfo` ([src/objects/scope-info.h:1-100]()) is the serialized, heap-allocated form of a `Scope`. It is created via `ScopeInfo::Create` ([src/objects/scope-info.cc:125-127]()) and survives on the V8 heap for runtime lookups.

### ScopeInfo Contents Summary

| Field | Purpose |
| :--- | :--- |
| `Flags` | Bitfield: `scope_type`, `language_mode`, etc [src/objects/scope-info.cc:54](). |
| Context local count | Number of heap-allocated variables [src/objects/scope-info.cc:58](). |
| `PositionInfo` | `start_position`, `end_position` [src/objects/scope-info.cc:61-64](). |
| `OuterScopeInfo` | Link to enclosing `ScopeInfo`. |

Sources: [src/objects/scope-info.h:1-200](), [src/objects/scope-info.cc:50-150](), [src/objects/scope-info.tq:1-80]()

---

## Integration with BytecodeGenerator

`BytecodeGenerator` ([src/interpreter/bytecode-generator.h:41-120]()) takes the `FunctionLiteral` and scope tree as input to emit Ignition bytecode.

### End-to-End Data Flow Diagram

```mermaid
flowchart TD
    SRC["Source Text"] --> SCAN["Scanner\nsrc/parsing/scanner.h"]
    SCAN -->|"token stream"| PARSE["Parser\nsrc/parsing/parser.cc"]
    PARSE -->|"FunctionLiteral*"| FL["FunctionLiteral\nsrc/ast/ast.h"]
    PARSE -->|"DeclarationScope*"| DS["DeclarationScope\nsrc/ast/scopes.h"]
    FL --> RESOLVE["Scope Resolution\nsrc/ast/scopes.cc"]
    DS --> RESOLVE
    RESOLVE --> BG["BytecodeGenerator\nsrc/interpreter/bytecode-generator.cc"]
    BG --> BA["BytecodeArray\nsrc/objects/bytecode-array.h"]
    DS --> SI["ScopeInfo\nsrc/objects/scope-info.cc"]
    BA --> SFI["SharedFunctionInfo\nsrc/objects/shared-function-info.h"]
    SI --> SFI
```

Sources: [src/interpreter/bytecode-generator.h:41-120](), [src/interpreter/bytecode-generator.cc:59-150](), [src/interpreter/bytecode-array-builder.h:1-80]()

---

# Page: Strings and JSON

# Strings and JSON

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-json.h](include/v8-json.h)
- [src/builtins/accessors.cc](src/builtins/accessors.cc)
- [src/builtins/accessors.h](src/builtins/accessors.h)
- [src/compiler/common-utils.cc](src/compiler/common-utils.cc)
- [src/compiler/common-utils.h](src/compiler/common-utils.h)
- [src/interpreter/bytecode-array-builder.cc](src/interpreter/bytecode-array-builder.cc)
- [src/interpreter/bytecode-array-builder.h](src/interpreter/bytecode-array-builder.h)
- [src/interpreter/bytecode-generator.cc](src/interpreter/bytecode-generator.cc)
- [src/interpreter/bytecode-generator.h](src/interpreter/bytecode-generator.h)
- [src/interpreter/bytecodes.h](src/interpreter/bytecodes.h)
- [src/interpreter/prototype-assignment-sequence-builder.cc](src/interpreter/prototype-assignment-sequence-builder.cc)
- [src/interpreter/prototype-assignment-sequence-builder.h](src/interpreter/prototype-assignment-sequence-builder.h)
- [src/json/json-parser.cc](src/json/json-parser.cc)
- [src/json/json-parser.h](src/json/json-parser.h)
- [src/json/json-stringifier.cc](src/json/json-stringifier.cc)
- [src/numbers/conversions.cc](src/numbers/conversions.cc)
- [src/numbers/conversions.h](src/numbers/conversions.h)
- [src/objects/field-index-inl.h](src/objects/field-index-inl.h)
- [src/objects/heap-number-inl.h](src/objects/heap-number-inl.h)
- [src/objects/js-data-object-builder-inl.h](src/objects/js-data-object-builder-inl.h)
- [src/objects/js-data-object-builder.cc](src/objects/js-data-object-builder.cc)
- [src/objects/js-data-object-builder.h](src/objects/js-data-object-builder.h)
- [src/objects/object-macros-undef.h](src/objects/object-macros-undef.h)
- [src/objects/object-macros.h](src/objects/object-macros.h)
- [src/objects/off-heap-hash-table-inl.h](src/objects/off-heap-hash-table-inl.h)
- [src/objects/off-heap-hash-table.h](src/objects/off-heap-hash-table.h)
- [src/objects/property-array-inl.h](src/objects/property-array-inl.h)
- [src/objects/property-array.h](src/objects/property-array.h)
- [src/objects/property-details.h](src/objects/property-details.h)
- [src/objects/property.cc](src/objects/property.cc)
- [src/objects/string-forwarding-table-inl.h](src/objects/string-forwarding-table-inl.h)
- [src/objects/string-forwarding-table.h](src/objects/string-forwarding-table.h)
- [src/objects/string-inl.h](src/objects/string-inl.h)
- [src/objects/string-table.cc](src/objects/string-table.cc)
- [src/objects/string-table.h](src/objects/string-table.h)
- [src/objects/string.cc](src/objects/string.cc)
- [src/objects/string.h](src/objects/string.h)
- [src/objects/string.tq](src/objects/string.tq)
- [src/runtime/runtime-classes.cc](src/runtime/runtime-classes.cc)
- [src/runtime/runtime-literals.cc](src/runtime/runtime-literals.cc)
- [test/mjsunit/json-parser-double-arrays.js](test/mjsunit/json-parser-double-arrays.js)
- [test/mjsunit/json-stringify-recursive.js](test/mjsunit/json-stringify-recursive.js)
- [test/mjsunit/json.js](test/mjsunit/json.js)
- [test/mjsunit/maglev/const-string-concat.js](test/mjsunit/maglev/const-string-concat.js)
- [test/mjsunit/maglev/regress-429656023.js](test/mjsunit/maglev/regress-429656023.js)
- [test/mjsunit/regress/regress-385326426.js](test/mjsunit/regress/regress-385326426.js)
- [test/mjsunit/regress/regress-386487312.js](test/mjsunit/regress/regress-386487312.js)
- [test/mjsunit/regress/regress-440279755.js](test/mjsunit/regress/regress-440279755.js)
- [test/mjsunit/regress/regress-490640045.js](test/mjsunit/regress/regress-490640045.js)
- [test/mjsunit/regress/regress-crbug-488426618.js](test/mjsunit/regress/regress-crbug-488426618.js)
- [test/mjsunit/regress/regress-crbug-489893167.js](test/mjsunit/regress/regress-crbug-489893167.js)
- [test/mjsunit/regress/regress-crbug-490058830.js](test/mjsunit/regress/regress-crbug-490058830.js)
- [test/unittests/interpreter/bytecode-array-builder-unittest.cc](test/unittests/interpreter/bytecode-array-builder-unittest.cc)
- [tools/gcmole/BUILD.gn](tools/gcmole/BUILD.gn)
- [tools/gcmole/gcmole_args.py](tools/gcmole/gcmole_args.py)
- [tools/gcmole/gcmole_test.py](tools/gcmole/gcmole_test.py)

</details>



This page describes V8's internal string representation types, the string interning infrastructure (`StringTable`, `StringForwardingTable`), and the implementations of `JSON.parse` and `JSON.stringify`.

For information about how strings interact with the garbage collector at a memory layout level, see [Memory Management](#5). For how strings are created during parsing of JavaScript source, see [Parsing and AST](#2.5).

---

## String Representation Hierarchy

V8 represents JavaScript strings using a family of concrete C++ types, all inheriting from the abstract `String` class. The concrete type determines where character data lives and how it is encoded. The type is identified via the object's `Map` (hidden class), and the helper class `StringShape` provides fast type queries without re-reading the map repeatedly.

**String class hierarchy** ([src/objects/string.h:120-120](), [src/objects/string.tq]())

```mermaid
classDiagram
    class String {
        <<abstract>>
        +uint32_t length_
        +Get(uint32_t index) uint16_t
        +Flatten() Handle~String~
        +MakeThin(InternalizedString)
        +MakeExternal(resource)
    }
    class SeqOneByteString {
        "chars: uint8_t[]"
        +GetChars(no_gc) uint8_t*
    }
    class SeqTwoByteString {
        "chars: uint16_t[]"
        +GetChars(no_gc) uint16_t*
    }
    class ConsString {
        "first: String"
        "second: String"
    }
    class SlicedString {
        "parent: String"
        "offset: Smi"
    }
    class ThinString {
        "actual: InternalizedString"
    }
    class ExternalOneByteString {
        "resource: ExternalOneByteStringResource*"
    }
    class ExternalTwoByteString {
        "resource: ExternalStringResource*"
    }
    String <|-- SeqOneByteString
    String <|-- SeqTwoByteString
    String <|-- ConsString
    String <|-- SlicedString
    String <|-- ThinString
    String <|-- ExternalOneByteString
    String <|-- ExternalTwoByteString
```

Sources: [src/objects/string.h:120-120](), [src/objects/string-inl.h:181-221]()

### String Kinds

| Type | Storage | Encoding | Description |
|---|---|---|---|
| `SeqOneByteString` | V8 heap (inline) | Latin-1 / ASCII | Sequential bytes immediately after the object header |
| `SeqTwoByteString` | V8 heap (inline) | UTF-16 | Sequential 16-bit code units immediately after the header |
| `ConsString` | V8 heap | inherits | Lazy concatenation; holds `first` and `second` string pointers |
| `SlicedString` | V8 heap | inherits | Refers to a contiguous subrange of a parent `SeqString` or `ExternalString` |
| `ThinString` | V8 heap | inherits | A forwarding pointer to an `InternalizedString`; produced by `MakeThin` |
| `ExternalOneByteString` | External (embedder) | Latin-1 | Character data is owned by an embedder-provided `ExternalOneByteStringResource` |
| `ExternalTwoByteString` | External (embedder) | UTF-16 | Character data is owned by an embedder-provided `ExternalStringResource` |
| `InternalizedString` | V8 heap or external | one or two byte | Any sequential or external string that has been inserted into the `StringTable`; identity-comparable by pointer |

`InternalizedString` is not a separate C++ class but a marker applied to sequential and external string instances whose maps indicate the `kInternalizedTag` ([src/objects/string-inl.h:189-192]()). Property keys in objects are always internalized.

### StringShape

`StringShape` ([src/objects/string.h:61-110]()) is a small, immutable value type that wraps a string's map (or instance type in non-static-roots builds) and provides cheap boolean queries such as `IsOneByte()`, `IsCons()`, `IsExternal()`, `IsInternalized()`, and `IsShared()`. It is passed by value and re-created when the string may have changed (e.g., after flattening).

`StringShape::DispatchToSpecificType` ([src/objects/string.h:88-90]()) is used throughout the codebase for type-switching on strings without branching on all possible type tags manually.

Sources: [src/objects/string.h:61-110](), [src/objects/string-inl.h:161-221]()

### String Encoding and Flattening

A string is *flat* if its character data is accessible as a contiguous array without further indirection. `SeqString` and `ExternalString` are always flat. `ConsString` and `SlicedString` may not be flat.

`String::Flatten` resolves a `ConsString` by allocating a new `SeqString` with the combined content, then in-place overwrites the `ConsString` to a degenerate form. The GC can later shortcut these degenerate cons strings. After flattening, `GetFlatContent` returns a `FlatContent` view over the raw character data.

`String::GetFlatContent` returns a `FlatContent` ([src/objects/string.h:133-181]()) carrying either a `base::Vector<const uint8_t>` or `base::Vector<const base::uc16>`.

Sources: [src/objects/string.h:133-181](), [src/objects/string.cc:43-79]()

### MakeThin and String Transitions

When a string is internalized (inserted into `StringTable`), any existing string object with the same content that was not already internalized has its map rewritten to a `ThinString` pointing to the canonical `InternalizedString` via `String::MakeThin` ([src/objects/string.cc:137-175]()). This is a one-way transition; the `ThinString` object then occupies the minimum size and the slack bytes are reclaimed.

**String transition paths**

```mermaid
flowchart LR
    S["SeqOneByteString\n/ SeqTwoByteString"] -->|"MakeThin(internalized)"| T["ThinString"]
    S -->|"MakeExternal(resource)"| E["ExternalOneByteString\n/ ExternalTwoByteString"]
    C["ConsString (non-flat)"] -->|"Flatten()"| S2["SeqString (new)"]
    Ext["ExternalString"] -->|"MakeThin(internalized)"| T2["ThinString"]
```

Sources: [src/objects/string.cc:137-175](), [src/objects/string.cc:108-122]()

---

## String Sharing and Concurrent Access

The `SharedStringAccessGuardIfNeeded` class ([src/objects/string-inl.h:49-139]()) wraps an optional `MutexGuard` on `Isolate::internalized_string_access()`. It is required when accessing shared string character data from a background thread. On the main thread, or for read-only-space strings, the guard is a no-op.

`String::SlowShare` ([src/objects/string.cc:43-79]()) transitions a string to the shared space. If the string is already shared or can be transitioned in-place (by rewriting its map to the shared variant), no copy is made; otherwise the string is flattened and copied into `AllocationType::kSharedOld` generation.

Sources: [src/objects/string-inl.h:49-139](), [src/objects/string.cc:43-79]()

---

## StringTable

The `StringTable` is the global interning table for an `Isolate`. It is an off-heap open-addressed hash table keyed by string content.

**StringTable and String Interning Flow**

```mermaid
sequenceDiagram
    participant F as Factory
    participant ST as StringTable
    participant S as String::MakeThin
    participant H as Heap
    F->>ST: LookupString(isolate, string)
    ST->>ST: Create InternalizedStringKey
    alt String not in table
        ST->>F: NewInternalizedString()
        ST->>ST: Insert new entry
    else String already in table
        ST->>S: MakeThin(original, internalized)
        S->>H: NotifyObjectLayoutChange
    end
    ST-->>F: Return Handle<InternalizedString>
```

Sources: [src/objects/string.cc:137-175](), [src/objects/string-table.cc:185-370]()

---

## StringForwardingTable

The `StringForwardingTable` is a separate structure used during shared-string-table operation to record pending transitions without mutating the string object itself. A string's `raw_hash_field` may contain a forwarding index encoding that points into this table instead of a hash value.

The table is used during GC to batch-apply pending internalization and externalization transitions atomically without requiring safepoints during the marking phase.

Sources: [src/objects/string-inl.h:31-31](), [src/objects/string.cc:209-241]()

---

## JSON Parser

`JSON.parse` is implemented by the template class `JsonParser<Char>` ([src/json/json-parser.h:209-213]()) parameterized over the source character type (`uint8_t` for one-byte input, `uint16_t` for two-byte input).

### Tokenizer

Character classification uses two compile-time lookup tables ([src/json/json-parser.cc:65-134]()):

- `one_char_json_tokens[256]` ([src/json/json-parser.cc:65-72]()) — maps each byte to a `JsonToken` enum value.
- `character_json_scan_flags[256]` ([src/json/json-parser.cc:127-134]()) — packs escape kind, string-termination flag, and number-part flag into a `uint8_t` per character.

`JsonToken` ([src/json/json-parser.h:152-167]()) enumerates: `NUMBER`, `STRING`, `LBRACE`, `RBRACE`, `LBRACK`, `RBRACK`, `TRUE_LITERAL`, `FALSE_LITERAL`, `NULL_LITERAL`, `WHITESPACE`, `COLON`, `COMMA`, `ILLEGAL`, `EOS`.

Sources: [src/json/json-parser.cc:65-134](), [src/json/json-parser.h:152-167]()

### Parsing Flow

```mermaid
flowchart TD
    JsonParserParse["JsonParser<Char>::Parse (src/json/json-parser.h)"] --> ParseJson["ParseJson (src/json/json-parser.cc)"]
    ParseJson --> TrackedParse["ParseJsonValue<true>() (iterative)"]
    TrackedParse --> BuildObjectArray["BuildJsonObject() / BuildJsonArray()"]
    BuildObjectArray --> MakeString["MakeString(JsonString)"]
    ResultHandle["Result: Handle<Object>"] --> ReviverCheck{"Reviver present?"}
    ReviverCheck -- Yes --> Internalizer["JsonParseInternalizer::Internalize() (src/json/json-parser.cc:147-169)"]
    Internalizer --> InternalizeJsonProperty["InternalizeJsonProperty()"]
```

Sources: [src/json/json-parser.cc:147-169](), [src/json/json-parser.h:219-221]()

### JsonString and Property Keys

`JsonString` ([src/json/json-parser.h:29-98]()) is a lightweight descriptor for a parsed string span. It carries:
- `start`, `length` — byte offsets into the source character array.
- `needs_conversion_` — whether two-byte-to-one-byte downconversion is possible.
- `internalize_` — whether to intern the string (true for property keys).
- `is_index_` — whether the key parsed as an integer index.

Sources: [src/json/json-parser.h:29-98]()

---

## JSON Stringifier

`JSON.stringify` is implemented by `JsonStringifier` ([src/json/json-stringifier.cc:35-35]()). It manages an output buffer that starts as a fixed-size stack-allocated `uint8_t` array and upgrades dynamically.

### Output Buffer Management

The stringifier starts with `one_byte_array_` ([src/json/json-stringifier.cc:40-40]()) on the stack. When this fills, `Extend()` allocates a heap buffer. If a two-byte character is encountered, `ChangeEncoding()` switches the active buffer from `one_byte_ptr_` to `two_byte_ptr_` ([src/json/json-stringifier.cc:170-175]()).

Sources: [src/json/json-stringifier.cc:40-43](), [src/json/json-stringifier.cc:170-175]()

### Serialization Dispatch

```mermaid
flowchart TD
    StringifyCall["JsonStringifier::Stringify"] --> SerializeObject["SerializeObject(obj)"]
    SerializeObject --> SerializeDispatch["Serialize_<deferred_string_key>"]
    SerializeDispatch -- JSArray --> SerializeJSArray["SerializeJSArray()"]
    SerializeDispatch -- JSObject --> SerializeJSObject["SerializeJSObject()"]
    SerializeJSObject --> SerializeProperty["SerializeProperty()"]
    SerializeJSArray --> SerializeElement["SerializeElement()"]
```

Sources: [src/json/json-stringifier.cc:45-46](), [src/json/json-stringifier.cc:61-80]()

### Circular Reference Detection

Circular references are detected during the serialization process by tracking the object stack. `JsonStringifier` uses internal state to manage this recursion check, throwing a `TypeError` if a circular structure is encountered.

Sources: [src/json/json-stringifier.cc:45-63](), [src/json/json-stringifier.cc:791-833]()

---

## Component Relationships Summary

```mermaid
flowchart LR
    BJP["builtins-json.cc"] --> JP["JsonParser\njson-parser.cc"]
    BJP --> JS["JsonStringifier\njson-stringifier.cc"]
    JP -->|"intern keys"| ST["StringTable\nstring-table.cc"]
    JS -->|"escape"| ET["JsonEscapeTable"]
    ST -->|"MakeThin on collision"| MKT["String::MakeThin\nstring.cc"]
    MKT --> FWD["StringForwardingTable"]
```

Sources: [src/json/json-parser.cc](), [src/json/json-stringifier.cc](), [src/objects/string-table.cc](), [src/objects/string.cc]()

---

# Page: Internationalization and Temporal API

# Internationalization and Temporal API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/builtins-temporal.cc](src/builtins/builtins-temporal.cc)
- [src/objects/intl-objects.cc](src/objects/intl-objects.cc)
- [src/objects/intl-objects.h](src/objects/intl-objects.h)
- [src/objects/js-break-iterator.cc](src/objects/js-break-iterator.cc)
- [src/objects/js-collator.cc](src/objects/js-collator.cc)
- [src/objects/js-date-time-format.cc](src/objects/js-date-time-format.cc)
- [src/objects/js-display-names.cc](src/objects/js-display-names.cc)
- [src/objects/js-duration-format.cc](src/objects/js-duration-format.cc)
- [src/objects/js-list-format.cc](src/objects/js-list-format.cc)
- [src/objects/js-locale.cc](src/objects/js-locale.cc)
- [src/objects/js-number-format.cc](src/objects/js-number-format.cc)
- [src/objects/js-plural-rules.cc](src/objects/js-plural-rules.cc)
- [src/objects/js-relative-time-format.cc](src/objects/js-relative-time-format.cc)
- [src/objects/js-segmenter.cc](src/objects/js-segmenter.cc)
- [src/objects/js-temporal-objects-inl.h](src/objects/js-temporal-objects-inl.h)
- [src/objects/js-temporal-objects.cc](src/objects/js-temporal-objects.cc)
- [src/objects/js-temporal-objects.h](src/objects/js-temporal-objects.h)
- [src/objects/js-temporal-objects.tq](src/objects/js-temporal-objects.tq)
- [src/objects/option-utils.cc](src/objects/option-utils.cc)
- [src/objects/option-utils.h](src/objects/option-utils.h)
- [test/unittests/objects/intl-unittest.cc](test/unittests/objects/intl-unittest.cc)

</details>



## Overview

This page documents V8's implementation of two related JavaScript standards:

1.  **ECMAScript Internationalization API (ECMA-402)**: Includes `Intl.Collator`, `Intl.DateTimeFormat`, `Intl.NumberFormat`, `Intl.Locale`, `Intl.PluralRules`, `Intl.RelativeTimeFormat`, `Intl.ListFormat`, `Intl.DisplayNames`, `Intl.Segmenter`, and `Intl.DurationFormat`.
2.  **Temporal API (TC39 Proposal)**: Includes `Temporal.PlainDate`, `Temporal.PlainDateTime`, `Temporal.ZonedDateTime`, `Temporal.Instant`, `Temporal.Duration`, and related types.

The Internationalization (Intl) subsystem relies on the ICU library for locale data and formatting logic. The Temporal subsystem delegates complex date-time arithmetic and parsing to a Rust library (`temporal_rs`) via a C++ binding layer.

---

## Build Configuration

Both subsystems are controlled by compile-time flags in `BUILD.gn`:

| Flag | Guard Symbol | Effect |
| :--- | :--- | :--- |
| `v8_enable_i18n_support` | `V8_INTL_SUPPORT` | Enables all ECMA-402 Intl objects. Required for files in `src/objects/intl-objects.cc`. |
| `v8_enable_temporal` | `V8_TEMPORAL_SUPPORT` | Enables Temporal API objects. |

All ECMA-402 source files verify this support at the top of the file:
[src/objects/js-date-time-format.cc:36-38]()
[src/objects/js-number-format.cc:5-7]()

The `src/objects/DEPS` file (implied by file structure) governs access to the `temporal_rs` Rust headers used by the Temporal implementation:
[src/objects/js-temporal-objects.h:13-19]()

---

## Shared Infrastructure

### ICU Object Wrapping with `Managed<T>`

V8 stores ICU objects within JavaScript objects using the `Managed<T>` wrapper. This allows the C++ heap-allocated ICU structures to be tracked by V8's Garbage Collector. External pointer tags are assigned to these managed objects for security and type safety:
[src/objects/js-temporal-objects.h:56-71]()

### Option Parsing Utilities

ECMA-402 constructors process an `options` object. V8 provides standardized utilities in `src/objects/option-utils.h` to fetch and validate these options:

*   `GetBoolOption`: Retrieves a boolean value [src/objects/js-locale.cc:84-85]().
*   `GetStringOption<T>`: A templated helper that maps string options to internal C++ enums using parallel arrays of allowed strings and enum values [src/objects/js-locale.cc:99-103]().

Example usage in `JSDateTimeFormat` to resolve the hour cycle:
[src/objects/js-date-time-format.cc:112-122]()

### The `Intl` Class

The `Intl` class acts as a central utility hub for internationalization tasks:
*   **Locale Resolution**: `Intl::ResolveLocale` matches requested locales against available ones [src/objects/js-plural-rules.cc:134-137]().
*   **Formatting**: `Intl::ToICUNotation` converts ECMA-402 notation strings to ICU-specific notation objects [src/objects/js-number-format.cc:154-172]().
*   **Case Mapping**: Provides locale-aware conversion logic [src/objects/intl-objects.cc:142-181]().

---

## ECMAScript Internationalization API (ECMA-402)

### Intl API Object Map — JS names to V8/ICU classes

The following diagram bridges the JavaScript API surface to the internal V8 classes and their corresponding ICU dependencies.

Title: Intl API Mapping
```mermaid
graph LR
  subgraph "JavaScript (ECMA-402)"
    A["Intl.Locale"]
    B["Intl.Collator"]
    C["Intl.DateTimeFormat"]
    D["Intl.NumberFormat"]
    E["Intl.PluralRules"]
    F["Intl.DurationFormat"]
  end

  subgraph "V8 Code Entities (src/objects/)"
    A --> JSLocale["JSLocale (js-locale.cc)"]
    B --> JSCollator["JSCollator (js-collator.cc)"]
    C --> JSDateTimeFormat["JSDateTimeFormat (js-date-time-format.cc)"]
    D --> JSNumberFormat["JSNumberFormat (js-number-format.cc)"]
    E --> JSPluralRules["JSPluralRules (js-plural-rules.cc)"]
    F --> JSDurationFormat["JSDurationFormat (js-duration-format.cc)"]
  end

  subgraph "ICU Library (third_party/icu)"
    JSLocale --> IcuLocale["icu::Locale"]
    JSCollator --> IcuCollator["icu::Collator"]
    JSDateTimeFormat --> IcuSDF["icu::SimpleDateFormat"]
    JSNumberFormat --> IcuNF["icu::number::LocalizedNumberFormatter"]
    E --> IcuPR["icu::PluralRules"]
    F --> IcuLF["icu::ListFormatter"]
  end
```
Sources: [src/objects/js-locale.cc:9-34](), [src/objects/js-collator.cc:9-24](), [src/objects/js-date-time-format.cc:5-34](), [src/objects/js-number-format.cc:9-33](), [src/objects/js-plural-rules.cc:9-24](), [src/objects/js-duration-format.cc:9-37]()

### Date and Time Formatting (`JSDateTimeFormat`)

`JSDateTimeFormat` handles the complex mapping between ECMA options (like `year: 'numeric'`) and ICU pattern strings. It uses a `PatternMap` and `PatternItem` system to translate these options:
[src/objects/js-date-time-format.cc:124-179]()

It also manages hour cycle resolution, supporting `h11`, `h12`, `h23`, and `h24` via `GetHourCycle`:
[src/objects/js-date-time-format.cc:112-122]()

### Number Formatting (`JSNumberFormat`)

V8 uses the ICU `NumberFormatter` API. It defines internal enums for styles such as `DECIMAL`, `PERCENT`, `CURRENCY`, and `UNIT` [src/objects/js-number-format.cc:44-46](). It maps JS `SignDisplay` and `CurrencySign` options to ICU's `UNumberSignDisplay`:
[src/objects/js-number-format.cc:120-150]()

---

## Temporal API Implementation

### Architecture: Rust Backend (`temporal_rs`)

V8's Temporal implementation delegates heavy lifting to the `temporal_rs` Rust library. The objects in V8 are primarily wrappers around Rust-managed data.

Title: Temporal Data Flow
```mermaid
graph TD
  subgraph "V8 JavaScript Space"
    JSO["Temporal.PlainDate Object"]
  end

  subgraph "V8 Code Entity Space (C++)"
    JST["JSTemporalPlainDate (js-temporal-objects.h)"]
    MAN["Managed<temporal_rs::PlainDate>"]
  end

  subgraph "Rust Entity Space (temporal_rs)"
    RPD["temporal_rs::PlainDate (struct)"]
    PROV["ZoneInfo64Provider (Provider)"]
  end

  JSO --> JST
  JST -->|wrapped_rust| MAN
  MAN -->|FFI| RPD
  RPD -->|Timezone Lookup| PROV
```
Sources: [src/objects/js-temporal-objects.h:60-62](), [src/objects/js-temporal-objects-inl.h:86-87](), [src/objects/js-temporal-objects.cc:99-101]()

### Object Representation

Temporal objects are defined in Torque and C++ with a `Managed` field pointing to the Rust structure. For example, `JSTemporalInstant` holds a `Managed<temporal_rs::Instant>`:
[src/objects/js-temporal-objects-inl.h:32-35]()

Macros like `DEFINE_ACCESSORS_FOR_RUST_WRAPPER` generate the boilerplate for accessing these Rust structures from C++:
[src/objects/js-temporal-objects-inl.h:75-82]()

### Error Handling and Result Extraction

Since Rust functions return `Result` types, V8 uses `ExtractRustResult` to convert these into C++ `Maybe` handles. If the Rust side returns an error, this helper maps the `temporal_rs::ErrorKind` to the appropriate JavaScript error (e.g., `RangeError`, `TypeError`, `SyntaxError`):
[src/objects/js-temporal-objects.cc:157-183]()

### Temporal Builtins

Built-in functions for Temporal are defined in `src/builtins/builtins-temporal.cc`. They use macros like `TEMPORAL_PROTOTYPE_METHOD1` to unwrap the receiver and arguments before calling the implementation on the `JSTemporal*` class:
[src/builtins/builtins-temporal.cc:43-50]()

For simple property access, `TEMPORAL_GET_RUST` directly invokes a getter on the underlying Rust object and converts the result back to a JavaScript-compatible value (e.g., `Smi` or `Number`):
[src/builtins/builtins-temporal.cc:116-127]()

---

## Duration Formatting

`JSDurationFormat` bridges both Intl and Temporal. It can format `Temporal.Duration` objects using locale-aware settings. It implements the complex `GetDurationUnitOptions` logic to determine how each unit (years, months, etc.) should be displayed:
[src/objects/js-duration-format.cc:91-181]()

It supports multiple styles including `long`, `short`, `narrow`, and `digital`. In `digital` style, it handles specific display defaults for time units:
[src/objects/js-duration-format.cc:115-124]()

Sources: [src/objects/js-temporal-objects.cc:40-183](), [src/objects/js-date-time-format.cc:44-181](), [src/objects/intl-objects.cc:78-181](), [src/objects/js-duration-format.cc:44-181](), [src/objects/js-temporal-objects-inl.h:32-92](), [src/builtins/builtins-temporal.cc:13-127](), [src/objects/js-locale.cc:52-143]()

---

# Page: Regular Expressions

# Regular Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/builtins-constructor-gen.cc](src/builtins/builtins-constructor-gen.cc)
- [src/builtins/builtins-regexp-gen.cc](src/builtins/builtins-regexp-gen.cc)
- [src/builtins/builtins-regexp-gen.h](src/builtins/builtins-regexp-gen.h)
- [src/builtins/builtins-string-gen.cc](src/builtins/builtins-string-gen.cc)
- [src/builtins/builtins-string-gen.h](src/builtins/builtins-string-gen.h)
- [src/builtins/regexp-match.tq](src/builtins/regexp-match.tq)
- [src/builtins/regexp-replace.tq](src/builtins/regexp-replace.tq)
- [src/builtins/regexp.tq](src/builtins/regexp.tq)
- [src/codegen/label.h](src/codegen/label.h)
- [src/objects/js-regexp-inl.h](src/objects/js-regexp-inl.h)
- [src/objects/js-regexp.cc](src/objects/js-regexp.cc)
- [src/objects/js-regexp.h](src/objects/js-regexp.h)
- [src/objects/js-regexp.tq](src/objects/js-regexp.tq)
- [src/regexp/arm/regexp-macro-assembler-arm.cc](src/regexp/arm/regexp-macro-assembler-arm.cc)
- [src/regexp/arm/regexp-macro-assembler-arm.h](src/regexp/arm/regexp-macro-assembler-arm.h)
- [src/regexp/arm64/regexp-macro-assembler-arm64.cc](src/regexp/arm64/regexp-macro-assembler-arm64.cc)
- [src/regexp/arm64/regexp-macro-assembler-arm64.h](src/regexp/arm64/regexp-macro-assembler-arm64.h)
- [src/regexp/experimental/experimental.cc](src/regexp/experimental/experimental.cc)
- [src/regexp/experimental/experimental.h](src/regexp/experimental/experimental.h)
- [src/regexp/ia32/regexp-macro-assembler-ia32.cc](src/regexp/ia32/regexp-macro-assembler-ia32.cc)
- [src/regexp/ia32/regexp-macro-assembler-ia32.h](src/regexp/ia32/regexp-macro-assembler-ia32.h)
- [src/regexp/loong64/regexp-macro-assembler-loong64.cc](src/regexp/loong64/regexp-macro-assembler-loong64.cc)
- [src/regexp/loong64/regexp-macro-assembler-loong64.h](src/regexp/loong64/regexp-macro-assembler-loong64.h)
- [src/regexp/mips64/regexp-macro-assembler-mips64.cc](src/regexp/mips64/regexp-macro-assembler-mips64.cc)
- [src/regexp/mips64/regexp-macro-assembler-mips64.h](src/regexp/mips64/regexp-macro-assembler-mips64.h)
- [src/regexp/ppc/regexp-macro-assembler-ppc.cc](src/regexp/ppc/regexp-macro-assembler-ppc.cc)
- [src/regexp/ppc/regexp-macro-assembler-ppc.h](src/regexp/ppc/regexp-macro-assembler-ppc.h)
- [src/regexp/regexp-ast.cc](src/regexp/regexp-ast.cc)
- [src/regexp/regexp-ast.h](src/regexp/regexp-ast.h)
- [src/regexp/regexp-bytecode-generator-inl.h](src/regexp/regexp-bytecode-generator-inl.h)
- [src/regexp/regexp-bytecode-generator.cc](src/regexp/regexp-bytecode-generator.cc)
- [src/regexp/regexp-bytecode-generator.h](src/regexp/regexp-bytecode-generator.h)
- [src/regexp/regexp-bytecode-peephole.cc](src/regexp/regexp-bytecode-peephole.cc)
- [src/regexp/regexp-bytecode-peephole.h](src/regexp/regexp-bytecode-peephole.h)
- [src/regexp/regexp-bytecodes-inl.h](src/regexp/regexp-bytecodes-inl.h)
- [src/regexp/regexp-bytecodes.h](src/regexp/regexp-bytecodes.h)
- [src/regexp/regexp-code-generator.cc](src/regexp/regexp-code-generator.cc)
- [src/regexp/regexp-code-generator.h](src/regexp/regexp-code-generator.h)
- [src/regexp/regexp-compiler-tonode.cc](src/regexp/regexp-compiler-tonode.cc)
- [src/regexp/regexp-compiler.cc](src/regexp/regexp-compiler.cc)
- [src/regexp/regexp-compiler.h](src/regexp/regexp-compiler.h)
- [src/regexp/regexp-dotprinter.cc](src/regexp/regexp-dotprinter.cc)
- [src/regexp/regexp-error.h](src/regexp/regexp-error.h)
- [src/regexp/regexp-interpreter.cc](src/regexp/regexp-interpreter.cc)
- [src/regexp/regexp-macro-assembler-tracer.cc](src/regexp/regexp-macro-assembler-tracer.cc)
- [src/regexp/regexp-macro-assembler-tracer.h](src/regexp/regexp-macro-assembler-tracer.h)
- [src/regexp/regexp-macro-assembler.cc](src/regexp/regexp-macro-assembler.cc)
- [src/regexp/regexp-macro-assembler.h](src/regexp/regexp-macro-assembler.h)
- [src/regexp/regexp-nodes.h](src/regexp/regexp-nodes.h)
- [src/regexp/regexp-parser.cc](src/regexp/regexp-parser.cc)
- [src/regexp/regexp-result-vector.cc](src/regexp/regexp-result-vector.cc)
- [src/regexp/regexp-result-vector.h](src/regexp/regexp-result-vector.h)
- [src/regexp/regexp.cc](src/regexp/regexp.cc)
- [src/regexp/regexp.h](src/regexp/regexp.h)
- [src/regexp/riscv/regexp-macro-assembler-riscv.cc](src/regexp/riscv/regexp-macro-assembler-riscv.cc)
- [src/regexp/riscv/regexp-macro-assembler-riscv.h](src/regexp/riscv/regexp-macro-assembler-riscv.h)
- [src/regexp/s390/regexp-macro-assembler-s390.cc](src/regexp/s390/regexp-macro-assembler-s390.cc)
- [src/regexp/s390/regexp-macro-assembler-s390.h](src/regexp/s390/regexp-macro-assembler-s390.h)
- [src/regexp/x64/regexp-macro-assembler-x64.cc](src/regexp/x64/regexp-macro-assembler-x64.cc)
- [src/regexp/x64/regexp-macro-assembler-x64.h](src/regexp/x64/regexp-macro-assembler-x64.h)
- [src/runtime/runtime-regexp.cc](src/runtime/runtime-regexp.cc)
- [test/mjsunit/regexp-capture-3.js](test/mjsunit/regexp-capture-3.js)
- [test/mjsunit/regexp-duplicate-named-groups.js](test/mjsunit/regexp-duplicate-named-groups.js)
- [test/mjsunit/regexp-global.js](test/mjsunit/regexp-global.js)
- [test/mjsunit/regexp-modifiers.js](test/mjsunit/regexp-modifiers.js)
- [test/mjsunit/regress/regexp-489358153.js](test/mjsunit/regress/regexp-489358153.js)
- [test/mjsunit/regress/regress-384605103.js](test/mjsunit/regress/regress-384605103.js)
- [test/mjsunit/regress/regress-408820921.js](test/mjsunit/regress/regress-408820921.js)
- [test/mjsunit/regress/regress-426068809.js](test/mjsunit/regress/regress-426068809.js)
- [test/mjsunit/regress/regress-449341185.js](test/mjsunit/regress/regress-449341185.js)
- [test/mjsunit/regress/regress-452681948.js](test/mjsunit/regress/regress-452681948.js)
- [test/unittests/regexp/regexp-unittest.cc](test/unittests/regexp/regexp-unittest.cc)

</details>



This page documents V8's regular expression engine, covering the compilation pipeline, bytecode interpreter, native code generation via Irregexp, and the experimental linear-time engine. For general parsing of JavaScript source text see [Parsing and AST](#2.5). For the builtin function infrastructure that calls into the engine see [Runtime Functions and Builtins](#2.3).

---

## Overview

V8's regexp system routes each `JSRegExp` object through one of three execution paths:

| Path | Type tag | Use case |
|---|---|---|
| **Atom** | `RegExpData::Type::ATOM` | Simple literal string search |
| **Irregexp** | `RegExpData::Type::IRREGEXP` | Full ECMAScript regexps |
| **Experimental** | `RegExpData::Type::EXPERIMENTAL` | Linear-time, no backreferences |

The Irregexp path itself has two sub-modes: bytecode interpretation (default or during tier-up accumulation) and native JIT code (after tier-up or when `v8_flags.regexp_interpret_all` is set).

The central entry points are `RegExp::Compile` and `RegExp::Exec` in [src/regexp/regexp.cc:1-120]().

Sources: [src/regexp/regexp.cc:1-120](), [src/regexp/regexp.h:1-50]()

---

## Compilation Pipeline

**Diagram: High-level compilation dispatch in `RegExp::Compile`**

```mermaid
flowchart TD
    A["RegExp::Compile(pattern, flags)"]
    A --> B{"CompilationCache\nlookup?"}
    B -- "hit" --> Z["return cached JSRegExp"]
    B -- "miss" --> C["RegExpParser::ParseRegExpFromHeapString\nproduces RegExpCompileData + AST"]
    C --> D{"Pattern type?"}
    D -- "flags.kLinear OR\ndefault_to_experimental" --> E["ExperimentalRegExp::Initialize"]
    D -- "simple literal\nno ignore-case\nno sticky" --> F["RegExpImpl::AtomCompile\n(AtomRegExpData)"]
    D -- "single atom,\nno captures" --> F
    D -- "everything else" --> G["RegExpImpl::IrregexpInitialize\n(IrRegExpData)"]
    E --> H["store data on JSRegExp"]
    F --> H
    G --> H
    H --> I["CompilationCache::PutRegExp"]
```

Sources: [src/regexp/regexp.cc:207-307]()

The `RegExpCompileData` structure produced by the parser contains:
- `tree` – the AST root (`RegExpTree*`)
- `capture_count`, `named_captures`
- `error`, `simple` (pure literal?), `contains_anchor`
- `compilation_target` – `kBytecode` or `kNative`

Sources: [src/regexp/regexp-compiler.h:1-50](), [src/regexp/regexp.h:1-100]()

---

## Parsing: `RegExpParser`

`RegExpParser::ParseRegExpFromHeapString` (called from [src/regexp/regexp-parser.cc]()) reads the pattern string and produces an AST rooted at a `RegExpTree*`.

**AST node types** defined in [src/regexp/regexp-ast.h]():

| Class | Represents |
|---|---|
| `RegExpAtom` | Literal string `abc` |
| `RegExpText` | Sequence of atoms and class ranges |
| `RegExpAlternative` | Concatenation: `ab` |
| `RegExpDisjunction` | Alternation: `a|b` |
| `RegExpClassRanges` | Character class `[a-z]` |
| `RegExpQuantifier` | Repetition `*`, `+`, `?`, `{n,m}` |
| `RegExpCapture` | Capturing group `(...)` |
| `RegExpLookaround` | Lookahead/lookbehind `(?=...)` |
| `RegExpBackReference` | Back-reference `\1` |
| `RegExpEmpty` | Empty pattern |

Sources: [src/regexp/regexp-ast.h:1-100](), [src/regexp/regexp-parser.cc:1-100]()

---

## Atom Execution

For patterns that are simple literal strings, `RegExpImpl::AtomCompile` stores an `AtomRegExpData` on the `JSRegExp`. Execution calls `RegExpImpl::AtomExecRaw` which uses a `StringSearch<PChar, SChar>` Boyer-Moore-Horspool search over the flat subject string [src/regexp/regexp.cc:73-83]().

The result is a pair of `(start, end)` indices written into the output registers vector. No backtracking stack is needed.

Sources: [src/regexp/regexp.cc:402-537](), [src/regexp/regexp.cc:73-83]()

---

## Irregexp: AST to Node Network

After parsing, `RegExpImpl::CompileIrregexpFromSource` calls `RegExpImpl::Compile` which:

1. Creates a `RegExpCompiler` object.
2. Calls `RegExpTree::ToNode` on the AST root (implemented in [src/regexp/regexp-compiler-tonode.cc:67-90]()) which recursively converts AST nodes into a network of `RegExpNode` objects.
3. Creates a `RegExpMacroAssembler` (bytecode or native).
4. Calls `RegExpCompiler::Assemble` which walks the node network and emits code [src/regexp/regexp-compiler.cc:101-116]().

**Diagram: AST → node network → code**

```mermaid
flowchart LR
    subgraph "Parsing"
        P["RegExpParser"] --> AST["RegExpTree\n(regexp-ast.h)"]
    end
    subgraph "Graph Building"
        AST --> TN["RegExpTree::ToNode\n(regexp-compiler-tonode.cc)"]
        TN --> NN["RegExpNode network\n(regexp-nodes.h)"]
    end
    subgraph "Code Generation"
        NN --> CA["RegExpCompiler::Assemble\n(regexp-compiler.cc)"]
        CA --> MA["RegExpMacroAssembler\ninterface"]
        MA --> BC["RegExpBytecodeGenerator\n→ bytecode"]
        MA --> NC["NativeRegExpMacroAssembler\n→ machine code"]
    end
```

Sources: [src/regexp/regexp-compiler.cc:313-377](), [src/regexp/regexp-compiler-tonode.cc:67-90](), [src/regexp/regexp-compiler.cc:101-116]()

### `RegExpNode` Hierarchy

Defined in [src/regexp/regexp-nodes.h]():

| Class | Role |
|---|---|
| `TextNode` | Match literal atoms or character class ranges |
| `ActionNode` | Side effects: save position, set register, clear captures, etc. |
| `ChoiceNode` | Alternation with backtracking (guards + alternatives) |
| `LoopChoiceNode` | Specialised choice node for loops |
| `EndNode` | Signals `ACCEPT` or `BACKTRACK` |
| `NegativeSubmatchSuccess` | Terminates a negative lookaround |
| `BackReferenceNode` | Matches previously captured substring |

### `Trace`: Virtualized State

During `Assemble`, code generation passes a `Trace` object through the node network ([src/regexp/regexp-compiler.cc:379-695]()). `Trace` defers expensive state mutations (register stores, position saves) so they are emitted only when actually required. It records:

- `cp_offset_` – pending current-position advance
- Deferred `ActionNode` updates (linked list)
- An optional backtrack target

When the trace becomes non-trivial before a join point, `Trace::Flush` emits the accumulated actions and resets to a trivial state. This lets the compiler emit specialized, compact code per path and share generic code for repeated nodes.

Sources: [src/regexp/regexp-compiler.cc:600-695]()

### Optimizations in the Compiler

- **`QuickCheckDetails`** ([src/regexp/regexp-compiler.h:63-129]()): At choice nodes, the compiler looks ahead up to 4 characters and emits a fast mask-compare check to eliminate alternatives before trying them.
- **`BoyerMooreLookahead`** ([src/regexp/regexp-compiler.h:131-]()): For non-anchored regexps, builds a table to skip ahead in the input string (similar to Boyer-Moore) to find a plausible start position quickly. Active when `kMaxLookaheadForBoyerMoore = 8`.

Sources: [src/regexp/regexp-compiler.h:63-129](), [src/regexp/regexp-compiler.cc:1-100]()

---

## Bytecode System

### Bytecode Definition

All bytecodes are declared via macro lists in [src/regexp/regexp-bytecodes.h:86-325]():

| Macro list | Description |
|---|---|
| `INVALID_BYTECODE_LIST` | `Break` – invalid/sentinel |
| `BASIC_BYTECODE_LIST` | Position/register ops, character checks, jumps, loads |
| `SPECIAL_BYTECODE_LIST` | Multi-character loads, back-references, `Backtrack` |

Each bytecode has typed operands (e.g. `kRegister`, `kOffset`, `kJumpTarget`, `kBitTable`). Bytecodes are 4-byte aligned; operands are packed within 4-byte words according to alignment rules in `CalculateAlignedOffsets` [src/regexp/regexp-bytecodes-inl.h:108-136]().

Selected `BASIC_BYTECODE_LIST` opcodes:

| Bytecode | Purpose |
|---|---|
| `LoadCurrentCharacter(cp_offset, on_failure)` | Load char at offset into `current_char` register |
| `CheckCharacter(c, on_equal)` | Branch if `current_char == c` |
| `CheckBitInTable(on_bit_set, table)` | Branch if `current_char` bit is set in 128-bit table |
| `PushCurrentPosition` / `PopCurrentPosition` | Save/restore position for backtracking |
| `PushBacktrack(label)` | Push a backtrack continuation |
| `Backtrack` | Pop and jump to backtrack continuation |
| `WriteCurrentPositionToRegister(reg, offset)` | Save capture position |
| `Succeed` / `Fail` | Terminal opcodes |
| `GoTo(label)` | Unconditional jump |

Sources: [src/regexp/regexp-bytecodes.h:86-129](), [src/regexp/regexp-bytecodes-inl.h:108-136]()

### `RegExpBytecodeGenerator`

`RegExpBytecodeGenerator` ([src/regexp/regexp-bytecode-generator.h](), [src/regexp/regexp-bytecode-generator.cc]()) implements `RegExpMacroAssembler` and writes bytecodes into a buffer via `BytecodeWriter`. It:

- Emits bytecodes using typed `Emit<bytecode>(args...)` templates [src/regexp/regexp-bytecode-generator.cc:113-127]().
- Tracks `jump_edges_` (map from source offset to target offset) for forward-reference patching [src/regexp/regexp-bytecode-generator.cc:163-168]().
- After the main pass, optionally runs `RegExpBytecodePeephole::OptimizeBytecode`.

Sources: [src/regexp/regexp-bytecode-generator.cc:99-106](), [src/regexp/regexp-bytecode-generator.cc:113-127]()

### Peephole Optimizer

`RegExpBytecodePeephole` ([src/regexp/regexp-bytecode-peephole.cc]()) scans the emitted bytecodes and replaces known sequences (e.g. `LoadCurrentCharacter + CheckCharacter + AdvanceCpAndGoto`) with single peephole opcodes. This reduces dispatch overhead in the interpreter and in native code.

Sources: [src/regexp/regexp-bytecode-peephole.cc:111-174]()

---

## Bytecode Interpreter

`IrregexpInterpreter` ([src/regexp/regexp-interpreter.cc]()) executes bytecodes via `RawMatch<Char>` ([src/regexp/regexp-interpreter.cc:503-]()).

**Diagram: Interpreter execution model**

```mermaid
flowchart TD
    subgraph "RawMatch<Char>"
        START["pc = bytecode->begin()"] --> LOOP["dispatch loop"]
        LOOP --> BC1["BYTECODE handler"]
        BC1 -- "ADVANCE()" --> LOOP
        BC1 -- "SET_PC_FROM_OFFSET(offset)" --> LOOP
        BC1 -- "backtrack_stack.push(label)" --> BS["BacktrackStack"]
        BS -- "Backtrack: pop + jump" --> LOOP
        BC1 -- "Succeed" --> SUCCESS["copy registers to output"]
        BC1 -- "Fail" --> FAIL["return RE_FAILURE"]
        BC1 -- "stack overflow\nor interrupt" --> RETRY["return EXCEPTION/RETRY"]
    end
```

Key internal classes:
- **`BacktrackStack`** ([src/regexp/regexp-interpreter.cc:127-163]()): Uses `base::SmallVector<int, 64>` storing both backtrack PCs and saved integer values. Bounded by `Stack::kMaximumStackSize`.
- **`InterpreterRegisters`** ([src/regexp/regexp-interpreter.cc:170-189]()): Holds output capture registers `[0, output_register_count)` plus internal working registers. Initialized to `kNoMatchValue` (-1).

The dispatch loop supports two modes:
- **Token-threaded** (`V8_USE_COMPUTED_GOTO`): Uses GCC computed-goto (`&&label`) with a dispatch table indexed by bytecode byte for minimal branch overhead [src/regexp/regexp-interpreter.cc:31-36]().
- **Switch-based**: Fallback for compilers without computed-goto support.

Sources: [src/regexp/regexp-interpreter.cc:127-189](), [src/regexp/regexp-interpreter.cc:31-36]()

---

## Native Code Generation (`RegExpMacroAssembler`)

### Abstract Interface

`RegExpMacroAssembler` ([src/regexp/regexp-macro-assembler.h]()) declares the full set of operations that both the bytecode generator and the native assemblers must implement:

- Position operations: `AdvanceCurrentPosition`, `PushCurrentPosition`, `PopCurrentPosition`
- Register operations: `SetRegister`, `PushRegister`, `PopRegister`, `ClearRegisters`
- Character checks: `CheckCharacter`, `CheckCharacterInRange`, `CheckBitInTable`, `CheckNotBackReference`, etc.
- Control flow: `Backtrack`, `Succeed`, `Fail`, `GoTo`, `PushBacktrack`
- String loads: `LoadCurrentCharacter`

Constants:
- `kMaxRegister = 1 << 16`
- `kTableSize = 128` (size of the bit table)

Sources: [src/regexp/regexp-macro-assembler.h:1-100]()

### `NativeRegExpMacroAssembler`

`NativeRegExpMacroAssembler` ([src/regexp/regexp-macro-assembler.cc]()) adds native-code-specific helpers: `CaseInsensitiveCompareUnicode`, `CaseInsensitiveCompareNonUnicode`, `CheckStackGuardState`, and manages the `RegExpStack` pointer.

Sources: [src/regexp/regexp-macro-assembler.cc:1-100]()

### Architecture-Specific Assemblers

**Diagram: `RegExpMacroAssembler` implementation hierarchy**

```mermaid
classDiagram
    class RegExpMacroAssembler {
        <<abstract>>
        +AdvanceCurrentPosition(int by)
        +CheckCharacter(uint32_t c, Label*)
        +Backtrack()
        +Succeed()
        +GetCode(Handle~String~, RegExpFlags)
    }
    class NativeRegExpMacroAssembler {
        +CheckStackGuardState()
        +CaseInsensitiveCompareUnicode()
    }
    class RegExpBytecodeGenerator {
        +Implementation() kBytecodeImplementation
        -BytecodeWriter writer_
    }
    class RegExpMacroAssemblerX64 {
        -MacroAssembler masm_
        -Label entry_label_
        -Label backtrack_label_
    }
    class RegExpMacroAssemblerARM64 {
        -MacroAssembler masm_
    }
    class RegExpMacroAssemblerRISCV {
        -MacroAssembler masm_
    }

    RegExpMacroAssembler <|-- NativeRegExpMacroAssembler
    RegExpMacroAssembler <|-- RegExpBytecodeGenerator
    NativeRegExpMacroAssembler <|-- RegExpMacroAssemblerX64
    NativeRegExpMacroAssembler <|-- RegExpMacroAssemblerARM64
    NativeRegExpMacroAssembler <|-- RegExpMacroAssemblerRISCV
```

Sources: [src/regexp/regexp-macro-assembler.h:1-100](), [src/regexp/x64/regexp-macro-assembler-x64.h:1-100](), [src/regexp/riscv/regexp-macro-assembler-riscv.h:1-100]()

### x64 Register Convention

As documented in [src/regexp/x64/regexp-macro-assembler-x64.cc:22-48]():

| Register | Role |
|---|---|
| `rdx` | Currently loaded character(s) |
| `rdi` | Current position as negative byte offset from string end |
| `rsi` | Pointer to end of input string |
| `rbx` | Tip of backtrack stack |
| `r8` | `InstructionStream` object pointer |
| `rbp` | Frame pointer; used to access capture registers |

The generated function's call signature is:
```cpp
int (*match)(String input_string, int start_index, Address start,
             Address end, int* capture_output_array,
             int num_capture_registers, bool direct_call,
             Isolate* isolate, Address regexp);
```

Sources: [src/regexp/x64/regexp-macro-assembler-x64.cc:22-94]()

---

## Bytecode-to-Native: `RegExpCodeGenerator`

`CodeGenerator` ([src/regexp/regexp-code-generator.h](), [src/regexp/regexp-code-generator.cc]()) translates an existing `TrustedByteArray` of bytecodes into `RegExpMacroAssembler` calls. This is used when `v8_flags.regexp_tier_up` is enabled.

It uses typed `Visit<Bytecode::kName>()` template specialisations [src/regexp/regexp-code-generator.cc:126-130]():

```cpp
VISIT(CheckCharacter, character, on_equal) {
  __ CheckCharacter(character, on_equal);
}
```

A two-pass approach: `PreVisitBytecodes` identifies all jump targets; `VisitBytecodes` emits native code. Jump targets are resolved to `Label` objects [src/regexp/regexp-code-generator.cc:26-64]().

Sources: [src/regexp/regexp-code-generator.cc:26-64](), [src/regexp/regexp-code-generator.cc:126-130]()

---

## Tiering: Bytecode to Native

The logic lives in `RegExpImpl::EnsureCompiledIrregexp` ([src/regexp/regexp.cc:117-121]()) which checks `IrRegExpData` state. When tiering is requested, it promotes from bytecode to native code via `CompileIrregexpFromBytecode` or full re-compilation from source.

`IrRegExpData` stores:
- `code` – native `Code` object or trampoline
- `bytecode` – `TrustedByteArray` when in bytecode mode

Sources: [src/regexp/regexp.cc:108-121](), [src/builtins/builtins-regexp-gen.cc:179-183]()

---

## Execution Dispatch

**Diagram: `RegExp::Exec` dispatch to runtime paths**

```mermaid
flowchart TD
    E["RegExp::Exec(regexp, subject, index,\nresult_offsets_vector)"]
    E --> DT{"data->type_tag()"}
    DT -- "ATOM" --> AE["RegExpImpl::AtomExec\n→ AtomExecRaw\n→ StringSearch"]
    DT -- "IRREGEXP" --> IE["RegExpImpl::IrregexpExec\n→ IrregexpPrepare\n→ IrregexpExecRaw\n→ call Code object or interpreter"]
    DT -- "EXPERIMENTAL" --> EXP["ExperimentalRegExp::Exec\n→ NFA-based linear engine"]
```

Sources: [src/regexp/regexp.cc:73-106]()

`IrregexpExecRaw` ([src/regexp/regexp.cc:96-99]()) either calls the `Code` object directly or tail-calls the interpreter via `RegExpInterpreterTrampoline` generated in [src/builtins/builtins-regexp-gen.cc:32-36]().

Sources: [src/builtins/builtins-regexp-gen.cc:32-36](), [src/regexp/regexp.cc:96-106]()

---

## `RegExpBuiltinsAssembler` (CSA builtins)

[src/builtins/builtins-regexp-gen.cc]() implements the CSA-level builtins for regexp operations:

- `AllocateRegExpResult` – allocates a `JSRegExpResult` array [src/builtins/builtins-regexp-gen.cc:55-148]().
- `FastLoadLastIndexBeforeSmiCheck` / `FastStoreLastIndex` – optimized property access [src/builtins/builtins-regexp-gen.cc:150-169]().
- `LoadRegExpDataFromObject` – extracts `RegExpData` via `LoadTrustedPointerFromObject` [src/builtins/builtins-regexp-gen.cc:179-183]().

Sources: [src/builtins/builtins-regexp-gen.cc:55-183]()

---

## Diagnostics and Tracing

Diagnostic macros in [src/regexp/regexp-compiler.cc:31-88]() enable tracing of the compiler and graph building.

| Flag | Output |
|---|---|
| `v8_flags.trace_regexp_bytecodes` | Per-bytecode interpreter trace [src/regexp/regexp-interpreter.cc:86-101]() |
| `v8_flags.trace_regexp_compiler` | Node emission events [src/regexp/regexp-compiler.cc:31-37]() |
| `v8_flags.trace_regexp_graph_building` | AST-to-node conversion trace [src/regexp/regexp-compiler.cc:64-69]() |

Sources: [src/regexp/regexp-compiler.cc:31-88](), [src/regexp/regexp-interpreter.cc:86-101]()

---

# Page: JavaScript Compilation Pipeline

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

# Page: Compilation Strategy and Pipeline Phases

# Compilation Strategy and Pipeline Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-json.h](include/v8-json.h)
- [src/baseline/baseline-compiler.cc](src/baseline/baseline-compiler.cc)
- [src/builtins/accessors.cc](src/builtins/accessors.cc)
- [src/builtins/accessors.h](src/builtins/accessors.h)
- [src/codegen/compiler.cc](src/codegen/compiler.cc)
- [src/codegen/compiler.h](src/codegen/compiler.h)
- [src/codegen/pending-optimization-table.cc](src/codegen/pending-optimization-table.cc)
- [src/compiler/bytecode-graph-builder.cc](src/compiler/bytecode-graph-builder.cc)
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
- [src/compiler/pipeline.cc](src/compiler/pipeline.cc)
- [src/compiler/pipeline.h](src/compiler/pipeline.h)
- [src/compiler/turbofan-typer.cc](src/compiler/turbofan-typer.cc)
- [src/compiler/turboshaft/phase.h](src/compiler/turboshaft/phase.h)
- [src/compiler/turboshaft/pipelines.cc](src/compiler/turboshaft/pipelines.cc)
- [src/compiler/turboshaft/pipelines.h](src/compiler/turboshaft/pipelines.h)
- [src/compiler/turboshaft/wasm-turboshaft-compiler.cc](src/compiler/turboshaft/wasm-turboshaft-compiler.cc)
- [src/compiler/turboshaft/wasm-turboshaft-compiler.h](src/compiler/turboshaft/wasm-turboshaft-compiler.h)
- [src/compiler/wasm-compiler.cc](src/compiler/wasm-compiler.cc)
- [src/compiler/wasm-compiler.h](src/compiler/wasm-compiler.h)
- [src/deoptimizer/deoptimizer.cc](src/deoptimizer/deoptimizer.cc)
- [src/deoptimizer/deoptimizer.h](src/deoptimizer/deoptimizer.h)
- [src/execution/tiering-manager.cc](src/execution/tiering-manager.cc)
- [src/interpreter/bytecode-array-builder.cc](src/interpreter/bytecode-array-builder.cc)
- [src/interpreter/bytecode-array-builder.h](src/interpreter/bytecode-array-builder.h)
- [src/interpreter/bytecode-generator.cc](src/interpreter/bytecode-generator.cc)
- [src/interpreter/bytecode-generator.h](src/interpreter/bytecode-generator.h)
- [src/interpreter/bytecodes.h](src/interpreter/bytecodes.h)
- [src/interpreter/prototype-assignment-sequence-builder.cc](src/interpreter/prototype-assignment-sequence-builder.cc)
- [src/interpreter/prototype-assignment-sequence-builder.h](src/interpreter/prototype-assignment-sequence-builder.h)
- [src/json/json-parser.cc](src/json/json-parser.cc)
- [src/json/json-parser.h](src/json/json-parser.h)
- [src/logging/counters.cc](src/logging/counters.cc)
- [src/logging/runtime-call-stats.h](src/logging/runtime-call-stats.h)
- [src/objects/elements-kind.cc](src/objects/elements-kind.cc)
- [src/objects/elements-kind.h](src/objects/elements-kind.h)
- [src/objects/elements.h](src/objects/elements.h)
- [src/objects/heap-number-inl.h](src/objects/heap-number-inl.h)
- [src/objects/js-data-object-builder-inl.h](src/objects/js-data-object-builder-inl.h)
- [src/objects/js-data-object-builder.cc](src/objects/js-data-object-builder.cc)
- [src/objects/js-data-object-builder.h](src/objects/js-data-object-builder.h)
- [src/objects/js-function-inl.h](src/objects/js-function-inl.h)
- [src/objects/js-function.cc](src/objects/js-function.cc)
- [src/objects/js-function.h](src/objects/js-function.h)
- [src/objects/property.cc](src/objects/property.cc)
- [src/runtime/runtime-classes.cc](src/runtime/runtime-classes.cc)
- [src/runtime/runtime-compiler.cc](src/runtime/runtime-compiler.cc)
- [src/runtime/runtime-literals.cc](src/runtime/runtime-literals.cc)
- [src/runtime/runtime-test.cc](src/runtime/runtime-test.cc)
- [src/runtime/runtime.cc](src/runtime/runtime.cc)
- [src/wasm/DEPS](src/wasm/DEPS)
- [src/wasm/module-instantiate.h](src/wasm/module-instantiate.h)
- [src/wasm/turboshaft-graph-interface.h](src/wasm/turboshaft-graph-interface.h)
- [src/wasm/wrappers-inl.h](src/wasm/wrappers-inl.h)
- [src/wasm/wrappers.cc](src/wasm/wrappers.cc)
- [src/wasm/wrappers.h](src/wasm/wrappers.h)
- [test/common/wasm/wasm-run-utils.cc](test/common/wasm/wasm-run-utils.cc)
- [test/common/wasm/wasm-run-utils.h](test/common/wasm/wasm-run-utils.h)
- [test/mjsunit/call-intrinsic-fuzzing.js](test/mjsunit/call-intrinsic-fuzzing.js)
- [test/mjsunit/json-parser-double-arrays.js](test/mjsunit/json-parser-double-arrays.js)
- [test/mjsunit/regress-383854199.js](test/mjsunit/regress-383854199.js)
- [test/mjsunit/regress/regress-382867816.js](test/mjsunit/regress/regress-382867816.js)
- [test/mjsunit/regress/regress-397720949.js](test/mjsunit/regress/regress-397720949.js)
- [test/mjsunit/regress/regress-440279755.js](test/mjsunit/regress/regress-440279755.js)
- [test/mjsunit/regress/regress-490640045.js](test/mjsunit/regress/regress-490640045.js)
- [test/mjsunit/regress/regress-499667401.js](test/mjsunit/regress/regress-499667401.js)
- [test/mjsunit/regress/regress-crbug-488426618.js](test/mjsunit/regress/regress-crbug-488426618.js)
- [test/mjsunit/regress/regress-crbug-489893167.js](test/mjsunit/regress/regress-crbug-489893167.js)
- [test/mjsunit/regress/regress-crbug-490058830.js](test/mjsunit/regress/regress-crbug-490058830.js)
- [test/mjsunit/sandbox/regress/regress-501626906.js](test/mjsunit/sandbox/regress/regress-501626906.js)
- [test/unittests/interpreter/bytecode-array-builder-unittest.cc](test/unittests/interpreter/bytecode-array-builder-unittest.cc)
- [test/unittests/objects/dictionary-unittest.cc](test/unittests/objects/dictionary-unittest.cc)

</details>



This page documents V8's tiered compilation strategy, compilation job lifecycle, tier-up triggers, and deoptimization mechanisms. V8 uses a multi-tiered approach to balance startup speed with peak performance, progressively optimizing hot code while keeping compilation costs proportional to execution frequency. The system coordinates tier-up decisions through interrupt budgets and feedback collection, and handles optimization failures through deoptimization.

## Overview of Tiered Compilation Strategy

V8 employs a multi-tiered compilation strategy to balance startup speed with peak runtime performance. Code progresses through execution tiers based on runtime hotness signals tracked through interrupt budgets and feedback collection.

### Execution Tiers

| Tier | Name | Compilation Time | Execution Speed | Purpose |
|------|------|------------------|-----------------|---------|
| 0 | Ignition | ~10µs | 100x slower than native | Immediate execution, collects feedback |
| 1 | Sparkplug | ~100µs | 5-10x slower than native | Fast native code, no optimization |
| 2 | Maglev | ~1ms | 2-3x slower than native | Quick optimizations, type specialization |
| 3 | Turboshaft | ~10-100ms | Near-native speed | Aggressive optimizations, inlining |

### Tier-Up Flow

Title: Tiered Compilation Flow with Tier-Up Triggers
```mermaid
flowchart TD
    JS["JavaScript Source"]
    
    subgraph Tier0["Tier 0: Ignition Interpreter"]
        Parse["Parser → BytecodeGenerator"]
        Execute["interpreter::Interpreter::Run()"]
        Budget0["Interrupt Budget Check<br/>v8_flags.interrupt_budget"]
    end
    
    subgraph Tier1["Tier 1: Sparkplug Baseline"]
        BaselineCompile["baseline::BaselineCompiler::Generate()"]
        BaselineExecute["Execute Baseline Code"]
        Budget1["Interrupt Budget Check<br/>v8_flags.interrupt_budget_for_sparkplug"]
    end
    
    subgraph Tier2["Tier 2: Maglev Mid-Tier"]
        MaglevCompile["maglev::MaglevCompilationJob"]
        MaglevExecute["Execute Maglev Code"]
        Budget2["Interrupt Budget Check<br/>v8_flags.invocation_count_for_maglev"]
    end
    
    subgraph Tier3["Tier 3: Turboshaft Optimizer"]
        TurboshaftCompile["compiler::turboshaft::Pipeline"]
        TurboshaftExecute["Execute Turboshaft Code"]
    end
    
    Deopt["Deoptimizer::DeoptimizeFunction()<br/>Falls back to Ignition"]
    
    JS --> Parse
    Parse --> Execute
    Execute --> Budget0
    Budget0 -->|"Hot"| BaselineCompile
    BaselineCompile --> BaselineExecute
    BaselineExecute --> Budget1
    Budget1 -->|"Hotter"| MaglevCompile
    MaglevCompile --> MaglevExecute
    MaglevExecute --> Budget2
    Budget2 -->|"Very Hot"| TurboshaftCompile
    TurboshaftCompile --> TurboshaftExecute
    
    TurboshaftExecute -.->|"Assumption violated"| Deopt
    MaglevExecute -.->|"Assumption violated"| Deopt
    Deopt -.-> Execute
```

The `TieringManager` [src/execution/tiering-manager.cc:58-700]() coordinates tier-up decisions by:
1. Tracking interrupt budgets for each function via `JSFunction::raw_feedback_cell()` [src/objects/js-function-inl.h:120-140]().
2. Detecting hot functions through budget exhaustion in `Runtime_BytecodeBudgetInterrupt` [src/runtime/runtime-compiler.cc:139-164]().
3. Scheduling compilation jobs via `Compiler::CompileOptimized` [src/codegen/compiler.cc:1042-1060]().
4. Installing optimized code when ready via `Runtime_InstallBaselineCode` [src/runtime/runtime-compiler.cc:166-173]() or specific optimization finalizers.

Sources:
- [src/execution/tiering-manager.cc:58-700]()
- [src/objects/js-function-inl.h:1-100]()
- [src/codegen/compiler.cc:1-1060]()
- [src/runtime/runtime-compiler.cc:139-173]()

## Compilation Job Lifecycle

V8 uses a job-based abstraction for compilation, with distinct job types for unoptimized (bytecode/baseline) and optimized (Maglev/Turboshaft) compilation. Each job progresses through well-defined states.

### Job State Machine

Title: Compilation Job State Progression
```mermaid
stateDiagram-v2
    [*] --> kReadyToPrepare: Create Job
    
    kReadyToPrepare --> kReadyToExecute: PrepareJob()
    kReadyToExecute --> kReadyToFinalize: ExecuteJob()
    kReadyToFinalize --> kSucceeded: FinalizeJob()
    kReadyToFinalize --> kFailed: FinalizeJob() fails
    
    kReadyToPrepare --> kFailed: Bailout
    kReadyToExecute --> kFailed: Bailout
    
    kSucceeded --> [*]
    kFailed --> [*]
    
    note right of kReadyToPrepare
        Main thread
        Parse, setup
    end note
    
    note right of kReadyToExecute
        Background thread
        Build graph, optimize
    end note
    
    note right of kReadyToFinalize
        Main thread
        Install code
    end note
```

### Unoptimized Compilation Jobs

`UnoptimizedCompilationJob` [src/codegen/compiler.cc:373-402]() handles bytecode and baseline compilation:

```cpp
class UnoptimizedCompilationJob : public CompilationJob {
  // PrepareJobImpl() - parse and analyze (main thread)
  // ExecuteJobImpl() - generate bytecode (background)
  // FinalizeJobImpl() - install on SharedFunctionInfo (main thread)
};
```

**Key implementations:**
- `InterpreterCompilationJob` handles generation via `BytecodeGenerator` [src/interpreter/bytecode-generator.cc:59-125]().
- `BaselineCompiler` [src/baseline/baseline-compiler.cc:5-60]() generates baseline code for Sparkplug.

Sources:
- [src/codegen/compiler.cc:373-402]()
- [src/interpreter/bytecode-generator.cc:59-125]()
- [src/baseline/baseline-compiler.cc:5-60]()

### Optimized Compilation Jobs

`OptimizedCompilationJob` [src/codegen/compiler.cc:436-465]() handles Maglev and Turboshaft compilation:

```cpp
class OptimizedCompilationJob : public CompilationJob {
  Status PrepareJob(Isolate* isolate);     // main thread
  Status ExecuteJob(RuntimeCallStats*, LocalIsolate*);  // background
  Status FinalizeJob(Isolate* isolate);    // main thread
};
```

**Key implementations:**
- `maglev::MaglevCompilationJob` [src/codegen/compiler.cc:77-78]() - mid-tier optimization.
- `TurboshaftCompilationJob` [src/compiler/pipeline.cc:160-176]() - top-tier optimization using the `PipelineImpl` and `turboshaft::Pipeline` [src/compiler/turboshaft/pipelines.cc:1-100]().

Sources:
- [src/codegen/compiler.cc:436-465]()
- [src/compiler/pipeline.cc:160-176]()
- [src/compiler/turboshaft/pipelines.cc:1-100]()

### Job Execution Flow

Title: Compilation Job Execution Infrastructure
```mermaid
flowchart TD
    Request["Tier-up Request<br/>TieringManager detects hot function"]
    
    subgraph MainThread["Main Thread"]
        Prepare["PrepareJob(isolate)<br/>- Parse source<br/>- Initialize data structures<br/>- Setup JSHeapBroker"]
        Schedule["OptimizingCompileDispatcher::QueueForOptimization()"]
        Finalize["FinalizeJob(isolate)<br/>- Install Code object<br/>- Update FeedbackVector<br/>- Register dependencies"]
    end
    
    subgraph BackgroundThread["Background Thread"]
        Execute["ExecuteJob(local_isolate)<br/>- Build graph<br/>- Run optimization phases<br/>- Generate instructions"]
        RegAlloc["Register allocation"]
        CodeGen["Code generation"]
    end
    
    Success["Function->code() points to optimized code"]
    
    Request --> Prepare
    Prepare --> Schedule
    Schedule --> Execute
    Execute --> RegAlloc
    RegAlloc --> CodeGen
    CodeGen --> Finalize
    Finalize --> Success
```

The `OptimizingCompileDispatcher` [src/compiler-dispatcher/optimizing-compile-dispatcher.h:1-100]() manages background compilation by maintaining a queue and spawning workers to call `ExecuteJob` [src/codegen/compiler.cc:445-450]().

Sources:
- [src/codegen/compiler.cc:373-465]()
- [src/compiler-dispatcher/optimizing-compile-dispatcher.h:1-100]()
- [src/compiler/pipeline.cc:506-520]()

## Tier-Up Triggers and Interrupt Budgets

V8 uses interrupt budgets to detect hot functions. Each function tracks its own budget in the `FeedbackCell` accessible via `JSFunction` [src/objects/js-function-inl.h:1-100]().

### Interrupt Budget System

Title: Interrupt Budget Flow
```mermaid
flowchart TD
    FunctionCall["Function Call"]
    
    subgraph BudgetCheck["Budget Check (Every Loop/Call)"]
        CheckBudget["Check JSFunction.raw_feedback_cell().interrupt_budget()"]
        Decrement["Decrement budget by execution cost"]
        Compare["Budget <= 0?"]
    end
    
    subgraph TierUp["Tier-Up Decision"]
        RuntimeCall["Runtime_BytecodeBudgetInterrupt_*()"]
        TieringManager["TieringManager::OnInterruptTick()"]
        DecideTier["Decide target tier based on:<br/>- Current tier<br/>- Feedback vector state<br/>- Function size<br/>- Flags"]
    end
    
    subgraph Compile["Schedule Compilation"]
        QueueJob["Create compilation job"]
        Background["Queue for background compilation"]
        Install["Install code when ready"]
    end
    
    Continue["Continue execution"]
    
    FunctionCall --> CheckBudget
    CheckBudget --> Decrement
    Decrement --> Compare
    Compare -->|"Budget positive"| Continue
    Compare -->|"Budget exhausted"| RuntimeCall
    RuntimeCall --> TieringManager
    TieringManager --> DecideTier
    DecideTier --> QueueJob
    QueueJob --> Background
    Background --> Install
    Install --> Continue
```

Budget exhaustion triggers `Runtime_BytecodeBudgetInterrupt` [src/runtime/runtime-compiler.cc:139-164](), which invokes the `TieringManager` to evaluate if the function should be promoted to a higher tier.

Sources:
- [src/execution/tiering-manager.cc:58-700]()
- [src/objects/js-function-inl.h:1-100]()
- [src/runtime/runtime-compiler.cc:139-164]()

## Deoptimization Mechanisms

Optimized code makes speculative assumptions based on feedback. When these are violated, the engine performs a deoptimization to return to unoptimized code.

### Deoptimization Triggers

Title: Deoptimization Trigger Points
```mermaid
flowchart TD
    OptCode["Optimized Code Execution"]
    
    subgraph Checks["Runtime Checks in Optimized Code"]
        TypeCheck["Type check fails<br/>(expected String, got Number)"]
        MapCheck["Map check fails<br/>(object shape changed)"]
        BoundsCheck["Bounds check fails<br/>(array access out of bounds)"]
    end
    
    subgraph Deopt["Deoptimization Process"]
        DeoptBuiltin["Deoptimizer::DeoptimizeFunction()"]
        FindDeoptInfo["Lookup deoptimization info"]
        RecreateFrames["Recreate interpreter frames"]
    end
    
    Ignition["Resume in Ignition interpreter"]
    
    OptCode --> TypeCheck
    OptCode --> MapCheck
    OptCode --> BoundsCheck
    
    TypeCheck --> DeoptBuiltin
    MapCheck --> DeoptBuiltin
    BoundsCheck --> DeoptBuiltin
    
    DeoptBuiltin --> FindDeoptInfo
    FindDeoptInfo --> RecreateFrames
    RecreateFrames --> Ignition
```

### Deoptimization Types

**Eager Deoptimization** [src/deoptimizer/deoptimizer.cc:114-116]():
- Triggered by failed runtime checks within the optimized code itself.
- The `Deoptimizer` uses `FrameWriter` [src/deoptimizer/deoptimizer.cc:127-160]() to reconstruct the stack frames for the interpreter.

**Lazy Deoptimization** [src/deoptimizer/deoptimizer.cc:110-113]():
- Triggered when an external event (like a Map transition or dependency change) invalidates the code.
- Control returns to the interpreter at the next safepoint or return.

Sources:
- [src/deoptimizer/deoptimizer.cc:1-200]()
- [src/runtime/runtime-test.cc:24-25]()

## Pipeline Phases Overview

The compilation pipeline consists of phases that transform code from high-level IR to machine code.

### Turboshaft Pipeline Structure

The Turboshaft pipeline [src/compiler/turboshaft/pipelines.cc:1-100]() uses a phase-based architecture:

Title: Turboshaft Pipeline Phases
```mermaid
flowchart TD
    Input["JavaScript bytecode or Maglev IR"]
    
    subgraph Frontend["Frontend"]
        BuildGraph["turboshaft::BuildGraphPhase<br/>→ turboshaft::Graph"]
    end
    
    subgraph Optimization["Optimization Phases"]
        MachineLower["turboshaft::MachineLoweringPhase"]
        Optimize["turboshaft::CodeEliminationAndSimplificationPhase"]
        LoopOpt["turboshaft::LoopUnrollingPhase"]
    end
    
    subgraph Backend["Backend"]
        InstrSel["turboshaft::InstructionSelectionPhase"]
        RegAlloc["Register Allocation"]
        CodeGen["Code Generation"]
    end
    
    Output["Code object"]
    
    Input --> BuildGraph
    BuildGraph --> MachineLower
    MachineLower --> Optimize
    Optimize --> LoopOpt
    LoopOpt --> InstrSel
    InstrSel --> RegAlloc
    RegAlloc --> CodeGen
    CodeGen --> Output
```

### Phase Execution Infrastructure

Each phase is executed by `PipelineImpl::Run<Phase>()` [src/compiler/pipeline.cc:165-166](). Phases are defined in the `turboshaft` namespace and operate on a graph-based IR [src/compiler/turboshaft/phase.h:1-118](). The `PipelineImpl` [src/compiler/pipeline.cc:160-176]() manages the transition between Turbofan and Turboshaft IRs where necessary.

Sources:
- [src/compiler/pipeline.cc:1-500]()
- [src/compiler/turboshaft/phase.h:1-118]()
- [src/compiler/turboshaft/pipelines.cc:1-100]()

## WebAssembly Compilation Pipeline

WebAssembly uses a similar but distinct pipeline, often utilizing the `turboshaft` backend for optimized code [src/compiler/wasm-compiler.cc:1-137]().

### Wasm Pipeline Architecture

Title: WebAssembly Compilation Flow
```mermaid
flowchart TD
    WasmModule["WebAssembly Module"]
    
    subgraph Frontend["Wasm Frontend"]
        BuildGraph["WasmWrapperTSGraphBuilder"]
    end
    
    subgraph Optimize["Optimization Pipeline"]
        WasmOpt["turboshaft::WasmOptimizePhase"]
        WasmLower["turboshaft::WasmLoweringPhase"]
    end
    
    subgraph Backend["Backend"]
        InstrSelect["Instruction selection"]
        CodeGen["Code generation"]
    end
    
    WasmCode["WasmCode object"]
    
    WasmModule --> BuildGraph
    BuildGraph --> WasmOpt
    WasmOpt --> WasmLower
    WasmLower --> InstrSelect
    InstrSelect --> CodeGen
    CodeGen --> WasmCode
```

The `WasmWrapperTSGraphBuilder` [src/wasm/wrappers.cc:51-52]() and `BuildWasmWrapper` [src/wasm/wrappers.cc:39-43]() handle the creation of Turboshaft graphs for various Wasm call types (JS-to-Wasm, Wasm-to-JS).

Sources:
- [src/compiler/wasm-compiler.cc:1-137]()
- [src/wasm/wrappers.cc:1-72]()
- [src/wasm/wrappers-inl.h:1-100]()

---

# Page: Maglev Mid-Tier Compiler

# Maglev Mid-Tier Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/operation.h](src/common/operation.h)
- [src/compiler/backend/code-generator.cc](src/compiler/backend/code-generator.cc)
- [src/compiler/backend/code-generator.h](src/compiler/backend/code-generator.h)
- [src/compiler/turboshaft/turbolev-graph-builder.cc](src/compiler/turboshaft/turbolev-graph-builder.cc)
- [src/maglev/hamt.h](src/maglev/hamt.h)
- [src/maglev/maglev-basic-block.h](src/maglev/maglev-basic-block.h)
- [src/maglev/maglev-code-generator.cc](src/maglev/maglev-code-generator.cc)
- [src/maglev/maglev-compiler.cc](src/maglev/maglev-compiler.cc)
- [src/maglev/maglev-deopt-frame-visitor.h](src/maglev/maglev-deopt-frame-visitor.h)
- [src/maglev/maglev-graph-builder.cc](src/maglev/maglev-graph-builder.cc)
- [src/maglev/maglev-graph-builder.h](src/maglev/maglev-graph-builder.h)
- [src/maglev/maglev-graph-labeller.h](src/maglev/maglev-graph-labeller.h)
- [src/maglev/maglev-graph-optimizer.cc](src/maglev/maglev-graph-optimizer.cc)
- [src/maglev/maglev-graph-optimizer.h](src/maglev/maglev-graph-optimizer.h)
- [src/maglev/maglev-graph-printer.cc](src/maglev/maglev-graph-printer.cc)
- [src/maglev/maglev-graph-printer.h](src/maglev/maglev-graph-printer.h)
- [src/maglev/maglev-graph-processor.h](src/maglev/maglev-graph-processor.h)
- [src/maglev/maglev-graph.h](src/maglev/maglev-graph.h)
- [src/maglev/maglev-inlining.cc](src/maglev/maglev-inlining.cc)
- [src/maglev/maglev-inlining.h](src/maglev/maglev-inlining.h)
- [src/maglev/maglev-interpreter-frame-state.cc](src/maglev/maglev-interpreter-frame-state.cc)
- [src/maglev/maglev-interpreter-frame-state.h](src/maglev/maglev-interpreter-frame-state.h)
- [src/maglev/maglev-ir-inl.h](src/maglev/maglev-ir-inl.h)
- [src/maglev/maglev-ir.cc](src/maglev/maglev-ir.cc)
- [src/maglev/maglev-ir.h](src/maglev/maglev-ir.h)
- [src/maglev/maglev-kna-processor.h](src/maglev/maglev-kna-processor.h)
- [src/maglev/maglev-known-node-aspects.cc](src/maglev/maglev-known-node-aspects.cc)
- [src/maglev/maglev-known-node-aspects.h](src/maglev/maglev-known-node-aspects.h)
- [src/maglev/maglev-phi-representation-selector.cc](src/maglev/maglev-phi-representation-selector.cc)
- [src/maglev/maglev-phi-representation-selector.h](src/maglev/maglev-phi-representation-selector.h)
- [src/maglev/maglev-post-hoc-optimizations-processors.h](src/maglev/maglev-post-hoc-optimizations-processors.h)
- [src/maglev/maglev-range-analysis.h](src/maglev/maglev-range-analysis.h)
- [src/maglev/maglev-reducer-inl.h](src/maglev/maglev-reducer-inl.h)
- [src/maglev/maglev-reducer.h](src/maglev/maglev-reducer.h)
- [src/maglev/maglev-regalloc.cc](src/maglev/maglev-regalloc.cc)
- [src/maglev/maglev-regalloc.h](src/maglev/maglev-regalloc.h)
- [test/mjsunit/maglev-470137280.js](test/mjsunit/maglev-470137280.js)
- [test/mjsunit/maglev/truncate-int32-many-uses.js](test/mjsunit/maglev/truncate-int32-many-uses.js)
- [test/mjsunit/maglev/truncate-int32.js](test/mjsunit/maglev/truncate-int32.js)
- [test/mjsunit/regress/regress-486945364-1.js](test/mjsunit/regress/regress-486945364-1.js)
- [test/mjsunit/regress/regress-486945364.js](test/mjsunit/regress/regress-486945364.js)
- [test/mjsunit/turbolev/regress-464504276.js](test/mjsunit/turbolev/regress-464504276.js)
- [test/mjsunit/turbolev/regress-465696601.js](test/mjsunit/turbolev/regress-465696601.js)
- [test/mjsunit/turbolev/regress-478126029.js](test/mjsunit/turbolev/regress-478126029.js)
- [test/mjsunit/turbolev/regress-482084211.js](test/mjsunit/turbolev/regress-482084211.js)
- [test/mjsunit/turbolev/regress-489689984.js](test/mjsunit/turbolev/regress-489689984.js)
- [test/unittests/maglev/hamt-unittest.cc](test/unittests/maglev/hamt-unittest.cc)

</details>



## Purpose and Scope

Maglev is V8's mid-tier optimizing compiler that generates optimized machine code from JavaScript bytecode. It sits between the Sparkplug baseline compiler and the Turboshaft optimizing compiler in V8's tiered compilation strategy. Maglev provides a balance between fast compilation time and moderate code optimization, targeting functions that are "hot" but not "extremely hot."

For information about the overall JavaScript compilation pipeline and tiering decisions, see [JavaScript Compilation Pipeline](#3). For the top-tier optimizing compiler, see [Turboshaft Optimizing Compiler](#3.3).

This document covers:
- Graph-based IR construction from bytecode
- Optimization passes and known node aspects
- Phi representation selection and untagging
- Function inlining
- Register allocation
- Machine code generation and deoptimization

---

## Compilation Pipeline Overview

The Maglev compilation process consists of several sequential phases that transform bytecode into optimized machine code.

### High-Level Pipeline

```mermaid
graph TB
    BYTECODE["Bytecode Array"]
    
    subgraph "Graph Building"
        BUILDER["MaglevGraphBuilder"]
        FRAME["InterpreterFrameState"]
        MERGER["MergePointInterpreterFrameState"]
    end
    
    subgraph "Initial Optimizations"
        KNA["KnownNodeAspects"]
        REDUCER["MaglevReducer"]
    end
    
    subgraph "Inlining"
        INLINE["MaglevInliner"]
        CALLSITE["Call Site Selection"]
    end
    
    subgraph "Post-Inlining"
        RECOMPUTE["Recompute KNA & Phi Hints"]
        OPTIMIZER["MaglevGraphOptimizer"]
    end
    
    subgraph "Phi Representation"
        PHISEL["MaglevPhiRepresentationSelector"]
        UNTAG["Phi Untagging"]
    end
    
    subgraph "Register Allocation"
        REGALLOC["StraightForwardRegisterAllocator"]
        SPILL["Spill Resolution"]
    end
    
    subgraph "Code Generation"
        CODEGEN["MaglevCodeGenerator"]
        DEOPT["Deoptimization Info"]
    end
    
    BYTECODE --> BUILDER
    BUILDER --> FRAME
    FRAME --> MERGER
    MERGER --> KNA
    KNA --> REDUCER
    REDUCER --> INLINE
    INLINE --> CALLSITE
    CALLSITE --> RECOMPUTE
    RECOMPUTE --> OPTIMIZER
    OPTIMIZER --> PHISEL
    PHISEL --> UNTAG
    UNTAG --> REGALLOC
    REGALLOC --> SPILL
    SPILL --> CODEGEN
    CODEGEN --> DEOPT
    DEOPT --> MACHINECODE["Machine Code"]
```

**Pipeline Phases in MaglevCompiler**

Sources: [src/maglev/maglev-compiler.cc:70-190]()

---

## Graph Building

The `MaglevGraphBuilder` constructs a control-flow graph (CFG) from bytecode, where each basic block contains a sequence of IR nodes representing operations.

### MaglevGraphBuilder Architecture

```mermaid
graph TB
    subgraph "Input"
        BYTECODE["BytecodeArray"]
        FEEDBACK["FeedbackVector"]
        BROKER["JSHeapBroker"]
    end
    
    subgraph "MaglevGraphBuilder"
        ITERATOR["BytecodeArrayIterator"]
        FRAMESTATE["InterpreterFrameState"]
        UNIT["MaglevCompilationUnit"]
        
        VISIT["VisitSingleBytecode()"]
        ADDNODE["AddNewNode()"]
        REDUCER["MaglevReducer"]
    end
    
    subgraph "Graph Structure"
        GRAPH["Graph"]
        BLOCK["BasicBlock"]
        MERGE["MergePointInterpreterFrameState"]
        JUMPTAR["jump_targets_"]
    end
    
    subgraph "Frame State Management"
        CURRENT["current_interpreter_frame_"]
        KNOWN["KnownNodeAspects"]
        VOBJECTS["VirtualObjectList"]
    end
    
    BYTECODE --> ITERATOR
    FEEDBACK --> BROKER
    BROKER --> UNIT
    
    ITERATOR --> VISIT
    VISIT --> FRAMESTATE
    FRAMESTATE --> CURRENT
    CURRENT --> KNOWN
    KNOWN --> VOBJECTS
    
    VISIT --> ADDNODE
    ADDNODE --> REDUCER
    REDUCER --> BLOCK
    BLOCK --> GRAPH
    
    FRAMESTATE --> MERGE
    MERGE --> JUMPTAR
    JUMPTAR --> GRAPH
```

**Graph Builder Core Components**

The `MaglevGraphBuilder` maintains an `InterpreterFrameState` that tracks the current value of each register and accumulator, along with known type information and maps.

| Component | Purpose | Key File |
|-----------|---------|----------|
| `MaglevGraphBuilder` | Main graph construction orchestrator | [src/maglev/maglev-graph-builder.h:84-208]() |
| `InterpreterFrameState` | Tracks register values and known aspects | [src/maglev/maglev-interpreter-frame-state.h:35-104]() |
| `MergePointInterpreterFrameState` | Merges frame states at control flow joins | [src/maglev/maglev-interpreter-frame-state.h:200-424]() |
| `KnownNodeAspects` | Stores type info, maps, constants | [src/maglev/maglev-known-node-aspects.h:100-104]() |

Sources: [src/maglev/maglev-graph-builder.h:114-118](), [src/maglev/maglev-graph-builder.cc:162-184](), [src/maglev/maglev-interpreter-frame-state.h:35-104](), [src/maglev/maglev-interpreter-frame-state.h:200-424](), [src/maglev/maglev-known-node-aspects.h:100-104]()

### Bytecode Iteration and Node Creation

Each bytecode has a corresponding `Visit` method (e.g., `VisitLdar`, `VisitAdd`, `VisitCallProperty`) that emits appropriate IR nodes. The builder attempts to optimize during construction using the `MaglevReducer`.

Example bytecode handler structure:
```cpp
VisitAdd() 
  → TryFoldInt32Add() [reducer]
  → AddNewNode<Int32Add>() or AddNewNode<GenericAdd>()
  → SetAccumulator()
```

Sources: [src/maglev/maglev-graph-builder.cc:114-118](), [src/maglev/maglev-reducer-inl.h:107-134]()

### Control Flow and Merge States

Maglev builds merge states at control flow join points (loop headers, if-statement joins) where multiple execution paths converge. When the builder encounters a jump target with multiple predecessors, it creates a `MergePointInterpreterFrameState` that:
1. Creates `Phi` nodes for live registers that differ between predecessors.
2. Merges `KnownNodeAspects` (type information, maps) via `CloneKnownNodeAspects` or `TakeKnownNodeAspects`.
3. Handles virtual object merging for escape analysis.

Sources: [src/maglev/maglev-interpreter-frame-state.cc:36-58](), [src/maglev/maglev-interpreter-frame-state.cc:61-91]()

---

## IR Operations and Nodes

Maglev's intermediate representation consists of typed nodes in static single assignment (SSA) form. The IR is strongly typed with explicit value representations.

### Node Hierarchy

```mermaid
graph TB
    NODEBASE["NodeBase"]
    
    VALUENODE["ValueNode"]
    
    CONTROLNODE["ControlNode"]
    
    subgraph "Value Node Types"
        CONSTANT["Constant Nodes<br/>SmiConstant<br/>Float64Constant"]
        CONVERSION["Conversion Nodes<br/>CheckedSmiUntag<br/>Int32ToNumber"]
        INT32OPS["Int32 Operations<br/>Int32Add<br/>Int32Compare"]
        FLOAT64OPS["Float64 Operations<br/>Float64Add<br/>Float64Compare"]
        GENERIC["Generic Operations<br/>GenericAdd<br/>GenericEqual"]
        PHI["Phi"]
    end
    
    subgraph "Control Node Types"
        BRANCH["Branch Nodes<br/>BranchIfSmi<br/>BranchIfInt32Compare"]
        JUMP["Jump Nodes<br/>Jump<br/>JumpLoop"]
        TERMINAL["Terminal<br/>Return<br/>Deopt"]
    end
    
    NODEBASE --> VALUENODE
    NODEBASE --> CONTROLNODE
    
    VALUENODE --> CONSTANT
    VALUENODE --> CONVERSION
    VALUENODE --> INT32OPS
    VALUENODE --> FLOAT64OPS
    VALUENODE --> GENERIC
    VALUENODE --> PHI
    
    CONTROLNODE --> BRANCH
    CONTROLNODE --> JUMP
    CONTROLNODE --> TERMINAL
```

**Node Type Definitions**

Sources: [src/maglev/maglev-ir.h:96-118](), [src/maglev/maglev-ir.h:128-149](), [src/maglev/maglev-ir.h:150-167](), [src/maglev/maglev-ir.h:174-184](), [src/maglev/maglev-ir.h:189-192]()

### Value Representations

Maglev uses explicit value representations to track the runtime type of values, enabling unboxed arithmetic and reducing tagging/untagging overhead.

| Representation | Description | Example Nodes |
|----------------|-------------|---------------|
| `kTagged` | SMI or HeapObject pointer | `Constant`, `LoadTaggedField` |
| `kInt32` | 32-bit signed integer (unboxed) | `Int32Add`, `CheckedSmiUntag` |
| `kUint32` | 32-bit unsigned integer | `Uint32Constant` |
| `kFloat64` | 64-bit IEEE float (unboxed) | `Float64Add`, `Float64Constant` |
| `kHoleyFloat64` | Float64 or hole (for arrays) | `HoleyFloat64Constant` |
| `kIntPtr` | Pointer-sized integer | `IntPtrConstant` |

Sources: [src/compiler/turboshaft/turbolev-graph-builder.cc:84-103]()

---

## Optimization Passes

### MaglevReducer and Known Node Aspects

The `MaglevReducer` is the core optimization framework. It tracks `KnownNodeAspects` which stores `NodeInfo` for each `ValueNode`, including `NodeType`, possible maps, and alternative representations.

Sources: [src/maglev/maglev-reducer.h:28-121](), [src/maglev/maglev-known-node-aspects.h:100-104]()

### MaglevGraphOptimizer

The `MaglevGraphOptimizer` performs peephole optimizations after inlining. It leverages the `MaglevReducer` to perform constant folding, strength reduction, and branch folding.

| Optimization | Description | Implementation |
|--------------|-------------|----------------|
| Constant folding | Evaluate constant operations | [src/maglev/maglev-graph-optimizer.cc:166-182]() |
| CSE | Common Subexpression Elimination | [src/maglev/maglev-reducer-inl.h:123-134]() |
| Range Analysis | Integer range tracking | [src/maglev/maglev-graph-optimizer.cc:156-164]() |

Sources: [src/maglev/maglev-graph-optimizer.cc:100-150](), [src/maglev/maglev-reducer-inl.h:123-134]()

---

## Phi Representation Selection

The `MaglevPhiRepresentationSelector` attempts to untag phi nodes to use Int32 or Float64 representation directly, avoiding boxing/unboxing overhead in loops.

Sources: [src/maglev/maglev-phi-representation-selector.cc:66-115]()

### Loop Phi Handling

To avoid repeated untagging in every loop iteration, Maglev can hoist the untagging operation to the loop pre-header. This is managed by `CanHoistUntaggingTo` and specialized handling for loop headers in `PreProcessBasicBlock`.

Sources: [src/maglev/maglev-phi-representation-selector.cc:117-123](), [src/maglev/maglev-phi-representation-selector.cc:126-200]()

---

## Function Inlining

The `MaglevInliner` identifies hot call sites and inlines callee functions into the caller. It uses a scoring system based on bytecode size and call frequency.

Sources: [src/maglev/maglev-inlining.cc:58-129]()

### Inlining Pipeline

1. **Candidate Collection**: Call sites are recorded in `MaglevCallSiteInfo`.
2. **Scoring**: `MaglevCallSiteInfoCompare` orders candidates by score.
3. **Budgeting**: Checks against `max_inlined_bytecode_size_cumulative` and `max_inlined_bytecode_size_small_total`.
4. **Integration**: `BuildInlineFunction` wires the callee graph into the caller.

Sources: [src/maglev/maglev-inlining.cc:21-24](), [src/maglev/maglev-inlining.cc:80-110]()

---

## Register Allocation and Code Generation

### Register Allocation

The `StraightForwardRegisterAllocator` assigns physical registers to IR nodes. It handles live range calculation, spilling, and gap move resolution at block boundaries.

Sources: [src/maglev/maglev-regalloc.cc:1-3000]()

### Code Generation

The `MaglevCodeGenerator` emits machine code via the `MaglevAssembler`. It iterates through basic blocks and calls `GenerateCode` on each node. It also manages the `ParallelMoveResolver` to resolve move chains between registers and stack slots.

For architecture-specific implementations (x64, ARM64, etc.), see [Maglev Architecture Backends](#3.2.1).

Sources: [src/maglev/maglev-code-generator.cc:102-154](), [src/maglev/maglev-code-generator.cc:194-200]()

### Deoptimization

When speculative assumptions fail, Maglev deoptimizes to the interpreter. `DeoptFrame` chains represent the call stack, and `Translation` objects map optimized registers/stack slots back to interpreter registers. `ValueNode::AddDeoptUse` tracks which nodes are required for state reconstruction.

Sources: [src/maglev/maglev-ir.cc:89-102](), [src/maglev/maglev-ir.cc:104-129]()

---

# Page: Maglev Architecture Backends

# Maglev Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heap/factory-base.cc](src/heap/factory-base.cc)
- [src/heap/factory-base.h](src/heap/factory-base.h)
- [src/heap/heap-allocator-inl.h](src/heap/heap-allocator-inl.h)
- [src/heap/heap-allocator.cc](src/heap/heap-allocator.cc)
- [src/heap/heap-allocator.h](src/heap/heap-allocator.h)
- [src/heap/heap-write-barrier-inl.h](src/heap/heap-write-barrier-inl.h)
- [src/heap/heap-write-barrier.cc](src/heap/heap-write-barrier.cc)
- [src/heap/heap-write-barrier.h](src/heap/heap-write-barrier.h)
- [src/maglev/arm/maglev-assembler-arm-inl.h](src/maglev/arm/maglev-assembler-arm-inl.h)
- [src/maglev/arm/maglev-assembler-arm.cc](src/maglev/arm/maglev-assembler-arm.cc)
- [src/maglev/arm/maglev-ir-arm.cc](src/maglev/arm/maglev-ir-arm.cc)
- [src/maglev/arm64/maglev-assembler-arm64-inl.h](src/maglev/arm64/maglev-assembler-arm64-inl.h)
- [src/maglev/arm64/maglev-assembler-arm64.cc](src/maglev/arm64/maglev-assembler-arm64.cc)
- [src/maglev/arm64/maglev-ir-arm64.cc](src/maglev/arm64/maglev-ir-arm64.cc)
- [src/maglev/maglev-assembler-inl.h](src/maglev/maglev-assembler-inl.h)
- [src/maglev/maglev-assembler.cc](src/maglev/maglev-assembler.cc)
- [src/maglev/maglev-assembler.h](src/maglev/maglev-assembler.h)
- [src/maglev/ppc/maglev-assembler-ppc-inl.h](src/maglev/ppc/maglev-assembler-ppc-inl.h)
- [src/maglev/ppc/maglev-ir-ppc.cc](src/maglev/ppc/maglev-ir-ppc.cc)
- [src/maglev/riscv/maglev-assembler-riscv-inl.h](src/maglev/riscv/maglev-assembler-riscv-inl.h)
- [src/maglev/riscv/maglev-ir-riscv.cc](src/maglev/riscv/maglev-ir-riscv.cc)
- [src/maglev/s390/maglev-assembler-s390-inl.h](src/maglev/s390/maglev-assembler-s390-inl.h)
- [src/maglev/s390/maglev-ir-s390.cc](src/maglev/s390/maglev-ir-s390.cc)
- [src/maglev/x64/maglev-assembler-x64-inl.h](src/maglev/x64/maglev-assembler-x64-inl.h)
- [src/maglev/x64/maglev-assembler-x64.cc](src/maglev/x64/maglev-assembler-x64.cc)
- [src/maglev/x64/maglev-ir-x64.cc](src/maglev/x64/maglev-ir-x64.cc)
- [test/unittests/heap/write-barrier-unittest.cc](test/unittests/heap/write-barrier-unittest.cc)

</details>



This page documents the architecture-specific backends for the Maglev mid-tier JIT compiler. It covers how each Maglev IR node's `GenerateCode` method emits native machine instructions for each supported CPU architecture, and how the `MaglevAssembler` abstraction layer is specialized per target.

For the overall Maglev compiler pipeline — graph building, optimization passes, register allocation, and code generation orchestration — see the parent page [3.2](). For the general MacroAssembler abstraction layer shared with other compiler tiers, see [4.2]().

---

## Architecture Overview

Maglev supports six CPU architectures, each with a dedicated subdirectory under `src/maglev/`:

| Architecture | IR file | Assembler inline header |
|---|---|---|
| x64 | `src/maglev/x64/maglev-ir-x64.cc` | `src/maglev/x64/maglev-assembler-x64-inl.h` |
| ARM64 | `src/maglev/arm64/maglev-ir-arm64.cc` | `src/maglev/arm64/maglev-assembler-arm64-inl.h` |
| ARM (32-bit) | `src/maglev/arm/maglev-ir-arm.cc` | `src/maglev/arm/maglev-assembler-arm-inl.h` |
| RISC-V | `src/maglev/riscv/maglev-ir-riscv.cc` | `src/maglev/riscv/maglev-assembler-riscv-inl.h` |
| PPC64 | `src/maglev/ppc/maglev-ir-ppc.cc` | `src/maglev/ppc/maglev-assembler-ppc-inl.h` |
| S390X | `src/maglev/s390/maglev-ir-s390.cc` | `src/maglev/s390/maglev-assembler-s390-inl.h` |

The shared base is `src/maglev/maglev-assembler.h` and `src/maglev/maglev-assembler.cc`, which implement architecture-neutral helper logic. Architecture-specific implementations are pulled in via the `-inl.h` headers.

**Directory layout diagram:**

```mermaid
graph TD
  A["src/maglev/maglev-assembler.h\n(MaglevAssembler base class)"]
  B["src/maglev/maglev-assembler.cc\n(shared helpers)"]
  C["src/maglev/maglev-assembler-inl.h\n(shared inline methods)"]
  X64IR["src/maglev/x64/maglev-ir-x64.cc"]
  X64INL["src/maglev/x64/maglev-assembler-x64-inl.h"]
  ARM64IR["src/maglev/arm64/maglev-ir-arm64.cc"]
  ARM64INL["src/maglev/arm64/maglev-assembler-arm64-inl.h"]
  ARMIR["src/maglev/arm/maglev-ir-arm.cc"]
  ARMINL["src/maglev/arm/maglev-assembler-arm-inl.h"]
  RISCVIR["src/maglev/riscv/maglev-ir-riscv.cc"]
  RISCVINL["src/maglev/riscv/maglev-assembler-riscv-inl.h"]
  PPCIR["src/maglev/ppc/maglev-ir-ppc.cc"]
  PPCINL["src/maglev/ppc/maglev-assembler-ppc-inl.h"]
  S390IR["src/maglev/s390/maglev-ir-s390.cc"]
  S390INL["src/maglev/s390/maglev-assembler-s390-inl.h"]

  A --> B
  A --> C
  C --> X64INL
  C --> ARM64INL
  C --> ARMINL
  C --> RISCVINL
  C --> PPCINL
  C --> S390INL
  X64INL --> X64IR
  ARM64INL --> ARM64IR
  ARMINL --> ARMIR
  RISCVINL --> RISCVIR
  PPCINL --> PPCIR
  S390INL --> S390IR
```

Sources: [src/maglev/maglev-assembler.h:1-10](), [src/maglev/x64/maglev-ir-x64.cc:1-20](), [src/maglev/arm64/maglev-ir-arm64.cc:1-15](), [src/maglev/arm/maglev-ir-arm.cc:1-20](), [src/maglev/riscv/maglev-ir-riscv.cc:1-14](), [src/maglev/ppc/maglev-ir-ppc.cc:1-13](), [src/maglev/s390/maglev-ir-s390.cc:1-13]()

---

## The MaglevAssembler Abstraction

`MaglevAssembler` is declared in [src/maglev/maglev-assembler.h:94-94]() and extends `MacroAssembler`. It provides a common interface for IR node code emission that all architecture backends implement.

The class is instantiated with an `Isolate*`, `Zone*`, and `MaglevCodeGenState*`. The architecture-specific inline header is included at the usage site to pull in the concrete implementations of all `inline` methods.

### Key shared methods (in `maglev-assembler.cc`)

| Method | Description |
|---|---|
| `AllocateHeapNumber` | Allocates a `HeapNumber` and stores a double value |
| `AllocateTwoByteString` | Allocates a `SeqTwoByteString` of given length |
| `LoadSingleCharacterString` | Loads a one-byte char string from the root table |
| `ToBoolean` | Generates boolean coercion for arbitrary values |
| `TestTypeOf` | Generates `typeof` checks for literal type flags |
| `MaterialiseValueNode` | Materialises a constant or spilled value into a register |
| `EnsureWritableFastElements` | Copies-on-write check for fast element arrays |

Sources: [src/maglev/maglev-assembler.cc:20-396]()

### Assembler macro convention

All architecture-specific IR files use the macro:

```c
#define __ masm->
```

This allows emitting instructions as `__ AddS32(out, left, right)` instead of `masm->AddS32(out, left, right)`.

Sources: [src/maglev/x64/maglev-ir-x64.cc:25-25](), [src/maglev/arm64/maglev-ir-arm64.cc:23-23](), [src/maglev/riscv/maglev-ir-riscv.cc:22-22](), [src/maglev/s390/maglev-ir-s390.cc:19-19]()

---

## Two-Phase IR Node Code Generation

Every IR node that has architecture-specific behavior implements two methods:

### `SetValueLocationConstraints()`

Declares how the register allocator should handle the node's inputs and outputs. Constraint-setting methods include:

| Constraint method | Meaning |
|---|---|
| `UseRegister(input)` | Input must be in a general-purpose register |
| `UseAny(input)` | Input may be a register, constant, or stack slot |
| `UseAndClobberRegister(input)` | Input is in a register; the node may destroy it |
| `UseFixed(input, reg)` | Input must be in the specific register `reg` |
| `DefineAsRegister(node)` | Output is placed in a new register |
| `DefineSameAsFirst(node)` | Output reuses the first input register |
| `set_temporaries_needed(n)` | Declares `n` integer scratch registers needed |
| `set_double_temporaries_needed(n)` | Declares `n` FP scratch registers needed |

### `GenerateCode(MaglevAssembler* masm, const ProcessingState& state)`

Called during the code generation pass. At this point, register allocation is complete and `ToRegister(input)` and `ToDoubleRegister(input)` return the allocated physical registers.

**Code generation flow diagram:**

```mermaid
sequenceDiagram
  participant RAlloc as "Register Allocator"
  participant Node as "IR Node"
  participant Asm as "MaglevAssembler"
  participant MAC as "MacroAssembler (arch)"

  RAlloc->>Node: "SetValueLocationConstraints()"
  RAlloc->>RAlloc: "assign physical registers"
  RAlloc->>Node: "GenerateCode(masm, state)"
  Node->>Asm: "ToRegister(input) / ToDoubleRegister(input)"
  Node->>Asm: "__ Instruction(...)"
  Asm->>MAC: "emit native opcode bytes"
```

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:53-74](), [src/maglev/x64/maglev-ir-x64.cc:31-45](), [src/maglev/riscv/maglev-ir-riscv.cc:33-61](), [src/maglev/s390/maglev-ir-s390.cc:21-42]()

---

## TemporaryRegisterScope

Each architecture defines `MaglevAssembler::TemporaryRegisterScope` as a nested class inside its `-inl.h`. This scope manages scratch registers that are not tracked by the register allocator but are needed transiently during code generation.

Key interface (common across architectures):

| Method | Description |
|---|---|
| `AcquireScratch()` | Returns an available general-purpose scratch register |
| `AcquireScratchDouble()` | Returns an available FP scratch register |
| `IncludeScratch(reg)` | Returns a previously acquired scratch register |
| `CopyForDefer()` | Creates a `SavedData` snapshot for deferred code blocks |
| `ResetToDefaultImpl()` | Restores the scope's default available scratch set |

The scratch register pools differ by architecture:

- **x64**: `kScratchRegister` and `kScratchDoubleReg` are the single dedicated scratch registers; the scope tracks availability via boolean flags. [src/maglev/x64/maglev-assembler-x64-inl.h:61-114]()
- **ARM64**: Uses `UseScratchRegisterScope` from the ARM64 MacroAssembler with `AcquireX()` and `AcquireD()`. [src/maglev/arm64/maglev-assembler-arm64-inl.h:43-89]()
- **ARM**: Uses `UseScratchRegisterScope` with an additional `kMaglevExtraScratchRegister` added when no parent scope exists. [src/maglev/arm/maglev-assembler-arm-inl.h:43-95]()
- **RISC-V**: Includes `kMaglevExtraScratchRegister` via `scratch_scope_.Include(kMaglevExtraScratchRegister)` if no previous scope exists. [src/maglev/riscv/maglev-assembler-riscv-inl.h:76-81]()
- **PPC64 / S390X**: Similar pattern using `UseScratchRegisterScope`. [src/maglev/ppc/maglev-assembler-ppc-inl.h:44-90](), [src/maglev/s390/maglev-assembler-s390-inl.h:44-95]()

The `SavedData` struct carried by `CopyForDefer()` preserves the scratch register availability state so that deferred code blocks (which execute out-of-line) correctly restore scratch availability.

---

## MapCompare Helper

Each architecture also provides an inline implementation of `MapCompare`, a helper class that manages map-comparison sequences.

`MapCompare` is declared in `src/maglev/maglev-assembler.h` and implemented in each `-inl.h`:

```cpp
MapCompare(MaglevAssembler* masm, Register object, size_t map_count)
```

- Constructor loads the object's map into a scratch register. On RISC-V, this uses `LoadCompressedMap` or `LoadMap` based on pointer compression flags [src/maglev/riscv/maglev-assembler-riscv-inl.h:124-128]().
- `Generate(Handle<Map>, Condition, Label*)` emits a tagged comparison and conditional branch.
- `GetMap()` returns the register holding the (possibly decompressed) map.
- `TemporaryCount(size_t map_count)` returns the number of scratch registers needed.

On x64, when `map_count == 1`, the comparison is performed directly against the map field without loading into an intermediate register, saving one scratch slot. [src/maglev/x64/maglev-assembler-x64-inl.h:116-150]()

On ARM64 and RISC-V, when pointer compression is enabled, `LoadCompressedMap` is used, and `GetMap()` calls `DecompressTagged` on demand. [src/maglev/arm64/maglev-assembler-arm64-inl.h:91-121](), [src/maglev/riscv/maglev-assembler-riscv-inl.h:120-154]()

---

## Integer Arithmetic Node Implementations

Integer arithmetic nodes follow the same structural pattern across all backends. The variations are in how overflow is detected.

### Int32 Overflow Detection by Architecture

```mermaid
graph LR
  subgraph "x64"
    X64OVF["IMUL + JO (overflow flag)"]
  end
  subgraph "ARM64"
    ARM64OVF["Adds/Subs + EmitEagerDeoptIf(vs)"]
  end
  subgraph "ARM32"
    ARMOVF["add/sub with SetCC + EmitEagerDeoptIf(vs)"]
  end
  subgraph "RISC-V"
    RISCVOVF["Add32 into scratch, check scratch < input; no hw overflow flag"]
  end
  subgraph "PPC64"
    PPCOVF["add with SetOE + MoveToCrFromXer(cr0) + overflow32"]
  end
  subgraph "S390X"
    S390OVF["AddS32 + EmitEagerDeoptIf(overflow)"]
  end
```

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:115-139](), [src/maglev/arm/maglev-ir-arm.cc:83-92](), [src/maglev/riscv/maglev-ir-riscv.cc:96-114](), [src/maglev/ppc/maglev-ir-ppc.cc:92-106](), [src/maglev/s390/maglev-ir-s390.cc:79-95]()

**Detail: RISC-V overflow detection** — RISC-V has no hardware overflow flag. `Int32IncrementWithOverflow` computes a 32-bit `Add32` into a scratch register and branches if the scratch result is less than the original input value [src/maglev/riscv/maglev-ir-riscv.cc:103-108]().

**Detail: PPC64 overflow detection** — PPC's `add` instruction accepts `SetOE` to capture overflow into the XER register; `MoveToCrFromXer(cr0)` copies that to the condition register for subsequent branching using `overflow32` [src/maglev/ppc/maglev-ir-ppc.cc:97-103]().

### Multiply Overflow

`Int32MultiplyWithOverflow` has particularly architecture-specific implementations:

| Architecture | Technique |
|---|---|
| x64 | `imull` sets overflow flag directly |
| ARM64 | `Smull` into 64-bit reg; check that `w` alias equals `x` alias |
| ARM | `smull` produces 64-bit result; check upper 32 bits == sign-extension |
| RISC-V | `MulOverflow32` into scratch, check scratch == zero |
| PPC64 | `mullw` + `mulhw`; check `mulhw` == sign-extension of `mullw` result |
| S390X | `MulS32` with optional `MISC_INSTR_EXT2` path; compare 64-bit result |

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:329-362](), [src/maglev/riscv/maglev-ir-riscv.cc:446-505](), [src/maglev/ppc/maglev-ir-ppc.cc:410-475](), [src/maglev/s390/maglev-ir-s390.cc:391-438]()

---

## Floating-Point Arithmetic Node Implementations

Most floating-point binary operations (`Float64Add`, `Float64Subtract`, `Float64Multiply`, `Float64Divide`) map directly to a single native FP instruction on each architecture:

| IR Node | x64 | ARM64 | RISC-V | S390X | PPC64 |
|---|---|---|---|---|---|
| `Float64Add` | `addsd` | `Fadd` | `fadd_d` | `AddF64` | `fadd` |
| `Float64Subtract` | `subsd` | `Fsub` | `fsub_d` | `SubF64` | `fsub` |
| `Float64Multiply` | `mulsd` | `Fmul` | `fmul_d` | `MulF64` | `fmul` |
| `Float64Divide` | `divsd` | `Fdiv` | `fdiv_d` | `DivF64` | `fdiv` |

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:650-715](), [src/maglev/riscv/maglev-ir-riscv.cc:746-800](), [src/maglev/s390/maglev-ir-s390.cc:666-720](), [src/maglev/ppc/maglev-ir-ppc.cc:695-745]()

### IEEE 754 Transcendental Functions

`Float64Modulus`, `Float64Exponentiate`, and `Float64Ieee754Unary` / `Float64Ieee754Binary` are too complex for inline native instructions. They call out to C via `CallCFunction`:

- Arguments are placed in fixed FP argument registers (e.g., `fa0`/`fa1` on RISC-V, `d0`/`d2` on S390X and PPC).
- `PrepareCallCFunction` reserves the required stack alignment.
- `CallCFunction(ExternalReference::mod_two_doubles_operation(), ...)` performs the call.

Sources: [src/maglev/riscv/maglev-ir-riscv.cc:802-815](), [src/maglev/s390/maglev-ir-s390.cc:727-734](), [src/maglev/ppc/maglev-ir-ppc.cc:755-764]()

---

## Deferred Code Pattern

Many nodes contain exception-path logic that is unlikely to execute. Maglev moves such code out-of-line using two mechanisms:

### `JumpToDeferredIf`

Emits a conditional branch to a lambda that is collected and emitted after the hot path. Captures by-value copies of all referenced local variables.

```cpp
__ JumpToDeferredIf(
    le,
    [](MaglevAssembler* masm, ZoneLabelRef done, Register right, ...) {
      // out-of-line logic
      __ b(*done);
    },
    done, right, left, out);
```

### `MakeDeferredCode`

Creates a deferred code block and returns a `Label*` pointing to it. The lambda is invoked if control reaches that label.

### `ZoneLabelRef`

A zone-allocated `Label*` wrapper that can be safely captured by deferred code lambdas (unlike a raw `Label*` on the stack).

**Deferred code flow:**

```mermaid
sequenceDiagram
  participant HotPath as "Hot path code"
  participant Deferred as "Deferred code block (emitted after hot path)"
  participant Deopt as "Deoptimization epilogue"

  HotPath->>HotPath: "check condition"
  HotPath->>Deferred: "JumpToDeferredIf(cond, ...)"
  HotPath->>HotPath: "continue normal path"
  Deferred->>Deferred: "handle edge case"
  Deferred->>Deopt: "EmitEagerDeopt / JumpToDeopt"
```

Sources: [src/maglev/s390/maglev-ir-s390.cc:323-348](), [src/maglev/riscv/maglev-ir-riscv.cc:522-549](), [src/maglev/ppc/maglev-ir-ppc.cc:333-367]()

---

## Architecture-Specific Helper Methods

Beyond IR node implementations, the `maglev-assembler-{arch}-inl.h` files implement all `inline` methods declared in `MaglevAssembler`. These cover:

### Memory Access

| Method | Description |
|---|---|
| `LoadSignedField(result, operand, size)` | Signed load of 1, 2, or 4 bytes |
| `LoadUnsignedField(result, operand, size)` | Unsigned load of 1, 2, or 4 bytes |
| `StoreField(operand, value, size)` | Store of 1, 2, or 4 bytes |
| `LoadTaggedField(result, object, offset)` | Loads a tagged (possibly compressed) field |
| `LoadFixedArrayElement(result, array, index)` | Indexed load from a `FixedArray` |
| `LoadFixedDoubleArrayElement(result, array, index)` | Indexed double load from `FixedDoubleArray` |

### Smi and Tagged Value Operations

| Method | Description |
|---|---|
| `TrySmiTagInt32(dst, src)` | Attempts Smi tagging, returns overflow condition |
| `CheckInt32IsSmi(maybe_smi, fail, scratch)` | Defers to `fail` if value cannot be Smi-tagged |
| `SmiAddConstant` / `SmiSubConstant` | Tagged arithmetic with overflow check |

Sources: [src/maglev/riscv/maglev-assembler-riscv-inl.h:490-720](), [src/maglev/s390/maglev-assembler-s390-inl.h:306-540](), [src/maglev/arm64/maglev-assembler-arm64-inl.h:124-600]()

---

## Condition Code Conventions

The abstract `Condition` type used in `MaglevAssembler` must be mapped to each architecture's native condition encoding. Each `-inl.h` defines:

```cpp
constexpr Condition ConditionForFloat64(Operation operation);
```

On x64, float comparisons require NaN-aware conditions (`parity_even` for NaN), exposed via:

```cpp
constexpr Condition ConditionForNaN() { return parity_even; }
```

Sources: [src/maglev/x64/maglev-assembler-x64-inl.h:26-44]()

On ARM64 and ARM, `ConditionForNaN()` returns `vs` (overflow/unordered).
Sources: [src/maglev/arm64/maglev-assembler-arm64-inl.h:26-26](), [src/maglev/arm/maglev-assembler-arm-inl.h:26-26]()

RISC-V has no hardware condition-flag register; instead, a dedicated `kMaglevFlagsRegister` (excluded from the allocatable set) stores comparison results. Methods like `CompareRoot`, `CmpTagged`, and `Assert` all write their result into this register. 

Sources: [src/maglev/riscv/maglev-assembler-riscv-inl.h:107-113]()

---

## Interrupt Budget and Tiering

The S390X and RISC-V backends include `ReduceInterruptBudget` node implementations that handle interrupt checks and tiering decisions during loop backedges and function returns. The pattern:

1. Decrement the interrupt budget counter in the feedback vector.
2. If the budget drops to zero or below, enter a deferred block.
3. In the deferred block, check the stack limit for real stack overflows vs. interrupt requests.
4. Call `Runtime::kBytecodeBudgetInterruptWithStackCheck_Maglev` or `Runtime::kBytecodeBudgetInterrupt_Maglev`.

Sources: [src/maglev/s390/maglev-ir-s390.cc:982-1080](), [src/maglev/riscv/maglev-ir-riscv.cc:828-935]()

---

## Code Generation Entity Map

This diagram maps the conceptual roles to the concrete C++ entities used during IR-to-native-code lowering.

```mermaid
graph LR
  subgraph "IR Layer"
    IRNode["IR Node\n(e.g. Int32AddWithOverflow)"]
    SVC["SetValueLocationConstraints()"]
    GC["GenerateCode(MaglevAssembler*, ProcessingState&)"]
  end

  subgraph "Assembler Layer"
    MA["MaglevAssembler\n(src/maglev/maglev-assembler.h)"]
    TRS["MaglevAssembler::TemporaryRegisterScope\n(arch-inl.h)"]
    MC["MapCompare\n(arch-inl.h)"]
    ZLR["ZoneLabelRef\n(maglev-assembler.h)"]
  end

  subgraph "Platform Layer"
    MacroAsm["MacroAssembler\n(src/codegen/macro-assembler.h)"]
    Regs["Register / DoubleRegister\n(codegen/register.h)"]
  end

  subgraph "Deopt Support"
    EEDI["EmitEagerDeoptIf(cond, reason, node)"]
    GDL["GetDeoptLabel(node, reason)"]
    JTD["JumpToDeferredIf(cond, lambda, args...)"]
  end

  IRNode --> SVC
  IRNode --> GC
  GC --> MA
  MA --> TRS
  MA --> MC
  MA --> ZLR
  MA --> MacroAsm
  MacroAsm --> Regs
  GC --> EEDI
  GC --> GDL
  GC --> JTD
  EEDI --> GDL
```

Sources: [src/maglev/maglev-assembler.h:48-96](), [src/maglev/x64/maglev-assembler-x64-inl.h:61-150](), [src/maglev/arm64/maglev-ir-arm64.cc:53-73]()

---

# Page: Turboshaft Optimizing Compiler

# Turboshaft Optimizing Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/profile-data-reader.cc](src/builtins/profile-data-reader.cc)
- [src/builtins/profile-data-reader.h](src/builtins/profile-data-reader.h)
- [src/codegen/arm64/register-arm64.cc](src/codegen/arm64/register-arm64.cc)
- [src/codegen/arm64/register-arm64.h](src/codegen/arm64/register-arm64.h)
- [src/compiler/backend/arm/code-generator-arm.cc](src/compiler/backend/arm/code-generator-arm.cc)
- [src/compiler/backend/arm/instruction-selector-arm.cc](src/compiler/backend/arm/instruction-selector-arm.cc)
- [src/compiler/backend/arm64/code-generator-arm64.cc](src/compiler/backend/arm64/code-generator-arm64.cc)
- [src/compiler/backend/arm64/instruction-codes-arm64.h](src/compiler/backend/arm64/instruction-codes-arm64.h)
- [src/compiler/backend/arm64/instruction-scheduler-arm64.cc](src/compiler/backend/arm64/instruction-scheduler-arm64.cc)
- [src/compiler/backend/arm64/instruction-selector-arm64.cc](src/compiler/backend/arm64/instruction-selector-arm64.cc)
- [src/compiler/backend/block-position.cc](src/compiler/backend/block-position.cc)
- [src/compiler/backend/block-position.h](src/compiler/backend/block-position.h)
- [src/compiler/backend/ia32/code-generator-ia32.cc](src/compiler/backend/ia32/code-generator-ia32.cc)
- [src/compiler/backend/ia32/instruction-selector-ia32.cc](src/compiler/backend/ia32/instruction-selector-ia32.cc)
- [src/compiler/backend/instruction-codes.h](src/compiler/backend/instruction-codes.h)
- [src/compiler/backend/instruction-scheduler.cc](src/compiler/backend/instruction-scheduler.cc)
- [src/compiler/backend/instruction-selector.cc](src/compiler/backend/instruction-selector.cc)
- [src/compiler/backend/instruction-selector.h](src/compiler/backend/instruction-selector.h)
- [src/compiler/backend/instruction.cc](src/compiler/backend/instruction.cc)
- [src/compiler/backend/instruction.h](src/compiler/backend/instruction.h)
- [src/compiler/backend/x64/code-generator-x64.cc](src/compiler/backend/x64/code-generator-x64.cc)
- [src/compiler/backend/x64/instruction-selector-x64.cc](src/compiler/backend/x64/instruction-selector-x64.cc)
- [src/compiler/heap-refs.cc](src/compiler/heap-refs.cc)
- [src/compiler/heap-refs.h](src/compiler/heap-refs.h)
- [src/compiler/js-heap-broker.cc](src/compiler/js-heap-broker.cc)
- [src/compiler/js-heap-broker.h](src/compiler/js-heap-broker.h)
- [src/compiler/js-native-context-specialization.cc](src/compiler/js-native-context-specialization.cc)
- [src/compiler/js-native-context-specialization.h](src/compiler/js-native-context-specialization.h)
- [src/compiler/opcodes.h](src/compiler/opcodes.h)
- [src/compiler/operation-typer.cc](src/compiler/operation-typer.cc)
- [src/compiler/processed-feedback.h](src/compiler/processed-feedback.h)
- [src/compiler/property-access-builder.cc](src/compiler/property-access-builder.cc)
- [src/compiler/property-access-builder.h](src/compiler/property-access-builder.h)
- [src/compiler/representation-change.cc](src/compiler/representation-change.cc)
- [src/compiler/simplified-lowering-verifier.cc](src/compiler/simplified-lowering-verifier.cc)
- [src/compiler/simplified-lowering.cc](src/compiler/simplified-lowering.cc)
- [src/compiler/simplified-operator.cc](src/compiler/simplified-operator.cc)
- [src/compiler/simplified-operator.h](src/compiler/simplified-operator.h)
- [src/compiler/turboshaft/copying-phase.h](src/compiler/turboshaft/copying-phase.h)
- [src/compiler/turboshaft/graph.cc](src/compiler/turboshaft/graph.cc)
- [src/compiler/turboshaft/graph.h](src/compiler/turboshaft/graph.h)
- [src/compiler/turboshaft/instruction-selection-phase.cc](src/compiler/turboshaft/instruction-selection-phase.cc)
- [src/compiler/turboshaft/machine-optimization-reducer.h](src/compiler/turboshaft/machine-optimization-reducer.h)
- [src/compiler/turboshaft/opmasks.h](src/compiler/turboshaft/opmasks.h)
- [src/compiler/verifier.cc](src/compiler/verifier.cc)
- [src/execution/loong64/simulator-loong64.cc](src/execution/loong64/simulator-loong64.cc)
- [src/execution/loong64/simulator-loong64.h](src/execution/loong64/simulator-loong64.h)
- [src/execution/mips64/simulator-mips64.cc](src/execution/mips64/simulator-mips64.cc)
- [src/execution/mips64/simulator-mips64.h](src/execution/mips64/simulator-mips64.h)
- [src/execution/ppc/simulator-ppc.cc](src/execution/ppc/simulator-ppc.cc)
- [src/execution/ppc/simulator-ppc.h](src/execution/ppc/simulator-ppc.h)
- [src/execution/s390/simulator-s390.cc](src/execution/s390/simulator-s390.cc)
- [src/execution/s390/simulator-s390.h](src/execution/s390/simulator-s390.h)
- [src/maglev/maglev-graph.cc](src/maglev/maglev-graph.cc)
- [src/utils/address-map.cc](src/utils/address-map.cc)
- [src/utils/address-map.h](src/utils/address-map.h)
- [src/utils/boxed-float.h](src/utils/boxed-float.h)
- [src/wasm/simd-shuffle.cc](src/wasm/simd-shuffle.cc)
- [src/wasm/simd-shuffle.h](src/wasm/simd-shuffle.h)
- [test/cctest/wasm/test-run-wasm.cc](test/cctest/wasm/test-run-wasm.cc)
- [test/mjsunit/compiler/checkmaps-with-migration-and-deopt-mono.js](test/mjsunit/compiler/checkmaps-with-migration-and-deopt-mono.js)
- [test/mjsunit/compiler/checkmaps-with-migration-and-deopt-mono2.js](test/mjsunit/compiler/checkmaps-with-migration-and-deopt-mono2.js)
- [test/mjsunit/compiler/checkmaps-with-migration-and-deopt-poly.js](test/mjsunit/compiler/checkmaps-with-migration-and-deopt-poly.js)
- [test/mjsunit/compiler/checkmaps-with-migration-and-deopt-poly2.js](test/mjsunit/compiler/checkmaps-with-migration-and-deopt-poly2.js)
- [test/mjsunit/maglev/regress-483423907.js](test/mjsunit/maglev/regress-483423907.js)
- [test/mjsunit/wasm/half-shuffles.js](test/mjsunit/wasm/half-shuffles.js)
- [test/mjsunit/wasm/quarter-shuffles.js](test/mjsunit/wasm/quarter-shuffles.js)
- [test/mjsunit/wasm/simd-replace-lane-zero.js](test/mjsunit/wasm/simd-replace-lane-zero.js)
- [test/unittests/assembler/assembler-loong64-unittest.cc](test/unittests/assembler/assembler-loong64-unittest.cc)
- [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc](test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc)
- [test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h](test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h)
- [test/unittests/compiler/turboshaft/wasm-simd-unittest.cc](test/unittests/compiler/turboshaft/wasm-simd-unittest.cc)
- [test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc](test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc)
- [test/unittests/wasm/simd-shuffle-unittest.cc](test/unittests/wasm/simd-shuffle-unittest.cc)

</details>



## Purpose and Scope

This document covers Turboshaft, V8's optimizing compilation backend located in `src/compiler/turboshaft/`. It describes the Turboshaft graph IR, the reducer chain composition model, the pipeline phase sequence, and the Turbofan passes (`JSNativeContextSpecialization`, `SimplifiedLowering`) that feed into Turboshaft via the classic frontend path.

Turboshaft can receive its input graph from two distinct frontends:
1. **Classic path**: A Turbofan sea-of-nodes graph, lowered through several Turbofan passes, then converted to a Turboshaft graph via `BuildGraphPhase` [src/compiler/pipeline.cc:80-85]().
2. **Turbolev path**: A Maglev-based frontend (`TurbolevGraphBuilder`) that emits a Turboshaft graph directly, bypassing Turbofan's intermediate representation entirely [src/compiler/turboshaft/pipelines.h:200-205]().

For Maglev's own graph-building and mid-tier compilation, see [Maglev Mid-Tier Compiler](#3.2). For instruction selection and register allocation that run after Turboshaft, see [Instruction Selection and Scheduling](#4.1). For WebAssembly-specific Turboshaft phases, see [Liftoff and Turboshaft Graph Building](#6.2.1).

---

## Turboshaft Graph IR

Unlike Turbofan's sea-of-nodes representation, Turboshaft uses a **CFG-based SSA** graph. The core types are:

- **`Graph`** ([src/compiler/turboshaft/graph.h:18-20]()): Owns all `Block` and `Operation` objects.
- **`Block`**: A basic block containing a linear sequence of operations, ending in a control operation (`GotoOp`, `BranchOp`, `ReturnOp`, etc.).
- **`Operation`** ([src/compiler/turboshaft/operations.h:17-25]()): The base for all Turboshaft operations. Each subclass encodes inputs as typed `OpIndex` values and has a fixed output representation.
- **`OpIndex`** ([src/compiler/turboshaft/index.h:22-25]()): A handle to an operation (essentially a typed index into the graph).
- **`V<T>`** ([src/compiler/turboshaft/operations.h:100-115]()): A typed wrapper over `OpIndex`, enforcing compile-time type safety in reducers and assembler methods.

The `Opmask` system ([src/compiler/turboshaft/opmasks.h:18-30]()) provides compile-time tags for pattern-matching operations, for example `Opmask::kWord32Equal` or `Opmask::kTruncateWord64ToWord32` [src/compiler/turboshaft/machine-optimization-reducer.h:106-118]().

**Value types used in `V<T>` handles:**

| Type Parameter | Meaning | File Reference |
|---|---|---|
| `Word32` | 32-bit integer | [src/compiler/turboshaft/representations.h:15-20]() |
| `Word64` | 64-bit integer | [src/compiler/turboshaft/representations.h:15-20]() |
| `Float32` / `Float64` | Floating-point values | [src/compiler/turboshaft/representations.h:15-20]() |
| `Tagged` | GC-managed heap object reference | [src/compiler/turboshaft/representations.h:15-20]() |
| `FrameState` | Deoptimization state | [src/compiler/backend/instruction-selector.h:99-102]() |

`RegisterRepresentation` ([src/compiler/turboshaft/representations.h:15-45]()) is the runtime counterpart: it encodes `Word32`, `Word64`, `Float32`, `Float64`, `Tagged`, `Simd128`, and `Simd256`.

Sources: [src/compiler/turboshaft/operations.h:1-115](), [src/compiler/turboshaft/representations.h:15-45](), [src/compiler/turboshaft/opmasks.h:10-40](), [src/compiler/turboshaft/machine-optimization-reducer.h:47-176](), [src/compiler/turboshaft/index.h:10-33]()

---

## The Reducer Chain Mechanism

All Turboshaft optimization passes are implemented as **reducers** composed via C++ template inheritance. Each reducer is parameterized by a `Next` type—the next reducer in the chain—and forwards any unhandled operation through to `Next` [src/compiler/turboshaft/machine-optimization-reducer.h:180-185]().

**Reducer composition pattern (map to code entities):**

```mermaid
flowchart LR
    Input["GraphVisitor\n(src/compiler/turboshaft/graph-visitor.h)"]
    R1["TopLevelReducer\n(src/compiler/turboshaft/assembler.h)"]
    R2["MachineOptimizationReducer\n(src/compiler/turboshaft/machine-optimization-reducer.h)"]
    R3["VariableReducer\n(src/compiler/turboshaft/variable-reducer.h)"]
    Emit["TSEmitAssembler\n(src/compiler/turboshaft/assembler.h)"]

    Input -->|"visits each Op"| R1
    R1 -->|"Next::ReduceXxx"| R2
    R2 -->|"Next::ReduceXxx"| R3
    R3 -->|"Next::ReduceXxx"| Emit
```

Each reducer implements one or more `REDUCE(OpName)` methods. The `TURBOSHAFT_REDUCER_BOILERPLATE(Name)` macro sets up required infrastructure [src/compiler/turboshaft/machine-optimization-reducer.h:183-183](). A reducer either:
- Transforms or eliminates the operation and calls `Next::ReduceOpName(...)` to continue, or
- Returns a different `OpIndex` to substitute the original, or
- Calls `Next::ReduceOpName(...)` unchanged to pass through.

The `static_assert` in `MachineOptimizationReducer` ensures that the reducer chain contains a `VariableReducer` or `GraphVisitor` to manage state across blocks [src/compiler/turboshaft/machine-optimization-reducer.h:185-193]().

The complete reducer stack for a phase is assembled by template instantiation, for example:
`using Assembler = SomeReducer<MachineOptimizationReducer<VariableReducer<TSEmitAssembler>>>;`

The `OperationMatcher` class ([src/compiler/turboshaft/operation-matcher.h:19-23]()) is a utility used inside reducers to test operations against patterns, for example matching `(val & mask) == expected` bitfield checks [src/compiler/turboshaft/machine-optimization-reducer.h:95-134]().

Sources: [src/compiler/turboshaft/machine-optimization-reducer.h:180-193](), [src/compiler/turboshaft/assembler.h:32-70](), [src/compiler/turboshaft/reducer-traits.h:1-40]()

---

## The `Pipeline` Class and Phase Execution

The `Pipeline` class coordinates all Turboshaft phases. It wraps `PipelineData` and exposes the `Run<Phase>(...)` template method [src/compiler/turboshaft/pipelines.h:85-118]().

**Phase execution sequence:**

```mermaid
sequenceDiagram
    participant Caller as "PipelineImpl::Run\n(src/compiler/pipeline.cc)"
    participant Pipeline as "Pipeline\n(src/compiler/turboshaft/pipelines.h)"
    participant Phase as "TurboshaftPhase struct\n(src/compiler/turboshaft/phase.h)"
    participant PipelineData as "PipelineData\n(src/compiler/turboshaft/phase.h)"

    Caller->>Pipeline: "Run<SomePhase>(args...)"
    Pipeline->>Pipeline: "create PhaseScope + ZoneWithName"
    Pipeline->>Phase: "phase.Run(data, temp_zone, args...)"
    Phase->>PipelineData: "read/modify Graph"
    Phase-->>Pipeline: "void or optional BailoutReason"
    Pipeline->>Pipeline: "PrintGraph if tracing"
    Pipeline-->>Caller: "bool success"
```

Each phase struct must satisfy:
- `DECL_TURBOSHAFT_PHASE_CONSTANTS(Name)` — provides `phase_name()`, `kPhaseName`, and runtime call counter IDs [src/compiler/turboshaft/phase.h:15-30]().
- `void Run(PipelineData*, Zone*, ...)` — the phase body.

`PipelineData` holds the current `Graph`, `ZoneStats`, `JSHeapBroker`, `OptimizedCompilationInfo`, linkage, and pipeline statistics [src/compiler/pipeline.cc:160-165]().

Sources: [src/compiler/turboshaft/pipelines.h:85-118](), [src/compiler/turboshaft/phase.h:15-40](), [src/compiler/pipeline.cc:160-165]()

---

## Compilation Paths Into Turboshaft

Both the classic and Turbolev frontends produce a Turboshaft graph, then hand it off to the same sequence of Turboshaft backend phases.

**End-to-end compilation path:**

```mermaid
flowchart TD
    JS["JavaScript Source"]
    IG["Ignition Bytecode"]
    JS --> IG

    subgraph "Classic Frontend (Turbofan sea-of-nodes)"
        BCG["BytecodeGraphBuilder\n(src/compiler/bytecode-graph-builder.cc)"]
        TYP["TurbofanTyper\n(src/compiler/turbofan-typer.cc)"]
        JSNCS["JSNativeContextSpecialization\n(src/compiler/js-native-context-specialization.cc)"]
        JSTL["JSTypedLowering\n(src/compiler/js-typed-lowering.cc)"]
        SL["SimplifiedLowering\n(src/compiler/simplified-lowering.cc)"]
        SCHED["Scheduler\n(src/compiler/scheduler.cc)"]

        IG --> BCG --> TYP --> JSNCS --> JSTL --> SL --> SCHED
    end

    subgraph "Turbolev Frontend (Maglev-based)"
        TLG["TurbolevGraphBuilder\n(src/compiler/turboshaft/turbolev-graph-builder.h)"]
        IG --> TLG
    end

    subgraph "Turboshaft Backend (pipelines.h)"
        BGP["BuildGraphPhase\n(src/compiler/turboshaft/build-graph-phase.h)"]
        SAN["SimplificationAndNormalizationPhase\n(src/compiler/turboshaft/pipelines.h)"]
        CEL["CodeEliminationAndSimplification\n(src/compiler/turboshaft/pipelines.h)"]
        LE["LoadEliminationPhase\n(src/compiler/turboshaft/load-elimination-phase.h)"]
        ML["MachineLoweringPhase\n(src/compiler/turboshaft/machine-lowering-phase.h)"]
        MO["MemoryOptimizationPhase\n(src/compiler/turboshaft/memory-optimization-phase.h)"]
        IS["InstructionSelectionPhase\n(src/compiler/turboshaft/instruction-selection-phase.h)"]

        SCHED --> BGP
        TLG --> SAN
        BGP --> SAN --> CEL --> LE --> ML --> MO --> IS
    end

    IS --> NativeCode["Native Machine Code"]
```

Sources: [src/compiler/pipeline.cc:80-165](), [src/compiler/turboshaft/pipelines.h:47-205](), [src/compiler/turboshaft/build-graph-phase.h:1-20]()

---

## Turbofan Passes That Feed Turboshaft

These passes run on the Turbofan sea-of-nodes graph before `BuildGraphPhase` converts it to CFG-based Turboshaft IR.

### JSNativeContextSpecialization

`JSNativeContextSpecialization` is a Turbofan graph reducer that specializes JS operations based on context and type feedback known at compile time [src/compiler/js-native-context-specialization.cc:67-81](). It consults the `JSHeapBroker` for object shape and type information.

Key reductions handled by `JSNativeContextSpecialization::Reduce()` [src/compiler/js-native-context-specialization.cc:83-141]():

| Turbofan Opcode | Specialization Applied |
|---|---|
| `kJSLoadGlobal` / `kJSStoreGlobal` | Inline global cell load/store [src/compiler/js-native-context-specialization.cc:107-110]() |
| `kJSLoadNamed` / `kJSSetNamedProperty` | Inline property access via known `Map` shape [src/compiler/js-native-context-specialization.cc:111-115]() |
| `kJSLoadProperty` / `kJSSetKeyedProperty` | Typed array / keyed element access [src/compiler/js-native-context-specialization.cc:119-122]() |
| `kJSInstanceOf` | Prototype chain walk with early exit [src/compiler/js-native-context-specialization.cc:97-98]() |
| `kJSToString` | Constant fold when input is known string or number [src/compiler/js-native-context-specialization.cc:166-194]() |

Sources: [src/compiler/js-native-context-specialization.cc:1-194](), [src/compiler/js-native-context-specialization.h:5-44](), [src/compiler/js-heap-broker.h:55-63]()

### SimplifiedLowering

`SimplifiedLowering` converts Simplified-level typed operations into machine-level operations. It uses a **three-phase fixpoint algorithm** [src/compiler/simplified-lowering.cc:63-84]():

1. **PROPAGATE**: Walks graph backwards to push usage information (truncation, representation requirements) from uses to definitions [src/compiler/simplified-lowering.cc:72-72]().
2. **RETYPE**: Propagates types forward from feedback [src/compiler/simplified-lowering.cc:75-75]().
3. **LOWER**: Replaces Simplified nodes with machine operators and inserts `RepresentationChanger` nodes [src/compiler/simplified-lowering.cc:77-83]().

Sources: [src/compiler/simplified-lowering.cc:1-152](), [src/compiler/representation-change.cc:1-50]()

---

## Turboshaft Optimization Phases

### SimplificationAndNormalization

Declared in [src/compiler/turboshaft/pipelines.h:47-52](). Runs reducers that canonicalize operations into a normal form: constant folding, dead code elimination, and algebraic identities via `MachineOptimizationReducer` [src/compiler/turboshaft/machine-optimization-reducer.h:50-68]().

### LoadElimination

Eliminates redundant loads from the same memory address when no aliasing store can intervene. It tracks known memory contents across basic blocks [src/compiler/turboshaft/pipelines.h:60-65]().

### MemoryOptimization

Performs allocation folding (merging adjacent small allocations into a single heap call) and write barrier elimination for freshly allocated objects [src/compiler/turboshaft/pipelines.h:70-75]().

### StoreStoreElimination

Part of the `CodeEliminationAndSimplificationPhase`. It eliminates redundant stores: when two stores write to the same memory location and the first store is never read before being overwritten [src/compiler/turboshaft/pipelines.h:54-59]().

### MachineOptimization

`MachineOptimizationReducer` performs local peephole optimizations on machine-level operations:
- **Strength reduction**: Reducing `a * 2^k` to `a << k` [src/compiler/turboshaft/machine-optimization-reducer.h:66-67]().
- **Bitfield combination**: Combining multiple bitfield checks into a single mask comparison via `BitfieldCheck::TryCombine` [src/compiler/turboshaft/machine-optimization-reducer.h:136-152]().
- **Constant folding**: Reducing `a == a` to `1` or `a + 0` to `a` [src/compiler/turboshaft/machine-optimization-reducer.h:62-64]().

Sources: [src/compiler/turboshaft/machine-optimization-reducer.h:1-176](), [src/compiler/turboshaft/pipelines.h:47-75]()

---

## Type System and Instruction Selection

Turboshaft operates across multiple type domains, bridging high-level JS types to machine instructions.

### Type System Integration
The `TurbofanTyper` ([src/compiler/operation-typer.cc:1-40]()) performs type inference over the sea-of-nodes graph. These types guide `SimplifiedLowering` in selecting machine representations [src/compiler/simplified-lowering.cc:154-185]().

### Instruction Selection
The `InstructionSelector` ([src/compiler/backend/instruction-selector.cc:42-108]()) maps Turboshaft operations to architecture-specific `InstructionCode`. It uses `OperationMatcher` to perform pattern matching for complex instructions (e.g., scaled addressing modes) [src/compiler/backend/x64/instruction-selector-x64.cc:177-200]().

**Backend mapping (X64 Example):**
- `MatchScaledIndex`: Detects `base + index * scale + displacement` patterns [src/compiler/backend/x64/instruction-selector-x64.cc:177-181]().
- `CanBeImmediate`: Checks if a constant fits in an X64 instruction immediate field [src/compiler/backend/x64/instruction-selector-x64.cc:102-151]().

Sources: [src/compiler/backend/instruction-selector.cc:1-163](), [src/compiler/backend/x64/instruction-selector-x64.cc:89-200](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193](), [src/compiler/operation-typer.cc:1-40]()

---

# Page: Deoptimizer

# Deoptimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/compiler.cc](src/codegen/compiler.cc)
- [src/codegen/compiler.h](src/codegen/compiler.h)
- [src/codegen/pending-optimization-table.cc](src/codegen/pending-optimization-table.cc)
- [src/deoptimizer/deoptimizer.cc](src/deoptimizer/deoptimizer.cc)
- [src/deoptimizer/deoptimizer.h](src/deoptimizer/deoptimizer.h)
- [src/deoptimizer/translated-state.cc](src/deoptimizer/translated-state.cc)
- [src/deoptimizer/translated-state.h](src/deoptimizer/translated-state.h)
- [src/execution/frames-inl.h](src/execution/frames-inl.h)
- [src/execution/frames.cc](src/execution/frames.cc)
- [src/execution/frames.h](src/execution/frames.h)
- [src/execution/messages.cc](src/execution/messages.cc)
- [src/execution/tiering-manager.cc](src/execution/tiering-manager.cc)
- [src/objects/call-site-info.cc](src/objects/call-site-info.cc)
- [src/objects/call-site-info.h](src/objects/call-site-info.h)
- [src/objects/call-site-info.tq](src/objects/call-site-info.tq)
- [src/objects/js-function-inl.h](src/objects/js-function-inl.h)
- [src/objects/js-function.cc](src/objects/js-function.cc)
- [src/objects/js-function.h](src/objects/js-function.h)
- [src/runtime/runtime-compiler.cc](src/runtime/runtime-compiler.cc)
- [src/runtime/runtime-test-wasm.cc](src/runtime/runtime-test-wasm.cc)
- [src/runtime/runtime-test.cc](src/runtime/runtime-test.cc)
- [src/runtime/runtime.cc](src/runtime/runtime.cc)
- [test/mjsunit/call-intrinsic-fuzzing.js](test/mjsunit/call-intrinsic-fuzzing.js)
- [test/mjsunit/regress/regress-499260582.js](test/mjsunit/regress/regress-499260582.js)
- [test/unittests/objects/dictionary-unittest.cc](test/unittests/objects/dictionary-unittest.cc)

</details>





## Purpose and Scope

This page documents V8's deoptimization mechanism: the process of reverting execution from optimized compiled code (Turboshaft, Turbofan JS, Maglev) back to the Ignition bytecode interpreter or baseline code (Sparkplug) when runtime conditions invalidate the speculative assumptions made during optimization.

Covered here:
- Why and when deoptimization is triggered.
- The types of deoptimization: eager and lazy.
- How the `Deoptimizer` reconstructs interpreter-compatible stack frames from the optimized state.
- The role of `DeoptimizeReason` and `TranslationOpcode`.
- The `TranslatedState` / `TranslatedFrame` subsystem and object materialization.

For the optimizing compilers that generate the code that can deoptimize, see [Turboshaft Optimizing Compiler](3.3) and [Maglev Mid-Tier Compiler](3.2). For the Ignition interpreter, see [Compilation Strategy and Pipeline Phases](3.1).

---

## What Triggers Deoptimization

Optimizing compilers emit speculative code based on type feedback. When a runtime check (guard) fails, the compiled code must bail out. Each deoptimization exit has an associated `DeoptimizeReason` (defined in `src/deoptimizer/deoptimize-reason.h`).

| Category | Example `DeoptimizeReason` values |
|---|---|
| Type mismatch | `kNotAHeapNumber`, `kWrongInstanceType`, `kNotASmi` |
| Map check | `kWrongMap`, `kInsufficientTypeFeedbackForGenericKeyedAccess` |
| Arithmetic | `kOverflow`, `kLostPrecision`, `kMinusZero` |
| Bounds / access | `kOutOfBounds`, `kLoadedImmutablePrototypeHasChanged` |
| Inlining | `kInlineeDoesNotReturnReceiver`, `kInlineeNotInlineable` |
| Dependencies | `kDependencyChange`, `kGlobalContextCellChanged` |

External callers can also force deoptimization programmatically via `Runtime_DeoptimizeFunction` (exposed in tests) or `Deoptimizer::DeoptimizeAll()` [src/runtime/runtime-compiler.cc:230-263]().

Sources: [src/deoptimizer/deoptimizer.cc:456-520](), [src/runtime/runtime-compiler.cc:230-263]()

---

## Deoptimization Kinds

`DeoptimizeKind` selects the deoptimization mechanism used at runtime:

| `DeoptimizeKind` | Trigger | Description |
|---|---|---|
| `kEager` | Inline deopt exit | Bails out immediately at the failure point. The `Deoptimizer` is invoked synchronously. |
| `kEagerWithResult` | Inline deopt exit | Like eager, but the last operation produced a value (e.g., in a register) that must be forwarded to the interpreter. |
| `kLazy` | Return address patching | Code is marked for deopt; bailout occurs when the frame is next unwound/returned to. |
| `kLazyAfterFastCall` | Return address patching | Lazy deopt variant specifically for bailing out after a fast C API call. |

Sources: [src/deoptimizer/deoptimizer.h:70-73]()

---

## System Overview

**Deoptimizer lifecycle from compiled code to interpreter resumption**

```mermaid
flowchart TD
    A["Optimized Code\n(Turboshaft/Maglev)"] -->|"guard fails"| B["DeoptimizationExit\n(emitted by CodeGenerator::AssembleDeoptimizerCall)"]
    B -->|"kEager"| C["Deopt Entry Builtin\n(kDeoptimizationEntryEager)"]
    B -->|"kLazy"| D["Code::SetMarkedForDeoptimization(reason)"]
    D --> E["Deoptimizer::DeoptimizeMarkedCode(isolate)\nActivationsFinder patches return PCs"]
    E -->|"on next unwind"| C
    C --> F["Deoptimizer::New(function, kind, from, fp_to_sp_delta, isolate)"]
    F --> G["Deoptimizer::DoComputeOutputFrames()\ndecodes DeoptimizationData via TranslatedState"]
    G --> H["output_[]: array of FrameDescription*\none per logical frame (including inlined)"]
    H --> I["Deoptimizer::Grab(isolate)\napplies output frames to stack"]
    I --> J["Continuation Builtin\nInterpreterEnterAtBytecode\nor ContinueToJavaScriptBuiltin"]
    J --> K["Ignition resumes\nat recorded bytecode offset"]
```

Sources: [src/deoptimizer/deoptimizer.cc:268-298](), [src/deoptimizer/deoptimizer.cc:330-454](), [src/codegen/compiler.cc:172-175]()

---

## Key Classes and Entities

**Class map of the deoptimizer subsystem**

```mermaid
classDiagram
    class Deoptimizer {
        +DeoptimizeKind deopt_kind_
        +Tagged~JSFunction~ function_
        +Address from_
        +int fp_to_sp_delta_
        +TranslatedState translated_state_
        +FrameDescription output_[]
        +int output_count_
        +static New(raw_fn, kind, from, delta, isolate) Deoptimizer*
        +static Grab(isolate) Deoptimizer*
        +DoComputeOutputFrames()
    }
    class TranslatedState {
        +vector~TranslatedFrame~ frames_
        +Init(fp, deopt_data, ...)
        +Prepare(fp)
    }
    class TranslatedFrame {
        +Kind kind_
        +SharedFunctionInfo shared_info_
        +BytecodeOffset bytecode_offset_
        +vector~TranslatedValue~ values_
    }
    class TranslatedValue {
        +Kind kind_
        +GetRawValue() Object
        +GetValue() Handle~Object~
    }
    class FrameDescription {
        +unsigned frame_size_
        +SetFrameSlot(offset, value)
        +SetCallerPc(offset, pc)
        +SetCallerFp(offset, fp)
    }
    class FrameWriter {
        +PushTranslatedValue(iterator, hint)
        +PushRawValue(value, hint)
        +PushCallerPc(pc)
        +PushCallerFp(fp)
        -top_offset_ unsigned
        -frame_ FrameDescription*
    }
    class FrameTranslationBuilder {
        +BeginInterpretedFrame(bytecode_offset, sfi_id, height)
        +StoreRegister(reg)
        +StoreStackSlot(index)
        +StoreLiteral(literal_id)
        +ToFrameTranslation(factory)
    }
    Deoptimizer --> TranslatedState
    Deoptimizer --> FrameDescription
    Deoptimizer --> FrameWriter
    TranslatedState --> TranslatedFrame
    TranslatedFrame --> TranslatedValue
    FrameWriter --> FrameDescription
```

Sources: [src/deoptimizer/deoptimizer.h:36-250](), [src/deoptimizer/translated-state.h:50-400](), [src/deoptimizer/deoptimizer.cc:122-264]()

---

## Compilation-Time: Recording Metadata

During code generation, each deoptimization point is represented as a `DeoptimizationExit`. `CodeGenerator::AssembleDeoptimizerCall()` emits the exit code and records metadata:

1. **Deoptimization ID**: An index into the `DeoptimizationData` table.
2. **Entry Builtin**: A call to a builtin (e.g., `Builtin::kDeoptimizationEntryEager`) that triggers the `Deoptimizer`.
3. **Frame Translation**: The compiler populates a `FrameTranslationBuilder` with instructions describing how to reconstruct each logical frame from registers and stack slots.

This data is finalized into a `DeoptimizationFrameTranslation` (a VLQ-encoded byte array) stored in the `DeoptimizationData` object attached to the compiled `Code`.

Sources: [src/codegen/compiler.cc:172-175](), [src/deoptimizer/frame-translation-builder.cc:1-80]()

---

## Frame Translation Opcodes

`DeoptimizationFrameTranslation` is interpreted by `TranslatedState` using `TranslationOpcode` values defined in `src/deoptimizer/translation-opcode.h`.

**Frame-boundary opcodes**:
- `BEGIN_WITH_FEEDBACK` / `BEGIN_WITHOUT_FEEDBACK`: Header of a translation sequence.
- `INTERPRETED_FRAME_WITH_RETURN` / `WITHOUT_RETURN`: Defines an Ignition frame.
- `CONSTRUCT_CREATE_STUB_FRAME`: Defines a constructor stub frame.
- `INLINED_EXTRA_ARGUMENTS`: Handles extra arguments pushed for an inlined call.
- `WASM_INLINED_INTO_JS_FRAME`: Defines a WebAssembly frame inlined into a JavaScript frame. [src/deoptimizer/translated-state.cc:85-95]()
- `BUILTIN_CONTINUATION_FRAME`, `JAVASCRIPT_BUILTIN_CONTINUATION_FRAME`, `JAVASCRIPT_BUILTIN_CONTINUATION_WITH_CATCH_FRAME`: Defines various builtin continuation frames. [src/deoptimizer/translated-state.cc:117-129]()
- `JS_TO_WASM_BUILTIN_CONTINUATION_FRAME`: Defines a JS-to-Wasm builtin continuation frame. [src/deoptimizer/translated-state.cc:132-144]()
- `LIFTOFF_FRAME`: Defines a Liftoff (Wasm baseline compiler) frame. [src/deoptimizer/translated-state.cc:146-155]()

**Value-slot opcodes**:
- `REGISTER` / `INT32_REGISTER` / `DOUBLE_REGISTER`: Value is in a CPU register.
- `STACK_SLOT` / `INT32_STACK_SLOT` / `DOUBLE_STACK_SLOT`: Value is at a stack offset.
- `LITERAL`: Constant from the literal pool.
- `CAPTURED_OBJECT`: A virtual object to be materialized on the heap.

Sources: [src/deoptimizer/translation-opcode.h:1-120](), [src/deoptimizer/translated-state.cc:40-200]()

---

## Frame Reconstruction: DoComputeOutputFrames

This is the core of the deoptimization process. `Deoptimizer::DoComputeOutputFrames()` reads the `DeoptimizationData` and produces one `FrameDescription` per logical frame (outermost + inlined).

**Reconstruction Flow**:
1. **Translate State**: `TranslatedState::Init()` decodes the byte stream into `TranslatedFrame` and `TranslatedValue` objects.
2. **Compute Frames**: For each `TranslatedFrame`, the `Deoptimizer` calls a specialized compute function (e.g., `DoComputeUnoptimizedFrame`).
3. **FrameWriter**: A `FrameWriter` fills the `FrameDescription` slots. It uses the `TranslatedValue` objects to fetch data from the optimized frame's register dump or stack.
4. **Return Address**: The topmost output frame's return address is set to a continuation builtin (e.g., `Builtin::kInterpreterEnterAtBytecode`) to resume the interpreter.

Sources: [src/deoptimizer/deoptimizer.cc:600-900](), [src/deoptimizer/translated-state.cc:300-800](), [src/deoptimizer/deoptimizer.cc:122-264]()

---

## Lazy Deoptimization: PC Patching

When lazy deoptimization is triggered (e.g., via `Deoptimizer::DeoptimizeFunction`), execution is not immediately interrupted. Instead:

1. **Marking**: The `Code` object is marked for deoptimization.
2. **PC Patching**: `Deoptimizer::DeoptimizeMarkedCode()` uses an `ActivationsFinder` to visit all threads. For each marked optimized frame, it looks up the `SafepointEntry` and replaces the return address on the stack with a trampoline PC using `PointerAuthentication::ReplacePC()` [src/deoptimizer/deoptimizer.cc:476-492]().
3. **Activation**: When the function next returns, it lands in the trampoline, which calls the `Deoptimizer`.

Sources: [src/deoptimizer/deoptimizer.cc:330-402](), [src/deoptimizer/deoptimizer.cc:476-492]()

---

## Object Materialization

Optimizing compilers perform escape analysis to eliminate heap allocations for objects that do not escape. If a function deoptimizes while holding such a "virtual" object, the `Deoptimizer` must materialize it:

1. `CAPTURED_OBJECT` opcodes in the translation mark a group of values as fields of a virtual object.
2. `TranslatedValue::MaterializeAt()` allocates the object on the heap and populates its fields.
3. **`MaterializedObjectStore`**: Caches these objects to ensure that if multiple frames refer to the same virtual object, identity is preserved.

Sources: [src/deoptimizer/translated-state.h:91-96](), [src/deoptimizer/translated-state.cc:600-900](), [src/deoptimizer/materialized-object-store.h:1-50]()

---

## Stack Frame Reconstruction Data Flow

```mermaid
flowchart LR
    subgraph "Optimized State"
        REG["Register Values\n(RegisterValues)"]
        STACK["Stack Slots\n(from Address)"]
    end
    
    subgraph "Deoptimizer Logic"
        TS["TranslatedState\n(Decodes Translation)"]
        TV["TranslatedValue\n(Fetches REG/STACK)"]
        FW["FrameWriter\n(Pushes to Description)"]
    end
    
    subgraph "Output State"
        FD["FrameDescription\n(Reconstructed Frame)"]
    end

    REG --> TV
    STACK --> TV
    TS --> TV
    TV --> FW
    FW --> FD
```

Sources: [src/deoptimizer/deoptimizer.cc:122-264](), [src/deoptimizer/translated-state.h:54-100](), [src/execution/frames.cc:163-200]()

---

# Page: Code Generation Backends

# Code Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/arm/builtins-arm.cc](src/builtins/arm/builtins-arm.cc)
- [src/builtins/arm64/builtins-arm64.cc](src/builtins/arm64/builtins-arm64.cc)
- [src/builtins/ia32/builtins-ia32.cc](src/builtins/ia32/builtins-ia32.cc)
- [src/builtins/x64/builtins-x64.cc](src/builtins/x64/builtins-x64.cc)
- [src/codegen/arm/macro-assembler-arm.cc](src/codegen/arm/macro-assembler-arm.cc)
- [src/codegen/arm/macro-assembler-arm.h](src/codegen/arm/macro-assembler-arm.h)
- [src/codegen/arm64/macro-assembler-arm64.cc](src/codegen/arm64/macro-assembler-arm64.cc)
- [src/codegen/arm64/macro-assembler-arm64.h](src/codegen/arm64/macro-assembler-arm64.h)
- [src/codegen/arm64/register-arm64.cc](src/codegen/arm64/register-arm64.cc)
- [src/codegen/arm64/register-arm64.h](src/codegen/arm64/register-arm64.h)
- [src/codegen/ia32/macro-assembler-ia32.cc](src/codegen/ia32/macro-assembler-ia32.cc)
- [src/codegen/ia32/macro-assembler-ia32.h](src/codegen/ia32/macro-assembler-ia32.h)
- [src/codegen/x64/macro-assembler-x64.cc](src/codegen/x64/macro-assembler-x64.cc)
- [src/codegen/x64/macro-assembler-x64.h](src/codegen/x64/macro-assembler-x64.h)
- [src/compiler/backend/arm/code-generator-arm.cc](src/compiler/backend/arm/code-generator-arm.cc)
- [src/compiler/backend/arm/instruction-selector-arm.cc](src/compiler/backend/arm/instruction-selector-arm.cc)
- [src/compiler/backend/arm64/code-generator-arm64.cc](src/compiler/backend/arm64/code-generator-arm64.cc)
- [src/compiler/backend/arm64/instruction-codes-arm64.h](src/compiler/backend/arm64/instruction-codes-arm64.h)
- [src/compiler/backend/arm64/instruction-scheduler-arm64.cc](src/compiler/backend/arm64/instruction-scheduler-arm64.cc)
- [src/compiler/backend/arm64/instruction-selector-arm64.cc](src/compiler/backend/arm64/instruction-selector-arm64.cc)
- [src/compiler/backend/ia32/code-generator-ia32.cc](src/compiler/backend/ia32/code-generator-ia32.cc)
- [src/compiler/backend/ia32/instruction-selector-ia32.cc](src/compiler/backend/ia32/instruction-selector-ia32.cc)
- [src/compiler/backend/instruction-codes.h](src/compiler/backend/instruction-codes.h)
- [src/compiler/backend/instruction-scheduler.cc](src/compiler/backend/instruction-scheduler.cc)
- [src/compiler/backend/instruction-selector.cc](src/compiler/backend/instruction-selector.cc)
- [src/compiler/backend/instruction-selector.h](src/compiler/backend/instruction-selector.h)
- [src/compiler/backend/x64/code-generator-x64.cc](src/compiler/backend/x64/code-generator-x64.cc)
- [src/compiler/backend/x64/instruction-selector-x64.cc](src/compiler/backend/x64/instruction-selector-x64.cc)
- [src/wasm/simd-shuffle.cc](src/wasm/simd-shuffle.cc)
- [src/wasm/simd-shuffle.h](src/wasm/simd-shuffle.h)
- [src/wasm/wasm-external-refs.cc](src/wasm/wasm-external-refs.cc)
- [src/wasm/wasm-external-refs.h](src/wasm/wasm-external-refs.h)
- [test/mjsunit/wasm/half-shuffles.js](test/mjsunit/wasm/half-shuffles.js)
- [test/mjsunit/wasm/quarter-shuffles.js](test/mjsunit/wasm/quarter-shuffles.js)
- [test/mjsunit/wasm/simd-replace-lane-zero.js](test/mjsunit/wasm/simd-replace-lane-zero.js)
- [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc](test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc)
- [test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h](test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h)
- [test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc](test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc)
- [test/unittests/wasm/simd-shuffle-unittest.cc](test/unittests/wasm/simd-shuffle-unittest.cc)

</details>



The code generation backend translates optimized Turboshaft IR into native machine code for target CPU architectures. This is the final stage of the optimizing compiler pipeline.

For earlier compilation stages, see [JavaScript Compilation Pipeline](#3). For detailed instruction selection and FlagsContinuation mechanics, see [Instruction Selection and Scheduling](#4.1). For MacroAssembler details by architecture, see [MacroAssembler Implementations](#4.2). For architecture-specific built-ins, see [Architecture-Specific Builtins](#4.3). For RISC-V specific backend details, see [RISC-V Architecture Support](#4.4).

## Overview

The backend pipeline consists of three phases executed by `Pipeline::GenerateCode()`:

1.  **Instruction Selection**: `InstructionSelector::SelectInstructions()` translates Turboshaft operations into `Instruction` objects with virtual registers.
2.  **Register Allocation**: `RegisterAllocator::AllocateRegisters()` assigns physical registers to virtual registers.
3.  **Code Generation**: `CodeGenerator::AssembleCode()` emits native machine code via `MacroAssembler`.

Title: Backend Pipeline: turboshaft::Graph to Code object
```mermaid
graph TB
    TSGraph["turboshaft::Graph<br/>optimized IR"]
    
    InstrSel["InstructionSelector"]
    InstrSeq["InstructionSequence<br/>instructions_<br/>blocks_"]
    
    RegAlloc["RegisterAllocator"]
    
    CodeGen["CodeGenerator"]
    MacroAsm["MacroAssembler<br/>architecture-specific"]
    Code["Code object"]
    
    TSGraph --> InstrSel
    InstrSel --> InstrSeq
    RegAlloc --> CodeGen
    CodeGen --> MacroAsm
    MacroAsm --> Code
```

Sources: [src/compiler/backend/instruction-selector.h:51-118](), [src/compiler/backend/instruction-selector.cc:119-172](), [src/compiler/backend/arm64/code-generator-arm64.cc:11-23]()

## Instruction Selection

`InstructionSelector` traverses the `turboshaft::Graph` in reverse post-order, converting each `turboshaft::Operation` into one or more `Instruction` objects. The selection is architecture-specific and uses pattern matching to generate optimal instruction sequences. For details, see [Instruction Selection and Scheduling](#4.1).

### InstructionSelector Class Hierarchy

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `InstructionSelector` | [src/compiler/backend/instruction-selector.h]() | Base class with `SelectInstructions()`, `VisitBlock()`, platform dispatch. |
| `OperandGenerator` | [src/compiler/backend/instruction-selector-impl.h]() | Creates `InstructionOperand` (registers, immediates, stack slots). |
| `Arm64OperandGenerator` | [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193]() | ARM64 immediate encoding, addressing modes. |
| `X64OperandConverter` | [src/compiler/backend/x64/code-generator-x64.cc:132-276]() | x64 memory operands, scale factors. |

Title: InstructionSelector class relationships
```mermaid
graph TB
    InstrSel["InstructionSelector<br/>SelectInstructions()<br/>VisitBlock(Block*)<br/>Emit(InstructionCode)"]
    
    OpGen["OperandGenerator<br/>UseRegister(OpIndex)<br/>DefineAsRegister(OpIndex)<br/>UseImmediate(OpIndex)"]
    
    InstrSeq["InstructionSequence<br/>AddInstruction(Instruction*)<br/>NextVirtualRegister()<br/>instructions_"]
    
    Arm64OpGen["Arm64OperandGenerator<br/>CanBeImmediate(OpIndex, ImmediateMode)<br/>UseOperand(OpIndex, ImmediateMode)"]
    
    X64OpGen["X64OperandConverter<br/>MemoryOperand(size_t*)<br/>ToOperand(InstructionOperand*)"]
    
    InstrSel --> OpGen
    OpGen --> InstrSeq
    InstrSel --> Arm64OpGen
    InstrSel --> X64OpGen
```

Sources: [src/compiler/backend/instruction-selector.h:51-118](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193](), [src/compiler/backend/x64/code-generator-x64.cc:132-276]()

### Pattern Matching and Addressing Modes

Instruction selection pattern-matches `turboshaft::LoadOp` and `turboshaft::StoreOp` to select optimal addressing modes. The selected mode is encoded in the `Instruction` opcode via `AddressingModeField`.

Title: ARM64 addressing mode selection from turboshaft::LoadOp
```mermaid
graph TD
    LoadStoreOp["turboshaft::LoadOp<br/>turboshaft::StoreOp"]
    
    kMode_MRI["kMode_MRI<br/>[base + imm12]<br/>Arm64OperandConverter::MemoryOperand()"]
    
    kMode_MRR["kMode_MRR<br/>[base + index]"]
    
    kMode_Root["kMode_Root<br/>[kRootRegister + offset]"]
    
    kMode_Operand2_R_LSL_I["kMode_Operand2_R_LSL_I<br/>[base + (index << scale)]"]
    
    LoadStoreOp --> kMode_MRI
    LoadStoreOp --> kMode_MRR
    LoadStoreOp --> kMode_Root
    LoadStoreOp --> kMode_Operand2_R_LSL_I
```

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:203-204](), [src/compiler/backend/arm64/code-generator-arm64.cc:143-168](), [src/compiler/backend/instruction-codes.h:28-45]()

`Arm64OperandGenerator::CanBeImmediate()` determines if a `turboshaft::ConstantOp` can be encoded as an immediate operand:

| ImmediateMode | Method | ARM64 Constraint |
| :--- | :--- | :--- |
| `kArithmeticImm` | `Assembler::IsImmAddSub()` | 12-bit unsigned, optional LSL #12. |
| `kLogical32Imm` | `Assembler::IsImmLogical()` | Bitmask pattern, 32-bit. |
| `kLogical64Imm` | `Assembler::IsImmLogical()` | Bitmask pattern, 64-bit. |
| `kLoadStoreImm8/16/32/64` | `Assembler::IsImmLSScaled()` | Scaled offset or signed 9-bit. |

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:112-177](), [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc:74-115]()

## Code Generation

`CodeGenerator::AssembleCode()` emits native machine code by iterating through the register-allocated `InstructionSequence` and calling `MacroAssembler` methods for each `Instruction`.

### CodeGenerator Methods

| Method | Responsibility | Key Operations |
| :--- | :--- | :--- |
| `AssembleCode()` | Main entry point | Iterates blocks, calls `AssembleBlock()`. |
| `AssembleBlock()` | Assembles one block | Emits instructions, handles block connectors. |
| `AssembleInstruction()` | Dispatches instruction | Calls `AssembleArchInstruction()` or `AssembleMove()`. |
| `AssembleArchInstruction()` | Emits arch-specific code | Switch on `ArchOpcode`, calls `masm()->`. |

Title: CodeGenerator method call hierarchy
```mermaid
graph TB
    AssembleCode["CodeGenerator::AssembleCode()"]
    
    AssembleBlock["AssembleBlock(InstructionBlock*)"]
    
    AssembleInstr["AssembleInstruction(Instruction*)"]
    
    AssembleArch["AssembleArchInstruction(Instruction*)<br/>switch(instr->arch_opcode())"]
    
    MacroAsm["MacroAssembler::Add()<br/>MacroAssembler::Ldr()<br/>etc."]
    
    FinishCode["FinishCode()<br/>creates Code object"]
    
    AssembleCode --> AssembleBlock
    AssembleBlock --> AssembleInstr
    AssembleInstr --> AssembleArch
    AssembleArch --> MacroAsm
    AssembleCode --> FinishCode
```

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:32-299](), [src/compiler/backend/x64/code-generator-x64.cc:132-276]()

### Out-of-Line Code

Complex operations that would bloat the main code stream are implemented as `OutOfLineCode` subclasses.

| OutOfLineCode Subclass | Purpose | Architectures |
| :--- | :--- | :--- |
| `OutOfLineRecordWrite` | Emits write barrier stub call. | x64, ARM64. |

`OutOfLineRecordWrite::Generate()` for ARM64:
1.  Decompress `value_` if pointer compression is enabled.
2.  Check page flags to see if pointers are interesting.
3.  Call appropriate barrier (Ephemeron, Indirect, or standard).

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:203-204]()

## MacroAssembler Abstraction

`MacroAssembler` provides an abstraction layer over the raw `Assembler`. It handles memory operations, tagged field access, and root register conventions. For details, see [MacroAssembler Implementations](#4.2).

### Root Register Convention
V8 uses a dedicated register (`kRootRegister`) to point to the `IsolateData` roots table.
-   **x64**: Uses `kRootRegister` (r13) [src/codegen/x64/macro-assembler-x64.cc:76-82]().
-   **ARM64**: Uses `x26` as the root register.

### Pointer Compression and Sandboxing
When pointer compression is enabled, `MacroAssembler` provides methods to load/store 32-bit compressed values and decompress them using the cage base.
-   `DecompressTagged`: Expands a 32-bit value to a 64-bit pointer.
-   `LoadTaggedField`: Handles decompression automatically [src/codegen/x64/macro-assembler-x64.cc:112-115]().
-   **Sandboxing**: `MacroAssembler` on x64 includes `EnterSandbox()` and `ExitSandbox()` for hardware-supported sandboxing [src/codegen/x64/macro-assembler-x64.cc:63-73]().

Sources: [src/codegen/x64/macro-assembler-x64.cc:59-133](), [src/codegen/arm64/macro-assembler-arm64.cc:59-97]()

## Multi-Architecture Support

V8 supports a wide range of architectures, each with its own `MacroAssembler` and `InstructionSelector` implementations.

| Architecture | Builtins Implementation | Liftoff (Wasm) Implementation |
| :--- | :--- | :--- |
| **x64** | [src/builtins/x64/builtins-x64.cc]() | `src/wasm/baseline/x64/liftoff-assembler-x64.h` |
| **ARM64** | [src/builtins/arm64/builtins-arm64.cc]() | `src/wasm/baseline/arm64/liftoff-assembler-arm64.h` |
| **ARM** | [src/builtins/arm/builtins-arm.cc]() | `src/wasm/baseline/arm/liftoff-assembler-arm.h` |
| **IA32** | [src/builtins/ia32/builtins-ia32.cc]() | `src/wasm/baseline/ia32/liftoff-assembler-ia32.h` |

### Architecture-Specific Builtins
Builtins like `JSConstructStubGeneric` are implemented manually in assembly for each architecture to handle frame setup and argument passing efficiently.
-   **x64**: `Generate_JSConstructStubGeneric` enters a `CONSTRUCT` frame and allocates the receiver [src/builtins/x64/builtins-x64.cc:169-196]().
-   **ARM64**: `Generate_JSConstructStubGeneric` handles frame setup and argument copying [src/builtins/arm64/builtins-arm64.cc:188-203]().
-   **ARM**: `Generate_JSConstructStubGeneric` pushes parameters and calls `Builtin::kFastNewObject` [src/builtins/arm/builtins-arm.cc:149-187]().
-   **IA32**: `Generate_JSConstructStubGeneric` pushes parameters and calls `Builtin::kFastNewObject` [src/builtins/ia32/builtins-ia32.cc:146-187]().

Sources: [src/builtins/x64/builtins-x64.cc:169-196](), [src/builtins/arm64/builtins-arm64.cc:188-203](), [src/builtins/arm/builtins-arm.cc:149-187](), [src/builtins/ia32/builtins-ia32.cc:146-187]()

## Instruction Scheduling

`InstructionScheduler` reorders instructions within a block to reduce pipeline stalls. It is used at the end of instruction selection [src/compiler/backend/instruction-selector.cc:144-146]().

Title: Instruction Scheduling Data Flow
```mermaid
graph LR
    InstrSeq["InstructionSequence"]
    Sched["InstructionScheduler"]
    Block["InstructionBlock"]
    
    InstrSeq --> Sched
    Sched -->|"Reorder"| Block
    Block -->|"Emit"| CodeGen["CodeGenerator"]
```

Sources: [src/compiler/backend/instruction-selector.cc:144-146](), [src/compiler/backend/instruction-selector.cc:174-190]()

---

# Page: Instruction Selection and Scheduling

# Instruction Selection and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/profile-data-reader.cc](src/builtins/profile-data-reader.cc)
- [src/builtins/profile-data-reader.h](src/builtins/profile-data-reader.h)
- [src/codegen/arm64/register-arm64.cc](src/codegen/arm64/register-arm64.cc)
- [src/codegen/arm64/register-arm64.h](src/codegen/arm64/register-arm64.h)
- [src/compiler/backend/arm/code-generator-arm.cc](src/compiler/backend/arm/code-generator-arm.cc)
- [src/compiler/backend/arm/instruction-selector-arm.cc](src/compiler/backend/arm/instruction-selector-arm.cc)
- [src/compiler/backend/arm64/code-generator-arm64.cc](src/compiler/backend/arm64/code-generator-arm64.cc)
- [src/compiler/backend/arm64/instruction-codes-arm64.h](src/compiler/backend/arm64/instruction-codes-arm64.h)
- [src/compiler/backend/arm64/instruction-scheduler-arm64.cc](src/compiler/backend/arm64/instruction-scheduler-arm64.cc)
- [src/compiler/backend/arm64/instruction-selector-arm64.cc](src/compiler/backend/arm64/instruction-selector-arm64.cc)
- [src/compiler/backend/block-position.cc](src/compiler/backend/block-position.cc)
- [src/compiler/backend/block-position.h](src/compiler/backend/block-position.h)
- [src/compiler/backend/ia32/code-generator-ia32.cc](src/compiler/backend/ia32/code-generator-ia32.cc)
- [src/compiler/backend/ia32/instruction-selector-ia32.cc](src/compiler/backend/ia32/instruction-selector-ia32.cc)
- [src/compiler/backend/instruction-codes.h](src/compiler/backend/instruction-codes.h)
- [src/compiler/backend/instruction-scheduler.cc](src/compiler/backend/instruction-scheduler.cc)
- [src/compiler/backend/instruction-selector.cc](src/compiler/backend/instruction-selector.cc)
- [src/compiler/backend/instruction-selector.h](src/compiler/backend/instruction-selector.h)
- [src/compiler/backend/instruction.cc](src/compiler/backend/instruction.cc)
- [src/compiler/backend/instruction.h](src/compiler/backend/instruction.h)
- [src/compiler/backend/x64/code-generator-x64.cc](src/compiler/backend/x64/code-generator-x64.cc)
- [src/compiler/backend/x64/instruction-selector-x64.cc](src/compiler/backend/x64/instruction-selector-x64.cc)
- [src/compiler/turboshaft/copying-phase.h](src/compiler/turboshaft/copying-phase.h)
- [src/compiler/turboshaft/graph.cc](src/compiler/turboshaft/graph.cc)
- [src/compiler/turboshaft/graph.h](src/compiler/turboshaft/graph.h)
- [src/compiler/turboshaft/instruction-selection-phase.cc](src/compiler/turboshaft/instruction-selection-phase.cc)
- [src/wasm/simd-shuffle.cc](src/wasm/simd-shuffle.cc)
- [src/wasm/simd-shuffle.h](src/wasm/simd-shuffle.h)
- [test/mjsunit/wasm/half-shuffles.js](test/mjsunit/wasm/half-shuffles.js)
- [test/mjsunit/wasm/quarter-shuffles.js](test/mjsunit/wasm/quarter-shuffles.js)
- [test/mjsunit/wasm/simd-replace-lane-zero.js](test/mjsunit/wasm/simd-replace-lane-zero.js)
- [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc](test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc)
- [test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h](test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h)
- [test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc](test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc)
- [test/unittests/wasm/simd-shuffle-unittest.cc](test/unittests/wasm/simd-shuffle-unittest.cc)

</details>



This page documents the instruction selection and scheduling phases of V8's compiler backend. These phases translate the compiler's intermediate representation (Turboshaft IR) into architecture-specific machine instructions and optionally reorder them for better performance.

**Purpose**: Instruction selection converts Turboshaft operations into `Instruction` objects that represent architecture-specific machine code. Instruction scheduling optimally reorders these instructions within basic blocks to minimize CPU pipeline stalls.

**Scope**: This page covers the `InstructionSelector` and `InstructionScheduler` classes, operand generation, pattern matching, and architecture-specific implementations. For information about the preceding compilation phases, see [Turboshaft Optimizing Compiler](#3.3). For code generation from instructions, see [Architecture-Specific Builtins](#4.3).

---

## Overview of the Pipeline

The instruction selection and scheduling phases occur after Turboshaft optimization and before final code generation.

```mermaid
graph LR
    TS["Turboshaft Graph<br/>(Operations)"]
    IS["InstructionSelector<br/>(Pattern Matching)"]
    SEQ["InstructionSequence<br/>(Machine Instructions)"]
    SCHED["InstructionScheduler<br/>(Optional Reordering)"]
    CG["CodeGenerator<br/>(Assembly Emission)"]
    
    TS --> IS
    IS --> SEQ
    SEQ --> SCHED
    SCHED --> CG
    
    IS -.->|"OperandGenerator<br/>FlagsContinuation"| SEQ
    SCHED -.->|"ScheduleGraph<br/>Dependency Analysis"| SEQ
```

**High-Level Flow**: Turboshaft operations are visited in reverse post-order and converted to instructions. Scheduling then reorders these instructions based on data dependencies and latencies.

Sources: [src/compiler/backend/instruction-selector.cc:120-173](), [src/compiler/backend/instruction-scheduler.cc:17-150]()

---

## Instruction Selection Process

The `InstructionSelector` class orchestrates the conversion from Turboshaft operations to machine instructions.

```mermaid
graph TB
    subgraph "InstructionSelector Main Flow"
        START["SelectInstructions()"]
        BLOCKS["Iterate Blocks<br/>(Reverse Post-Order)"]
        VISIT["VisitBlock(block)"]
        OPS["Visit Operations<br/>(Reverse Order)"]
        EMIT["Emit Instructions"]
    end
    
    subgraph "Per-Operation Processing"
        MATCH["Pattern Matching"]
        FLAGS["FlagsContinuation<br/>Handling"]
        OPERANDS["Operand Generation"]
        INSTR["Create Instruction"]
    end
    
    subgraph "State Management"
        VREGS["Virtual Registers<br/>GetVirtualRegister()"]
        EFFECTS["Effect Levels<br/>GetEffectLevel()"]
        USED["Usage Tracking<br/>MarkAsUsed()"]
    end
    
    START --> BLOCKS
    BLOCKS --> VISIT
    VISIT --> OPS
    OPS --> MATCH
    MATCH --> FLAGS
    FLAGS --> OPERANDS
    OPERANDS --> INSTR
    INSTR --> EMIT
    
    OPERANDS -.-> VREGS
    MATCH -.-> EFFECTS
    OPS -.-> USED
```

**SelectInstructions Flow**: The selector visits each block and its operations, performing pattern matching and emitting instructions while tracking virtual registers and effects.

Sources: [src/compiler/backend/instruction-selector.cc:120-173](), [src/compiler/backend/instruction-selector.h:308-700]()

### Key Classes and Methods

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `InstructionSelector` | `SelectInstructions()`, `VisitBlock()`, `Emit()`, `EmitWithContinuation()` | Main orchestrator; owns virtual register allocation and effect level tracking |
| `OperandGenerator` | `UseRegister()`, `UseImmediate()`, `DefineAsRegister()`, `TempRegister()` | Creates `InstructionOperand` objects with register allocator constraints |
| `FlagsContinuation` | `ForBranch()`, `ForDeoptimize()`, `ForSet()`, `ForTrap()`, `ForSelect()` | Encodes how condition flags are consumed; fused into the flag-setting instruction's opcode |
| `InstructionSequence` | `AddInstruction()`, `StartBlock()`, `EndBlock()`, `NextVirtualRegister()` | Output container: indexed by `RpoNumber`, holds `InstructionBlock` and `Instruction` lists |
| `InstructionScheduler` | `AddInstruction()`, `StartBlock()`, `EndBlock()` | Optional post-selection phase that reorders instructions within a block |

`InstructionSelector` tracks two important per-operation maps:

- `virtual_registers_`: maps `OpIndex` → virtual register number (used by register allocator) [src/compiler/backend/instruction-selector.cc:81-82]()
- `effect_level_`: maps `OpIndex` → integer monotonically increasing at each memory read, used by `CanCover()` [src/compiler/backend/instruction-selector.cc:80-80]()

Sources: [src/compiler/backend/instruction-selector.h:308-700](), [src/compiler/backend/instruction-selector.cc:51-119](), [src/compiler/backend/instruction-selector.cc:501-576]()

### Operation Visiting

Each Turboshaft operation type has a corresponding `Visit` method in `InstructionSelector`. The architecture-specific implementations are in separate files that `#include` a shared template.

**`InstructionSelector` visit dispatch (architecture file layout)**

```mermaid
graph LR
    subgraph "turboshaft Operations (operations.h)"
        BINOP["WordBinopOp"]
        LOAD["LoadOp"]
        STORE["StoreOp"]
        BR["BranchOp"]
        CALL["CallOp"]
        SHIFT["ShiftOp"]
        PHI["PhiOp"]
    end

    subgraph "InstructionSelector Visit Methods"
        VBINOP["VisitWordBinop()"]
        VLOAD["VisitLoad()"]
        VSTORE["VisitStore()"]
        VBR["VisitBranch()"]
        VCALL["VisitCall()"]
        VSHIFT["VisitShift()"]
        VPHI["VisitPhi()"]
    end

    subgraph "Per-arch files (backend/arch/)"
        ARM64["instruction-selector-arm64.cc"]
        X64["instruction-selector-x64.cc"]
        IA32["instruction-selector-ia32.cc"]
        ARM["instruction-selector-arm.cc"]
    end

    BINOP --> VBINOP
    LOAD --> VLOAD
    STORE --> VSTORE
    BR --> VBR
    CALL --> VCALL
    SHIFT --> VSHIFT
    PHI --> VPHI

    VBINOP -.-> ARM64
    VBINOP -.-> X64
    VBINOP -.-> IA32
    VBINOP -.-> ARM
```

Operations that have no instruction-level analogue (e.g. `TruncateWord64ToWord32` where truncation is implicit) emit `kArchNop` or are folded into the consuming instruction via `CanCover()`.

Sources: [src/compiler/backend/instruction-selector.cc:37-49](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:195-202]()

### CanCover and Effect Levels

`CanCover(user, node)` determines whether the instruction emitted for `user` can subsume `node` (i.e., generate both in one instruction). The conditions are:

1. `node` must be in the same basic block as the current block being visited.
2. `node` must have no effect-producing outputs, **or** its `effect_level_` must equal the current block's effect level — meaning no memory-reading operation has occurred between `node` and `user`. [src/compiler/backend/instruction-selector.cc:47-49]()
3. `node` must have exactly one user (`is_exclusive_user_of`).

The `effect_level_` for each operation is set during block traversal: each operation that `CanReadMemory()` increments a counter, stored in `effect_level_[]`. This prevents incorrectly fusing a load with an add when an aliasing store sits between them.

Sources: [src/compiler/backend/instruction-selector.cc:361-396](), [src/compiler/backend/instruction-selector.cc:557-576]()

---

## Pattern Matching and Operand Generation

Instruction selection performs sophisticated pattern matching to utilize complex addressing modes and instruction variants.

### Pattern Matching Examples

The selector tries to combine multiple operations into a single instruction. For example, on ARM64:

```mermaid
graph TB
    subgraph "Pattern: Add with Shifted Operand"
        ADD["WordBinopOp::kAdd"]
        LEFT["left operand"]
        SHIFT["ShiftOp::kShiftLeft"]
        CONST["ConstantOp (shift amount)"]
        
        ADD -->|input 0| LEFT
        ADD -->|input 1| SHIFT
        SHIFT -->|input 0| VAL["value to shift"]
        SHIFT -->|input 1| CONST
    end
    
    subgraph "Generated Instruction"
        INSTR["kArm64Add<br/>mode: kMode_Operand2_R_LSL_I"]
        IN0["input[0] = left"]
        IN1["input[1] = value"]
        IN2["input[2] = shift_amount"]
        
        INSTR -.-> IN0
        INSTR -.-> IN1
        INSTR -.-> IN2
    end
    
    ADD ==>|"TryMatchAnyShift()"| INSTR
```

**Shift Combining**: The selector recognizes when a shift operation feeds into an add and generates a single instruction with a shifted operand.

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:360-398](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:615-639]()

### Common Pattern Matchers

| Function | Pattern | Example |
|----------|---------|---------|
| `TryMatchAnyShift()` | Shift operations used as operands | `x + (y << 2)` → ADD with shifted operand |
| `MatchScaledIndex()` | Index scaling in memory operations | `base[index * 4]` → Load with scaled index [src/compiler/backend/x64/instruction-selector-x64.cc:177-200]() |
| `TryMatchBaseWithScaledIndexAndDisplacementForWordBinop()` | Complex addressing | `base + index*scale + offset` [src/compiler/backend/x64/instruction-selector-x64.cc:230-260]() |
| `CanBeImmediate()` | Checks if a constant fits in an architecture's immediate field | [src/compiler/backend/arm64/instruction-selector-arm64.cc:138-177]() |

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:360-506](), [src/compiler/backend/x64/instruction-selector-x64.cc:177-260](), [src/compiler/backend/ia32/instruction-selector-ia32.cc:84-135]()

### Operand Types and Generation

`OperandGenerator` (defined in `instruction-selector-impl.h`) creates `InstructionOperand` objects. The kind of operand created determines what constraint the register allocator sees:

**`OperandGenerator` method → register allocator constraint mapping**

```mermaid
graph TB
    subgraph "Input Operand Methods"
        UR["UseRegister(node)\nany register, live until instr"]
        UI["UseImmediate(node)\nconstant embedded in opcode"]
        UA["UseAny(node)\nregister or stack slot"]
        UAE["UseAnyAtEnd(node)\nany, live through end"]
        URE["UseRegisterAtEnd(node)\nregister, live through continuation"]
        UUE["UseUniqueRegister(node)\ndistinct from outputs"]
        UF["UseFixed(node, reg)\nspecific physical register"]
    end

    subgraph "Output Operand Methods"
        DAR["DefineAsRegister(node)\nassign virtual register"]
        DAF["DefineAsFixed(node, reg)\nspecific physical register"]
        DSA["DefineSameAsFirst(node)\noutput aliases input 0"]
    end

    subgraph "Temporary Methods"
        TR["TempRegister()\nscratch, no virtual reg"]
        TI["TempImmediate(v)\nembedded constant"]
        TDF["TempDoubleRegister()"]
    end
```

The virtual register assigned by `DefineAsRegister` is recorded in `InstructionSelector::virtual_registers_` via `GetVirtualRegister(node)`.

Sources: [src/compiler/backend/instruction-selector-impl.h:1-400](), [src/compiler/backend/instruction-selector.cc:501-511]()

### Architecture-Specific Operand Generators

Each architecture extends `OperandGenerator` with platform-specific methods:

**ARM64** (`Arm64OperandGenerator`):
- `CanBeImmediate(value, mode)` - Checks if value fits in immediate field [src/compiler/backend/arm64/instruction-selector-arm64.cc:138-177]()
- `UseOperand(node, mode)` - Creates operand based on addressing mode [src/compiler/backend/arm64/instruction-selector-arm64.cc:51-56]()
- `UseRegisterOrImmediateZero(node)` - Uses zero register for constant zero [src/compiler/backend/arm64/instruction-selector-arm64.cc:74-79]()

**x64** (`X64OperandConverter`):
- `MemoryOperand()` - Creates x64 memory operands with base+index+displacement [src/compiler/backend/x64/code-generator-x64.cc:193-215]()
- `InputImmediate()` - Converts constant to x64 immediate format [src/compiler/backend/x64/code-generator-x64.cc:138-140]()
- `ToOperand(InstructionOperand* op, int extra)` - Converts stack slot to x64 `Operand` [src/compiler/backend/x64/code-generator-x64.cc:166-169]()

**IA32** (`IA32OperandConverter`):
- `MemoryOperand()` - Creates IA32 memory operands with base+index+displacement [src/compiler/backend/ia32/code-generator-ia32.cc:108-176]()
- `InputImmediate()` - Converts constant to IA32 immediate format [src/compiler/backend/ia32/code-generator-ia32.cc:70-73]()
- `ToOperand(InstructionOperand* op, int extra)` - Converts stack slot to IA32 `Operand` [src/compiler/backend/ia32/code-generator-ia32.cc:51-61]()

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193](), [src/compiler/backend/x64/code-generator-x64.cc:132-276](), [src/compiler/backend/ia32/code-generator-ia32.cc:36-192]()

---

## Flags Continuation

`FlagsContinuation` (declared in `instruction-selector.h`) enables fusing a flag-setting instruction with its consumer so no spills or moves can be inserted between them.

**`FlagsContinuation` modes and factory methods**

```mermaid
graph TB
    subgraph "FlagsContinuation modes (FlagsMode enum)"
        NONE["kFlags_none\n(no continuation)"]
        BRANCH["kFlags_branch\nForBranch(cond, true_block, false_block)"]
        CBRANCH["kFlags_conditional_branch\nForConditionalBranch(compares, ...)"]
        DEOPT["kFlags_deoptimize\nForDeoptimize(cond, reason, frame_state)"]
        SET["kFlags_set\nForSet(cond, result_node)"]
        SELECT["kFlags_select\nForSelect(cond, result, true_val, false_val)"]
        TRAP["kFlags_trap\nForTrap(cond, trap_id)"]
        CTRAP["kFlags_conditional_trap\nForConditionalTrap(compares, ...)"]
    end

    subgraph "Encode into InstructionCode"
        FMFIELD["FlagsModeField::encode(mode_)"]
        FCFIELD["FlagsConditionField::encode(condition_)"]
    end

    BRANCH --> FMFIELD
    DEOPT --> FMFIELD
    SET --> FMFIELD
    FMFIELD --> FCFIELD
```

**Concrete example — compare fused with branch**: When visiting a `BranchOp` whose condition is a `ComparisonOp`, the selector creates a `FlagsContinuation::ForBranch(kSignedLessThan, true_block, false_block)` [src/compiler/backend/instruction-selector.h:71-75]() and passes it to `EmitWithContinuation()`. The resulting `Instruction` has an opcode packing the condition and mode.

**Conditional compare chains** (`kFlags_conditional_branch`, `kFlags_conditional_trap`): ARM64 supports up to `kMaxCompareChainSize` (4) chained `CCMP` comparisons before the final branch [src/compiler/backend/instruction-selector.h:64-65]().

Sources: [src/compiler/backend/instruction-selector.h:48-265](), [src/compiler/backend/instruction-selector.cc:956-1010]()

---

## Instruction Scheduling

`InstructionScheduler` (in `instruction-scheduler.cc`, `instruction-scheduler.h`) optionally reorders instructions within a single basic block to improve CPU pipeline utilization.

**`InstructionScheduler` internals**

```mermaid
graph TB
    subgraph "InstructionScheduler public interface"
        SI["StartBlock(RpoNumber)"]
        AI["AddInstruction(Instruction*)"]
        EI["EndBlock(RpoNumber, terminator)"]
    end

    subgraph "ScheduleGraphNode fields"
        SGN["ScheduleGraphNode"]
        INSTR_F["instr_: Instruction*"]
        SUCC_F["successors_: ZoneVector"]
        UNSCH["unscheduled_predecessors_count_: int"]
        SCYC["start_cycle_: int"]
        TLAT["total_latency_: int"]
    end

    subgraph "SchedulingQueue"
        SQ["SchedulingQueue"]
        READY["ready_: ZoneVector"]
        WAITING["waiting_: ZoneVector"]
        ADVANCE["Advance(cycle)"]
        PBC["PopBestCandidate(cycle)"]
    end

    subgraph "Dependency analysis"
        DATADEP["Data dependency\n(def-use via virtual registers)"]
        MEMDEP["Memory dependency\n(kIsLoadOperation / kHasSideEffect flags)"]
        CTRLDEP["Control dependency\n(kIsCallWithReturnAddress barrier)"]
    end

    SI --> SGN
    AI --> SGN
    EI --> SQ

    SGN --> INSTR_F
    SGN --> SUCC_F
    SGN --> UNSCH
    SGN --> SCYC
    SGN --> TLAT

    SQ --> READY
    SQ --> WAITING
    SQ --> ADVANCE
    SQ --> PBC

    SGN -.-> DATADEP
    SGN -.-> MEMDEP
    SGN -.-> CTRLDEP
```

Each `ScheduleGraphNode` computes its `total_latency_` as the maximum sum of instruction latencies along any path to a block-exit node. `start_cycle_` is set when all predecessors have been scheduled.

Sources: [src/compiler/backend/instruction-scheduler.cc:17-150](), [src/compiler/backend/instruction-scheduler.h:1-200]()

### Instruction Flags and Latencies

`GetTargetInstructionFlags(instr)` and `GetInstructionLatency(instr)` are implemented per architecture. The flags govern which reorderings are safe:

```mermaid
graph LR
    subgraph "Flag constants (instruction-scheduler.h)"
        NONE2["kNoOpcodeFlags\n pure — freely reorderable"]
        LOAD2["kIsLoadOperation\n loads can reorder past other loads"]
        SIDE2["kHasSideEffect\n stores, calls, branches — ordering barrier"]
        CALL2["kIsCallWithReturnAddress\n full barrier for memory and control"]
    end

    subgraph "Per-arch implementations"
        ARM64S["instruction-scheduler-arm64.cc\nGetTargetInstructionFlags()\nGetInstructionLatency()"]
        X64S["instruction-scheduler-x64.cc\nGetTargetInstructionFlags()\nGetInstructionLatency()"]
    end

    NONE2 -.-> ARM64S
    LOAD2 -.-> ARM64S
    SIDE2 -.-> ARM64S
    CALL2 -.-> X64S
```

`SchedulerSupported()` returns `true` for ARM64 [src/compiler/backend/arm64/instruction-scheduler-arm64.cc:11-11]() and x64 [src/compiler/backend/x64/instruction-scheduler-x64.cc:11-11]().

Sources: [src/compiler/backend/arm64/instruction-scheduler-arm64.cc:11-450](), [src/compiler/backend/x64/instruction-scheduler-x64.cc:11-400]()

---

## Key Data Structures

### Instruction and InstructionCode

An `Instruction` (defined in `instruction.h`) holds:

- `opcode_` — `InstructionCode`: packed 32-bit value encoding arch opcode, addressing mode, flags mode/condition [src/compiler/backend/instruction.h:600-650]()
- `inputs_`, `outputs_`, `temps_` — arrays of `InstructionOperand` [src/compiler/backend/instruction.h:650-700]()

**`InstructionCode` bit-field layout (instruction-codes.h)**

```mermaid
graph LR
    IC["InstructionCode\n(uint32_t)"]
    AOF["ArchOpcodeField\nbits 0-15\ne.g. kArm64Add32"]
    AMF["AddressingModeField\nbits 16-20\ne.g. kMode_MRI"]
    FMF["FlagsModeField\nbits 21-23\ne.g. kFlags_branch"]
    FCF["FlagsConditionField\nbits 24-27\ne.g. kSignedLessThan"]
    MAF["AccessModeField\nbits 28-29\ne.g. kMemoryAccessProtected..."]

    IC --> AOF
    IC --> AMF
    IC --> FMF
    IC --> FCF
    IC --> MAF
```

`InstructionSequence` is the primary output container [src/compiler/backend/instruction.h:1100-1200]().

Sources: [src/compiler/backend/instruction.h:600-1200](), [src/compiler/backend/instruction-codes.h:1-300]()

---

## Example: Complete Selection Flow

This traces instruction selection for an `Add(constant, Shift(param, left, 2))` on ARM64.

**ARM64 Add + shift pattern (VisitBinopImpl)**

```mermaid
graph TB
    subgraph "Input Turboshaft operations"
        V1["v1 = ConstantOp(word32, 5)"]
        V2["v2 = ParameterOp(0)"]
        V3["v3 = ShiftOp(v2, shift_left, 2)"]
        V4["v4 = WordBinopOp(kAdd, v1, v3)"]
    end

    subgraph "VisitWordBinop on v4 (ARM64)"
        CHECK["TryMatchAnyShift(selector, v4, v3, &opcode, ...)"]
        MATCH["ShiftOp::kShiftLeft found\nopcode |= kMode_Operand2_R_LSL_I"]
        GEN["inputs[0] = UseRegisterOrImmediateZero(v1)\ninputs[1] = UseRegister(v2)\ninputs[2] = UseImmediate(2)"]
        EMIT2["Emit(kArm64Add32 | kMode_Operand2_R_LSL_I,\nDefineAsRegister(v4), inputs)"]
    end

    subgraph "Resulting Instruction"
        INST["Instruction:\nopcode: kArm64Add32 | kMode_Operand2_R_LSL_I\noutputs: [vreg(v4)]\ninputs: [imm(5), vreg(v2), imm(2)]"]
    end

    V4 --> CHECK
    CHECK --> MATCH
    MATCH --> GEN
    GEN --> EMIT2
    EMIT2 --> INST
```

`TryMatchAnyShift()` calls `CanCover(v4, v3)` to verify folding is safe [src/compiler/backend/arm64/instruction-selector-arm64.cc:615-660]().

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:360-398](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:615-660](), [src/compiler/backend/instruction-selector.cc:361-380]()

---

# Page: MacroAssembler Implementations

# MacroAssembler Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/arm/builtins-arm.cc](src/builtins/arm/builtins-arm.cc)
- [src/builtins/arm64/builtins-arm64.cc](src/builtins/arm64/builtins-arm64.cc)
- [src/builtins/ia32/builtins-ia32.cc](src/builtins/ia32/builtins-ia32.cc)
- [src/builtins/x64/builtins-x64.cc](src/builtins/x64/builtins-x64.cc)
- [src/codegen/arm/assembler-arm-inl.h](src/codegen/arm/assembler-arm-inl.h)
- [src/codegen/arm/assembler-arm.cc](src/codegen/arm/assembler-arm.cc)
- [src/codegen/arm/assembler-arm.h](src/codegen/arm/assembler-arm.h)
- [src/codegen/arm/constants-arm.cc](src/codegen/arm/constants-arm.cc)
- [src/codegen/arm/constants-arm.h](src/codegen/arm/constants-arm.h)
- [src/codegen/arm/macro-assembler-arm.cc](src/codegen/arm/macro-assembler-arm.cc)
- [src/codegen/arm/macro-assembler-arm.h](src/codegen/arm/macro-assembler-arm.h)
- [src/codegen/arm64/assembler-arm64-inl.h](src/codegen/arm64/assembler-arm64-inl.h)
- [src/codegen/arm64/assembler-arm64.h](src/codegen/arm64/assembler-arm64.h)
- [src/codegen/arm64/instructions-arm64.cc](src/codegen/arm64/instructions-arm64.cc)
- [src/codegen/arm64/instructions-arm64.h](src/codegen/arm64/instructions-arm64.h)
- [src/codegen/arm64/macro-assembler-arm64.cc](src/codegen/arm64/macro-assembler-arm64.cc)
- [src/codegen/arm64/macro-assembler-arm64.h](src/codegen/arm64/macro-assembler-arm64.h)
- [src/codegen/ia32/assembler-ia32-inl.h](src/codegen/ia32/assembler-ia32-inl.h)
- [src/codegen/ia32/assembler-ia32.cc](src/codegen/ia32/assembler-ia32.cc)
- [src/codegen/ia32/assembler-ia32.h](src/codegen/ia32/assembler-ia32.h)
- [src/codegen/ia32/macro-assembler-ia32.cc](src/codegen/ia32/macro-assembler-ia32.cc)
- [src/codegen/ia32/macro-assembler-ia32.h](src/codegen/ia32/macro-assembler-ia32.h)
- [src/codegen/reloc-info.cc](src/codegen/reloc-info.cc)
- [src/codegen/reloc-info.h](src/codegen/reloc-info.h)
- [src/codegen/x64/assembler-x64-inl.h](src/codegen/x64/assembler-x64-inl.h)
- [src/codegen/x64/assembler-x64.cc](src/codegen/x64/assembler-x64.cc)
- [src/codegen/x64/assembler-x64.h](src/codegen/x64/assembler-x64.h)
- [src/codegen/x64/macro-assembler-x64.cc](src/codegen/x64/macro-assembler-x64.cc)
- [src/codegen/x64/macro-assembler-x64.h](src/codegen/x64/macro-assembler-x64.h)
- [src/codegen/x64/register-x64.h](src/codegen/x64/register-x64.h)
- [src/deoptimizer/deoptimize-reason.h](src/deoptimizer/deoptimize-reason.h)
- [src/diagnostics/disassembler.cc](src/diagnostics/disassembler.cc)
- [src/wasm/wasm-external-refs.cc](src/wasm/wasm-external-refs.cc)
- [src/wasm/wasm-external-refs.h](src/wasm/wasm-external-refs.h)
- [test/mjsunit/regress/regress-498010834.js](test/mjsunit/regress/regress-498010834.js)
- [test/unittests/assembler/assembler-x64-unittest.cc](test/unittests/assembler/assembler-x64-unittest.cc)

</details>



## Purpose and Scope

This page documents V8's `MacroAssembler` abstraction layer: a set of per-architecture classes that sit above the raw assembler and provide V8-specific code generation primitives. These include operations for loading and storing tagged heap object fields, emitting write barriers, accessing roots, resolving external references, and managing sandbox/pointer compression invariants.

This page covers the `MacroAssembler` classes for x64, ARM64, ARM, IA32, and Loong64. For RISC-V specifically, see [RISC-V Architecture Support](#4.4). For architecture-specific built-in function stubs (JSEntry, constructors, etc.) that use these assemblers, see [Architecture-Specific Builtins](#4.3). For how the compiler's instruction selection drives code generation using `MacroAssembler`, see [Instruction Selection and Scheduling](#4.1).

---

## Class Hierarchy and File Organization

Each architecture has its own `MacroAssembler` class declared in a platform-specific header and included transitively through the umbrella header `src/codegen/macro-assembler.h`. The platform header must not be included directly.

**Diagram: MacroAssembler class inheritance and file layout**

```mermaid
classDiagram
    class "AssemblerBase" {
        +pc_offset()
        +buffer_
    }
    class "Assembler_x64" {
        +movq()
        +leaq()
        +addq()
    }
    class "Assembler_arm64" {
        +Ldr()
        +Str()
        +Add()
    }
    class "Assembler_arm" {
        +ldr()
        +str()
        +add()
    }
    class "Assembler_ia32" {
        +mov()
        +lea()
        +add()
    }
    class "MacroAssemblerBase" {
        +kRootRegister
        +root_array_available_
        +LoadRoot()
        +RootRegisterOffsetForRootIndex()
    }
    class "SharedMacroAssembler_x64_ia32" {
        +Negps()
        +Negpd()
    }
    class "MacroAssembler_x64" {
        +LoadTaggedField()
        +StoreTaggedField()
        +DecompressTagged()
        +RecordWriteField()
        +ExternalReferenceAsOperand()
    }
    class "MacroAssembler_arm64" {
        +LoadTaggedField()
        +StoreTaggedField()
        +RecordWriteField()
        +Mov()
    }
    class "MacroAssembler_arm" {
        +LoadTaggedField()
        +StoreTaggedField()
        +RecordWriteField()
        +Move()
    }
    class "MacroAssembler_ia32" {
        +LoadTaggedField()
        +StoreTaggedField()
        +RecordWriteField()
        +Move()
    }

    AssemblerBase <|-- Assembler_x64
    AssemblerBase <|-- Assembler_arm64
    AssemblerBase <|-- Assembler_arm
    AssemblerBase <|-- Assembler_ia32
    Assembler_x64 <|-- SharedMacroAssembler_x64_ia32
    Assembler_ia32 <|-- SharedMacroAssembler_x64_ia32
    SharedMacroAssembler_x64_ia32 <|-- MacroAssembler_x64
    SharedMacroAssembler_x64_ia32 <|-- MacroAssembler_ia32
    MacroAssemblerBase <|-- MacroAssembler_arm64
    MacroAssemblerBase <|-- MacroAssembler_arm
```

Sources: [src/codegen/x64/macro-assembler-x64.h:60-63](), [src/codegen/arm64/macro-assembler-arm64.h:205-207](), [src/codegen/arm/macro-assembler-arm.h:60-63](), [src/codegen/ia32/macro-assembler-ia32.h:60-63]()

| Architecture | Header | Implementation |
|---|---|---|
| x64 | `src/codegen/x64/macro-assembler-x64.h` | `src/codegen/x64/macro-assembler-x64.cc` |
| ARM64 | `src/codegen/arm64/macro-assembler-arm64.h` | `src/codegen/arm64/macro-assembler-arm64.cc` |
| ARM | `src/codegen/arm/macro-assembler-arm.h` | `src/codegen/arm/macro-assembler-arm.cc` |
| IA32 | `src/codegen/ia32/macro-assembler-ia32.h` | `src/codegen/ia32/macro-assembler-ia32.cc` |

The pattern `#include "src/codegen/macro-assembler.h"` selects the right architecture header automatically. The per-architecture headers each assert they are included via the umbrella: `#error This header must be included via macro-assembler.h`.

Sources: [src/codegen/x64/macro-assembler-x64.h:8-10](), [src/codegen/arm64/macro-assembler-arm64.h:8-10](), [src/codegen/arm/macro-assembler-arm.h:8-10](), [src/codegen/ia32/macro-assembler-ia32.h:8-10]()

---

## The Root Register Convention

A dedicated hardware register, `kRootRegister`, is reserved in supported architectures to hold a pointer into the `IsolateData` structure at a fixed bias. This enables efficient access to:

- The roots array (frequently-used heap constants like `undefined`, `null`, `true`, `false`)
- The external reference table (for isolate-independent code)
- Isolate fields accessible as fixed offsets from `kRootRegister`

**Diagram: Root register access pattern**

```mermaid
flowchart TD
    kRootRegister["kRootRegister\n(dedicated hw reg)"] --> IsolateData["IsolateData struct\n(fixed layout)"]
    IsolateData --> RootsTable["roots_table_\n(RootIndex offsets)"]
    IsolateData --> ExtRefTable["external_reference_table_\n(ExternalReferenceTable)"]
    IsolateData --> TrustedCageBase["trusted_cage_base_offset\n(sandbox)"]
    IsolateData --> BuiltinEntries["builtin_entry_table_\n(Builtin indices)"]
    IsolateData --> JSDispatchTable["js_dispatch_table_\n(JSDispatchEntry[])"]
```

Sources: [src/codegen/x64/macro-assembler-x64.cc:76-89](), [src/codegen/x64/macro-assembler-x64.cc:117-130]()

### Root Load/Store Methods

| Method | Description |
|---|---|
| `LoadRoot(dst, RootIndex)` | Loads a root value into a register [src/codegen/x64/macro-assembler-x64.h:84]() |
| `LoadTaggedRoot(dst, RootIndex)` | Loads a tagged (possibly compressed) root [src/codegen/x64/macro-assembler-x64.cc:202-206]() |
| `PushRoot(RootIndex)` | Pushes a root value onto the stack [src/codegen/x64/macro-assembler-x64.h:97]() |
| `CompareRoot(reg, RootIndex)` | Emits a comparison with a root |
| `LoadRootRelative(dst, int32_t offset)` | Loads word at `kRootRegister + offset` [src/codegen/x64/macro-assembler-x64.cc:127-129]() |
| `StoreRootRelative(int32_t offset, src)` | Stores to `kRootRegister + offset` [src/codegen/x64/macro-assembler-x64.cc:131-133]() |
| `InitializeRootRegister()` | Sets up the register from `ExternalReference::isolate_root` |

On ARM64, `InitializeRootRegister` is not explicitly defined in `macro-assembler-arm64.cc` but the `kRootRegister` is used extensively for root-relative access.

Sources: [src/codegen/x64/macro-assembler-x64.cc:202-228](), [src/codegen/x64/macro-assembler-x64.h:84-88](), [src/codegen/x64/macro-assembler-x64.h:97](), [src/codegen/x64/macro-assembler-x64.cc:127-133]()

---

## Tagged Field Load and Store

V8 heap objects store references as "tagged" values — pointers with a low tag bit indicating whether they are Smis or heap object pointers. When pointer compression is enabled (`COMPRESS_POINTERS_BOOL`), these are stored as 32-bit compressed values that must be decompressed.

**Diagram: Tagged field access and decompression on x64**

```mermaid
flowchart TD
    A["LoadTaggedField(dst, field_operand)"]
    B{"COMPRESS_POINTERS_BOOL?"}
    C["DecompressTagged(dst, field_operand)\n= movl + addq kRootRegister (or cage base)"]
    D["mov_tagged(dst, field_operand)\n(full pointer move)"]
    A --> B
    B -- "yes" --> C
    B -- "no" --> D

    E["StoreTaggedField(dst_field_operand, value)"]
    F{"COMPRESS_POINTERS_BOOL?"}
    G["movl (32-bit store)"]
    H["movq (64-bit store)"]
    E --> F
    F -- "yes" --> G
    F -- "no" --> H
```

Sources: [src/codegen/x64/macro-assembler-x64.cc:321-328](), [src/codegen/x64/macro-assembler-x64.cc:377-394]()

### Tagged Field API

| Method | Description |
|---|---|
| `LoadTaggedField(dst, Operand)` | Load and decompress a tagged field [src/codegen/x64/macro-assembler-x64.cc:321-328]() |
| `LoadTaggedFieldWithoutDecompressing(dst, Operand)` | Explicit 32-bit load, no decompression [src/codegen/x64/macro-assembler-x64.cc:329-332]() |
| `StoreTaggedField(dst_operand, Register)` | Store 32-bit (compressed) or 64-bit (uncompressed) [src/codegen/x64/macro-assembler-x64.cc:377-394]() |
| `AtomicStoreTaggedField(dst_operand, Register)` | Atomic exchange store for tagged fields [src/codegen/x64/macro-assembler-x64.cc:406-415]() |
| `DecompressTagged(dst, src)` | Decompress a 32-bit value into a 64-bit pointer [src/codegen/x64/macro-assembler-x64.cc:334-375]() |

On ARM64, `DecompressTagged` uses `Add` with `kPtrComprCageBaseRegister` if the value is not a Smi. [src/codegen/arm64/macro-assembler-arm64.cc:300-341]()

Sources: [src/codegen/x64/macro-assembler-x64.cc:321-415](), [src/codegen/arm64/macro-assembler-arm64.cc:300-341]()

---

## Write Barriers

When a pointer is stored into a heap object field, V8's garbage collector must be notified to maintain remembered sets.

**Diagram: Write barrier call chain**

```mermaid
flowchart LR
    RecordWriteField["RecordWriteField(object, offset,\n value, slot_addr, ...)"]
    SmiCheck["JumpIfSmi / MaybeJumpIfReadOnlyOrSmallSmi"]
    ComputeSlot["leaq slot_address, FieldOperand(object, offset)"]
    RecordWrite["RecordWrite(object, slot_address,\n value, save_fp, ...)"]
    CheckPageFlag["CheckPageFlag / JumpIfMarking"]
    CallBarrier["CallBuiltin(WriteBarrier / EphemeronKeyBarrier\n / IndirectPointerBarrier)"]

    RecordWriteField --> SmiCheck
    SmiCheck -- "not smi" --> ComputeSlot
    ComputeSlot --> RecordWrite
    RecordWrite --> CheckPageFlag
    CheckPageFlag -- "page dirty or marking" --> CallBarrier
```

Sources: [src/codegen/x64/macro-assembler-x64.cc:455-502](), [src/codegen/x64/macro-assembler-x64.cc:1030-1130]()

### Write Barrier Methods

| Method | Used For |
|---|---|
| `RecordWriteField(object, offset, value, ...)` | Primary entry point for field stores [src/codegen/x64/macro-assembler-x64.cc:1030-1100]() |
| `CallEphemeronKeyBarrier(object, offset, fp_mode)` | Ephemeron (WeakMap key) barriers [src/codegen/x64/macro-assembler-x64.cc:1102-1115]() |
| `CallIndirectPointerBarrier(object, offset, fp_mode, tag)` | Barriers for indirect/trusted pointer fields [src/codegen/x64/macro-assembler-x64.cc:1117-1130]() |

For ARM, `RecordWrite` checks the page flags (`MemoryChunk::kPointersToHereAreInterestingMask`) and calls the appropriate runtime stub if needed. [src/codegen/arm/macro-assembler-arm.cc:1000-1070]()

Sources: [src/codegen/x64/macro-assembler-x64.cc:1030-1130](), [src/codegen/arm/macro-assembler-arm.cc:1000-1070]()

---

## External References

External references are addresses of C++ functions, runtime data, and Isolate fields.

**Diagram: ExternalReference resolution on x64**

```mermaid
flowchart TD
    Start["ExternalReferenceAsOperand(reference, scratch)"]
    A{"root_array_available?"}
    B{"IsIsolateFieldId?"}
    C["return Operand(kRootRegister,\n offset_from_root_register)"]
    D{"enable_root_relative_access\nAND delta fits int32?"}
    E["return Operand(kRootRegister, delta)"]
    F{"isolate_independent_code?"}
    G{"IsAddressableThroughRootRegister?"}
    H["return Operand(kRootRegister, offset)"]
    I["movq scratch, [kRootRegister + ExtRefTableEntry]\nreturn Operand(scratch, 0)"]
    J["Move(scratch, reference)\nreturn Operand(scratch, 0)"]

    Start --> A
    A -- "yes" --> B
    A -- "no" --> J
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
    F -- "yes" --> G
    F -- "no" --> J
    G -- "yes" --> H
    G -- "no" --> I
```

Sources: [src/codegen/x64/macro-assembler-x64.cc:158-190]()

---

## Sandbox and Pointer Compression Support

When the V8 sandbox is active, pointers are stored as handles into dedicated tables.

### Pointer Types and Resolution

| Pointer Type | Method | Table/Mechanism |
|---|---|---|
| **External** | `LoadExternalPointerField` | `ExternalPointerTable` [src/codegen/x64/macro-assembler-x64.cc:704-758]() |
| **Indirect** | `LoadIndirectPointerField` | `TrustedPointerTable` or `CodePointerTable` [src/codegen/x64/macro-assembler-x64.cc:843-973]() |
| **Sandboxed**| `LoadSandboxedPointerField`| Shifted and biased relative to cage base |

On x64, `LoadExternalPointerField` loads a 32-bit handle, shifts it by `kExternalPointerIndexShift`, and indexes into the table address stored in `IsolateData`. [src/codegen/x64/macro-assembler-x64.cc:704-758]()

Sources: [src/codegen/x64/macro-assembler-x64.cc:704-758](), [src/codegen/x64/macro-assembler-x64.cc:843-973]()

### Sandbox Hardware Support (x64)

The x64 `MacroAssembler` includes support for Intel PKEY/MPK sandboxing:
- `EnterSandbox()` / `ExitSandbox()`: Uses `rdpkru`/`wrpkru` to toggle access. [src/codegen/x64/macro-assembler-x64.cc:504-666]()
- `ExceptionHandler()`: Ensures sandboxed execution mode is correctly handled during exceptions. [src/codegen/x64/macro-assembler-x64.cc:63-73]()

Sources: [src/codegen/x64/macro-assembler-x64.cc:63-73](), [src/codegen/x64/macro-assembler-x64.cc:504-666]()

---

## Architecture-Specific Details

### ARM64

- `PushCPURegList` / `PopCPURegList`: Push/pop up to four registers at a time using `stp`/`ldp`. [src/codegen/arm64/macro-assembler-arm64.cc:59-97]()
- `PushAll` / `PopAll`: Efficiently saves/restores entire `RegList` sets, ensuring 16-byte alignment by using `xzr` if the count is odd. [src/codegen/arm64/macro-assembler-arm64.cc:99-139]()
- `RequiredStackSizeForCallerSaved`: Calculates the bytes needed for `kCallerSaved` registers plus FP registers (64-bit D or 128-bit Q for Wasm). [src/codegen/arm64/macro-assembler-arm64.cc:141-155]()

Sources: [src/codegen/arm64/macro-assembler-arm64.cc:59-139](), [src/codegen/arm64/macro-assembler-arm64.cc:141-155]()

### ARM

- `PushCallerSaved` / `PopCallerSaved`: Saves/restores `kCallerSaved` registers and `lr`. If `SaveFPRegsMode::kSave` is specified, it also saves `DwVfpRegister`s. [src/codegen/arm/macro-assembler-arm.cc:60-94]()
- `LoadFromConstantsTable`: Loads a constant from the `kBuiltinsConstantsTable` using an offset from the `kRootRegister`. [src/codegen/arm/macro-assembler-arm.cc:96-105]()
- `ExternalReferenceAsOperand`: Resolves external references, leveraging root-relative access or the external reference table when available. [src/codegen/arm/macro-assembler-arm.cc:125-157]()

Sources: [src/codegen/arm/macro-assembler-arm.cc:60-94](), [src/codegen/arm/macro-assembler-arm.cc:96-105](), [src/codegen/arm/macro-assembler-arm.cc:125-157]()

### IA32

- Does not have a dedicated `kRootRegister` always available; it falls back to embedding absolute addresses or using the root register if explicitly initialized. [src/codegen/ia32/macro-assembler-ia32.cc:80-238]()
- `LoadRoot`: Loads a root value, potentially using `kRootRegister` if available, otherwise embedding the address. [src/codegen/ia32/macro-assembler-ia32.cc:190-238]()
- `LoadAddress`: Loads an external reference address, handling `IsolateFieldId` and root-relative access. [src/codegen/ia32/macro-assembler-ia32.cc:140-188]()

Sources: [src/codegen/ia32/macro-assembler-ia32.cc:80-238](), [src/codegen/ia32/macro-assembler-ia32.cc:140-188](), [src/codegen/ia32/macro-assembler-ia32.cc:190-238]()

---

## Stack and Frame Management

All implementations provide `EnterFrame` and `LeaveFrame` to manage standard V8 stack frames.

| Method | Description |
|---|---|
| `Prologue()` | Emits the standard function prologue. |
| `StubPrologue(type)` | Emits prologue for a specific `StackFrame::Type`. |
| `DropArguments(reg)` | Removes arguments from the stack after a call. [src/builtins/x64/builtins-x64.cc:130]() |

In `Builtins::Generate_JSConstructStubGeneric`, `EnterFrame(StackFrame::CONSTRUCT)` is used to set up the environment for object allocation and constructor invocation. [src/builtins/x64/builtins-x64.cc:180]()

Sources: [src/builtins/x64/builtins-x64.cc:130](), [src/builtins/x64/builtins-x64.cc:180](), [src/builtins/arm64/builtins-arm64.cc:81-82](), [src/builtins/arm/builtins-arm.cc:99-100](), [src/builtins/ia32/builtins-ia32.cc:93-94]()

---

# Page: Architecture-Specific Builtins

# Architecture-Specific Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/arm/builtins-arm.cc](src/builtins/arm/builtins-arm.cc)
- [src/builtins/arm64/builtins-arm64.cc](src/builtins/arm64/builtins-arm64.cc)
- [src/builtins/ia32/builtins-ia32.cc](src/builtins/ia32/builtins-ia32.cc)
- [src/builtins/loong64/builtins-loong64.cc](src/builtins/loong64/builtins-loong64.cc)
- [src/builtins/mips64/builtins-mips64.cc](src/builtins/mips64/builtins-mips64.cc)
- [src/builtins/ppc/builtins-ppc.cc](src/builtins/ppc/builtins-ppc.cc)
- [src/builtins/s390/builtins-s390.cc](src/builtins/s390/builtins-s390.cc)
- [src/builtins/x64/builtins-x64.cc](src/builtins/x64/builtins-x64.cc)
- [src/codegen/arm/macro-assembler-arm.cc](src/codegen/arm/macro-assembler-arm.cc)
- [src/codegen/arm/macro-assembler-arm.h](src/codegen/arm/macro-assembler-arm.h)
- [src/codegen/arm64/macro-assembler-arm64.cc](src/codegen/arm64/macro-assembler-arm64.cc)
- [src/codegen/arm64/macro-assembler-arm64.h](src/codegen/arm64/macro-assembler-arm64.h)
- [src/codegen/ia32/macro-assembler-ia32.cc](src/codegen/ia32/macro-assembler-ia32.cc)
- [src/codegen/ia32/macro-assembler-ia32.h](src/codegen/ia32/macro-assembler-ia32.h)
- [src/codegen/loong64/macro-assembler-loong64.cc](src/codegen/loong64/macro-assembler-loong64.cc)
- [src/codegen/loong64/macro-assembler-loong64.h](src/codegen/loong64/macro-assembler-loong64.h)
- [src/codegen/mips64/macro-assembler-mips64.cc](src/codegen/mips64/macro-assembler-mips64.cc)
- [src/codegen/mips64/macro-assembler-mips64.h](src/codegen/mips64/macro-assembler-mips64.h)
- [src/codegen/ppc/macro-assembler-ppc.cc](src/codegen/ppc/macro-assembler-ppc.cc)
- [src/codegen/ppc/macro-assembler-ppc.h](src/codegen/ppc/macro-assembler-ppc.h)
- [src/codegen/s390/macro-assembler-s390.cc](src/codegen/s390/macro-assembler-s390.cc)
- [src/codegen/s390/macro-assembler-s390.h](src/codegen/s390/macro-assembler-s390.h)
- [src/codegen/x64/macro-assembler-x64.cc](src/codegen/x64/macro-assembler-x64.cc)
- [src/codegen/x64/macro-assembler-x64.h](src/codegen/x64/macro-assembler-x64.h)
- [src/compiler/backend/loong64/code-generator-loong64.cc](src/compiler/backend/loong64/code-generator-loong64.cc)
- [src/compiler/backend/loong64/instruction-selector-loong64.cc](src/compiler/backend/loong64/instruction-selector-loong64.cc)
- [src/compiler/backend/mips64/code-generator-mips64.cc](src/compiler/backend/mips64/code-generator-mips64.cc)
- [src/compiler/backend/mips64/instruction-selector-mips64.cc](src/compiler/backend/mips64/instruction-selector-mips64.cc)
- [src/compiler/backend/ppc/code-generator-ppc.cc](src/compiler/backend/ppc/code-generator-ppc.cc)
- [src/compiler/backend/ppc/instruction-codes-ppc.h](src/compiler/backend/ppc/instruction-codes-ppc.h)
- [src/compiler/backend/ppc/instruction-scheduler-ppc.cc](src/compiler/backend/ppc/instruction-scheduler-ppc.cc)
- [src/compiler/backend/ppc/instruction-selector-ppc.cc](src/compiler/backend/ppc/instruction-selector-ppc.cc)
- [src/compiler/backend/s390/code-generator-s390.cc](src/compiler/backend/s390/code-generator-s390.cc)
- [src/compiler/backend/s390/instruction-selector-s390.cc](src/compiler/backend/s390/instruction-selector-s390.cc)
- [src/maglev/s390/maglev-assembler-s390.cc](src/maglev/s390/maglev-assembler-s390.cc)
- [src/wasm/baseline/arm/liftoff-assembler-arm-inl.h](src/wasm/baseline/arm/liftoff-assembler-arm-inl.h)
- [src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h](src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h)
- [src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h](src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h)
- [src/wasm/baseline/liftoff-assembler.h](src/wasm/baseline/liftoff-assembler.h)
- [src/wasm/baseline/loong64/liftoff-assembler-loong64-inl.h](src/wasm/baseline/loong64/liftoff-assembler-loong64-inl.h)
- [src/wasm/baseline/mips64/liftoff-assembler-mips64-inl.h](src/wasm/baseline/mips64/liftoff-assembler-mips64-inl.h)
- [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h](src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h)
- [src/wasm/baseline/s390/liftoff-assembler-s390-inl.h](src/wasm/baseline/s390/liftoff-assembler-s390-inl.h)
- [src/wasm/baseline/x64/liftoff-assembler-x64-inl.h](src/wasm/baseline/x64/liftoff-assembler-x64-inl.h)
- [src/wasm/wasm-external-refs.cc](src/wasm/wasm-external-refs.cc)
- [src/wasm/wasm-external-refs.h](src/wasm/wasm-external-refs.h)

</details>



This page documents the architecture-specific built-in function stubs that V8 generates at startup time for each supported CPU architecture. These stubs provide the low-level trampolines, entry points, and protocol bridges between C++ runtime code and JavaScript (and WebAssembly) execution.

This page covers only the hand-written, per-architecture implementations in `src/builtins/<arch>/`. For the higher-level builtin system (the `BUILTIN` macro, `builtins-definitions.h`, and platform-independent builtins written in the CodeStubAssembler), see [Runtime Functions and Builtins](#2.3) and [Code Stub Assembler and Low-Level Code Generation](#2.3.1). For the MacroAssembler abstractions that these stubs use to emit instructions, see [MacroAssembler Implementations](#4.2).

---

## File Organization

Each supported architecture has a single large file containing all architecture-specific builtin implementations:

| Architecture | File | Guard Macro |
|---|---|---|
| x64 | `src/builtins/x64/builtins-x64.cc` | `V8_TARGET_ARCH_X64` |
| ARM64 | `src/builtins/arm64/builtins-arm64.cc` | `V8_TARGET_ARCH_ARM64` |
| ARM (32-bit) | `src/builtins/arm/builtins-arm.cc` | `V8_TARGET_ARCH_ARM` |
| IA32 | `src/builtins/ia32/builtins-ia32.cc` | `V8_TARGET_ARCH_IA32` |
| PPC64 | `src/builtins/ppc/builtins-ppc.cc` | `V8_TARGET_ARCH_PPC64` |
| S390X | `src/builtins/s390/builtins-s390.cc` | `V8_TARGET_ARCH_S390X` |
| LoongArch64 | `src/builtins/loong64/builtins-loong64.cc` | `V8_TARGET_ARCH_LOONG64` |
| MIPS64 | `src/builtins/mips64/builtins-mips64.cc` | `V8_TARGET_ARCH_MIPS64` |
| RISC-V | `src/builtins/riscv/builtins-riscv.cc` | `V8_TARGET_ARCH_RISCV64` / `V8_TARGET_ARCH_RISCV32` |

Sources: [src/builtins/x64/builtins-x64.cc:5-5](), [src/builtins/arm64/builtins-arm64.cc:5-5](), [src/builtins/ppc/builtins-ppc.cc:5-5](), [src/builtins/s390/builtins-s390.cc:5-5](), [src/builtins/loong64/builtins-loong64.cc:5-5](), [src/builtins/mips64/builtins-mips64.cc:5-5]()

---

## Builtin Generation Pattern

Each architecture-specific builtin is a static method on the `Builtins` class, named `Generate_<Name>`. These methods take a `MacroAssembler* masm` argument and emit machine code directly. They are invoked during snapshot generation.

Every file defines the macro:

```cpp
#define __ ACCESS_MASM(masm)
```

This macro allows code like `__ LoadU64(r3, ...)` to compile to `masm->LoadU64(r3, ...)`, making the generation code read like assembly pseudocode.

**Builtin function map across all architectures:**

```mermaid
graph LR
  subgraph "x64"
    x64_Adaptor["Generate_Adaptor"]
    x64_ConstructGeneric["Generate_JSConstructStubGeneric"]
    x64_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    x64_Resume["Generate_ResumeGeneratorTrampoline"]
    x64_WasmSuspend["Generate_WasmSuspend"]
    x64_WasmResume["Generate_WasmResume"]
    x64_CET["Generate_CallToAdaptShadowStackForDeopt"]
    x64_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    x64_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "ARM64"
    a64_Adaptor["Generate_Adaptor"]
    a64_ConstructGeneric["Generate_JSConstructStubGeneric"]
    a64_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    a64_Resume["Generate_ResumeGeneratorTrampoline"]
    a64_WasmSuspend["Generate_WasmSuspend"]
    a64_WasmResume["Generate_WasmResume"]
    a64_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    a64_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "IA32"
    ia32_Adaptor["Generate_Adaptor"]
    ia32_ConstructGeneric["Generate_JSConstructStubGeneric"]
    ia32_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    ia32_Resume["Generate_ResumeGeneratorTrampoline"]
    ia32_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    ia32_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "ARM"
    arm_Adaptor["Generate_Adaptor"]
    arm_ConstructGeneric["Generate_JSConstructStubGeneric"]
    arm_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    arm_Resume["Generate_ResumeGeneratorTrampoline"]
    arm_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    arm_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "PPC64"
    ppc64_Adaptor["Generate_Adaptor"]
    ppc64_ConstructGeneric["Generate_JSConstructStubGeneric"]
    ppc64_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    ppc64_Resume["Generate_ResumeGeneratorTrampoline"]
    ppc64_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    ppc64_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "S390X"
    s390x_Adaptor["Generate_Adaptor"]
    s390x_ConstructGeneric["Generate_JSConstructStubGeneric"]
    s390x_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    s390x_Resume["Generate_ResumeGeneratorTrampoline"]
    s390x_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    s390x_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "LoongArch64"
    la64_Adaptor["Generate_Adaptor"]
    la64_ConstructGeneric["Generate_JSConstructStubGeneric"]
    la64_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    la64_Resume["Generate_ResumeGeneratorTrampoline"]
    la64_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    la64_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end
  subgraph "MIPS64"
    mips64_Adaptor["Generate_Adaptor"]
    mips64_ConstructGeneric["Generate_JSConstructStubGeneric"]
    mips64_ConstructHelper["Generate_JSBuiltinsConstructStubHelper"]
    mips64_Resume["Generate_ResumeGeneratorTrampoline"]
    mips64_DeoptLazyFastCall["Generate_DeoptimizationEntry_LazyAfterFastCall"]
    mips64_InterpreterOSR["Generate_InterpreterOnStackReplacement_ToBaseline"]
  end

  Builtins["class Builtins"] --> x64_Adaptor
  Builtins --> x64_ConstructGeneric
  Builtins --> x64_ConstructHelper
  Builtins --> x64_Resume
  Builtins --> x64_WasmSuspend
  Builtins --> x64_WasmResume
  Builtins --> x64_CET
  Builtins --> x64_DeoptLazyFastCall
  Builtins --> x64_InterpreterOSR

  Builtins --> a64_Adaptor
  Builtins --> a64_ConstructGeneric
  Builtins --> a64_ConstructHelper
  Builtins --> a64_Resume
  Builtins --> a64_WasmSuspend
  Builtins --> a64_WasmResume
  Builtins --> a64_DeoptLazyFastCall
  Builtins --> a64_InterpreterOSR

  Builtins --> ia32_Adaptor
  Builtins --> ia32_ConstructGeneric
  Builtins --> ia32_ConstructHelper
  Builtins --> ia32_Resume
  Builtins --> ia32_DeoptLazyFastCall
  Builtins --> ia32_InterpreterOSR

  Builtins --> arm_Adaptor
  Builtins --> arm_ConstructGeneric
  Builtins --> arm_ConstructHelper
  Builtins --> arm_Resume
  Builtins --> arm_DeoptLazyFastCall
  Builtins --> arm_InterpreterOSR

  Builtins --> ppc64_Adaptor
  Builtins --> ppc64_ConstructGeneric
  Builtins --> ppc64_ConstructHelper
  Builtins --> ppc64_Resume
  Builtins --> ppc64_DeoptLazyFastCall
  Builtins --> ppc64_InterpreterOSR

  Builtins --> s390x_Adaptor
  Builtins --> s390x_ConstructGeneric
  Builtins --> s390x_ConstructHelper
  Builtins --> s390x_Resume
  Builtins --> s390x_DeoptLazyFastCall
  Builtins --> s390x_InterpreterOSR

  Builtins --> la64_Adaptor
  Builtins --> la64_ConstructGeneric
  Builtins --> la64_ConstructHelper
  Builtins --> la64_Resume
  Builtins --> la64_DeoptLazyFastCall
  Builtins --> la64_InterpreterOSR

  Builtins --> mips64_Adaptor
  Builtins --> mips64_ConstructGeneric
  Builtins --> mips64_ConstructHelper
  Builtins --> mips64_Resume
  Builtins --> mips64_DeoptLazyFastCall
  Builtins --> mips64_InterpreterOSR
```
Sources: [src/builtins/x64/builtins-x64.cc:45-53](), [src/builtins/arm64/builtins-arm64.cc:55-62](), [src/builtins/ia32/builtins-ia32.cc:42-48](), [src/builtins/arm/builtins-arm.cc:43-53](), [src/builtins/ppc/builtins-ppc.cc:300-305](), [src/builtins/s390/builtins-s390.cc:300-305](), [src/builtins/loong64/builtins-loong64.cc:44-49](), [src/builtins/mips64/builtins-mips64.cc:44-49]()

---

## Common Register Conventions

Each architecture uses a fixed register assignment for the JavaScript calling convention. These are defined in `src/codegen/interface-descriptors.h` and respected by all architecture builtins.

| Role | x64 | ARM64 | IA32 | PPC64 | S390X | LoongArch64 | MIPS64 | RISC-V |
|---|---|---|---|---|---|---|---|---|
| Argument count (`argc`) | `rax` | `x0` | `eax` | `r3` | `r2` | `a0` | `a0` | `a0` |
| Function (`target`) | `rdi` | `x1` | `edi` | `r4` | `r3` | `a1` | `a1` | `a1` |
| New target | `rdx` | `x3` | `edx` | `r6` | `r5` | `a3` | `a3` | `a3` |
| Context (`cp`) | `rsi` | `cp`/`x26` | `esi` | `cp`/`r30` | `cp`/`r13` | `cp`/`s7` | `cp`/`s7` | `cp` |
| Return address | `rsp` | `lr`/`x30` | stack | `lr` | `r14` | `ra` | `ra` | `ra` |

The `cp` (context pointer) register is a V8-defined alias loaded from `JSFunction::kContextOffset` at call setup and preserved across calls.

Sources: [src/builtins/x64/builtins-x64.cc:85-141](), [src/builtins/arm64/builtins-arm64.cc:66-183](), [src/builtins/ia32/builtins-ia32.cc:81-141](), [src/builtins/arm/builtins-arm.cc:84-145](), [src/builtins/ppc/builtins-ppc.cc:300-305](), [src/builtins/s390/builtins-s390.cc:300-305](), [src/builtins/loong64/builtins-loong64.cc:77-121](), [src/builtins/mips64/builtins-mips64.cc:77-121]()

---

## JSEntry Trampolines

The JSEntry trampolines are the bridge between C++ code (the embedder or V8 internals) and JavaScript execution. They are invoked with the native C calling convention and must save/restore all C callee-saved registers.

### Generate_JSEntryVariant

All variants (`Generate_JSEntry`, `Generate_JSConstructEntry`, `Generate_JSRunMicrotasksEntry`) delegate to the internal helper `Generate_JSEntryVariant`, which differs only in the `StackFrame::Type` pushed and the trampoline builtin invoked.

**JSEntry frame layout (approximate, x64):**

```mermaid
block-beta
  columns 1
  block:frame["Entry Frame (top to bottom on stack)"]
    A["rbp (caller frame pointer)"]
    B["StackFrame::TypeToMarker(type)"]
    C["context slot"]
    D["r12, r13, r14, r15  (callee-saved)"]
    E["rbx"]
    F["[Windows: rdi, rsi, XMM6-XMM15]"]
    G["c_entry_fp (saved & cleared)"]
    H["fast_c_call_caller_fp (saved & cleared)"]
    I["fast_c_call_caller_pc (saved & cleared)"]
    J["OUTERMOST_JSENTRY_FRAME or INNER_JSENTRY_FRAME marker"]
  end
```

Sources: [src/builtins/x64/builtins-x64.cc:346-510](), [src/builtins/ppc/builtins-ppc.cc:813-983](), [src/builtins/loong64/builtins-loong64.cc:529-713](), [src/builtins/s390/builtins-s390.cc:813-983]()

**JSEntry call flow:**

```mermaid
sequenceDiagram
  participant "C++ Embedder"
  participant "Generate_JSEntry (entry frame)"
  participant "PushStackHandler"
  participant "Generate_JSEntryTrampoline (internal frame)"
  participant "Builtins::Call / Builtins::Construct"
  participant "JS Function"

  "C++ Embedder" ->> "Generate_JSEntry (entry frame)": JSEntryFunction(root_value, new_target, target, receiver, argc, argv)
  "Generate_JSEntry (entry frame)" ->> "Generate_JSEntry (entry frame)": Save callee-saved regs; init kRootRegister; push entry frame
  "Generate_JSEntry (entry frame)" ->> "PushStackHandler": Install exception handler
  "Generate_JSEntry (entry frame)" ->> "Generate_JSEntryTrampoline (internal frame)": CallBuiltin(kJSEntryTrampoline)
  "Generate_JSEntryTrampoline (internal frame)" ->> "Generate_JSEntryTrampoline (internal frame)": Load context; stack overflow check; push arguments from argv
  "Generate_JSEntryTrampoline (internal frame)" ->> "Builtins::Call / Builtins::Construct": CallBuiltin(kCall or kConstruct)
  "Builtins::Call / Builtins::Construct" ->> "JS Function": Execute
  "JS Function" -->> "Generate_JSEntry (entry frame)": Return result
  "Generate_JSEntry (entry frame)" -->> "C++ Embedder": Return Address/Exception
```

Sources: [src/builtins/x64/builtins-x64.cc:336-569](), [src/builtins/arm64/builtins-arm64.cc:436-561](), [src/builtins/loong64/builtins-loong64.cc:529-793]()

---

## Constructor Stubs

### Generate_JSConstructStubGeneric

This is the ES5/ES6 constructor call stub. Its state at entry includes `argc` (untagged), the `constructor function`, and `new.target`.

**Flow:**

```mermaid
flowchart TD
  A["Enter CONSTRUCT frame\nPush cp, argc, function, padding, new.target"] --> B{"Is derived\nclass constructor?"}
  B -- "No (not derived)" --> C["CallBuiltin(kFastNewObject)\nAllocate implicit receiver"]
  B -- "Yes (derived)" --> D["Use TheHoleValue\nas receiver"]
  C --> E["post_instantiation_deopt_entry\n(deoptimizer re-enters here)"]
  D --> E
  E --> F["Pop new.target\nPush receiver (two copies)\nCopy arguments to stack"]
  F --> G["InvokeFunctionWithNewTarget\n(calls constructor)"]
  G --> H{"Return value\n= undefined?"}
  H -- "Yes" --> I["Use on-stack receiver"]
  H -- "No" --> J{"Is it an\nECMA object?"}
  J -- "Yes" --> K["Use return value"]
  J -- "No" --> I
```

The `masm->isolate()->heap()->SetConstructStubCreateDeoptPCOffset(...)` call records the PC offset so the deoptimizer can re-enter at `post_instantiation_deopt_entry` after re-allocating the receiver.
Sources: [src/builtins/x64/builtins-x64.cc:170-324](), [src/builtins/arm64/builtins-arm64.cc:189-371](), [src/builtins/ia32/builtins-ia32.cc:146-299](), [src/builtins/arm/builtins-arm.cc:150-299](), [src/builtins/ppc/builtins-ppc.cc:309-458](), [src/builtins/s390/builtins-s390.cc:309-458](), [src/builtins/loong64/builtins-loong64.cc:126-279](), [src/builtins/mips64/builtins-mips64.cc:126-279]()

---

## Generator Resumption

### Generate_ResumeGeneratorTrampoline

Resumes execution of a suspended `JSGeneratorObject`.

**Steps:**

1. Store the input value into `JSGeneratorObject::kInputOrDebugPosOffset` [src/builtins/loong64/builtins-loong64.cc:331-340]().
2. Load the suspended function and its context [src/builtins/loong64/builtins-loong64.cc:342-350]().
3. Check debug hooks for stepping [src/builtins/loong64/builtins-loong64.cc:354-370]().
4. Load the entry point and parameter count. On architectures with leaptiering (LoongArch64, ARM64), this is loaded from the JS dispatch table [src/builtins/loong64/builtins-loong64.cc:379-392]().
5. Copy parameters from the `FixedArray` back onto the stack and push the receiver [src/builtins/loong64/builtins-loong64.cc:420-450]().
6. Set `new.target` to the generator object and jump to the function entry [src/builtins/loong64/builtins-loong64.cc:480-488]().

Sources: [src/builtins/loong64/builtins-loong64.cc:331-488](), [src/builtins/x64/builtins-x64.cc:636-750](), [src/builtins/arm64/builtins-arm64.cc:375-432](), [src/builtins/ia32/builtins-ia32.cc:303-360](), [src/builtins/arm/builtins-arm.cc:303-360](), [src/builtins/ppc/builtins-ppc.cc:462-519](), [src/builtins/s390/builtins-s390.cc:462-519](), [src/builtins/mips64/builtins-mips64.cc:331-488]()

---

## On-Stack Replacement (OSR)

### Generate_InterpreterOnStackReplacement_ToBaseline

Converts a live interpreter frame into a baseline (Sparkplug) frame.

**Steps:**

1. Load the closure from the current frame [src/builtins/ppc/builtins-ppc.cc:181-190]().
2. Load `SharedFunctionInfo` and reset its age [src/builtins/ppc/builtins-ppc.cc:195-205]().
3. Load function data; assert it is baseline code (`CODE_TYPE`) [src/builtins/ppc/builtins-ppc.cc:43-51]().
4. Compute the baseline PC for the current bytecode offset via `baseline_pc_for_next_executed_bytecode` [src/builtins/ppc/builtins-ppc.cc:250-265]().
5. Call `Generate_OSREntry` to jump into the baseline code [src/builtins/ppc/builtins-ppc.cc:92-99]().

Sources: [src/builtins/ppc/builtins-ppc.cc:181-285](), [src/builtins/s390/builtins-s390.cc:183-279](), [src/builtins/x64/builtins-x64.cc:573-632](), [src/builtins/arm64/builtins-arm64.cc:565-624](), [src/builtins/ia32/builtins-ia32.cc:364-423](), [src/builtins/arm/builtins-arm.cc:364-423](), [src/builtins/loong64/builtins-loong64.cc:283-327](), [src/builtins/mips64/builtins-mips64.cc:283-327]()

---

## Deoptimization Entry for Fast API Calls

### Generate_DeoptimizationEntry_LazyAfterFastCall

Handles deoptimization immediately following a fast C API call return.

1. Compares `IsolateFieldId::kException` with `TheHoleValue` [src/builtins/ppc/builtins-ppc.cc:145-147]().
2. If an exception exists, it calls `Runtime::kPropagateException` after resetting `kFastCCallCallerFP` [src/builtins/ppc/builtins-ppc.cc:158-166]().
3. Loads `undefined` as the return value and tail-calls the lazy deoptimization entry [src/builtins/ppc/builtins-ppc.cc:176-177]().

Sources: [src/builtins/ppc/builtins-ppc.cc:135-178](), [src/builtins/s390/builtins-s390.cc:134-177](), [src/builtins/x64/builtins-x64.cc:754-797](), [src/builtins/arm64/builtins-arm64.cc:628-671](), [src/builtins/ia32/builtins-ia32.cc:427-470](), [src/builtins/arm/builtins-arm.cc:427-470](), [src/builtins/loong64/builtins-loong64.cc:492-525](), [src/builtins/mips64/builtins-mips64.cc:492-525]()

---

## WebAssembly-Specific Builtins

### Stack Switching

V8's WebAssembly stack-switching allows Wasm code to suspend/resume on separate stacks.

```mermaid
graph TD
  subgraph "Generate_WasmSuspend"
    S1["Load WasmContinuationObject"]
    S2["Switch sp/fp to central stack"]
    S3["Store current stack state"]
    S4["Call Runtime::kWasmSuspend"]
  end
  subgraph "Generate_WasmResume"
    R1["Load target WasmContinuationObject"]
    R2["Switch sp/fp to wasm stack"]
    R3["Restore wasm registers"]
    R4["Jump to wasm entry point"]
  end
```

Key types:
- `StackMemory`: Manages wasm stack pages [src/wasm/stacks.h:1-100]().
- `WasmContinuationObject`: JS wrapper for `StackMemory` [src/wasm/stacks.h:100-150]().

Sources: [src/builtins/x64/builtins-x64.cc:1000-1400](), [src/builtins/arm64/builtins-arm64.cc:700-1100](), [src/wasm/stacks.h:1-150](), [src/wasm/wasm-external-refs.cc:1-50555]()

---

## Architecture-Specific Variations

### x64: CET Shadow Stack
On x64 with Intel CET (`V8_ENABLE_CET_SHADOW_STACK`), `Generate_CallToAdaptShadowStackForDeopt` emits a `CALL` to ensure the hardware shadow stack matches during deoptimization [src/builtins/x64/builtins-x64.cc:154-167]().

### x64: Windows Calling Convention
On Windows, the JSEntry frame saves XMM6–XMM15 (callee-saved SSE registers) and `rdi`/`rsi` [src/builtins/x64/builtins-x64.cc:374-397]().

### RISC-V: Register Allocation
The RISC-V builtin implementation includes a `RegisterAllocator` class to manage general-purpose registers during code generation, providing `Ask`, `Pinned`, and `Free` operations [src/builtins/riscv/builtins-riscv.cc:41-142]().

Sources: [src/builtins/x64/builtins-x64.cc:154-167](), [src/builtins/riscv/builtins-riscv.cc:41-142]()

---

# Page: RISC-V Architecture Support

# RISC-V Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/cpu/cpu-riscv.cc](src/base/cpu/cpu-riscv.cc)
- [src/builtins/riscv/builtins-riscv.cc](src/builtins/riscv/builtins-riscv.cc)
- [src/codegen/riscv/assembler-riscv-inl.h](src/codegen/riscv/assembler-riscv-inl.h)
- [src/codegen/riscv/assembler-riscv.cc](src/codegen/riscv/assembler-riscv.cc)
- [src/codegen/riscv/assembler-riscv.h](src/codegen/riscv/assembler-riscv.h)
- [src/codegen/riscv/base-assembler-riscv.cc](src/codegen/riscv/base-assembler-riscv.cc)
- [src/codegen/riscv/base-assembler-riscv.h](src/codegen/riscv/base-assembler-riscv.h)
- [src/codegen/riscv/base-constants-riscv.h](src/codegen/riscv/base-constants-riscv.h)
- [src/codegen/riscv/base-riscv-i.cc](src/codegen/riscv/base-riscv-i.cc)
- [src/codegen/riscv/constant-pool-riscv.cc](src/codegen/riscv/constant-pool-riscv.cc)
- [src/codegen/riscv/constant-pool-riscv.h](src/codegen/riscv/constant-pool-riscv.h)
- [src/codegen/riscv/constant-riscv-v.h](src/codegen/riscv/constant-riscv-v.h)
- [src/codegen/riscv/constant-riscv-zfa.h](src/codegen/riscv/constant-riscv-zfa.h)
- [src/codegen/riscv/constants-riscv.h](src/codegen/riscv/constants-riscv.h)
- [src/codegen/riscv/extension-riscv-d.cc](src/codegen/riscv/extension-riscv-d.cc)
- [src/codegen/riscv/extension-riscv-f.cc](src/codegen/riscv/extension-riscv-f.cc)
- [src/codegen/riscv/extension-riscv-zfa.cc](src/codegen/riscv/extension-riscv-zfa.cc)
- [src/codegen/riscv/extension-riscv-zfa.h](src/codegen/riscv/extension-riscv-zfa.h)
- [src/codegen/riscv/extension-riscv-zfh.cc](src/codegen/riscv/extension-riscv-zfh.cc)
- [src/codegen/riscv/macro-assembler-riscv.cc](src/codegen/riscv/macro-assembler-riscv.cc)
- [src/codegen/riscv/macro-assembler-riscv.h](src/codegen/riscv/macro-assembler-riscv.h)
- [src/codegen/riscv/register-riscv.h](src/codegen/riscv/register-riscv.h)
- [src/compiler/backend/riscv/code-generator-riscv.cc](src/compiler/backend/riscv/code-generator-riscv.cc)
- [src/compiler/backend/riscv/instruction-codes-riscv.h](src/compiler/backend/riscv/instruction-codes-riscv.h)
- [src/compiler/backend/riscv/instruction-scheduler-riscv.cc](src/compiler/backend/riscv/instruction-scheduler-riscv.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv.h](src/compiler/backend/riscv/instruction-selector-riscv.h)
- [src/compiler/backend/riscv/instruction-selector-riscv32.cc](src/compiler/backend/riscv/instruction-selector-riscv32.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv64.cc](src/compiler/backend/riscv/instruction-selector-riscv64.cc)
- [src/compiler/backend/riscv/register-constraints-riscv.h](src/compiler/backend/riscv/register-constraints-riscv.h)
- [src/diagnostics/riscv/disasm-riscv.cc](src/diagnostics/riscv/disasm-riscv.cc)
- [src/execution/riscv/simulator-riscv.cc](src/execution/riscv/simulator-riscv.cc)
- [src/execution/riscv/simulator-riscv.h](src/execution/riscv/simulator-riscv.h)
- [src/maglev/riscv/maglev-assembler-riscv.cc](src/maglev/riscv/maglev-assembler-riscv.cc)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h)
- [test/unittests/assembler/assembler-riscv64-unittest.cc](test/unittests/assembler/assembler-riscv64-unittest.cc)
- [test/unittests/assembler/disasm-riscv-unittest.cc](test/unittests/assembler/disasm-riscv-unittest.cc)
- [test/unittests/assembler/macro-assembler-riscv64-unittest.cc](test/unittests/assembler/macro-assembler-riscv64-unittest.cc)
- [test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc](test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc)
- [test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc](test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc)

</details>



This page documents V8's RISC-V backend, covering the code layers from the low-level `Assembler` through to the `MacroAssembler`, instruction selector, code generator, and WebAssembly Liftoff assembler for both RV64 and RV32 targets.

> **Note:** RV32 support is deprecated and scheduled for removal. See [src/compiler/backend/riscv/instruction-selector-riscv32.cc:15-18](). The primary supported variant is RV64.

---

## Overview

The RISC-V backend implementation is distributed across several key directories:

| Directory | Purpose |
|---|---|
| `src/codegen/riscv/` | Assembler, MacroAssembler, registers, constants |
| `src/compiler/backend/riscv/` | Instruction selector, code generator, scheduler |
| `src/builtins/riscv/` | Architecture-specific built-in stubs |
| `src/wasm/baseline/riscv/` | Liftoff baseline WebAssembly assembler |
| `src/maglev/riscv/` | Maglev mid-tier compiler backend |
| `src/diagnostics/riscv/` | Disassembler |

---

## CPU Feature Detection

The RISC-V backend probes for and tracks ISA extensions via the `CpuFeatures` class.

| Feature Flag | ISA Extension | Effect |
|---|---|---|
| `FPU` | F+D (single/double FP) | Enables FPU optimizer support [src/codegen/riscv/assembler-riscv.cc:55-57]() |
| `RISCV_SIMD` | V (vector, RVV ≥ 1.0) | Enables WebAssembly SIMD [src/codegen/riscv/assembler-riscv.cc:59-61]() |
| `ZBA` | Address-generation | Enables `sh1add`/`sh2add`/`sh3add` folds [src/codegen/riscv/assembler-riscv.cc:63-65]() |
| `ZBB` | Basic bitmanip | Enables bit-count/rotate [src/codegen/riscv/assembler-riscv.cc:67-69]() |
| `ZBS` | Single-bit bitmanip | Enables bit-test/set [src/codegen/riscv/assembler-riscv.cc:71-73]() |
| `ZICOND` | Integer conditional | Enables `czero.eqz`/`czero.nez` [src/codegen/riscv/assembler-riscv.cc:75-77]() |
| `ZFH` | Half-precision FP | Enables `flh`/`fsh` instructions [src/codegen/riscv/assembler-riscv.h:189-189]() |
| `ZICFISS` | Shadow stack | Enables `sspush`/`sspopchk` [src/codegen/riscv/assembler-riscv.h:188-188]() |

Feature detection is implemented in `CpuFeatures::ProbeImpl` [src/codegen/riscv/assembler-riscv.cc:103-143](). When using the simulator (`RISCV_TARGET_SIMULATOR`), a broad set of features is enabled by default [src/codegen/riscv/assembler-riscv.cc:86-98](). The runtime flag `--riscv_b_extension` forces `ZBA`, `ZBB`, and `ZBS` on [src/codegen/riscv/assembler-riscv.cc:125-129]().

Sources:
* [src/codegen/riscv/assembler-riscv.cc:53-155]()
* [src/codegen/riscv/assembler-riscv.h:174-200]()

---

## Assembler Layer

### Extension-Based Class Hierarchy

The `Assembler` class uses multiple inheritance to compose the RISC-V ISA. Each extension is implemented as a separate mixin class to maintain modularity.

**Diagram: RISC-V Assembler Composition**

```mermaid
classDiagram
    class AssemblerBase
    class AssemblerRISCVI["AssemblerRISCVI (base-riscv-i.h)"]
    class AssemblerRISCVA["AssemblerRISCVA (extension-riscv-a.h)"]
    class AssemblerRISCVB["AssemblerRISCVB (extension-riscv-b.h)"]
    class AssemblerRISCVF["AssemblerRISCVF (extension-riscv-f.h)"]
    class AssemblerRISCVD["AssemblerRISCVD (extension-riscv-d.h)"]
    class AssemblerRISCVV["AssemblerRISCVV (extension-riscv-v.h)"]
    class AssemblerRISCVC["AssemblerRISCVC (extension-riscv-c.h)"]
    class AssemblerRISCVZifencei["AssemblerRISCVZifencei (extension-riscv-zifencei.h)"]
    class AssemblerRISCVZicsr["AssemblerRISCVZicsr (extension-riscv-zicsr.h)"]
    class AssemblerRISCVZicond["AssemblerRISCVZicond (extension-riscv-zicond.h)"]
    class AssemblerRISCVZicfiss["AssemblerRISCVZicfiss (extension-riscv-zicfiss.h)"]
    class AssemblerRISCVZfa["AssemblerRISCVZfa (extension-riscv-zfa.h)"]
    class AssemblerRISCVZfh["AssemblerRISCVZfh (extension-riscv-zfh.h)"]
    class AssemblerRISCVZimop["AssemblerRISCVZimop (extension-riscv-zimop.h)"]
    class Assembler["Assembler (assembler-riscv.h)"]

    AssemblerBase <|-- Assembler
    AssemblerRISCVI <|-- Assembler
    AssemblerRISCVA <|-- Assembler
    AssemblerRISCVB <|-- Assembler
    AssemblerRISCVF <|-- Assembler
    AssemblerRISCVD <|-- Assembler
    AssemblerRISCVV <|-- Assembler
    AssemblerRISCVC <|-- Assembler
    AssemblerRISCVZifencei <|-- Assembler
    AssemblerRISCVZicsr <|-- Assembler
    AssemblerRISCVZicond <|-- Assembler
    AssemblerRISCVZicfiss <|-- Assembler
    AssemblerRISCVZfa <|-- Assembler
    AssemblerRISCVZfh <|-- Assembler
    AssemblerRISCVZimop <|-- Assembler
```
Sources: [src/codegen/riscv/assembler-riscv.h:174-200]()

### Key Assembler Types

*   **`Operand`**: Represents a shifter operand, either a `Register` or an immediate [src/codegen/riscv/assembler-riscv.h:80-150]().
*   **`MemOperand`**: Represents memory addressing via `base_reg + offset` [src/codegen/riscv/assembler-riscv.h:154-172](). RISC-V typically supports only one addressing mode (base + 12-bit signed offset).
*   **`RelocInfo`**: Handles relocation. `RelocInfo::IsCodedSpecially()` returns true on RISC-V because pointers are often encoded across `lui`/`addi` instruction pairs [src/codegen/riscv/assembler-riscv.cc:160-165]().

Sources:
* [src/codegen/riscv/assembler-riscv.h:80-172]()
* [src/codegen/riscv/assembler-riscv.cc:152-181]()

---

## Register Conventions

Sources: [src/codegen/riscv/register-riscv.h:14-50](), [src/codegen/riscv/macro-assembler-riscv.h:31-41]()

### General-Purpose Registers

| Register | ABI Name | V8 Role |
|---|---|---|
| `x0` | `zero` | Hardware zero |
| `x1` | `ra` | Return address |
| `x2` | `sp` | Stack pointer |
| `x8` | `fp` | Frame pointer |
| `x26` | `s10` | `kRootRegister` (Points to Isolate roots) [src/codegen/riscv/macro-assembler-riscv.h:105-112]() |
| `x27` | `s11` | `kPtrComprCageBaseRegister` (RV64 only) |
| `x31` | `t6` | Used for indirect function calls (`jalr t6`) [src/codegen/riscv/macro-assembler-riscv.h:37-41]() |

### Floating-Point and Vector Registers

V8 uses 32 FP registers (`f0-f31`). `FloatRegister` and `DoubleRegister` are typedefs of `FPURegister` [src/codegen/riscv/register-riscv.h:52-60](). Vector registers `v0-v31` are utilized for SIMD operations.

---

## MacroAssembler

The `MacroAssembler` provides high-level abstractions for complex instruction sequences.

### Immediate Loading (`li`)

The `li` macro handles loading 32-bit or 64-bit constants. It supports different strategies via `LiFlags` [src/codegen/riscv/macro-assembler-riscv.h:45-60]():
*   **`OPTIMIZE_SIZE`**: Minimal instruction count (default).
*   **`CONSTANT_SIZE`**: Always 8 instructions for patchability.
*   **`ADDRESS_LOAD`**: Predictable size for address loads.

### Frame Management

`MacroAssembler` handles stack frame setup and teardown:
*   `EnterFrame(StackFrame::Type type)`: Pushes a standard frame header [src/codegen/riscv/macro-assembler-riscv.h:92-96]().
*   `LeaveFrame(StackFrame::Type type)`: Restores the previous frame [src/codegen/riscv/macro-assembler-riscv.h:97-97]().
*   `PushCommonFrame()`: Pushes `ra` and `fp` [src/codegen/riscv/macro-assembler-riscv.h:99-99]().

### Write Barriers

Generational write barriers are implemented in `RecordWrite` [src/codegen/riscv/macro-assembler-riscv.cc:783-871](). On RV64, this includes handling pointer compression and potentially shadow stack updates if `V8_ENABLE_RISCV_SHADOW_STACK` is enabled [src/codegen/riscv/macro-assembler-riscv.cc:843-868]().

Sources:
* [src/codegen/riscv/macro-assembler-riscv.h:86-153]()
* [src/codegen/riscv/macro-assembler-riscv.cc:47-95]()

---

## Instruction Selector

The instruction selector maps Turboshaft/Turbofan IR nodes to RISC-V machine instructions.

### Operand Generation

`RiscvOperandGenerator` determines if a node can be represented as an immediate for a specific opcode [src/compiler/backend/riscv/instruction-selector-riscv64.cc:20-59]().
*   **ALU ops**: Usually `is_int12` (12-bit signed).
*   **Shifts**: `is_uint5` (32-bit) or `is_uint6` (64-bit).
*   **Load/Store**: `is_int32` for MRI mode offsets.

### Pattern Matching and Folding

The selector performs architecture-specific optimizations:
*   **Scaled Adds**: Folds `base + (index << shift)` into `sh1add`, `sh2add`, or `sh3add` if the `ZBA` extension is available [src/compiler/backend/riscv/instruction-selector-riscv64.cc:141-153]().
*   **Extending Loads**: Detects 64-bit loads followed by arithmetic shifts to optimize into 32-bit sign-extending loads (`lw`) [src/compiler/backend/riscv/instruction-selector-riscv64.cc:61-120]().

Sources:
* [src/compiler/backend/riscv/instruction-selector-riscv.h:76-154]()
* [src/compiler/backend/riscv/instruction-selector-riscv64.cc:199-250]()
* [src/compiler/backend/riscv/instruction-selector-riscv64.cc:20-59]()
* [src/compiler/backend/riscv/instruction-selector-riscv32.cc:26-57]()

---

## Code Generator

The `CodeGenerator` translates the `InstructionSequence` into native code using `MacroAssembler`.

### Operand Conversion

`RiscvOperandConverter` provides helpers to extract registers and immediates from `InstructionOperand` [src/compiler/backend/code-generator-riscv.cc:58-183]().
*   `InputOrZeroRegister(index)`: Returns `zero_reg` if the input is the constant 0 [src/compiler/backend/code-generator-riscv.cc:77-97]().
*   `MemoryOperand(index)`: Handles `kMode_MRI` (Register + Immediate) and `kMode_Root` (Root Register + Immediate) addressing modes [src/compiler/backend/code-generator-riscv.cc:154-171]().

### SIMD and Vector Support

The code generator handles RISC-V Vector (RVV) instructions for WebAssembly SIMD. It decodes element widths (`VSew`) from opcodes using `DecodeElementWidth` [src/compiler/backend/code-generator-riscv.cc:47-55]().

Sources:
* [src/compiler/backend/riscv/code-generator-riscv.cc:24-183]()
* [src/compiler/backend/riscv/instruction-codes-riscv.h]()

---

## WebAssembly Liftoff Assembler

Liftoff is the baseline compiler for WebAssembly. Its RISC-V backend is split between shared logic and variant-specific (RV32/RV64) implementations.

### Frame Layout

Liftoff maintains a specific stack frame layout on RISC-V, ensuring 16-byte alignment.

**Diagram: Liftoff Stack Frame (RV64)**

```mermaid
graph TD
    subgraph "Liftoff Frame Structure"
    Padding["Optional Padding (16-byte align)"]
    ParamN["Parameter N"]
    Param1["Parameter 1"]
    Param0["Parameter 0"]
    ResultAddr["Result Address (optional)"]
    RA["Return Address (ra)"]
    FP["Previous FP (fp)"]
    Marker["StackFrame::WASM Marker"]
    Instance["Instance Data"]
    FBV["Feedback Vector"]
    Slot0["Slot 0"]
    Slot1["Slot 1"]
    Slots["..."]
    Padding2["Optional Padding (16-byte align)"]
    SP["Stack Pointer (sp)"]

    ParamN -- "..." --> Param1
    Param1 -- "..." --> Param0
    Param0 -- "..." --> ResultAddr
    ResultAddr -- "..." --> RA
    RA -- "..." --> FP
    FP -- "fp points here" --> Marker
    Marker -- "..." --> Instance
    Instance -- "..." --> FBV
    FBV -- "..." --> Slot0
    Slot0 -- "..." --> Slot1
    Slot1 -- "..." --> Slots
    Slots -- "..." --> Padding2
    Padding2 -- "sp points here" --> SP
    end
```
Sources: [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:18-43]()

### Memory Operations

The `GetMemOp` helper constructs `MemOperand` for Wasm memory access, handling 32-bit vs 64-bit offsets and scaled addresses [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:49-73]().

### Tiering and Stack Checks

*   **`CheckTierUp`**: Decrements the tiering budget and branches to OOL code if promotion is needed [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:70-96]().
*   **`PrepareStackFrame`**: Reserves space for the stack frame. If the frame exceeds 4KB, it performs an "extended stack check" to prevent overflow during exception handling [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:31-39]().

Sources:
* [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:31-146]()
* [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:49-136]()

---

## Maglev Support

The Maglev mid-tier compiler uses `MaglevAssembler` for RISC-V to generate code for its IR nodes.

### Allocation

`AllocateRaw` implements the bump-pointer allocation strategy [src/maglev/riscv/maglev-assembler-riscv.cc:26-87](). It:
1. Loads the current allocation `top` [src/maglev/riscv/maglev-assembler-riscv.cc:51-51]().
2. Calculates the `new_top` [src/maglev/riscv/maglev-assembler-riscv.cc:52-52]().
3. Compares against the allocation `limit` [src/maglev/riscv/maglev-assembler-riscv.cc:53-53]().
4. Branches to a deferred `AllocateSlow` path on failure [src/maglev/riscv/maglev-assembler-riscv.cc:56-65]().

Sources: [src/maglev/riscv/maglev-assembler-riscv.cc:15-103]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-metrics.h](include/v8-metrics.h)
- [src/builtins/builtins-intl-gen.cc](src/builtins/builtins-intl-gen.cc)
- [src/execution/isolate-inl.h](src/execution/isolate-inl.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
- [src/heap/gc-tracer.cc](src/heap/gc-tracer.cc)
- [src/heap/gc-tracer.h](src/heap/gc-tracer.h)
- [src/heap/heap-controller.cc](src/heap/heap-controller.cc)
- [src/heap/heap-controller.h](src/heap/heap-controller.h)
- [src/heap/heap-inl.h](src/heap/heap-inl.h)
- [src/heap/heap-verifier.cc](src/heap/heap-verifier.cc)
- [src/heap/heap.cc](src/heap/heap.cc)
- [src/heap/heap.h](src/heap/heap.h)
- [src/heap/large-spaces.cc](src/heap/large-spaces.cc)
- [src/heap/mark-compact-inl.h](src/heap/mark-compact-inl.h)
- [src/heap/mark-compact.cc](src/heap/mark-compact.cc)
- [src/heap/mark-compact.h](src/heap/mark-compact.h)
- [src/heap/memory-allocator.cc](src/heap/memory-allocator.cc)
- [src/heap/memory-allocator.h](src/heap/memory-allocator.h)
- [src/heap/memory-chunk-inl.h](src/heap/memory-chunk-inl.h)
- [src/heap/memory-chunk.cc](src/heap/memory-chunk.cc)
- [src/heap/memory-chunk.h](src/heap/memory-chunk.h)
- [src/heap/memory-pool.cc](src/heap/memory-pool.cc)
- [src/heap/memory-pool.h](src/heap/memory-pool.h)
- [src/heap/minor-mark-sweep.cc](src/heap/minor-mark-sweep.cc)
- [src/heap/read-only-heap.cc](src/heap/read-only-heap.cc)
- [src/heap/read-only-heap.h](src/heap/read-only-heap.h)
- [src/heap/read-only-spaces.cc](src/heap/read-only-spaces.cc)
- [src/heap/read-only-spaces.h](src/heap/read-only-spaces.h)
- [src/heap/scavenger.cc](src/heap/scavenger.cc)
- [src/heap/scavenger.h](src/heap/scavenger.h)
- [src/heap/weak-object-worklists.cc](src/heap/weak-object-worklists.cc)
- [src/heap/weak-object-worklists.h](src/heap/weak-object-worklists.h)
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/init/isolate-group.cc](src/init/isolate-group.cc)
- [src/init/isolate-group.h](src/init/isolate-group.h)
- [src/init/v8.cc](src/init/v8.cc)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [test/unittests/heap/pool-unittest.cc](test/unittests/heap/pool-unittest.cc)

</details>



**Purpose and Scope**

This document provides a high-level overview of V8's memory management system, including heap organization, memory allocation strategies, garbage collection infrastructure, and the underlying isolation mechanisms. For detailed technical specifications of specific subsystems, refer to the child pages linked in each section.

## Overview

V8's memory management is built around a **generational garbage collection model** based on the weak generational hypothesis: most objects die young. The system coordinates low-level OS memory primitives with high-level JavaScript object allocation.

**Core Classes:**

| Class | Location | Role |
|-------|----------|------|
| `Heap` | [src/heap/heap.h:267]() | Main heap manager; owns all spaces and coordinates GC cycles. |
| `MemoryAllocator` | [src/heap/memory-allocator.h:32]() | Low-level page allocator; interacts with the OS `v8::PageAllocator`. |
| `HeapAllocator` | [src/heap/heap-allocator.h:28]() | High-level object allocator; manages Linear Allocation Areas (LABs). |
| `IsolateGroup` | [src/init/isolate-group.h:155]() | Manages shared resources (pointer cages, sandboxes) for a group of Isolates. |
| `MemoryPool` | [src/heap/memory-pool.h:26]() | Epoch-based page recycling to reduce expensive OS allocations. |

Sources: [src/heap/heap.h:267-316](), [src/heap/memory-allocator.h:32-48](), [src/init/isolate-group.h:155-190]()

## Heap Organization

V8 organizes the heap into several distinct spaces, each serving a specific purpose based on object size, lifetime, and executability.

**Diagram: V8 Heap Space Hierarchy**

```mermaid
graph TB
    Heap["Heap (src/heap/heap.h)"]

    subgraph "Young Generation"
        NewSpace["new_space_<br/>(SemiSpaceNewSpace or PagedNewSpace)"]
        NewLargeObjectSpace["new_lo_space_<br/>(NewLargeObjectSpace)"]
    end

    subgraph "Old Generation"
        OldSpace["old_space_<br/>(OldSpace)"]
        CodeSpace["code_space_<br/>(CodeSpace)"]
        TrustedSpace["trusted_space_<br/>(TrustedSpace)"]
        LoSpace["lo_space_<br/>(OldLargeObjectSpace)"]
        CodeLoSpace["code_lo_space_<br/>(CodeLargeObjectSpace)"]
        TrustedLoSpace["trusted_lo_space_<br/>(TrustedLargeObjectSpace)"]
    end

    subgraph "Shared/Read-Only"
        SharedSpace["shared_space_"]
        ReadOnlySpace["read_only_space_<br/>(ReadOnlySpace)"]
    end

    Heap --> NewSpace
    Heap --> NewLargeObjectSpace
    Heap --> OldSpace
    Heap --> CodeSpace
    Heap --> TrustedSpace
    Heap --> LoSpace
    Heap --> CodeLoSpace
    Heap --> ReadOnlySpace
```

Sources: [src/heap/heap.h:752-850](), [src/heap/heap.cc:1-320]()

### Garbage Collection Strategies
V8 employs multiple collectors to balance throughput and latency:
- **Scavenger**: A fast, copying collector for the young generation, implemented by the `Scavenger` class [src/heap/scavenger.h:20]().
- **Minor Mark-Sweep (MinorMS)**: An alternative young-gen collector that performs in-place marking/sweeping, implemented by `MinorMarkSweepCollector` [src/heap/minor-mark-sweep.cc:100]().
- **Mark-Compact (Major GC)**: A full collector that marks, sweeps, and optionally compacts the entire heap, implemented by the `MarkCompactCollector` class [src/heap/mark-compact.h:100]().

For details, see [Heap Organization and Garbage Collection](#5.1).

## Memory Allocation Infrastructure

### Page and Chunk Management
The `MemoryAllocator` [src/heap/memory-allocator.h:32]() is responsible for reserving and committing virtual memory from the OS. It manages `MemoryChunk` objects [src/heap/memory-chunk.h:100](), which are the base unit of heap memory (typically 256KB for `NormalPage`).

**Diagram: Allocation Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        MA["MemoryAllocator (src/heap/memory-allocator.h)"]
        MP["MemoryPool (src/heap/memory-pool.h)"]
        PA["v8::PageAllocator"]
        MC["MemoryChunk (src/heap/memory-chunk.h)"]
    end

    subgraph "Natural Language Concept"
        OS_Alloc["OS Memory Request"]
        Recycle["Page Recycling"]
        Layout["Memory Layout"]
    end

    MA -- "calls" --> PA
    MA -- "manages" --> MC
    MA -- "queries" --> MP
    OS_Alloc -- "implemented by" --> PA
    Recycle -- "implemented by" --> MP
    Layout -- "defined in" --> MC
```

Sources: [src/heap/memory-allocator.cc:109-159](), [src/heap/memory-pool.h:26-50]()

### Memory Pooling
To avoid the overhead of frequent `mmap`/`munmap` calls, V8 uses a `MemoryPool` [src/heap/memory-pool.h:26](). Freed pages are kept in the pool and aged using an epoch-based system before being returned to the OS.

For details, see [IsolateGroup and Memory Pooling](#5.3).

## IsolateGroup and Sandboxing

### Shared Pointer Cages
`IsolateGroup` [src/init/isolate-group.h:155]() allows multiple Isolates to share a single **Pointer Compression Cage**. This enables 32-bit compressed pointers across isolates within the same group, significantly reducing memory overhead.

### The V8 Sandbox
The Sandbox is a security boundary that isolates V8's heap from the rest of the process. It utilizes:
- **TrustedRange**: A dedicated region for sensitive objects like `InstructionStream` [src/heap/trusted-range.h:30]().
- **Pointer Tables**: Indirect tables (e.g., `ExternalPointerTable` [src/sandbox/external-pointer-table.h:30](), `JSDispatchTable` [src/sandbox/js-dispatch-table.h:25]()) that prevent attackers from corrupting pointers to sensitive memory.

**Diagram: IsolateGroup Resource Ownership**

```mermaid
graph TD
    IG["IsolateGroup (src/init/isolate-group.h)"]
    
    subgraph "Shared Resources"
        Cage["Pointer Compression Cage<br/>(VirtualMemory)"]
        Pool["MemoryPool (src/heap/memory-pool.h)"]
        JSDT["JSDispatchTable (src/sandbox/js-dispatch-table.h)"]
        TR["TrustedRange (src/heap/trusted-range.h)"]
    end

    subgraph "Isolates"
        I1["Isolate A"]
        I2["Isolate B"]
    end

    IG --> Cage
    IG --> Pool
    IG --> JSDT
    IG --> TR
    I1 -- "belongs to" --> IG
    I2 -- "belongs to" --> IG
```

Sources: [src/init/isolate-group.cc:158-210](), [src/init/isolate-group.h:155-250]()

For details, see [IsolateGroup and Memory Pooling](#5.3) and [Pointer Compression and Sandboxing](#5.4).

## Metrics and Performance Tracing

V8 tracks garbage collection performance via the `GCTracer` [src/heap/gc-tracer.h:284](). It records:
- **Allocation Rates**: Throughput of the mutator.
- **GC Durations**: Time spent in different phases (marking, sweeping, compacting).
- **Survival Rates**: Percentage of objects promoted to the old generation.

Metrics are exposed to embedders via the `v8::metrics::Recorder` interface [include/v8-metrics.h:100]().

For details, see [GC Tracing and Metrics](#5.2).

## Memory Limits and Sizing

The `Heap` dynamically adjusts its limits based on physical memory and mutator behavior.
- `Heap::GenerationSizesFromHeapSize()` [src/heap/heap.cc:330]() calculates young and old generation limits.
- `HeapController` [src/heap/heap-controller.h:30]() manages the growth of the heap to avoid excessive GC frequency while staying within physical memory constraints.

Sources: [src/heap/heap.cc:330-400](), [test/unittests/heap/heap-unittest.cc:57-101]()

---

# Page: Heap Organization and Garbage Collection

# Heap Organization and Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cppgc/visitor.h](include/cppgc/visitor.h)
- [include/v8-metrics.h](include/v8-metrics.h)
- [include/v8-source-location.h](include/v8-source-location.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
- [src/heap/array-buffer-sweeper.cc](src/heap/array-buffer-sweeper.cc)
- [src/heap/array-buffer-sweeper.h](src/heap/array-buffer-sweeper.h)
- [src/heap/base/incremental-marking-schedule.cc](src/heap/base/incremental-marking-schedule.cc)
- [src/heap/base/incremental-marking-schedule.h](src/heap/base/incremental-marking-schedule.h)
- [src/heap/concurrent-marking.cc](src/heap/concurrent-marking.cc)
- [src/heap/conservative-stack-visitor-inl.h](src/heap/conservative-stack-visitor-inl.h)
- [src/heap/conservative-stack-visitor.h](src/heap/conservative-stack-visitor.h)
- [src/heap/cppgc-js/cpp-heap.cc](src/heap/cppgc-js/cpp-heap.cc)
- [src/heap/cppgc-js/cpp-heap.h](src/heap/cppgc-js/cpp-heap.h)
- [src/heap/cppgc-js/unified-heap-marking-visitor.cc](src/heap/cppgc-js/unified-heap-marking-visitor.cc)
- [src/heap/cppgc-js/unified-heap-marking-visitor.h](src/heap/cppgc-js/unified-heap-marking-visitor.h)
- [src/heap/cppgc/concurrent-marker.cc](src/heap/cppgc/concurrent-marker.cc)
- [src/heap/cppgc/concurrent-marker.h](src/heap/cppgc/concurrent-marker.h)
- [src/heap/cppgc/marker.cc](src/heap/cppgc/marker.cc)
- [src/heap/cppgc/marker.h](src/heap/cppgc/marker.h)
- [src/heap/cppgc/marking-state.cc](src/heap/cppgc/marking-state.cc)
- [src/heap/cppgc/marking-state.h](src/heap/cppgc/marking-state.h)
- [src/heap/cppgc/marking-visitor.h](src/heap/cppgc/marking-visitor.h)
- [src/heap/evacuation-allocator.cc](src/heap/evacuation-allocator.cc)
- [src/heap/gc-tracer.cc](src/heap/gc-tracer.cc)
- [src/heap/gc-tracer.h](src/heap/gc-tracer.h)
- [src/heap/heap-controller.cc](src/heap/heap-controller.cc)
- [src/heap/heap-controller.h](src/heap/heap-controller.h)
- [src/heap/heap-inl.h](src/heap/heap-inl.h)
- [src/heap/heap-layout.cc](src/heap/heap-layout.cc)
- [src/heap/heap-verifier.cc](src/heap/heap-verifier.cc)
- [src/heap/heap.cc](src/heap/heap.cc)
- [src/heap/heap.h](src/heap/heap.h)
- [src/heap/incremental-marking-job.cc](src/heap/incremental-marking-job.cc)
- [src/heap/incremental-marking.cc](src/heap/incremental-marking.cc)
- [src/heap/incremental-marking.h](src/heap/incremental-marking.h)
- [src/heap/mark-compact-inl.h](src/heap/mark-compact-inl.h)
- [src/heap/mark-compact.cc](src/heap/mark-compact.cc)
- [src/heap/mark-compact.h](src/heap/mark-compact.h)
- [src/heap/marking-visitor-inl.h](src/heap/marking-visitor-inl.h)
- [src/heap/marking-visitor.h](src/heap/marking-visitor.h)
- [src/heap/marking-worklist.cc](src/heap/marking-worklist.cc)
- [src/heap/marking-worklist.h](src/heap/marking-worklist.h)
- [src/heap/minor-mark-sweep.cc](src/heap/minor-mark-sweep.cc)
- [src/heap/new-spaces-inl.h](src/heap/new-spaces-inl.h)
- [src/heap/new-spaces.cc](src/heap/new-spaces.cc)
- [src/heap/new-spaces.h](src/heap/new-spaces.h)
- [src/heap/paged-spaces.cc](src/heap/paged-spaces.cc)
- [src/heap/paged-spaces.h](src/heap/paged-spaces.h)
- [src/heap/pretenuring-handler-inl.h](src/heap/pretenuring-handler-inl.h)
- [src/heap/pretenuring-handler.h](src/heap/pretenuring-handler.h)
- [src/heap/scavenger.cc](src/heap/scavenger.cc)
- [src/heap/scavenger.h](src/heap/scavenger.h)
- [src/heap/sweeper.cc](src/heap/sweeper.cc)
- [src/heap/weak-object-worklists.cc](src/heap/weak-object-worklists.cc)
- [src/heap/weak-object-worklists.h](src/heap/weak-object-worklists.h)
- [src/heap/young-generation-marking-visitor-inl.h](src/heap/young-generation-marking-visitor-inl.h)
- [src/heap/young-generation-marking-visitor.h](src/heap/young-generation-marking-visitor.h)
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/objects/js-array-buffer-inl.h](src/objects/js-array-buffer-inl.h)
- [src/objects/js-array-buffer.cc](src/objects/js-array-buffer.cc)
- [src/objects/js-array-buffer.h](src/objects/js-array-buffer.h)
- [src/objects/slots-inl.h](src/objects/slots-inl.h)
- [src/objects/slots.h](src/objects/slots.h)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [src/sandbox/cppheap-pointer-inl.h](src/sandbox/cppheap-pointer-inl.h)
- [test/cctest/heap/heap-utils.cc](test/cctest/heap/heap-utils.cc)
- [test/cctest/heap/heap-utils.h](test/cctest/heap/heap-utils.h)
- [test/cctest/heap/test-compaction.cc](test/cctest/heap/test-compaction.cc)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/heap/test-incremental-marking.cc](test/cctest/heap/test-incremental-marking.cc)
- [test/cctest/heap/test-mark-compact.cc](test/cctest/heap/test-mark-compact.cc)
- [test/cctest/heap/test-memory-measurement.cc](test/cctest/heap/test-memory-measurement.cc)
- [test/cctest/heap/test-spaces.cc](test/cctest/heap/test-spaces.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/base/incremental-marking-schedule-unittest.cc](test/unittests/heap/base/incremental-marking-schedule-unittest.cc)
- [test/unittests/heap/conservative-stack-visitor-unittest.cc](test/unittests/heap/conservative-stack-visitor-unittest.cc)
- [test/unittests/heap/cppgc/logging-unittest.cc](test/unittests/heap/cppgc/logging-unittest.cc)
- [test/unittests/heap/cppgc/persistent-family-unittest.cc](test/unittests/heap/cppgc/persistent-family-unittest.cc)
- [test/unittests/heap/cppgc/source-location-unittest.cc](test/unittests/heap/cppgc/source-location-unittest.cc)
- [test/unittests/heap/cppgc/tests.h](test/unittests/heap/cppgc/tests.h)
- [test/unittests/heap/cppgc/visitor-unittest.cc](test/unittests/heap/cppgc/visitor-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [test/unittests/heap/heap-utils.cc](test/unittests/heap/heap-utils.cc)
- [test/unittests/heap/inner-pointer-resolution-unittest.cc](test/unittests/heap/inner-pointer-resolution-unittest.cc)

</details>



## Purpose and Scope

This page documents V8's heap memory organization and garbage collection (GC) architecture. It covers the structural layout of memory spaces, the specialized collectors for different object generations, and the management systems that control heap sizing and metrics.

Key areas include:
- **Heap Spaces**: `NewSpace` (young generation), `OldSpace`, `CodeSpace`, `TrustedSpace`, and `LargeObjectSpace`.
- **GC Algorithms**: `Scavenger` (copying), `Minor Mark-Sweep`, and `Mark-Compact` (major GC).
- **Control Systems**: `HeapController` for adaptive sizing and `IncrementalMarking` for latency reduction.
- **Write Barriers**: Mechanisms for maintaining generational and incremental marking invariants.

Sources: [src/heap/heap.h:752-786](), [src/heap/scavenger.h:15-35](), [src/heap/mark-compact.h:58-360](), [src/heap/incremental-marking.h:96-110](), [src/heap/heap-controller.h:1-194]()

---

## Heap Architecture Overview

The `Heap` class is the central coordinator for memory management in a V8 `Isolate`. It manages a collection of `Space` objects, each with specific allocation policies and object lifetime expectations.

### Heap Class Structure and Spaces

V8 divides the heap into several distinct spaces to optimize for different object types and collection strategies.

**Heap Space Hierarchy**

```mermaid
graph TB
    Heap["Heap<br/>src/heap/heap.h:267"]
    
    subgraph YoungGen["Young Generation (YoungGen)"]
        new_space["new_space_<br/>NewSpace*"]
        new_lo_space["new_lo_space_<br/>NewLargeObjectSpace*"]
    end
    
    subgraph OldGen["Old Generation (OldGen)"]
        old_space["old_space_<br/>OldSpace*"]
        code_space["code_space_<br/>CodeSpace*"]
        lo_space["lo_space_<br/>OldLargeObjectSpace*"]
        code_lo_space["code_lo_space_<br/>CodeLargeObjectSpace*"]
        trusted_space["trusted_space_<br/>TrustedSpace*"]
        trusted_lo_space["trusted_lo_space_<br/>TrustedLargeObjectSpace*"]
    end
    
    subgraph Shared["Shared Heap (Cross-Isolate)"]
        shared_space["shared_space_<br/>SharedSpace*"]
        shared_lo_space["shared_lo_space_<br/>SharedLargeObjectSpace*"]
    end
    
    subgraph RO["Read-Only"]
        read_only_space["read_only_space_<br/>ReadOnlySpace*"]
    end
    
    Heap --> new_space
    Heap --> new_lo_space
    Heap --> old_space
    Heap --> code_space
    Heap --> lo_space
    Heap --> code_lo_space
    Heap --> trusted_space
    Heap --> trusted_lo_space
    Heap --> shared_space
    Heap --> shared_lo_space
    Heap --> read_only_space
```
Sources: [src/heap/heap.h:267-1632](), [src/heap/heap.h:752-786]()

### Space Characteristics

| Space | Allocation Type | Backing Page | Description |
|-------|-----------------|--------------|-------------|
| `NewSpace` | `kYoung` | `NormalPage` | Short-lived objects. Uses bump-pointer allocation. |
| `OldSpace` | `kOld` | `NormalPage` | Long-lived objects promoted from `NewSpace`. Uses free-lists. |
| `CodeSpace` | `kCode` | `NormalPage` | Executable `InstructionStream` objects. |
| `TrustedSpace` | `kTrusted` | `NormalPage` | Objects that must be protected from sandbox corruption. |
| `LargeObjectSpace` | `kLargeObject` | `LargePage` | Objects exceeding `kMaxRegularHeapObjectSize`. One object per page. |

Sources: [src/heap/heap.h:752-786](), [src/heap/memory-chunk.h:47-109](), [src/heap/new-spaces.h:186-222]()

---

## Young Generation Management

The Young Generation is designed for high-frequency allocation and collection. It consists of `NewSpace` and `NewLargeObjectSpace`.

### NewSpace Architecture

V8 supports two implementations for `NewSpace`:
1.  **SemiSpaceNewSpace**: A classic semi-space copying collector setup (used by the `Scavenger`).
2.  **PagedNewSpace**: A paged layout used by `Minor Mark-Sweep`.

#### SemiSpace Layout
`SemiSpaceNewSpace` consists of two `SemiSpace` instances: `from_space_` and `to_space_`. During GC, live objects are copied from `from_space_` to `to_space_` or promoted to `OldSpace`.

```mermaid
graph LR
    subgraph SemiSpaceNewSpace["SemiSpaceNewSpace<br/>src/heap/new-spaces.h:33"]
        direction LR
        ToSpace["To-Space<br/>(Allocation Target)"]
        FromSpace["From-Space<br/>(Collection Source)"]
    end
    
    ToSpace -- "Swap() during GC" --> FromSpace
    FromSpace -- "Swap() during GC" --> ToSpace
    
    subgraph SemiSpaceEntity["SemiSpace<br/>src/heap/new-spaces.h:43"]
        current_page_["current_page_<br/>NormalPage*"]
        memory_chunk_list_["memory_chunk_list_<br/>heap::List<MutablePage>"]
    end
```
Sources: [src/heap/new-spaces.h:33-170](), [src/heap/new-spaces.cc:194-211]()

### Scavenger (Minor GC)

The `Scavenger` is V8's primary young generation collector when `v8_flags.minor_ms` is false. It implements Cheney's algorithm for parallel copying.

**Key Operations:**
- **Root Scanning**: Uses `RootScavengeVisitor` to identify entry points.
- **Evacuation**: `Scavenger::ScavengeObject` [src/heap/scavenger.cc:363-397]() decides whether to copy an object to `to_space` (`SemiSpaceCopyObject`) or promote it to the old generation (`PromoteObject`).
- **Promotion Criteria**: Objects that have survived a previous GC cycle or belong to pages marked with `NEW_SPACE_BELOW_AGE_MARK` are promoted [src/heap/scavenger.cc:85-98]().

Sources: [src/heap/scavenger.cc:287-473](), [src/heap/scavenger.h:15-35]()

### Minor Mark-Sweep

When `v8_flags.minor_ms` is enabled, V8 uses a minor mark-sweep collector for the young generation. This collector marks live objects in `NewSpace` and then sweeps the unmarked objects. This approach can reduce memory overhead compared to copying collectors, especially for larger young generations.

The `MinorMarkSweepCollector` [src/heap/minor-mark-sweep.h:19-30]() manages this process. It leverages `IncrementalMarking` [src/heap/incremental-marking.cc:96-110]() to perform marking incrementally and concurrently.

Sources: [src/flags/flag-definitions.h:2190-2190](), [src/heap/minor-mark-sweep.cc:1-1000](), [src/heap/minor-mark-sweep.h:19-30](), [src/heap/incremental-marking.cc:96-110]()

---

## Major GC: Mark-Compact Collector

The `MarkCompactCollector` [src/heap/mark-compact.h:58-360]() performs a full heap collection. It consists of three main phases: Marking, Sweeping, and optional Compacting (Evacuation).

### Marking Phase
V8 uses a tri-color marking scheme (White, Grey, Black).
- **Incremental Marking**: To minimize pause times, `IncrementalMarking` [src/heap/incremental-marking.cc]() allows the mutator to interleave execution with marking steps. The `IncrementalMarking::Observer` [src/heap/incremental-marking.cc:83-94]() triggers marking steps on allocation.
- **Concurrent Marking**: Background threads drain the `MarkingWorklist` while the main thread executes JavaScript [src/heap/concurrent-marking.cc]().

### Sweeping and Compaction
- **Sweeping**: The `Sweeper` [src/heap/sweeper.cc]() identifies dead objects and returns their memory to the `FreeList`. This is done concurrently to the mutator.
- **Compaction**: Fragmented pages are selected as `EVACUATION_CANDIDATE` [src/heap/memory-chunk.h:85](). Objects on these pages are moved to new pages to consolidate free space.

**Mark-Compact Data Flow**

```mermaid
graph TD
    Start["MarkCompactCollector::CollectGarbage()<br/>src/heap/mark-compact.cc:301"]
    Prepare["Prepare(): Finalize Incremental Marking"]
    Mark["MarkLiveObjects(): Main + Concurrent Marking"]
    ProcessWeak["ProcessWeakObjects(): Ephemerons, WeakCells"]
    Sweep["Sweeper::StartSweeping(): Concurrent Sweeping"]
    Evacuate["Evacuate(): Move objects from Evacuation Candidates"]
    
    Start --> Prepare
    Prepare --> Mark
    Mark --> ProcessWeak
    ProcessWeak --> Evacuate
    Evacuate --> Sweep
```
Sources: [src/heap/mark-compact.cc:301-542](), [src/heap/sweeper.h:19-43]()

---

## Incremental Marking and Write Barriers

To maintain the integrity of the marking graph while the mutator is running, V8 employs **Write Barriers**.

1.  **Generational Barrier**: Records pointers from Old Generation to Young Generation in the `OLD_TO_NEW` remembered set [src/heap/remembered-set.h]().
2.  **Marking Barrier**: If a black object (already marked) is updated to point to a white object (unmarked), the `MarkingBarrier` ensures the white object is pushed to the `MarkingWorklist` [src/heap/marking-barrier.h]().

**Barrier Implementation Logic**

```mermaid
graph TD
    Write["Object.field = value<br/>src/heap/heap-write-barrier-inl.h"]
    CheckMarking{"Is Incremental<br/>Marking Active?"}
    CheckGen{"Is Old-to-Young<br/>Reference?"}
    
    PushWorklist["MarkingBarrier::Write()<br/>Push to Worklist"]
    InsertRS["RememberedSet::Insert()<br/>Update OLD_TO_NEW"]
    
    Write --> CheckMarking
    CheckMarking -->|Yes| PushWorklist
    CheckMarking -->|No| CheckGen
    CheckGen -->|Yes| InsertRS
```
Sources: [src/heap/heap-write-barrier-inl.h](), [src/heap/marking-barrier.h]()

---

## Heap Sizing and Controller

The `HeapController` manages the expansion and contraction of the heap based on mutator allocation rates and GC throughput.

### Allocation Limits
V8 maintains two primary limits:
- **Old Generation Allocation Limit**: Triggers a Major GC when reached.
- **Global Allocation Limit**: Triggers a Major GC based on total heap usage (including external memory).

**Key Functions:**
- `HeapController::CalculateAllocationLimit`: Computes the next GC trigger point based on survival rates and a "growing factor" [src/heap/heap-controller.cc:26-157]().
- `Heap::GenerationSizesFromHeapSize`: Determines initial young and old generation boundaries based on physical memory [test/unittests/heap/heap-unittest.cc:57-101]().

Sources: [src/heap/heap-controller.h:1-194](), [src/heap/heap.cc:318-402]()

---

## Summary Table: Collectors

| Collector | Target | Strategy | Concurrent? | Incremental? |
|-----------|--------|----------|-------------|--------------|
| `Scavenger` | Young Gen | Copying (Cheney) | Parallel | No |
| `Minor Mark-Sweep` | Young Gen | Mark-Sweep | Concurrent | Yes |
| `Mark-Compact` | Full Heap | Mark-Sweep-Compact | Concurrent | Yes |

Sources: [src/heap/scavenger.cc](), [src/heap/minor-mark-sweep.cc](), [src/heap/mark-compact.cc]()

---

# Page: GC Tracing and Metrics

# GC Tracing and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-metrics.h](include/v8-metrics.h)
- [src/baseline/baseline-compiler.h](src/baseline/baseline-compiler.h)
- [src/execution/local-isolate-inl.h](src/execution/local-isolate-inl.h)
- [src/execution/local-isolate.h](src/execution/local-isolate.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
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
- [src/heap/object-stats.cc](src/heap/object-stats.cc)
- [src/heap/object-stats.h](src/heap/object-stats.h)
- [src/heap/read-only-promotion.cc](src/heap/read-only-promotion.cc)
- [src/heap/scavenger.cc](src/heap/scavenger.cc)
- [src/heap/scavenger.h](src/heap/scavenger.h)
- [src/heap/weak-object-worklists.cc](src/heap/weak-object-worklists.cc)
- [src/heap/weak-object-worklists.h](src/heap/weak-object-worklists.h)
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/roots/static-roots-intl-nowasm.h](src/roots/static-roots-intl-nowasm.h)
- [src/roots/static-roots-intl-wasm.h](src/roots/static-roots-intl-wasm.h)
- [src/roots/static-roots-nointl-nowasm.h](src/roots/static-roots-nointl-nowasm.h)
- [src/roots/static-roots-nointl-wasm.h](src/roots/static-roots-nointl-wasm.h)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [src/snapshot/code-serializer.cc](src/snapshot/code-serializer.cc)
- [src/snapshot/code-serializer.h](src/snapshot/code-serializer.h)
- [src/snapshot/deserializer.cc](src/snapshot/deserializer.cc)
- [src/snapshot/deserializer.h](src/snapshot/deserializer.h)
- [src/snapshot/object-deserializer.cc](src/snapshot/object-deserializer.cc)
- [src/snapshot/object-deserializer.h](src/snapshot/object-deserializer.h)
- [src/snapshot/read-only-deserializer.cc](src/snapshot/read-only-deserializer.cc)
- [src/snapshot/read-only-serializer.cc](src/snapshot/read-only-serializer.cc)
- [src/snapshot/serializer-deserializer.h](src/snapshot/serializer-deserializer.h)
- [src/snapshot/serializer.cc](src/snapshot/serializer.cc)
- [test/cctest/compiler/test-concurrent-shared-function-info.cc](test/cctest/compiler/test-concurrent-shared-function-info.cc)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [tools/heap-stats/categories.js](tools/heap-stats/categories.js)
- [tools/heap-stats/global-timeline.js](tools/heap-stats/global-timeline.js)

</details>



## Purpose and Scope

This page documents the infrastructure V8 uses to observe, measure, and report garbage collection activity. It covers:

- The `GCTracer` class and its `Event`/`Scope` model for tracking a GC cycle from start to finish.
- The computed metrics derived from GC events, including allocation rates, marking speed, and mutator utilization.
- The `v8::metrics::Recorder` public API through which embedders receive structured GC metrics.
- Perfetto-based trace event emission for performance analysis.
- The setup of `ReadOnlyRoots` and heap symbols initialization, which are critical parts of heap bootstrapping and closely coupled to the GC subsystem.

For the broader GC architecture (heap spaces, Scavenger, MarkCompactCollector, incremental marking), see [Heap Organization and Garbage Collection](#5.1).

---

## GCTracer Overview

`GCTracer` is the central coordinator for GC performance monitoring. One instance is owned by the `Heap` and serves as the single point of truth for all timing, throughput, and phase data across GC cycles.

**Responsibilities:**

| Responsibility | Key Methods / Fields |
|---|---|
| Track current and previous GC event | `current_`, `previous_` [src/heap/gc-tracer.h:544-545]() |
| Measure allocation throughput | `SampleAllocation()`, `SmoothedBytesAndDuration` buffers [src/heap/gc-tracer.cc:725-767]() |
| Measure GC phase durations | `Scope` RAII objects, `AddScopeSample()` [src/heap/gc-tracer.h:124-165]() |
| Compute marking/compaction speeds | `IncrementalMarkingSpeedInBytesPerMillisecond()`, `CompactionSpeedInBytesPerMillisecond()` [src/heap/gc-tracer.h:397-430]() |
| Track mutator utilization | `RecordMutatorUtilization()`, `AverageMarkCompactMutatorUtilization()` [src/heap/gc-tracer.cc:790-820]() |
| Report structured metrics to embedder | `ReportFullCycleToRecorder()`, `ReportYoungCycleToRecorder()` [src/heap/gc-tracer.cc:1020-1050]() |
| Emit Perfetto trace events | `TRACE_GC`, `TRACE_GC_EPOCH` macros [src/heap/gc-tracer.h:29-107]() |

Sources: [src/heap/gc-tracer.h:112-600](), [src/heap/gc-tracer.cc:1-100]()

---

## The GC Cycle Lifecycle

Each garbage collection is modeled as a cycle moving through a sequence of states. The `GCTracer` mediates all transitions via its internal state machine.

**GC Cycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> "GCTracer::Event::State::NOT_RUNNING"
    "GCTracer::Event::State::NOT_RUNNING" --> "GCTracer::Event::State::MARKING" : "StartCycle()"
    "GCTracer::Event::State::MARKING" --> "GCTracer::Event::State::ATOMIC" : "StartAtomicPause()"
    "GCTracer::Event::State::ATOMIC" --> "GCTracer::Event::State::SWEEPING" : "StopAtomicPause()"
    "GCTracer::Event::State::SWEEPING" --> "GCTracer::Event::State::NOT_RUNNING" : "StopCycle() via StopFullCycleIfFinished() / StopYoungCycleIfFinished()"
```

Sources: [src/heap/gc-tracer.h:182-186](), [src/heap/gc-tracer.cc:272-600]()

**Call sequence for a full incremental GC:**

```mermaid
sequenceDiagram
    participant "Heap" as H
    participant "GCTracer" as T
    participant "v8::metrics::Recorder" as R

    H->>T: "StartCycle(MARK_COMPACTOR, kIncremental)"
    note over T: "state = MARKING"
    loop "incremental steps"
        H->>T: "AddIncrementalMarkingStep(duration, bytes)"
        T->>R: "ReportIncrementalMarkingStepToRecorder()"
    end
    H->>T: "StartObservablePause(time)"
    H->>T: "StartAtomicPause()"
    note over T: "state = ATOMIC"
    H->>T: "StopAtomicPause()"
    note over T: "state = SWEEPING"
    H->>T: "StopObservablePause(collector, time)"
    loop "concurrent sweeping"
        H->>T: "AddIncrementalSweepingStep(duration)"
        T->>R: "ReportIncrementalSweepingStepToRecorder()"
    end
    H->>T: "NotifyFullSweepingCompletedAndStopCycleIfFinished()"
    T->>T: "StopCycle()"
    T->>R: "ReportFullCycleToRecorder()"
    note over T: "state = NOT_RUNNING"
```

Sources: [src/heap/gc-tracer.cc:272-600](), [src/heap/gc-tracer.cc:826-837]()

---

## GCTracer::Event

Each GC cycle is captured in a `GCTracer::Event` struct.

**Event Types ([src/heap/gc-tracer.h:170-180]()):**
- `SCAVENGER`: Young generation Scavenger.
- `MARK_COMPACTOR`: Full atomic mark-compact.
- `INCREMENTAL_MARK_COMPACTOR`: Full GC with incremental marking.
- `MINOR_MARK_SWEEPER`: Atomic minor mark-sweep.
- `INCREMENTAL_MINOR_MARK_SWEEPER`: Minor mark-sweep with incremental marking.

**Key fields on Event ([src/heap/gc-tracer.h:188-284]()):**
- `start_time`, `end_time`: Observable pause boundaries.
- `start_atomic_pause_time`, `end_atomic_pause_time`: Safepoint (atomic pause) boundaries.
- `start_object_size`, `end_object_size`: Total live bytes before and after GC.
- `incremental_marking_bytes`, `incremental_marking_duration`: Accumulated incremental work before the pause.
- `scopes[Scope::NUMBER_OF_SCOPES]`: Array of durations for specific sub-phases.

Sources: [src/heap/gc-tracer.h:167-284]()

---

## GCTracer::Scope — Phase Timing

`GCTracer::Scope` is an RAII object that times a named GC phase. Each scope corresponds to a `ScopeId` drawn from the `TRACER_SCOPES` and `TRACER_BACKGROUND_SCOPES` macro lists.

**Scope usage macros ([src/heap/gc-tracer.h:35-97]()):**
- `TRACE_GC(tracer, scope_id)`: Used on the main thread for non-sweeping tasks.
- `TRACE_GC1(tracer, scope_id, thread_kind)`: Used for both main and background thread tasks.
- `TRACE_GC_EPOCH(tracer, scope_id, thread_kind)`: Used for background sweeping to associate work with a specific GC epoch.

**Selected scope IDs ([src/heap/gc-tracer.h:126-142]()):**
- Incremental marking: `MC_INCREMENTAL`, `MC_INCREMENTAL_FINALIZE`.
- Major GC phases: `MC_MARK`, `MC_CLEAR`, `MC_EVACUATE`, `MC_SWEEP`.
- Background: `MC_BACKGROUND_MARKING`, `MC_BACKGROUND_SWEEPING`.

Sources: [src/heap/gc-tracer.h:124-165](), [src/heap/gc-tracer.h:29-107]()

---

## Allocation Throughput and Speed Computations

`SampleAllocation()` is called at the start of each atomic pause to update allocation rates. The tracer maintains ring buffers of historical GC events to estimate future GC speeds, which the `HeapController` uses to adjust heap limits.

**Speed query methods ([src/heap/gc-tracer.h:397-430]()):**
- `IncrementalMarkingSpeedInBytesPerMillisecond()`: Uses an Exponentially Weighted Moving Average (EWMA) of marking speed.
- `MarkCompactSpeedInBytesPerMillisecond()`: Uses a ring buffer of full GC cycle speeds.
- `CompactionSpeedInBytesPerMillisecond()`: Tracks evacuation and pointer updating speed.

**Smoothing and Bounding:**
V8 uses `SmoothedBytesAndDuration` [src/heap/base/bytes.h:60-102]() for decay-based smoothing. `BoundedAverageSpeed()` [src/heap/gc-tracer.cc:57-64]() enforces a minimum of 1 B/ms and a maximum of 1 GB/ms to ensure the `MemoryController` [src/heap/heap-controller.h:48-64]() receives sane inputs for the `DynamicGrowingFactor` calculation [src/heap/heap-controller.cc:124-141]().

Sources: [src/heap/gc-tracer.cc:57-69](), [src/heap/gc-tracer.cc:725-767](), [src/heap/base/bytes.h:60-102](), [src/heap/heap-controller.cc:124-141]()

---

## Metrics Reporting to Embedder (`v8::metrics::Recorder`)

After each GC cycle, `GCTracer` reports structured data to the embedder via the `v8::metrics::Recorder` interface.

**Metrics reporting flow:**

```mermaid
flowchart TD
    subgraph "V8 Internal Entities"
        GCTracer["GCTracer (src/heap/gc-tracer.cc)"]
        MetricsLogger["Metrics (src/logging/metrics.h)"]
    end
    subgraph "Public API (include/v8-metrics.h)"
        Recorder["v8::metrics::Recorder"]
        FullCycle["v8::metrics::GarbageCollectionFullCycle struct"]
        YoungCycle["v8::metrics::GarbageCollectionYoungCycle struct"]
    end
    GCTracer -->|ReportFullCycleToRecorder| MetricsLogger
    MetricsLogger -->|AddMainThreadEvent| Recorder
    Recorder --> FullCycle
    Recorder --> YoungCycle
```

**GarbageCollectionFullCycle ([include/v8-metrics.h:47-84]()):**
This structure provides a comprehensive breakdown of the GC cycle, including wall-clock phases (`total`, `main_thread`, `mark`, `sweep`, `compact`), V8 and C++ heap sizes before and after, and derived efficiency metrics (bytes freed per microsecond).

Sources: [src/heap/gc-tracer.h:539-542](), [include/v8-metrics.h:47-240]()

---

## ReadOnlyRoots and Heap Symbols

### ReadOnlyRoots Setup

`ReadOnlyRoots` provides access to immutable heap objects shared across an `IsolateGroup`. These objects (like `undefined`, `null`, and common Maps) are created once during bootstrapping and reside in `ReadOnlySpace`.

**Setup Sequence:**
1. `SetupIsolateDelegate::SetupHeapInternal` [src/heap/heap.cc:1000-1000]() calls `CreateReadOnlyHeapObjects`.
2. `Heap::CreateReadOnlyHeapObjects` [src/heap/heap.cc:1000-1000]() initializes the `ReadOnlySpace`.
3. Roots are populated from the snapshot or created from scratch if no snapshot is present.
4. `ReadOnlyHeap::OnCreateRootsComplete` [src/heap/heap.cc:1000-1000]() marks initialization as finished, allowing the space to be shared.

Sources: [src/heap/heap.cc:1000-1000]()

### Heap Symbols and Internalized Strings

V8 interns common strings into the ReadOnly heap using generators defined in `src/init/heap-symbols.h`. These are exposed via `RootIndex` [src/roots/static-roots.h:1-1]().

| List Type | Purpose | Source Macro |
|---|---|---|
| Extra Important | `empty_string`, `prototype`, `name`, `length` | `EXTRA_IMPORTANT_INTERNALIZED_STRING_LIST_GENERATOR` [src/init/heap-symbols.h:112-115]() |
| Important | Common property names like `value`, `writable`, `enumerable` | `IMPORTANT_INTERNALIZED_STRING_LIST_GENERATOR` [src/init/heap-symbols.h:116-117]() |
| Single Char | All ASCII/Latin-1 characters as internalized strings | `SINGLE_CHARACTER_INTERNALIZED_STRING_LIST_GENERATOR` [src/init/heap-symbols.h:118-119]() |

Sources: [src/roots/static-roots.h:1-1](), [src/init/heap-symbols.h:1-150]()

---

## Summary: Key Entities and Relationships

```mermaid
classDiagram
    class "v8::internal::Heap" as Heap {
        +tracer() GCTracer*
        +read_only_heap() ReadOnlyHeap*
    }
    class "v8::internal::GCTracer" as GCTracer {
        +StartCycle()
        +StopObservablePause()
        +SampleAllocation()
        -current_ Event
        -recorded_mark_compacts_ RingBuffer
    }
    class "v8::internal::ReadOnlyHeap" as ReadOnlyHeap {
        +OnCreateRootsComplete(Isolate*)
        -read_only_space_ ReadOnlySpace*
    }
    class "v8::internal::ReadOnlyRoots" as ReadOnlyRoots {
        +undefined_value()
        +null_value()
        +object_at(RootIndex)
    }
    class "v8::internal::MemoryController" as MemoryController {
        +GrowingFactor()
        +DynamicGrowingFactor()
    }

    Heap --> GCTracer : "owns"
    Heap --> ReadOnlyHeap : "accesses"
    GCTracer --> MemoryController : "provides speeds to"
    ReadOnlyHeap --> ReadOnlyRoots : "manages"
```

Sources: [src/heap/gc-tracer.h:112-600](), [src/roots/static-roots.h:1-1](), [src/heap/heap-controller.h:47-64]()

---

# Page: IsolateGroup and Memory Pooling

# IsolateGroup and Memory Pooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cppgc/internal/api-constants.h](include/cppgc/internal/api-constants.h)
- [src/builtins/builtins-intl-gen.cc](src/builtins/builtins-intl-gen.cc)
- [src/execution/isolate-inl.h](src/execution/isolate-inl.h)
- [src/heap/cppgc/compactor.cc](src/heap/cppgc/compactor.cc)
- [src/heap/cppgc/globals.h](src/heap/cppgc/globals.h)
- [src/heap/cppgc/heap-config.h](src/heap/cppgc/heap-config.h)
- [src/heap/cppgc/heap-page.cc](src/heap/cppgc/heap-page.cc)
- [src/heap/cppgc/heap-page.h](src/heap/cppgc/heap-page.h)
- [src/heap/cppgc/page-memory.cc](src/heap/cppgc/page-memory.cc)
- [src/heap/cppgc/page-memory.h](src/heap/cppgc/page-memory.h)
- [src/heap/cppgc/stats-collector.h](src/heap/cppgc/stats-collector.h)
- [src/heap/cppgc/sweeper.cc](src/heap/cppgc/sweeper.cc)
- [src/heap/large-spaces.cc](src/heap/large-spaces.cc)
- [src/heap/memory-allocator.cc](src/heap/memory-allocator.cc)
- [src/heap/memory-allocator.h](src/heap/memory-allocator.h)
- [src/heap/memory-chunk-inl.h](src/heap/memory-chunk-inl.h)
- [src/heap/memory-chunk.cc](src/heap/memory-chunk.cc)
- [src/heap/memory-chunk.h](src/heap/memory-chunk.h)
- [src/heap/memory-pool.cc](src/heap/memory-pool.cc)
- [src/heap/memory-pool.h](src/heap/memory-pool.h)
- [src/heap/read-only-heap.cc](src/heap/read-only-heap.cc)
- [src/heap/read-only-heap.h](src/heap/read-only-heap.h)
- [src/heap/read-only-spaces.cc](src/heap/read-only-spaces.cc)
- [src/heap/read-only-spaces.h](src/heap/read-only-spaces.h)
- [src/heap/sweeper.h](src/heap/sweeper.h)
- [src/init/isolate-group.cc](src/init/isolate-group.cc)
- [src/init/isolate-group.h](src/init/isolate-group.h)
- [src/init/v8.cc](src/init/v8.cc)
- [test/unittests/heap/cppgc/heap-page-unittest.cc](test/unittests/heap/cppgc/heap-page-unittest.cc)
- [test/unittests/heap/cppgc/page-memory-unittest.cc](test/unittests/heap/cppgc/page-memory-unittest.cc)
- [test/unittests/heap/pool-unittest.cc](test/unittests/heap/pool-unittest.cc)

</details>



## Purpose and Scope

This document describes V8's `IsolateGroup` and `MemoryPool` subsystems, which manage resource sharing between Isolates and optimize memory allocation performance through page caching.

An **IsolateGroup** is a container that allows multiple Isolates to share process-wide or per-group resources, including the pointer compression cage (a 4GB virtual address space), executable code range, read-only heap, and memory pools. IsolateGroups enable controlled memory sharing while maintaining isolation guarantees.

The **MemoryPool** is a caching layer that stores freed memory pages to avoid repeated OS-level allocations and deallocations. It manages normal pages, large pages, and zone reservations with configurable timeout-based release policies.

For information about heap spaces and garbage collection, see page 5.1. For details on the Sandbox security boundary including pointer compression cages and the `TrustedRange`, see page 5.4.

---

## IsolateGroup Architecture

### Resource Sharing Model

The `IsolateGroup` class provides a mechanism for Isolates to share common resources. In standard V8 configurations, a single default IsolateGroup is created process-wide. When `V8_COMPRESS_POINTERS_IN_MULTIPLE_CAGES` is enabled, applications can create additional IsolateGroups, each with its own 4GB pointer compression cage.

```mermaid
graph TB
    subgraph "Process-Wide Initialization"
        V8_Init["V8::Initialize()"]
        IG_Init["IsolateGroup::InitializeOncePerProcess()"]
        DefaultIG["default_isolate_group_"]
    end
    
    subgraph "IsolateGroup Resources"
        PtrCage["VirtualMemoryCage<br/>(reservation_)<br/>4GB pointer compression cage"]
        PageAlloc["page_allocator_<br/>BoundedPageAllocator"]
        CodeRng["code_range_<br/>CodeRange for executable memory"]
        ROArtifacts["read_only_artifacts_<br/>ReadOnlyArtifacts"]
        MemPool["memory_pool_<br/>MemoryPool"]
        OptimizingExec["optimizing_compile_task_executor_<br/>OptimizingCompileTaskExecutor"]
    end
    
    subgraph "Sandbox Integration (V8_ENABLE_SANDBOX)"
        Sandbox["sandbox_<br/>Sandbox*"]
        TrustedRange["trusted_range_<br/>TrustedRange"]
        CodePtrTable["code_pointer_table_<br/>CodePointerTable"]
        JSDispatchTable["js_dispatch_table_<br/>JSDispatchTable"]
        BackendAlloc["backend_allocator_<br/>SandboxedArrayBufferAllocator"]
    end
    
    subgraph "Per-Isolate Resources"
        Isolate1["Isolate A"]
        Isolate2["Isolate B"]
        Isolate3["Isolate C"]
        MainIsolate["main_isolate_"]
        SharedSpaceIso["shared_space_isolate_<br/>(if v8_flags.shared_heap)"]
    end
    
    V8_Init --> IG_Init
    IG_Init --> DefaultIG
    DefaultIG --> PtrCage
    DefaultIG --> PageAlloc
    DefaultIG --> CodeRng
    DefaultIG --> ROArtifacts
    DefaultIG --> MemPool
    DefaultIG --> OptimizingExec
    
    DefaultIG --> Sandbox
    DefaultIG --> TrustedRange
    DefaultIG --> CodePtrTable
    DefaultIG --> JSDispatchTable
    DefaultIG --> BackendAlloc
    
    PtrCage --> Isolate1
    PtrCage --> Isolate2
    PtrCage --> Isolate3
    
    CodeRng --> Isolate1
    CodeRng --> Isolate2
    CodeRng --> Isolate3
    
    ROArtifacts --> Isolate1
    ROArtifacts --> Isolate2
    ROArtifacts --> Isolate3
    
    MemPool --> Isolate1
    MemPool --> Isolate2
    MemPool --> Isolate3
    
    MainIsolate -.refers to.-> Isolate1
    SharedSpaceIso -.refers to.-> Isolate2
```

**IsolateGroup Resource Sharing Model**

Sources: [src/init/isolate-group.h:126-430](), [src/init/isolate-group.cc:91-451]()

---

### Pointer Compression Cage

When `V8_COMPRESS_POINTERS` is enabled, the IsolateGroup manages a 4GB virtual address space called the pointer compression cage. This cage allows V8 to use 32-bit compressed pointers instead of 64-bit pointers. All heap objects within an IsolateGroup are allocated within this cage.

```mermaid
graph TB
    subgraph "Pointer Compression Cage Layout"
        Base["Cage Base Address<br/>(kPtrComprCageReservationSize = 4GB)"]
        
        subgraph "Contiguous Read-Only Section (if CONTIGUOUS_COMPRESSED_READ_ONLY_SPACE_BOOL)"
            ROStart["Read-Only Reservation Start<br/>(at cage base)"]
            ROSize["Size: kContiguousReadOnlyReservationSize"]
        end
        
        subgraph "Heap Spaces"
            NewSpace["NewSpace<br/>(young generation)"]
            OldSpace["OldSpace<br/>(old generation)"]
            CodeSpace["CodeSpace<br/>(executable code)"]
            SharedSpace["SharedSpace<br/>(shared objects)"]
        end
        
        subgraph "Cage Initialization"
            InitReservation["reservation_.InitReservation()"]
            BoundedAlloc["BoundedPageAllocator<br/>from reservation_"]
            BaseAlignment["kPtrComprCageBaseAlignment"]
        end
    end
    
    subgraph "Compression Scheme"
        FullPtr["Full 64-bit Pointer<br/>0x0000_7fff_1234_5678"]
        CompressedPtr["Compressed 32-bit<br/>0x1234_5678"]
        Decompress["Decompress:<br/>cage_base + compressed"]
        Compress["Compress:<br/>full_ptr - cage_base"]
    end
    
    Base --> ROStart
    Base --> InitReservation
    InitReservation --> BoundedAlloc
    InitReservation --> BaseAlignment
    
    BoundedAlloc --> NewSpace
    BoundedAlloc --> OldSpace
    BoundedAlloc --> CodeSpace
    BoundedAlloc --> SharedSpace
    
    FullPtr --> Compress
    Compress --> CompressedPtr
    CompressedPtr --> Decompress
    Decompress --> FullPtr
```

**Pointer Compression Cage Architecture**

The cage is initialized with specific parameters defined in `PtrComprCageReservationParams`:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `reservation_size` | `kPtrComprCageReservationSize` (4GB) | Total virtual address space [src/init/isolate-group.cc:99]() |
| `base_alignment` | `kPtrComprCageBaseAlignment` | Alignment for base address [src/init/isolate-group.cc:100]() |
| `page_size` | Rounded up to `MemoryChunk::kPageSize` | Simplifies BoundedPageAllocator usage [src/init/isolate-group.cc:104-105]() |
| `permissions` | `PageAllocator::Permission::kNoAccess` | Initially inaccessible [src/init/isolate-group.cc:115]() |
| `page_initialization_mode` | `kAllocatedPagesCanBeUninitialized` | Performance optimization [src/init/isolate-group.cc:118-119]() |

Sources: [src/init/isolate-group.cc:94-123](), [src/init/isolate-group.cc:158-212](), [src/common/ptr-compr-inl.h]()

---

### Sandbox Integration

When `V8_ENABLE_SANDBOX` is enabled, the IsolateGroup integrates with V8's sandbox security mechanism. The sandbox provides a large virtual address space that contains all V8 heap memory.

```mermaid
graph TB
    subgraph "Sandbox Architecture"
        SandboxBase["Sandbox<br/>Virtual address space"]
        
        subgraph "Inside Sandbox"
            PtrCage["Pointer Compression Cage<br/>@ sandbox base"]
            ArrayBuffers["ArrayBuffer Backing Store<br/>SandboxedArrayBufferAllocator"]
        end
        
        subgraph "Outside Sandbox"
            TrustedRange["TrustedRange<br/>kMaximalTrustedRangeSize"]
            TrustedObjects["Trusted Objects<br/>(cannot be corrupted)"]
        end
        
        subgraph "IsolateGroup Sandbox Members"
            SandboxPtr["sandbox_: Sandbox*"]
            TrustedRangeObj["trusted_range_: TrustedRange"]
            CodePtrTbl["code_pointer_table_: CodePointerTable"]
            JSDispatchTbl["js_dispatch_table_: JSDispatchTable"]
            BackendAlloc["backend_allocator_: SandboxedArrayBufferAllocator"]
        end
    end
    
    SandboxBase --> PtrCage
    SandboxBase --> ArrayBuffers
    
    SandboxPtr --> SandboxBase
    TrustedRangeObj --> TrustedRange
    TrustedRange --> TrustedObjects
    
    CodePtrTbl -.initializes.-> PtrCage
    BackendAlloc --> ArrayBuffers
```

**Sandbox and IsolateGroup Integration**

Key sandbox-related initialization steps in `IsolateGroup::Initialize()`:

1.  **Allocate pointer cage within sandbox**: Uses `sandbox->address_space()->AllocatePages()` at sandbox base [src/init/isolate-group.cc:163-166]().
2.  **Initialize TrustedRange**: Separate from sandbox for objects that must not be corruptible [src/init/isolate-group.cc:192-196]().
3.  **Initialize CodePointerTable**: Maps code pointers to actual code locations to prevent code pointer corruption [src/init/isolate-group.cc:199]().
4.  **Initialize backend allocator**: Manages ArrayBuffer backing stores inside the sandbox [src/init/isolate-group.cc:671-677]().

Sources: [src/init/isolate-group.cc:158-211](), [src/init/isolate-group.h:286-302](), [src/sandbox/sandbox.h]()

---

### Lifecycle Management

IsolateGroups use reference counting to manage their lifecycle. The default group is created during process initialization.

```mermaid
stateDiagram-v2
    [*] --> ProcessInit: V8::Initialize()
    ProcessInit --> DefaultGroupCreated: InitializeOncePerProcess()
    DefaultGroupCreated --> IsolateCreation: First Isolate::New()
    
    IsolateCreation --> GroupActive: AddIsolate()
    GroupActive --> MoreIsolates: Additional Isolate::New()
    MoreIsolates --> GroupActive: AddIsolate()
    
    GroupActive --> IsolateTeardown: isolate->Dispose()
    IsolateTeardown --> CheckCount: RemoveIsolate()
    
    CheckCount --> GroupActive: isolates_.size() > 0
    CheckCount --> GroupTeardown: isolates_.size() == 0
    
    GroupTeardown --> ProcessShutdown: reference_count_ == 0
    ProcessShutdown --> [*]: V8::Dispose()
```

**IsolateGroup Lifecycle State Machine**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `InitializeOncePerProcess()` | Creates default group | [src/init/isolate-group.cc:267-295]() |
| `AddIsolate()` | Registers isolate with group | [src/init/isolate-group.cc:355-377]() |
| `RemoveIsolate()` | Unregisters isolate | [src/init/isolate-group.cc:379-409]() |
| `Acquire()` | Increments reference count | [src/init/isolate-group.h:208-212]() |
| `Release()` | Decrements reference count, deletes if zero | [src/init/isolate-group.cc:300-306]() |
| `~IsolateGroup()` | Releases all resources | [src/init/isolate-group.cc:125-155]() |

Sources: [src/init/isolate-group.cc:267-451](), [src/init/isolate-group.h:186-217]()

---

## Memory Pooling

### Purpose and Design

The `MemoryPool` class implements a caching layer for memory pages to avoid the overhead of repeated OS-level allocations. When a page is freed, it can be added to a pool where it is reused by the same or different Isolates within the group.

```mermaid
graph LR
    subgraph "Memory Allocation Flow"
        AllocReq["Allocation Request"]
        CheckPool["Check MemoryPool"]
        
        subgraph "Pool Hit Path"
            LocalPool["Local Pool<br/>(isolate-specific)"]
            SharedPool["Shared Pool"]
            ReuseMetadata["Reuse metadata<br/>and reservation"]
        end
        
        subgraph "Pool Miss Path"
            OSAlloc["OS Allocation<br/>VirtualMemory"]
        end
        
        ReturnPage["Return Page"]
    end
    
    subgraph "Deallocation Flow"
        FreeReq["Free Request"]
        
        subgraph "Free Modes"
            Immediate["kImmediately"]
            Pool["kPool<br/>Add to pool"]
        end
        
        PoolAdd["memory_pool_->Add()"]
        CreatePooled["PooledPage::Create()"]
    end
    
    AllocReq --> CheckPool
    CheckPool --> LocalPool
    CheckPool --> SharedPool
    LocalPool --> ReuseMetadata
    SharedPool --> ReuseMetadata
    
    CheckPool --> OSAlloc
    ReuseMetadata --> ReturnPage
    OSAlloc --> ReturnPage
    
    FreeReq --> Immediate
    FreeReq --> Pool
    Pool --> PoolAdd
    PoolAdd --> CreatePooled
```

**Memory Pooling Flow Diagram**

Sources: [src/heap/memory-pool.h:74-259](), [src/heap/memory-pool.cc:337-543](), [src/heap/memory-allocator.cc:354-395]()

---

### Pool Types and Structure

The `MemoryPool` manages three distinct types of pooled memory: normal pages, large pages, and zone reservations.

```mermaid
graph TB
    subgraph "MemoryPool Structure"
        MemPool["MemoryPool"]
        
        subgraph "Normal Page Pool (PoolImpl<PooledPage>)"
            PagePool["page_pool_"]
            PageLocalPools["local_pools_: flat_hash_map<br/>Isolate* → vector<PooledPage>"]
            PageSharedPool["shared_pool_: vector<PooledPage>"]
        end
        
        subgraph "Large Page Pool (LargePagePoolImpl)"
            LargePool["large_pool_"]
            LargePages["pages_: vector<PooledPage>"]
            MaxSize["max_large_page_pool_size"]
        end
        
        subgraph "Zone Reservation Pool (PoolImpl<PooledVirtualMemory>)"
            ZonePool["zone_pool_"]
            ZoneLocalPools["local_pools_: flat_hash_map<br/>Isolate* → vector<PooledVirtualMemory>"]
        end
    end
    
    MemPool --> PagePool
    MemPool --> LargePool
    MemPool --> ZonePool
```

**MemoryPool Internal Structure**

#### PooledPage

`PooledPage` represents a converted page in the pool. It stores the uninitialized memory region and metadata pointer.

When a page enters the pool:
1.  `PooledPage::Create()` is called with the metadata pointer [src/heap/memory-pool.cc:27-53]().
2.  The `VirtualMemory` reservation is moved from the page [src/heap/memory-pool.cc:40]().
3.  The `MemoryChunk` and page metadata destructors are explicitly called [src/heap/memory-pool.cc:49-50]().
4.  Memory is NOT freed - it's stored in the `PooledPage` for later reuse [src/heap/memory-pool.cc:52]().

Sources: [src/heap/memory-pool.h:28-67](), [src/heap/memory-pool.cc:20-95]()

---

### Epoch-Based Release

To balance memory efficiency, the `MemoryPool` uses an epoch-based release mechanism. Pages are tagged with an epoch when pooled, and a background task periodically releases old pages.

```mermaid
sequenceDiagram
    participant GC as GC Cycle
    participant Allocator as MemoryAllocator
    participant Pool as MemoryPool
    participant Task as ReleasePooledChunksTask
    
    GC->>Allocator: Free(kPool, page)
    Allocator->>Pool: Add(isolate, page)
    
    Note over Pool: current_epoch_ = N
    Pool->>Pool: CreatePooledPage(page)<br/>with epoch = N
    
    Note over Pool: After timeout...
    Task->>Pool: ReleaseUpTo(release_epoch = N)
    
    loop For each pooled page
        alt page.epoch() ≤ N
            Pool->>Pool: ~PooledPage()<br/>→ reservation_.Free()
        end
    end
```

**Epoch-Based Release Sequence Diagram**

The background task `ReleasePooledChunksTask` periodically calls `ReleaseUpTo()` to free memory that has been in the pool longer than the configured timeout [src/heap/memory-pool.cc:450-543]().

Sources: [src/heap/memory-pool.cc:450-543](), [src/heap/memory-pool.h:78-87]()

---

### Configuration and Integration

The `MemoryPool` is configured during `IsolateGroup` initialization and integrates with the `MemoryAllocator`:

1.  **Pool creation in IsolateGroup**: Initialized with flags like `v8_flags.memory_pool_timeout` [src/init/isolate-group.cc:203-211]().
2.  **MemoryAllocator integration**: Receives the pool pointer during construction [src/heap/memory-allocator.cc:32-48]().
3.  **Allocation from pool**: `MemoryAllocator::AllocatePage()` checks the pool before OS allocation [src/heap/memory-allocator.cc:582-624]().
4.  **Zone reservation pooling**: `AccountingAllocator` uses the pool to cache `VirtualMemory` segments [src/zone/accounting-allocator.cc:23-46]().

Sources: [src/init/isolate-group.cc:203-262](), [src/heap/memory-allocator.cc:32-48](), [src/heap/memory-allocator.cc:354-660](), [src/zone/accounting-allocator.cc:19-103]()

---

### Key APIs and Usage Patterns

#### IsolateGroup Public Interface

```mermaid
classDiagram
    class IsolateGroup {
        +InitializeOncePerProcess() void$
        +AcquireDefault() IsolateGroup*$
        +New() IsolateGroup*$
        +AddIsolate(isolate) void
        +RemoveIsolate(isolate) void
        +page_allocator() PageAllocator*
        +memory_pool() MemoryPool*
        +sandbox() Sandbox*
        +code_pointer_table() CodePointerTable*
    }
    
    class Isolate {
        +isolate_group() IsolateGroup*
    }
    
    IsolateGroup "1" --> "*" Isolate : manages
```

**IsolateGroup Public API Class Diagram**

#### MemoryPool Public Interface

```mermaid
classDiagram
    class MemoryPool {
        +Add(isolate, page) void
        +Remove(isolate) optional~Result~
        +AddLarge(isolate, pages) void
        +AddZoneReservation(isolate, reservation) void
        +RemoveZoneReservation(isolate) optional~VirtualMemory~
        +ReleaseImmediately(isolate) void
    }
    
    class PooledPage {
        +Create(NormalPage*) PooledPage$
        +Create(LargePage*) PooledPage$
    }
```

**MemoryPool Public API Class Diagram**

Sources: [src/init/isolate-group.h:151-348](), [src/heap/memory-pool.h:74-259]()

---

# Page: Pointer Compression and Sandboxing

# Pointer Compression and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-internal.h](include/v8-internal.h)
- [include/v8-sandbox.h](include/v8-sandbox.h)
- [src/base/bounds.h](src/base/bounds.h)
- [src/base/platform/memory-protection-key.cc](src/base/platform/memory-protection-key.cc)
- [src/base/platform/memory-protection-key.h](src/base/platform/memory-protection-key.h)
- [src/builtins/builtins-sharedarraybuffer-gen.cc](src/builtins/builtins-sharedarraybuffer-gen.cc)
- [src/codegen/compilation-cache.cc](src/codegen/compilation-cache.cc)
- [src/codegen/compilation-cache.h](src/codegen/compilation-cache.h)
- [src/common/ptr-compr-inl.h](src/common/ptr-compr-inl.h)
- [src/common/ptr-compr.cc](src/common/ptr-compr.cc)
- [src/common/ptr-compr.h](src/common/ptr-compr.h)
- [src/common/segmented-table-inl.h](src/common/segmented-table-inl.h)
- [src/common/segmented-table.h](src/common/segmented-table.h)
- [src/compiler/memory-lowering.cc](src/compiler/memory-lowering.cc)
- [src/compiler/turboshaft/memory-optimization-reducer.h](src/compiler/turboshaft/memory-optimization-reducer.h)
- [src/debug/interface-types.h](src/debug/interface-types.h)
- [src/execution/isolate-data.h](src/execution/isolate-data.h)
- [src/execution/isolate-utils-inl.h](src/execution/isolate-utils-inl.h)
- [src/execution/isolate-utils.h](src/execution/isolate-utils.h)
- [src/execution/vm-state.h](src/execution/vm-state.h)
- [src/extensions/externalize-string-extension.cc](src/extensions/externalize-string-extension.cc)
- [src/extensions/gc-extension.cc](src/extensions/gc-extension.cc)
- [src/handles/handles.cc](src/handles/handles.cc)
- [src/heap/code-range.cc](src/heap/code-range.cc)
- [src/heap/code-range.h](src/heap/code-range.h)
- [src/heap/cppgc-js/unified-heap-marking-verifier.h](src/heap/cppgc-js/unified-heap-marking-verifier.h)
- [src/heap/factory-base-inl.h](src/heap/factory-base-inl.h)
- [src/heap/factory-inl.h](src/heap/factory-inl.h)
- [src/heap/linear-allocation-area.h](src/heap/linear-allocation-area.h)
- [src/heap/read-only-heap-inl.h](src/heap/read-only-heap-inl.h)
- [src/heap/trusted-range.cc](src/heap/trusted-range.cc)
- [src/heap/trusted-range.h](src/heap/trusted-range.h)
- [src/interpreter/bytecode-array-iterator.cc](src/interpreter/bytecode-array-iterator.cc)
- [src/interpreter/bytecode-array-iterator.h](src/interpreter/bytecode-array-iterator.h)
- [src/interpreter/bytecode-array-writer.cc](src/interpreter/bytecode-array-writer.cc)
- [src/interpreter/bytecode-array-writer.h](src/interpreter/bytecode-array-writer.h)
- [src/interpreter/bytecode-decoder.cc](src/interpreter/bytecode-decoder.cc)
- [src/interpreter/bytecode-decoder.h](src/interpreter/bytecode-decoder.h)
- [src/objects/bytecode-array-inl.h](src/objects/bytecode-array-inl.h)
- [src/objects/bytecode-array.h](src/objects/bytecode-array.h)
- [src/objects/compilation-cache-table-inl.h](src/objects/compilation-cache-table-inl.h)
- [src/objects/compilation-cache-table.cc](src/objects/compilation-cache-table.cc)
- [src/objects/compilation-cache-table.h](src/objects/compilation-cache-table.h)
- [src/objects/elements.cc](src/objects/elements.cc)
- [src/objects/fixed-array-inl.h](src/objects/fixed-array-inl.h)
- [src/objects/fixed-array.h](src/objects/fixed-array.h)
- [src/objects/foreign-inl.h](src/objects/foreign-inl.h)
- [src/objects/foreign.h](src/objects/foreign.h)
- [src/objects/tagged-field-inl.h](src/objects/tagged-field-inl.h)
- [src/sandbox/README.md](src/sandbox/README.md)
- [src/sandbox/bytecode-verifier.cc](src/sandbox/bytecode-verifier.cc)
- [src/sandbox/bytecode-verifier.h](src/sandbox/bytecode-verifier.h)
- [src/sandbox/check.h](src/sandbox/check.h)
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
- [src/sandbox/external-strings-cage.cc](src/sandbox/external-strings-cage.cc)
- [src/sandbox/external-strings-cage.h](src/sandbox/external-strings-cage.h)
- [src/sandbox/hardware-support.cc](src/sandbox/hardware-support.cc)
- [src/sandbox/hardware-support.h](src/sandbox/hardware-support.h)
- [src/sandbox/indirect-pointer-inl.h](src/sandbox/indirect-pointer-inl.h)
- [src/sandbox/indirect-pointer-tag.h](src/sandbox/indirect-pointer-tag.h)
- [src/sandbox/indirect-pointer.h](src/sandbox/indirect-pointer.h)
- [src/sandbox/isolate-inl.h](src/sandbox/isolate-inl.h)
- [src/sandbox/isolate.h](src/sandbox/isolate.h)
- [src/sandbox/js-dispatch-table-inl.h](src/sandbox/js-dispatch-table-inl.h)
- [src/sandbox/js-dispatch-table.cc](src/sandbox/js-dispatch-table.cc)
- [src/sandbox/js-dispatch-table.h](src/sandbox/js-dispatch-table.h)
- [src/sandbox/sandbox.cc](src/sandbox/sandbox.cc)
- [src/sandbox/sandbox.h](src/sandbox/sandbox.h)
- [src/sandbox/tagged-payload.h](src/sandbox/tagged-payload.h)
- [src/sandbox/testing.cc](src/sandbox/testing.cc)
- [src/sandbox/trusted-pointer-scope.cc](src/sandbox/trusted-pointer-scope.cc)
- [src/sandbox/trusted-pointer-scope.h](src/sandbox/trusted-pointer-scope.h)
- [src/sandbox/trusted-pointer-table-inl.h](src/sandbox/trusted-pointer-table-inl.h)
- [src/sandbox/trusted-pointer-table.cc](src/sandbox/trusted-pointer-table.cc)
- [src/sandbox/trusted-pointer-table.h](src/sandbox/trusted-pointer-table.h)
- [src/strings/owning-external-string-resource.h](src/strings/owning-external-string-resource.h)
- [src/utils/output-stream.cc](src/utils/output-stream.cc)
- [src/utils/output-stream.h](src/utils/output-stream.h)
- [src/wasm/pgo.cc](src/wasm/pgo.cc)
- [src/wasm/std-object-sizes.h](src/wasm/std-object-sizes.h)
- [test/cctest/BUILD.gn](test/cctest/BUILD.gn)
- [test/cctest/test-lockers.cc](test/cctest/test-lockers.cc)
- [test/cctest/test-strings.cc](test/cctest/test-strings.cc)
- [test/mjsunit/d8-builtins-not-constructors.js](test/mjsunit/d8-builtins-not-constructors.js)
- [test/mjsunit/eval-origin.js](test/mjsunit/eval-origin.js)
- [test/mjsunit/harmony/atomics.js](test/mjsunit/harmony/atomics.js)
- [test/mjsunit/regress-432143539.js](test/mjsunit/regress-432143539.js)
- [test/mjsunit/sandbox/regress-435630461.js](test/mjsunit/sandbox/regress-435630461.js)
- [test/mjsunit/sandbox/regress-488927521.js](test/mjsunit/sandbox/regress-488927521.js)
- [test/mjsunit/sandbox/regress-499717570.js](test/mjsunit/sandbox/regress-499717570.js)
- [test/unittests/BUILD.gn](test/unittests/BUILD.gn)
- [test/unittests/base/asan-unittest.cc](test/unittests/base/asan-unittest.cc)
- [test/unittests/codegen/code-pages-unittest.cc](test/unittests/codegen/code-pages-unittest.cc)
- [test/unittests/heap/code-range-unittest.cc](test/unittests/heap/code-range-unittest.cc)
- [test/unittests/heap/global-safepoint-unittest.cc](test/unittests/heap/global-safepoint-unittest.cc)
- [test/unittests/heap/shared-heap-unittest.cc](test/unittests/heap/shared-heap-unittest.cc)
- [test/unittests/interpreter/bytecode-array-writer-unittest.cc](test/unittests/interpreter/bytecode-array-writer-unittest.cc)
- [test/unittests/interpreter/bytecode-decoder-unittest.cc](test/unittests/interpreter/bytecode-decoder-unittest.cc)
- [test/unittests/sandbox/bytecode-verifier-unittest.cc](test/unittests/sandbox/bytecode-verifier-unittest.cc)
- [test/unittests/sandbox/sandbox-hardware-support-unittest.cc](test/unittests/sandbox/sandbox-hardware-support-unittest.cc)
- [test/unittests/sandbox/sandbox-unittest.cc](test/unittests/sandbox/sandbox-unittest.cc)
- [test/unittests/utils/allocation-unittest.cc](test/unittests/utils/allocation-unittest.cc)
- [test/unittests/wasm/memory-protection-unittest.cc](test/unittests/wasm/memory-protection-unittest.cc)
- [test/unittests/wasm/trap-handler-posix-unittest.cc](test/unittests/wasm/trap-handler-posix-unittest.cc)

</details>



## Purpose and Scope

This page documents two coupled V8 mechanisms that work together to reduce memory use and harden security:

1.  **Pointer Compression** — how V8 stores 64-bit heap pointers as 32-bit values inside a bounded virtual address window (the "cage"), and the multiple compression schemes used for different memory regions.
2.  **V8 Sandbox** — how V8 isolates the untrusted 4 GB heap cage from sensitive resources (JIT code, trusted objects, C++ pointers) using out-of-cage virtual memory regions and indirection tables.

For how `IsolateGroup` provisions cages and memory pages during startup, see [5.3](). For heap spaces and GC, see [5.1]().

---

## Pointer Compression

### The Compression Model

When `V8_COMPRESS_POINTERS` is defined (the default on 64-bit platforms), every tagged pointer field inside a V8 object is stored as a 32-bit `Tagged_t` rather than a full 64-bit `Address`. Decompression reconstructs the original address by adding the stored 32-bit value to a 64-bit *cage base*.

The cage base is always aligned to 4 GB (`kPtrComprCageBaseAlignment`), so its lower 32 bits are always zero. Because all heap objects within a cage are allocated in a contiguous 4 GB window, their upper 32 bits are always equal to the cage base, and the lower 32 bits uniquely identify them within the cage [include/v8-internal.h:166-168]().

```
Full address (64-bit):  0x00001234_AABBCCDD
Cage base (4 GB-aligned): 0x00001234_00000000
Compressed (32-bit):               AABBCCDD

Decompress: cage_base + compressed_value = full address
Compress:   truncate to lower 32 bits
```

Implementation: `V8HeapCompressionSchemeImpl<Cage>::DecompressTagged` and `CompressObject` in [src/common/ptr-compr-inl.h:23-57]().

Sources: [include/v8-internal.h:166-168](), [src/common/ptr-compr-inl.h:23-57]()

### Compression Schemes

V8 defines several compression schemes, each covering a different memory region. All are instantiations of the template `V8HeapCompressionSchemeImpl<Cage>` [src/common/ptr-compr-inl.h:22-57]().

| Scheme alias | Cage tag class | `base_` storage | Use case |
| :--- | :--- | :--- | :--- |
| `V8HeapCompressionScheme` | `MainCage` | Global or thread-local | All regular heap objects [src/common/ptr-compr-inl.h:60-74]() |
| `TrustedSpaceCompressionScheme` | `TrustedCage` | Global or thread-local | Trusted objects in `TrustedRange` [src/common/ptr-compr-inl.h:79-92]() |
| `ExternalCodeCompressionScheme` | *(standalone)* | Global or thread-local | `InstructionStream`/`Code` in `CodeRange` [src/common/ptr-compr-inl.h:148-196]() |
| `SmiCompressionScheme` | *(standalone)* | n/a | Fields that only hold Smis [src/common/ptr-compr-inl.h:100-111]() |

**Compression Scheme Class Structure**

```mermaid
classDiagram
    class "V8HeapCompressionSchemeImpl<Cage>" {
        +CompressObject(Address) Tagged_t
        +CompressAny(Address) Tagged_t
        +DecompressTagged(Tagged_t) Address
        +DecompressTaggedSigned(Tagged_t) Address
        +InitBase(Address)
        +base() Address
    }
    class "MainCage" {
        -base_: uintptr_t
        +base_non_inlined() Address
    }
    class "TrustedCage" {
        -base_: uintptr_t
        +base_non_inlined() Address
    }
    class "ExternalCodeCompressionScheme" {
        -base_: uintptr_t
        +PrepareCageBaseAddress(Address) Address
        +DecompressTagged(Tagged_t) Address
        +InitBase(Address)
        +base() Address
    }
    class "SmiCompressionScheme" {
        +CompressObject(Address) Tagged_t
        +DecompressTaggedSigned(Tagged_t) Address
    }
    "V8HeapCompressionSchemeImpl<Cage>" <|-- "MainCage"
    "V8HeapCompressionSchemeImpl<Cage>" <|-- "TrustedCage"
```

Sources: [src/common/ptr-compr-inl.h:22-197]()

### Shared vs. Per-Isolate Cage

| Flag | `base_` | Behavior |
| :--- | :--- | :--- |
| `V8_COMPRESS_POINTERS_IN_SHARED_CAGE` | Process-global `static` | All isolates in the process share one 4 GB cage [src/common/ptr-compr-inl.h:68-72]() |
| `V8_COMPRESS_POINTERS_IN_MULTIPLE_CAGES` | `thread_local` | Each thread/isolate has its own cage [src/common/ptr-compr-inl.h:68-72]() |

Sources: [src/common/ptr-compr-inl.h:60-73]()

### External Code Space and `ExternalCodeCompressionScheme`

When `V8_EXTERNAL_CODE_SPACE` is defined, `InstructionStream` objects live in `CodeRange` rather than the main cage. This allows `CodeRange` to be placed near the process `.text` section for PC-relative addressing without constraining the main cage location [src/common/ptr-compr-inl.h:113-147]().

The code range can cross a 4 GB boundary, so `ExternalCodeCompressionScheme` uses a two-case decompression:

*   If `compressed_cage_base ≤ compressed_value`: OR the upper 32 bits of the cage base directly.
*   Otherwise: OR the upper 32 bits of the cage base and add 4 GB to compensate.

The `Code::code` field uses `ExternalCodeCompressionScheme`; all other pointer fields use `V8HeapCompressionScheme` [src/common/ptr-compr-inl.h:148-196]().

Sources: [src/common/ptr-compr-inl.h:113-196]()

---

## Virtual Memory Cages

**Overall Memory Layout**

```mermaid
graph TB
    subgraph "Process Virtual Address Space"
        MC["MainCage / V8HeapCompressionScheme\n(4 GB window, 4 GB-aligned)\nHolds sandbox JS objects"]
        CR["CodeRange extends VirtualMemoryCage\nNear .text section\nJIT code + embedded builtins copy\nExecutable pages"]
        TR["TrustedRange extends VirtualMemoryCage\nAbove 4 GB boundary\nTrusted heap objects (outside sandbox)"]
    end
    subgraph "Out-of-Sandbox Tables (SegmentedTable subclasses)"
        EPT["ExternalPointerTable\nC++ raw pointers"]
        TPT["TrustedPointerTable\nTrusted-space object addresses"]
        JDT["JSDispatchTable\nJS function entrypoints + param counts"]
        CPT["CodePointerTable\nCode objects + entrypoints"]
    end
    MC -- "ExternalPointerHandle (32-bit index)" --> EPT
    MC -- "IndirectPointerHandle (32-bit index)" --> TPT
    MC -- "JSDispatchHandle (32-bit index)" --> JDT
    MC -- "CodePointerHandle (32-bit index)" --> CPT
    TPT -- "resolved Address" --> TR
    JDT -- "resolved Address" --> CR
    CPT -- "resolved Address" --> CR
    EPT -- "resolved Address" --> EXT["C++ heap / static storage"]
```

Sources: [src/common/ptr-compr.h:59-96](), [src/heap/code-range.h:112-164](), [src/heap/trusted-range.cc:15-55](), [src/sandbox/js-dispatch-table.h:158-177]()

### CodeRange

`CodeRange` ([src/heap/code-range.h:112-164]()) is a `VirtualMemoryCage` for all JIT-compiled code belonging to an `IsolateGroup`.

**Layout inside `CodeRange`**

```
+----------+----------+-------- ~~~~ ---------+
|  RW area | gap/pad  |   Allocatable pages   |
+----------+----------+-------- ~~~~ ---------+
^                     ^
base()                page_allocator()->begin()
```

Key behaviors:

*   `InitReservation` tries to place the range near the embedded builtins blob (within `kMaxPCRelativeCodeRangeInMB`) and within the same 4 GB window [src/heap/code-range.cc:151-200]().
*   `RemapEmbeddedBuiltins` copies (or remaps) the embedded built-in blob into the end of the allocatable region so that PC-relative calls from JIT code to builtins stay in range [src/heap/code-range.cc:495-624]().
*   On Win64, the non-allocatable head area stores unwind information (`GetWritableReservedAreaSize`) [src/heap/code-range.cc:144-146]().
*   `CodeRangeAddressHint` is a process-wide singleton that caches recently freed range addresses for reuse, working around CFG memory leaks [src/heap/code-range.cc:116-139]().
*   `RedZones` marks 4 GB-boundary-aligned regions in the code range as inaccessible so compressed read-only object addresses cannot be confused with code pointers [src/heap/code-range.cc:35-114]().

Sources: [src/heap/code-range.h:22-183](), [src/heap/code-range.cc:1-628]()

### TrustedRange

`TrustedRange` ([src/heap/trusted-range.cc:15-55]()) is a `VirtualMemoryCage` that exists only when `V8_ENABLE_SANDBOX` is defined. It holds trusted V8 heap objects that must not be reachable from within the sandbox.

Key properties:

*   **Allocated above 4 GB** (`base_alignment = 4 * GB`). Sandbox exploitation bugs that can only reach the first 4 GB of the address space cannot access this region [src/heap/trusted-range.cc:15-55]().
*   If a trusted pointer's upper 32 bits were zero, V8 code might misidentify it as a compressed pointer. Allocating above 4 GB eliminates this ambiguity.
*   A **null page** is reserved at the very start to trap null-pointer dereferences into trusted space.
*   `TrustedSpaceCompressionScheme` (`TrustedCage`) compresses pointers within trusted space using the same scheme as the main cage, but with a separate base [src/common/ptr-compr-inl.h:76-96]().

Sources: [src/heap/trusted-range.cc:1-80](), [src/common/ptr-compr-inl.h:76-96]()

---

## V8 Sandbox

### Threat Model

When `V8_ENABLE_SANDBOX` is defined, V8 treats the main heap cage as an untrusted region. An attacker who achieves an arbitrary write inside the cage (e.g., through a type confusion exploit) must not be able to execute arbitrary code or access C++ objects outside the cage [src/sandbox/sandbox.h:25-47]().

The sandbox achieves isolation by:
1.  Storing all sensitive addresses **outside** the cage in protected tables [src/sandbox/sandbox.h:34-39]().
2.  Inside-cage objects only hold **integer handles** (indices into tables), not raw addresses [src/sandbox/sandbox.h:34-39]().
3.  Each table entry is tagged; mismatched tags produce invalid addresses.
4.  Tables can be hardware write-protected (Intel PKU/MPK) via `CFIMetadataWriteScope` [src/sandbox/js-dispatch-table.h:32-34]().

Sources: [src/sandbox/sandbox.h:25-47](), [src/sandbox/js-dispatch-table.h:32-34]()

### Pointer Table Infrastructure

All pointer tables share a class hierarchy rooted in `SegmentedTable` [src/common/segmented-table.h:33-180]().

**Pointer Table Class Hierarchy**

```mermaid
classDiagram
    class "SegmentedTable<Entry_size>" {
        +Initialize()
        +TearDown()
        +at(uint32_t) Entry_ref
        +base() Address
        -base_: Entry_ptr
        -vas_: VirtualAddressSpace_ptr
    }
    class "ExternalEntityTable<Entry_size>" {
        +Initialize()
        +InitializeSpace(Space_ptr)
        +TearDownSpace(Space_ptr)
        +AllocateAndInitializeSegment(Space_ptr) Segment
        +FreeTableSegment(Space_ptr, Segment)
        +TryAllocateEntry(Space_ptr) uint32_t
        +GenericSweep(Space_ptr, callback) uint32_t
    }
    class "ExternalPointerTable" {
        +Get(handle, tag) Address
        +Set(handle, value, tag)
        +AllocateAndInitializeEntry(Space_ptr, Address, tag)
        +Sweep(Space_ptr, Counters_ptr, callback) uint32_t
    }
    class "TrustedPointerTable" {
        +Get(handle, tag) Address
        +Set(handle, value, tag)
    }
    class "CodePointerTable" {
        +GetEntrypoint(handle) Address
        +GetCodeObject(handle) Address
        +SetEntrypoint(handle, Address)
    }
    class "JSDispatchTable" {
        +GetEntrypoint(JSDispatchHandle) Address
        +GetCode(JSDispatchHandle) Code
        +GetParameterCount(JSDispatchHandle) uint16_t
        +SetCodeNoWriteBarrier(JSDispatchHandle, Code)
        +SetTieringRequest(JSDispatchHandle, TieringBuiltin, Isolate_ptr)
        +ResetTieringRequest(JSDispatchHandle)
        +AllocateAndInitializeEntry(Space_ptr, uint16_t, Code) JSDispatchHandle
        +Sweep(Space_ptr, Counters_ptr, callback) uint32_t
        +Mark(JSDispatchHandle)
    }
    "SegmentedTable<Entry_size>" <|-- "ExternalEntityTable<Entry_size>"
    "ExternalEntityTable<Entry_size>" <|-- "ExternalPointerTable"
    "ExternalEntityTable<Entry_size>" <|-- "TrustedPointerTable"
    "ExternalEntityTable<Entry_size>" <|-- "CodePointerTable"
    "ExternalEntityTable<Entry_size>" <|-- "JSDispatchTable"
```

Sources: [src/common/segmented-table.h:33-180](), [src/sandbox/js-dispatch-table.h:179-330]()

### Table Memory Organization

On 64-bit platforms, each table reserves a large contiguous virtual address space. On 32-bit platforms, segments are individually mapped [src/common/segmented-table.h:38-76]().

| Concept | Description |
| :--- | :--- |
| **Segment** | Fixed-size chunk of consecutive table entries (16 KB or 64 KB) committed on demand [src/common/segmented-table.h:38-76]() |
| **Space** | A logical group of segments sharing a freelist; each `Isolate` has its own `Space` within a shared table [src/sandbox/external-entity-table.h:150-180]() |
| **Read-only segment** | First segment(s), permanently allocated at table base, contain null entry at index 0 [src/sandbox/js-dispatch-table-inl.h:110-113]() |
| **Freelist** | Inline singly-linked list of free entries within a space; encoded in the entry's own fields [src/sandbox/js-dispatch-table.h:48-59]() |

Sources: [src/common/segmented-table.h:38-76](), [src/common/segmented-table-inl.h:63-131](), [src/sandbox/external-entity-table.h:150-180]()

### JS Dispatch Table

`JSDispatchTable` provides fine-grained forward-edge CFI for JavaScript function calls and enables cheap tiering [src/sandbox/js-dispatch-table.h:158-177]().

**JSDispatchEntry Layout (64-bit)**

Each `JSDispatchEntry` is 16 bytes [src/sandbox/js-dispatch-table.h:117-153]():

| Field | Bits | Contents |
| :--- | :--- | :--- |
| `entrypoint_` | 63..0 | Executable function entrypoint address [src/sandbox/js-dispatch-table.h:118-118]() |
| `encoded_word_` | 63..17 | `HeapObject*` pointer (shifted) [src/sandbox/js-dispatch-table.h:127-130]() |
| `encoded_word_` | 16 | GC marking bit [src/sandbox/js-dispatch-table.h:127-130]() |
| `encoded_word_` | 15..0 | Parameter count [src/sandbox/js-dispatch-table.h:127-130]() |

Sources: [src/sandbox/js-dispatch-table.h:31-153](), [src/sandbox/js-dispatch-table-inl.h:23-46]()

### Hardware Sandboxing Support

When `V8_ENABLE_SANDBOX_HARDWARE_SUPPORT` is defined, V8 uses Memory Protection Keys (PKEYs) to restrict access to out-of-sandbox memory during sandboxed execution mode [src/sandbox/hardware-support.h:18-124]().

*   `EnterSandboxedExecutionModeForCurrentThread()`: Disables write access for the out-of-sandbox PKEY [src/sandbox/hardware-support.cc:113-121]().
*   `ExitSandboxedExecutionModeForCurrentThread()`: Restores full access [src/sandbox/hardware-support.cc:123-130]().
*   `RegisterUnsafeSandboxExtensionMemory()`: Explicitly allows write access to specific out-of-sandbox regions (e.g., stacks) [src/sandbox/hardware-support.cc:92-98]().

Sources: [src/sandbox/hardware-support.h:18-172](), [src/sandbox/hardware-support.cc:1-210]()

---

## Build Flags Summary

| Preprocessor flag | Effect |
| :--- | :--- |
| `V8_COMPRESS_POINTERS` | Enable 32-bit tagged pointers on 64-bit platforms [include/v8-internal.h:166-168]() |
| `V8_EXTERNAL_CODE_SPACE` | `InstructionStream` objects live in `CodeRange`, not main cage [src/heap/code-range.cc:154-156]() |
| `V8_ENABLE_SANDBOX` | Full sandbox: `TrustedRange` + all pointer tables active [src/sandbox/sandbox.h:23-47]() |
| `V8_ENABLE_SANDBOX_HARDWARE_SUPPORT` | Hardware enforcement (Intel MPK) for out-of-sandbox memory [src/sandbox/hardware-support.h:16-17]() |

Sources: [include/v8-internal.h:166-168](), [src/heap/code-range.cc:151-175](), [src/sandbox/sandbox.h:23-47]()

---

## Testing

Sandbox and pointer compression tests are located in:

| File | Coverage |
| :--- | :--- |
| `test/unittests/sandbox/sandbox-unittest.cc` | General sandbox invariants |
| `test/unittests/sandbox/pointer-table-unittest.cc` | `ExternalPointerTable` allocation and GC sweep |
| `test/unittests/sandbox/sandbox-hardware-support-unittest.cc` | Hardware enforcement |
| `test/unittests/heap/code-range-unittest.cc` | `CodeRange` allocation and `RedZones` |
| `test/unittests/sandbox/bytecode-verifier-unittest.cc` | Bytecode verification for sandbox integrity |

Sources: [test/unittests/BUILD.gn:231-250](), [src/sandbox/testing.cc:179-193](), [test/unittests/sandbox/bytecode-verifier-unittest.cc:1-20]()

---

# Page: WebAssembly Support

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/js-to-wasm.tq](src/builtins/js-to-wasm.tq)
- [src/builtins/setup-builtins-internal.cc](src/builtins/setup-builtins-internal.cc)
- [src/builtins/wasm-to-js.tq](src/builtins/wasm-to-js.tq)
- [src/builtins/wasm.tq](src/builtins/wasm.tq)
- [src/common/code-memory-access-inl.h](src/common/code-memory-access-inl.h)
- [src/common/code-memory-access.cc](src/common/code-memory-access.cc)
- [src/common/code-memory-access.h](src/common/code-memory-access.h)
- [src/compiler/turboshaft/builtin-call-descriptors.h](src/compiler/turboshaft/builtin-call-descriptors.h)
- [src/objects/code.cc](src/objects/code.cc)
- [src/objects/instruction-stream-inl.h](src/objects/instruction-stream-inl.h)
- [src/runtime/runtime-wasm.cc](src/runtime/runtime-wasm.cc)
- [src/runtime/runtime.h](src/runtime/runtime.h)
- [src/wasm/c-api.cc](src/wasm/c-api.cc)
- [src/wasm/module-compiler.cc](src/wasm/module-compiler.cc)
- [src/wasm/module-compiler.h](src/wasm/module-compiler.h)
- [src/wasm/module-decoder-impl.h](src/wasm/module-decoder-impl.h)
- [src/wasm/module-decoder.cc](src/wasm/module-decoder.cc)
- [src/wasm/module-decoder.h](src/wasm/module-decoder.h)
- [src/wasm/module-instantiate.cc](src/wasm/module-instantiate.cc)
- [src/wasm/names-provider.cc](src/wasm/names-provider.cc)
- [src/wasm/wasm-builtin-list.h](src/wasm/wasm-builtin-list.h)
- [src/wasm/wasm-code-manager.cc](src/wasm/wasm-code-manager.cc)
- [src/wasm/wasm-code-manager.h](src/wasm/wasm-code-manager.h)
- [src/wasm/wasm-constants.h](src/wasm/wasm-constants.h)
- [src/wasm/wasm-engine.cc](src/wasm/wasm-engine.cc)
- [src/wasm/wasm-engine.h](src/wasm/wasm-engine.h)
- [src/wasm/wasm-feature-flags.h](src/wasm/wasm-feature-flags.h)
- [src/wasm/wasm-features.h](src/wasm/wasm-features.h)
- [src/wasm/wasm-import-wrapper-cache.cc](src/wasm/wasm-import-wrapper-cache.cc)
- [src/wasm/wasm-import-wrapper-cache.h](src/wasm/wasm-import-wrapper-cache.h)
- [src/wasm/wasm-js.cc](src/wasm/wasm-js.cc)
- [src/wasm/wasm-module.cc](src/wasm/wasm-module.cc)
- [src/wasm/wasm-module.h](src/wasm/wasm-module.h)
- [src/wasm/wasm-objects-inl.h](src/wasm/wasm-objects-inl.h)
- [src/wasm/wasm-objects.cc](src/wasm/wasm-objects.cc)
- [src/wasm/wasm-objects.h](src/wasm/wasm-objects.h)
- [src/wasm/wasm-objects.tq](src/wasm/wasm-objects.tq)
- [src/wasm/wasm-serialization.cc](src/wasm/wasm-serialization.cc)
- [test/cctest/heap/test-concurrent-allocation.cc](test/cctest/heap/test-concurrent-allocation.cc)
- [test/cctest/wasm/test-wasm-import-wrapper-cache.cc](test/cctest/wasm/test-wasm-import-wrapper-cache.cc)
- [test/mjsunit/regress/wasm/regress-484499097.js](test/mjsunit/regress/wasm/regress-484499097.js)
- [test/mjsunit/regress/wasm/regress-488943662.js](test/mjsunit/regress/wasm/regress-488943662.js)
- [test/mjsunit/wasm/stack-switching.js](test/mjsunit/wasm/stack-switching.js)
- [test/mjsunit/wasm/wasm-to-js-i32-cond.js](test/mjsunit/wasm/wasm-to-js-i32-cond.js)
- [test/unittests/wasm/module-decoder-unittest.cc](test/unittests/wasm/module-decoder-unittest.cc)

</details>





## Purpose and Scope

This page provides an overview of V8's WebAssembly implementation, covering the core architecture, object model, compilation pipeline, runtime execution, SIMD optimizations, and the interpreter. WebAssembly in V8 is a first-class compilation target that runs alongside JavaScript with its own optimized execution path.

This page covers the subsystems at a high level. For detailed information on specific areas:

| Page | Title | Key Symbols |
|------|-------|-------------|
| Page 6.1 | [WebAssembly Object Model](#6.1) | `WasmModuleObject`, `WasmTrustedInstanceData`, `WasmDispatchTable` |
| Page 6.2 | [WebAssembly Compilation Pipeline](#6.2) | `NativeModule`, `WasmCode`, `CompilationStateImpl` |
| Page 6.2.1 | [Liftoff and Turboshaft Graph Building](#6.2.1) | `LiftoffCompiler`, `TurboshaftGraphBuildingInterface` |
| Page 6.2.2 | [Module Compiler and Caching](#6.2.2) | `WasmEngine`, `WasmCodeManager`, `WasmImportWrapperCache` |
| Page 6.2.3 | [Liftoff Assembler Backends](#6.2.3) | `LiftoffAssembler` per-architecture implementations |
| Page 6.3 | [WebAssembly SIMD](#6.3) | `WasmRevecReducer`, `PackNode`, `ShufflePackNode` |
| Page 6.4 | [WebAssembly Interpreter and Fuzzing](#6.4) | `WasmInterpreterRuntime`, fuzzing infrastructure |

Sources: [src/wasm/wasm-objects.h:1-100](), [src/wasm/wasm-engine.h:1-50]()

---

## Architecture Overview

V8's WebAssembly implementation consists of several major subsystems that work together to compile, instantiate, and execute WebAssembly modules. The architecture is designed to operate independently from JavaScript compilation while sharing common infrastructure.

### WebAssembly Component Map

**Key classes and their source files:**

| Class / Symbol | File | Role |
|----------------|------|------|
| `WasmEngine` | `src/wasm/wasm-engine.h` | Process-wide singleton managing all Wasm compilation [src/wasm/wasm-engine.h:51-100]() |
| `NativeModule` | `src/wasm/wasm-code-manager.h` | Compiled code for one module, shared across instances [src/wasm/wasm-code-manager.h:380-450]() |
| `WasmCode` | `src/wasm/wasm-code-manager.h` | A single compiled Wasm function or wrapper [src/wasm/wasm-code-manager.h:100-150]() |
| `WasmCodeManager` | `src/wasm/wasm-code-manager.h` | Manages executable memory for Wasm code [src/wasm/wasm-code-manager.h:544-600]() |
| `WasmModuleObject` | `src/wasm/wasm-objects.h` | JS-visible compiled module [src/wasm/wasm-objects.h:145-185]() |
| `WasmTrustedInstanceData` | `src/wasm/wasm-objects.h` | Trusted runtime state (memory, tables, globals) [src/wasm/wasm-objects.h:63]() |
| `WasmDispatchTable` | `src/wasm/wasm-objects.h` | Indirect call dispatch table [src/wasm/wasm-objects.h:59]() |
| `WasmImportWrapperCache` | `src/wasm/wasm-import-wrapper-cache.h` | Cache of compiled JS↔Wasm wrappers [src/wasm/wasm-import-wrapper-cache.h:20-50]() |
| `CompilationStateImpl` | `src/wasm/module-compiler.cc` | Per-`NativeModule` compilation progress tracker [src/wasm/module-compiler.cc:76]() |
| `CompilationUnitQueues` | `src/wasm/module-compiler.cc` | Work-stealing queues for background compilation [src/wasm/module-compiler.cc:102-132]() |

**Runtime support functions in `src/runtime/runtime-wasm.cc`:**

| Runtime Function | Trigger |
|-----------------|---------|
| `Runtime_WasmMemoryGrow` | `memory.grow` instruction [src/runtime/runtime-wasm.cc:146-164]() |
| `Runtime_TrapHandlerThrowWasmError` | Hardware trap signal from guard regions [src/runtime/runtime-wasm.cc:166-182]() |
| `Runtime_WasmJSToWasmObject` | Type checking JS values against Wasm types [src/runtime/runtime-wasm.cc:125-144]() |

**Component Relationships:**

Title: WebAssembly System Architecture
```mermaid
graph TB
    subgraph "API Layer"
        JSAPI["WebAssembly JS API<br/>(src/wasm/wasm-js.cc)"]
        CAPI["Wasm C API<br/>(src/wasm/c-api.cc)"]
    end

    subgraph "Engine and Compilation"
        ENGINE["WasmEngine<br/>(src/wasm/wasm-engine.h)"]
        COMPSTATE["CompilationStateImpl<br/>(src/wasm/module-compiler.cc)"]
        QUEUES["CompilationUnitQueues<br/>(src/wasm/module-compiler.cc)"]
        LIFTOFF["LiftoffCompiler<br/>(baseline tier)"]
        TURBOSHAFT["TurboshaftGraphBuildingInterface<br/>(optimizing tier)"]
        DRUMBRAKE["WasmInterpreterRuntime<br/>(src/wasm/interpreter/wasm-interpreter-runtime.h)"]
    end

    subgraph "Module Objects"
        MODULE["WasmModuleObject<br/>Line: 145"]
        NATIVE["NativeModule<br/>(src/wasm/wasm-code-manager.h)"]
        WCODE["WasmCode<br/>(executable)"]
    end

    subgraph "Instance Objects"
        TRUSTED["WasmTrustedInstanceData<br/>(src/wasm/wasm-objects.h)"]
        MEMORY["WasmMemoryObject"]
        TABLE["WasmTableObject"]
        DISPATCH["WasmDispatchTable"]
    end

    subgraph "Code Management"
        CODEMGR["WasmCodeManager<br/>(src/wasm/wasm-code-manager.h)"]
        IMPORTCACHE["WasmImportWrapperCache"]
    end

    JSAPI --> ENGINE
    CAPI --> ENGINE
    ENGINE --> COMPSTATE
    COMPSTATE --> QUEUES
    QUEUES --> LIFTOFF
    QUEUES --> TURBOSHAFT
    QUEUES --> DRUMBRAKE

    ENGINE --> MODULE
    MODULE --> NATIVE
    NATIVE --> WCODE
    LIFTOFF --> WCODE
    TURBOSHAFT --> WCODE
    WCODE --> CODEMGR

    MODULE --> TRUSTED
    TRUSTED --> MEMORY
    TRUSTED --> TABLE
    TABLE --> DISPATCH
    CODEMGR --> IMPORTCACHE
```

Sources: [src/wasm/wasm-engine.h:5-50](), [src/wasm/wasm-objects.h:58-206](), [src/wasm/wasm-code-manager.h:5-150](), [src/wasm/module-compiler.cc:79-102](), [src/runtime/runtime-wasm.cc:146-164]()

---

## Core Components

### WasmEngine

The `WasmEngine` is a process-global singleton that manages all WebAssembly compilation and execution across all isolates. It coordinates compilation jobs, manages native modules, and handles the cleanup of orphaned global handles during isolate shutdown [src/wasm/wasm-engine.cc:87-120]().

**Key Responsibilities:**
- Managing the lifetime of `NativeModule` instances [src/wasm/wasm-engine.cc:150-153]()
- Coordinating background compilation tasks via `CompilationStateImpl` [src/wasm/module-compiler.cc:76]()
- Providing code logging and profiling infrastructure via `LogCodesTask` [src/wasm/wasm-engine.cc:158-171]()

Sources: [src/wasm/wasm-engine.cc:5-153](), [src/wasm/wasm-engine.h:5-200]()

### NativeModule

A `NativeModule` represents the compiled code for a WebAssembly module. It is shared across all instances of the same module and contains the actual machine code generated by the compilers.

**Key Components:**
- Code space allocation and management via `DisjointAllocationPool` [src/wasm/wasm-code-manager.cc:87-140]()
- Metadata management for the module's functions [src/wasm/wasm-objects.cc:124-129]()
- Reference to the underlying `WasmModule` metadata [src/wasm/wasm-objects.cc:162]()

Sources: [src/wasm/wasm-code-manager.h:200-400](), [src/wasm/wasm-code-manager.cc:5-140](), [src/wasm/wasm-objects.cc:114-135]()

### WasmCode

`WasmCode` represents a single compiled WebAssembly function. It contains the machine code, metadata, and links to runtime information needed for execution.

**Key Attributes:**
- Metadata offsets for `constant_pool` [src/wasm/wasm-code-manager.cc:180-187]() and `handler_table` [src/wasm/wasm-code-manager.cc:189-191]()
- Integration with hardware trap handlers for OOB memory access [src/runtime/runtime-wasm.cc:178-180]()

Sources: [src/wasm/wasm-code-manager.h:100-300](), [src/wasm/wasm-code-manager.cc:180-280]()

---

## Object Model Overview

V8's WebAssembly object model consists of several key objects that represent different aspects of a WebAssembly module's lifecycle and runtime state.

### Primary Object Types

Title: Wasm Code Entity Space Mapping
```mermaid
graph TB
    subgraph "Heap Objects (src/wasm/wasm-objects.h)"
        MODULE["WasmModuleObject<br/>Line: 145"]
        TABLE["WasmTableObject<br/>Line: 194"]
        MEMORY["WasmMemoryObject<br/>Line: 206"]
    end
    
    subgraph "Trusted Objects (src/wasm/wasm-objects.h)"
        TRUSTED["WasmTrustedInstanceData<br/>Line: 63"]
        DISPATCH["WasmDispatchTable<br/>Line: 59"]
    end
    
    subgraph "C++ Management (src/wasm/wasm-code-manager.h)"
        NATIVE["NativeModule<br/>Line: 380"]
        WCODE["WasmCode<br/>Line: 100"]
    end
    
    MODULE -- "managed_native_module" --> NATIVE
    NATIVE -- "owns" --> WCODE
    TRUSTED -- "memory_object" --> MEMORY
    TRUSTED -- "dispatch_table" --> DISPATCH
    TABLE -- "uses" --> TRUSTED
```

Sources: [src/wasm/wasm-objects.h:58-206](), [src/wasm/wasm-objects.cc:114-135]()

### Key Object Relationships

| Object | Purpose | Location |
|--------|---------|----------|
| `WasmModuleObject` | Represents a compiled WebAssembly module [src/wasm/wasm-objects.h:145]() | JS Heap |
| `WasmTrustedInstanceData` | Trusted runtime state (memory, tables, globals) [src/wasm/wasm-objects.h:63]() | Trusted Heap |
| `WasmMemoryObject` | Linear memory wrapper [src/wasm/wasm-objects.h:206]() | JS Heap |
| `WasmTableObject` | Function reference table [src/wasm/wasm-objects.h:194]() | JS Heap |
| `WasmDispatchTable` | Optimized indirect call dispatch [src/wasm/wasm-objects.h:59]() | Trusted Heap |

For detailed information about these objects and their lifecycle, see [WebAssembly Object Model](#6.1).

Sources: [src/wasm/wasm-objects.h:1-400](), [src/wasm/wasm-objects.cc:5-300]()

---

## Compilation Pipeline Overview

WebAssembly modules in V8 go through a tiered compilation pipeline designed to balance fast startup with optimal runtime performance.

### Compilation Stages

V8 uses a tiered compilation strategy for WebAssembly, controlled by `CompileStrategy` [src/wasm/module-compiler.cc:62-74]() and `CompilationTier` [src/wasm/module-compiler.cc:97]() enums:

| Tier | Class | Strategy |
|------|-------|----------|
| Baseline | `LiftoffCompiler` | Fast single-pass code generation; functions start here |
| Optimizing | `TurboshaftGraphBuildingInterface` | Full IR-based optimizer; applied to hot functions |
| Interpreter | `WasmInterpreterRuntime` (DrumBrake) | JIT-less execution; enabled by `v8_flags.wasm_jitless` [src/runtime/runtime-wasm.cc:97]() |

For detailed information about compilation stages, see [WebAssembly Compilation Pipeline](#6.2). For architecture-specific Liftoff assembler backends, see [Liftoff Assembler Backends](#6.2.3).

Sources: [src/wasm/module-compiler.cc:62-102](), [src/runtime/runtime-wasm.cc:96-102](), [src/wasm/module-compiler.h:5-50]()

---

## JavaScript Integration

WebAssembly modules interact with JavaScript through a well-defined API surface implemented in `src/wasm/wasm-js.cc`.

### Import and Export Bridges

WebAssembly functions can call JavaScript and vice versa through wrapper functions:

**Exports (Wasm → JS):**
- `WasmExportedFunction`: JavaScript-callable wrapper around a Wasm function [src/wasm/wasm-objects.h:61]().
- Handled by `WasmModuleObject::ExtractUtf8StringFromModuleBytes` for name resolution [src/wasm/wasm-objects.cc:137-156]().

**Imports (JS → Wasm):**
- `ImportedFunctionEntry`: Manages entries for imported functions [src/wasm/wasm-objects.h:105]().
- Can be initialized as Wasm-to-Wasm [src/wasm/wasm-objects.h:111]() or Wasm-to-Wrapper [src/wasm/wasm-objects.h:123]().
- `WasmImportWrapperCache`: Caches compiled wrapper code [src/wasm/wasm-import-wrapper-cache.h:20]().

Sources: [src/wasm/wasm-objects.h:60-140](), [src/wasm/wasm-import-wrapper-cache.h:20-50](), [src/wasm/module-instantiate.cc:155-180]()

---

## Memory Management

### Linear Memory

WebAssembly linear memory is represented as a `WasmMemoryObject` [src/wasm/wasm-objects.h:206]().

**Growth Mechanism:**
- Handled by `Runtime_WasmMemoryGrow` [src/runtime/runtime-wasm.cc:146-164]().
- Calls `WasmMemoryObject::Grow` [src/runtime/runtime-wasm.cc:158]() to expand the backing store.

Sources: [src/runtime/runtime-wasm.cc:146-164](), [src/wasm/wasm-objects.h:206-210]()

### Code Space Management

Compiled WebAssembly code is managed by `WasmCodeManager` [src/wasm/wasm-code-manager.h:544]():
- `DisjointAllocationPool` [src/wasm/wasm-code-manager.cc:87-140]() maintains free regions for code allocation.
- Merges adjacent free regions to prevent fragmentation [src/wasm/wasm-code-manager.cc:97-112]().

Sources: [src/wasm/wasm-code-manager.cc:5-140](), [src/wasm/wasm-code-manager.h:540-600]()

---

## WebAssembly Interpreter (DrumBrake)

V8 includes an optional WebAssembly interpreter called **DrumBrake**, enabled via `V8_ENABLE_DRUMBRAKE` [src/wasm/wasm-objects.cc:48-51]().

DrumBrake executes Wasm bytecode directly without JIT compilation. It is used for platforms where JIT is restricted and for debugging.
- `WasmInterpreterThread::SetRuntimeLastWasmError` [src/runtime/runtime-wasm.cc:100]() tracks errors during jitless execution.
- Integrated into `WasmModuleObject` and `WasmTrustedInstanceData` for runtime support [src/wasm/wasm-objects.cc:48-51]().

For detailed information, see [WebAssembly Interpreter and Fuzzing](#6.4).

Sources: [src/wasm/wasm-objects.cc:48-51](), [src/runtime/runtime-wasm.cc:40-43](), [src/runtime/runtime-wasm.cc:96-102]()

---

## SIMD Support

V8 implements WebAssembly SIMD (128-bit) as part of the standard compilation pipeline. On x64 platforms with AVX2 support, V8 applies optimizations such as revectorization to widen 128-bit operations.

For detailed information about SIMD optimizations and the `wasm-revec-reducer`, see [WebAssembly SIMD](#6.3).

Sources: [src/wasm/wasm-engine.h:5-50]()

---

# Page: WebAssembly Object Model

# WebAssembly Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/js-to-wasm.tq](src/builtins/js-to-wasm.tq)
- [src/builtins/wasm-to-js.tq](src/builtins/wasm-to-js.tq)
- [src/builtins/wasm.tq](src/builtins/wasm.tq)
- [src/compiler/turboshaft/builtin-call-descriptors.h](src/compiler/turboshaft/builtin-call-descriptors.h)
- [src/compiler/turboshaft/late-load-elimination-reducer.cc](src/compiler/turboshaft/late-load-elimination-reducer.cc)
- [src/compiler/turboshaft/late-load-elimination-reducer.h](src/compiler/turboshaft/late-load-elimination-reducer.h)
- [src/compiler/turboshaft/wasm-gc-typed-optimization-reducer.cc](src/compiler/turboshaft/wasm-gc-typed-optimization-reducer.cc)
- [src/compiler/turboshaft/wasm-gc-typed-optimization-reducer.h](src/compiler/turboshaft/wasm-gc-typed-optimization-reducer.h)
- [src/compiler/turboshaft/wasm-load-elimination-reducer.h](src/compiler/turboshaft/wasm-load-elimination-reducer.h)
- [src/runtime/runtime-wasm.cc](src/runtime/runtime-wasm.cc)
- [src/runtime/runtime.h](src/runtime/runtime.h)
- [src/wasm/c-api.cc](src/wasm/c-api.cc)
- [src/wasm/canonical-types.cc](src/wasm/canonical-types.cc)
- [src/wasm/canonical-types.h](src/wasm/canonical-types.h)
- [src/wasm/module-decoder-impl.h](src/wasm/module-decoder-impl.h)
- [src/wasm/module-decoder.cc](src/wasm/module-decoder.cc)
- [src/wasm/module-decoder.h](src/wasm/module-decoder.h)
- [src/wasm/module-instantiate.cc](src/wasm/module-instantiate.cc)
- [src/wasm/struct-types.h](src/wasm/struct-types.h)
- [src/wasm/value-type.cc](src/wasm/value-type.cc)
- [src/wasm/value-type.h](src/wasm/value-type.h)
- [src/wasm/wasm-builtin-list.h](src/wasm/wasm-builtin-list.h)
- [src/wasm/wasm-constants.h](src/wasm/wasm-constants.h)
- [src/wasm/wasm-export-wrapper-cache.cc](src/wasm/wasm-export-wrapper-cache.cc)
- [src/wasm/wasm-export-wrapper-cache.h](src/wasm/wasm-export-wrapper-cache.h)
- [src/wasm/wasm-feature-flags.h](src/wasm/wasm-feature-flags.h)
- [src/wasm/wasm-features.h](src/wasm/wasm-features.h)
- [src/wasm/wasm-js.cc](src/wasm/wasm-js.cc)
- [src/wasm/wasm-module.cc](src/wasm/wasm-module.cc)
- [src/wasm/wasm-module.h](src/wasm/wasm-module.h)
- [src/wasm/wasm-objects-inl.h](src/wasm/wasm-objects-inl.h)
- [src/wasm/wasm-objects.cc](src/wasm/wasm-objects.cc)
- [src/wasm/wasm-objects.h](src/wasm/wasm-objects.h)
- [src/wasm/wasm-objects.tq](src/wasm/wasm-objects.tq)
- [src/wasm/wasm-subtyping.cc](src/wasm/wasm-subtyping.cc)
- [src/wasm/wasm-subtyping.h](src/wasm/wasm-subtyping.h)
- [test/mjsunit/regress/wasm/regress-435315689.js](test/mjsunit/regress/wasm/regress-435315689.js)
- [test/mjsunit/regress/wasm/regress-484499097.js](test/mjsunit/regress/wasm/regress-484499097.js)
- [test/mjsunit/wasm/wasm-to-js-i32-cond.js](test/mjsunit/wasm/wasm-to-js-i32-cond.js)
- [test/unittests/wasm/module-decoder-unittest.cc](test/unittests/wasm/module-decoder-unittest.cc)
- [test/unittests/wasm/subtyping-unittest.cc](test/unittests/wasm/subtyping-unittest.cc)

</details>



## Purpose and Scope

This document describes the object model used to represent WebAssembly modules, instances, and runtime entities within V8's heap. It covers the primary JavaScript-visible objects (`WasmModuleObject`, `WasmMemoryObject`, `WasmTableObject`) as well as internal trusted objects like `WasmTrustedInstanceData` and `WasmDispatchTable`. It details how module instantiation connects these objects, including import resolution and the integration of fast API calls.

## Object Hierarchy Overview

V8 represents WebAssembly entities using a hierarchy of heap objects that mirror the WebAssembly JavaScript API while maintaining internal trusted state for security and performance.

Title: WebAssembly Object Model Entity Map
```mermaid
graph TB
    subgraph "JavaScript-Visible Objects (Natural Language Space)"
        WasmModuleObject["WasmModuleObject"]
        WasmInstanceObject["WasmInstanceObject"]
        WasmMemoryObject["WasmMemoryObject"]
        WasmTableObject["WasmTableObject"]
        WasmGlobalObject["WasmGlobalObject"]
        WasmTagObject["WasmTagObject"]
    end
    
    subgraph "Trusted Objects (Code Entity Space - Sandbox Protected)"
        WasmTrustedInstanceData["WasmTrustedInstanceData"]
        WasmDispatchTable["WasmDispatchTable"]
        WasmDispatchTableForImports["WasmDispatchTableForImports"]
        WasmImportData["WasmImportData"]
    end
    
    subgraph "Function Representations (Code Entity Space)"
        WasmFuncRef["WasmFuncRef"]
        WasmInternalFunction["WasmInternalFunction"]
        WasmExportedFunctionData["WasmExportedFunctionData"]
        WasmJSFunctionData["WasmJSFunctionData"]
    end
    
    subgraph "Native Compiled Code (External)"
        NativeModule["wasm::NativeModule"]
        WasmCode["wasm::WasmCode"]
    end
    
    WasmModuleObject -->|"managed_native_module"| NativeModule
    WasmInstanceObject -->|"trusted_data"| WasmTrustedInstanceData
    WasmTableObject -->|"trusted_dispatch_table"| WasmDispatchTable
    WasmTrustedInstanceData -->|"dispatch_table_for_imports"| WasmDispatchTableForImports
    WasmTrustedInstanceData -->|"native_module"| NativeModule
    WasmFuncRef -->|"internal"| WasmInternalFunction
    NativeModule -->|"contains"| WasmCode
```

Sources: [src/wasm/wasm-objects.h:145-185](), [src/wasm/wasm-objects.h:194-271](), [src/wasm/wasm-objects.h:434-648](), [src/wasm/wasm-objects.h:771-838](), [src/wasm/wasm-objects.h:840-939]()

## Module and Instance Objects

### WasmModuleObject

`WasmModuleObject` represents a compiled WebAssembly module. It is the JavaScript-visible wrapper around a `wasm::NativeModule`, which contains the compiled machine code.

**Key Fields:**
- `managed_native_module`: A `Managed<wasm::NativeModule>` pointer to the shared module containing compiled code [src/wasm/wasm-objects.h:148-150]().
- `script`: The associated `Script` object for source mapping and debugging [src/wasm/wasm-objects.cc:133-133]().

The `NativeModule` is reference-counted and can be shared across multiple `Isolates`, enabling efficient memory usage when the same module is instantiated multiple times [src/wasm/wasm-objects.cc:114-129]().

Sources: [src/wasm/wasm-objects.h:145-185](), [src/wasm/wasm-objects.cc:114-135]()

### WasmTrustedInstanceData

`WasmTrustedInstanceData` is a `TrustedObject` (stored in the trusted heap space) that contains the runtime state of a WebAssembly instance [src/wasm/wasm-objects.h:434-435](). This separation from the JS-facing `WasmInstanceObject` is a key part of the V8 sandbox security model.

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `native_module` | `wasm::NativeModule*` | Raw pointer to the compiled code and metadata [src/wasm/wasm-objects-inl.h:188-192](). |
| `memory0_start` | `uint8_t*` | Cached pointer to the start of memory index 0 [src/wasm/wasm-objects.h:466-466](). |
| `dispatch_table0` | `WasmDispatchTable` | The primary dispatch table for indirect calls [src/wasm/wasm-objects.h:490-490](). |
| `dispatch_table_for_imports` | `WasmDispatchTableForImports` | Used for calls to imported functions [src/wasm/wasm-objects.h:493-493](). |
| `globals_start` | `uint8_t*` | Pointer to the untagged globals buffer [src/wasm/wasm-objects.h:472-472](). |

Sources: [src/wasm/wasm-objects.h:434-648](), [src/wasm/wasm-objects-inl.h:188-220]()

## Function Objects and Dispatch

### WasmInternalFunction and WasmFuncRef

V8 uses `WasmInternalFunction` to store the internal state required to call a Wasm function, while `WasmFuncRef` provides the JS-compatible reference [src/wasm/wasm-objects.h:771-838]().

- **`implicit_arg`**: This field stores either the `WasmTrustedInstanceData` (for internal Wasm functions) or a `WasmImportData` (for imports) [src/wasm/wasm-objects.h:99-105]().
- **`call_target`**: A `WasmCodePointer` representing the entry point of the function [src/wasm/wasm-objects.h:131-131]().

### WasmDispatchTable

The `WasmDispatchTable` handles indirect calls (`call_indirect`). It is an array of tuples containing the target address, the implicit argument, and the signature ID [src/wasm/wasm-objects.h:840-845]().

Title: WasmDispatchTable Entry Structure
```mermaid
graph LR
    Table["WasmDispatchTable"]
    Entry["Entry [Index]"]
    Target["target: WasmCodePointer"]
    Arg["implicit_arg: Tagged&lt;Object&gt;"]
    Sig["sig: uint32_t (Canonical ID)"]
    
    Table -->|"at(index)"| Entry
    Entry --> Target
    Entry --> Arg
    Entry --> Sig
```

Sources: [src/wasm/wasm-objects.h:840-939](), [src/wasm/wasm-objects.cc:1597-1620]()

## Memory and Table Objects

### WasmMemoryObject

`WasmMemoryObject` wraps a `JSArrayBuffer` and represents a `WebAssembly.Memory`. It tracks growth and manages the underlying `BackingStore` [src/wasm/wasm-objects.h:273-335]().
- **Growth**: `WasmMemoryObject::Grow` handles increasing the memory size and updating all instances that reference it [src/wasm/wasm-objects.cc:900-915]().
- **Runtime Access**: The `Runtime_WasmMemoryGrow` function bridges the Wasm-generated code to the C++ implementation [src/runtime/runtime-wasm.cc:146-164]().

### WasmTableObject

`WasmTableObject` represents a `WebAssembly.Table`. It maintains a `FixedArray` of entries for JS access and a `WasmDispatchTable` for optimized Wasm-internal indirect calls [src/wasm/wasm-objects.h:194-210]().

Sources: [src/wasm/wasm-objects.h:194-335](), [src/wasm/wasm-objects.cc:900-951]()

## Module Instantiation and Import Resolution

Instantiation involves resolving imports and wiring them into the `WasmTrustedInstanceData`.

### Import Resolution

Imports are resolved in `wasm::ResolveWasmImport`. V8 checks if the imported object is:
1.  **A Wasm Function**: If it's a `WasmExportedFunction`, the call is wired directly via `ImportedFunctionEntry::SetWasmToWasm` [src/wasm/wasm-objects.h:111-118]().
2.  **A Fast API Call**: V8 checks if the import can be optimized using the Fast API infrastructure [src/wasm/module-instantiate.cc:160-164]().
3.  **A Generic JS Function**: V8 creates a Wasm-to-JS wrapper via `ImportedFunctionEntry::SetWasmToWrapper` [src/wasm/wasm-objects.h:123-127]().

Title: Import Wiring Data Flow
```mermaid
graph TD
    JSImport["JSReceiver (Import)"]
    Resolve["wasm::ResolveWasmImport"]
    Entry["ImportedFunctionEntry"]
    
    JSImport --> Resolve
    Resolve -->|"is WasmExported"| EntryWasm["SetWasmToWasm"]
    Resolve -->|"is Fast API"| EntryFast["Fast API Call Linkage"]
    Resolve -->|"otherwise"| EntryWrapper["SetWasmToWrapper"]
    
    EntryWasm --> Entry
    EntryFast --> Entry
    EntryWrapper --> Entry
```

### Fast API Calls

V8 supports "Fast API calls" from Wasm to C++. This is enabled if the imported function has a compatible signature and metadata [src/wasm/module-instantiate.cc:141-158]().
- **Signature Matching**: `CompareWithNormalizedCType` ensures the C++ signature matches the Wasm signature [src/wasm/module-instantiate.cc:113-135]().
- **Support Check**: `IsFastCallSupportedSignature` validates that the argument types are supported by the Wasm-to-C++ bridge [src/wasm/module-instantiate.cc:141-157]().

Sources: [src/wasm/module-instantiate.cc:113-178](), [src/wasm/wasm-objects.h:95-141](), [src/wasm/wasm-objects.cc:1471-1510]()

## Type Canonicalization

WasmGC types are canonicalized globally using the `TypeCanonicalizer` [src/wasm/canonical-types.h:47-47]().
- **Isorecursive Types**: Identical recursive groups are mapped to the same `CanonicalTypeIndex` [src/wasm/canonical-types.h:38-46]().
- **Map Creation**: During instantiation, `CreateMapForType` creates the `Map` (hidden class) for Wasm structs and arrays, using the canonical RTTs [src/wasm/module-instantiate.cc:53-108]().

Sources: [src/wasm/canonical-types.h:25-87](), [src/wasm/module-instantiate.cc:53-108]()

---

# Page: WebAssembly Compilation Pipeline

# WebAssembly Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/compiler-specific.h](src/base/compiler-specific.h)
- [src/builtins/setup-builtins-internal.cc](src/builtins/setup-builtins-internal.cc)
- [src/codegen/arm64/constants-arm64.h](src/codegen/arm64/constants-arm64.h)
- [src/codegen/arm64/macro-assembler-arm64-inl.h](src/codegen/arm64/macro-assembler-arm64-inl.h)
- [src/common/code-memory-access-inl.h](src/common/code-memory-access-inl.h)
- [src/common/code-memory-access.cc](src/common/code-memory-access.cc)
- [src/common/code-memory-access.h](src/common/code-memory-access.h)
- [src/compiler/graph-zone-traits.h](src/compiler/graph-zone-traits.h)
- [src/compiler/node.cc](src/compiler/node.cc)
- [src/compiler/pipeline.cc](src/compiler/pipeline.cc)
- [src/compiler/pipeline.h](src/compiler/pipeline.h)
- [src/compiler/turbofan-graph.cc](src/compiler/turbofan-graph.cc)
- [src/compiler/turboshaft/phase.h](src/compiler/turboshaft/phase.h)
- [src/compiler/turboshaft/pipelines.cc](src/compiler/turboshaft/pipelines.cc)
- [src/compiler/turboshaft/pipelines.h](src/compiler/turboshaft/pipelines.h)
- [src/compiler/turboshaft/wasm-turboshaft-compiler.cc](src/compiler/turboshaft/wasm-turboshaft-compiler.cc)
- [src/compiler/turboshaft/wasm-turboshaft-compiler.h](src/compiler/turboshaft/wasm-turboshaft-compiler.h)
- [src/compiler/wasm-compiler.cc](src/compiler/wasm-compiler.cc)
- [src/compiler/wasm-compiler.h](src/compiler/wasm-compiler.h)
- [src/compiler/zone-stats.cc](src/compiler/zone-stats.cc)
- [src/compiler/zone-stats.h](src/compiler/zone-stats.h)
- [src/diagnostics/arm64/disasm-arm64.cc](src/diagnostics/arm64/disasm-arm64.cc)
- [src/execution/arm/simulator-arm.cc](src/execution/arm/simulator-arm.cc)
- [src/execution/arm/simulator-arm.h](src/execution/arm/simulator-arm.h)
- [src/execution/arm64/simulator-arm64.cc](src/execution/arm64/simulator-arm64.cc)
- [src/execution/arm64/simulator-arm64.h](src/execution/arm64/simulator-arm64.h)
- [src/execution/simulator.h](src/execution/simulator.h)
- [src/heap/cppgc/member-storage.cc](src/heap/cppgc/member-storage.cc)
- [src/logging/counters.cc](src/logging/counters.cc)
- [src/logging/runtime-call-stats.h](src/logging/runtime-call-stats.h)
- [src/objects/code.cc](src/objects/code.cc)
- [src/objects/instruction-stream-inl.h](src/objects/instruction-stream-inl.h)
- [src/wasm/DEPS](src/wasm/DEPS)
- [src/wasm/module-compiler.cc](src/wasm/module-compiler.cc)
- [src/wasm/module-compiler.h](src/wasm/module-compiler.h)
- [src/wasm/module-instantiate.h](src/wasm/module-instantiate.h)
- [src/wasm/names-provider.cc](src/wasm/names-provider.cc)
- [src/wasm/stacks.cc](src/wasm/stacks.cc)
- [src/wasm/stacks.h](src/wasm/stacks.h)
- [src/wasm/turboshaft-graph-interface.h](src/wasm/turboshaft-graph-interface.h)
- [src/wasm/wasm-code-manager.cc](src/wasm/wasm-code-manager.cc)
- [src/wasm/wasm-code-manager.h](src/wasm/wasm-code-manager.h)
- [src/wasm/wasm-engine.cc](src/wasm/wasm-engine.cc)
- [src/wasm/wasm-engine.h](src/wasm/wasm-engine.h)
- [src/wasm/wasm-import-wrapper-cache.cc](src/wasm/wasm-import-wrapper-cache.cc)
- [src/wasm/wasm-import-wrapper-cache.h](src/wasm/wasm-import-wrapper-cache.h)
- [src/wasm/wasm-serialization.cc](src/wasm/wasm-serialization.cc)
- [src/wasm/wrappers-inl.h](src/wasm/wrappers-inl.h)
- [src/wasm/wrappers.cc](src/wasm/wrappers.cc)
- [src/wasm/wrappers.h](src/wasm/wrappers.h)
- [test/cctest/heap/test-concurrent-allocation.cc](test/cctest/heap/test-concurrent-allocation.cc)
- [test/cctest/wasm/test-wasm-import-wrapper-cache.cc](test/cctest/wasm/test-wasm-import-wrapper-cache.cc)
- [test/common/wasm/wasm-run-utils.cc](test/common/wasm/wasm-run-utils.cc)
- [test/common/wasm/wasm-run-utils.h](test/common/wasm/wasm-run-utils.h)
- [test/mjsunit/regress/wasm/regress-488943662.js](test/mjsunit/regress/wasm/regress-488943662.js)
- [test/mjsunit/wasm/stack-switching.js](test/mjsunit/wasm/stack-switching.js)
- [test/unittests/assembler/disasm-arm64-unittest.cc](test/unittests/assembler/disasm-arm64-unittest.cc)

</details>



## Purpose and Scope

This document describes V8's WebAssembly compilation pipeline, covering the process from raw WebAssembly bytecode to executable machine code. It focuses on the compilation infrastructure, tiered compilation strategy (Liftoff and Turboshaft), and code management within the `NativeModule`.

For information about the WebAssembly object model and runtime representation, see [WebAssembly Object Model](#6.1). For details on Liftoff and Turboshaft graph building specifics, see [Liftoff and Turboshaft Graph Building](#6.2.1). For module compilation and code caching, see [Module Compiler and Caching](#6.2.2).

---

## High-Level Compilation Flow

WebAssembly compilation in V8 follows a tiered approach with two main compilation tiers:

1.  **Liftoff** - Fast baseline compiler for quick startup.
2.  **Turboshaft** - Optimizing compiler for peak performance.

The pipeline is coordinated by the `CompilationStateImpl` [src/wasm/module-compiler.cc:76-76](), which manages units across background tasks using work-stealing queues.

Title: WebAssembly Compilation Architecture
```mermaid
flowchart TD
    BYTES["WebAssembly Bytes"]
    VALIDATE["Module Validation<br/>(WasmFullDecoder)"]
    NATIVE["NativeModule Creation"]
    COMP_STATE["CompilationStateImpl"]
    
    LIFTOFF["Liftoff Compilation<br/>(Baseline Tier)"]
    TURBOSHAFT["Turboshaft Compilation<br/>(Top Tier)"]
    
    QUEUE["CompilationUnitQueues"]
    BG_TASKS["Background Compile Tasks"]
    
    WASM_CODE["WasmCode Objects"]
    PUBLISH["Publish to NativeModule"]
    JUMP_TABLE["Update Jump Tables"]
    
    BYTES --> VALIDATE
    VALIDATE --> NATIVE
    NATIVE --> COMP_STATE
    COMP_STATE --> QUEUE
    
    QUEUE --> BG_TASKS
    BG_TASKS --> LIFTOFF
    BG_TASKS --> TURBOSHAFT
    
    LIFTOFF --> WASM_CODE
    TURBOSHAFT --> WASM_CODE
    WASM_CODE --> PUBLISH
    PUBLISH --> JUMP_TABLE
    
    JUMP_TABLE --> EXEC["Executable Code"]
```

Sources: [src/wasm/module-compiler.cc:58-100](), [src/wasm/wasm-code-manager.cc:5-50](), [src/wasm/function-body-decoder-impl.h:174-175]()

---

## Module Compilation Lifecycle

### Compilation Entry Points

V8 provides several entry points for WebAssembly compilation, managed primarily through the `WasmEngine` [src/wasm/wasm-engine.cc:5-40]().

| Entry Point | Mode | Use Case |
| :--- | :--- | :--- |
| `SyncCompile` | Synchronous | Small modules, testing |
| `AsyncCompile` | Asynchronous | Standard web deployment |
| `StreamingCompile` | Streaming | Large modules, network delivery |
| `DeserializeNativeModule` | Cache loading | Code cache hits |

Sources: [src/wasm/module-compiler.cc:62-74](), [src/wasm/wasm-engine.h:56-60]()

### CompilationStateImpl Structure

The `CompilationStateImpl` class coordinates all compilation activity for a module, utilizing `CompilationUnitQueues` [src/wasm/module-compiler.cc:102-102]() to distribute work.

Title: Core Compilation State Entities
```mermaid
classDiagram
    class CompilationStateImpl {
        -native_module_ shared_ptr~NativeModule~
        -compilation_unit_queues_ CompilationUnitQueues
        -baseline_compile_job_ JobHandle
        -top_tier_compile_job_ JobHandle
        +InitializeCompilationUnits()
        +CommitCompilationUnits()
        +OnFinishedUnits()
    }
    
    class CompilationUnitQueues {
        -queues_ vector~QueueImpl~
        -num_units_ atomic~size_t~[2]
        +GetQueueForTask(task_id)
        +AddUnits(baseline, top_tier)
        +GetNextUnit(queue, tier)
    }
    
    class NativeModule {
        -module_ WasmModule*
        -code_table_ WasmCode*[]
        +GetCode(index)
        +PublishCode(code)
    }
    
    CompilationStateImpl --> CompilationUnitQueues
    CompilationStateImpl --> NativeModule
```

Sources: [src/wasm/module-compiler.cc:102-171](), [src/wasm/wasm-code-manager.h:500-550]()

---

## Tiered Compilation Strategy

### Compilation Tiers

V8 uses a two-tier compilation strategy. The `CompilationTier` [src/wasm/module-compiler.cc:97-97]() enum distinguishes between `kBaseline` and `kTopTier`.

| Tier | Compiler | Speed | Quality | When Used |
| :--- | :--- | :--- | :--- | :--- |
| **Baseline** | `LiftoffCompiler` | Fast (1-pass) | Low | Initial execution |
| **Top Tier** | `Turboshaft` | Slow (multi-pass) | High | Hot functions |

Title: Compilation Tier Transitions
```mermaid
stateDiagram-v2
    [*] --> Uncompiled
    
    Uncompiled --> LiftoffCompiling: Baseline job
    LiftoffCompiling --> LiftoffCompiled: Fast compilation
    
    LiftoffCompiled --> TurboshaftCompiling: Tier-up trigger
    TurboshaftCompiling --> TurboshaftCompiled: Optimizing compilation
    
    LiftoffCompiled --> [*]: Execute
    TurboshaftCompiled --> [*]: Execute (optimized)
    
    note right of LiftoffCompiling
        LiftoffCompiler
        Direct machine code emission
    end note
    
    note right of TurboshaftCompiling
        TurboshaftGraphBuildingInterface
        Multi-pass Reducer chain
    end note
```

Sources: [src/wasm/module-compiler.cc:97-101](), [src/wasm/baseline/liftoff-compiler.cc:43-100](), [src/wasm/turboshaft-graph-interface.cc:160-175]()

### Liftoff Baseline Compiler

Liftoff is designed for near-instantaneous code generation. It avoids intermediate representations and emits code directly via architecture-specific backends [src/wasm/baseline/liftoff-compiler.cc:27-28]().

**Key characteristics:**
*   Single-pass decoding and emission using `WasmFullDecoder` [src/wasm/function-body-decoder-impl.h:208-209]().
*   Uses `LiftoffAssembler` [src/wasm/baseline/liftoff-compiler.cc:45-45]() for machine code generation.
*   Maintains a simple stack-based `VarState` [src/wasm/baseline/liftoff-compiler.cc:45-48]().

Sources: [src/wasm/baseline/liftoff-compiler.cc:1-100](), [src/wasm/function-body-decoder-impl.h:74-106]()

### Turboshaft Optimizing Compiler

Turboshaft provides peak performance by building a sophisticated graph IR and applying various optimizations via a reducer chain [src/compiler/turboshaft/pipelines.cc:112-112]().

**Key characteristics:**
*   `TurboshaftGraphBuildingInterface` [src/wasm/turboshaft-graph-interface.h:16-16]() translates Wasm to Turboshaft IR.
*   Employs specialized reducers like `WasmLoweringReducer` [src/compiler/turboshaft/wasm-lowering-phase.h:16-16]() and `MachineLoweringReducer` [src/compiler/turboshaft/machine-lowering-reducer-inl.h:50-50]().
*   Supports advanced features like `WasmInJSInliningReducer` [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:41-41]().

Sources: [src/wasm/turboshaft-graph-interface.cc:156-205](), [src/compiler/turboshaft/operations.h:117-147]()

---

## Compilation Units and Queues

The `CompilationUnitQueues` [src/wasm/module-compiler.cc:102-102]() handles parallel work distribution. It supports work-stealing [src/wasm/module-compiler.cc:100-101]() to balance load across background threads.

Title: Compilation Work Distribution
```mermaid
flowchart TD
    subgraph "CompilationUnitQueues"
        TASK0["Task 0 Queue"]
        TASK1["Task 1 Queue"]
        TASKN["Task N Queue"]
        
        BIG["Big Units Queue"]
        PRIORITY["Top-Tier Priority"]
    end
    
    subgraph "Work Stealing"
        TASK0 -.->|"Steal from"| TASK1
        TASK1 -.->|"Steal from"| TASKN
        TASKN -.->|"Steal from"| TASK0
    end
    
    UNITS["New Units"] --> TASK0
    LARGE["Large Functions"] --> BIG
    HOT["Hot Functions"] --> PRIORITY
```

Sources: [src/wasm/module-compiler.cc:102-183](), [src/wasm/wasm-code-manager.h:32-40]()

---

## Code Management and NativeModule

### NativeModule and WasmCode

A `NativeModule` [src/wasm/wasm-code-manager.h:54-54]() is the container for all compiled code belonging to a single WebAssembly module. It manages `WasmCode` [src/wasm/wasm-code-manager.h:101-101]() objects, which encapsulate the executable instructions.

**WasmCode Kinds:**
*   `kWasmFunction`: Standard WebAssembly function.
*   `kWasmToJsWrapper`: Wrapper for calling JS from Wasm.
*   `kWasmToCapiWrapper`: Wrapper for calling C API from Wasm.
*   `kWasmStackEntryWrapper`: Wrapper for stack entry points.
*   `kJumpTable`: Infrastructure for indirect calls and tiering.

Sources: [src/wasm/wasm-code-manager.h:101-112](), [src/wasm/wasm-code-manager.cc:180-195]()

### Code Publishing

Publishing is the process of making compiled code available for execution. It involves:
1.  Allocating code space via `WasmCodeAllocator`.
2.  Updating the `code_table_` in the `NativeModule`.
3.  Patching the jump table to point to the new code [src/wasm/module-compiler.cc:27-27]().

Sources: [src/wasm/wasm-code-manager.cc:87-140](), [src/wasm/module-compiler.cc:188-200]()

---

## Code Caching and Serialization

V8 supports serializing the `NativeModule` to a byte stream to avoid recompilation in future sessions. This is handled by `WasmSerialization` [src/wasm/wasm-serialization.cc:41-41]().

**Serialization includes:**
*   The `WasmModule` metadata.
*   Instruction streams from `WasmCode` objects.
*   Relocation info and metadata required to reconstruct the module [src/wasm/wasm-serialization.cc:1-41]().

Sources: [src/wasm/wasm-serialization.cc:1-41](), [src/wasm/module-compiler.h:41-41]()

---

# Page: Liftoff and Turboshaft Graph Building

# Liftoff and Turboshaft Graph Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/js-inlining-heuristic.cc](src/compiler/js-inlining-heuristic.cc)
- [src/compiler/js-inlining-heuristic.h](src/compiler/js-inlining-heuristic.h)
- [src/compiler/js-inlining.cc](src/compiler/js-inlining.cc)
- [src/compiler/js-inlining.h](src/compiler/js-inlining.h)
- [src/compiler/pipeline-data-inl.h](src/compiler/pipeline-data-inl.h)
- [src/compiler/turboshaft/assembler.h](src/compiler/turboshaft/assembler.h)
- [src/compiler/turboshaft/graph-builder.cc](src/compiler/turboshaft/graph-builder.cc)
- [src/compiler/turboshaft/machine-lowering-reducer-inl.h](src/compiler/turboshaft/machine-lowering-reducer-inl.h)
- [src/compiler/turboshaft/operations.cc](src/compiler/turboshaft/operations.cc)
- [src/compiler/turboshaft/operations.h](src/compiler/turboshaft/operations.h)
- [src/compiler/turboshaft/wasm-assembler-helpers.h](src/compiler/turboshaft/wasm-assembler-helpers.h)
- [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h](src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h)
- [src/compiler/turboshaft/wasm-lowering-reducer.h](src/compiler/turboshaft/wasm-lowering-reducer.h)
- [src/wasm/baseline/liftoff-compiler.cc](src/wasm/baseline/liftoff-compiler.cc)
- [src/wasm/function-body-decoder-impl.h](src/wasm/function-body-decoder-impl.h)
- [src/wasm/turboshaft-graph-interface.cc](src/wasm/turboshaft-graph-interface.cc)
- [src/wasm/wasm-opcodes.h](src/wasm/wasm-opcodes.h)
- [test/common/wasm/wasm-macro-gen.h](test/common/wasm/wasm-macro-gen.h)
- [test/filecheck/filecheck.status](test/filecheck/filecheck.status)
- [test/filecheck/js-wasm-wrapper-inlining-eager-deopt.js](test/filecheck/js-wasm-wrapper-inlining-eager-deopt.js)
- [test/filecheck/js-wasm-wrapper-inlining-lazy-deopt.js](test/filecheck/js-wasm-wrapper-inlining-lazy-deopt.js)
- [test/filecheck/js-wasm-wrapper-inlining-type-combos.js](test/filecheck/js-wasm-wrapper-inlining-type-combos.js)
- [test/filecheck/wasm-in-js-inlining-turboshaft-stacktrace-api.js](test/filecheck/wasm-in-js-inlining-turboshaft-stacktrace-api.js)
- [test/filecheck/wasm-in-js-inlining-turboshaft.js](test/filecheck/wasm-in-js-inlining-turboshaft.js)
- [test/message/js-wasm-wrapper-inlining-turbolev-32.out](test/message/js-wasm-wrapper-inlining-turbolev-32.out)
- [test/message/js-wasm-wrapper-inlining-turbolev-64.out](test/message/js-wasm-wrapper-inlining-turbolev-64.out)
- [test/message/message.status](test/message/message.status)
- [test/message/wasm-inlining-into-js.out](test/message/wasm-inlining-into-js.out)
- [test/mjsunit/compiler/inlining-exponential.js](test/mjsunit/compiler/inlining-exponential.js)
- [test/mjsunit/compiler/regress-379519287.js](test/mjsunit/compiler/regress-379519287.js)
- [test/mjsunit/regress/wasm/regress-498709150.js](test/mjsunit/regress/wasm/regress-498709150.js)
- [test/mjsunit/wasm/shared-everything/atomic-instructions.js](test/mjsunit/wasm/shared-everything/atomic-instructions.js)
- [test/mjsunit/wasm/wasm-gc-inlining-stacktrace-api.js](test/mjsunit/wasm/wasm-gc-inlining-stacktrace-api.js)
- [test/mjsunit/wasm/wasm-gc-inlining.js](test/mjsunit/wasm/wasm-gc-inlining.js)
- [test/mjsunit/wasm/wasm-module-builder.js](test/mjsunit/wasm/wasm-module-builder.js)
- [test/unittests/wasm/function-body-decoder-unittest.cc](test/unittests/wasm/function-body-decoder-unittest.cc)

</details>



This page covers the two WebAssembly function-body compilers in V8: the **Liftoff** baseline compiler and the **TurboshaftGraphBuildingInterface** used by the optimizing compiler. Both integrate with the shared `WasmFullDecoder` framework that parses Wasm bytecode and drives code generation through interface callbacks.

For information about the overall module compilation pipeline and code management, see [WebAssembly Compilation Pipeline](). For the architecture-specific `LiftoffAssembler` backends, see [Liftoff Assembler Backends](). For Turboshaft's general compiler infrastructure, see [Turboshaft Optimizing Compiler]().

---

## WasmFullDecoder and the Interface Pattern

Both compilers share a common driver: `WasmFullDecoder`, defined in [src/wasm/function-body-decoder-impl.h:208-209](). This is a template class parameterized over a `ValidationTag` and an `Interface` type:

```cpp
WasmFullDecoder<ValidationTag, Interface>
```

The decoder reads Wasm binary bytecode sequentially, validates (or skips validation) based on the tag, and calls methods on the `Interface` instance for each construct encountered — constants, locals, control flow, memory ops, GC ops, and so on. The interface is not called in the sense of a virtual dispatch; the whole system is monomorphized at compile time for performance.

Each interface defines:
- `Value` — a stack value type carrying compiler state (e.g., `OpIndex` for Turboshaft [src/wasm/turboshaft-graph-interface.cc:175-187](), or `ValueBase` for Liftoff [src/wasm/baseline/liftoff-compiler.cc:175-185]()).
- `Control` — a control-flow frame type (e.g., holding merge blocks or cache states).
- `FullDecoder` — a `using` alias for the instantiated decoder type [src/wasm/turboshaft-graph-interface.cc:208-209]().
- Required callback methods: `StartFunction`, `NextInstruction`, `Block`, `Loop`, `If`, `BrOrRet`, `BinOp`, `UnOp`, `MemoryLoad`, `StructGet`, etc.

**Compiler instantiation diagram:**

```mermaid
classDiagram
    class "WasmFullDecoder" {
        <<template>>
        +ValidationTag
        +Interface
        +Decode()
        +control_at(depth)
        +stack_value(index)
    }
    class "LiftoffCompiler" {
        +ValidationTag = NoValidationTag
        +Value : ValueBase
        +Control : ControlBase
        +StartFunction()
        +Block()
        +Loop()
        +BinOp()
        +MemoryLoad()
    }
    class "TurboshaftGraphBuildingInterface" {
        +ValidationTag = NoValidationTag
        +Value : OpIndex
        +Control : TSBlock ptrs
        +StartFunction()
        +Block()
        +Loop()
        +BinOp()
        +MemoryLoad()
    }
    "WasmFullDecoder" --> "LiftoffCompiler" : "drives (Liftoff path)"
    "WasmFullDecoder" --> "TurboshaftGraphBuildingInterface" : "drives (Turboshaft path)"
```

Sources: [src/wasm/function-body-decoder-impl.h:208-209](), [src/wasm/baseline/liftoff-compiler.cc:175-185](), [src/wasm/turboshaft-graph-interface.cc:175-209]()

---

## Liftoff Compiler

`LiftoffCompiler` is the baseline compiler for WebAssembly. It is a fast, single-pass compiler that generates native code directly without building an intermediate graph. It is designed for minimal compile-time latency.

### Core Architecture

| Component | Description |
|---|---|
| `LiftoffAssembler` | Wraps an arch-specific assembler; manages the register cache and stack frame [src/wasm/baseline/liftoff-compiler.cc:45](). |
| `CacheState` | Tracks which values are in registers, on the stack, or are integer constants [src/wasm/baseline/liftoff-compiler.cc:54](). |
| `VarState` | Represents a single value: `kRegister`, `kIntConst`, or `kStack` [src/wasm/baseline/liftoff-compiler.cc:45-48](). |
| `Control` | Per-control-frame state: label, `ElseState`, `TryInfo`, cache state snapshot [src/wasm/baseline/liftoff-compiler.cc:175-185](). |
| `OutOfLineCode` | Records deferred traps, stack checks, and tier-up checks emitted after the main body [src/wasm/baseline/liftoff-compiler.cc:60](). |

**Liftoff control flow and state management:**

```mermaid
flowchart TD
    fd["WasmFullDecoder::Decode()"]
    si["LiftoffCompiler::NextInstruction()"]
    cs["LiftoffAssembler::CacheState"]
    vs["VarState(kRegister|kIntConst|kStack)"]
    lbl["MovableLabel (per Control)"]
    asm["LiftoffAssembler (arch-specific)"]

    fd --> si
    si --> asm
    asm --> cs
    cs --> vs
    si --> lbl
```

Sources: [src/wasm/baseline/liftoff-compiler.cc:45-61](), [src/wasm/baseline/liftoff-compiler.cc:144-166](), [src/wasm/baseline/liftoff-compiler.cc:175-185]()

### Tier-Up and Out-of-Line Code

Liftoff emits periodic tier-up checks at function entries and loop back-edges. These are implemented as `OutOfLineCode` entries that call `Builtin::kWasmTriggerTierUp`. Two cost constants control the check frequency:

- `kTierUpCostForCheck = 20` — cost of each check itself [src/wasm/baseline/liftoff-compiler.cc:132]().
- `kTierUpCostForFunctionEntry = 40` — cost of the function prologue [src/wasm/baseline/liftoff-compiler.cc:132]().

Stack-guard checks (for growable stacks) similarly emit `Builtin::kWasmStackGuard` or `Builtin::kWasmGrowableStackGuard` OOL code.

### Control Flow

Liftoff implements control flow by maintaining per-frame cache-state snapshots and labels:

- **Block**: creates a `MovableLabel` for the end of the block; at `PopControl`, merges the cache state [src/wasm/baseline/liftoff-compiler.cc:144-166]().
- **Loop**: emits a loop header label; at the back-edge, restores the snapshot from loop entry. Tier-up checks are inserted at loop headers.
- **If/Else**: saves `ElseState` at the `if`; at `Else`, restores the cache state and jumps to the merge point.
- **Try/Catch**: saves `TryInfo::catch_state`; exception landing pads are emitted as OOL code.

The `FreezeCacheState` RAII witness enforces that the cache state is not modified inside conditionally-executed code paths [src/wasm/baseline/liftoff-compiler.cc:54-61]().

---

## Turboshaft Graph Building Interface

`TurboshaftGraphBuildingInterface` translates Wasm bytecode into a Turboshaft IR graph by implementing the decoder interface and emitting Turboshaft operations through an `Assembler`.

### Assembler Configuration

The Turboshaft assembler used for Wasm graph building is instantiated with three reducers in its chain:

```cpp
using Assembler = compiler::turboshaft::Assembler<
    compiler::turboshaft::SelectLoweringReducer,
    compiler::turboshaft::DataViewLoweringReducer,
    compiler::turboshaft::VariableReducer>;
```

[src/wasm/turboshaft-graph-interface.cc:203-206]()

`VariableReducer` is important for SSA construction during graph building, particularly for loop phi insertion [src/compiler/turboshaft/operations.h:75-81]().

### Key Data Structures

| Field | Type | Purpose |
|---|---|---|
| `ssa_env_` | `ZoneVector<OpIndex>` | SSA values for locals; indexed by local slot. |
| `block_phis_` | `BlockPhis` | Tracks pending phi inputs for each block [src/wasm/turboshaft-graph-interface.cc:210](). |
| `instance_cache_` | `InstanceCache` | Caches frequently accessed `WasmTrustedInstanceData` fields [src/wasm/turboshaft-graph-interface.cc:211](). |
| `mode_` | `Mode` | Whether this is a root function or an inlined callee [src/wasm/turboshaft-graph-interface.cc:212-217](). |

### Compilation Modes

`TurboshaftGraphBuildingInterface` supports four modes for handling inlining:

| Mode | Description |
|---|---|
| `kRegular` | Top-level Wasm function; emits standard prologue and parameters. |
| `kInlinedUnhandled` | Inlined callee with no catch; exceptions propagate to caller. |
| `kInlinedWithCatch` | Inlined callee within a try-catch; exceptions go to a catch block. |
| `kInlinedTailCall` | Inlined tail call; no return block, jumps to caller's return. |

[src/wasm/turboshaft-graph-interface.cc:212-217]()

### SSA Environment and Phi Construction

The `ssa_env_` vector maps local variable indices to `OpIndex` values. When a local is written (`LocalSet`, `LocalTee`), the SSA environment is updated. When a block merge point is reached, phi nodes are constructed from all incoming edges.

Block phi management uses the `BlockPhis` inner class and `SetupControlFlowEdge` / `BindBlockAndGeneratePhis` helpers:

- **`NewBlockWithPhis`** — allocates a new Turboshaft block and registers it for phi insertion.
- **`SetupControlFlowEdge`** — records SSA env values and stack values as potential phi inputs when branching to a block.
- **`BindBlockAndGeneratePhis`** — when a block is finally bound, materializes the phis from all recorded inputs.

```mermaid
sequenceDiagram
    participant "WasmFullDecoder" as dec
    participant "TurboshaftGraphBuildingInterface" as iface
    participant "Assembler" as asm

    dec->>iface: "Block()"
    iface->>asm: "NewBlock() → merge_block"
    dec->>iface: "NextInstruction()"
    iface->>iface: "BrOrRet(depth)"
    iface->>asm: "Goto(merge_block)"
    dec->>iface: "PopControl()"
    iface->>asm: "Phi([inputs...])"
```

Sources: [src/wasm/turboshaft-graph-interface.cc:175-199](), [src/compiler/turboshaft/graph-builder.cc:120-140]()

### Loop Handling

Loops use `PendingLoopPhi` nodes as placeholders for backedge values, which are resolved when `PopControl` processes the loop:

1. `Loop()` is called: a loop header block is created; `PendingLoopPhi` operations are emitted for each assigned local and stack value [src/compiler/turboshaft/operations.h:82]().
2. On backedge: `BindBlockAndGeneratePhis` resolves the merge block values; a `Goto` to the loop header replaces each `PendingLoopPhi` with a proper `PhiOp` with two inputs (entry value and backedge value) [src/compiler/turboshaft/graph-builder.cc:126-140]().

---

## Wasm-Specific Operations in the Turboshaft IR

The Turboshaft IR has a dedicated set of Wasm operations, all defined in `TURBOSHAFT_WASM_OPERATION_LIST` in [src/compiler/turboshaft/operations.h:119-147](). These are high-level nodes emitted by `TurboshaftGraphBuildingInterface`.

| Operation | Purpose |
|---|---|
| `WasmStackCheck` | Stack/loop safety check (tier-up or grow stack) [src/compiler/turboshaft/operations.h:120](). |
| `GlobalGet` / `GlobalSet` | Access Wasm module globals via `WasmTrustedInstanceData` [src/compiler/turboshaft/operations.h:122-123](). |
| `Null` / `IsNull` / `AssertNotNull` | Null reference handling [src/compiler/turboshaft/operations.h:126-128](). |
| `RttCanon` | Canonical RTT (runtime type) lookup for GC type checks [src/compiler/turboshaft/operations.h:129](). |
| `WasmTypeCheck` / `WasmTypeCast` | GC subtype checks and casts [src/compiler/turboshaft/operations.h:130-131](). |
| `StructGet` / `StructSet` | WasmGC struct field access [src/compiler/turboshaft/operations.h:135-136](). |
| `ArrayGet` / `ArraySet` / `ArrayLength` | WasmGC array operations [src/compiler/turboshaft/operations.h:138-141](). |
| `WasmAllocateArray` / `WasmAllocateStruct` | GC object allocation [src/compiler/turboshaft/operations.h:142-143](). |

---

## WasmLoweringReducer

`WasmLoweringReducer` (defined in [src/compiler/turboshaft/wasm-lowering-reducer.h:27]()) is the Turboshaft reducer that converts Wasm-specific IR operations into machine-level operations.

Key lowerings:

- **`GlobalGet` / `GlobalSet`**: loads the global's offset from `WasmTrustedInstanceData`, then emits a `Load` or `Store` [src/compiler/turboshaft/wasm-lowering-reducer.h:31-40]().
- **`RootConstant`**: emits a load from the root register using `IsolateData::root_slot_offset` [src/compiler/turboshaft/wasm-lowering-reducer.h:42-47]().
- **`Null`**: reduces to `RootConstant(kWasmNull)` or `RootConstant(kNullValue)` [src/compiler/turboshaft/wasm-lowering-reducer.h:60-64]().
- **`AssertNotNull`**: emits an explicit null check via `TrapIf(IsNull(...))` or a trap-on-null memory load [src/compiler/turboshaft/wasm-lowering-reducer.h:72-99]().
- **`WasmTypeCheck` / `WasmTypeCast`**: complex lowerings walking the supertype chain or using RTT for instance checks [src/compiler/turboshaft/wasm-lowering-reducer.h:109-125]().

Sources: [src/compiler/turboshaft/wasm-lowering-reducer.h:27-125](), [src/compiler/turboshaft/machine-lowering-reducer-inl.h:50]()

---

## WasmInJSInliningReducer

`WasmInJSInliningReducer` (defined in [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:41]()) intercepts `Call` operations in JavaScript that target Wasm functions and replaces them with inlined Wasm body graphs.

It uses `TryInlineJSWasmCallWrapperAndBody` for full JS-to-Wasm wrapper inlining (currently implemented for the Turbolev frontend) [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:101-138]().

```mermaid
sequenceDiagram
    participant "JS Turboshaft Pipeline" as js
    participant "WasmInJSInliningReducer" as red
    participant "WasmFullDecoder" as dec

    js->>red: "REDUCE(Call) with js_wasm_call_parameters"
    red->>dec: "Decode Wasm function body"
    dec-->>red: "Wasm body Ops emitted into JS graph"
    red-->>js: "returns inlined result OpIndex"
```

Sources: [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:41-151](), [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:66-81]()

---

# Page: Module Compiler and Caching

# Module Compiler and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/platform/platform-posix.h](src/base/platform/platform-posix.h)
- [src/base/platform/platform-starboard.cc](src/base/platform/platform-starboard.cc)
- [src/builtins/setup-builtins-internal.cc](src/builtins/setup-builtins-internal.cc)
- [src/codegen/register-configuration.cc](src/codegen/register-configuration.cc)
- [src/common/code-memory-access-inl.h](src/common/code-memory-access-inl.h)
- [src/common/code-memory-access.cc](src/common/code-memory-access.cc)
- [src/common/code-memory-access.h](src/common/code-memory-access.h)
- [src/objects/code.cc](src/objects/code.cc)
- [src/objects/instruction-stream-inl.h](src/objects/instruction-stream-inl.h)
- [src/wasm/jump-table-assembler.cc](src/wasm/jump-table-assembler.cc)
- [src/wasm/jump-table-assembler.h](src/wasm/jump-table-assembler.h)
- [src/wasm/module-compiler.cc](src/wasm/module-compiler.cc)
- [src/wasm/module-compiler.h](src/wasm/module-compiler.h)
- [src/wasm/names-provider.cc](src/wasm/names-provider.cc)
- [src/wasm/wasm-code-manager.cc](src/wasm/wasm-code-manager.cc)
- [src/wasm/wasm-code-manager.h](src/wasm/wasm-code-manager.h)
- [src/wasm/wasm-engine.cc](src/wasm/wasm-engine.cc)
- [src/wasm/wasm-engine.h](src/wasm/wasm-engine.h)
- [src/wasm/wasm-import-wrapper-cache.cc](src/wasm/wasm-import-wrapper-cache.cc)
- [src/wasm/wasm-import-wrapper-cache.h](src/wasm/wasm-import-wrapper-cache.h)
- [src/wasm/wasm-serialization.cc](src/wasm/wasm-serialization.cc)
- [test/cctest/heap/test-concurrent-allocation.cc](test/cctest/heap/test-concurrent-allocation.cc)
- [test/cctest/test-icache.cc](test/cctest/test-icache.cc)
- [test/cctest/wasm/test-jump-table-assembler.cc](test/cctest/wasm/test-jump-table-assembler.cc)
- [test/cctest/wasm/test-wasm-import-wrapper-cache.cc](test/cctest/wasm/test-wasm-import-wrapper-cache.cc)
- [test/mjsunit/regress/wasm/regress-488943662.js](test/mjsunit/regress/wasm/regress-488943662.js)
- [test/mjsunit/wasm/stack-switching.js](test/mjsunit/wasm/stack-switching.js)

</details>



This document covers the WebAssembly compilation orchestration layer in V8: how modules are compiled from wire bytes to native code, how compilation is parallelized across background threads, how compiled modules are deduplicated and cached within a process, how import adapter functions are cached, and how compiled modules are serialized to disk for reuse across process lifetimes.

For the internals of the Liftoff baseline compiler and Turboshaft graph-building interface, see [6.2.1](). For architecture-specific Liftoff assembler backends, see [6.2.3](). For the JavaScript-facing WebAssembly object model (`WasmModuleObject`, `WasmInstanceObject`, etc.), see [6.1](). For the overall WebAssembly support overview, see [6]().

---

## System Overview

The following diagram maps the major components and their code entities:

**Diagram: Major components and their primary code entities**

```mermaid
graph TD
  A["WasmEngine\n(wasm-engine.h)"] --> B["NativeModuleCache\n(wasm-engine.h)"]
  A --> C["WasmImportWrapperCache\n(wasm-import-wrapper-cache.h)"]
  A --> D["WasmCodeManager\n(wasm-code-manager.h)\n[process-wide]"]
  A --> E["AsyncCompileJob\n(module-compiler.h)"]
  A --> F["CompileToNativeModule()\n(module-compiler.cc)"]
  F --> G["NativeModule\n(wasm-code-manager.h)"]
  E --> G
  G --> H["WasmCodeAllocator\n(wasm-code-manager.h)"]
  G --> I["CompilationStateImpl\n(module-compiler.cc)"]
  I --> J["CompilationUnitQueues\n(module-compiler.cc)"]
  G --> K["WasmCode\n(wasm-code-manager.h)"]
  L["NativeModuleSerializer\n(wasm-serialization.cc)"] --> G
```

Sources: [src/wasm/wasm-engine.h:164-420](), [src/wasm/module-compiler.h:52-280](), [src/wasm/wasm-code-manager.h:101-900](), [src/wasm/wasm-import-wrapper-cache.h:44-82](), [src/wasm/wasm-serialization.cc:338-400]()

---

## WasmEngine — The Main Entry Point

`WasmEngine` ([src/wasm/wasm-engine.h:164]()) is the process-wide singleton that provides all top-level WebAssembly operations. It is obtained via `GetWasmEngine()`.

| Method | Description |
|---|---|
| `SyncValidate` | Validates wire bytes without compilation [src/wasm/wasm-engine.cc:544-554]() |
| `SyncCompile` | Synchronous compile: decodes + compiles, blocks caller [src/wasm/wasm-engine.cc:587-630]() |
| `SyncCompileTranslatedAsmJs` | Synchronous compile for asm.js modules [src/wasm/wasm-engine.cc:556-574]() |
| `AsyncCompile` | Begins async compile; result delivered via `CompilationResultResolver` [src/wasm/wasm-engine.cc:632-645]() |
| `SyncInstantiate` | Synchronous instantiation of a compiled module [src/wasm/wasm-engine.cc:754-766]() |
| `AsyncInstantiate` | Async instantiation [src/wasm/wasm-engine.cc:768-780]() |
| `StartStreamingCompilation` | Returns a `StreamingDecoder` for incremental wire byte delivery [src/wasm/wasm-engine.cc:647-664]() |

`WasmEngine` holds:

- `native_module_cache_` — a `NativeModuleCache` instance for deduplication [src/wasm/wasm-engine.h:404]()
- `import_wrapper_cache_` — a `WasmImportWrapperCache` for import adapters [src/wasm/wasm-engine.h:410]()
- `native_modules_` — all live `NativeModule` instances and their associated isolates [src/wasm/wasm-engine.h:414]()
- `async_compile_jobs_` — all active `AsyncCompileJob` instances [src/wasm/wasm-engine.h:418]()

Sources: [src/wasm/wasm-engine.h:164-420](), [src/wasm/wasm-engine.cc:540-780]()

---

## Compilation Pipeline

There are two main compilation paths: synchronous and asynchronous.

**Diagram: Synchronous vs. Asynchronous compilation paths**

```mermaid
flowchart TD
  A["WasmEngine::SyncCompile()"] --> B["DecodeWasmModule()"]
  B --> C["CompileToNativeModule()\n(module-compiler.cc)"]
  C --> D["NativeModule created"]
  D --> E["CompilationStateImpl::InitCompileJob()"]
  E --> F["Background: baseline_compile_job_\n+ top_tier_compile_job_"]
  F --> G["WasmCode published\nto NativeModule"]

  H["WasmEngine::AsyncCompile()"] --> I["AsyncCompileJob created"]
  I --> J["Step: DecodeModule\n(background)"]
  J --> K["Step: PrepareNativeModule\n(background)"]
  K --> L{"NativeModuleCache hit?"}
  L -- "yes" --> M["Step: FinishCompilation\n(foreground)"]
  L -- "no" --> N["CompileToNativeModule()"]
  N --> M
  M --> O["resolver->OnCompilationSucceeded()"]
```

Sources: [src/wasm/wasm-engine.cc:587-750](), [src/wasm/module-compiler.h:110-280](), [src/wasm/module-compiler.cc:982-1200]()

### CompileToNativeModule

`CompileToNativeModule` ([src/wasm/module-compiler.cc:982-1088]()) is the central synchronous compilation function used by both `SyncCompile` and the async path's `PrepareNativeModule` step. It:

1. Allocates a `NativeModule` via `WasmCodeManager` [src/wasm/module-compiler.cc:1009-1014]()
2. Creates a `CompilationStateImpl` for the module [src/wasm/module-compiler.cc:1021-1022]()
3. Initializes compilation units based on per-function `CompileStrategy` [src/wasm/module-compiler.cc:1042-1050]()
4. Commits units to `CompilationUnitQueues` to trigger background work [src/wasm/module-compiler.cc:1052-1065]()
5. Waits for baseline compilation to finish before returning [src/wasm/module-compiler.cc:1082-1083]()

### AsyncCompileJob Steps

`AsyncCompileJob` ([src/wasm/module-compiler.h:110-280]()) decomposes compilation into sequential steps:

| Step class | Thread | Action |
|---|---|---|
| `DecodeModule` | Background | Decodes wire bytes into a `WasmModule` [src/wasm/module-compiler.cc:1785-1815]() |
| `PrepareNativeModule` | Background | Checks cache; allocates `NativeModule`; starts background compilation [src/wasm/module-compiler.cc:1830-1890]() |
| `FinishCompilation` | Foreground | Finalizes `WasmModuleObject`; resolves promise [src/wasm/module-compiler.cc:1940-1970]() |
| `Fail` | Foreground | Rejects promise with error [src/wasm/module-compiler.cc:1975-1995]() |

### Compilation Strategies and Tiers

Each function in a module has a `CompileStrategy` ([src/wasm/module-compiler.cc:62-74]()):

| Strategy | Meaning |
|---|---|
| `kLazy` | Compile on first use [src/wasm/module-compiler.cc:63-68]() |
| `kEager` (default) | Compile before execution [src/wasm/module-compiler.cc:69-71]() |

There are two compilation tiers:

| Tier | Compiler | `CompilationTier` value |
|---|---|---|
| Baseline | Liftoff | `kBaseline` [src/wasm/module-compiler.cc:97]() |
| Top tier | Turbofan/Turboshaft | `kTopTier` [src/wasm/module-compiler.cc:97]() |

Sources: [src/wasm/module-compiler.cc:62-97](), [src/wasm/module-compiler.h:52-96]()

---

## CompilationStateImpl and Compilation Unit Queues

`CompilationStateImpl` ([src/wasm/module-compiler.cc:562-826]()) is the implementation behind the `CompilationState` interface. It owns all compilation progress for a single `NativeModule`.

**Key fields:**

| Field | Type | Role |
|---|---|---|
| `compilation_progress_` | `OwnedVector<uint8_t>` | Per-function byte encoding required/reached tiers [src/wasm/module-compiler.cc:821]() |
| `compilation_unit_queues_` | `CompilationUnitQueues` | Work-stealing queue set [src/wasm/module-compiler.cc:814]() |
| `baseline_compile_job_` | `unique_ptr<JobHandle>` | Platform job for baseline tier [src/wasm/module-compiler.cc:817]() |
| `top_tier_compile_job_` | `unique_ptr<JobHandle>` | Platform job for top tier [src/wasm/module-compiler.cc:818]() |

### CompilationUnitQueues

`CompilationUnitQueues` ([src/wasm/module-compiler.cc:102-548]()) is a set of work-stealing per-task queues. Each background compile task owns one `QueueImpl` and steals from others when its queue is empty.

**Diagram: CompilationUnitQueues data structures**

```mermaid
graph TD
  CUQ["CompilationUnitQueues"] --> QI0["QueueImpl[0]\n(mutex, units[kBaseline], units[kTopTier],\ntop_tier_priority_units)"]
  CUQ --> QI1["QueueImpl[1]"]
  CUQ --> QIN["QueueImpl[N]"]
  CUQ --> BUQ["BigUnitsQueue\n(priority_queue<BigUnit>,\nhas_units[kNumTiers])"]
  CUQ --> TTC["top_tier_compiled_[]\n(atomic<bool> per declared func)"]
  CUQ --> NU["num_units_[kNumTiers]\n(atomic<size_t>)"]
```

Key behaviors:
- **Large functions** (body > `kBigUnitsLimit` = 4096 bytes) go into `BigUnitsQueue`, a max-heap ordered by function size [src/wasm/module-compiler.cc:362-378]().
- **`top_tier_compiled_[]`** tracks whether top-tier compilation has been dispatched per function [src/wasm/module-compiler.cc:123]().
- **`publish_limit`** controls how often background threads publish completed code to avoid contention [src/wasm/module-compiler.cc:160-168]().

Sources: [src/wasm/module-compiler.cc:102-548]()

---

## NativeModule and WasmCode

### NativeModule

`NativeModule` ([src/wasm/wasm-code-manager.h]()) is the per-module container for all compiled code. It owns the jump table, a `WasmCode*` table per declared function, and the `CompilationState`.

`WasmCodeAllocator` ([src/wasm/wasm-code-manager.cc:652-671]()) maintains a `DisjointAllocationPool` of free virtual memory regions. `DisjointAllocationPool` ([src/wasm/wasm-code-manager.cc:87-178]()) manages non-overlapping memory regions.

### WasmCode

`WasmCode` ([src/wasm/wasm-code-manager.h:101-540]()) represents a single compiled function or stub. It is kept at ≤ 128 bytes [src/wasm/wasm-code-manager.cc:84]().

**Diagram: WasmCode memory layout (conceptual)**

```mermaid
graph LR
  WC["WasmCode"] --> INS["instructions_\n(uint8_t*, machine code)"]
  WC --> MD["meta_data_\n(unique_ptr<uint8_t[]>)"]
  MD --> PI["protected_instructions_data\n[protected_instructions_size_]"]
  MD --> RI["reloc_info\n[reloc_info_size_]"]
  MD --> SP["source_positions\n[source_positions_size_]"]
  WC --> FL["flags_\n(Kind | ExecutionTier | ForDebugging)"]
  WC --> RC["ref_count_bitfield_\n(count + kIsDyingMask)"]
```

**`WasmCode::Kind` values ([src/wasm/wasm-code-manager.h:103-112]()):**
- `kWasmFunction`: Regular Wasm function body
- `kWasmToCapiWrapper`: Wasm → C API call adapter
- `kWasmToJsWrapper`: Wasm → JavaScript call adapter
- `kWasmStackEntryWrapper`: Wrapper for stack entry [src/wasm/wasm-code-manager.h:107]()
- `kInterpreterEntry`: Interpreter entry point (if `V8_ENABLE_DRUMBRAKE` is enabled) [src/wasm/wasm-code-manager.h:108-110]()
- `kJumpTable`: Jump table slot

Sources: [src/wasm/wasm-code-manager.h:101-540](), [src/wasm/wasm-code-manager.cc:84-178]()

---

## NativeModuleCache

`NativeModuleCache` ([src/wasm/wasm-engine.h:75-160]()) deduplicates compiled modules within a process. It is keyed on `(prefix_hash, CompileTimeImports, wire_bytes)`.

**Diagram: NativeModuleCache lookup and insertion flow**

```mermaid
flowchart TD
  A["MaybeGetNativeModule(wire_bytes, compile_imports)"] --> B["Compute PrefixHash(wire_bytes)"]
  B --> C{"Key in map_?"}
  C -- "no" --> D["Insert nullopt\n(signals 'in progress')"]
  D --> E["Return nullptr\n(caller compiles)"]
  C -- "yes, nullopt" --> F["cache_cv_.Wait()\n(another thread compiling)"]
  F --> C
  C -- "yes, weak_ptr" --> G{"weak_ptr.lock()?"}
  G -- "alive" --> H["Return shared_ptr\n(cache hit)"]
  G -- "expired" --> F
```

`PrefixHash` ([src/wasm/wasm-engine.cc:413-432]()) hashes module sections up to the code section header to avoid streaming compilation of cached modules.

Sources: [src/wasm/wasm-engine.h:75-160](), [src/wasm/wasm-engine.cc:296-432]()

---

## WasmImportWrapperCache

`WasmImportWrapperCache` ([src/wasm/wasm-import-wrapper-cache.h:44-82]()) caches compiled adapter functions that bridge Wasm call conventions to JavaScript or C API conventions.

`WasmImportWrapperCache::Get` ([src/wasm/wasm-import-wrapper-cache.cc:62-93]()):
1. Checks `entry_map_` for an existing `WasmWrapperHandle`.
2. Checks if the wrapper can be served by a builtin via `BuiltinForWrapper` [src/wasm/wasm-import-wrapper-cache.cc:47-60]().
3. If no builtin applies, calls `CompileWrapper` [src/wasm/wasm-import-wrapper-cache.cc:124-152]().
4. Registers the result in `entry_map_` as a `weak_ptr<WasmWrapperHandle>`.

`WasmWrapperHandle` ([src/wasm/wasm-import-wrapper-cache.cc:23-45]()) manages a `WasmCodePointerTable` entry for CFI validation.

Sources: [src/wasm/wasm-import-wrapper-cache.h:44-82](), [src/wasm/wasm-import-wrapper-cache.cc:23-152]()

---

## WasmSerialization

Module serialization allows a compiled `NativeModule` to be persisted and later deserialized.

### Serialization Format

`NativeModuleSerializer` ([src/wasm/wasm-serialization.cc:338-365]()) writes:
1. **Header**: Magic number, V8 version hash, CPU features, flag hash, and enabled features [src/wasm/wasm-serialization.cc:137-150]().
2. **Code table**: One entry per declared function with a kind byte (`kLazyFunction`, `kEagerFunction`, `kTurboFanFunction`) [src/wasm/wasm-serialization.cc:29-31]().
3. **Function Data**: Instruction bytes, relocation info, and metadata (safepoints, handlers, etc.) [src/wasm/wasm-serialization.cc:338-400]().

External references in relocation info are replaced with integer tags from an `ExternalReferenceList` to ensure portability across process restarts [src/wasm/wasm-serialization.cc:271-331]().

Sources: [src/wasm/wasm-serialization.cc:29-150](), [src/wasm/wasm-serialization.cc:271-400]()

---

## JumpTableAssembler

`JumpTableAssembler` ([src/wasm/jump-table-assembler.h]()) is used to generate and patch jump tables for redirection of indirect calls and lazy compilation.

- `GenerateLazyCompileTable`: Emits slots that push a function index and jump to the `wasm_compile_lazy` target [src/wasm/jump-table-assembler.cc:15-31]().
- `EmitJumpSlot`: Emits an atomic near-jump displacement [src/wasm/jump-table-assembler.cc:116-140]().
- `PatchFarJumpSlot`: Atomically updates a 64-bit target address in a far-jump slot [src/wasm/jump-table-assembler.cc:154-163]().

Sources: [src/wasm/jump-table-assembler.cc:15-163]()

---

# Page: Liftoff Assembler Backends

# Liftoff Assembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/riscv/builtins-riscv.cc](src/builtins/riscv/builtins-riscv.cc)
- [src/codegen/riscv/macro-assembler-riscv.cc](src/codegen/riscv/macro-assembler-riscv.cc)
- [src/codegen/riscv/macro-assembler-riscv.h](src/codegen/riscv/macro-assembler-riscv.h)
- [src/codegen/riscv/register-riscv.h](src/codegen/riscv/register-riscv.h)
- [src/compiler/backend/ppc/code-generator-ppc.cc](src/compiler/backend/ppc/code-generator-ppc.cc)
- [src/compiler/backend/ppc/instruction-codes-ppc.h](src/compiler/backend/ppc/instruction-codes-ppc.h)
- [src/compiler/backend/ppc/instruction-scheduler-ppc.cc](src/compiler/backend/ppc/instruction-scheduler-ppc.cc)
- [src/compiler/backend/ppc/instruction-selector-ppc.cc](src/compiler/backend/ppc/instruction-selector-ppc.cc)
- [src/compiler/backend/riscv/code-generator-riscv.cc](src/compiler/backend/riscv/code-generator-riscv.cc)
- [src/compiler/backend/riscv/instruction-codes-riscv.h](src/compiler/backend/riscv/instruction-codes-riscv.h)
- [src/compiler/backend/riscv/instruction-scheduler-riscv.cc](src/compiler/backend/riscv/instruction-scheduler-riscv.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv.h](src/compiler/backend/riscv/instruction-selector-riscv.h)
- [src/compiler/backend/riscv/instruction-selector-riscv32.cc](src/compiler/backend/riscv/instruction-selector-riscv32.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv64.cc](src/compiler/backend/riscv/instruction-selector-riscv64.cc)
- [src/compiler/backend/riscv/register-constraints-riscv.h](src/compiler/backend/riscv/register-constraints-riscv.h)
- [src/compiler/backend/s390/code-generator-s390.cc](src/compiler/backend/s390/code-generator-s390.cc)
- [src/compiler/backend/s390/instruction-selector-s390.cc](src/compiler/backend/s390/instruction-selector-s390.cc)
- [src/maglev/riscv/maglev-assembler-riscv.cc](src/maglev/riscv/maglev-assembler-riscv.cc)
- [src/wasm/baseline/arm/liftoff-assembler-arm-inl.h](src/wasm/baseline/arm/liftoff-assembler-arm-inl.h)
- [src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h](src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h)
- [src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h](src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h)
- [src/wasm/baseline/liftoff-assembler.h](src/wasm/baseline/liftoff-assembler.h)
- [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h](src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h)
- [src/wasm/baseline/s390/liftoff-assembler-s390-inl.h](src/wasm/baseline/s390/liftoff-assembler-s390-inl.h)
- [src/wasm/baseline/x64/liftoff-assembler-x64-inl.h](src/wasm/baseline/x64/liftoff-assembler-x64-inl.h)
- [test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc](test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc)
- [test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc](test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc)

</details>



## Purpose and Scope

This page documents the architecture-specific inline implementations that back the `LiftoffAssembler` class, V8's single-pass WebAssembly baseline compiler. Each backend provides concrete implementations of frame setup, memory loads and stores, atomic operations, SIMD instructions, tagged pointer handling, and tier-up check emission.

For the Liftoff compiler front-end and its integration with the Wasm bytecode decoder, see [6.2.1](). For the overall Wasm compilation pipeline and code caching, see [6.2.2](). For general MacroAssembler architecture, see [4.2]().

---

## Architecture Overview

`LiftoffAssembler` is declared in `src/wasm/baseline/liftoff-assembler.h` [src/wasm/baseline/liftoff-assembler.h:42-45]() and extends the platform `MacroAssembler`. Per-architecture behavior is not resolved via virtual dispatch. Instead, each backend supplies a platform-specific `*-inl.h` header file that is included into the `LiftoffAssembler` translation unit at compile time.

### Supported Backends

| Architecture | Backend File |
|---|---|
| x64 | `src/wasm/baseline/x64/liftoff-assembler-x64-inl.h` |
| ARM64 | `src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h` |
| ARM (32-bit) | `src/wasm/baseline/arm/liftoff-assembler-arm-inl.h` |
| IA32 | `src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h` |
| RISC-V 64 | `src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h` |
| RISC-V 32 | `src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h` |
| RISC-V shared | `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h` |
| PPC64 | `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h` |
| S390X | `src/wasm/baseline/s390/liftoff-assembler-s390-inl.h` |
| LoongArch64 | `src/wasm/baseline/loong64/liftoff-assembler-loong64-inl.h` |
| MIPS64 | `src/wasm/baseline/mips64/liftoff-assembler-mips64-inl.h` |

The RISC-V port is split across two levels: `liftoff-assembler-riscv-inl.h` holds operations shared between RV32 and RV64 (frame setup, tier-up check, tail calls), while the word-size-specific files provide memory loads, stores, and arithmetic.

---

**Diagram: Backend file structure**

```mermaid
graph TD
  LA["LiftoffAssembler\n(liftoff-assembler.h)"]
  MA["MacroAssembler (per-arch)"]
  LA -->|"extends"| MA

  LA -->|"#include x64"| X64["liftoff-assembler-x64-inl.h"]
  LA -->|"#include arm64"| ARM64["liftoff-assembler-arm64-inl.h"]
  LA -->|"#include arm"| ARM["liftoff-assembler-arm-inl.h"]
  LA -->|"#include ia32"| IA32["liftoff-assembler-ia32-inl.h"]
  LA -->|"#include ppc"| PPC["liftoff-assembler-ppc-inl.h"]
  LA -->|"#include s390"| S390["liftoff-assembler-s390-inl.h"]
  LA -->|"#include loong64"| LA64["liftoff-assembler-loong64-inl.h"]
  LA -->|"#include mips64"| MIPS["liftoff-assembler-mips64-inl.h"]
  LA -->|"#include riscv64"| RV64["liftoff-assembler-riscv64-inl.h"]
  LA -->|"#include riscv32"| RV32["liftoff-assembler-riscv32-inl.h"]
```

Sources: `src/wasm/baseline/liftoff-assembler.h`

---

## Wasm Liftoff Stack Frame Layout

All backends build a frame that follows a common structure. Frame constants are defined in `WasmLiftoffFrameConstants`. `GetStackSlot(offset)` returns a `MemOperand` for `fp - offset` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:85-87]().

**Diagram: Wasm Liftoff stack frame (representative layout)**

```mermaid
graph TD
  HIGH["(high memory / caller)"]
  PN["parameter n (above fp)"]
  PDOTS["..."]
  P0["parameter 0"]
  RADDR["result address or parameter 0"]
  RA["return address (ra / lr)"]
  PREVFP["previous frame pointer (fp)"]
  FP_MARK["<--- frame pointer fp"]
  MARKER["StackFrame::WASM marker"]
  INSTANCE["WasmTrustedInstanceData ptr (kInstanceDataOffset)"]
  FBVEC["feedback vector"]
  SEP["--- spill slots grow downward ---"]
  SLOT0["slot 0"]
  SLOT1["slot 1"]
  SLOTDOTS["..."]
  SP_MARK["<--- stack pointer sp"]

  HIGH --> PN --> PDOTS --> P0 --> RADDR --> RA --> PREVFP --> FP_MARK --> MARKER --> INSTANCE --> FBVEC --> SEP --> SLOT0 --> SLOT1 --> SLOTDOTS --> SP_MARK
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:22-48`, `src/wasm/baseline/liftoff-assembler.h:42-50`

---

## Key Operations

### Frame Setup: Two-Phase Pattern

Frame allocation uses a placeholder-and-patch approach because the total spill slot count is unknown when the function prologue is emitted.

**Phase 1 — `PrepareStackFrame()`:** Emits a fixed-size placeholder instruction and returns its code-buffer offset [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:139-143](). On PPC, this emits an `addi(sp, sp, 0)`. For RISC-V, it emits `addi(sp, sp, 0)` and `nop()` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:34-35]().

**Phase 2 — `PatchPrepareStackFrame(int offset, ...)`:** Called after the full function body is compiled. Overwrites the placeholder with the actual frame-size decrement [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:189-200](). For RISC-V, if the frame size is less than 4KB, it patches with `AddWord(sp, sp, Operand(-frame_size))` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:170-171](). If larger, it generates out-of-line code for an extended stack check [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:175-180]().

**`CallFrameSetupStub(int declared_function_index)`** is called to push the common frame and set up interpreter metadata. It calls `Builtin::kWasmLiftoffFrameSetup` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:145-161]().

**Diagram: Natural Language Space to Code Entity Space (Frame Lifecycle)**

```mermaid
graph LR
    subgraph "Logic Flow"
    P1["Prologue Emission"] --> P2["Function Body Compilation"]
    P2 --> P3["Epilogue/Finalization"]
    end

    subgraph "Code Entities"
    P1 --- Prep["LiftoffAssembler::PrepareStackFrame()"]
    P2 --- Body["LiftoffCompiler::ProcessInstructions()"]
    P3 --- Patch["LiftoffAssembler::PatchPrepareStackFrame()"]
    Prep --- Instr1PPC["addi sp, sp, 0 (PPC)"]
    Prep --- Instr1RISCV["addi sp, sp, 0; nop (RISC-V)"]
    Patch --- Instr2PPC["addi sp, sp, -frame_size (PPC)"]
    Patch --- Instr2RISCV["AddWord sp, sp, -frame_size (RISC-V)"]
    end
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`, `src/wasm/baseline/liftoff-compiler.cc`

---

### Memory Loads and Stores

**`GetMemOp()`** constructs the platform `MemOperand` for a Wasm memory access.

```cpp
inline MemOperand GetMemOp(LiftoffAssembler* assm, Register addr,
                           Register offset, uintptr_t offset_imm,
                           Register scratch, bool i64_offset = false,
                           unsigned shift_amount = 0)
```

Key behaviors in PPC [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:55-83]():
- If `offset` is valid and not `i64_offset`, it extracts bits [0:31] without sign extension [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:65-66]().
- It calculates a scaled address using `ShiftLeftU64` if `shift_amount != 0` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:69-69]().
- Large `offset_imm` values that don't fit in 31 bits are loaded into a scratch register [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:79-81]().

For RISC-V 64, `GetMemOp` handles `i64_offset` by extracting bits [0:31] without sign extension if `i64_offset` is false [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:54-56](). It uses `CalcScaledAddress` for shifted offsets and `li` for large immediate offsets [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:58-72]().

**`Load()`** and **`Store()`** are inline helper functions that dispatch to the appropriate `MacroAssembler` load/store instructions based on `ValueKind` [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:75-136](). For SIMD128 (`kS128`), RISC-V uses vector load/store instructions (`vl`, `vs`) after setting the vector unit's element width (`VU.SetSimd128(E8)`) [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:93-98]().

**`StoreToMemory()`** dispatches based on the source state (constant, register, or stack) [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:93-135](), [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:168-230](). It handles different value kinds including `kI32`, `kI64`, `kF32`, `kF64`, and `kS128`.

**Diagram: Memory Access Code Mapping**

```mermaid
graph TD
    subgraph "Wasm Operation"
    WLoad["i32.load offset=100"]
    end

    subgraph "Liftoff Backend (PPC)"
    GMO_PPC["liftoff::GetMemOp() (PPC)"]
    L_PPC["liftoff::Load() (PPC)"]
    LW_PPC["MacroAssembler::LoadU32() (PPC)"]
    end

    subgraph "Liftoff Backend (RISC-V)"
    GMO_RISCV["liftoff::GetMemOp() (RISC-V)"]
    L_RISCV["liftoff::Load() (RISC-V)"]
    LW_RISCV["MacroAssembler::Lw() (RISC-V)"]
    end

    WLoad --> GMO_PPC
    GMO_PPC -->|"returns MemOperand(addr, 100)"| L_PPC
    L_PPC --> LW_PPC

    WLoad --> GMO_RISCV
    GMO_RISCV -->|"returns MemOperand(addr, 100)"| L_RISCV
    L_RISCV --> LW_RISCV
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h`

---

### Atomic Operations and Memory Ordering

WebAssembly atomic operations are implemented per-architecture. In the Turboshaft backend (often used for tiering up from Liftoff), `AtomicRMWOp` handles operations like `Add`, `Sub`, `And`, `Or`, `Xor`, `Exchange`, and `CompareExchange` [src/compiler/turboshaft/operations.h:1445-1454]().

In the PPC backend, `AssembleArchAtomicBinop` and `AssembleArchAtomicExchange` handle the generation of atomic sequences, typically using `lwarx/stwcx` or `ldarx/stdcx` loops [src/compiler/backend/ppc/code-generator-ppc.cc:11-21]().
For RISC-V, atomic operations are handled by the `CodeGenerator` and `InstructionSelector` for Turbofan/Turboshaft, which would be used for optimized Wasm code. For example, `kRiscvWord32AtomicLoad` and `kRiscvWord64AtomicLoad` are defined in `src/compiler/backend/riscv/instruction-codes-riscv.h` and implemented in `src/compiler/backend/riscv/code-generator-riscv.cc` using instructions like `lr.w` and `sc.w` [src/compiler/backend/riscv/code-generator-riscv.cc:11-19]().

Sources: `src/compiler/backend/ppc/code-generator-ppc.cc`, `src/compiler/backend/riscv/code-generator-riscv.cc`, `src/compiler/backend/riscv/instruction-codes-riscv.h`

---

### Tagged Pointer Handling

Liftoff backends handle tagged pointers (for Wasm GC) by ensuring proper decompression when `V8_COMPRESS_POINTERS` is enabled.

In S390 and PPC, `OutOfLineVerifySkippedWriteBarrier` and `OutOfLineRecordWrite` handle the write barrier for tagged fields [src/compiler/backend/ppc/code-generator-ppc.cc:132-180](), [src/compiler/backend/s390/code-generator-s390.cc:168-204](). These OOL stubs decompress the value if pointer compression is active [src/compiler/backend/ppc/code-generator-ppc.cc:146-148]().
For RISC-V, the `MacroAssembler::LoadRoot` and `MacroAssembler::LoadTaggedRoot` methods handle loading root values, potentially decompressing them if `V8_COMPRESS_POINTERS` is enabled [src/codegen/riscv/macro-assembler-riscv.cc:175-180](), [src/codegen/riscv/macro-assembler-riscv.cc:189-194]().

Sources: `src/compiler/backend/ppc/code-generator-ppc.cc`, `src/compiler/backend/s390/code-generator-s390.cc`, `src/codegen/riscv/macro-assembler-riscv.cc`

---

### Tail Calls (`PrepareTailCall`)

`PrepareTailCall` re-uses the current activation frame for the callee by shifting stack content in-place.

**Steps (PPC)** [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:163-185]():
1. Shift the return address and frame pointer to complete the new stack frame [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:167-171]().
2. Shift the whole frame upwards by `stack_param_delta` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:174-179]().
3. Set the new `sp` and `fp`, then pop the return address into `lr` using `mtlr` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:182-184]().

**Steps (RISC-V)** [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:40-65]():
1. Push the return address and frame pointer to complete the stack frame [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:46-49]().
2. Shift the whole frame upwards by `stack_param_delta` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:51-57]().
3. Set the new `sp` and `fp`, then pop `ra` and `fp` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:60-61](). If `V8_ENABLE_RISCV_SHADOW_STACK` is defined, `sspopchk_ra()` is called [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:62-64]().

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`

---

### Tier-Up Check Emission

Liftoff tracks execution budget to decide when to tier up to an optimizing compiler. This is done via `CheckTierUp`.

**General Pattern**:
1. Load the `tiering_budget` from the `WasmTrustedInstanceData`.
2. Decrement the budget based on the instruction weight.
3. If the budget reaches zero or less, branch to an out-of-line label (`ool_label`) which will trigger the tier-up.

For RISC-V, `CheckTierUp` loads the `kTieringBudgetArrayOffset` from the `WasmTrustedInstanceData`, decrements the budget, stores it back, and branches to `ool_label` if the budget is less than 0 [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:72-95]().

Sources: `src/wasm/baseline/liftoff-compiler.cc:68-75](), `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:89-91](), `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`

---

# Page: WebAssembly SIMD

# WebAssembly SIMD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/backend/x64/instruction-codes-x64.h](src/compiler/backend/x64/instruction-codes-x64.h)
- [src/compiler/backend/x64/instruction-scheduler-x64.cc](src/compiler/backend/x64/instruction-scheduler-x64.cc)
- [src/compiler/machine-operator.cc](src/compiler/machine-operator.cc)
- [src/compiler/machine-operator.h](src/compiler/machine-operator.h)
- [src/compiler/turboshaft/wasm-revec-reducer.cc](src/compiler/turboshaft/wasm-revec-reducer.cc)
- [src/compiler/turboshaft/wasm-revec-reducer.h](src/compiler/turboshaft/wasm-revec-reducer.h)
- [src/compiler/turboshaft/wasm-shuffle-reducer.cc](src/compiler/turboshaft/wasm-shuffle-reducer.cc)
- [src/compiler/turboshaft/wasm-shuffle-reducer.h](src/compiler/turboshaft/wasm-shuffle-reducer.h)
- [test/cctest/wasm/test-run-wasm-64.cc](test/cctest/wasm/test-run-wasm-64.cc)
- [test/cctest/wasm/test-run-wasm-f16.cc](test/cctest/wasm/test-run-wasm-f16.cc)
- [test/cctest/wasm/test-run-wasm-relaxed-simd.cc](test/cctest/wasm/test-run-wasm-relaxed-simd.cc)
- [test/cctest/wasm/test-run-wasm-simd-liftoff.cc](test/cctest/wasm/test-run-wasm-simd-liftoff.cc)
- [test/cctest/wasm/test-run-wasm-simd.cc](test/cctest/wasm/test-run-wasm-simd.cc)
- [test/cctest/wasm/wasm-simd-utils.cc](test/cctest/wasm/wasm-simd-utils.cc)
- [test/cctest/wasm/wasm-simd-utils.h](test/cctest/wasm/wasm-simd-utils.h)
- [test/mjsunit/wasm/redundant-shuffle-lanes.js](test/mjsunit/wasm/redundant-shuffle-lanes.js)
- [test/unittests/compiler/turboshaft/wasm-shuffle-reducer-unittest.cc](test/unittests/compiler/turboshaft/wasm-shuffle-reducer-unittest.cc)

</details>





This page documents V8's WebAssembly SIMD support. It covers the standard 128-bit SIMD type (`S128`), the Turboshaft revectorization pass (`WasmRevecReducer`) that widens pairs of 128-bit operations to single 256-bit AVX2 operations, the pack node data structures used by that pass, and the relaxed SIMD extension.

For the broader WebAssembly compilation pipeline see [6.2](). For Liftoff and Turboshaft graph-building in general see [6.2.1](). For architecture-specific Liftoff SIMD code emission see [6.2.3]().

---

## Standard 128-bit SIMD

WebAssembly SIMD is exposed as the single value type `kWasmS128` (a 128-bit opaque register). At the Turboshaft IR level, SIMD operations are represented by several operation classes defined in the `v8::internal::compiler::turboshaft` namespace.

| IR Operation Class | Role |
|---|---|
| `Simd128ConstantOp` | 128-bit constant |
| `Simd128SplatOp` | Broadcast scalar to all lanes |
| `Simd128ExtractLaneOp` | Extract one lane as a scalar |
| `Simd128ReplaceLaneOp` | Write one lane |
| `Simd128UnaryOp` | Single-input lane-wise op (abs, neg, sqrt, …) |
| `Simd128BinopOp` | Two-input lane-wise op (add, sub, eq, …) |
| `Simd128ShiftOp` | Lane-wise shift |
| `Simd128TernaryOp` | Three-input op (select, fma, …) |
| `Simd128LoadTransformOp` | Load-and-widen from memory |
| `Simd128LaneMemoryOp` | Single-lane load/store |
| `Simd128ShuffleOp` | Byte-level cross-lane permutation |

The lane types follow a naming convention: `I8x16`, `I16x8`, `I32x4`, `I64x2`, `F32x4`, `F64x2`, `F16x8`. Comprehensive tests for 128-bit operations live in [test/cctest/wasm/test-run-wasm-simd.cc:46-263]() with shared helper utilities in [test/cctest/wasm/wasm-simd-utils.h:138-200]() and [test/cctest/wasm/wasm-simd-utils.cc:26-160]().

Sources:
* [test/cctest/wasm/test-run-wasm-simd.cc:46-263]()
* [test/cctest/wasm/wasm-simd-utils.h:138-200]()
* [test/cctest/wasm/wasm-simd-utils.cc:26-160]()

---

## Revectorization Overview

On x86-64 hardware with AVX2, two consecutive 128-bit SIMD operations that are structurally isomorphic (same opcode, same lane type, operating on adjacent memory) can be fused into a single 256-bit instruction. This pass is called **revectorization** (revec).

The revec pass is guarded by the compile-time feature flag `V8_ENABLE_WASM_SIMD256_REVEC` and the runtime flag `--experimental-wasm-revectorize`. It runs as a Turboshaft pipeline phase after the WebAssembly graph is built.

**Revectorization pipeline location:**

```mermaid
graph TD
    A["Wasm module decode"] --> B["TurboshaftGraphBuildingInterface\n(Simd128 ops inserted)"]
    B --> C["WasmRevecAnalyzer\n(analysis: finds pack candidates)"]
    C --> D["WasmRevecReducer\n(transformation: emits Simd256 ops)"]
    D --> E["Instruction selection\n(Simd256 -> AVX2 machine code)"]
```

Sources:
* [src/compiler/turboshaft/wasm-revec-reducer.h:5-10]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:13-20]()

---

## Analysis Phase: `WasmRevecAnalyzer` and `SLPTree`

The analysis is based on the **Superword Level Parallelism (SLP)** algorithm. It scans the Turboshaft graph for pairs of 128-bit ops that can be combined, builds a tree of such pairs (`SLPTree`), and then decides whether the transformation is profitable.

### `WasmRevecAnalyzer`

`WasmRevecAnalyzer` is the top-level coordinator for the revectorization analysis.

It operates in three steps:

1. **`ProcessBlock`** – Scans each basic block for _seed_ pairs:
   - **Store seeds**: two consecutive `StoreOp`s to adjacent memory addresses that store 128-bit values.
   - **Reduce seeds**: pairs of matching ops listed in `REDUCE_SEED_KIND` (e.g., `I64x2Add`, `I32x4Add`, `I16x8SConvertI32x4`).
2. **`BuildTree` / `MergeSLPTree`** – For each seed pair, constructs an `SLPTree` and merges it into the global `revectorizable_node_` map.
3. **`DecideVectorize`** – Counts how many nodes would actually be widened and sets `should_reduce_` accordingly.

```mermaid
graph LR
    subgraph "WasmRevecAnalyzer"
        P["ProcessBlock()\nfinds seeds"] --> BT["SLPTree::BuildTree()\nrecursive analysis"]
        BT --> M["MergeSLPTree()\npopulates map"]
        M --> D["DecideVectorize()\nfinal decision"]
    end
```

Sources:
* [src/compiler/turboshaft/wasm-revec-reducer.cc:23-43]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:85-92]()

### `SLPTree`

`SLPTree` builds the analysis tree recursively from a root seed pair.

**`BuildTreeRec(NodeGroup, depth)`** is the core recursive method. For a given pair of nodes, it:

1. Checks if both nodes have the same opcode and compatible `Kind` via `IsCompatibleOpAndKind` [src/compiler/turboshaft/wasm-revec-reducer.cc:85-92]().
2. Checks for circular dependencies via `HasInputDependencies`.
3. Dispatches based on opcode to create the appropriate `PackNode` type and recurse into inputs.

**`StoreLoadInfo<Op>`** is a helper class [src/compiler/turboshaft/wasm-revec-reducer.cc:123-188]() used to determine whether two loads or stores access consecutive memory locations by computing the offset difference via `OffsetDiff` [src/compiler/turboshaft/wasm-revec-reducer.cc:95-116]().

```mermaid
graph TD
    root["root: PackNode\n(StoreOp 0, StoreOp 1)"]
    add["PackNode\n(Simd128BinopOp 0, Simd128BinopOp 1)"]
    load01["PackNode\n(LoadOp 0, LoadOp 1)"]
    load23["PackNode\n(LoadOp 2, LoadOp 3)"]
    root --> add
    add --> load01
    add --> load23
```

*Example SLP tree with consecutive loads and stores*

Sources:
* [src/compiler/turboshaft/wasm-revec-reducer.cc:123-188]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:85-92]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:95-116]()

---

## `PackNode` Hierarchy

Each node in the SLP tree is a `PackNode` subclass. These nodes represent the intent to combine two 128-bit operations into a single 256-bit operation.

```mermaid
classDiagram
    class PackNode {
        +NodeGroup nodes_
        +ZoneVector~PackNode*~ operands_
        +OpIndex revectorized_node_
        +NodeType node_type_
    }
    class ForcePackNode {
        +ForcePackType force_pack_type_
    }
    class ShufflePackNode {
        +SpecificInfo info_
    }
    class BundlePackNode {
        +OpIndex base_
        +uint8_t offset_
        +uint8_t lane_size_
    }
    PackNode <|-- ForcePackNode
    PackNode <|-- ShufflePackNode
    PackNode <|-- BundlePackNode
```

### Node Types and Packing Logic

- **`NodeType`**: Defines the strategy for combining nodes. `kDefault` is used for naturally isomorphic ops, while `kForcePackNode` handles cases requiring explicit insertion instructions (e.g., `vinsertf128` on x64).
- **`ShufflePackNode`**: Specifically handles pairs of `Simd128ShuffleOp` that match 256-bit shuffle patterns.
- **`BundlePackNode`**: Handles patterns of lane extraction followed by widening, common in `i8x16`/`i16x8` to `f32x4` conversions.

Sources:
* [src/compiler/turboshaft/wasm-revec-reducer.h:23-70]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:46-83]()

---

## Supported 256-bit Operations

The set of operations that can be revectorized is defined by a family of `X_MACRO` lists in the reducer header.

| Macro | Maps 128-bit → 256-bit (examples) |
|---|---|
| `SIMD256_UNARY_SIMPLE_OP` | `I8x16Abs → I8x32Abs`, `F32x4Sqrt → F32x8Sqrt` [src/compiler/turboshaft/wasm-revec-reducer.h:35-62]() |
| `SIMD256_UNARY_SIGN_EXTENSION_OP` | `I64x2SConvertI32x4Low + High → I64x4SConvertI32x4` [src/compiler/turboshaft/wasm-revec-reducer.h:64-70]() |
| `SIMD256_BINOP_SIMPLE_OP` | `I8x16Add → I8x32Add`, `F64x2Mul → F64x4Mul` [src/compiler/turboshaft/wasm-revec-reducer.h:72-145]() |
| `SIMD256_SHIFT_OP` | `I16x8Shl → I16x16Shl`, `I64x2ShrU → I64x4ShrU` [src/compiler/turboshaft/wasm-revec-reducer.h:159-173]() |
| `SIMD256_LOADTRANSFORM_OP` | `8x8U → 8x16U`, `32Splat → 32Splat` [src/compiler/turboshaft/wasm-revec-reducer.h:23-33]() |

Sign-extension operations are a special case: the "Low" and "High" 128-bit variants are paired and replaced by a single 256-bit op. This is detected via `IsSignExtensionOp` [src/compiler/turboshaft/wasm-revec-reducer.cc:23-32]().

Sources:
* [src/compiler/turboshaft/wasm-revec-reducer.h:35-62]()
* [src/compiler/turboshaft/wasm-revec-reducer.h:64-70]()
* [src/compiler/turboshaft/wasm-revec-reducer.h:72-145]()
* [src/compiler/turboshaft/wasm-revec-reducer.h:159-173]()
* [src/compiler/turboshaft/wasm-revec-reducer.h:23-33]()
* [src/compiler/turboshaft/wasm-revec-reducer.cc:23-32]()

---

## Shuffle Reducer and Demanded Byte Analysis

A specialized `WasmShuffleReducer` [src/compiler/turboshaft/wasm-shuffle-reducer.h:29-40]() optimizes SIMD shuffles by analyzing which bytes are actually demanded by downstream users.

### `DemandedByteAnalysis`

This analysis class [src/compiler/turboshaft/wasm-shuffle-reducer.h:124-172]() searches backwards from uses to definitions. If a shuffle is only used by operations that read the low half of the input (e.g., `kI16x8SConvertI8x16Low`), the shuffle can be reduced to one that processes fewer bytes.

**Key functions in `DemandedByteAnalysis`:**
- `AddOp(const Simd128ExtractLaneOp&, DemandedBytes)`: Calculates demanded bytes based on lane index and element size [src/compiler/turboshaft/wasm-shuffle-reducer.cc:55-70]().
- `AddOp(const Simd128LaneMemoryOp&, DemandedBytes)`: Handles single-lane stores [src/compiler/turboshaft/wasm-shuffle-reducer.cc:72-84]().
- `RecordOp(const Operation&, DemandedBytes)`: Dispatches to specific handlers for unary, binary, and shuffle operations [src/compiler/turboshaft/wasm-shuffle-reducer.cc:86-106]().

```mermaid
graph TD
    U["Simd128UnaryOp (ConvertLow)"] --> S["Simd128ShuffleOp"]
    A["DemandedByteAnalysis"] -- "Analyzes U" --> D["DemandedBytes::Low(8)"]
    D -- "Propagates to S" --> R["Reduced Shuffle (8 bytes)"]
```

Sources:
* [src/compiler/turboshaft/wasm-shuffle-reducer.h:29-40]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.h:124-172]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.cc:55-70]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.cc:72-84]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.cc:86-106]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.h:44-118]()
* [src/compiler/turboshaft/wasm-shuffle-reducer.cc:18-30]()
* [test/unittests/compiler/turboshaft/wasm-shuffle-reducer-unittest.cc:21-53]()

---

## Relaxed SIMD and Architecture Specifics

Relaxed SIMD operations allow for architecture-specific optimizations where strict IEEE-754 or bit-for-bit behavior is not required.

### Fused Multiply-Add (FMA)

Operations like `F32x4Qfma` may be implemented as fused or unfused instructions depending on the backend. The fused result performs `a * b + c` with a single rounding step. Backend support for FMA is checked via `ExpectFused` [test/cctest/wasm/test-run-wasm-relaxed-simd.cc:94-112]().

### Machine Operators

The `MachineOperator` class defines transformations such as splats and extensions for both 128-bit and 256-bit vectors. For example, `kS256Load8Splat` and `kS256Load32x4U` are explicitly defined for revectorized loads [src/compiler/machine-operator.cc:132-154](), [src/compiler/machine-operator.h:108-140](). The x64 backend also defines specific opcodes for 256-bit SIMD operations, such as `kX64S256Load8Splat` and `kX64F64x4Qfma` [src/compiler/backend/x64/instruction-codes-x64.h:66-76](), [src/compiler/backend/x64/instruction-scheduler-x64.cc:157-158]().

Sources:
* [test/cctest/wasm/test-run-wasm-relaxed-simd.cc:94-112]()
* [src/compiler/machine-operator.cc:132-154]()
* [src/compiler/machine-operator.h:108-140]()
* [src/compiler/backend/x64/instruction-codes-x64.h:66-76]()
* [src/compiler/backend/x64/instruction-scheduler-x64.cc:157-158]()

---

## Testing and Verification

### Revectorization Verification

The `TSSimd256VerifyScope` [test/cctest/wasm/wasm-simd-utils.h:32-99]() is used in C++ tests to ensure that the revectorization pass successfully emitted 256-bit operations. It uses a `WasmRevecVerifier` to inspect the Turboshaft graph.

### Redundant Shuffle Testing

JavaScript tests in [test/mjsunit/wasm/redundant-shuffle-lanes.js:10-58]() verify that the shuffle optimizer correctly handles complex lane permutations, such as moving the high half of a right operand into the low half of the result.

Sources:
* [test/cctest/wasm/wasm-simd-utils.h:32-99]()
* [test/mjsunit/wasm/redundant-shuffle-lanes.js:10-58]()

---

# Page: WebAssembly Interpreter and Fuzzing

# WebAssembly Interpreter and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/shared-ia32-x64/macro-assembler-shared-ia32-x64.h](src/codegen/shared-ia32-x64/macro-assembler-shared-ia32-x64.h)
- [src/execution/frame-constants.h](src/execution/frame-constants.h)
- [src/utils/ostreams.h](src/utils/ostreams.h)
- [src/wasm/baseline/liftoff-register.h](src/wasm/baseline/liftoff-register.h)
- [src/wasm/constant-expression.cc](src/wasm/constant-expression.cc)
- [src/wasm/constant-expression.h](src/wasm/constant-expression.h)
- [src/wasm/fuzzing/random-module-generation.cc](src/wasm/fuzzing/random-module-generation.cc)
- [src/wasm/fuzzing/random-module-generation.h](src/wasm/fuzzing/random-module-generation.h)
- [src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc](src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc)
- [src/wasm/interpreter/instruction-handlers.h](src/wasm/interpreter/instruction-handlers.h)
- [src/wasm/interpreter/riscv/interpreter-builtins-riscv.cc](src/wasm/interpreter/riscv/interpreter-builtins-riscv.cc)
- [src/wasm/interpreter/wasm-interpreter-inl.h](src/wasm/interpreter/wasm-interpreter-inl.h)
- [src/wasm/interpreter/wasm-interpreter-runtime-inl.h](src/wasm/interpreter/wasm-interpreter-runtime-inl.h)
- [src/wasm/interpreter/wasm-interpreter-runtime.cc](src/wasm/interpreter/wasm-interpreter-runtime.cc)
- [src/wasm/interpreter/wasm-interpreter-runtime.h](src/wasm/interpreter/wasm-interpreter-runtime.h)
- [src/wasm/interpreter/wasm-interpreter-simd.cc](src/wasm/interpreter/wasm-interpreter-simd.cc)
- [src/wasm/interpreter/wasm-interpreter.cc](src/wasm/interpreter/wasm-interpreter.cc)
- [src/wasm/interpreter/wasm-interpreter.h](src/wasm/interpreter/wasm-interpreter.h)
- [src/wasm/interpreter/x64/interpreter-builtins-x64.cc](src/wasm/interpreter/x64/interpreter-builtins-x64.cc)
- [src/wasm/local-decl-encoder.cc](src/wasm/local-decl-encoder.cc)
- [src/wasm/wasm-disassembler.cc](src/wasm/wasm-disassembler.cc)
- [src/wasm/wasm-init-expr.h](src/wasm/wasm-init-expr.h)
- [src/wasm/wasm-module-builder.cc](src/wasm/wasm-module-builder.cc)
- [src/wasm/wasm-module-builder.h](src/wasm/wasm-module-builder.h)
- [test/cctest/wasm/test-run-wasm-memory64.cc](test/cctest/wasm/test-run-wasm-memory64.cc)
- [test/cctest/wasm/test-wasm-metrics.cc](test/cctest/wasm/test-wasm-metrics.cc)
- [test/cctest/wasm/test-wasm-shared-engine.cc](test/cctest/wasm/test-wasm-shared-engine.cc)
- [test/fuzzer/testcfg.py](test/fuzzer/testcfg.py)
- [test/fuzzer/wasm/async.cc](test/fuzzer/wasm/async.cc)
- [test/fuzzer/wasm/code.cc](test/fuzzer/wasm/code.cc)
- [test/fuzzer/wasm/compile-all.cc](test/fuzzer/wasm/compile-all.cc)
- [test/fuzzer/wasm/compile-simd.cc](test/fuzzer/wasm/compile-simd.cc)
- [test/fuzzer/wasm/compile-wasmgc.cc](test/fuzzer/wasm/compile-wasmgc.cc)
- [test/fuzzer/wasm/compile.cc](test/fuzzer/wasm/compile.cc)
- [test/fuzzer/wasm/deopt.cc](test/fuzzer/wasm/deopt.cc)
- [test/fuzzer/wasm/init-expr.cc](test/fuzzer/wasm/init-expr.cc)
- [test/fuzzer/wasm/module.cc](test/fuzzer/wasm/module.cc)
- [test/mjsunit/wasm/simd-reduce.js](test/mjsunit/wasm/simd-reduce.js)
- [test/mjsunit/wasm/wasm-interpreter-memory64.js](test/mjsunit/wasm/wasm-interpreter-memory64.js)
- [test/mjsunit/wasm/wasm-interpreter.js](test/mjsunit/wasm/wasm-interpreter.js)
- [test/unittests/wasm/module-decoder-memory64-unittest.cc](test/unittests/wasm/module-decoder-memory64-unittest.cc)
- [test/unittests/wasm/module-decoder-table64-unittest.cc](test/unittests/wasm/module-decoder-table64-unittest.cc)
- [test/unittests/wasm/module-generation-fuzztest.cc](test/unittests/wasm/module-generation-fuzztest.cc)
- [test/unittests/wasm/simd-cross-compiler-determinism-fuzztest.cc](test/unittests/wasm/simd-cross-compiler-determinism-fuzztest.cc)
- [test/unittests/wasm/type-canonicalization-fuzztest.cc](test/unittests/wasm/type-canonicalization-fuzztest.cc)
- [test/wasm-js/report.js](test/wasm-js/report.js)
- [test/wasm-js/testcfg.py](test/wasm-js/testcfg.py)
- [test/wasm-js/tests.tar.gz.sha1](test/wasm-js/tests.tar.gz.sha1)
- [test/wasm-js/wasm-js.status](test/wasm-js/wasm-js.status)
- [test/wasm-spec-tests/testcfg.py](test/wasm-spec-tests/testcfg.py)
- [test/wasm-spec-tests/tests.tar.gz.sha1](test/wasm-spec-tests/tests.tar.gz.sha1)
- [test/wasm-spec-tests/wasm-spec-tests.status](test/wasm-spec-tests/wasm-spec-tests.status)
- [tools/testrunner/outproc/fuzzer.py](tools/testrunner/outproc/fuzzer.py)
- [tools/wasm/mjsunit-module-disassembler-impl.h](tools/wasm/mjsunit-module-disassembler-impl.h)
- [tools/wasm/update-wasm-spec-tests.sh](tools/wasm/update-wasm-spec-tests.sh)

</details>



This page covers two related subsystems:

1. **DrumBrake** — the JIT-less WebAssembly interpreter, which executes Wasm bytecode without JIT compilation and is used for debugging and as a reference implementation.
2. **Wasm Fuzzing Infrastructure** — the random module generator and collection of libfuzzer and fuzztest targets used to find bugs in the Wasm compilation pipeline.

For the Wasm compilation pipeline (Liftoff, Turboshaft), see [6.2](). For SIMD-specific optimization, see [6.3](). For the Wasm object model and instantiation, see [6.1]().

---

## DrumBrake: The WebAssembly Interpreter

DrumBrake is a pure interpreter for WebAssembly, enabled by the `--wasm-jitless` flag. It executes Wasm functions without any native code generation and is used as:

- A reference execution engine for fuzzer comparisons.
- A debuggable execution path where JIT-compiled code is unavailable.
- A correctness check against the JIT compilers.

### Key Source Files

| Path | Role |
|------|------|
| `src/wasm/interpreter/wasm-interpreter.h` | Core data structures (`WasmBytecode`, `InterpreterCode`, `WasmInterpreterThread`, `FrameState`) |
| `src/wasm/interpreter/wasm-interpreter.cc` | Bytecode preprocessing, thread management, trap handling setup |
| `src/wasm/interpreter/wasm-interpreter-runtime.h` | `WasmInterpreterRuntime` interface |
| `src/wasm/interpreter/wasm-interpreter-runtime.cc` | `Runtime_WasmRunInterpreter`, memory/table operations |
| `src/wasm/interpreter/instruction-handlers.h` | `FOREACH_LOAD_STORE_INSTR_HANDLER` and handler enumeration macros |
| `src/wasm/interpreter/wasm-interpreter-simd.cc` | SIMD opcode decoding in `WasmBytecodeGenerator::DecodeSimdOp` |
| `src/wasm/interpreter/x64/interpreter-builtins-x64.cc` | x64 entry/wrapper builtins |
| `src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc` | ARM64 entry/wrapper builtins |
| `src/wasm/interpreter/riscv/interpreter-builtins-riscv.cc` | RISC-V entry/wrapper builtins |

Sources: [src/wasm/interpreter/wasm-interpreter.h](), [src/wasm/interpreter/wasm-interpreter.cc](), [src/wasm/interpreter/wasm-interpreter-runtime.h](), [src/wasm/interpreter/wasm-interpreter-runtime.cc](), [src/wasm/interpreter/instruction-handlers.h](), [src/wasm/interpreter/wasm-interpreter-simd.cc](), [src/wasm/interpreter/x64/interpreter-builtins-x64.cc](), [src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc](), [src/wasm/interpreter/riscv/interpreter-builtins-riscv.cc]()

---

### Class Architecture

**Diagram: DrumBrake Core Classes**

```mermaid
classDiagram
    class WasmInterpreter {
        +CodeMap codemap_
        +GetWasmRuntime() WasmInterpreterRuntime
        +BeginExecution()
        +ContinueExecution()
    }
    class CodeMap {
        +Preprocess(function_index)
        +AddFunction()
        -interpreter_code_ vector
        -generated_code_size_ atomic
        -bytecode_generation_time_
    }
    class InterpreterHandle {
        +interpreter() WasmInterpreter
        +Execute(func_index)
        +SetTrapFunctionIndex()
    }
    class WasmInterpreterRuntime {
        +BeginExecution()
        +ContinueExecution()
        +ExecuteFunction()
        +ExecuteImportedFunction()
        +ExecuteIndirectCall()
        +ExecuteCallRef()
        +MemoryGrow()
        +TableGet()
        +TableSet()
        -codemap_ ptr
        -instance_object_
        -global_addresses_ vector
        -indirect_call_tables_ vector
    }
    class WasmInterpreterThread {
        +state_ State
        +StartActivation()
        +FinishActivation()
        +RaiseException()
        +EnsureRefStackSpace()
        -reference_stack_ FixedArray
        -stack_mem_ raw
        -execution_timer_
    }
    class WasmBytecode {
        +GetCode() uint8_t
        +GetCodeSize()
        +InitializeSlots()
        +GetPcFromTrapCode()
        +GetFunctionIndex()
        -code_ vector
        -eh_data_ WasmEHData
        -code_pc_map_ map
    }
    class InterpreterCode {
        +function WasmFunction
        +locals BodyLocalDecls
        +start uint8_t
        +end uint8_t
        +bytecode unique_ptr
    }
    class FrameState {
        +current_function_ WasmBytecode
        +previous_frame_ FrameState
        +current_bytecode_ uint8_t
        +current_sp_ uint8_t
        +caught_exceptions_ FixedArray
    }
    class WasmEHData {
        +GetTryBlock()
        +GetParentTryBlock()
        -code_trycatch_map_
        -try_blocks_
        -catch_blocks_
    }

    WasmInterpreter --> CodeMap
    WasmInterpreter --> WasmInterpreterRuntime
    InterpreterHandle --> WasmInterpreter
    WasmInterpreterRuntime --> CodeMap
    CodeMap --> InterpreterCode
    InterpreterCode --> WasmBytecode
    WasmBytecode --> WasmEHData
    WasmInterpreterThread --> FrameState
```

Sources: [src/wasm/interpreter/wasm-interpreter.h:63-530](), [src/wasm/interpreter/wasm-interpreter-runtime.h:29-260](), [src/wasm/interpreter/wasm-interpreter.cc:194-253]()

---

### Thread State Machine

Each `WasmInterpreterThread` progresses through these states during execution:

**Diagram: WasmInterpreterThread States**

```mermaid
stateDiagram-v2
    [*] --> STOPPED
    STOPPED --> RUNNING : "StartActivation()/Run()"
    RUNNING --> STOPPED : "Stop()"
    RUNNING --> TRAPPED : "Trap()"
    RUNNING --> FINISHED : "Finish()"
    RUNNING --> EH_UNWINDING : "exception thrown"
    EH_UNWINDING --> RUNNING : "catch handler found"
    EH_UNWINDING --> STOPPED : "no handler found"
    TRAPPED --> STOPPED : "RaiseException()"
```

When multiple module instances call each other, the thread maintains a stack of `Activation` objects — one per instance boundary. Only when the outermost `Activation` finishes does the thread transition to `FINISHED`.

Sources: [src/wasm/interpreter/wasm-interpreter.h:407-530]()

---

### Execution Flow

When a Wasm export is called under `--wasm-jitless`, execution flows through architecture-specific builtins before reaching the interpreter runtime:

**Diagram: Interpreter Execution Call Chain**

```mermaid
sequenceDiagram
    participant JS as "JS caller"
    participant WIE as "WasmInterpreterEntry builtin"
    participant RWI as "Runtime_WasmRunInterpreter"
    participant WIO as "WasmInterpreterObject::RunInterpreter"
    participant IH as "InterpreterHandle::Execute"
    participant BE as "WasmInterpreterRuntime::BeginExecution"
    participant EF as "WasmInterpreterRuntime::ExecuteFunction"

    JS->>WIE: "exported Wasm call"
    WIE->>RWI: "CallRuntime(kWasmRunInterpreter, 3 args)"
    RWI->>WIO: "func_index, packed arg buffer"
    WIO->>IH: "Execute(func_index, wasm_args, wasm_rets)"
    IH->>BE: "thread, function_index, frame_pointer"
    BE->>EF: "code, func_index, stack offsets"
    EF-->>BE: "completes or traps"
    BE-->>IH: "done"
    IH-->>WIO: "success/failure"
    WIO-->>RWI: "writes return values to arg buffer"
    RWI-->>WIE: "return"
    WIE-->>JS: "result"
```

Sources: [src/wasm/interpreter/wasm-interpreter-runtime.cc:73-236](), [src/wasm/interpreter/x64/interpreter-builtins-x64.cc:165-182](), [src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc:166-189]()

---

### Bytecode Generation

Before a function is executed for the first time, `CodeMap::Preprocess` [src/wasm/interpreter/wasm-interpreter.cc:215-253]() converts raw Wasm bytes into interpreter bytecode:

1. A `BytecodeIterator` parses the Wasm body.
2. `WasmBytecodeGenerator` produces an `InterpreterCode::bytecode` (`WasmBytecode`) object.
3. Generation time is recorded into the `wasm_compile_wasm_module_time` histogram.
4. Cumulative bytecode size is tracked in `generated_code_size_` and sampled into `wasm_module_code_size_mb`.

`WasmBytecode` contains:

| Field | Description |
|-------|-------------|
| `code_` | Flat byte array of handler IDs and operands |
| `const_slots_values_` | Precomputed constant values for the stack frame |
| `eh_data_` | Try/catch block structure for exception handling |
| `code_pc_map_` | Maps bytecode offsets → original Wasm PCs (for traps/stack traces) |
| `args_slots_size_`, `locals_slots_size_` | Stack frame layout for numeric values |
| `ref_slots_count_` | Count of GC-scannable reference slots in the frame |

Sources: [src/wasm/interpreter/wasm-interpreter.h:182-210]()

---

### Instruction Handlers

The interpreter uses a threaded dispatch model. Each Wasm opcode maps to one or more C++ handler functions with the `INSTRUCTION_HANDLER_FUNC` signature [src/wasm/interpreter/wasm-interpreter.h:50-51]():

```cpp
__attribute__((noinline)) static void VECTORCALL handler(
    const uint8_t* code, uint32_t* sp,
    WasmInterpreterRuntime* wasm_runtime,
    int64_t r0, double fp0)
```

On x64, `__vectorcall` passes arguments in registers. Each handler reads its operands from `code`, performs the operation using the value stack (`sp`) and register accumulators (`r0`, `fp0`), then immediately calls the next handler by reading the next handler ID from `code` and indexing into `kInstructionTable`.

**Compact bytecode mode** (`--drumbrake-compact-bytecode`) uses a smaller encoding. The `START_EMIT_INSTR_HANDLER` / `END_EMIT_INSTR_HANDLER` macros implement retry logic: if compact encoding fails, the bytecode buffer is rolled back and large encoding is used instead [src/wasm/interpreter/wasm-interpreter.cc:44-80]().

#### ASM Load/Store Builtins

On x64 without explicit bounds checks (`V8_DRUMBRAKE_BOUNDS_CHECKS` not defined), memory load/store handlers are implemented as ASM builtins [src/wasm/interpreter/wasm-interpreter.cc:680-720](). This is required because:

1. V8's trap handler intercepts segmentation faults from out-of-bounds memory accesses and converts them to Wasm traps.
2. The handler address must be registered with `trap_handler::RegisterHandlerData` so the trap filter can recognize it.
3. Assembly ensures no stack cleanup is needed when the trap handler issues a `ret` to abort execution.

The relevant builtins are enumerated by `FOREACH_LOAD_STORE_INSTR_HANDLER` in [src/wasm/interpreter/instruction-handlers.h]().

Sources: [src/wasm/interpreter/wasm-interpreter.h:50-51](), [src/wasm/interpreter/wasm-interpreter.cc:44-80](), [src/wasm/interpreter/wasm-interpreter.cc:680-720](), [src/wasm/interpreter/instruction-handlers.h]()

---

### JS/Wasm Boundary Wrappers

Three builtins handle the interpreter's boundary with JavaScript:

| Builtin | Direction | File |
|---------|-----------|------|
| `Generate_WasmInterpreterEntry` | Wasm call entry → `Runtime_WasmRunInterpreter` | `interpreter-builtins-{arch}.cc` |
| `Generate_GenericJSToWasmInterpreterWrapper` | JS call → Wasm interpreter | `interpreter-builtins-{arch}.cc` |
| `Generate_GenericWasmToJSInterpreterWrapper` | Wasm interpreter → JS import | `interpreter-builtins-{arch}.cc` |

The `Generate_JSToWasmInterpreterWrapperAsm` builtin [src/wasm/interpreter/x64/interpreter-builtins-x64.cc:120-end]() (and its architecture-specific counterparts like `Generate_JSToWasmInterpreterWrapperAsm` [src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc:387-end]()):
1. Loads `WasmExportedFunctionData` and instance from the JS closure.
2. Reads parameter and return types from the function signature.
3. Allocates a stack-based packed argument buffer sized by `WasmInterpreterRuntime::PackedArgsSizeField`.
4. Iterates over parameters, converting JS values to Wasm types (calling conversion builtins for reference types while tracking GC scan slots in `kGCScanSlotCountOffset` [src/wasm/interpreter/x64/interpreter-builtins-x64.cc:184-186]()).
5. Calls `Runtime_WasmRunInterpreter` with the packed buffer.
6. Converts return values from the buffer back to JS.

Sources: [src/wasm/interpreter/x64/interpreter-builtins-x64.cc:120-end](), [src/wasm/interpreter/arm64/interpreter-builtins-arm64.cc:387-end]()

---

### Exception Handling

`WasmEHData` (base) and `WasmEHDataGenerator` (builder) [src/wasm/interpreter/wasm-interpreter.h:79-176]() maintain the exception handling metadata for a function:

- **`TryBlock`**: records `ancestor_try_index`, parent/matching block, `delegate_try_index`, and the list of `CatchHandler` entries.
- **`CatchBlock`**: records the param slot offsets where unpacked exception values are placed.
- **`code_trycatch_map_`**: maps bytecode offsets to `BlockIndex` values, allowing the runtime to look up the active try block at any point.

`FrameState::caught_exceptions_` [src/wasm/interpreter/wasm-interpreter.h:302-345]() holds a `FixedArray` indexed by catch-block index, storing the exception object caught by each handler in the current frame.

Sources: [src/wasm/interpreter/wasm-interpreter.h:79-176](), [src/wasm/interpreter/wasm-interpreter.h:302-345]()

---

### Execution Timing

`WasmExecutionTimer` [src/wasm/interpreter/wasm-interpreter.h:353-391]() measures the fraction of time spent executing in the interpreter over rolling sampling windows. It feeds:

- `wasm_jitless_execution_ratio` — ratio histogram
- `wasm_jitless_execution_too_slow` — alert histogram when the average ratio exceeds `--wasm-exec-time-histogram-slow-threshold`

The timer is started and stopped at function call boundaries via `WasmInterpreterThread::StartExecutionTimer` / `StopExecutionTimer`.

Sources: [src/wasm/interpreter/wasm-interpreter.h:353-391]()

---

## WebAssembly Fuzzing Infrastructure

The fuzzing system generates valid random Wasm modules from arbitrary byte sequences and compares execution results across compiler tiers. All fuzzer code is excluded from official builds by the `V8_WASM_RANDOM_FUZZERS` preprocessor guard [src/wasm/fuzzing/random-module-generation.cc:25-27]().

---

### Random Module Generator

**Source files**: `src/wasm/fuzzing/random-module-generation.h`, `src/wasm/fuzzing/random-module-generation.cc`

Public entry points:
- `GenerateRandomWasmModule(zone, options, data)` — general-purpose module generator [src/wasm/fuzzing/random-module-generation.cc:2966-2975]().
- `GenerateWasmModuleForDeopt(zone, data, callees, inlinees)` — module generator for the deopt fuzzer.
- `GenerateWasmModuleForInitExpressions(zone, data, count)` — generates globals with initializer expressions.

#### DataRange

`DataRange` [src/wasm/fuzzing/random-module-generation.cc:107-195]() is the primary source of randomness:

| Method | Behaviour |
|--------|-----------|
| `get<T>()` | Consumes bytes from fuzzer input; controls module structure. |
| `getPseudoRandom<T>()` | Uses internal `RandomNumberGenerator`; for constant values. |
| `split()` | Returns a sub-`DataRange` for a nested structure. |
| `clone()` | Produces a copy with the same RNG seed (used for generating paired SIMD operations for revec). |

`get<bool>()` is specialized to use only the LSB of one consumed byte, avoiding undefined behaviour [src/wasm/fuzzing/random-module-generation.cc:198-208]().

Sources: [src/wasm/fuzzing/random-module-generation.h](), [src/wasm/fuzzing/random-module-generation.cc:107-195](), [src/wasm/fuzzing/random-module-generation.cc:198-208]()

#### WasmModuleGenerationOptions

| Enum value | Accessor | Content |
|------------|----------|---------|
| `kGenerateSIMD` | `generate_simd()` | SIMD opcodes and `s128` type |
| `kGenerateWasmGC` | `generate_wasm_gc()` | Structs, arrays, reference types, GC instructions |

Sources: [src/wasm/fuzzing/random-module-generation.h:24-100]()

#### BodyGen

`BodyGen` [src/wasm/fuzzing/random-module-generation.cc:474-2964]() produces typed random function bodies. It maintains two stacks:

- `blocks_` — one entry per open block, containing the types expected at the break target.
- `catch_blocks_` — stack depth tracking enclosing try blocks.

`GeneratorAlternativesPerOption` precomputes statically the arrays of `GenerateFn` pointers for each combination of `WasmModuleGenerationOptions` [src/wasm/fuzzing/random-module-generation.cc:428-464]().

Sources: [src/wasm/fuzzing/random-module-generation.cc:474-2964](), [src/wasm/fuzzing/random-module-generation.cc:428-464]()

#### TypesFixer

After all types are generated, `TypesFixer` [src/wasm/fuzzing/random-module-generation.cc:365-420]() traverses all `ValueType` references in function signatures, struct fields, and array element types, and fills in the correct `RefTypeKind` (function, struct, array).

**Diagram: Random Module Generation Pipeline**

```mermaid
flowchart TD
    A["fuzzer input bytes"] --> B["DataRange"]
    B --> C["GenerateRandomWasmModule()"]
    C --> D["generate types\n(structs, arrays, sigs)"]
    C --> E["generate globals\n(with init exprs)"]
    C --> F["BodyGen::Generate()\nper function"]
    C --> G["generate tables,\nmemories, tags,\ndata/elem segments"]
    D & E & F & G --> H["TypesFixer::FixupValueType()"]
    H --> I["WasmModuleBuilder::WriteTo()"]
    I --> J["valid Wasm binary"]
    J --> K["SyncCompileAndExecuteAgainstReference()"]
    K --> L["CompileReferenceModule()\nLiftoff kForDebugging\nstep-limited"]
    K --> M["SyncCompile()\ntier_mask, debug_mask"]
    L --> N["call exported functions"]
    M --> N
    N --> O["compare results"]
```

Sources: [src/wasm/fuzzing/random-module-generation.cc:1-end](), [src/wasm/fuzzing/random-module-generation.h:24-100](), [src/wasm/fuzzing/random-module-generation.cc:365-420]()

---

### Common Fuzzer Utilities

`test/common/wasm/fuzzer-common.h` provides helpers shared across all fuzzer targets:

| Function | Description |
|----------|-------------|
| `SyncCompileAndExecuteAgainstReference` | Full pipeline: generate → reference run → test run → compare |
| `CompileReferenceModule` | Compiles with Liftoff `kForDebugging`; counts steps against `max_steps` |
| `kDefaultMaxFuzzerExecutedInstructions` | Step limit to detect non-termination in reference run [test/fuzzer/wasm/deopt.cc:130]() |

Sources: [test/fuzzer/wasm/deopt.cc:130]()

---

### Fuzzer Targets

**Diagram: Fuzzer Targets and Their Entry Points**

```mermaid
flowchart LR
    subgraph "test/fuzzer/wasm/"
        M["module.cc\nLLVMFuzzerTestOneInput\nvalidation + compile"]
        AS["async.cc\nasync compilation"]
        CA["compile-all.cc\nall features"]
        CS["compile-simd.cc\nSIMD"]
        CG["compile-wasmgc.cc\nWasmGC"]
        DE["deopt.cc\ndeoptimization"]
        IE["init-expr.cc\ninitializer expressions"]
        CO["code.cc\ncode section"]
    end
    subgraph "test/unittests/wasm/"
        MG["module-generation-fuzztest.cc\nTestMVP/TestSimd/TestGC/TestAll"]
    end
    DE --> RR["PerformReferenceRun()"]
    RR --> CM["CompileReferenceModule()"]
    DE --> TR["test run + WasmTierUpFunction"]
    MG --> SCAR["SyncCompileAndExecuteAgainstReference()"]
    CA & CS & CG --> SCAR
    M --> SV["WasmEngine::SyncValidate"]
```

Sources: [test/fuzzer/wasm/deopt.cc:1-118](), [test/unittests/wasm/module-generation-fuzztest.cc:74-107]()

#### Deopt Fuzzer

`test/fuzzer/wasm/deopt.cc` targets deoptimizations triggered by speculative inlining in Turboshaft.

Execution sequence [test/fuzzer/wasm/deopt.cc:119-199]():

1. **Reference run** (`PerformReferenceRun`): compiles under `EnterDebuggingScope` (Liftoff, no tier-up), calls `main(i)`, records results.
2. **Test run**: compiles normally, then for each callee:
   - Calls `main(i)` to collect inline feedback.
   - Forces Turboshaft via `%WasmTierUpFunction(inlinee)`.
   - Calls `main(i+1)` which may trigger a deopt.
   - Asserts result equals reference.

Key flags configured by `ConfigureFlags` [test/fuzzer/wasm/deopt.cc:202-235](): `wasm_deopt`, `wasm_inlining_call_indirect`, `wasm_sync_tier_up`.

Sources: [test/fuzzer/wasm/deopt.cc:119-199](), [test/fuzzer/wasm/deopt.cc:202-235]()

#### Init-Expr Fuzzer

`test/fuzzer/wasm/init-expr.cc` checks consistency of global initializer expression evaluation. It verifies that the global's value at instantiation matches the equivalent function's return value.

Sources: [test/fuzzer/wasm/init-expr.cc]()

#### Module-Generation Fuzz Tests

`test/unittests/wasm/module-generation-fuzztest.cc` wraps the random module generator in fuzztest-compatible tests. It sets `wasm_tier_mask_for_testing` and `wasm_debug_mask_for_testing` from fuzzer-provided `int` inputs to mix Liftoff, Turboshaft, and debug compilation [test/unittests/wasm/module-generation-fuzztest.cc:84-107]().

Sources: [test/unittests/wasm/module-generation-fuzztest.cc:84-107]()

---

### Integration Points

**Diagram: Interpreter and Fuzzer Integration with the Wasm Engine**

```mermaid
flowchart TB
    subgraph "Wasm Objects"
        WI["WasmInstanceObject"]
        WTID["WasmTrustedInstanceData"]
        T2["Tuple2\n(interpreter_object)"]
    end
    subgraph "Interpreter"
        IH["InterpreterHandle"]
        WInterp["WasmInterpreter"]
        CM["WasmInterpreter::CodeMap"]
        RT["WasmInterpreterRuntime"]
        WT["WasmInterpreterThread"]
    end
    subgraph "Builtins"
        WIE["WasmInterpreterEntry"]
        JSIW["GenericJSToWasmInterpreterWrapper"]
        WJIW["GenericWasmToJSInterpreterWrapper"]
    end
    subgraph "Fuzzing"
        GRM["GenerateRandomWasmModule()"]
        DR["DataRange"]
        BG["BodyGen"]
        SCAR["SyncCompileAndExecuteAgainstReference()"]
    end

    WIE --> RWI["Runtime_WasmRunInterpreter"]
    JSIW --> RWI
    RWI --> WTID
    WTID --> T2
    T2 --> IH
    IH --> WInterp
    WInterp --> CM
    WInterp --> RT
    RT --> WT
    GRM --> DR
    GRM --> BG
    SCAR --> GRM
    SCAR --> WI
```

Sources: [src/wasm/interpreter/wasm-interpreter-runtime.cc:73-268](), [src/wasm/fuzzing/random-module-generation.h]()

---

## Flags Reference

| Flag | Description |
|------|-------------|
| `--wasm-jitless` | Run all Wasm in DrumBrake (interpreter) |
| `--drumbrake-compact-bytecode` | Use compact bytecode encoding with retry fallback [src/wasm/interpreter/wasm-interpreter.cc:51]() |
| `--drumbrake-fuzzing-mode` | Skip frame pointer validation; use `fuzzer_entry_frame_pointer()` [src/wasm/interpreter/wasm-interpreter-runtime.cc:56]() |
| `--wasm-tier-mask-for-testing` | Bitmask: which function indices use Turboshaft [test/unittests/wasm/module-generation-fuzztest.cc:87]() |
| `--wasm-debug-mask-for-testing` | Bitmask: which function indices use debug Liftoff [test/unittests/wasm/module-generation-fuzztest.cc:90]() |

Sources: [src/wasm/interpreter/wasm-interpreter.cc:44-57](), [src/wasm/interpreter/wasm-interpreter-runtime.cc:56-60](), [test/unittests/wasm/module-generation-fuzztest.cc:84-92]()

---

# Page: Tooling, Profiling, and Debugging

# Tooling, Profiling, and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/js_protocol.pdl](include/js_protocol.pdl)
- [src/debug/debug-interface.cc](src/debug/debug-interface.cc)
- [src/debug/debug-interface.h](src/debug/debug-interface.h)
- [src/debug/debug.cc](src/debug/debug.cc)
- [src/debug/debug.h](src/debug/debug.h)
- [src/diagnostics/perf-jit.cc](src/diagnostics/perf-jit.cc)
- [src/diagnostics/perf-jit.h](src/diagnostics/perf-jit.h)
- [src/dumpling/OWNERS](src/dumpling/OWNERS)
- [src/dumpling/dumpling-manager.cc](src/dumpling/dumpling-manager.cc)
- [src/dumpling/dumpling-manager.h](src/dumpling/dumpling-manager.h)
- [src/dumpling/object-dumping.cc](src/dumpling/object-dumping.cc)
- [src/dumpling/object-dumping.h](src/dumpling/object-dumping.h)
- [src/inspector/custom-preview.cc](src/inspector/custom-preview.cc)
- [src/inspector/injected-script.cc](src/inspector/injected-script.cc)
- [src/inspector/v8-console-message.cc](src/inspector/v8-console-message.cc)
- [src/inspector/v8-debugger-agent-impl.cc](src/inspector/v8-debugger-agent-impl.cc)
- [src/inspector/v8-debugger-agent-impl.h](src/inspector/v8-debugger-agent-impl.h)
- [src/inspector/v8-debugger-script.cc](src/inspector/v8-debugger-script.cc)
- [src/inspector/v8-debugger-script.h](src/inspector/v8-debugger-script.h)
- [src/inspector/v8-debugger.cc](src/inspector/v8-debugger.cc)
- [src/inspector/v8-heap-profiler-agent-impl.cc](src/inspector/v8-heap-profiler-agent-impl.cc)
- [src/inspector/v8-heap-profiler-agent-impl.h](src/inspector/v8-heap-profiler-agent-impl.h)
- [src/inspector/v8-profiler-agent-impl.h](src/inspector/v8-profiler-agent-impl.h)
- [src/inspector/v8-runtime-agent-impl.cc](src/inspector/v8-runtime-agent-impl.cc)
- [src/inspector/v8-runtime-agent-impl.h](src/inspector/v8-runtime-agent-impl.h)
- [src/logging/code-events.h](src/logging/code-events.h)
- [src/logging/log.cc](src/logging/log.cc)
- [src/logging/log.h](src/logging/log.h)
- [src/objects/function-kind.h](src/objects/function-kind.h)
- [src/profiler/profiler-listener.cc](src/profiler/profiler-listener.cc)
- [src/profiler/profiler-listener.h](src/profiler/profiler-listener.h)
- [src/runtime/runtime-trace.cc](src/runtime/runtime-trace.cc)
- [src/tracing/code-data-source.cc](src/tracing/code-data-source.cc)
- [src/tracing/code-data-source.h](src/tracing/code-data-source.h)
- [src/tracing/code-trace-context.h](src/tracing/code-trace-context.h)
- [src/tracing/perfetto-logger.cc](src/tracing/perfetto-logger.cc)
- [src/tracing/perfetto-logger.h](src/tracing/perfetto-logger.h)
- [test/cctest/test-debug.cc](test/cctest/test-debug.cc)
- [test/cctest/test-unscopables-hidden-prototype.cc](test/cctest/test-unscopables-hidden-prototype.cc)
- [test/inspector/debugger/restore-breakpoint.js](test/inspector/debugger/restore-breakpoint.js)
- [test/inspector/debugger/set-breakpoint-by-url-in-broken-script-expected.txt](test/inspector/debugger/set-breakpoint-by-url-in-broken-script-expected.txt)
- [test/inspector/debugger/set-breakpoint-by-url-in-broken-script.js](test/inspector/debugger/set-breakpoint-by-url-in-broken-script.js)
- [test/inspector/heap-profiler/sampling-heap-profiler-call-stack-expected.txt](test/inspector/heap-profiler/sampling-heap-profiler-call-stack-expected.txt)
- [test/inspector/heap-profiler/sampling-heap-profiler-call-stack.js](test/inspector/heap-profiler/sampling-heap-profiler-call-stack.js)
- [test/inspector/runtime/add-binding-expected.txt](test/inspector/runtime/add-binding-expected.txt)
- [test/inspector/runtime/add-binding.js](test/inspector/runtime/add-binding.js)
- [test/unittests/dumpling/dumpling-unittest.cc](test/unittests/dumpling/dumpling-unittest.cc)
- [test/unittests/objects/global-object-unittest.cc](test/unittests/objects/global-object-unittest.cc)

</details>



This section provides an overview of V8's infrastructure for developer tools, performance analysis, and state inspection. V8 provides a robust suite of tools that allow embedders and developers to debug JavaScript execution, analyze memory usage, and optimize startup performance.

## System Architecture Overview

V8's tooling ecosystem bridges the gap between the high-level JavaScript execution environment and the low-level C++ engine state. The primary entry point for external tools is the **Inspector**, which implements the Chrome DevTools Protocol (CDP).

### Tooling Entity Mapping

The following diagram maps the logical tooling components to their primary C++ implementation classes.

```mermaid
graph TD
    subgraph "External_Tooling_(CDP)"
        CDP_Protocol["CDP Protocol"]
    end

    subgraph "Inspector_Layer"
        V8InspectorImpl["V8InspectorImpl"]
        V8DebuggerAgentImpl["V8DebuggerAgentImpl"]
        V8RuntimeAgentImpl["V8RuntimeAgentImpl"]
        V8HeapProfilerAgentImpl["V8HeapProfilerAgentImpl"]
        V8ProfilerAgentImpl["V8ProfilerAgentImpl"]
    end

    subgraph "Core_Engine_Interface"
        v8_internal_Debug["v8::internal::Debug"]
        v8_internal_HeapProfiler["v8::internal::HeapProfiler"]
        v8_internal_CpuProfiler["v8::internal::CpuProfiler"]
    end

    CDP_Protocol --> V8InspectorImpl
    V8InspectorImpl --> V8DebuggerAgentImpl
    V8InspectorImpl --> V8RuntimeAgentImpl
    V8InspectorImpl --> V8HeapProfilerAgentImpl
    V8InspectorImpl --> V8ProfilerAgentImpl

    V8DebuggerAgentImpl --> v8_internal_Debug
    V8RuntimeAgentImpl --> v8_internal_Debug
    V8HeapProfilerAgentImpl --> v8_internal_HeapProfiler
    V8ProfilerAgentImpl --> v8_internal_CpuProfiler
```
Sources: [src/inspector/v8-inspector-impl.h](), [src/inspector/v8-debugger-agent-impl.cc:35-67](), [src/profiler/heap-profiler.h:28-32](), [src/debug/debug.h:172-185](), [src/inspector/v8-profiler-agent-impl.h]()

## Inspector and Debugger Protocol

The **V8 Inspector** is the central hub for debugging. It implements the Chrome DevTools Protocol (CDP), allowing tools like Chrome DevTools or Node.js to inspect the engine. 

*   **`V8InspectorImpl`**: The main implementation of the inspector interface [src/inspector/v8-inspector-impl.cc]().
*   **`V8DebuggerAgentImpl`**: Manages breakpoints, stepping (Over, Into, Out), and pause states. It interacts with the `v8::debug` interface to control execution [src/inspector/v8-debugger-agent-impl.cc:107-138]().
*   **`V8RuntimeAgentImpl`**: Handles expression evaluation, object inspection, and console integration [src/inspector/v8-runtime-agent-impl.cc]().
*   **Integration**: The inspector communicates with the core `v8::internal::Debug` class to install instrumentation and handle execution breaks [src/debug/debug.cc:172-185]().

For details, see [Inspector and Debugger Protocol](#7.1).

## CPU and Heap Profilers

V8 includes built-in profilers to identify performance bottlenecks and memory leaks.

*   **CPU Profiler**: A sampling profiler that periodically interrupts the engine to record the call stack. It uses `CpuProfiler` and `ProfileGenerator` to build a call tree of `CpuProfileNode` objects [include/v8-profiler.h:83-196]().
*   **Heap Profiler**: Provides snapshots of the JavaScript heap and tracks allocations.
    *   **`HeapSnapshotGenerator`**: Traverses the heap to build a graph of `HeapEntry` (nodes) and `HeapGraphEdge` (references) [src/profiler/heap-snapshot-generator.h:114-153]().
    *   **`AllocationTracker`**: Records memory allocations over time to identify which functions are creating the most garbage [src/profiler/allocation-tracker.cc]().
    *   **Unified Heap**: V8 supports snapshots that include C++ objects managed by `cppgc` (Blink objects) through the `EmbedderNode` and `CppGraphBuilder` [src/heap/cppgc-js/cpp-snapshot.cc:44-94]().

### Profiler Data Structure Mapping

```mermaid
graph LR
    subgraph "Heap_Graph_Entities"
        HeapEntry["HeapEntry"]
        HeapGraphEdge["HeapGraphEdge"]
    end

    subgraph "Profiler_Management"
        HeapProfiler["HeapProfiler"]
        HeapSnapshotGenerator["HeapSnapshotGenerator"]
        AllocationTracker["AllocationTracker"]
        CpuProfiler["CpuProfiler"]
        ProfileGenerator["ProfileGenerator"]
        TickSample["TickSample"]
    end

    HeapProfiler --> HeapSnapshotGenerator
    HeapSnapshotGenerator --> HeapEntry
    HeapEntry --> HeapGraphEdge
    HeapProfiler --> AllocationTracker
    CpuProfiler --> ProfileGenerator
    ProfileGenerator --> TickSample
```
Sources: [src/profiler/heap-snapshot-generator.h:67-133](), [src/profiler/heap-profiler.cc:28-54](), [src/profiler/allocation-tracker.h](), [src/profiler/tick-sample.h:28-32](), [src/profiler/cpu-profiler.h:28-32]()

For details, see [CPU and Heap Profilers](#7.2).

## Snapshot Serialization

To minimize startup time, V8 can serialize its entire heap state (including built-ins and the global context) into a binary blob.

*   **`Serializer` and `Deserializer`**: Base classes for writing and reading the heap graph.
*   **`mksnapshot`**: A tool that executes a bootstrap script and saves the resulting Isolate state into a snapshot blob, often used to embed core JS libraries into the binary.
*   **Code Caching**: The `CodeSerializer` allows serializing the generated machine code for specific scripts to avoid re-parsing and re-compiling on subsequent loads.

For details, see [Snapshot Serialization](#7.3).

## Torque Language and Compiler

**Torque** is V8's domain-specific language used to implement the JavaScript standard library (built-ins). It provides a type-safe way to write low-level code that the Torque compiler translates into **CodeStubAssembler (CSA)** or C++.

*   **Type Safety**: Torque enforces V8's internal type system at compile-time, reducing bugs in built-in functions.
*   **Pipeline**: The Torque compiler parses `.tq` files, performs scope and type analysis, and generates C++ headers and CSA code that is then compiled into the engine.

For details, see [Torque Language and Compiler](#7.4).

## Visualization and Analysis Tools

V8 provides specialized tools for engine developers to inspect the compilation pipeline and performance regressions:

| Tool | Purpose | Primary Files / Entry Points |
| :--- | :--- | :--- |
| **Turbolizer** | Visualizes the TurboFan and Turboshaft optimization phases, showing the sea-of-nodes graph and instruction scheduling. | `tools/turbolizer` |
| **Turbolane** | A log visualizer for V8's internal trace events and optimization decisions. | `tools/turbolane` |
| **perf-bisect.pl** | Bisects performance regressions down to the specific commit responsible by running Wilcoxon Rank-Sum tests. | [tools/perf-bisect.pl:1-85]() |
| **run_perf.py** | Framework for running and measuring performance benchmarks across different engine configurations. | `tools/run_perf.py` |
| **Dumpling** | A differential fuzzing tool that dumps frame information (bytecode offset, function ID, accumulator, arguments, registers) for various frame types (Interpreter, Sparkplug, Maglev, Turbofan). | [src/dumpling/dumpling-manager.h:17-22](), [src/dumpling/dumpling-manager.cc:60-140](), [test/unittests/dumpling/dumpling-unittest.cc:31-65]() |
| **PerfJitLogger** | Logs JIT code events for performance analysis tools like Linux `perf`. It writes code load, move, and debug info events to a `jit-<pid>.dump` file. | [src/diagnostics/perf-jit.h:30-34](), [src/diagnostics/perf-jit.cc:139-182]() |
| **PerfettoLogger** | Logs V8 code events to the Perfetto tracing system, providing detailed information about JavaScript and internal code compilation and execution. | [src/tracing/perfetto-logger.h:28-32](), [src/tracing/perfetto-logger.cc:150-218]() |

### Compilation Data Flow

```mermaid
graph LR
    subgraph "V8_Engine_Core"
        TurboFan_Turboshaft["TurboFan/Turboshaft"]
        Logger_Tracing["Logger/Tracing"]
        DumplingManager["DumplingManager"]
        PerfJitLogger["PerfJitLogger"]
        PerfettoLogger["PerfettoLogger"]
    end

    subgraph "Development_Visualization"
        Turbolizer_Web["Turbolizer Web UI"]
        Turbolane_UI["Turbolane UI"]
        DumplingOutput["Dumpling Output (File/String)"]
        LinuxPerf["Linux perf tool"]
        PerfettoUI["Perfetto UI"]
    end

    TurboFan_Turboshaft -- "JSON Graph Export" --> Turbolizer_Web
    Logger_Tracing -- "v8.log trace JSON" --> Turbolane_UI
    DumplingManager -- "Frame Dumps" --> DumplingOutput
    Logger_Tracing -- "Code Events" --> PerfJitLogger
    PerfJitLogger -- "jit-<pid>.dump" --> LinuxPerf
    Logger_Tracing -- "Code Events" --> PerfettoLogger
    PerfettoLogger -- "Perfetto Trace" --> PerfettoUI
```
Sources: [src/logging/log.cc](), [src/debug/debug-interface.cc:50-67](), [src/dumpling/dumpling-manager.h:83-108](), [src/diagnostics/perf-jit.cc:139-182](), [src/tracing/perfetto-logger.cc:150-218]()

---

# Page: Inspector and Debugger Protocol

# Inspector and Debugger Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/js_protocol.pdl](include/js_protocol.pdl)
- [src/debug/debug-interface.cc](src/debug/debug-interface.cc)
- [src/debug/debug-interface.h](src/debug/debug-interface.h)
- [src/debug/debug.cc](src/debug/debug.cc)
- [src/debug/debug.h](src/debug/debug.h)
- [src/inspector/custom-preview.cc](src/inspector/custom-preview.cc)
- [src/inspector/injected-script.cc](src/inspector/injected-script.cc)
- [src/inspector/v8-console-message.cc](src/inspector/v8-console-message.cc)
- [src/inspector/v8-debugger-agent-impl.cc](src/inspector/v8-debugger-agent-impl.cc)
- [src/inspector/v8-debugger-agent-impl.h](src/inspector/v8-debugger-agent-impl.h)
- [src/inspector/v8-debugger-script.cc](src/inspector/v8-debugger-script.cc)
- [src/inspector/v8-debugger-script.h](src/inspector/v8-debugger-script.h)
- [src/inspector/v8-debugger.cc](src/inspector/v8-debugger.cc)
- [src/inspector/v8-heap-profiler-agent-impl.cc](src/inspector/v8-heap-profiler-agent-impl.cc)
- [src/inspector/v8-heap-profiler-agent-impl.h](src/inspector/v8-heap-profiler-agent-impl.h)
- [src/inspector/v8-profiler-agent-impl.h](src/inspector/v8-profiler-agent-impl.h)
- [src/inspector/v8-runtime-agent-impl.cc](src/inspector/v8-runtime-agent-impl.cc)
- [src/inspector/v8-runtime-agent-impl.h](src/inspector/v8-runtime-agent-impl.h)
- [test/cctest/test-debug.cc](test/cctest/test-debug.cc)
- [test/cctest/test-unscopables-hidden-prototype.cc](test/cctest/test-unscopables-hidden-prototype.cc)
- [test/inspector/debugger/restore-breakpoint.js](test/inspector/debugger/restore-breakpoint.js)
- [test/inspector/debugger/set-breakpoint-by-url-in-broken-script-expected.txt](test/inspector/debugger/set-breakpoint-by-url-in-broken-script-expected.txt)
- [test/inspector/debugger/set-breakpoint-by-url-in-broken-script.js](test/inspector/debugger/set-breakpoint-by-url-in-broken-script.js)
- [test/inspector/heap-profiler/sampling-heap-profiler-call-stack-expected.txt](test/inspector/heap-profiler/sampling-heap-profiler-call-stack-expected.txt)
- [test/inspector/heap-profiler/sampling-heap-profiler-call-stack.js](test/inspector/heap-profiler/sampling-heap-profiler-call-stack.js)
- [test/inspector/runtime/add-binding-expected.txt](test/inspector/runtime/add-binding-expected.txt)
- [test/inspector/runtime/add-binding.js](test/inspector/runtime/add-binding.js)
- [test/unittests/objects/global-object-unittest.cc](test/unittests/objects/global-object-unittest.cc)

</details>



The V8 Inspector provides a bridge between V8's internal debugging capabilities and the **Chrome DevTools Protocol (CDP)**. It allows external embedders (like Chrome or Node.js) to debug JavaScript, profile performance, and inspect the heap. The implementation is primarily contained within the `src/inspector` directory and leverages the `src/debug` interface to interact with the V8 engine core.

## Architecture Overview

The Inspector is organized into "Agents," each responsible for a specific domain of the CDP (e.g., `Debugger`, `Runtime`, `Profiler`). These agents are managed by a `V8InspectorSessionImpl`, which represents a single connection to a debugger frontend.

### Key Components and Data Flow

1.  **`V8InspectorImpl`**: The main entry point for the inspector subsystem. It manages contexts and sessions. It holds the `V8Debugger` instance and maps `contextId` to `InspectedContext` [src/inspector/v8-inspector-impl.h:58-68]().
2.  **`V8InspectorSessionImpl`**: Manages the lifecycle of a debugging session and dispatches protocol messages to the appropriate agents via `dispatchProtocolMessage` [src/inspector/v8-inspector-session-impl.cc:386-401]().
3.  **`V8Debugger`**: A high-level wrapper around V8's internal `v8::internal::Debug` class. It implements `v8::debug::DebugDelegate` to receive events like script parsing and exceptions [src/inspector/v8-debugger.h:35-45]().
4.  **Agents**: Implementation of CDP domains (e.g., `V8DebuggerAgentImpl`, `V8RuntimeAgentImpl`, `V8ProfilerAgentImpl`).

### Inspector System Hierarchy

```mermaid
graph TD
    subgraph "Public API Layer [include/v8-inspector.h]"
        V8I["v8_inspector::V8Inspector"]
    end

    subgraph "Inspector Implementation [src/inspector/]"
        V8II["V8InspectorImpl"] --> Session["V8InspectorSessionImpl"]
        Session --> DBAgent["V8DebuggerAgentImpl"]
        Session --> RTAgent["V8RuntimeAgentImpl"]
        Session --> ProfAgent["V8ProfilerAgentImpl"]
        V8II --> V8DB["V8Debugger"]
    end

    subgraph "V8 Core Debug [src/debug/]"
        V8DB --> DBInt["v8::debug (Interface)"]
        DBInt --> DBI["v8::internal::Debug"]
    end

    V8I -- "Implemented by" --> V8II
```
**Sources:** [src/inspector/v8-inspector-impl.h:58-68](), [src/inspector/v8-debugger.h:20-30](), [src/debug/debug-interface.h:50-66]()

---

## V8DebuggerAgentImpl: Breakpoints and Stepping

The `V8DebuggerAgentImpl` handles the `Debugger` domain of the CDP. It manages breakpoints, stepping (Over, Into, Out), and stack trace inspection.

### Breakpoint Management
Breakpoints are mapped from protocol IDs to V8 internal breakpoint IDs. The agent supports multiple breakpoint types, including URL, Regex, and Script Hash [src/inspector/v8-debugger-agent-impl.cc:96-105]().

*   **`setBreakpointByUrl`**: Sets a breakpoint based on a resource URL or regex [src/inspector/v8-debugger-agent-impl.cc:530-550]().
*   **`generateBreakpointId`**: Creates a unique string identifier for the protocol, encoding type, line, and column [src/inspector/v8-debugger-agent-impl.cc:107-119]().

### Execution Control
When V8 hits a breakpoint, it triggers a pause via the `DebugDelegate`. The agent then enters a nested message loop, waiting for protocol commands to resume or step.

| Function | Role |
| :--- | :--- |
| `stepInto` | Instructs V8 to break on the next statement [src/inspector/v8-debugger-agent-impl.cc:834-842](). |
| `stepOver` | Steps over the current statement [src/inspector/v8-debugger-agent-impl.cc:844-852](). |
| `pause` | Forces an immediate interruption of JS execution [src/inspector/v8-debugger-agent-impl.cc:814-824](). |

**Sources:** [src/inspector/v8-debugger-agent-impl.cc:1-120](), [src/inspector/v8-debugger-agent-impl.h:20-40]()

---

## V8RuntimeAgentImpl: Expression Evaluation

The `V8RuntimeAgentImpl` handles the `Runtime` domain, primarily responsible for executing JavaScript expressions in the context of a specific frame or global scope.

### Evaluation Flow
Evaluation is handled by `InjectedScript`, which ensures the code runs with the correct security origin and access to the console API.

1.  **`evaluate`**: Evaluates an expression on the global object [src/inspector/v8-runtime-agent-impl.cc:230-245]().
2.  **`callFunctionOn`**: Calls a function on a specific remote object identified by `objectId` [src/inspector/v8-runtime-agent-impl.cc:121-128]().
3.  **`Side Effect Check`**: Before evaluation, the agent can check for side effects if requested by the `throwOnSideEffect` parameter [src/inspector/v8-runtime-agent-impl.cc:105-112]().

### Entity Association: Runtime Evaluation

```mermaid
sequenceDiagram
    participant CDP as "CDP Client"
    participant RTA as "V8RuntimeAgentImpl"
    participant IS as "InjectedScript"
    participant DB as "v8::debug"

    CDP->>RTA: Runtime.evaluate(expression)
    RTA->>IS: InjectedScript::execute(expression)
    IS->>DB: v8::debug::EvaluateGlobal(expression)
    DB-->>IS: v8::Value (Result)
    IS-->>RTA: protocol::Runtime::RemoteObject
    RTA-->>CDP: JSON Response
```
**Sources:** [src/inspector/v8-runtime-agent-impl.cc:100-150](), [src/inspector/injected-script.cc:74-94](), [src/debug/debug-interface.cc:101-124]()

---

## V8ProfilerAgentImpl: CPU and Heap Profiling

The Profiler Agents interface with V8's sampling profiler and heap profiler to provide performance and memory data.

*   **CPU Profiling**: Managed via `V8ProfilerAgentImpl`. It starts the `v8::CpuProfiler` and collects samples at a defined interval [src/inspector/v8-profiler-agent-impl.h:15-30]().
*   **Heap Profiling**: Managed via `V8HeapProfilerAgentImpl`. It can take heap snapshots or start sampling heap allocations using the `v8::HeapProfiler` API [src/inspector/v8-heap-profiler-agent-impl.cc:20-50]().

**Sources:** [src/inspector/v8-profiler-agent-impl.h:10-35](), [src/inspector/v8-heap-profiler-agent-impl.cc:1-100]()

---

## Integration with V8 Debug Interface

The Inspector does not manipulate the V8 heap or execution state directly. Instead, it uses the `v8::debug` namespace, which provides a stable C++ API for the inspector to interact with `v8::internal` entities.

### Key Interface Functions
*   **`v8::debug::SetInspector`**: Associates a `V8Inspector` instance with a `v8::Isolate` [src/debug/debug-interface.cc:50-59]().
*   **`v8::debug::GetInspector`**: Retrieves the associated inspector from an isolate [src/debug/debug-interface.cc:61-66]().
*   **`v8::debug::SetBreakOnNextFunctionCall`**: Sets a flag in the engine to pause at the entry of the next function call [src/debug/debug-interface.cc:173-178]().

### Code Entity Mapping: Debugger Integration

```mermaid
classDiagram
    class V8Debugger {
        -m_inspector : V8InspectorImpl*
        +enable()
        +setBreakpoint()
        +onPaused()
    }
    class DebugDelegate {
        <<interface>>
        +scriptParsed()
        +exceptionThrown()
    }
    class InternalDebug {
        -isolate_ : Isolate*
        +SetBreakpoint()
        +ClearBreakpoint()
        +PrepareStep()
    }

    V8Debugger --|> DebugDelegate : Implements
    V8Debugger --> InternalDebug : Wraps calls via v8::debug
    InternalDebug : Defined in src/debug/debug.h
    V8Debugger : Defined in src/inspector/v8-debugger.h
    DebugDelegate : Defined in include/v8-inspector.h
```
**Sources:** [src/debug/debug.h:172-185](), [src/inspector/v8-debugger.h:20-50](), [src/debug/debug-interface.h:5-30]()

---

## Console Integration
The `V8Console` class implements the `console.*` methods. When a script calls `console.log()`, the call is intercepted and routed to `V8ConsoleMessageStorage` [src/inspector/v8-console-message.cc:1-10](). If a debugger is attached, these messages are sent as `Runtime.consoleAPICalled` events via the `V8RuntimeAgentImpl` [src/inspector/v8-console-message.cc:140-147]().

**Sources:** [src/inspector/v8-console-message.cc:1-150](), [src/inspector/v8-inspector-impl.h:143-145]()

---

# Page: CPU and Heap Profilers

# CPU and Heap Profilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-primitive.h](include/v8-primitive.h)
- [include/v8-profiler.h](include/v8-profiler.h)
- [src/base/hashing.h](src/base/hashing.h)
- [src/diagnostics/perf-jit.cc](src/diagnostics/perf-jit.cc)
- [src/diagnostics/perf-jit.h](src/diagnostics/perf-jit.h)
- [src/heap/cppgc-js/cpp-snapshot.cc](src/heap/cppgc-js/cpp-snapshot.cc)
- [src/heap/cppgc-js/cpp-snapshot.h](src/heap/cppgc-js/cpp-snapshot.h)
- [src/inspector/v8-profiler-agent-impl.cc](src/inspector/v8-profiler-agent-impl.cc)
- [src/logging/code-events.h](src/logging/code-events.h)
- [src/logging/log.cc](src/logging/log.cc)
- [src/logging/log.h](src/logging/log.h)
- [src/objects/function-kind.h](src/objects/function-kind.h)
- [src/profiler/cpu-profiler.cc](src/profiler/cpu-profiler.cc)
- [src/profiler/cpu-profiler.h](src/profiler/cpu-profiler.h)
- [src/profiler/heap-profiler.cc](src/profiler/heap-profiler.cc)
- [src/profiler/heap-profiler.h](src/profiler/heap-profiler.h)
- [src/profiler/heap-snapshot-common.h](src/profiler/heap-snapshot-common.h)
- [src/profiler/heap-snapshot-generator.cc](src/profiler/heap-snapshot-generator.cc)
- [src/profiler/heap-snapshot-generator.h](src/profiler/heap-snapshot-generator.h)
- [src/profiler/profile-generator-inl.h](src/profiler/profile-generator-inl.h)
- [src/profiler/profile-generator.cc](src/profiler/profile-generator.cc)
- [src/profiler/profile-generator.h](src/profiler/profile-generator.h)
- [src/profiler/profiler-listener.cc](src/profiler/profiler-listener.cc)
- [src/profiler/profiler-listener.h](src/profiler/profiler-listener.h)
- [src/profiler/strings-storage.cc](src/profiler/strings-storage.cc)
- [src/profiler/strings-storage.h](src/profiler/strings-storage.h)
- [src/profiler/symbolizer.h](src/profiler/symbolizer.h)
- [src/profiler/tick-sample.cc](src/profiler/tick-sample.cc)
- [src/profiler/tick-sample.h](src/profiler/tick-sample.h)
- [src/profiler/tracing-cpu-profiler.cc](src/profiler/tracing-cpu-profiler.cc)
- [src/tracing/code-data-source.cc](src/tracing/code-data-source.cc)
- [src/tracing/code-data-source.h](src/tracing/code-data-source.h)
- [src/tracing/code-trace-context.h](src/tracing/code-trace-context.h)
- [src/tracing/perfetto-logger.cc](src/tracing/perfetto-logger.cc)
- [src/tracing/perfetto-logger.h](src/tracing/perfetto-logger.h)
- [src/tracing/traced-value.cc](src/tracing/traced-value.cc)
- [src/tracing/traced-value.h](src/tracing/traced-value.h)
- [test/cctest/test-cpu-profiler.cc](test/cctest/test-cpu-profiler.cc)
- [test/cctest/test-heap-profiler.cc](test/cctest/test-heap-profiler.cc)
- [test/cctest/test-profile-generator.cc](test/cctest/test-profile-generator.cc)
- [test/debugger/regress/regress-485683107.js](test/debugger/regress/regress-485683107.js)
- [test/mjsunit/regress/wasm/regress-406043349.js](test/mjsunit/regress/wasm/regress-406043349.js)
- [test/unittests/heap/cppgc-js/unified-heap-snapshot-unittest.cc](test/unittests/heap/cppgc-js/unified-heap-snapshot-unittest.cc)
- [test/unittests/profiler/heap-snapshot-unittest.cc](test/unittests/profiler/heap-snapshot-unittest.cc)
- [test/unittests/profiler/heap-snapshot-utils.cc](test/unittests/profiler/heap-snapshot-utils.cc)
- [test/unittests/profiler/heap-snapshot-utils.h](test/unittests/profiler/heap-snapshot-utils.h)
- [test/unittests/profiler/strings-storage-unittest.cc](test/unittests/profiler/strings-storage-unittest.cc)

</details>



V8 provides a robust set of profiling tools to analyze execution performance and memory usage. The CPU profiler uses a sampling approach to identify bottlenecks in JavaScript and native code, while the Heap profiler provides detailed snapshots of object retention and allocation tracking to diagnose memory leaks.

## CPU Profiler

The CPU profiler is a sampling profiler that periodically interrupts the V8 thread to record the current call stack. This data is then aggregated into a call tree to identify "hot" functions.

### Core Components and Data Flow

1.  **`CpuProfiler`**: The main entry point that manages the lifecycle of profiling sessions. It coordinates between the `Sampler` and the `ProfileGenerator` [src/profiler/cpu-profiler.h:1]().
2.  **`Sampler`**: A platform-specific component (inheriting from `libsampler::Sampler`) that triggers at a fixed interval to capture the state of the isolate [src/libsampler/sampler.h:1]().
3.  **`TickSample`**: A structure representing a single sample, containing the program counter (PC), stack pointer (SP), and an array of return addresses (the stack trace) [src/profiler/tick-sample.h:1]().
4.  **`ProfileGenerator`**: Processes raw `TickSample` data. It uses a `Symbolizer` to map raw addresses to `CodeEntry` objects [src/profiler/profile-generator.cc:5-22]().
5.  **`CpuProfile`**: The final data structure containing a top-down call tree of `CpuProfileNode` objects [src/profiler/profile-generator.h:1]().

### CPU Profiling Architecture

The following diagram illustrates how samples are collected and transformed into a profile.

**CPU Profiler Data Flow**
```mermaid
graph TD
    subgraph "Execution_Thread"
        A["JS/Wasm_Execution"]
    end

    subgraph "Sampler_Thread"
        B["libsampler::Sampler"] -- "Interrupts" --> A
        A -- "Captures_Stack" --> C["TickSample"]
    end

    subgraph "Profiler_Processing"
        C -- "Added_to" --> D["ProfilerEventsProcessor::AddSample"]
        D -- "Processed_by" --> PG["ProfileGenerator::RecordTickSample"]
        PG -- "Symbolizes_Addresses_with" --> S["Symbolizer"]
        S -- "Maps_PC_to" --> F["CodeEntry"]
        F -- "Builds" --> G["CpuProfileNode_Tree"]
    end

    subgraph "API_Layer"
        G -- "Exposed_as" --> H["v8::CpuProfile"]
        H -- "Consumed_by" --> I["Inspector_Protocol"]
    end
```
Sources: [src/profiler/cpu-profiler.h:1](), [src/profiler/profile-generator.cc:5-22](), [src/libsampler/sampler.h:1](), [src/inspector/v8-profiler-agent-impl.cc:131-143](), [test/cctest/test-cpu-profiler.cc:120-124](), [test/cctest/test-cpu-profiler.cc:145-146]()

### Code Entry and Symbolization
The `CodeEntry` class stores metadata about a piece of executable code, such as the function name, script resource, and line/column information [src/profiler/profile-generator.h:107-150](). When a sample is taken, the profiler looks up the `CodeEntry` using the `InstructionStream` address. For optimized code, the `SourcePositionTable` is used to map the PC offset back to the original source location [src/profiler/profile-generator.cc:26-49]().

The `PerfJitLogger` is a specific implementation of `CodeEventLogger` that writes code events to a `jit-<pid>.dump` file, which can be consumed by performance analysis tools like Linux `perf` [src/diagnostics/perf-jit.cc:196-206](). This logger records events such as code loading, moving, and debug information, including source line and column numbers [src/diagnostics/perf-jit.cc:93-113]().

Sources: [src/profiler/profile-generator.h:107-150](), [src/profiler/profile-generator.cc:26-49](), [src/diagnostics/perf-jit.cc:196-206](), [src/diagnostics/perf-jit.cc:93-113]()

## Heap Profiler

The Heap Profiler allows for inspecting the V8 heap's contents. It supports two primary modes: **Heap Snapshots** (point-in-time state) and **Allocation Tracking** (recording object allocations over time).

### Heap Snapshot Generation
The `HeapSnapshotGenerator` performs a synchronous traversal of the heap to build a graph of nodes (objects) and edges (references) [src/profiler/heap-snapshot-generator.h:1]().

1.  **`HeapSnapshot`**: Represents the graph. It consists of `HeapEntry` (nodes) and `HeapGraphEdge` [src/profiler/heap-snapshot-generator.h:114-133]().
2.  **`HeapEntry`**: Represents an entity from the heap (or a special virtual node like the root). It stores type, name, ID, self-size, and trace node ID [src/profiler/heap-snapshot-generator.h:139-147]().
3.  **`HeapGraphEdge`**: Represents a reference between two `HeapEntry` objects, with a type (e.g., `kProperty`, `kElement`, `kWeak`) and a name or index [src/profiler/heap-snapshot-generator.h:67-77]().
4.  **`HeapProfiler::TakeSnapshot`**: The main entry point for taking a snapshot. It creates a `HeapSnapshot` object and then uses a `HeapSnapshotGenerator` to populate it [src/profiler/heap-profiler.cc:134-168]().
5.  **`HeapSnapshotGenerator::GenerateSnapshot`**: This method orchestrates the snapshot generation. It ensures a clean state by triggering a garbage collection, then iterates over the heap to collect nodes and edges [src/profiler/heap-snapshot-generator.cc:149-158](). The `HeapEntryVerifier` can be used during snapshot generation to check that reported references correspond to actual retaining relationships found by the marking visitor [src/profiler/heap-snapshot-generator.cc:65-77]().

Sources: [src/profiler/heap-snapshot-generator.h:1](), [src/profiler/heap-snapshot-generator.h:114-133](), [src/profiler/heap-snapshot-generator.h:139-147](), [src/profiler/heap-snapshot-generator.h:67-77](), [src/profiler/heap-profiler.cc:134-168](), [src/profiler/heap-snapshot-generator.cc:149-158](), [src/profiler/heap-snapshot-generator.cc:65-77]()

### Unified Heap Snapshots
V8 supports "Unified Heap" snapshots which include objects from the embedder's heap (e.g., Blink's C++ objects managed by `cppgc`). This is handled by `CppGraphBuilderImpl`, which merges the V8 heap graph with the C++ heap graph using "wrapper" nodes to link JavaScript objects to their C++ counterparts [src/heap/cppgc-js/cpp-snapshot.cc:34-91](). The `HeapProfiler` can register `BuildEmbedderGraphCallback`s to allow embedders to contribute their own heap graph information [src/profiler/heap-profiler.h:117-120]().

**Heap Snapshot Entity Mapping**
```mermaid
graph LR
    subgraph "Internal_V8_Heap_Representation"
        iHE["i::HeapEntry"] -- "Represents" --> iHO["i::HeapObject"]
        iHGE["i::HeapGraphEdge"] -- "Represents" --> iPTR["Object_Pointer"]
    end

    subgraph "Public_V8_API_Representation"
        vHGN["v8::HeapGraphNode"] -- "Wraps" --> iHE
        vHGE["v8::HeapGraphEdge"] -- "Wraps" --> iHGE
        vHS["v8::HeapSnapshot"] -- "Contains" --> vHGN
    end

    subgraph "Embedder_C++_Heap_Integration"
        eN["v8::EmbedderGraph::Node"] -- "Links_to" --> iHE
        cppH["cppgc::HeapObjectHeader"] -- "Mapped_by" --> eN
        vHP["v8::HeapProfiler"] -- "Registers_Callback" --> BGC["BuildEmbedderGraphCallback"]
        BGC -- "Builds_Graph_for" --> eN
    end
```
Sources: [src/profiler/heap-snapshot-generator.h:108-130](), [include/v8-profiler.h:83-196](), [src/heap/cppgc-js/cpp-snapshot.cc:41-91](), [src/profiler/heap-profiler.h:117-120]()

### Allocation Tracking
The `AllocationTracker` records allocations by subscribing to allocation events from the `Heap`. It builds an `AllocationTraceTree` to show which call paths are responsible for memory pressure [src/profiler/allocation-tracker.h:1]().

Key functions:
*   `HeapProfiler::StartHeapObjectsTracking`: Enables the allocation observer [src/profiler/heap-profiler.cc:89-91]().
*   `AllocationTracker::AllocationEvent`: Called whenever a new object is allocated [src/profiler/heap-profiler.cc:113]().
*   `HeapProfiler::ObjectMoveEvent`: Notifies the profiler when an object moves in memory, ensuring consistent IDs for moved objects [src/profiler/heap-profiler.cc:111-112](). This is particularly important for native objects, where `HeapProfilerNativeMoveListener` can be used to listen for such events [src/profiler/heap-profiler.h:31-53]().

Sources: [src/profiler/allocation-tracker.h:1](), [src/profiler/heap-profiler.cc:89-91](), [src/profiler/heap-profiler.cc:113](), [src/profiler/heap-profiler.cc:111-112](), [src/profiler/heap-profiler.h:31-53]()

## Integration with Inspector and API

The profiling functionality is exposed to embedders and developers through two main channels:

### v8-profiler.h API
The public API provides C++ classes like `v8::CpuProfiler` and `v8::HeapProfiler`. Embedders use these to programmatically start/stop profiling and serialize the results via the `v8::OutputStream` [include/v8-profiler.h:201-223]().

### Inspector Protocol
The `V8ProfilerAgentImpl` implements the `Profiler` domain of the Chrome DevTools Protocol (CDP). It translates internal V8 profile structures into JSON-serializable protocol objects [src/inspector/v8-profiler-agent-impl.cc:64-98]().

*   **CPU Profiling**: `Profiler.start`, `Profiler.stop`. The agent uses `createCPUProfile` to flatten the internal `CpuProfile` tree into the protocol format [src/inspector/v8-profiler-agent-impl.cc:131-143]().
*   **Heap Profiling**: `HeapProfiler.takeHeapSnapshot`. This calls `HeapProfiler::TakeSnapshot` and streams the data using a specialized JSON writer [src/profiler/heap-profiler.cc:134-168]().

| Feature | Internal Class | Inspector Protocol Method |
| :--- | :--- | :--- |
| CPU Sampling | `CpuProfiler` | `Profiler.start` |
| Heap Snapshot | `HeapSnapshotGenerator` | `HeapProfiler.takeHeapSnapshot` |
| Allocation Tracking | `AllocationTracker` | `HeapProfiler.startTrackingHeapObjects` |
| Sampling Heap Profiler | `SamplingHeapProfiler` | `HeapProfiler.startSampling` |

Sources: [src/inspector/v8-profiler-agent-impl.cc:5-31](), [include/v8-profiler.h:1-50](), [src/profiler/heap-profiler.cc:134-168]()

---

# Page: Snapshot Serialization

# Snapshot Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-value-serializer-version.h](include/v8-value-serializer-version.h)
- [src/api/api-inl.h](src/api/api-inl.h)
- [src/api/api-natives.cc](src/api/api-natives.cc)
- [src/api/api.h](src/api/api.h)
- [src/baseline/baseline-compiler.h](src/baseline/baseline-compiler.h)
- [src/builtins/builtins-arraybuffer.cc](src/builtins/builtins-arraybuffer.cc)
- [src/builtins/builtins-dataview.cc](src/builtins/builtins-dataview.cc)
- [src/builtins/builtins-string.cc](src/builtins/builtins-string.cc)
- [src/execution/local-isolate-inl.h](src/execution/local-isolate-inl.h)
- [src/execution/local-isolate.h](src/execution/local-isolate.h)
- [src/handles/persistent-handles.cc](src/handles/persistent-handles.cc)
- [src/heap/object-stats.cc](src/heap/object-stats.cc)
- [src/heap/object-stats.h](src/heap/object-stats.h)
- [src/heap/read-only-promotion.cc](src/heap/read-only-promotion.cc)
- [src/objects/value-serializer.cc](src/objects/value-serializer.cc)
- [src/objects/value-serializer.h](src/objects/value-serializer.h)
- [src/snapshot/code-serializer.cc](src/snapshot/code-serializer.cc)
- [src/snapshot/code-serializer.h](src/snapshot/code-serializer.h)
- [src/snapshot/deserializer.cc](src/snapshot/deserializer.cc)
- [src/snapshot/deserializer.h](src/snapshot/deserializer.h)
- [src/snapshot/object-deserializer.cc](src/snapshot/object-deserializer.cc)
- [src/snapshot/object-deserializer.h](src/snapshot/object-deserializer.h)
- [src/snapshot/read-only-deserializer.cc](src/snapshot/read-only-deserializer.cc)
- [src/snapshot/read-only-serializer.cc](src/snapshot/read-only-serializer.cc)
- [src/snapshot/serializer-deserializer.h](src/snapshot/serializer-deserializer.h)
- [src/snapshot/serializer.cc](src/snapshot/serializer.cc)
- [test/cctest/compiler/test-concurrent-shared-function-info.cc](test/cctest/compiler/test-concurrent-shared-function-info.cc)
- [test/mjsunit/regress/regress-395028748.js](test/mjsunit/regress/regress-395028748.js)
- [test/mjsunit/regress/regress-461531861.js](test/mjsunit/regress/regress-461531861.js)
- [test/mjsunit/regress/regress-499527555-2.js](test/mjsunit/regress/regress-499527555-2.js)
- [test/mjsunit/regress/regress-499527555.js](test/mjsunit/regress/regress-499527555.js)
- [test/mjsunit/regress/wasm/regress-502624513.js](test/mjsunit/regress/wasm/regress-502624513.js)
- [tools/heap-stats/categories.js](tools/heap-stats/categories.js)
- [tools/heap-stats/global-timeline.js](tools/heap-stats/global-timeline.js)

</details>



V8 uses a snapshot system to significantly reduce startup time. Instead of bootstrapping the entire JavaScript environment (creating global objects, installing builtins, and parsing standard libraries) every time an `Isolate` starts, V8 serializes the state of a fully initialized heap into a binary blob. During startup, this blob is deserialized to reconstruct the heap nearly instantaneously.

The snapshot system supports several types of data:
*   **Startup Snapshot:** The base state of an `Isolate`.
*   **Read-Only Snapshot:** Shared immutable objects (like `Map`s for core types and common strings).
*   **Context Snapshot:** The state of a specific `v8::Context`.
*   **Code Serializer:** Used for script caching (bytecode and metadata) to avoid re-parsing/re-compiling scripts.

## Core Architecture: Serializer and Deserializer

The snapshot system is built on a base-class hierarchy that implements a custom bytecode-based serialization format.

### The Serializer
The `Serializer` class [src/snapshot/serializer.cc:34-61]() and its subclasses traverse the heap starting from a set of "roots". It converts the object graph into a stream of bytes (the "sink").

*   **Object Traversal:** It uses an `ObjectSerializer` to visit fields. If an object has already been serialized, a "back-reference" is emitted [src/snapshot/serializer.cc:209-216]().
*   **Bytecode Generation:** The serializer emits specific bytecodes (e.g., `kNewObject`, `kBackref`, `kRootArray`) that the deserializer later interprets to reconstruct objects.
*   **Deferred Objects:** Some objects cannot be serialized immediately (e.g., to avoid deep recursion or handle specific dependencies). These are pushed to a `deferred_objects_` queue [src/snapshot/serializer.cc:148-159]().

### The Deserializer
The `Deserializer` class [src/snapshot/deserializer.cc:31-52]() reads the bytecode stream and reconstructs the heap.

*   **Slot Accessors:** V8 uses `SlotAccessorForHeapObject` and `SlotAccessorForRootSlots` [src/snapshot/deserializer.cc:54-172]() to write deserialized pointers into object fields in a GC-safe manner.
*   **Post-Processing:** After the raw memory is filled, `PostProcessNewObjects()` is called to handle fixups that couldn't be performed during the initial pass.

### Class Hierarchy
| Class | Role |
| :--- | :--- |
| `Serializer` | Base class for all serializers [src/snapshot/serializer.cc:34](). |
| `StartupSerializer` | Serializes the `Isolate` heap [src/snapshot/startup-serializer.cc:18](). |
| `ReadOnlySerializer` | Serializes the `ReadOnlySpace` [src/snapshot/read-only-serializer.cc:18](). |
| `ContextSerializer` | Serializes a specific `v8::Context` [src/snapshot/context-serializer.cc:21](). |
| `CodeSerializer` | Serializes `SharedFunctionInfo` and bytecode for caching [src/snapshot/code-serializer.cc:46](). |

**Sources:** [src/snapshot/serializer.cc:34-61](), [src/snapshot/deserializer.cc:31-52](), [src/snapshot/code-serializer.cc:46-50](), [src/snapshot/startup-serializer.cc:18-25](), [src/snapshot/read-only-serializer.cc:18-22](), [src/snapshot/context-serializer.cc:21-25]()

## Data Flow and Serialization Process

The following diagram illustrates the flow from a running Isolate to a serialized blob and back.

### Snapshot Lifecycle Diagram
```mermaid
graph TD
    subgraph "Serialization (mksnapshot / SnapshotCreator)"
        A["Isolate (Running)"] --> B["StartupSerializer"]
        A --> C["ReadOnlySerializer"]
        A --> D["ContextSerializer"]
        B & C & D --> E["SnapshotData / SnapshotByteSink"]
        E --> F["Embedded Blob (Binary)"]
    end

    subgraph "Deserialization (Isolate::Init)"
        F --> G["SnapshotByteSource"]
        G --> H["ReadOnlyDeserializer"]
        G --> I["StartupDeserializer"]
        G --> J["ContextDeserializer"]
        H --> K["ReadOnlyHeap"]
        I --> L["Isolate::heap_"]
        J --> M["v8::Context"]
    end
    
    K --> L
    L --> M
```
**Sources:** [src/snapshot/serializer.cc:161-196](), [src/snapshot/read-only-deserializer.cc:161-191](), [test/cctest/test-serialize.cc:123-134](), [src/execution/isolate.cc:125-131]()

## Read-Only Snapshot and Static Roots

The `ReadOnlySerializer` [src/snapshot/read-only-serializer.cc:18]() is unique because it handles objects that are shared across all Isolates in a process.

### Static Roots Optimization
When `V8_STATIC_ROOTS_BOOL` is enabled [src/objects/objects-inl.h:153](), V8 ensures that certain core objects (like `undefined`, `null`, and common `Map`s) always reside at the exact same virtual memory address.
*   **Identification:** Core objects are identified via `StaticReadOnlyRoot` constants [src/objects/objects-inl.h:158-159]().
*   **Initialization:** During deserialization, `ReadOnlyDeserializer` [src/snapshot/read-only-deserializer.cc:18]() uses the pre-calculated addresses to map these roots without needing to read their addresses from the snapshot blob if they are part of the static roots table.

### Pre-processing
Certain objects require modification before they can be serialized to a read-only snapshot. The `ReadOnlySerializer` handles:
*   **External Pointer Encoding:** Converting raw C++ pointers into indices that can be re-linked to `ExternalReference` entries during deserialization [src/snapshot/read-only-serializer.cc:100-110]().
*   **Code Object Cleaning:** Clearing transient state in `Code` objects [src/snapshot/read-only-serializer.cc:130-140]().

**Sources:** [src/snapshot/read-only-serializer.cc:18-110](), [src/snapshot/read-only-deserializer.cc:18-50](), [src/objects/objects-inl.h:153-165]()

## Code Serializer (Script Caching)

The `CodeSerializer` [src/snapshot/code-serializer.cc:46]() allows V8 to store the result of parsing and compilation on disk.

### Key Functions
*   **`CodeSerializer::Serialize`**: The entry point for serializing a `SharedFunctionInfo` (SFI) [src/snapshot/code-serializer.cc:51-105]().
*   **`SerializeObjectImpl`**: Handles the logic for specific object types. For example, it prevents serializing `Script` host-defined options to avoid bloating the cache [src/snapshot/code-serializer.cc:137-168]().
*   **Bytecode Handling**: It ensures that only necessary information is stored. If an SFI has `DebugInfo` with instrumented bytecode, it restores the original bytecode before serialization [src/snapshot/code-serializer.cc:183-188]().

### Data Flow: Script Caching
```mermaid
sequenceDiagram
    participant E as Embedder (api.cc)
    participant CS as CodeSerializer
    participant SFI as SharedFunctionInfo
    participant SD as SerializedCodeData

    E->>CS: Serialize(isolate, sfi)
    CS->>SFI: VisitRootPointer
    CS->>CS: SerializeDeferredObjects()
    CS->>SD: new SerializedCodeData(sink_data)
    SD-->>E: return ScriptCompiler::CachedData
```
**Sources:** [src/snapshot/code-serializer.cc:51-119](), [src/api/api-natives.cc:140]()

## The mksnapshot Tool

The `mksnapshot` tool is a standalone utility that uses `SnapshotCreator` to generate the embedded blob included in the V8 binary.

1.  **Isolate Initialization:** It starts a fresh Isolate and initializes it without a snapshot [test/cctest/test-serialize.cc:108-110]().
2.  **Builtin Installation:** It initializes all builtins via the `Bootstrapper` [src/execution/isolate.cc:79-81]().
3.  **Serialization:** It invokes the `StartupSerializer` [src/snapshot/startup-serializer.cc:18]() and `ReadOnlySerializer` [src/snapshot/read-only-serializer.cc:18]().
4.  **Blob Generation:** It outputs the serialized bytes as a byte array (e.g., `v8_Default_embedded_blob_code_`) which is linked into the binary [src/execution/isolate.cc:181-184]().

**Sources:** [src/execution/isolate.cc:79-184](), [test/cctest/test-serialize.cc:101-111](), [src/snapshot/startup-serializer.cc:18](), [src/snapshot/read-only-serializer.cc:18]()

---

# Page: Torque Language and Compiler

# Torque Language and Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/objects/literal-objects-inl.h](src/objects/literal-objects-inl.h)
- [src/objects/literal-objects.h](src/objects/literal-objects.h)
- [src/objects/literal-objects.tq](src/objects/literal-objects.tq)
- [src/objects/prototype-info-inl.h](src/objects/prototype-info-inl.h)
- [src/objects/prototype-info.h](src/objects/prototype-info.h)
- [src/objects/prototype-info.tq](src/objects/prototype-info.tq)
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
- [test/unittests/torque/torque-unittest.cc](test/unittests/torque/torque-unittest.cc)

</details>



Torque is a domain-specific language (DSL) designed for V8 to allow developers to write type-safe built-in functions. It acts as a higher-level abstraction over the **Code Stub Assembler (CSA)**, providing a syntax similar to TypeScript while generating efficient C++ and CSA code. Torque addresses the complexity and error-proneness of writing raw CSA by introducing a strong static type system and structured control flow.

## Torque Compiler Pipeline

The Torque compiler processes `.tq` files through a multi-stage pipeline to generate the necessary glue code and assembly instructions for V8 builtins.

### 1. Parser and Type Checker
The compiler first parses Torque source files into an Abstract Syntax Tree (AST) [src/torque/torque-parser.cc:5-23](). The type checker then validates the code against V8's internal type hierarchy. Torque supports sophisticated type features including:
*   **Union Types**: e.g., `type JSAny = JSPrimitive | JSReceiver` [src/builtins/base.tq:102-102]().
*   **Generics**: Used for reusable logic across different types, such as `WeakToStrong<T: type>` [src/builtins/base.tq:76-76]().
*   **Special Types**: Includes `void`, `never`, and `constexpr` types for compile-time constants [src/builtins/base.tq:32-35]().
*   **Tagged Values**: Explicit support for V8's tagged pointer system, distinguishing between `Smi`, `HeapObject`, and `WeakHeapObject` [src/builtins/base.tq:37-50]().

The parsing process involves an `EarleyParser` [src/torque/torque-parser.cc:21-21]() which constructs the AST nodes defined in `src/torque/ast.h` [src/torque/ast.h:101-110](). The `DeclarationVisitor` [src/torque/declaration-visitor.h:20-20]() and `TypeVisitor` [src/torque/type-visitor.cc:20-20]() then populate the `GlobalContext` [src/torque/global-context.h:20-20]() with declarations and type information.

### 2. Code Generation
Torque does not emit machine code directly. Instead, it generates:
*   **CSA Macros**: C++ code that utilizes the `CodeStubAssembler` API to build Turbofan graphs. This is encapsulated in the `TorqueGeneratedExportedMacrosAssembler` class [src/codegen/code-stub-assembler.h:48-48](). The `CSAGenerator` [src/torque/csa-generator.h:19-19]() is responsible for this.
*   **C++ Headers**: Definitions for builtins and interface descriptors, such as `torque-generated/builtin-definitions.h` [src/builtins/builtins-definitions.h:12-12](). The `ImplementationVisitor` [src/torque/implementation-visitor.h:20-20]() handles the generation of these files, including `.h` and `.cc` files for CSA and class definitions [src/torque/implementation-visitor.cc:90-152]().
*   **Boilerplate**: Integration code that connects Torque-defined builtins to the V8 runtime and bootstrapper.

### Data Flow Diagram

The following diagram illustrates how a `.tq` file is transformed into executable code within V8.

**Torque Compilation and Execution Flow**
```mermaid
graph TD
    subgraph "Source_Space"
        TQ_File["TQ_File: .tq Source Files"]
    end

    subgraph "Torque_Compiler_Pipeline"
        Parser["Parser: TorqueParser"]
        TypeChecker["TypeChecker: DeclarationVisitor & TypeVisitor"]
        Generator["Generator: ImplementationVisitor (CSAGenerator, CCGenerator)"]
    end

    subgraph "Generated_Code_Space"
        CSA_Gen["CSA_Gen: torque-generated/*-tq-csa.cc"]
        H_Gen["H_Gen: torque-generated/*-tq-csa.h"]
        ClassDef_CC["ClassDef_CC: torque-generated/src/objects/*-tq.inc"]
        ClassDef_H["ClassDef_H: torque-generated/src/objects/*-tq-inl.inc"]
    end

    subgraph "V8_Build_Process"
        CSA_Impl["CSA_Impl: src/codegen/code-stub-assembler.cc"]
        Builtin_Def["Builtin_Def: src/builtins/builtins-definitions.h"]
        Object_H["Object_H: src/objects/*.h"]
        Object_Inl_H["Object_Inl_H: src/objects/*-inl.h"]
    end

    TQ_File --> Parser
    Parser --> TypeChecker
    TypeChecker --> Generator
    Generator --> CSA_Gen
    Generator --> H_Gen
    Generator --> ClassDef_CC
    Generator --> ClassDef_H

    CSA_Gen -- "Included by" --> CSA_Impl
    H_Gen -- "Included by" --> Builtin_Def
    ClassDef_CC -- "Included by" --> Object_H
    ClassDef_H -- "Included by" --> Object_Inl_H
    
    CSA_Impl -- "Compiles to" --> MachineCode["MachineCode: Native Builtin Code"]
```
Sources: [src/codegen/code-stub-assembler.h:48-48](), [src/builtins/builtins-definitions.h:12-12](), [src/codegen/code-stub-assembler.cc:79-85](), [src/torque/implementation-visitor.cc:90-152](), [src/torque/csa-generator.h:19-19](), [src/torque/cc-generator.h:19-19](), [src/torque/torque-parser.cc:5-23](), [src/torque/declaration-visitor.h:20-20](), [src/torque/type-visitor.cc:20-20](), [src/torque/global-context.h:20-20](), [src/torque/ast.h:101-110]().

## Language Integration: Torque and CSA

Torque is built on top of the `CodeStubAssembler`. The class `CodeStubAssembler` inherits from `TorqueGeneratedExportedMacrosAssembler`, which contains the C++ implementations of macros defined in Torque [src/codegen/code-stub-assembler.h:70-72]().

### Key Entities and Relationships

| Torque Concept | Code Entity / Implementation | Purpose |
| :--- | :--- | :--- |
| `macro` | `CodeStubAssembler::MethodName` | Reusable snippets of CSA code [src/codegen/code-stub-assembler.h:154-156](). |
| `builtin` | `Builtin::kName` | Entry points for JS-callable or internal functions [src/builtins/builtins-definitions.h:31-36](). |
| `runtime` | `Runtime::kName` | Bridges to complex C++ logic in the runtime system [src/runtime/runtime.h:20-29](). |
| `extern macro` | `CodeStubAssembler::Method` | Hand-written CSA logic exposed to Torque [src/codegen/code-stub-assembler.h:178-183](). |
| `extern class` | C++ class definition | Defines the layout of C++ objects for Torque's type system [src/objects/literal-objects.tq:6-11](). |
| `bitfield struct` | C++ bitfield struct | Defines bitfield layouts for C++ structs [src/objects/prototype-info.tq:5-7](). |
| `const` | C++ `constexpr` or `static const` | Defines compile-time constants [src/objects/prototype-info.tq:9-10](). |

### Type Mapping
Torque types map directly to `TNode<T>` types in CSA. For example, a Torque `Smi` maps to `TNode<Smi>` [src/builtins/base.tq:40-40](). Torque also supports raw machine types like `intptr` (mapping to `TNode<IntPtrT>`) and `float64` (mapping to `TNode<Float64T>`) [src/builtins/base.tq:128-133](). The `TypeOracle` [src/torque/type-oracle.h:20-20]() manages the V8 type hierarchy and provides methods for type checking and conversion.

**Entity Association: Torque to C++**
```mermaid
graph LR
    subgraph "Torque_Language_Space"
        T_Macro["macro Convert<To, From>"]
        T_Builtin["builtin ArrayJoin"]
        T_Type["type TaggedIndex"]
        T_ExternClass["extern class ObjectBoilerplateDescription"]
        T_BitfieldStruct["bitfield struct PrototypeInfoFlags"]
        T_Const["const kPrototypeInfoCachedHandlerCount"]
    end

    subgraph "CPP_Code_Entity_Space"
        C_CSA["CodeStubAssembler::Convert"]
        C_Enum["Builtin::kArrayJoin"]
        C_TNode["TNode<TaggedIndex>"]
        C_ClassDef["class ObjectBoilerplateDescription"]
        C_BitfieldStructDef["struct PrototypeInfoFlags"]
        C_ConstDef["static const int kPrototypeInfoCachedHandlerCount"]
    end

    T_Macro -.->|Generates| C_CSA
    T_Builtin -.->|Mapped to ID| C_Enum
    T_Type -.->|Represented as| C_TNode
    T_ExternClass -.->|Generates C++ class layout| C_ClassDef
    T_BitfieldStruct -.->|Generates C++ bitfield struct| C_BitfieldStructDef
    T_Const -.->|Generates C++ constant| C_ConstDef
```
Sources: [src/builtins/base.tq:41-42](), [src/codegen/code-stub-assembler.h:154-156](), [src/builtins/builtins-definitions.h:12-12](), [src/objects/literal-objects.tq:6-11](), [src/objects/literal-objects.h:73-78](), [src/objects/prototype-info.tq:5-7](), [src/objects/prototype-info.h:99-99](), [src/objects/prototype-info.tq:9-10](), [src/objects/prototype-info.h:70-77](), [src/torque/type-oracle.h:20-20]().

## Implementation of Builtins

Torque is used for high-performance builtins, including array manipulations and WebAssembly integration [src/builtins/base.tq:1-30]().

### Builtin Definitions
Builtins are declared in Torque and registered in `src/builtins/builtins-definitions.h`. Torque-generated builtins typically fall into these categories:
*   **TFJ (Turbofan JS)**: Builtins with JS linkage (callable as JavaScript functions) [src/builtins/builtins-definitions.h:31-32]().
*   **TFC (Turbofan CodeStub)**: Builtins with CodeStub linkage and custom descriptors [src/builtins/builtins-definitions.h:35-36]().
*   **TFS (Turbofan Stub)**: Internal stubs with CodeStub linkage [src/builtins/builtins-definitions.h:33-34]().

### Interface Descriptors
Every Torque builtin requires an `InterfaceDescriptor` to define its call interface (registers used for parameters and return values) [src/codegen/interface-descriptors.h:24-25](). Torque automatically generates these descriptors for `TFC` builtins using the `TORQUE_BUILTIN_LIST_TFC` macro [src/codegen/interface-descriptors.h:20-22]().

### Interaction with Runtime
When logic is too complex for CSA, Torque calls into the C++ runtime. For instance, `IncrementUseCounter` is a runtime function accessible from Torque [src/builtins/base.tq:71-71](). Torque uses the `TailCallRuntime` or `CallRuntime` helpers in `CodeStubAssembler` to execute these transitions [src/builtins/builtins-internal-gen.cc:59-60]().

## Error Handling and Debugging
Torque provides built-in support for assertions and debug traps:
*   **Dcheck/Check**: Torque `dcheck` and `check` statements expand to `CodeStubAssembler::Dcheck` and `CodeStubAssembler::Check` [src/codegen/code-stub-assembler.cc:112-143](). These include support for `SourceLocation` to provide better error messages [src/codegen/code-stub-assembler.cc:115-115]().
*   **Debug Traps**: The compiler can emit code to trigger a breakpoint on a specific node ID using `v8_flags.csa_trap_on_node`. The `HandleBreakOnNode` function in `CodeStubAssembler` manages this behavior [src/codegen/code-stub-assembler.cc:87-110]().

Sources:
* [src/codegen/code-stub-assembler.cc:79-167]()
* [src/codegen/code-stub-assembler.h:69-80]()
* [src/builtins/builtins-definitions.h:29-52]()
* [src/builtins/base.tq:32-146]()
* [src/codegen/interface-descriptors.h:20-25]()
* [src/builtins/builtins-internal-gen.cc:36-81]()
* [src/objects/literal-objects.tq:6-11]()
* [src/objects/literal-objects.h:73-78]()
* [src/objects/prototype-info.tq:5-7]()
* [src/objects/prototype-info.h:99-99]()
* [src/objects/prototype-info.tq:9-10]()
* [src/objects/prototype-info.h:70-77]()
* [src/torque/implementation-visitor.cc:90-152]()
* [src/torque/csa-generator.h:19-19]()
* [src/torque/cc-generator.h:19-19]()
* [src/torque/torque-parser.cc:5-23]()
* [src/torque/declaration-visitor.h:20-20]()
* [src/torque/type-visitor.cc:20-20]()
* [src/torque/global-context.h:20-20]()
* [src/torque/ast.h:101-110]()
* [src/torque/type-oracle.h:20-20]()

---

# Page: Glossary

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