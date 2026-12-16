<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 3 C++ SDK · fetched 2026-11-16 -->

# C++ SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/libghidra/ghidra.hpp](cpp/include/libghidra/ghidra.hpp)
- [cpp/include/libghidra/models.hpp](cpp/include/libghidra/models.hpp)

</details>



The `cpp/` directory contains the core C++ SDK for `libghidra`, providing typed client interfaces, remote HTTP communication, and an optional embedded local offline analysis and decompiler engine. It acts as the foundational layer for both direct C++ consumers and upper-level language bindings (Python and Rust).

Sources: `cpp/include/libghidra/ghidra.hpp:20-42` []()

## Public API Surface and Models

The public API is exposed through headers in `cpp/include/libghidra/`, anchored by the composite `libghidra::client::IClient` interface [cpp/include/libghidra/ghidra.hpp:23](). Operations return `libghidra::client::StatusOr<T>` to encapsulate either a successful result or an error status code.

Data structures representing programs, functions, symbols, memory blocks, and performance benchmarks are defined as plain-old-data record structs in `models.hpp`. Convenience facades are also provided in the `ghidra::` namespace to streamline client initialization via `ghidra::connect()` and `ghidra::local()` [cpp/include/libghidra/ghidra.hpp:29-41]().

For detailed coverage of the composite interface, service-specific headers, error handling models, and record structures, see [Public API Surface and Models](#3.1).

Sources: `cpp/include/libghidra/models.hpp:1-264` [], `cpp/include/libghidra/ghidra.hpp:20-90` []()

## HttpClient Transport

The remote transport backend is implemented via `HttpClient`, which translates client API calls into HTTP requests sent to a running Ghidra Java host extension. It wraps `cpp-httplib` and manages connection keep-alive, automatic retry policies with exponential backoff and jitter, transport-level diagnostics, and controlled shutdown semantics.

```mermaid
graph TD
    ClientCall["IClient Method Call"] --> HttpClientImpl["HttpClient::Impl"]
    HttpClientImpl --> Serialize["Protobuf / JSON Serialization"]
    Serialize --> HttpTransport["cpp-httplib POST /rpc"]
    HttpTransport --> RemoteHost["Ghidra Java Host Extension"]
```
*Figure: Remote Transport Request Pipeline*

Sources: `cpp/include/libghidra/http.hpp:1-50` [], `cpp/include/libghidra/ghidra.hpp:29-37` []()

For detailed configuration parameters, idempotency rules, retry behaviors, and shutdown policies, see [HttpClient Transport](#3.2).

Sources: `cpp/include/libghidra/http.hpp:1-50` []()

## Local Offline Backend

The local offline backend (`LocalClient`) allows direct, in-process execution of Ghidra's core analysis and decompiler components without requiring a running Java server process. It utilizes address-driven semantics, a Copy-on-Write (CoW) overlay for modifications, a request mutex for thread safety, and an embedded sleigh specification cache.

```mermaid
graph TD
    LocalCall["LocalClient Call"] --> Mutex["Request Mutex"]
    Mutex --> CoW["CoW Overlay"]
    CoW --> DecompilerEngine["Embedded Decompiler Engine"]
    DecompilerEngine --> SleighCache["Sleigh Spec Cache"]
```
*Figure: In-Process Local Execution Flow*

Sources: `cpp/include/libghidra/local.hpp:1-50` [], `cpp/include/libghidra/ghidra.hpp:39-41` []()

For details on local backend semantics, limitations, and state management, see [Local Offline Backend](#3.3).

Sub-topics under the local backend include:
* **Embedded Decompiler Engine**: Initialization (`ghidra_cpp`), project structures, and program listings (`cpp/src/engine`) [cpp/include/libghidra/ghidra.hpp:39-41](). For details, see [Local Offline Backend](#3.3).
* **Arch Adapter, Decompiler Pool and Symbols**: Managing architecture adapters, multi-threaded decompiler pools (`decompiler_pool`), and symbol table entries (`symbol_entry`). For details, see [Local Offline Backend](#3.3).
* **Ghidra Source Patches and Spec Embedding**: Source modifications under `cpp/patches/` and Sleigh specification packaging via `embed_specs.py` and `EmbedSpecs.cmake`. For details, see [Local Offline Backend](#3.3).

Sources: `cpp/include/libghidra/local.hpp:1-50` []()

## C++ Build System

The C++ SDK uses CMake to manage compilation, dependency resolution, and target installation. Build options include `LIBGHIDRA_WITH_LOCAL` to toggle the local offline engine support, as well as compilation targets for test suites and example programs.

For details on CMake targets, `GhidraSources.cmake`, language binding integration, and installation layouts, see [C++ Build System](#3.4).

Sources: `CMakeLists.txt:1-50` []()

---

