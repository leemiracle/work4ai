<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 4 Host Interfaces and Embedding APIs · fetched 2026-11-17 -->

# Host Interfaces and Embedding APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build-scripts/runtime_lib.cmake](build-scripts/runtime_lib.cmake)
- [core/iwasm/common/wasm_native.c](core/iwasm/common/wasm_native.c)
- [doc/embed_wamr.md](doc/embed_wamr.md)
- [doc/embed_wamr_spawn_api.md](doc/embed_wamr_spawn_api.md)
- [product-mini/platforms/android/CMakeLists.txt](product-mini/platforms/android/CMakeLists.txt)
- [product-mini/platforms/darwin/CMakeLists.txt](product-mini/platforms/darwin/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/CMakeLists_minimal.txt](product-mini/platforms/linux-sgx/CMakeLists_minimal.txt)
- [product-mini/platforms/linux/CMakeLists.txt](product-mini/platforms/linux/CMakeLists.txt)
- [product-mini/platforms/vxworks/CMakeLists.txt](product-mini/platforms/vxworks/CMakeLists.txt)
- [product-mini/platforms/windows/CMakeLists.txt](product-mini/platforms/windows/CMakeLists.txt)
- [wamr-compiler/CMakeLists.txt](wamr-compiler/CMakeLists.txt)
- [wamr-sdk/README.md](wamr-sdk/README.md)

</details>



## Purpose and Scope
This section provides a high-level overview of how host applications embed and interact with the WebAssembly Micro Runtime (WAMR). WAMR provides multiple host interfaces and embedding APIs, including the native C runtime API (`wasm_export.h`), the standard WebAssembly C API (`wasm_c_api.h`), native function registration mechanisms (`wasm_native.c`), and foreign function interface (FFI) bindings for higher-level languages such as Python, Go, and Rust. 

As a parent page, this document summarizes the primary embedding surfaces. For granular technical details, implementation specifics, and code samples, refer to the respective child pages.

Sources: [doc/embed_wamr.md:1-7](), [core/iwasm/include/wasm_export.h:1-50]()

---

## 4.1. wasm_export.h Runtime API

The core embedder API defined in `core/iwasm/include/wasm_export.h` governs the primary lifecycle management of WAMR runtime instances. Host applications use these routines to initialize the runtime engine (`wasm_runtime_init` or `wasm_runtime_full_init`), parse and load binary WebAssembly modules (`wasm_runtime_load`), instantiate modules into isolated memory spaces (`wasm_runtime_instantiate`), manage execution environments (`wasm_exec_env_t`), resolve functions (`wasm_runtime_lookup_function`), and execute WAMR workloads (`wasm_runtime_call_wasm`).

```mermaid
graph TD
    Init["wasm_runtime_init()"] --> Load["wasm_runtime_load()"]
    Load --> Inst["wasm_runtime_instantiate()"]
    Inst --> Lookup["wasm_runtime_lookup_function()"]
    Lookup --> ExecEnv["wasm_runtime_create_exec_env()"]
    ExecEnv --> Call["wasm_runtime_call_wasm()"]
```
*Figure 4.1: Core Embedding Life Cycle API Execution Flow*

Sources: [doc/embed_wamr.md:36-117](), [core/iwasm/include/wasm_export.h:1-100]()

For details, see [wasm_export.h Runtime API](#4.1).

---

## 4.2. Standard wasm-c-api Implementation

WAMR implements the W3C standard WebAssembly C API via `core/iwasm/include/wasm_c_api.h` and its internal translation layer. This interface allows embedders to write portable host applications conforming to the official WebAssembly C API specification. It abstracts WAMR internals into standard abstractions such as `wasm_engine_t`, `wasm_store_t`, `wasm_module_t`, `wasm_instance_t`, and `wasm_func_t`, managing strict object ownership and memory lifetimes according to the specification.

Sources: [CMakeLists.txt:168-172](), [product-mini/platforms/linux/CMakeLists.txt:170-174]()

For details, see [Standard wasm-c-api Implementation](#4.2).

---

## 4.3. Native API Export and Registration

Host applications can expose native C functions to executing WebAssembly modules using the native symbol registration subsystem managed by `core/iwasm/common/wasm_native.c`. Host functions are defined using the `NativeSymbol` structure, mapped with type signature strings (e.g., via `EXPORT_WASM_API_WITH_SIG`), and registered into the runtime using `wasm_runtime_register_natives`. The runtime resolves and verifies symbol signatures during module linking.

```mermaid
graph TD
    NativeSym["NativeSymbol struct"] --> Reg["wasm_runtime_register_natives()"]
    Reg --> List["g_native_symbols_list"]
    List --> Resolve["wasm_native_resolve_symbol()"]
    Resolve --> Inv["invokeNative assembly handler"]
```
*Figure 4.2: Native Symbol Registration and Resolution Path*

Sources: [core/iwasm/common/wasm_native.c:22-40](), [core/iwasm/common/wasm_native.c:205-235](), [doc/embed_wamr.md:73-103]()

For details, see [Native API Export and Registration](#4.3).

---

## 4.4. Language Bindings (Go, Python, Rust)

To support integration beyond C/C++, WAMR provides language bindings and FFI wrapper generators. Located under the language binding packages, these wrappers translate high-level language structures into native C calls compatible with `wasm_export.h`. They package the runtime libraries, build configurations, and packaging scripts required to embed execution engines natively into Go, Python, and Rust applications.

Sources: [doc/embed_wamr.md:4-5]()

For details, see [Language Bindings (Go, Python, Rust)](#4.4).

---

