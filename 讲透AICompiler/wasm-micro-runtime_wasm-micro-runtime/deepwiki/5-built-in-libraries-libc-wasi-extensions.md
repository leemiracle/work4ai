<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 5 Built-in Libraries (libc, WASI, extensions) · fetched 2026-11-17 -->

# Built-in Libraries (libc, WASI, extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c](core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c)

</details>



The `core/iwasm/libraries/` directory within WAMR provides standard C library implementations, sandboxed system interfaces (WASI), networking extensions, machine learning backends (`wasi-nn`), and debugging or attestation protocols. These built-in libraries bridge WebAssembly modules running inside the interpreter or AOT engine to host environments without requiring a full OS-level user space, maintaining safety, determinism, and sandboxing guarantees.

For full architectural breakdown, refer to the child pages:
- [libc-builtin, libc-emcc, uvwasi](#5.1)
- [libc-wasi and Sandboxed System Primitives](#5.2)
- [Socket API (lib-socket)](#5.3)
- [wasi-nn Machine Learning Backends](#5.4)
- [Debug Engine and lib-rats](#5.5)

```mermaid
graph TD
    subgraph "Natural Language Space: Built-in Libraries"
        A["Built-in C Library"]
        B["WASI System Primitives"]
        C["Socket Extensions"]
        D["Machine Learning (wasi-nn)"]
        E["Debug Engine & Attestation"]
    end

    subgraph "Code Entity Space: WAMR Library Modules"
        F["core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c"]
        G["core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c"]
        H["core/iwasm/libraries/lib-socket/lib_socket.c"]
        I["core/iwasm/libraries/wasi-nn/wasi_nn.c"]
        J["core/iwasm/libraries/debug/gdb_server.c"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-194]()*

---

## 5.1. libc-builtin, libc-emcc, uvwasi

The `libc-builtin` component supplies a minimal set of standard C library functions (such as memory manipulation, string operations, and formatted printing like `_vprintf_wa`) directly within WAMR for embedded environments that lack external sysroots [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:110-120](). Alongside this, `libc-emcc` implements Emscripten-specific environment support to run modules compiled with the Emscripten toolchain, while `uvwasi` provides an alternative system-call backend leveraging libuv.

For detailed documentation on minimal libc wrappers, emscripten compatibility layers, alternative backends, and the `wamr-sdk` sysroot layout, see [libc-builtin, libc-emcc, uvwasi](#5.1).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-194]()*

---

## 5.2. libc-wasi and Sandboxed System Primitives

The `libc-wasi` module implements the WebAssembly System Interface (WASI), offering capability-based sandboxing for file I/O, clocks, environment variables, and command-line arguments. Sandboxed System Primitives (`ssp_config`) enforce strict capability rights on file descriptor tables (`fd tables`) and preopened directories (`preopens`), preventing untrusted Wasm modules from escaping their designated virtual root directories.

For a thorough examination of WASI wrapper structures, fd mapping, capability rights enforcement, and configuration primitives, see [libc-wasi and Sandboxed System Primitives](#5.2).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:6-48]()*

---

## 5.3. Socket API (lib-socket)

To support networked applications, the `lib-socket` library extends WASI functionality by providing Berkeley socket-compatible network operations within WebAssembly. It maps network requests down to the host platform via the `os_socket` abstraction layer, enabling TCP and UDP socket creation, binding, listening, and data transmission.

For code examples, test suites, and detailed usage of socket extensions and platform network abstractions, see [Socket API (lib-socket)](#5.3).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:6-15]()*

---

## 5.4. wasi-nn Machine Learning Backends

The `wasi-nn` library implements the proposed WebAssembly Neural Network standard interface, allowing Wasm guests to execute high-performance machine learning inference. It acts as an abstraction layer over native ML backends such as OpenVINO, TensorFlow Lite (`TFLite`), and `llama.cpp`, managing tensor data allocation and model execution contexts.

For container setups, compilation recipes, backend implementations, and integration tests, see [wasi-nn Machine Learning Backends](#5.4).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:8-17]()*

---

## 5.5. Debug Engine and lib-rats

The debugging engine (`debug`) implements a GDB-compatible remote debugging server protocol, enabling step-through debugging, breakpoint management, and variable inspection for running WebAssembly instances. Additionally, `lib-rats` provides remote attestation functionalities tailored for secure enclaves (such as Intel SGX).

For protocol handshakes, debug server message routing, and remote attestation libraries, see [Debug Engine and lib-rats](#5.5).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:16-22]()*

---

