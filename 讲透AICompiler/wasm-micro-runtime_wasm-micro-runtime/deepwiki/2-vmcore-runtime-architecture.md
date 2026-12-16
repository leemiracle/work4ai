<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 2 VMcore Runtime Architecture · fetched 2026-11-17 -->

# VMcore Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_application.c](core/iwasm/common/wasm_application.c)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)

</details>



## Purpose and Scope

The `core/iwasm` subsystem constitutes the core execution engine of the WebAssembly Micro Runtime (WAMR). It is responsible for parsing WebAssembly binary modules, validating types and structure, instantiating modules into isolated execution contexts, managing linear memories and global states, and executing bytecode or compiled machine code via interpreters or Ahead-of-Time (AOT) engines [core/iwasm/interpreter/wasm_runtime.c:58-70](), [core/iwasm/aot/aot_runtime.c:6-18](). 

This page provides a high-level overview of the WAMR core runtime architecture, connecting module loading, memory structures, execution environments, and runtime modes. For in-depth technical details, refer to the child pages linked throughout this document.

Sources: `core/iwasm/interpreter/wasm_runtime.c:58-70`, `core/iwasm/aot/aot_runtime.c:6-18`

---

## Runtime Architecture Overview

The core runtime manages the full lifecycle of a WebAssembly module—from binary ingestion to function invocation and resource cleanup. The architecture bridges embedder-facing C APIs with internal representation structures like `WASMModule`, `WASMModuleInstance`, and `WASMExecEnv`.

```mermaid
graph TD
    subgraph "Loading Phase"
        BW["Binary / AOT File"] --> WL["wasm_load() / wasm_loader_load() \n core/iwasm/interpreter/wasm_loader.c"]
        WL --> WM["WASMModule struct \n core/iwasm/interpreter/wasm_loader.h"]
    end

    subgraph "Instantiation Phase"
        WM --> INST["wasm_runtime_instantiate() \n core/iwasm/common/wasm_runtime_common.c"]
        INST --> MINST["WASMModuleInstance struct \n core/iwasm/interpreter/wasm_runtime.h"]
    end

    subgraph "Execution Phase"
        MINST --> ENV["WASMExecEnv \n core/iwasm/common/wasm_exec_env.h"]
        ENV --> IC["Classic Interpreter \n core/iwasm/interpreter/wasm_interp_classic.c"]
        ENV --> IF["Fast Interpreter \n core/iwasm/interpreter/wasm_interp_fast.c"]
        ENV --> AOT["AOT Runtime Engine \n core/iwasm/aot/aot_runtime.c"]
    end
```
*Sources: `core/iwasm/interpreter/wasm_loader.c:6-27`, `core/iwasm/interpreter/wasm_runtime.h:22-50`, `core/iwasm/common/wasm_runtime_common.c:115-132`, `core/iwasm/aot/aot_runtime.c:6-44`*

---

## Core Sub-Topics and Child Links

### 2.1 Module Loading and Validation
The module loading stage ingests raw WebAssembly binary buffers or section lists, parsing sections (type, import, function, table, memory, global, export, code, data) and populating the `WASMModule` data structure [core/iwasm/interpreter/wasm_loader.c:6-11](). WAMR supports both a full loader with comprehensive validation and a memory-constrained "mini loader" (`wasm_mini_loader.c`) optimized for small embedded targets.

For details, see [Module Loading and Validation](#2.1).

Sources: `core/iwasm/interpreter/wasm_loader.c:6-11`, `core/iwasm/interpreter/wasm_mini_loader.c:1-25`

### 2.2 Interpreters (Classic and Fast)
WAMR provides two interpreter implementations:
- **Classic Interpreter** (`wasm_interp_classic.c`): A stack-based interpreter using a switch-case or direct threaded dispatch loop, supporting debugging engine hooks and watchpoints [core/iwasm/interpreter/wasm_interp_classic.c:1-35]().
- **Fast Interpreter** (`wasm_interp_fast.c`): Performs bytecode preprocessing to replace raw instruction streams with optimized virtual opcodes or cached operands, significantly improving execution throughput [core/iwasm/interpreter/wasm_interp_fast.c:1-32]().

For details, see [Interpreters (Classic and Fast)](#2.2).

Sources: `core/iwasm/interpreter/wasm_interp_classic.c:1-35`, `core/iwasm/interpreter/wasm_interp_fast.c:1-32`

### 2.3 AOT Runtime and Relocation
The AOT runtime (`aot_runtime.c`) executes compiled native binaries generated by `wamrc`. It handles ELF-formatted AOT module loading, symbol resolution, architecture-specific relocations, and jump table bindings [core/iwasm/aot/aot_loader.c:1-21](), [core/iwasm/aot/aot_runtime.c:118-136](). It also supports Execute-In-Place (XIP) for running code directly from flash memory without copying text sections.

For details, see [AOT Runtime and Relocation](#2.3).

Sources: `core/iwasm/aot/aot_loader.c:1-21`, `core/iwasm/aot/aot_runtime.c:118-136`

### 2.4 Memory Management
Memory management encompasses linear memories (`WASMMemoryInstance`), shared memories across threads, shared heaps, and pluggable memory allocators (`ems`) [core/iwasm/interpreter/wasm_runtime.h:113-166](). Bounds checking is enforced via explicit checks or hardware-accelerated guard pages (`OS_ENABLE_HW_BOUND_CHECK`) utilizing POSIX signal handlers or platform memory protection [core/iwasm/common/wasm_runtime_common.c:178-218]().

For details, see [Memory Management](#2.4).

Sources: `core/iwasm/interpreter/wasm_runtime.h:113-166`, `core/iwasm/common/wasm_runtime_common.c:178-218`

### 2.5 Threads and Execution Environments
The execution environment (`WASMExecEnv`) encapsulates stack boundaries, frame pointers, local execution state, and exception buffers [core/iwasm/aot/aot_runtime.c:25-44](). Strict field offset assertions are maintained between interpreter and AOT frames to allow seamless context sharing [core/iwasm/aot/aot_runtime.c:25-88](). The thread manager coordinates multi-threading clusters, `lib-pthread`, and `wasi-threads`.

For details, see [Threads and Execution Environments](#2.5).

Sources: `core/iwasm/aot/aot_runtime.c:25-88`

### 2.6 Garbage Collection and Reference Types
WAMR implements WebAssembly GC and Reference Types proposals when enabled (`WASM_ENABLE_GC != 0`) [core/iwasm/interpreter/wasm_loader.c:14-17](). This includes internal type representations (`gc_type.h`), managed heap object allocation (`gc_object.h`), reference type tracking, and embedder export bindings (`gc_export.h`) [core/iwasm/common/wasm_runtime_common.c:22-24](), [core/iwasm/aot/aot_runtime.h:13-16]().

For details, see [Garbage Collection and Reference Types](#2.6).

Sources: `core/iwasm/interpreter/wasm_loader.c:14-17`, `core/iwasm/common/wasm_runtime_common.c:22-24`, `core/iwasm/aot/aot_runtime.h:13-16`

---

