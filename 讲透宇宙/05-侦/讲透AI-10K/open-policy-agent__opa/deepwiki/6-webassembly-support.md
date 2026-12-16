<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 6 WebAssembly Support · fetched 2026-11-19 -->

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/optimizations.go](internal/compiler/wasm/optimizations.go)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [wasm/Dockerfile](wasm/Dockerfile)
- [wasm/Makefile](wasm/Makefile)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/lib/math.h](wasm/src/lib/math.h)
- [wasm/src/lib/wctype.h](wasm/src/lib/wctype.h)
- [wasm/src/libc++/__config_site](wasm/src/libc++/__config_site)
- [wasm/src/libc++/__threading_support](wasm/src/libc++/__threading_support)
- [wasm/src/libc++/hash.cc](wasm/src/libc++/hash.cc)
- [wasm/src/libc++/minimal.cc](wasm/src/libc++/minimal.cc)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test.c](wasm/tests/test.c)

</details>



## Purpose and Scope

This document describes the WebAssembly (Wasm) support in the Open Policy Agent (OPA), detailing how Rego policies are compiled to WebAssembly modules and how these modules are executed. It covers the architecture, the compilation pipeline from Rego to WASM, the C/C++ runtime library, and integration points.

This is a high-level overview. For deep technical details, see the following child pages:
- [WASM Compilation Pipeline](#6.1) — Details on the IR Planner (`planner.go`), Intermediate Representation (`ir.go`), and the WASM Compiler (`wasm.go`).
- [WASM Runtime](#6.2) — Details on the `opa.wasm` C/C++ runtime, memory management (`opa_malloc`), and the evaluation entry point.
- [WASM Built-in Functions](#6.3) — Details on the implementation of built-in functions in C/C++ and the host dispatch mechanism.
- [WASM Integration](#6.4) — Details on `wasmtime-go` integration, SDK usage, and the plugin system.

## System Architecture

The OPA WebAssembly system bridges the high-level Rego language with low-level binary execution. The process involves translating Rego AST into a flat Intermediate Representation (IR), which is then compiled into WASM bytecode that links against a pre-compiled C/C++ runtime.

### Rego to WASM Entity Mapping

The following diagram maps natural language concepts to the specific code entities that implement them.

**Rego to WASM Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["Rego Policy"]
        Intermediate["Intermediate Representation"]
        Binary["WASM Binary"]
        Host["Host Integration"]
    end

    subgraph "Code Entity Space"
        Planner["internal/planner/Planner"]
        IRPolicy["v1/ir/Policy"]
        WasmCompiler["internal/compiler/wasm/Compiler"]
        OpaWasm["internal/compiler/wasm/opa/opa.wasm"]
        WasmTime["wasmtime-go (external)"]
    end

    Policy --> Planner
    Planner --> IRPolicy
    IRPolicy --> WasmCompiler
    WasmCompiler --> OpaWasm
    OpaWasm --> Host
    Host --> WasmTime
```
Sources: [internal/planner/planner.go:32-50](), [internal/compiler/wasm/wasm.go:27-79](), [internal/compiler/wasm/opa/opa.go:5-21]()

## IR Planner

Before compilation to WASM, Rego policies are transformed into a simplified Intermediate Representation (IR). The `planner.Planner` (defined in `internal/planner/planner.go`) is responsible for this stage. It processes a `QuerySet` [internal/planner/planner.go:21-25]() and a set of `ast.Module` objects to produce an `ir.Policy` [v1/ir/ir.go:1-50]().

The planner performs several critical tasks:
1.  **Rule Organization**: It builds a trie of functions based on package paths [internal/planner/planner.go:134-161]().
2.  **Variable Mapping**: It maps Rego variables to flat IR `Local` slots [internal/planner/planner.go:76-79]().
3.  **Built-in Resolution**: It identifies which built-in functions are required (`externs`) and which are provided by the environment (`decls`) [internal/planner/planner.go:38-39]().

For details, see [WASM Compilation Pipeline](#6.1).

## WASM Compiler

The `wasm.Compiler` (defined in `internal/compiler/wasm/wasm.go`) translates the `ir.Policy` into a functional WebAssembly module. It does not compile from scratch; instead, it uses a pre-compiled base module called `opa.wasm` [internal/compiler/wasm/opa/opa.wasm:1-13]() as a template.

The compiler performs the following:
- **String Interning**: Static strings from the policy are embedded into the WASM data segments [internal/compiler/wasm/wasm.go:35-45]().
- **Function Translation**: IR instructions are mapped to WASM opcodes using the `internal/wasm/instruction` package [internal/compiler/wasm/wasm.go:18-20]().
- **ABI Versioning**: It exports `opa_wasm_abi_version` (Major: 1, Minor: 3) to ensure compatibility with host runtimes [internal/compiler/wasm/wasm.go:28-33]().

Sources: [internal/compiler/wasm/wasm.go:1-80](), [internal/compiler/wasm/opa/opa.go:12-21]()

## WASM Runtime (C/C++ Library)

The core of OPA's WASM support is a C/C++ runtime library located in the `wasm/src/` directory. This library provides the fundamental data structures and memory management required for policy evaluation.

### Memory and Value Management
The runtime implements a custom memory allocator (`opa_malloc` and `opa_free`) [wasm/src/malloc.c:134-150]() and a comprehensive value system. Every Rego value (Object, Array, Set, Number, etc.) is represented as an `opa_value` struct [wasm/src/value.h:27-30]().

**WASM Runtime Entry Points**
```mermaid
classDiagram
    class OpaWasmRuntime {
        +opa_malloc(size)
        +opa_free(ptr)
        +opa_eval(ctx)
        +opa_value_parse(json)
        +opa_json_dump(value)
    }
    class MemoryManager {
        +opa_heap_ptr_get()
        +opa_heap_ptr_set(ptr)
        +opa_heap_blocks_stash()
    }
    class ValueSystem {
        +opa_value_add_path()
        +opa_value_remove_path()
        +opa_value_compare()
    }
    OpaWasmRuntime --> MemoryManager : "uses"
    OpaWasmRuntime --> ValueSystem : "manipulates"
```
Sources: [internal/compiler/wasm/opa/opa.wasm:11-12](), [wasm/src/malloc.c:134-150](), [wasm/src/value.h:119-131]()

### Built-in Function Dispatch
The runtime includes native implementations for many built-ins (arithmetic, aggregates, etc.) [internal/compiler/wasm/wasm.go:81-121](). For built-ins not implemented in C, the runtime uses a dispatch mechanism (`opa_builtin0` through `opa_builtin4`) to call back into the host environment [internal/compiler/wasm/opa/opa.wasm:1-2]().

For details, see [WASM Runtime](#6.2) and [WASM Built-in Functions](#6.3).

## Integration and Execution

WASM modules are typically integrated into OPA via the `wasmtime-go` runtime. This allows OPA to execute compiled policies at high speeds outside of the standard Go `topdown` evaluator.

Key integration points include:
- **OPA Build**: The `opa build -t wasm` command triggers the entire pipeline [internal/compiler/wasm/wasm.go:311-322]().
- **SDK**: The OPA Go SDK can load WASM modules for policy evaluation [internal/compiler/wasm/opa/opa.go:19-21]().
- **Embedded Bytecode**: The `internal/compiler/wasm/opa` package embeds the base `opa.wasm` binary using `go:embed` [internal/compiler/wasm/opa/opa.go:12-13]().

For details, see [WASM Integration](#6.4).

## Build System

The WASM library is built using a `Makefile` in the `wasm/` directory [wasm/Makefile:1-5](). It supports both local builds (using `clang` and `wasm-ld`) and Docker-based builds using the `openpolicyagent/opa-wasm-builder` image [wasm/Makefile:10-12]().

Sources: [wasm/Makefile:1-20](), [wasm/Makefile:184-191]()

---

