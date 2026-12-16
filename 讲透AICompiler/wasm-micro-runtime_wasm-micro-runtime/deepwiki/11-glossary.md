<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TSC_Charter.md](TSC_Charter.md)
- [build-scripts/config_common.cmake](build-scripts/config_common.cmake)
- [core/config.h](core/config.h)
- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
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
- [doc/build_wamr.md](doc/build_wamr.md)
- [doc/build_wasm_app.md](doc/build_wasm_app.md)
- [doc/pics/vgl_demo2.png](doc/pics/vgl_demo2.png)
- [doc/release_ack.md](doc/release_ack.md)
- [doc/roadmap.md](doc/roadmap.md)
- [doc/security_issue_runbook.md](doc/security_issue_runbook.md)
- [doc/security_need_to_know.md](doc/security_need_to_know.md)
- [gitbook/basics/introduction/wamr_project.md](gitbook/basics/introduction/wamr_project.md)
- [gitbook/home_page.md](gitbook/home_page.md)

</details>



## Purpose and Scope

This page provides precise technical definitions and code pointers for WAMR-specific terms, architectural abstractions, compilation flags, data structures, and runtime subsystems. It bridges high-level architectural concepts to their concrete code entities within the WAMR repository [https://github.com/wasm-micro-runtime/wasm-micro-runtime](https://github.com/wasm-micro-runtime/wasm-micro-runtime).

---

## Core Runtime Architecture Terms

### vmcore
The core runtime library set responsible for loading, validating, instantiating, and executing WebAssembly modules [README.md:31-31](). It provides platform-independent services, memory management, execution engines, and embedding APIs.
* **Code Pointers:** `core/iwasm/` [README.md:31-31](), `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:1-218]()

### iwasm
The standalone reference executable built using `vmcore` that provides a command-line interface and full WASI support [README.md:32-32](). It serves as the primary utility for running Wasm binaries on POSIX, Windows, and embedded operating systems.
* **Code Pointers:** `product-mini/` [README.md:32-32]()

### wamrc
The Ahead-of-Time (AOT) compiler utility that translates WebAssembly binary modules (`.wasm`) into native compiled object files (`.aot`) leveraging the LLVM compiler backend [README.md:33-33]().
* **Code Pointers:** `wamr-compiler/` [README.md:33-33]()

### WASMExecEnv (`exec_env`)
The core execution environment structure containing thread-specific execution state, stack pointers, frame registers, module instance pointers, and suspension flags. It is passed into every compiled AOT function and interpreter loop.
* **Code Pointers:** `core/iwasm/common/wasm_exec_env.h`, `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:25-44]()

### NativeSymbol
A structure that maps a host C function name, signature string, and function pointer, enabling Wasm modules to import and invoke host native functions.
* **Code Pointers:** `core/iwasm/common/wasm_native.h`, `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:224-225]()

---

## Compilation and Execution Modes

### AOT (Ahead-of-Time Compilation)
An execution mode where Wasm bytecode is compiled offline into native machine code by `wamrc`, then loaded and relocated at runtime by the WAMR AOT loader [README.md:31-31](), [README.md:48-49]().
* **Code Pointers:** `core/iwasm/aot/aot_loader.c` [core/iwasm/aot/aot_loader.c:1-218](), `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:1-183]()

### XIP (Execution In Place)
A deployment optimization feature where AOT-compiled modules are executed directly from read-only memory (e.g., flash storage or memory-mapped files) without copying code segments into RAM [README.md:58-58]().
* **Code Pointers:** `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:92-92]()

### Fast Interpreter (`fast-interp`)
An optimized Wasm interpreter that pre-processes bytecode into direct-threaded instruction formats or fast opcodes to reduce decoding overhead and improve execution speed [README.md:43-43](), [README.md:56-56]().
* **Code Pointers:** `core/iwasm/interpreter/wasm_interp_fast.c` [core/iwasm/interpreter/wasm_interp_fast.c:1-224]()

### Classic Interpreter (`classic-interp`)
The standard Wasm interpreter implementing a switch-dispatch loop over raw bytecode stream without preprocessing [README.md:44-44]().
* **Code Pointers:** `core/iwasm/interpreter/wasm_interp_classic.c` [core/iwasm/interpreter/wasm_interp_classic.c:1-148]()

### Multi-Tier JIT
A dynamic runtime feature where execution starts in the Fast JIT or interpreter tier and dynamically tiers up hot functions to the LLVM JIT engine at runtime for near-native performance [README.md:31-31](), [README.md:60-60]().
* **Code Pointers:** `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:211-216]()

### Segue
A JIT compilation optimization and security feature used in LLVM JIT/Fast JIT options to manage control flow transitions and register preservation between host and Wasm execution contexts [build-scripts/config_common.cmake:167-170]().
* **Code Pointers:** `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:167-170]()

---

## Memory and Concurrency Subsystems

### Shared Heap (`WASMSharedHeap`)
A heap memory region shared across multiple threads within a thread cluster, allowing concurrent allocation and data sharing between Wasm threads.
* **Code Pointers:** `core/iwasm/common/wasm_shared_memory.h`, `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:66-72]()

### Cluster
The thread-manager abstraction (`WASMCluster`) that groups multiple threads belonging to the same Wasm application instance for lifecycle management, synchronization, and signal broadcasting.
* **Code Pointers:** `core/iwasm/libraries/thread-mgr/thread_manager.h`

---

## Security and System Interfaces

### SSP (Sandboxed System Primitives)
The foundational security model implemented by WASI to enforce capability-based sandboxing, restricting file system and network access to explicitly pre-opened descriptors.
* **Code Pointers:** `core/iwasm/libraries/libc-wasi/`

### Prestat / Rights
WASI structures representing preopened file statistics (`__wasi_prestat_t`) and capability access rights (`__wasi_rights_t`) governing what operations a Wasm module can perform on a descriptor.
* **Code Pointers:** `core/iwasm/libraries/libc-wasi/`

### EDL / OCALL
Intel Software Guard Extensions (SGX) terms: **EDL** (Enclave Definition Language) defines the interface between the untrusted host and the secure enclave; **OCALL** (Outside Call) represents an execution transition from inside the enclave out to the untrusted host environment.
* **Code Pointers:** `core/shared/platform/sgx/`

---

## Diagram: Natural Language to Code Entity Space (Execution & Compilation)

```mermaid
graph TD
  A[""vmcore Runtime Libraries""] --> B[""core/iwasm/common/wasm_runtime_common.c""]
  C[""iwasm CLI Binary""] --> D[""product-mini/posix/main.c""]
  E[""wamrc Compiler""] --> F[""wamr-compiler/""]
  G[""Fast Interpreter""] --> H[""core/iwasm/interpreter/wasm_interp_fast.c""]
  I[""AOT Runtime""] --> J[""core/iwasm/aot/aot_runtime.c""]
  K[""Multi-Tier JIT""] --> L[""RunningMode Enum in wasm_export.h""]

  style A fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
  style K fill:none,stroke:#000,stroke-width:2px
```
*Sources: `README.md:31-33` [README.md:31-33](), `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:1-218](), `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:211-216]()*

---

## Diagram: Natural Language to Code Entity Space (Runtime Structures)

```mermaid
graph TD
  M[""WASMExecEnv""] --> N[""core/iwasm/common/wasm_exec_env.h""]
  O[""WASMSharedHeap""] --> P[""core/iwasm/common/wasm_shared_memory.h""]
  Q[""NativeSymbol""] --> R[""core/iwasm/common/wasm_native.h""]
  S[""AOTModuleInstance""] --> T[""core/iwasm/aot/aot_runtime.h""]

  style M fill:none,stroke:#000,stroke-width:2px
  style O fill:none,stroke:#000,stroke-width:2px
  style Q fill:none,stroke:#000,stroke-width:2px
  style S fill:none,stroke:#000,stroke-width:2px
```
*Sources: `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:25-73](), `core/iwasm/common/wasm_native.h`*