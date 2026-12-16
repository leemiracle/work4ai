<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 2 Protocol and RPC Contract · fetched 2026-11-16 -->

# Protocol and RPC Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/libghidra/session.proto](proto/libghidra/session.proto)
- [proto/tools/regen.py](proto/tools/regen.py)
- [rust/generated/libghidra.rs](rust/generated/libghidra.rs)

</details>



This page provides a high-level overview of the protocol and RPC contract used across `libghidra`. The codebase relies on Protocol Buffers (`.proto`) schemas to define strongly-typed service contracts, request/response payloads, and shared data models for communication between clients (C++, Python, Rust) and the Ghidra Java host extension.

Sources: `proto/tools/regen.py:1-32`, `proto/libghidra/session.proto:7-16`

## RPC Envelope and Error Handling

Communication between remote clients and the Ghidra host occurs via a uniform RPC envelope. Requests are wrapped in an `RpcRequest` container carrying service method identifiers and payload parameters packed using Google's `Any` type, while responses are encapsulated in an `RpcResponse` that standardizes success states, return payloads, and structured error details (`ErrorDetail`).

When errors occur—such as missing programs, invalid arguments, or active background analysis locks—the RPC layer returns standardized error codes (e.g., `not_loaded`, `analysis_running`, `invalid_argument`) allowing cross-language clients to translate failures into native exceptions or `StatusOr<T>` error statuses.

Diagram: RPC Request/Response Envelope Flow
```mermaid
graph TD
    Client["ClientCode (HttpClient / LocalClient)"] -->|BuildsEnvelope| Req["RpcRequest (envelope.proto)"]
    Req -->|HTTP POST /rpc| Dispatcher["RpcDispatcher (Java Host)"]
    Dispatcher -->|RoutesInvocation| Service["ServiceHandler (session.proto / functions.proto)"]
    Service -->|YieldsResultOrError| Resp["RpcResponse (envelope.proto)"]
    Resp -->|DecodesPayload| Client
```
Sources: `rust/generated/libghidra.rs:57-64`, `proto/libghidra/session.proto:17-30`

## Proto Service Definitions

The core protocol is defined across a set of domain-specific `.proto` files located in the `proto/libghidra/` directory. These files partition functionality into cohesive services covering program lifecycle, symbol management, memory manipulation, decompilation, cross-references, and analysis control.

For complete details on individual service definitions, request/response models, and field tags, see [Proto Service Definitions](#2.1).

Sources: `proto/libghidra/session.proto:7-46`, `proto/tools/regen.py:47-48`

## Code Generation Pipeline

To maintain strict protocol synchronization across C++, Java, Python, and Rust, `libghidra` utilizes a centralized code generation pipeline driven by Python automation and pinned toolchains. The build system enforces a strict protoc version requirement (release `29.x`) to ensure that generated stubs match committed runtime dependencies across all supported target languages.

For details on the regeneration script, continuous integration freshness checks, and compiler options, see [Code Generation Pipeline](#2.2).

Diagram: Code Generation and Stub Pipeline
```mermaid
graph TD
    ProtoSchemas["ProtocolSchemas (proto/libghidra/*.proto)"] -->|ExecutesRegen| RegenScript["RegenScript (proto/tools/regen.py)"]
    RegenScript -->|InvokesProtoc| ProtocCompiler["ProtocCompiler (protoc 29.x)"]
    ProtocCompiler --> CppStubs["CppStubs (cpp/generated/libghidra/)"]
    ProtocCompiler --> JavaStubs["JavaStubs (ghidra-extension/src/main/generated/)"]
    ProtocCompiler --> RustStubs["RustStubs (rust/generated/libghidra.rs)"]
    ProtocCompiler --> PythonStubs["PythonStubs (python/src/libghidra/)"]
```
Sources: `proto/tools/regen.py:10-70`, `proto/libghidra/session.proto:1-16`

## Generated Stubs by Language

Each target language consumes the protocol contracts via generated bindings tailored to its idiomatic conventions. C++ generates standard `.pb.h` and `.pb.cc` files, Java compiles multiple files with builder patterns (`*Proto.java`, `*OrBuilder`), Python produces runtime descriptors (`*_pb2.py`), and Rust compiles a unified crate module (`libghidra.rs`).

For details on how generated stubs are structured and consumed within each language ecosystem, see [Generated Stubs by Language](#2.3).

Sources: `rust/generated/libghidra.rs:1-80`, `proto/tools/regen.py:26-31`

---

