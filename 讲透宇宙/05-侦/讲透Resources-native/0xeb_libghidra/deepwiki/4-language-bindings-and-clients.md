<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 4 Language Bindings and Clients · fetched 2026-11-16 -->

# Language Bindings and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/README.md](cpp/README.md)
- [cpp/bindings/python_bindings.cpp](cpp/bindings/python_bindings.cpp)
- [cpp/bindings/rust_bridge.cpp](cpp/bindings/rust_bridge.cpp)
- [cpp/src/local_client.cpp](cpp/src/local_client.cpp)
- [python/src/libghidra/async_client.py](python/src/libghidra/async_client.py)
- [python/src/libghidra/client.py](python/src/libghidra/client.py)
- [python/src/libghidra/local.py](python/src/libghidra/local.py)
- [rust/src/client.rs](rust/src/client.rs)
- [rust/src/local.rs](rust/src/local.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the language bindings and client implementations built on top of the `libghidra` C++ core and RPC protocol. `libghidra` supplies idiomatic clients for Python and Rust, enabling seamless interaction with both live Ghidra instances via HTTP/protobuf (`GhidraClient` / `AsyncGhidraClient`) and offline binary analysis sessions via local C++ bindings (`LocalClient`). 

For deep technical details, implementation specifics, and API references, refer to the child pages:
- [Python Package](#4.1)
- [Rust Crate](#4.2)
- [Headless Launch Support](#4.3)

```mermaid
graph TD
    subgraph "Client Layer"
        PC["GhidraClient / AsyncGhidraClient\n[python/src/libghidra/client.py]()"]
        LP["LocalClient (Python)\n[python/src/libghidra/local.py]()"]
        RC["GhidraClient (Rust)\n[rust/src/client.rs]()"]
        LR["LocalClient (Rust)\n[rust/src/local.rs]()"]
    end
    subgraph "Bindings & Bridge"
        PB["python_bindings.cpp\n[cpp/bindings/python_bindings.cpp]()"]
        RB["rust_bridge.cpp\n[cpp/bindings/rust_bridge.cpp]()"]
    end
    subgraph "Core Backend"
        LC["LocalClient Core\n[cpp/src/local_client.cpp]()"]
        HTTP["HTTP RPC Endpoint\n[/rpc endpoint]()"]
    end
    PC -->|"POST /rpc"| HTTP
        LP --> PB --> LC
    RC -->|"POST /rpc"| HTTP
    LR --> RB --> LC
```
*Sources: [python/src/libghidra/client.py:238-240](), [python/src/libghidra/local.py:161-165](), [rust/src/client.rs:45-50](), [rust/src/local.rs:68-71](), [cpp/bindings/python_bindings.cpp:7-10](), [cpp/bindings/rust_bridge.cpp:7-11](), [cpp/src/local_client.cpp:196-199]()*

---

## 4.1 Python Package

The Python package (`libghidra`) provides both synchronous (`GhidraClient`) [python/src/libghidra/client.py]() and asynchronous (`AsyncGhidraClient`) [python/src/libghidra/async_client.py]() HTTP clients for communicating with a running Ghidra host. Additionally, it exposes offline capabilities through `LocalClient` [python/src/libghidra/local.py](), which bridges directly to the native C++ engine via nanobind extensions [cpp/bindings/python_bindings.cpp]().

For comprehensive documentation on package models, error handling, format detection, CLI tools, and wheel building, see [Python Package](#4.1).

*Sources: [python/src/libghidra/client.py:238-240](), [python/src/libghidra/async_client.py:197-202](), [python/src/libghidra/local.py:161-165](), [cpp/bindings/python_bindings.cpp:7-10]()*

---

## 4.2 Rust Crate

The Rust crate (`libghidra`) offers type-safe access to Ghidra backends using native Rust idioms. It implements a live RPC client over HTTP (`ureq`) [rust/src/client.rs]() and an offline local backend (`LocalClient`) bridging to the C++ core via `cxx` [rust/src/local.rs](). The crate includes automatic retry logic with backoff, serialization mappings, pagination helpers, and comprehensive error mapping [rust/src/client.rs]().

For details on crate layout, `cxx` FFI bridging, dependency management, and feature flags, see [Rust Crate](#4.2).

*Sources: [rust/src/client.rs:45-50](), [rust/src/local.rs:68-71]()*

---

## 4.3 Headless Launch Support

Clients often need to bootstrap and lifecycle-manage headless Ghidra server processes automatically. `libghidra` provides cross-platform headless launch utilities implemented in the C++ core [cpp/src/headless.cpp](), Python wrappers, and Rust helpers. These subsystems use operating system primitives such as job objects and process groups to ensure proper cleanup and orphaned-process prevention.

For details on managing headless processes, startup arguments, and synchronization, see [Headless Launch Support](#4.3).

*Sources: [cpp/src/headless.cpp]()*, [python/src/libghidra/headless.py](), [rust/src/headless.rs]()

---

