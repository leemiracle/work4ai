<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 21 Rust Crates and Native Extensions (rust/) · fetched 2026-11-19 -->

# Rust Crates and Native Extensions (rust/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/rust_server/config.py](python/sglang/srt/rust_server/config.py)
- [python/sglang/srt/rust_server/parity.py](python/sglang/srt/rust_server/parity.py)
- [python/sglang/srt/rust_server/server.py](python/sglang/srt/rust_server/server.py)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/sglang-server/Cargo.toml](rust/sglang-server/Cargo.toml)
- [rust/sglang-server/src/api_server/core/prefetch.rs](rust/sglang-server/src/api_server/core/prefetch.rs)
- [rust/sglang-server/src/api_server/http.rs](rust/sglang-server/src/api_server/http.rs)
- [rust/sglang-server/src/api_server/http/app.rs](rust/sglang-server/src/api_server/http/app.rs)
- [rust/sglang-server/src/api_server/http/native_api.rs](rust/sglang-server/src/api_server/http/native_api.rs)
- [rust/sglang-server/src/lib.rs](rust/sglang-server/src/lib.rs)
- [rust/sglang-server/src/message/config.rs](rust/sglang-server/src/message/config.rs)
- [rust/sglang-server/src/message/request.rs](rust/sglang-server/src/message/request.rs)
- [rust/sglang-server/src/multi_modality/worker.rs](rust/sglang-server/src/multi_modality/worker.rs)
- [rust/sglang-server/src/tokenizer_manager/channel.rs](rust/sglang-server/src/tokenizer_manager/channel.rs)
- [rust/sglang-server/src/tokenizer_manager/to_scheduler.rs](rust/sglang-server/src/tokenizer_manager/to_scheduler.rs)
- [rust/sglang-server/src/tokenizer_manager/to_scheduler_tests.rs](rust/sglang-server/src/tokenizer_manager/to_scheduler_tests.rs)
- [rust/sglang-server/src/tokenizer_manager/to_scheduler_types.rs](rust/sglang-server/src/tokenizer_manager/to_scheduler_types.rs)
- [rust/sglang-server/src/tokenizer_manager/to_scheduler_validation.rs](rust/sglang-server/src/tokenizer_manager/to_scheduler_validation.rs)
- [rust/sglang-server/src/tokenizer_manager/wiring.rs](rust/sglang-server/src/tokenizer_manager/wiring.rs)
- [rust/sglang-server/src/utils/runtime.rs](rust/sglang-server/src/utils/runtime.rs)
- [test/registered/e2e/rust_server/test_rust_server_hidden_states_mode.py](test/registered/e2e/rust_server/test_rust_server_hidden_states_mode.py)
- [test/registered/rust/test_rust_server_crash_dump.py](test/registered/rust/test_rust_server_crash_dump.py)
- [test/registered/unit/entrypoints/test_rust_server_dp_ports.py](test/registered/unit/entrypoints/test_rust_server_dp_ports.py)
- [test/registered/unit/multimodal/rust/shared/test_rust_server_extension.py](test/registered/unit/multimodal/rust/shared/test_rust_server_extension.py)

</details>



## Purpose and Scope

This page provides an overview of the workspace crates located in the `rust/` directory of the SGLang repository and explains how they bind into the Python runtime (`python/sglang/srt/rust_server/`) via PyO3 and native extensions [python/sglang/srt/rust_server/server.py:1-10](), [rust/sglang-server/src/lib.rs:1-12](). The Rust workspace contains high-performance components for HTTP/gRPC serving, tokenization and chat template processing, radix tree prefix caching, multimodal tensor pipelines, and API type definitions.

As a parent page, this section outlines the high-level crate architecture and integration mechanisms. For deep technical details on individual crates, see the child pages.

Sources: [python/sglang/srt/rust_server/server.py:1-10](), [rust/sglang-server/src/lib.rs:1-12]()

## Rust Workspace Crates Overview

The `rust/` workspace is structured into several modular crates, each handling specific performance-critical aspects of the serving engine. These crates communicate via typed Rust message passing and expose targeted bindings to Python.

*   `sglang-server`: The multi-threaded Rust frontend (HTTP/gRPC server, tokenizer/detokenizer management, and `CoreHandle` integration) embedded directly inside the Python scheduler process [rust/sglang-server/src/lib.rs:1-12]().
*   `sglang-processor`: Handles tokenization, chat template rendering, and text processing pipelines [rust/sglang-server/Cargo.toml:46-46]().
*   `sglang-api-types`: Defines shared API types, request/response models, and codegen parity definitions [rust/sglang-server/Cargo.toml:82-82]().
*   `sglang-radix-tree`: Implements the native unified radix tree core with PyO3 bindings for prefix caching and memory indexing.
*   `sglang-grpc`: Provides gRPC transport definitions, protocol buffers (`proto/`), and gRPC request management.
*   `sglang-mm`: The pure-Rust core of the multimodal processing pipeline for handling image, video, and audio feature extraction [rust/sglang-server/Cargo.toml:72-75]().
*   `sglang-bench`: Benchmarking tools and load testing utilities implemented in Rust.

**Diagram: Workspace crate dependencies and Python binding architecture**

```mermaid
graph TD
    PythonRuntime["PythonRuntime"] --> PyO3Bindings["PyO3Extensions"]
    PyO3Bindings --> SglangServer["sglang-server"]
    SglangServer --> SglangProcessor["sglang-processor"]
    SglangServer --> SglangMm["sglang-mm"]
    SglangServer --> SglangApiTypes["sglang-api-types"]
    SglangServer --> SglangRadixTree["sglang-radix-tree"]
    SglangServer --> SglangGrpc["sglang-grpc"]
```

Sources: [rust/sglang-server/src/lib.rs:1-12](), [rust/sglang-server/Cargo.toml:46-82]()

## Python Runtime Integration and PyO3 Bindings

The integration between Python and Rust relies on PyO3 (`cdylib`), allowing the Python scheduler process to spin up the embedded Rust server threads [rust/sglang-server/Cargo.toml:15-19](), [rust/sglang-server/src/utils/runtime.rs:1-17](). Configuration objects such as `ServerArgs` and `ModelConfig` are constructed via keyword arguments from Python and validated strictly against Rust structs at boot time [rust/sglang-server/src/message/config.rs:105-112](), [python/sglang/srt/rust_server/config.py:65-81]().

Data transfer across the FFI boundary utilizes zero-copy techniques where possible, such as mapping incoming request text and token ID buffers directly into NumPy arrays or POSIX shared memory segments (`ShmBuffer`) [rust/sglang-server/src/lib.rs:69-97]().

**Diagram: Natural language to code mapping for native runtime components**

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EmbeddedRustServer["Embedded Rust Server Lifecycle"]
        TypedServerConfiguration["Typed Server Configuration"]
        SharedMemoryBufferTransfer["Shared Memory Buffer Transfer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RustServerModule["RustServer"]
        ServerArgsStruct["ServerArgs"]
        ShmBufferClass["ShmBuffer"]
    end

    EmbeddedRustServer --> RustServerModule
    TypedServerConfiguration --> ServerArgsStruct
    SharedMemoryBufferTransfer --> ShmBufferClass
```

Sources: [python/sglang/srt/rust_server/server.py:1-10](), [python/sglang/srt/rust_server/config.py:65-81](), [rust/sglang-server/src/lib.rs:69-97](), [rust/sglang-server/src/message/config.rs:105-112]()

## Child Pages

- [Rust Server Frontend and API Types](#21.1) — Document the `sglang-server` crate (HTTP/gRPC `api_server`, `tokenizer_manager`, message types), `sglang-api-types` codegen/parity tests, and `proto/` definitions.
- [Rust Radix Tree and Processor Crates](#21.2) — Document `sglang-radix-tree` (native unified tree core + PyO3 bindings), `sglang-processor` (tokenizer/chat processing), and `sglang-mm` multimodal crate.

Sources: [rust/sglang-server/src/lib.rs:1-12](), [rust/sglang-server/Cargo.toml:1-83]()

---

