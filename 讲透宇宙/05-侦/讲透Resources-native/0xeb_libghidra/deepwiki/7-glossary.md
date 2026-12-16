<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [cpp/README.md](cpp/README.md)
- [cpp/include/libghidra/models.hpp](cpp/include/libghidra/models.hpp)
- [cpp/src/local_client.cpp](cpp/src/local_client.cpp)
- [install-prompt.md](install-prompt.md)
- [proto/tools/regen.py](proto/tools/regen.py)
- [python/src/libghidra/async_client.py](python/src/libghidra/async_client.py)
- [python/src/libghidra/client.py](python/src/libghidra/client.py)
- [rust/generated/libghidra.rs](rust/generated/libghidra.rs)
- [rust/src/client.rs](rust/src/client.rs)
- [rust/src/local.rs](rust/src/local.rs)

</details>



This page provides precise definitions of core concepts, architecture components, protocols, and deployment primitives used throughout the `libghidra` codebase (spanning C++, Python, Rust, and the Java Ghidra extension). Each term includes code pointers and technical context.

---

## 1. Architecture and Client Interfaces

### `IClient`
The composite virtual interface that defines the unified API surface for interacting with a Ghidra program database [cpp/include/libghidra/ghidra.hpp:1-50](). It is implemented by both remote live backends (`HttpClient`) and offline standalone backends (`LocalClient`).

### `HttpClient`
The remote HTTP client implementation that serializes typed requests into Protocol Buffer payloads, wraps them in an `RpcRequest` envelope, and transmits them via HTTP POST to a running Ghidra host running the `LibGhidraHost` extension [rust/src/client.rs:45-67]().

### `LocalClient`
The offline analysis engine that embeds Ghidra's C++ decompiler and Sleigh translators directly into the client process, allowing binary analysis, listing, and decompilation without requiring a running JVM or network connection [rust/src/local.rs:65-71]().

### `LibGhidraHost`
The Ghidra extension plugin (`LibGhidraHostPlugin`) that initializes an embedded HTTP server (`LibGhidraHttpServer`) inside a running Ghidra instance (GUI or headless), dispatching incoming RPC calls to domain-specific runtimes [install-prompt.md:90-110]().

```mermaid
graph TD
    sub:NaturalLanguage["Natural Language Space"]
    code:CodeSpace["Code Entity Space"]

    sub:ClientInterface["Composite Client Interface"] --> code:IClient["libghidra::client::IClient"]
    sub:RemoteBackend["Remote HTTP Backend"] --> code:HttpClient["libghidra::client::HttpClient"]
    sub:OfflineBackend["Offline Local Backend"] --> code:LocalClient["libghidra::client::LocalClient"]
    sub:JavaExtension["Ghidra Host Extension"] --> code:HostPlugin["LibGhidraHostPlugin"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging architectural concepts to C++ and Java code entities.*
Sources: [cpp/include/libghidra/ghidra.hpp:1-50](), [rust/src/client.rs:45-67](), [rust/src/local.rs:65-71](), [install-prompt.md:90-110]()

---

## 2. Protocol, Transport, and Error Handling

### `RpcRequest` Envelope
The top-level Protocol Buffer message structure used for all RPC interactions [rust/src/client.rs:77-81](). It contains a string `method` specifier (e.g., `"libghidra.FunctionsService/ListFunctions"`) and a `google.protobuf.Any` `payload` containing the serialized request message.

### WKT (Well-Known Types)
Standard protocol buffer types provided by Google under the `google/protobuf` namespace (such as `any.proto`) [proto/tools/regen.py:21-22](). These are integrated during code generation (`regen.py`) and require matching `protoc` include paths.

### Idempotent Method
An RPC request category (such as read queries, memory block listings, or decompiler queries) that produces no state changes on the server and is consequently safe to automatically retry under network partition or timeout conditions.

### Error Codes
A standardized string-based error vocabulary defined in `error_codes.hpp` (`error_codes::kNotFound`, `error_codes::kUnmapped_address`, `error_codes::kNotLoaded`, etc.) shared identically by both the remote RPC responses and the local offline client [cpp/README.md:105-123]().

### `StatusOr<T>`
A monadic result container type holding either a successfully evaluated value of type `T` or a detailed error status (`Status`) [cpp/README.md:9-12](). Clients must check `.ok()` before accessing `.value`.

Sources: [rust/src/client.rs:77-81](), [proto/tools/regen.py:21-22](), [cpp/README.md:9-12](), [cpp/README.md:105-123]()

---

## 3. Ghidra Engine and Decompilation

### Sleigh
Ghidra's processor specification language used to describe instruction decoding, register sets, and translation into P-code. Sleigh specifications drive both the live host analyzers and the offline `LocalClient` [README.md:12-19]().

### `.sla`
Compiled Sleigh processor architecture specification files [install-prompt.md:112-117](). These binary files are loaded by the Sleigh translation engine to decode machine instructions for specific architectures.

### P-code
Ghidra's Register-Transfer Language (RTL) intermediate representation. Complex machine instructions are translated into sequences of primitive P-code operations (`PcodeOpRecord`), operating on virtual variables called `VarnodeRecord` objects [python/src/libghidra/client.py:97-101]().

### `DecompilerPool`
A concurrency pool of independent decompiler engine instances (`DecompilerPool`) managed by the C++ core to service parallel decompilation requests without thread contention [cpp/README.md:66-83]().

### `ArchAdapter`
The architecture adapter component (`local_arch_adapter.hpp`) responsible for bridging binary container format headers (ELF, PE, Mach-O) or explicit architecture identifiers to the correct Sleigh specification context [cpp/README.md:66-83]().

### CoW Overlay
Copy-on-Write (CoW) memory and database overlays used during offline batch analysis or project editing to track modifications without mutating underlying immutable binary images or base project files [README.md:12-19]().

### Lease
A resource management mechanism employed by `DecompilerRuntime` to allocate and reclaim decompiler state handles across concurrent client requests.

```mermaid
graph TD
    sub:NaturalLanguage["Natural Language Space"]
    code:CodeSpace["Code Entity Space"]

    sub:DecompilerEngine["Embedded Decompiler Engine"] --> code:Engine["ghidra_standalone::Engine"]
    sub:DecompilerPool["Parallel Decompiler Pool"] --> code:Pool["libghidra::client::DecompilerPool"]
    sub:ArchAdapter["Architecture Adapter"] --> code:Adapter["libghidra::client::LocalArchAdapter"]
    sub:PCodeOp["P-code Operation Record"] --> code:Pcode["pb::PcodeOpRecord"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Bridging decompiler concepts to C++ engine code entities.*
Sources: [README.md:12-19](), [install-prompt.md:112-117](), [python/src/libghidra/client.py:97-101](), [cpp/README.md:66-83]()

---

## 4. Execution, Runtimes, and Packaging

### Domain Path
A hierarchical project path within a Ghidra project database (e.g., `/folder/subfolder/program_name`) used to locate and open domain objects [cpp/include/libghidra/models.hpp:73-81]().

### Headless Host
An execution mode where Ghidra is launched via `analyzeHeadless` running the `LibGhidraHeadlessServer.java` script to host RPC requests without initializing GUI subsystems [README.md:87-95]().

### `LockScope`
A synchronization utility class used within the Java runtime layer (`host/runtime`) to govern thread safety, exclusive transactions, and concurrency locking over active program states.

### Revision
A version control structure (`RevisionResponse`) that tracks program modification numbers, file IDs, and modification timestamps within a project database [cpp/include/libghidra/models.hpp:113-120]().

### ABI3 Wheel
A Python binary wheel package compiled against the stable Python ABI (`abi3`), enabling a single wheel artifact (such as `libghidra-*-cp312-abi3-*.whl`) to execute across multiple minor versions of Python 3.12+ without recompilation [install-prompt.md:134-155]().

### `binstall`
A tool (`cargo-binstall`) used to install Rust crate binaries or precompiled components directly from GitHub releases without needing to build from source via Cargo [README.md:1-10]().

Sources: [README.md:87-95](), [cpp/include/libghidra/models.hpp:73-120](), [install-prompt.md:134-155]()