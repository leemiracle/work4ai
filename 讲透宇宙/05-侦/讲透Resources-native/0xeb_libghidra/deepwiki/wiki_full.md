# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [VERSION](VERSION)
- [cpp/include/libghidra/ghidra.hpp](cpp/include/libghidra/ghidra.hpp)
- [install-prompt.md](install-prompt.md)

</details>



`libghidra` provides a typed API for interacting with Ghidra program databases from C++, Python, and Rust, eliminating the need to interact directly with Java or the Ghidra UI for programmatic analysis [README.md:10](). The library exposes a unified composite interface, `libghidra::client::IClient` [cpp/include/libghidra/ghidra.hpp:23](), backed by two distinct runtimes: a remote backend (`HttpClient`) that communicates with a live Ghidra instance via HTTP/RPC, and an offline local backend (`LocalClient`) that embeds Ghidra's Sleigh analysis engine directly within the client process [README.md:12-19](). Every request returns a `StatusOr<T>` wrapper, ensuring explicit error handling before values are accessed [README.md:20]().

```mermaid
graph TD
    subgraph "Client Space"
        ClientAPI["ghidra::Client (IClient)"]
    end
    subgraph "Remote Transport"
        Remote["libghidra::client::HttpClient"] -->|"POST /rpc"| JavaHost["LibGhidraHostPlugin"]
    end
    subgraph "Offline Transport"
        Local["libghidra::client::LocalClient"] -->|SleighEngine| EmbeddedSpecs["Embedded Processor Specs"]
    end
    ClientAPI --> Remote
    ClientAPI --> Local
```
Sources: [README.md:10-20](), [cpp/include/libghidra/ghidra.hpp:20-42]()

---

## Repository Layout

The repository is structured around core protocol definitions, the Java host extension, the C++ SDK, and language-specific bindings:
- `ghidra-extension/`: The Java-based Ghidra extension implementing the server-side RPC dispatchers and service handlers [README.md:51-60]().
- `proto/`: Protocol Buffer service and model definitions (`.proto`) governing the RPC contract.
- `cpp/`: The core C++ SDK, including `HttpClient`, `LocalClient`, and the embedded decompiler engine.
- `python/`: Python package bindings and CLI utility tools.
- `rust/`: Rust crate providing idiomatic wrappers and CXX bridges over the C++ core.

Sources: [README.md:38-160](), [install-prompt.md:73-86]()

```mermaid
graph LR
    subgraph "Codebase Layout"
        Proto["proto/"] --> Cpp["cpp/"]
        Cpp --> Python["python/"]
        Cpp --> Rust["rust/"]
        Extension["ghidra-extension/"] --> Proto
    end
```
Sources: [install-prompt.md:73-86]()

---

## Sub-Topics and Child Pages

### 1.1 Getting Started and Installation
Setting up `libghidra` involves compiling and installing the `LibGhidraHost` extension into a Ghidra installation using Gradle, installing pre-built `abi3` Python wheels, or consuming the Rust crate and C++ SDK [README.md:38-160](). Connections are established programmatically via `ghidra::connect()` for remote instances or `ghidra::local()` for offline analysis [cpp/include/libghidra/ghidra.hpp:29-41](). For comprehensive setup guides and the automated AI agent runbook, see [Getting Started and Installation](#1.1).

Sources: [README.md:38-160](), [install-prompt.md:1-185](), [cpp/include/libghidra/ghidra.hpp:29-41]()

### 1.2 Architecture and Request Flow
Client requests traverse distinct paths depending on the active backend [README.md:12-19](). Remote operations marshal commands into Protobuf messages, transmit them via `POST /rpc` to the Java host extension, and dispatch them through `RpcDispatcher` before returning results [README.md:12-19](). Conversely, local operations invoke the embedded analysis engine in-process. For end-to-end sequence details, see [Architecture and Request Flow](#1.2).

Sources: [README.md:12-19]()

### 1.3 Examples Catalog
The repository provides a rich set of reference code across `cpp/examples`, `python/examples`, and `rust/examples` [README.md:103-132](). These samples demonstrate connection handshakes, function listing, decompilation extraction, Control Flow Graph (CFG) traversal, symbol querying, type resolution, and headless process management [README.md:103-132](). For complete code walkthroughs, see [Examples Catalog](#1.3).

Sources: [README.md:103-132](), [cpp/include/libghidra/ghidra.hpp:29-90]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [install-prompt.md](install-prompt.md)
- [python/VERSION](python/VERSION)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and Scope

This page details the installation and bootstrap procedures for `libghidra`, covering the deployment of the Ghidra host extension, acquisition of multi-language SDKs (Python ABI3 wheels and Rust crates via `cargo-binstall`), and initialization of client connections using `connect()` (live remote HTTP/RPC backend) and `local()` (offline embedded Sleigh backend). It also documents the preflight runbook used for automated and manual environments.

Sources: `README.md:1-163`, `install-prompt.md:1-156` [README.md:1-163](), [install-prompt.md:1-156]()

---

## 1. Host Extension Deployment

The `LibGhidraHost` extension (`ghidra-extension/`) exposes a typed RPC API inside Ghidra, enabling live analysis, GUI automation, and program database reads/writes over HTTP. 

### Prerequisites and Build Environment
Building and installing the extension requires:
- **Ghidra Distribution**: Version 12.0.4+ pointed to by the `GHIDRA_INSTALL_DIR` environment variable [README.md:45]().
- **JDK 21**: Eclipse Adoptium Temurin or equivalent [README.md:46]().
- **Gradle 8+**: Used to run `installExtension` [README.md:46](), [install-prompt.md:24]().

### Extension Installation Workflow

The extension is installed by targeting the Ghidra root directory using the `installExtension` Gradle task [README.md:58-60]():

```bash
cd ghidra-extension
gradle installExtension -PGHIDRA_INSTALL_DIR=/path/to/ghidra_dist
```

This task compiles the Java extension and unpacks the resulting distribution bundle directly into `$GHIDRA_INSTALL_DIR/Ghidra/Extensions/LibGhidraHost` [README.md:68](). Pre-generated Java protobuf stubs are committed in-tree, meaning `protoc` is not required for standard builds [README.md:48](). If protobuf regeneration is explicitly enabled (`-PREGEN_PROTO=true`), `protoc` version 29.x is strictly required [install-prompt.md:112-117]().

```mermaid
graph TD
    A["User Command: gradle installExtension"] --> B["ghidra-extension/build.gradle"]
    B --> C["LibGhidraHost Extension ZIP"]
    C --> D["Unpack to GHIDRA_INSTALL_DIR/Ghidra/Extensions/LibGhidraHost"]
    D --> E["Runtime Plugin Loaded by Ghidra GUI or analyzeHeadless"]
    
    sub: "Code Entities"
    B -.-> F["ghidra-extension/src/main/java/libghidra/LibGhidraHostPlugin.java"]
    D -.-> G["LibGhidraHeadlessServer.java"]
```
Sources: `README.md:43-69`, `install-prompt.md:17-131` [README.md:43-69](), [install-prompt.md:17-131]()

---

## 2. Python SDK and ABI3 Wheels

The Python package (`libghidra`) supports both live remote interaction and offline local analysis [README.md:138-142](). Pre-built wheels target Python 3.12+ and utilize the Limited API (`abi3`) to ensure binary compatibility across interpreter versions [README.md:138]().

### Wheel Installation Matrix

Depending on the target operating system and architecture, prebuilt wheels can be installed directly from GitHub Releases [README.md:138-156]():

```bash
# Linux x86_64
pip install https://github.com/0xeb/libghidra/releases/download/v0.0.10/libghidra-0.0.10-cp312-abi3-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl

# macOS Apple Silicon
pip install https://github.com/0xeb/libghidra/releases/download/v0.0.10/libghidra-0.0.10-cp312-abi3-macosx_26_0_arm64.whl

# Windows x64
pip install https://github.com/0xeb/libghidra/releases/download/v0.0.10/libghidra-0.0.10-cp312-abi3-win_amd64.whl
```

The native wheel bundles the C++ `LocalClient` engine along with embedded Sleigh processor specifications, enabling offline operations without requiring a local Java runtime or Ghidra installation [README.md:138-142]().

Sources: `README.md:134-160`, `python/VERSION:1-2` [README.md:134-160](), [python/VERSION:1]()

---

## 3. Rust Crate and `cargo-binstall`

The Rust crate (`libghidra`) is distributed via GitHub Releases and supports `cargo-binstall` for zero-compilation binary integration [rust/Cargo.toml:11-36]().

### Cargo Configuration and Features

The crate defines multiple features to separate live HTTP dependencies from offline C++ FFI bindings [rust/Cargo.toml:42-62]():
- `live` (default): Pure Rust HTTP client utilizing `ureq` and `prost` to talk to a running Ghidra host [rust/Cargo.toml:58-69]().
- `local`: Offline backend compiling the C++ engine and embedded Sleigh specs via `cxx` and `cxx-build` [rust/Cargo.toml:47-50](), [rust/Cargo.toml:72-81]().
- `all`: Enables both backends [rust/Cargo.toml:61]().

### `cargo-binstall` Metadata
Binary installation configurations are embedded in `rust/Cargo.toml` under `[package.metadata.binstall]`, allowing users to fetch precompiled static libraries and archives automatically [rust/Cargo.toml:23-37]():

```toml
[package.metadata.binstall]
pkg-url = "{ repo }/releases/download/v{ version }/libghidra-local-{ version }-{ target }.{ archive-format }"
pkg-fmt = "tgz"
```

Sources: `rust/Cargo.toml:1-82` [rust/Cargo.toml:1-82]()

---

## 4. Connecting Clients: `connect()` vs `local()`

`libghidra` exposes a unified API pattern across languages using two primary backend connection factories:
1. `connect(url)`: Instantiates an HTTP client (`HttpClient` / `AsyncGhidraClient`) communicating with a live Ghidra instance [README.md:12-19]().
2. `local(path)`: Instantiates an offline engine (`LocalClient`) loading binaries directly via the embedded Sleigh decompiler pool [README.md:12-19]().

```mermaid
graph TD
    A["Client Application Code"] --> B{"Initialization Method"}
    B -->|"connect(url)"| C["HttpClient / Live Backend"]
    B -->|"local(path)"| D["LocalClient / Offline Engine"]
    
    C --> E["HTTP POST /rpc"]
    E --> F["LibGhidraHttpServer.java"]
    F --> G["RpcDispatcher"]
    
    D --> H["cpp/src/engine (ghidra_cpp)"]
    H --> I["Embedded Sleigh Specs (.sla)"]

    sub: "Code Symbols"
    C -.-> J["libghidra::connect()"]
    D -.-> K["libghidra::local()"]
    G -.-> L["libghidra.host.RpcDispatcher"]
    H -.-> M["libghidra::LocalClient"]
```
Sources: `README.md:12-21`, `README.md:103-133` [README.md:12-21](), [README.md:103-133]()

### Cross-Language Connection Examples

#### Python
```python
import libghidra as ghidra

# Live remote connection
client = ghidra.connect("http://127.0.0.1:18080")

# Offline local analysis connection
local_client = ghidra.local("binary_sample.elf")
```

#### C++
```cpp
#include "libghidra/ghidra.hpp"

// Live remote connection
auto client = ghidra::connect("http://127.0.0.1:18080");
```

#### Rust
```rust
use libghidra as ghidra;

// Live remote connection
let client = ghidra::connect("http://127.0.0.1:18080");
```

Sources: `README.md:103-133` [README.md:103-133]()

---

## 5. Install-Prompt Runbook & Preflight Validation

For rapid bootstrapping and AI coding agent integration, the repository provides a strict runbook (`install-prompt.md`) containing validation gates [install-prompt.md:1-34]().

### Preflight Dependency Matrix

| Component | Command | Expected Result | Remediation |
| :--- | :--- | :--- | :--- |
| **JDK 21** | `java -version` | Contains `21` | Install Eclipse Adoptium Temurin 21 [install-prompt.md:21]() |
| **Python** | `python --version` | Version ≥ 3.12 | Download python release targeting abi3 [install-prompt.md:22]() |
| **Gradle** | `gradle --version` | Version ≥ 8 | Install Gradle directly or use bundled `gradlew` [install-prompt.md:24]() |
| **Git** | `git --version` | Modern release | Install git SCM [install-prompt.md:25]() |

### Verification Gate Sequence

Each execution stage in `install-prompt.md` enforces a shell gate assertion [install-prompt.md:3-6](). For instance, validating the Ghidra installation directory structure requires:

```bash
test -x "$GHIDRA_INSTALL_DIR/support/analyzeHeadless"
test -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle"
ls "$GHIDRA_INSTALL_DIR/Ghidra/Framework"
```

If any gate fails, explicit remediation notes (such as clearing stale protobuf dependency jars or correcting `GHIDRA_INSTALL_DIR` pointers) must be applied before proceeding to RPC verification [install-prompt.md:120-131]().

Sources: `install-prompt.md:1-185` [install-prompt.md:1-185]()

---

# Page: Architecture and Request Flow

# Architecture and Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/README.md](cpp/README.md)
- [cpp/src/http_client.cpp](cpp/src/http_client.cpp)
- [cpp/src/local_client.cpp](cpp/src/local_client.cpp)
- [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java](ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java)
- [python/src/libghidra/async_client.py](python/src/libghidra/async_client.py)
- [python/src/libghidra/client.py](python/src/libghidra/client.py)
- [rust/src/client.rs](rust/src/client.rs)
- [rust/src/local.rs](rust/src/local.rs)

</details>



## Purpose and Scope

This document details the dual backend architecture of `libghidra`. It contrasts the end-to-end remote execution flow—where typed C++, Python, or Rust clients serialize requests into Protocol Buffer `Any` envelopes, transmit them via HTTP `POST /rpc`, and dispatch them to the Ghidra Java host extension—with the high-performance, offline in-process `LocalClient` path that embeds Ghidra's C++ decompiler engine directly.

---

## 1. Remote HTTP Transport and RPC Flow

When operating in remote mode, `libghidra` connects to a running Ghidra instance (or headless server host extension) over an HTTP/1.1 transport layer. Every API call follows a strictly typed request-response lifecycle powered by Protocol Buffers.

### End-to-End Request Lifecycle

1. **Client Call & Serialization:** The user invokes a typed client method (e.g., `GhidraClient::get_status()` in Rust [rust/src/client.rs:192-206]() or Python). The client constructs a domain request message (e.g., `HealthStatusRequest`), packs it into a `google.protobuf.Any` envelope, and wraps it inside an `RpcRequest` container holding the fully qualified method string (e.g., `"libghidra.HealthService/GetStatus"`).
2. **Transport Transmission:** The client encodes the `RpcRequest` message to binary and issues an HTTP `POST` request to the `/rpc` endpoint with `Content-Type: application/x-protobuf` [rust/src/client.rs:71-106]().
3. **Java Dispatch:** The Java host extension receives the POST request. `LibGhidraHttpServer` hands the payload to `RpcDispatcher.dispatch()`, which inspects the `method` field in the request header [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:38-46]().
4. **Runtime Execution:** `RpcDispatcher` routes the request payload to the appropriate service handler (e.g., `HealthContract`, `SessionContract`, `FunctionsContract`), which executes against the active Ghidra `Program` state managed by the runtime layer.
5. **Response Packing:** The service handler returns a response message. `RpcDispatcher` wraps it in an `RpcResponse` containing a `success` boolean, optional `error_code` and `error_message` strings, and a packed payload.
6. **Client Unpacking:** The client receives the raw bytes, decodes the `RpcResponse`, checks for execution errors, and unpacks the payload back into a typed record [rust/src/client.rs:108-144]().

### Remote Request Flow Diagram

```mermaid
graph TD
    Client[ClientCall] -->|PackAny| Pack[RpcRequestEnvelope]
    Pack -->|PostBinary| HTTP["POST /rpc"]
    HTTP -->|LibGhidraHttpServer| Dispatcher[RpcDispatcher.dispatch]
    Dispatcher -->|RouteMethod| Handler[ServiceHandlerContract]
    Handler -->|Execute| Runtime[GhidraRuntimeLayer]
    Runtime -->|ReturnResponse| Dispatcher
    Dispatcher -->|RpcResponse| HTTP
    HTTP -->|UnpackPayload| Client
```

Sources: `cpp/src/http_client.cpp`, `rust/src/client.rs`, `ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java`

---

## 2. In-Process LocalClient Path

The `LocalClient` architecture provides an offline binary analysis and decompilation path that bypasses the JVM, network transport, and serialization overhead entirely. It embeds Ghidra's C++ decompiler core directly into the client process (C++, Python via wheels, or Rust via CXX bindings).

### In-Process Execution Flow

1. **Initialization:** The client instantiates `LocalClient` via `ghidra::local()` or `LocalClient::new()`, configuring optional parameters such as `ghidra_root`, `state_path`, `default_arch`, and `pool_size` [cpp/README.md:66-75](), [rust/src/local.rs:76-91]().
2. **Program Loading:** Calling `OpenProgram()` loads the target binary through `LocalArchAdapter` and auto-detects or configures the Sleigh architecture specification [rust/src/local.rs:124-150]().
3. **Engine Invocation:** Queries (such as decompilation, CFG extraction, or memory reads) execute directly against the embedded `DecompilerPool` and underlying project models without crossing process boundaries [cpp/src/local_client.cpp:196-199]().

### LocalClient Architecture Diagram

```mermaid
graph TD
    App[ClientApplication] -->|InvokeMethod| LC[LocalClient]
    LC -->|DispatchQuery| Pool[DecompilerPool]
    Pool -->|LoadArch| Adapter[LocalArchAdapter]
    Adapter -->|SleighSpecs| Engine[GhidraDecompilerEngine]
    Engine -->|ReturnModel| LC
    LC -->|TypedRecord| App
```

Sources: `cpp/README.md`, `rust/src/local.rs`, `cpp/src/local_client.cpp`

---

## 3. Backend Comparison Matrix

| Dimension | `HttpClient` (Remote) | `LocalClient` (In-Process) |
| :--- | :--- | :--- |
| **Execution Environment** | Running Ghidra JVM Host + HTTP Server | In-process C++ library instance |
| **Dependencies** | Ghidra Java Extension, JVM | Embedded C++ Sleigh specs (`.sla`) |
| **Serialization** | Protocol Buffers (`Any`, `RpcRequest`, `RpcResponse`) | Direct in-memory C++ struct / JSON / FFI passing |
| **Analysis Scope** | Full Ghidra analysis passes, project database | Standalone decompiler, address-driven queries, bare binaries |
| **Concurrency** | Handled by Java server threads | Managed via `pool_size` decompiler worker pool |

Sources: `cpp/README.md`, `rust/src/client.rs`, `rust/src/local.rs`

---

# Page: Examples Catalog

# Examples Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/examples/CMakeLists.txt](cpp/examples/CMakeLists.txt)
- [cpp/examples/end_to_end.cpp](cpp/examples/end_to_end.cpp)
- [cpp/examples/headless_cookbook.cpp](cpp/examples/headless_cookbook.cpp)
- [cpp/examples/quickstart.cpp](cpp/examples/quickstart.cpp)
- [cpp/generated/libghidra/xrefs.pb.cc](cpp/generated/libghidra/xrefs.pb.cc)
- [cpp/generated/libghidra/xrefs.pb.h](cpp/generated/libghidra/xrefs.pb.h)
- [cpp/include/libghidra/functions.hpp](cpp/include/libghidra/functions.hpp)
- [cpp/include/libghidra/session.hpp](cpp/include/libghidra/session.hpp)
- [python/examples/pagination.py](python/examples/pagination.py)

</details>



## Purpose and Scope
This page provides a technical tour of the example suites located in `cpp/examples/`, `python/examples/`, and `rust/examples/`. These examples demonstrate how to consume the `libghidra` SDK across its dual backend architecture (remote HTTP via `HttpClient` and local offline via `LocalClient`), covering quickstart connection patterns, program analysis, control flow graph (CFG) extraction, symbol and type exploration, full headless process lifecycle management, and paginated list iteration.

---

## 1.3.1 Quickstart and Connection Patterns
Quickstart examples illustrate the bootstrap sequence required to initialize a client session against a running Ghidra host or a local program database. The C++ quickstart [`cpp/examples/quickstart.cpp:20-37`]() establishes a connection using `ghidra::connect()` and validates connectivity via `GetStatus()`.

```cpp
auto client = ghidra::connect(host_url);
auto status = client->GetStatus();
if (!status.ok()) {
  fprintf(stderr, "Cannot reach host at %s: %s\n", host_url.c_str(),
          status.status.message.c_str());
  return 1;
}
```

If command-line arguments specify a project path and program path, the quickstart instantiates an `OpenProgramRequest` object and invokes `OpenProgram()` before proceeding to function enumeration [cpp/examples/quickstart.cpp:39-53]().

### Natural Language to Code Entity Mapping: Quickstart Flow
```mermaid
graph TD
    "UserScript" -->|"ghidra::connect(url)"| ClientConn["libghidra::client::HttpClient"]
    ClientConn -->|"GetStatus()"| HostPlugin["LibGhidraHostPlugin"]
    HostPlugin -->|"OpenProgram(OpenProgramRequest)"| ProgRuntime["ProgramRuntime"]
    ProgRuntime -->|"ListFunctions(0, UINT64_MAX, 10, 0)"| FuncSvc["IFunctionsClient"]
```
*Sources: `cpp/examples/quickstart.cpp:20-60`, `cpp/include/libghidra/session.hpp:14-23`, `cpp/include/libghidra/functions.hpp:22-26`*

---

## 1.3.2 Decompilation and CFG Analysis
Analysis examples such as `end_to_end.cpp` and `headless_cookbook.cpp` demonstrate deep program inspection using `IFunctionsClient` [cpp/include/libghidra/functions.hpp:18-75]() methods. Functions are enumerated via `ListFunctions()`, basic blocks via `ListBasicBlocks()`, CFG edges via `ListCFGEdges()`, and decompiled pseudocode via `GetDecompilation()`.

The `analyze()` helper in `end_to_end.cpp` iterates through all detected functions, extracts control flow structures, and validates decompiler completion status [cpp/examples/end_to_end.cpp:29-98]():

```cpp
static void analyze(ghidra::Client& client) {
  auto funcs_resp = client.ListFunctions(0, UINT64_MAX, 0, 0);
  for (const auto& func : functions) {
    auto bb = client.ListBasicBlocks(func.start_address, func.end_address, 0, 0);
    auto edges = client.ListCFGEdges(func.start_address, func.end_address, 0, 0);
    auto dec = client.GetDecompilation(func.entry_address, 30000);
    if (dec.ok() && dec.value->decompilation && dec.value->decompilation->completed) {
      const auto& code = dec.value->decompilation->pseudocode;
      // Process pseudocode lines
    }
  }
}
```

Sources: `cpp/examples/end_to_end.cpp:29-98`, `cpp/include/libghidra/functions.hpp:18-47`

---

## 1.3.3 Symbols, Types, and Metadata Exploration
The SDK provides comprehensive introspection for symbols, data types, and function signatures. Headless cookbooks and local examples query type structures using `ListTypes()` [cpp/examples/headless_cookbook.cpp:155-167](). Types include primitive, structure, union, and enum definitions extracted directly from the Ghidra data type manager.

```cpp
static void list_types(ghidra::Client& c) {
  auto resp = c.ListTypes("", 10, 0);
  if (!resp.ok()) return;
  for (const auto& t : resp.value->types) {
    printf("  %-40s  kind=%-10s  length=%d\n", t.name.c_str(),
           t.kind.c_str(), t.length);
    }
}
```

Sources: `cpp/examples/headless_cookbook.cpp:155-167`, `cpp/examples/CMakeLists.txt:109-113`

---

## 1.3.4 Headless Orchestration and End-to-End Workflows
Examples like `end_to_end.cpp` and `headless_cookbook.cpp` manage the entire lifecycle of a headless Ghidra instance. They utilize `HeadlessProjectOptions` and `launch_headless_project()` to spawn a managed Java host process, import binaries, execute analysis, modify metadata, save projects, and terminate gracefully [cpp/examples/end_to_end.cpp:104-181]().

### Headless Orchestration Architecture
```mermaid
graph TD
    Main["main()"] -->|"launch_headless_project(HeadlessProjectOptions)"| HeadlessProc["HeadlessProcess"]
    HeadlessProc -->|"ImportProgram(ImportProgramRequest)"| Importer["LibGhidraHeadlessHost"]
    Importer -->|"OpenProgram(OpenProgramRequest)"| SessionClient["ISessionClient"]
    SessionClient -->|"SaveProgram()"| ProjStore["GhidraProjectStorage"]
    HeadlessProc -->|"h.close(true)"| Shutdown["ProcessTermination"]
```
*Sources: `cpp/examples/end_to_end.cpp:104-181`, `cpp/include/libghidra/session.hpp:14-73`*

---

## 1.3.5 Pagination Patterns
Paginated list RPCs return bounded subsets of records (functions, symbols, signatures) to prevent memory exhaustion on large binaries. Python examples (`python/examples/pagination.py`) implement idiomatic pagination loops (`fetch_all`) that iteratively query offsets until complete collections are retrieved [python/examples/pagination.py:23-38]():

```python
def fetch_all(call, page_size: int = 100):
    items: list = []
    offset = 0
    while True:
        page = call(page_size, offset)
        if not page:
            break
        items.extend(page)
        offset += len(page)
        if len(page) < page_size:
            break
    return items
```

This pattern is applied to functions, symbols, and function signatures [python/examples/pagination.py:41-97]().

Sources: `python/examples/pagination.py:23-97`, `cpp/examples/headless_cookbook.cpp:63-87`

---

# Page: Protocol and RPC Contract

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

# Page: Proto Service Definitions

# Proto Service Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/libghidra/functions.proto](proto/libghidra/functions.proto)
- [proto/libghidra/memory.proto](proto/libghidra/memory.proto)
- [proto/libghidra/session.proto](proto/libghidra/session.proto)
- [proto/libghidra/xrefs.proto](proto/libghidra/xrefs.proto)

</details>



### Purpose and Scope
This page details the per-service protocol buffer definitions (`.proto`) that establish the contract between `libghidra` clients (C++, Python, Rust) and the backend (either the Java Ghidra extension host via HTTP/RPC or the offline `LocalClient` in-process C++ engine). The schema set is organized into modular service files under the `proto/libghidra/` directory, defining strongly-typed request/response messages, enumerations, and RPC service interfaces.

---

## 1. Protocol Schema Organization
The `libghidra` protocol is split into functional domains to keep service boundaries clean and maintainable. Every service definition imports common primitives from `common.proto`.

The primary proto files comprise:
- **`session.proto`**: Program/project lifecycle, container imports, revisions, options, and performance benchmarks.
- **`memory.proto`**: Address-space read/write operations, byte patches, and memory block management.
- **`functions.proto`**: Function records, basic blocks, control flow graph (CFG) edges, switch tables, tags, and graph algorithms (dominators/loops).
- **`xrefs.proto`**: Cross-reference queries and filtering.
- Other domain files cover *health*, *analysis*, *listing*, *symbols*, *types*, *decompiler*, and *rpc*.

Sources: [proto/libghidra/session.proto:1-16](), [proto/libghidra/memory.proto:1-15](), [proto/libghidra/functions.proto:1-15](), [proto/libghidra/xrefs.proto:1-15]()

---

## 2. Session and Program Lifecycle (`session.proto`)
The session service manages opening and closing Ghidra projects and program databases, importing binaries, querying program metadata, and configuring program options.

### Key Messages
- `OpenProgramRequest`: Specifies project paths, target program paths, read-only flags, and optional language/compiler spec overrides [proto/libghidra/session.proto:17-30]().
- `OpenProgramResponse`: Returns program identifiers, image base, MD5/SHA256 hashes, executable container format, and entry point metadata [proto/libghidra/session.proto:32-46]().
- `ImportProgramRequest`: Controls binary ingestion, source paths, loader classes, arguments, and analyzer toggle filtering (`analyzers_on` / `analyzers_off`) [proto/libghidra/session.proto:93-109]().
- `GetRevisionResponse`: Exposes program versioning data, modification counters, and last modified timestamps [proto/libghidra/session.proto:146-155]().

```mermaid
graph TD
    A["OpenProgramRequest"] --> B["SessionService"]
    B --> C["OpenProgramResponse"]
    D["ImportProgramRequest"] --> B
    B --> E["ImportProgramResponse"]
    
    subgraph "Code Entities"
    B["SessionProto / RpcDispatcher"]
    end
```
Sources: [proto/libghidra/session.proto:17-155]()

---

## 3. Memory and Writable Map Service (`memory.proto`)
The memory service provides low-level inspection and mutation of the program's address space, supporting reading, writing, batch patching, and memory block manipulation.

### Key Messages
- `ReadBytesRequest` / `ReadBytesResponse`: Reads raw byte sequences from a target address [proto/libghidra/memory.proto:18-25]().
- `WriteBytesRequest` / `WriteBytesResponse`: Writes raw byte sequences to a target address [proto/libghidra/memory.proto:28-35]().
- `PatchBytesBatchRequest`: Applies multiple `BytePatch` records in a single transaction [proto/libghidra/memory.proto:37-50]().
- `MemoryBlockRecord`: Describes memory sections including permissions (`is_read`, `is_write`, `is_execute`), initialization status, and source attributes [proto/libghidra/memory.proto:52-65]().
- `SetMemoryBlockAttributesRequest`: Mutates an existing memory block's name, permissions, or bounds via optional fields [proto/libghidra/memory.proto:125-143]().

```mermaid
graph TD
    A["PatchBytesBatchRequest"] --> B["MemoryService"]
    B --> C["PatchBytesBatchResponse"]
    D["SetMemoryBlockAttributesRequest"] --> B
    B --> E["SetMemoryBlockAttributesResponse"]
    
    subgraph "Code Entities"
    B["MemoryProto / MemoryService"]
    end
```
Sources: [proto/libghidra/memory.proto:18-154]()

---

## 4. Functions and Graph Analysis Service (`functions.proto`)
The functions service models function definitions, entry points, basic blocks, CFG topology, switch tables, function tags, and structural analysis results like dominator trees and loops.

### Key Messages
- `FunctionRecord`: Defines function metadata including inclusive end addresses, sizes, prototypes, and thunk flags [proto/libghidra/functions.proto:17-28]().
- `BasicBlockRecord` & `CFGEdgeRecord`: Exposes basic block boundaries along with in-degrees, out-degrees, and edge classification [proto/libghidra/functions.proto:85-119]().
- `SwitchTableRecord`: Encapsulates decompiler jump-table analysis with case values and target addresses [proto/libghidra/functions.proto:187-210]().
- `LoopRecord`: Represents natural loops derived from decompiler structured block analysis [proto/libghidra/functions.proto:249-261]().

Sources: [proto/libghidra/functions.proto:17-261]()

---

## 5. Cross-References Service (`xrefs.proto`)
The cross-references service queries references between instructions, data, and external symbols, supporting advanced filtering criteria.

### Key Messages
- `XrefRecord`: Encapsulates reference source/destination addresses, operand indices, reference types, and optional function context enrichment (`from_function_name`, `to_function_name`) [proto/libghidra/xrefs.proto:17-34]().
- `ListXrefsRequest`: Parameterizes reference queries by address range, pagination, and exact matching filters for targets or functions [proto/libghidra/xrefs.proto:37-46]().

```mermaid
graph TD
    A["ListXrefsRequest"] --> B["XrefsService"]
    B --> C["ListXrefsResponse"]
    
    subgraph "Code Entities"
    B["XrefsProto / XrefsService"]
    end
```
Sources: [proto/libghidra/xrefs.proto:17-54]()

---

## 6. Protocol Pipeline Architecture

The following diagram bridges the protocol schema definitions to their concrete code entities in the transport and dispatch pipeline.

```mermaid
graph TD
    ProtoFiles["ProtoDefinitionFiles"] --> Protoc["ProtocCompiler"]
    Protoc --> CppStubs["GeneratedCppStubs"]
    Protoc --> JavaStubs["GeneratedJavaStubs"]
    
    CppStubs --> HttpClient["HttpClientTransport"]
    JavaStubs --> RpcDispatcher["JavaRpcDispatcher"]
    
    HttpClient -- "POST /rpc" --> RpcDispatcher
    
    subgraph "Code Entity Space"
    Protoc["protoc 29.x"]
    CppStubs["libghidra.pb.cc"]
    JavaStubs["SessionProto.java"]
    RpcDispatcher["libghidra.RpcDispatcher"]
    end
```
Sources: [proto/libghidra/session.proto:1-16](), [proto/libghidra/memory.proto:1-15]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [proto/tools/regen.py](proto/tools/regen.py)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)
- [rust/generated/libghidra.rs](rust/generated/libghidra.rs)

</details>



This page documents the code generation pipeline for `libghidra`, covering the regeneration tool `proto/tools/regen.py`, the strict version enforcement of protoc 29.x, language-specific stub generators, the continuous integration (CI) freshness checks, and the physical layout of generated code trees.

Sources: [.github/workflows/ci.yml:35-95](), [proto/tools/regen.py:7-31]()

---

## 1. Regeneration Script Architecture (`proto/tools/regen.py`)

The pipeline centers on `proto/tools/regen.py`, which compiles protocol buffer definitions (`.proto`) into language-specific bindings. Hand-written source files are never modified by this script; all outputs are directed to isolated generated directories.

```mermaid
graph TD
    subgraph "Contract Space"
        A["proto/libghidra/*.proto"]
    end
    subgraph "Execution Pipeline"
        B["proto/tools/regen.py"] --> C["find_protoc()"]
        C --> D["check_protoc_version()"]
        D --> E["find_wkt_include()"]
        E --> F["collect_protos()"]
    end
    subgraph "Language Targets"
        F --> G["regen_cpp()"]
        F --> H["regen_java()"]
        F --> I["regen_rust()"]
        F --> J["regen_python()"]
    end
    A --> B

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
```

*Figure 1: Control flow of the stub regeneration pipeline.*

Sources: [proto/tools/regen.py:33-160]()

---

## 2. Pinned Protoc 29.x and Version Enforcement

To prevent compiler mismatches and silent ABI breaks, `libghidra` enforces a strict major version policy for the `protoc` compiler. 

### Version Constraints
* **Required Major Version:** `29` (`REQUIRED_PROTOC_MAJOR = 29`) [proto/tools/regen.py:69]()
* **Compatibility Mapping:** Maps to pinned `protobuf-java 4.29.3` and C++ `5.29.3` gencode [proto/tools/regen.py:64-68]().

### Version Check Implementation
The function `check_protoc_version(protoc: Path)` executes `protoc --version`, parses the version output string via regular expressions, and raises a runtime error if the major release does not match `29`:

```python
# Conceptual representation of check_protoc_version behavior
m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", out)
major = int(m.group(1))
if major != REQUIRED_PROTOC_MAJOR:
    raise RuntimeError(f"incompatible protoc version...")
```

Sources: [proto/tools/regen.py:96-131]()

---

## 3. Per-Language Generators and Output Layouts

The `regen.py` script routes compilation tasks to individual language targets. The table below outlines each language target, its underlying generator mechanism, and its respective output destination.

| Language | Output Directory | Generator Backend / Tool | Key File Patterns |
| :--- | :--- | :--- | :--- |
| **C++** | `cpp/generated/` [proto/tools/regen.py:50]() | `protoc --cpp_out` [proto/tools/regen.py:174]() | `*.pb.cc`, `*.pb.h` [proto/tools/regen.py:27]() |
| **Java** | `ghidra-extension/src/main/generated/` [proto/tools/regen.py:51-57]() | `protoc --java_out` [proto/tools/regen.py:192]() | `*Proto.java`, `*OrBuilder.java` |
| **Rust** | `rust/generated/libghidra.rs` [proto/tools/regen.py:58-59]() | `prost-build` (via build hook/runner) | `libghidra.rs` [proto/tools/regen.py:29]() |
| **Python** | `python/src/libghidra/` [proto/tools/regen.py:60]() | `protoc --python_out` [proto/tools/regen.py:214]() | `*_pb2.py` [proto/tools/regen.py:30]() |

Sources: [proto/tools/regen.py:163-260]()

---

## 4. CI Proto-Freshness Enforcement

Because ordinary builds omit stub regeneration to simplify developer workflows (`LIBGHIDRA_REGENERATE_PROTO` defaults to `OFF`), CI includes a dedicated job to guarantee that committed stubs never drift from `.proto` definitions.

```mermaid
graph TD
    A["ci.yml:proto-freshness"] --> B["Setup Python & Rust"]
    B --> C["Install pinned protoc 29.3"]
    C --> D["Run proto/tools/regen.py"]
    D --> E["git diff --quiet"]
    E -->|Changes Detected| F["Print Diff Stat & Fail"]
    E -->|Clean Tree| G["Success: Stubs Fresh"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#fbb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
```

*Figure 2: CI proto-freshness check workflow steps.*

### Workflow Execution Details
1. **Environment Setup:** Installs Python and Rust toolchains [.github/workflows/ci.yml:47-54]().
2. **Binary Acquisition:** Downloads pinned `protoc 29.3` binary and core Well-Known Types (WKT) source tarball from GitHub releases [.github/workflows/ci.yml:55-67]().
3. **Regeneration:** Executes `python proto/tools/regen.py` pointing to the downloaded binary [.github/workflows/ci.yml:71-74]().
4. **Diff Verification:** Runs `git diff --quiet`. If modifications are found, it dumps diagnostic information (tool versions, diff stats, and first 200 lines of changes) and exits with code `1` [.github/workflows/ci.yml:77-93]().

Sources: [.github/workflows/ci.yml:40-95]()

---

## 5. Bridging Models: Natural Language Space to Code Entity Space

To connect conceptual system requirements to concrete repository entities, the following diagrams trace how definitions flow from protocol buffers through generation scripts into client/host codebases.

### Diagram: Schema Source to SDK Consumption Mapping
```mermaid
graph LR
    P["proto/libghidra/analysis.proto"] -->|regen.py| R["rust/generated/libghidra.rs"]
    P -->|regen.py| C["cpp/generated/libghidra/*.pb.h"]
    P -->|regen.py| J["ghidra-extension/src/main/generated/"]
    
    R -->|imported by| U["rust/src/client.rs"]
    C -->|linked by| V["cpp/src/engine"]
    J -->|dispatched by| W["RpcDispatcher.java"]

    style P fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 3: Mapping schema source entities to corresponding SDK source files.*

Sources: [proto/tools/regen.py:47-60](), [rust/generated/libghidra.rs:5-37]()

### Diagram: CI Verification to Pipeline Entities
```mermaid
graph TD
    CI[".github/workflows/ci.yml"] -->|invokes| S["proto/tools/regen.py"]
    S -->|calls function| F1["check_protoc_version()"]
    S -->|calls function| F2["regen_cpp()"]
    S -->|calls function| F3["regen_java()"]
    S -->|calls function| F4["regen_rust()"]
    S -->|calls function| F5["regen_python()"]
    
    F1 -->|validates binary| PB["libprotoc 29.3"]
    F2 -->|writes path| P1["cpp/generated/"]
    F3 -->|writes path| P2["ghidra-extension/src/main/generated/"]
    F4 -->|writes path| P3["rust/generated/libghidra.rs"]
    F5 -->|writes path| P4["python/src/libghidra/"]

    style CI fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#bbf,stroke:#333,stroke-width:2px
    style PB fill:#ff9,stroke:#333,stroke-width:2px
```
*Figure 4: Code entities participating in CI proto-freshness and validation.*

Sources: [.github/workflows/ci.yml:40-95](), [proto/tools/regen.py:72-131]()

---

# Page: Generated Stubs by Language

# Generated Stubs by Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/generated/libghidra/functions.pb.cc](cpp/generated/libghidra/functions.pb.cc)
- [cpp/generated/libghidra/health.pb.cc](cpp/generated/libghidra/health.pb.cc)
- [cpp/generated/libghidra/session.pb.h](cpp/generated/libghidra/session.pb.h)
- [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java](ghidra-extension/src/main/generated/libghidra/FunctionsProto.java)
- [ghidra-extension/src/main/generated/libghidra/SessionProto.java](ghidra-extension/src/main/generated/libghidra/SessionProto.java)
- [python/src/libghidra/functions_pb2.py](python/src/libghidra/functions_pb2.py)
- [python/src/libghidra/memory_pb2.py](python/src/libghidra/memory_pb2.py)

</details>



## Purpose and Scope
This page details the structural shape and consumption patterns of protocol buffer stubs generated for C++, Java, Python, and Rust within `libghidra`. It covers how `.proto` service definitions are translated into native language constructs, memory management considerations (such as C++ arenas and Java builders), and how client code consumes these generated interfaces across the dual-backend architecture.

Sources: [cpp/generated/libghidra/functions.pb.cc](), [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java](), [python/src/libghidra/functions_pb2.py]()

---

## 1. C++ Generated Bindings (`.pb.h` / `.pb.cc`)
The C++ protocol buffer compiler generates header (`.pb.h`) and implementation (`.pb.cc`) files for every service schema (e.g., `functions.proto`, `session.proto`, `health.proto`). 

### Structural Characteristics
* **Message Classes**: Each message is mapped to a concrete C++ class inheriting from `::google::protobuf::Message` (or `ZeroFieldsBase` for empty messages) [cpp/generated/libghidra/functions.pb.cc:35-40](), [cpp/generated/libghidra/health.pb.cc:67-71]().
* **Internal Implementation (`Impl_`)**: Fields are stored within a nested `Impl_` struct inside the message class to separate internal layout from public API methods and facilitate constant initialization [cpp/generated/libghidra/functions.pb.cc:29-33]().
* **Default Instances**: Static global default instances (e.g., `_UntagFunctionResponse_default_instance_`) are initialized with priority attributes for safe static initialization order [cpp/generated/libghidra/functions.pb.cc:51-52]().
* **Arena Allocation**: Messages fully support Google Protobuf arenas for high-performance memory management during RPC serialization and deserialization.

### Client Consumption
C++ client modules invoke getter/setter accessors, use `SerializeToString` for transport packaging, and parse incoming byte streams via `ParseFromString`.

```mermaid
graph TD
    sub5[""ProtoSchema""] -->|protoc| sub6[""functions.pb.h""]
    sub6 --> sub7[""UntagFunctionRequest""]
    sub6 --> sub8[""UntagFunctionResponse""]
    sub7 --> sub9[""Impl_Struct""]
    sub8 --> sub10[""Impl_Struct""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [cpp/generated/libghidra/functions.pb.cc](), [cpp/generated/libghidra/session.pb.h](), [cpp/generated/libghidra/health.pb.cc]()*

---

## 2. Java Generated Bindings (`*Proto.java`, `*OrBuilder`)
For the Ghidra Java host extension (`ghidra-extension`), Protobuf generates outer container classes containing static inner message classes, interface contracts (`OrBuilder`), and fluent builders.

### Structural Characteristics
* **Outer Containers**: Files like `FunctionsProto.java` and `SessionProto.java` act as namespaces holding descriptors and factory methods [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java:8-18]().
* **OrBuilder Pattern**: Every message class (e.g., `GetFunctionRequest`) generates a corresponding `GetFunctionRequestOrBuilder` interface, allowing read-only access decoupling between builders and immutable message instances.
* **Runtime Validation**: Static blocks invoke `com.google.protobuf.RuntimeVersion.validateProtobufGencodeVersion` to ensure compatibility between generated code and runtime libraries [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java:10-18]().

### Client Consumption
Java RPC handlers inside the extension use builders for constructing responses:
```java
GetFunctionResponse response = GetFunctionResponse.newBuilder()
    .setFunction(functionRecord)
    .build();
```

```mermaid
graph TD
    sub11[""FunctionsProto.java""] --> sub12[""FunctionRecord""]
    sub11 --> sub13[""GetFunctionRequest""]
    sub13 --> sub14[""GetFunctionRequestOrBuilder""]
    sub13 --> sub15[""Builder""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java](), [ghidra-extension/src/main/generated/libghidra/SessionProto.java]()*

---

## 3. Python Generated Bindings (`*_pb2.py`)
Python stubs are compiled into modules using descriptor-based builders rather than statically compiled classes, maximizing flexibility across Python versions and ABI constraints.

### Structural Characteristics
* **Descriptor Pool Registration**: Modules such as `functions_pb2.py` and `memory_pb2.py` load binary descriptors into the global descriptor pool (`_descriptor_pool`) [python/src/libghidra/memory_pb2.py:28]().
* **Dynamic Building**: The `_builder.BuildMessageAndEnumDescriptors` and `_builder.BuildTopDescriptorsAndMessages` functions dynamically construct Python message classes at import time [python/src/libghidra/memory_pb2.py:31-32]().
* **Runtime Validation**: Enforces Protobuf Python Version matching via `_runtime_version.ValidateProtobufRuntimeVersion` [python/src/libghidra/functions_pb2.py:12-19]().

### Client Consumption
Python high-level clients instantiate messages directly using keyword arguments, serialize via `.SerializeToString()`, and parse responses via `.ParseFromString()`.

```mermaid
graph TD
    sub16[""memory.proto""] -->|protoc| sub17[""memory_pb2.py""]
    sub17 --> sub18[""DescriptorPool""]
    sub18 --> sub19[""ReadBytesRequest""]
    sub18 --> sub20[""MemoryBlockRecord""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [python/src/libghidra/functions_pb2.py](), [python/src/libghidra/memory_pb2.py]()*

---

## 4. Rust Crate Bindings (`libghidra.rs`)
The Rust layer interfaces with protocol buffers using serialization crates (such as `prost`) alongside native C++ bridges (`cxx`).

### Structural Characteristics
* **Struct Derives**: Protobuf messages are mapped to idiomatic Rust structs with standard derives (`Clone`, `PartialEq`, `Debug`).
* **FFI Boundary Mapping**: Specialized bridging modules translate Rust data structures into opaque pointers or serialized byte vectors consumable by the underlying C++ SDK or local backend.

### Client Consumption
Rust clients interact via typed service wrappers that abstract away network serialization or local FFI calls.

```mermaid
graph TD
    sub21[""ProtoDefinitions""] -->|prost/build.rs| sub22[""libghidra.rs""]
    sub22 --> sub23[""RustMessageStructs""]
    sub22 --> sub24[""FFIBridgedCalls""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [cpp/generated/libghidra/functions.pb.cc]() * (analogous Rust generation flow)*

---

## 5. Summary of Multi-Language Stub Integration

The following diagram bridges the abstract protocol buffer specifications to their concrete code entities across all four supported languages:

```mermaid
graph TD
    sub25[""ProtoContractSpace""] --> sub26[""functions.proto""]
    sub26 -->|C++ protoc| sub27[""libghidra/functions.pb.h""]
    sub26 -->|Java protoc| sub28[""libghidra/FunctionsProto.java""]
    sub26 -->|Python protoc| sub29[""libghidra/functions_pb2.py""]
    sub26 -->|Rust prost| sub30[""libghidra/libghidra.rs""]

    sub27 --> sub31[""UntagFunctionResponse""]
    sub28 --> sub32[""GetFunctionRequestOrBuilder""]
    sub29 --> sub33[""DescriptorPool""]
    sub30 --> sub34[""RustStructs""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [cpp/generated/libghidra/functions.pb.cc](), [ghidra-extension/src/main/generated/libghidra/FunctionsProto.java](), [python/src/libghidra/functions_pb2.py]()*

---

# Page: C++ SDK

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

# Page: Public API Surface and Models

# Public API Surface and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/examples/CMakeLists.txt](cpp/examples/CMakeLists.txt)
- [cpp/examples/end_to_end.cpp](cpp/examples/end_to_end.cpp)
- [cpp/generated/libghidra/xrefs.pb.cc](cpp/generated/libghidra/xrefs.pb.cc)
- [cpp/generated/libghidra/xrefs.pb.h](cpp/generated/libghidra/xrefs.pb.h)
- [cpp/include/libghidra/functions.hpp](cpp/include/libghidra/functions.hpp)
- [cpp/include/libghidra/models.hpp](cpp/include/libghidra/models.hpp)
- [cpp/include/libghidra/session.hpp](cpp/include/libghidra/session.hpp)
- [cpp/include/libghidra/xrefs.hpp](cpp/include/libghidra/xrefs.hpp)

</details>



## Purpose and Scope
This section covers the public C++ API surface of the `libghidra` SDK, defining the composite client architecture, service interfaces (`ISessionClient`, `IFunctionsClient`, `IXrefsClient`), the monadic `StatusOr<T>` error-handling container, and the strongly-typed record model structs that mirror protocol buffer messages and Ghidra database objects.

Sources: `[cpp/include/libghidra/models.hpp:1-264]`, `[cpp/include/libghidra/session.hpp:1-92]`, `[cpp/include/libghidra/functions.hpp:1-76]`, `[cpp/include/libghidra/xrefs.hpp:1-48]()`

---

## The `IClient` Composite Interface and Service Headers

The `libghidra` C++ SDK exposes functionality through a modular hierarchy of abstract client interfaces under the `libghidra::client` namespace. These interfaces decouple the transport layer (remote HTTP via `HttpClient` or offline embedded via `LocalClient`) from consumer code.

The composite `Client` class inherits from multiple service-specific base classes:
* `ISessionClient`: Manages project lifecycles, program opening/closing, revisions, saving, analysis jobs, performance benchmarks, and program configuration options (`[cpp/include/libghidra/session.hpp:59-90]()`).
* `IFunctionsClient`: Provides access to function enumeration, basic blocks, control flow graph (CFG) edges, dominators, loops, switch tables, function frames, and function tags (`[cpp/include/libghidra/functions.hpp:18-75]()`).
* `IXrefsClient`: Queries cross-references across address ranges, specific destination addresses, and function boundaries (`[cpp/include/libghidra/xrefs.hpp:16-47]()`).

```mermaid
graph TD
    sub5[""Client""]
    sub1[""ISessionClient""] --> sub5
    sub2[""IFunctionsClient""] --> sub5
    sub3[""IXrefsClient""] --> sub5
    sub4[""IMemoryClient""] --> sub5
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Service Interface Composition.*

Sources: `[cpp/include/libghidra/session.hpp:59-90]`, `[cpp/include/libghidra/functions.hpp:18-75]`, `[cpp/include/libghidra/xrefs.hpp:16-47]()`

---

## Service Headers and Functional Contracts

Each domain service is encapsulated in dedicated header files under `cpp/include/libghidra/`.

| Service Header | Primary Interface | Key Capabilities |
| -------------- | ----------------- | ---------------- |
| `session.hpp` | `ISessionClient` | Project opening/creation, program import, save/discard, options configuration, transactions (`[cpp/include/libghidra/session.hpp:59-90]()`). |
| `functions.hpp` | `IFunctionsClient` | Function lookup, CFG traversal, basic blocks, loops, dominators, tags (`[cpp/include/libghidra/functions.hpp:18-75]()`). |
| `xrefs.hpp` | `IXrefsClient` | Forward and backward cross-reference resolution (`[cpp/include/libghidra/xrefs.hpp:16-47]()`). |
| `models.hpp` | (Structs) | Strongly-typed records (`MemoryBlockRecord`, `AnalyzerPatternMatch`, `PerfBenchmarkRecord`, etc.) (`[cpp/include/libghidra/models.hpp:1-264]()`). |

Sources: `[cpp/include/libghidra/models.hpp:1-264]`, `[cpp/include/libghidra/session.hpp:59-90]`, `[cpp/include/libghidra/functions.hpp:18-75]`, `[cpp/include/libghidra/xrefs.hpp:16-47]()`

---

## Monadic Error Handling via `StatusOr<T>`

Operations in `libghidra` that can fail return a `StatusOr<T>` object. This container holds either a valid value of type `T` or a `Status` struct detailing the error code and diagnostic message.

```mermaid
graph TD
    sub1[""ClientCall""] --> sub2[""StatusOr<T>""]
    sub2 --> sub3[""ok() == true -> .value""]
    sub2 --> sub4[""ok() == false -> .status""]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: `StatusOr<T>` Data Flow.*

Consumers typically inspect the result using `.ok()` before accessing `.value` or `.status`:
```cpp
auto funcs_resp = client.ListFunctions(0, UINT64_MAX, 0, 0);
if (!funcs_resp.ok()) {
  fprintf(stderr, "ListFunctions failed: %s\n", funcs_resp.status.message.c_str());
  return;
}
const auto& functions = funcs_resp.value->functions;
```
*Example consumption pattern from `[cpp/examples/end_to_end.cpp:29-36]()`.*

Sources: `[cpp/examples/end_to_end.cpp:29-36]`, `[cpp/include/libghidra/session.hpp:63-90]`, `[cpp/include/libghidra/functions.hpp:22-75]`, `[cpp/include/libghidra/xrefs.hpp:20-47]()`

---

## Record Model Structs

Data payloads returned by API calls are mapped directly to plain-old-data (POD) structs defined in `cpp/include/libghidra/models.hpp`. These models isolate callers from protocol buffer internal definitions.

### Key Model Structs
* **`HealthStatus`**: Reports server reachability, modification numbers, and capabilities (`[cpp/include/libghidra/models.hpp:38-45]()`).
* **`OpenProgramResponse`**: Contains program metadata, language ID, compiler specs, image base, and entry points (`[cpp/include/libghidra/models.hpp:47-61]()`).
* **`MemoryBlock` / `MemoryBlockRecord`**: Encapsulates memory section boundaries, read/write/execute permissions, and volatility flags (`[cpp/include/libghidra/models.hpp:232-245]()`).
* **`AnalyzerPatternMatch`**: Tracks analyzer toggles matched during binary import (`[cpp/include/libghidra/models.hpp:89-93]()`).
* **`PerfBenchmarkRecord`**: Performance benchmark records mirroring the `perf_benchmarks` database table (`[cpp/include/libghidra/models.hpp:128-139]()`).

Sources: `[cpp/include/libghidra/models.hpp:38-245]()`

---

# Page: HttpClient Transport

# HttpClient Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/libghidra/api.hpp](cpp/include/libghidra/api.hpp)
- [cpp/include/libghidra/http.hpp](cpp/include/libghidra/http.hpp)
- [cpp/src/http_client.cpp](cpp/src/http_client.cpp)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java)
- [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java](ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java)

</details>



## Purpose and Scope
The `HttpClient` transport layer in libghidra provides the synchronous remote communication backend (`libghidra::client::HttpClient`) bridging client applications to the Ghidra Java host extension (`libghidra.host.http.LibGhidraHttpServer`). This page details the configuration of `cpp-httplib`, base URL parsing rules, keep-alive behaviors, exponential backoff and jitter algorithms for retries, idempotency semantics, out-of-band cancellation, and shutdown lifecycle propagation.

Sources: `cpp/include/libghidra/http.hpp`, `cpp/src/http_client.cpp`, `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java`

---

## 1. Configuration Options and Base URL Parsing
The `HttpClient` is initialized with an `HttpClientOptions` struct which dictates network parameters, timeouts, retry thresholds, and client identity headers `[cpp/include/libghidra/http.hpp:18-34]`. 

### `HttpClientOptions` Parameters
| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `base_url` | `std::string` | `"http://127.0.0.1:18080"` | Target HTTP server endpoint (HTTP only; HTTPS is rejected) |
| `auth_token` | `std::string` | `""` | Optional shared-secret bearer token for request authorization |
| `client_id` | `std::string` | `""` | Client identifier sent via `X-LibGhidra-Client` for scoped cancellations |
| `connect_timeout` | `std::chrono::milliseconds` | `3000` | TCP connection establishment timeout |
| `read_timeout` | `std::chrono::milliseconds` | `120000` | Socket read timeout (extended for long-running decompilation/analysis) |
| `write_timeout` | `std::chrono::milliseconds` | `15000` | Socket write timeout |
| `max_retries` | `int` | `0` | Maximum retry attempts for failed idempotent requests |
| `initial_backoff` | `std::chrono::milliseconds` | `100` | Base backoff duration before jitter |
| `max_backoff` | `std::chrono::milliseconds` | `5000` | Upper bound for exponential backoff delay |
| `jitter` | `bool` | `true` | Apply random jitter to backoff intervals |

The transport enforces strict base URL formatting rules. When `HttpClient` constructs, `parse_base_url` strips leading/trailing whitespace, rejects `https://` schemas, ensures no path segments are embedded, and validates port boundaries `[cpp/src/http_client.cpp:61-109]`.

```mermaid
graph TD
    ClientCall["Client Call: HttpClient::HttpClient(HttpClientOptions)"] --> Parse["parse_base_url(base_url)"]
    Parse --> CheckProto{"Schema check"}
    CheckProto -->|"https://"| ErrHTTPS["Error: config_error (HTTPS unsupported)"]
    CheckProto -->|"http://"| CheckPath{"Path segment check"}
    CheckPath -->|"Has path (/)"| ErrPath["Error: config_error (Path forbidden)"]
    CheckPath -->|"Host:Port only"| ParsePort["Extract and validate port (1-65535)"]
    ParsePort --> InitHttp["Initialize cpp-httplib Client"]

    style ClientCall fill:#none,stroke:#333,stroke-width:2px
    style Parse fill:#none,stroke:#333,stroke-width:2px
    style InitHttp fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 1: Natural Language Space to Code Entity Space — Base URL Parsing and Client Initialization Pipeline.*

Sources: `cpp/include/libghidra/http.hpp:18-34`, `cpp/src/http_client.cpp:61-109`

---

## 2. Timeout and Connection Management
`HttpClient` delegates network operations to an embedded `httplib::Client` instance configured via `HttpClientOptions`. 

* **Timeouts**: Socket timeouts are converted from `std::chrono::milliseconds` to time/usec structures using `to_sec_usec` and applied directly to socket descriptors `[cpp/src/http_client.cpp:111-118]`.
* **Keep-Alive**: Persistent HTTP/1.1 connections are utilized by default to eliminate TCP handshaking latency across high-frequency RPC calls (such as memory reads or listing traversals).
* **Dedicated Cancellation Channel**: Because primary RPC channels can be blocked on long-running decompiler queries or analysis passes, `Cancel()` executes on a separate out-of-band HTTP connection socket to ensure cooperative abort requests are never blocked behind active workloads `[cpp/include/libghidra/http.hpp:50-52]`.

Sources: `cpp/include/libghidra/http.hpp:50-52`, `cpp/src/http_client.cpp:111-118`

---

## 3. Retry, Exponential Backoff, and Jitter
When `max_retries > 0`, transient network failures or server-side thread pool exhaustion triggers automatic retries. The backoff interval scales exponentially with the attempt counter, capped at `max_backoff`, and optionally randomized with full jitter to prevent thundering herd phenomena against the Java HTTP server (`LibGhidraHttpServer`).

```mermaid
graph TD
    Execute["Execute RPC Request"] --> Success{"Succeeded?"}
    Success -->|"Yes"| ReturnVal["Return StatusOr<T>"]
    Success -->|"No"| RetryCheck{"Attempt < max_retries AND Idempotent?"}
    RetryCheck -->|"No"| ReturnErr["Return Error Status"]
    RetryCheck -->|"Yes"| CalcBackoff["Calculate Exponential Backoff"]
    CalcBackoff --> ApplyJitter{"options.jitter == true?"}
    ApplyJitter -->|"Yes"| Randomize["Multiply by Uniform Random [0.0, 1.0]"]
    ApplyJitter -->|"No"| Sleep["std::this_thread::sleep_for(backoff)"]
    Randomize --> Sleep
    Sleep --> Execute

    style Execute fill:#none,stroke:#333,stroke-width:2px
    style CalcBackoff fill:#none,stroke:#333,stroke-width:2px
    style Sleep fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 2: Retry and Backoff Execution Flow with Jitter.*

Sources: `cpp/include/libghidra/http.hpp:30-34`, `cpp/src/http_client.cpp:1-200`

---

## 4. Idempotency Rules and Protocol Dispatch
All requests travel via HTTP `POST` methods against the server endpoint. Payloads are serialized using Google Protocol Buffers (`google::protobuf::Any` and domain-specific RPC envelopes).

### Idempotency Classification
* **Idempotent Methods**: Read-only queries (`ReadBytes`, `GetFunction`, `ListFunctions`, `ListMemoryBlocks`, decompiler queries) are marked safe for automatic retry under network failure.
* **Non-Idempotent Methods**: State-mutating operations (`WriteBytes`, `PatchBytesBatch`, `CreateFunction`, `ImportProgram`, `CloseProgram`) are restricted from automatic retries unless explicitly wrapped by higher-level transaction logic to prevent duplicate state application on partial failures.

### Request Headers
Every outbound request injects tracing and authentication headers:
* `Authorization`: Set to `Bearer <auth_token>` if `auth_token` is non-empty.
* `X-LibGhidra-Client`: Populated with `client_id` if specified, allowing the Ghidra server (`LibGhidraHttpServer`) to scope cooperative cancellation targets (`Cancel()`) to the calling client instance rather than aborting all concurrent server jobs `[cpp/include/libghidra/http.hpp:21-26, ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:46-47]`.

Sources: `cpp/include/libghidra/http.hpp:18-34`, `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:40-48`

---

## 5. Shutdown Policy and Diagnostics
Client session termination passes through `ShutdownPolicy` mappings which dictate whether program modifications are saved, discarded, or left unmodified upon disconnect `[cpp/src/http_client.cpp:120-132]`:

```cpp
libghidra::ShutdownPolicy to_proto_shutdown_policy(ShutdownPolicy policy) {
  switch (policy) {
    case ShutdownPolicy::kSave:
      return libghidra::SHUTDOWN_POLICY_SAVE;
    case ShutdownPolicy::kDiscard:
      return libghidra::SHUTDOWN_POLICY_DISCARD;
    case ShutdownPolicy::kNone:
      return libghidra::SHUTDOWN_POLICY_NONE;
    case ShutdownPolicy::kUnspecified:
    default:
      return libghidra::SHUTDOWN_POLICY_UNSPECIFIED;
  }
}
```
*Code Snippet: Shutdown policy translation to protocol buffer enums [cpp/src/http_client.cpp:120-132]*.

The transport also supports out-of-band telemetry and diagnostic collection via performance benchmark methods (`AddPerfBenchmark`, `ListPerfBenchmarks`, `ClearPerfBenchmarks`, `DeletePerfBenchmark`), allowing clients to measure remote RPC round-trip latencies and server-side execution overheads `[cpp/include/libghidra/http.hpp:65-70]`.

Sources: `cpp/include/libghidra/http.hpp:65-70`, `cpp/src/http_client.cpp:120-132`, `ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:41-74`

---

# Page: Local Offline Backend

# Local Offline Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/README.md](cpp/README.md)
- [cpp/src/local_arch_adapter.cpp](cpp/src/local_arch_adapter.cpp)
- [cpp/src/local_client.cpp](cpp/src/local_client.cpp)
- [python/src/libghidra/async_client.py](python/src/libghidra/async_client.py)
- [python/src/libghidra/client.py](python/src/libghidra/client.py)
- [rust/src/client.rs](rust/src/client.rs)
- [rust/src/local.rs](rust/src/local.rs)

</details>



## Purpose and Scope

The local offline backend (`LocalClient`) provides a standalone binary analysis and decompilation engine embedding Ghidra's C++ Sleigh decompiler directly [cpp/README.md:1-7](). It implements the shared `IClient` interface [cpp/README.md:7]() without requiring a Java runtime, network loopback, or a running Ghidra instance [cpp/README.md:1-3](). This page outlines its high-level architecture, address-driven semantics, concurrency controls, and links to specialized child pages.

Sources: `[cpp/README.md:1-7]`, `[cpp/src/local_client.cpp:196-199]()`

---

## Architecture and Core Concepts

`LocalClient` coordinates multiple subsystems to parse binaries, manage analysis state, and drive the decompiler pool. The architecture bridges client-facing API requests to underlying C++ engine components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Client["Client Application"]
        Options["Local Client Options"]
    end

    subgraph "Code Entity Space"
        LC["libghidra::client::LocalClient\n[cpp/src/local_client.cpp]"]
        Pool["libghidra::client::DecompilerPool\n[cpp/src/decompiler_pool.hpp]"]
        Adapter["libghidra::client::detail::LocalArchAdapter\n[cpp/src/local_arch_adapter.hpp]"]
        Engine["ghidra_standalone Engine\n[cpp/src/engine]"]
    end

    Client -->|Calls IClient methods| LC
    Options -->|Configures pool_size, default_arch| LC
    LC -->|Delegates parallel work| Pool
    LC -->|Dispatches queries| Adapter
    Pool -->|Executes Sleigh/P-code| Engine
    Adapter -->|Translates records| Engine
```
Sources: `[cpp/src/local_client.cpp:196-199]`, `[cpp/src/local_arch_adapter.hpp:1-30]()`, `[cpp/src/engine]()`

---

## Address-Driven Semantics and Limitations

Because `LocalClient` runs without a pre-indexed server-side analysis pass, program-wide enumeration depends on how the program was opened [cpp/README.md:11-15]():

- **From a Ghidra project** (`OpenProgramRequest::project_path`): functions and symbols are read directly from the project database, and cross-references mirror live host behavior [cpp/README.md:16-20]().
- **From a bare binary** (`program_path`): only loader symbols (PE/ELF exports and imports) are available [cpp/README.md:21-22](). Global enumeration features like `ListLeafFunctions` return `not_supported` [cpp/README.md:22-23](). Callers must drive queries via explicit addresses (`GetDecompilation`, `ListInstructions`, `ReadBytes`, `CreateFunction`) [cpp/README.md:23-25]().

`range_end` follows an inclusive upper-bound convention identical to the live host: `(addr, addr)` represents a point lookup, and `range_end = 0` or `UINT64_MAX` represents the full address space [cpp/README.md:27-28]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        OpenReq["Open Program Request"]
        BareBin["Bare Binary File"]
        ProjDb["Ghidra Project DB"]
    end

    subgraph "Code Entity Space"
        OpFn["libghidra::client::LocalClient::OpenProgram\n[cpp/src/local_client.cpp]"]
        EnumLeaf["LocalArchAdapter::ListLeafFunctions\n[cpp/src/local_arch_adapter.cpp]"]
    end

    OpenReq --> OpFn
    BareBin -->|Loader Symbols Only| OpFn
    ProjDb -->|Full Symbol Table & Xrefs| OpFn
    OpFn -->|Bare Binary| EnumLeaf
    EnumLeaf -->|Returns not_supported| ClientErr["Return Error Code"]
```
Sources: `[cpp/README.md:11-28]`, `[cpp/src/local_client.cpp:196-199]`, `[cpp/src/local_arch_adapter.cpp:41-60]()`

---

## Concurrency, CoW Overlay, and Request Mutex

`LocalClient` manages thread safety and state mutations through internal synchronization mechanisms:
- **Request Mutex**: Ensures serialized access to single-threaded decompiler sessions and program state alterations [cpp/src/local_client.cpp:18-22]().
- **Copy-on-Write (CoW) Overlay**: Modifications to memory patches, comments, and symbols operate over an in-memory overlay layer, preventing modification of the underlying immutable binary image unless saved via state persistence [cpp/README.md:80-81]().

Sources: `[cpp/src/local_client.cpp:18-22]`, `[cpp/README.md:80-81]()`

---

## Sleigh Spec Cache and Configuration

Initialization of `LocalClient` is governed by `LocalClientOptions` [cpp/README.md:66-83](), `[rust/src/local.rs:40-52]()`, which controls:
- `ghidra_root`: Path to the Ghidra source tree for `.sla`, `.pspec`, and `.cspec` files (defaults to embedded specs if empty) [cpp/README.md:77-79]().
- `state_path`: XML persistence path for saving/loading analysis state [cpp/README.md:80]().
- `default_arch`: Sleigh language ID hint (e.g., `"x86:LE:64:default"`) or auto-detection [cpp/README.md:81]().
- `pool_size`: Number of independent decompiler instances allocated for parallel operations [cpp/README.md:82]().

Sources: `[cpp/README.md:66-83]`, `[rust/src/local.rs:40-52]()`

---

## Child Pages

For detailed technical specifications, refer to the following child pages:

- [Embedded Decompiler Engine](#3.3.1) — Covers `cpp/src/engine`: initialization of `ghidra_cpp`, `ghidra_decompiler`, core and project types, program listing, the `ghidradb` project format, and host printing utilities.
- [Arch Adapter, Decompiler Pool and Symbols](#3.3.2) — Covers `local_arch_adapter`, `decompiler_pool` parallelism, symbol entry storage, and local test hooks.
- [Ghidra Source Patches and Spec Embedding](#3.3.3) — Covers `cpp/patches/*.patch` (BFD autodetect, callotherfixup tolerance, raw stream reads) and Sleigh spec embedding scripts (`embed_specs.py`, `EmbedSpecs.cmake`).

Sources: `[cpp/src/engine]()`, `[cpp/patches/]()`

---

# Page: Embedded Decompiler Engine

# Embedded Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/engine/ghidra_decompiler.cpp](cpp/src/engine/ghidra_decompiler.cpp)
- [cpp/src/engine/ghidra_decompiler.h](cpp/src/engine/ghidra_decompiler.h)
- [cpp/src/engine/ghidradb/ghidra_project.cpp](cpp/src/engine/ghidradb/ghidra_project.cpp)
- [cpp/src/engine/ghidradb/ghidra_project.h](cpp/src/engine/ghidradb/ghidra_project.h)

</details>



## Purpose and Scope
The embedded decompiler engine located in `cpp/src/engine` provides an offline, in-process C++ implementation of Ghidra's decompilation pipeline and project database reader. It allows clients to initialize Sleigh architectures, load binaries or packed Ghidra databases (`.ghidra` / `.gpr`), manage types and symbols, patch memory via Copy-on-Write (CoW) overlays, and decompile functions directly to C source code without requiring a running Java runtime or an external RPC server.

---

## 1. Engine Initialization and Thread Safety

Ghidra's underlying decompiler library (`libdecomp`) maintains process-wide global state across capability registries, attribute registries, Sleigh specification path lists, and language descriptions [cpp/src/engine/ghidra_decompiler.cpp:108-114](). Because multiple threads instantiating `Decompiler` instances concurrently can corrupt this global state or cause deadlocks, the engine serializes all setup and teardown steps using a static recursive mutex (`engine_setup_mutex`) [cpp/src/engine/ghidra_decompiler.cpp:117-121]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    ClientCall["Decompiler::Decompiler()"] --> MutexAcquire["engine_setup_mutex()"]
    MutexAcquire --> LibInit["startDecompilerLibrary()"]
    LibInit --> SpecLoad["Load Sleigh Specs (.sla/.pspec)"]
    SpecLoad --> MutexRelease["Release Mutex"]
    
    style ClientCall fill:#fff,stroke:#000,stroke-width:1px
    style MutexAcquire fill:#fff,stroke:#000,stroke-width:1px
    style LibInit fill:#fff,stroke:#000,stroke-width:1px
    style SpecLoad fill:#fff,stroke:#000,stroke-width:1px
    style MutexRelease fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [cpp/src/engine/ghidra_decompiler.cpp:108-121]()*

The public `Decompiler` class manages its internal state via a private implementation struct, `Decompiler::Impl`, which holds the underlying Ghidra `Architecture` pointer, project metadata, listing database, and type maps [cpp/src/engine/ghidra_decompiler.cpp:128-172]().

---

## 2. Load Image Overlays and Memory Architecture

To support binary patching, memory adjustments, and sparse virtual address mapping without modifying underlying raw images, the engine implements specialized `LoadImage` subclasses [cpp/src/engine/ghidra_decompiler.cpp:42-106]().

### OverlayLoadImage
`OverlayLoadImage` wraps an underlying `LoadImage` and provides a Copy-on-Write (CoW) memory patch layer [cpp/src/engine/ghidra_decompiler.cpp:42-75](). Reads fall through to the underlying image unless an override has been explicitly recorded via `writeByte()` or `writeBytes()` [cpp/src/engine/ghidra_decompiler.cpp:53-60, 65-70](). Upon destruction, it correctly frees the wrapped loader to prevent memory leaks [cpp/src/engine/ghidra_decompiler.cpp:47-51]().

### ProjectRunsLoadImage
`ProjectRunsLoadImage` handles memory segments residing outside the flattened scratch image (such as PE thread environment blocks or far-away mapped regions) [cpp/src/engine/ghidra_decompiler.cpp:83-106](). It checks specific memory runs (`ghidra_db::MemoryImage::Run`) before delegating to the underlying loader [cpp/src/engine/ghidra_decompiler.cpp:89-98]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    ReadReq["LoadImage::loadFill()"] --> CheckOverlay["OverlayLoadImage::loadFill()"]
    CheckOverlay --> PatchFound{"Byte Patched?"}
    PatchFound -- "Yes" --> ReturnPatch["Return Patched Byte"]
    PatchFound -- "No" --> CheckRuns["ProjectRunsLoadImage::loadFill()"]
    CheckRuns --> RunFound{"Matches Memory Run?"}
    RunFound -- "Yes" --> ReturnRun["Copy Run Bytes"]
    RunFound -- "No" --> Fallback["Underlying LoadImage::loadFill()"]
    
    style ReadReq fill:#fff,stroke:#000,stroke-width:1px
    style CheckOverlay fill:#fff,stroke:#000,stroke-width:1px
    style PatchFound fill:#fff,stroke:#000,stroke-width:1px
    style ReturnPatch fill:#fff,stroke:#000,stroke-width:1px
    style CheckRuns fill:#fff,stroke:#000,stroke-width:1px
    style RunFound fill:#fff,stroke:#000,stroke-width:1px
    style ReturnRun fill:#fff,stroke:#000,stroke-width:1px
    style Fallback fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [cpp/src/engine/ghidra_decompiler.cpp:42-106]()*

---

## 3. Ghidra Project Database Reader (`ghidradb`)

The `ghidra_db` namespace implements parsers for Ghidra project storage structures, extracting functions, symbols, signatures, namespaces, and data types directly from project databases [cpp/src/engine/ghidradb/ghidra_project.h:21-163]().

### Key Project Data Structures

| Struct Name | Code File | Role / Description |
| :--- | :--- | :--- |
| `FunctionEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:49-69` | Represents a stored function, including its name, address, symbol ID, call flags, body address ranges, and local variables. |
| `SignatureEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:93-110` | Represents a function signature (return type, calling convention, varargs, parameters, custom storage) resolved through thunk chains. |
| `LocalVariableEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:40-47` | Holds local variable names, type IDs, first-use offsets, and parsed storage varnodes. |
| `ExternalRefEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:116-120` | Maps import address table (IAT) slots to external functions and their signatures. |
| `DataEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:124-132` | Defines data items with explicit lengths, type IDs, and mutability settings. |
| `LabelEntry` | `cpp/src/engine/ghidradb/ghidra_project.h:135-143` | Represents non-function symbol table labels with namespace links and source flags. |

*Sources: [cpp/src/engine/ghidradb/ghidra_project.h:21-163]()*

Variable storage strings are parsed via internal helper functions like `parseStorage()`, which converts serialized specifications (such as `Stack[-0x10]:4` or `ram:140008000:4`) into structured `VarnodeEntry` vectors [cpp/src/engine/ghidradb/ghidra_project.cpp:83-117]().

---

## 4. Program Listing, Types, and Decompilation Execution

### Program Listing and Declarations
The `ProgramListing` class (`cpp/src/engine/program_listing.h`) tracks addresses, comments, defined instructions, bookmarks, and data references. The decompiler supports parsing complex C-style declarations (`parseDeclarations()`) into Ghidra data types, handling structs, unions, enums, and typedefs while supporting atomic rollback on syntax errors (`kParse`) [cpp/src/engine/ghidra_decompiler.h:175-181]().

### Decompilation Pipeline
When `Decompiler::decompileAt(uint64_t address)` is invoked:
1. The engine looks up the target function boundaries and saved prototype states [cpp/src/engine/ghidra_decompiler.cpp:128-142]().
2. A `Funcdata` object is constructed and populated via Ghidra's analysis pipeline and `FunctionState` rehydration.
3. The decompiler transforms P-code operations into high-level syntax trees.
4. Output is formatted into C source text using `host_print.h` formatting rules.

---
Sources:
- [cpp/src/engine/ghidra_decompiler.cpp]()
- [cpp/src/engine/ghidra_decompiler.h]()
- [cpp/src/engine/ghidradb/ghidra_project.cpp]()
- [cpp/src/engine/ghidradb/ghidra_project.h]()

---

# Page: Arch Adapter, Decompiler Pool and Symbols

# Arch Adapter, Decompiler Pool and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/local_arch_adapter.cpp](cpp/src/local_arch_adapter.cpp)
- [cpp/src/symbol_entry.hpp](cpp/src/symbol_entry.hpp)

</details>



## Purpose and Scope

This page documents the internal implementation of the local offline client architecture within libghidra. It covers `cpp/src/local_arch_adapter.cpp` and `cpp/src/symbol_entry.hpp`, detailing address space normalization, exception handling, datatype mapping, symbol storage downcasting, namespace scoping, decompiler pool parallelism, and test hook infrastructure.

Sources: `cpp/src/local_arch_adapter.cpp:1-40`, `cpp/src/symbol_entry.hpp:1-25`

---

## Local Architecture Adapter (`local_arch_adapter.cpp`)

The local architecture adapter acts as the bridge between high-level client requests and the underlying Ghidra decompiler and database subsystems. It implements address space scanning, exception translation, datatype reflection, and local variable identification.

### Range Normalization and Address Sentinels
Range-based listing and instruction sweeps rely on `normalize_range_end` to handle sentinel values. A `range_end` of `0` is treated as an unbounded sweep represented by `kAllRangeEnd` (`UINT64_MAX`), preventing zero-bound mismatches against the upstream Ghidra engine.

```cpp
// cpp/src/local_arch_adapter.cpp
constexpr std::uint64_t kAllRangeEnd = UINT64_MAX;

std::uint64_t normalize_range_end(std::uint64_t range_end) {
  return range_end == 0 ? kAllRangeEnd : range_end;
}
```

Sources: `cpp/src/local_arch_adapter.cpp:43-54`

### Exception Translation
Ghidra decompiler engine routines throw low-level engine exceptions such as `RecovError` and `LowlevelError` which do not inherit from `std::exception`. The helper function `describe_current_exception` safely inspects active exceptions inside `catch` blocks and retrieves their explanation strings.

```cpp
std::string describe_current_exception() {
  try {
    throw;
  } catch (const RecovError& e) {
    return e.explain;
  } catch (const LowlevelError& e) {
    return e.explain;
  } catch (const std::exception& e) {
    return e.what();
  } catch (...) {
    return "unknown exception";
  }
}
```

Sources: `cpp/src/local_arch_adapter.cpp:62-80`

### Stack Offset Parsing and Local ID Resolution
Local variables use identifier strings structured as `local:Stack[<off>]`. The helper `parse_stack_offset_from_local_id` extracts signed offsets while tolerating surrounding whitespace and trailing suffixes (such as size or first-use markers). `local_id_resolves` uses exact matching, stack offset evaluation, and plain name matching to resolve client queries against enumeration records.

Sources: `cpp/src/local_arch_adapter.cpp:90-139`

### Datatype Reflection Helpers
`type_kind` and `type_length` interrogate Ghidra `Datatype` instances to resolve type metadata:
* `type_kind`: Inspects typedef wrappers via `getTypedef()`, checks enum flags, and maps metatypes (`TYPE_STRUCT`, `TYPE_UNION`, `TYPE_PTR`, `TYPE_ARRAY`, `TYPE_CODE`) to category strings.
* `type_length`: Resolves byte sizes, returning `-1` for un-sized function definitions and enforcing a minimum size of `1` for empty composites.

Sources: `cpp/src/local_arch_adapter.cpp:156-190`

Sources: `cpp/src/local_arch_adapter.cpp:41-193`

---

## Symbol Entry Storage and Scoping (`symbol_entry.hpp`)

Ghidra separates symbol storage into address-mapped entries (`MapEntry`) and dynamic hash-identified entries (`DynamicEntry`). The header `symbol_entry.hpp` provides type-safe downcasting helpers and hierarchical scope navigation.

### Type-Safe Downcasting
Instead of relying on sentinel values (such as invalid addresses or zero hashes), storage kind is encoded via C++ inheritance. The inline helpers `as_map_entry` and `as_dynamic_entry` perform safe `dynamic_cast` operations.

```cpp
inline const ghidra::MapEntry* as_map_entry(const ghidra::SymbolEntry* entry) {
  return entry ? dynamic_cast<const ghidra::MapEntry*>(entry) : nullptr;
}

inline const ghidra::DynamicEntry* as_dynamic_entry(
    const ghidra::SymbolEntry* entry) {
  return entry ? dynamic_cast<const ghidra::DynamicEntry*>(entry) : nullptr;
}
```

Sources: `cpp/src/symbol_entry.hpp:24-36`

### Namespace Scoping and Address Mapping
* `for_each_namespace_scope`: Recursively traverses scope trees starting from the global scope, skipping function-local `ScopeLocal` scopes where local variables reside.
* `find_addr_any_scope`: Locates a symbol entry starting at a specific address across any enclosing namespace scope using `Database::mapScope`.
* `namespace_path`: Formats scope hierarchies into `::`-separated namespace strings (defaulting to `"Global"` for root scopes).

Sources: `cpp/src/symbol_entry.hpp:37-68`

Sources: `cpp/src/symbol_entry.hpp:1-70`

---

## Decompiler Pool Parallelism

The local client uses a decompiler pool pattern to execute decompilation tasks concurrently. Because Ghidra's decompiler architecture involves mutable state per analysis pass, instances are pooled to isolate concurrent worker threads while preventing race conditions over shared program databases.

Sources: `cpp/src/local_arch_adapter.cpp:1-29`

---

## Local Test Hooks

When compiled with `LIBGHIDRA_LOCAL_TEST_HOOKS`, the local backend exposes hook variables to facilitate offline integration testing and fault injection.

```cpp
#ifdef LIBGHIDRA_LOCAL_TEST_HOOKS
namespace testhooks {
void (*post_decompile_fault)() = nullptr;
int analysis_clear_count = 0;
}  // namespace testhooks
#endif
```

Sources: `cpp/src/local_arch_adapter.cpp:26-39`

---

## Architecture Flow and Code Mappings

### Diagram: Natural Language Space to Code Entity Space (Symbols & Scopes)
The following diagram connects conceptual symbol management ideas to their exact implementations in `symbol_entry.hpp`.

```mermaid
graph TD
    A["GlobalScopeTraversal"] -->|Calls| B["for_each_namespace_scope"]
    C["AddressMappedLookup"] -->|Calls| D["find_addr_any_scope"]
    E["SymbolStorageDiscriminator"] -->|Uses| F["as_map_entry"]
    E -->|Uses| G["as_dynamic_entry"]
    H["NamespacePathFormatter"] -->|Calls| I["namespace_path"]

    subgraph "cpp/src/symbol_entry.hpp"
        B
        D
        F
        G
        I
    end
```

Sources: `cpp/src/symbol_entry.hpp:24-68`

### Diagram: Natural Language Space to Code Entity Space (Arch Adapter & Exceptions)
This diagram maps local adapter routines and error handling constructs to their definitions in `local_arch_adapter.cpp`.

```mermaid
graph TD
    A["RangeNormalization"] -->|Defines| B["normalize_range_end"]
    C["ExceptionTranslation"] -->|Defines| D["describe_current_exception"]
    E["StackOffsetExtraction"] -->|Defines| F["parse_stack_offset_from_local_id"]
    G["DatatypeReflection"] -->|Defines| H["type_kind"]
    G -->|Defines| I["type_length"]
    J["TestingHooks"] -->|Defines| K["testhooks::post_decompile_fault"]

    subgraph "cpp/src/local_arch_adapter.cpp"
        B
        D
        F
        H
        I
        K
    end
```

Sources: `cpp/src/local_arch_adapter.cpp:43-190`

---

# Page: Ghidra Source Patches and Spec Embedding

# Ghidra Source Patches and Spec Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/bindings/CMakeLists.txt](cpp/bindings/CMakeLists.txt)
- [cpp/bindings/include/libghidra/rust_bridge.hpp](cpp/bindings/include/libghidra/rust_bridge.hpp)
- [cpp/cmake/EmbedSpecs.cmake](cpp/cmake/EmbedSpecs.cmake)
- [cpp/cmake/GhidraSources.cmake](cpp/cmake/GhidraSources.cmake)
- [cpp/embed_specs.py](cpp/embed_specs.py)
- [cpp/patches/0001-bfd-sleigh-target-autodetect.patch](cpp/patches/0001-bfd-sleigh-target-autodetect.patch)
- [cpp/patches/0002-ignore-unknown-callotherfixup-userops.patch](cpp/patches/0002-ignore-unknown-callotherfixup-userops.patch)
- [cpp/patches/0003-rawloadimage-robust-stream-reads.patch](cpp/patches/0003-rawloadimage-robust-stream-reads.patch)

</details>



## Purpose and Scope
This page details the modifications applied to upstream Ghidra decompiler source files and the build-time asset embedding pipeline used by `libghidra`. The local offline backend (`LocalClient`) embeds Sleigh processor specifications (`.sla`, `.pspec`, `.cspec`, `.ldefs`) directly into the binary via `embed_specs.py` and `EmbedSpecs.cmake`, and applies targeted patches to the upstream Ghidra decompiler C++ codebase (`cpp/patches/`) to improve loader robustness, handle missing userops gracefully, and support BFD target auto-detection.

---

## 1. Ghidra Decompiler Source Patches (`cpp/patches/*.patch`)

To ensure reliable execution within standalone C++ environments outside the full Java-based Ghidra runtime, `libghidra` applies three patch files to upstream decompiler components during build setup.

### BFD Target Auto-Detection (`0001-bfd-sleigh-target-autodetect.patch`)
The upstream BFD architecture loader expects explicit target specifications. The patch modifies `BfdArchitecture::buildLoader` and `LoadImageBfd::open` to allow GNU BFD to auto-detect object file formats from the file header when a Sleigh language ID is provided as the target hint [cpp/patches/0001-bfd-sleigh-target-autodetect.patch:1-25]().

### CallOtherFixup Tolerance (`0002-ignore-unknown-callotherfixup-userops.patch`)
Decompiler specifications frequently reference architecture-specific userops in `<callotherfixup>` elements. If a loaded language omits a referenced userop, upstream throws a fatal `LowlevelError`. The patch wraps `UserPcodeOp::decode` in `UserOpManage::decodeCallOtherFixup` within `userop.cc` to catch `LowlevelError` where the explain string starts with `"Unknown userop name in <callotherfixup>: "` and returns safely without crashing initialization [cpp/patches/0002-ignore-unknown-callotherfixup-userops.patch:1-20]().

### Robust Raw Stream Reads (`0003-rawloadimage-robust-stream-reads.patch`)
The `RawLoadImage` implementation opens files in text mode by default, causing `0x1A` (Ctrl-Z) bytes on Windows to terminate reads prematurely, and collapses CRLF pairs. The patch opens streams with `ios::binary`, clears stream `failbit` errors prior to seeks, and advances offsets by `gcount()` rather than requested sizes to prevent infinite loops on short reads [cpp/patches/0003-rawloadimage-robust-stream-reads.patch:1-38]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["BFD Auto-Detection"] --> B["CallOtherFixup Tolerance"] --> C["Robust Raw Stream Reads"]
    end
    subgraph Code_Entity_Space
        D["LoadImageBfd::open() cpp/patches/0001-bfd-sleigh-target-autodetect.patch:16-26"]
        E["UserOpManage::decodeCallOtherFixup() cpp/patches/0002-ignore-unknown-callotherfixup-userops.patch:3-19"]
        F["RawLoadImage::loadFill() cpp/patches/0003-rawloadimage-robust-stream-reads.patch:15-36"]
    end
    A --> D
    B --> E
    C --> F
```

Sources:
- `cpp/patches/0001-bfd-sleigh-target-autodetect.patch`
- `cpp/patches/0002-ignore-unknown-callotherfixup-userops.patch`
- `cpp/patches/0003-rawloadimage-robust-stream-reads.patch`

---

## 2. Processor Spec Embedding Pipeline (`embed_specs.py` & `EmbedSpecs.cmake`)

The local decompiler engine requires access to processor specifications (`.sla`, `.pspec`, `.cspec`, `.ldefs`) at runtime. Rather than depending on an external directory tree, `libghidra` compiles these files into zlib-compressed C byte arrays.

### Generator Script (`embed_specs.py`)
The Python script walks the `Ghidra/Processors` directory, identifies all valid spec files, parses `.ldefs` using `xml.etree.ElementTree` to build language-to-compiler mappings, and generates C++ source files alongside Python language indexes [cpp/embed_specs.py:1-167]().

Key functions within `embed_specs.py`:
- `sanitize_name(rel_path)`: Converts relative file paths into valid C identifiers prefixed with `spec_` [cpp/embed_specs.py:27-34]().
- `collect_spec_files(ghidra_src, processors)`: Filters and collects absolute and relative paths for matching spec files [cpp/embed_specs.py:37-62]().
- `collect_language_index(specs)`: Parses `.ldefs` XML files to index supported compiler IDs per language [cpp/embed_specs.py:65-86]().
- `write_python_language_index(languages, output_path)`: Exports `libghidra.known_languages` as an importable module [cpp/embed_specs.py:89-111]().

### CMake Integration (`EmbedSpecs.cmake`)
CMake executes `embed_specs.py` at configure time via `execute_process`, generating `embedded_specs.cpp`, `embedded_specs.h`, `embedded_specs.fingerprint`, and `known_languages.py` [cpp/cmake/EmbedSpecs.cmake:1-51](). To avoid redundant regeneration when modifying the tree, `embed_specs.py` computes an input set fingerprint combining sorted relative paths and file sizes [cpp/embed_specs.py:143-167]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Ghidra Processors Directory"] --> B["Python Spec Generator"] --> C["CMake Configure Step"]
    end
    subgraph Code_Entity_Space
        D["collect_spec_files() cpp/embed_specs.py:37-62"]
        E["generate() cpp/embed_specs.py:123-167"]
        F["EmbedSpecs.cmake cpp/cmake/EmbedSpecs.cmake:31-40"]
    end
    A --> D
    B --> E
    C --> F
```

Sources:
- `cpp/embed_specs.py`
- `cpp/cmake/EmbedSpecs.cmake`

---

# Page: C++ Build System

# C++ Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/bindings/CMakeLists.txt](cpp/bindings/CMakeLists.txt)
- [cpp/cmake/EmbedSpecs.cmake](cpp/cmake/EmbedSpecs.cmake)
- [cpp/cmake/GhidraSources.cmake](cpp/cmake/GhidraSources.cmake)

</details>



The C++ build system of `libghidra` is driven by CMake [cpp/CMakeLists.txt:14-17]() and orchestrates the compilation of two primary targets: `libghidra_client` (the remote client interface, protobuf stubs, and HTTP transport) and `libghidra_local` (the offline backend embedding Ghidra's decompiler engine, Sleigh translators, and architecture adapters). It coordinates external dependencies via `FetchContent`, handles source partitions mirroring Ghidra's upstream Makefile [cpp/cmake/GhidraSources.cmake:9-12](), and configures Python native bindings via nanobind [cpp/bindings/CMakeLists.txt:9-30]().

---

## CMake Options and Configuration

The top-level `cpp/CMakeLists.txt` exposes several configuration options that dictate build behavior, target availability, and third-party dependencies [cpp/CMakeLists.txt:26-32]():

- `LIBGHIDRA_WITH_LOCAL`: Boolean option (default `OFF`) that builds the local offline decompiler backend `libghidra_local` [cpp/CMakeLists.txt:29](). When enabled, it requires `GHIDRA_SOURCE_DIR` to point at an extracted Ghidra source tree [cpp/CMakeLists.txt:48-52]().
- `LIBGHIDRA_BUILD_EXAMPLES`: Boolean option (default `OFF`) to compile usage examples [cpp/CMakeLists.txt:30]().
- `LIBGHIDRA_BUILD_PYTHON`: Boolean option (default `OFF`) to build the `_libghidra` Python native extension module using nanobind [cpp/CMakeLists.txt:31](). Enabling this forces `CMAKE_POSITION_INDEPENDENT_CODE` to `ON` globally to satisfy ELF shared library relocation requirements [cpp/CMakeLists.txt:33-44]().
- `LIBGHIDRA_REGENERATE_PROTO`: Boolean option (default `OFF`) to compile `protoc` and regenerate the checked-in C++ protobuf stubs [cpp/CMakeLists.txt:98-105]().

External dependencies such as `cpp-httplib` (`v0.16.3`) [cpp/CMakeLists.txt:72-78]() and Protocol Buffers (`v29.3`) [cpp/CMakeLists.txt:121-130]() are automatically fetched and managed through CMake's `FetchContent` mechanism.

```mermaid
graph TD
    UserConfig["User CMake Configuration"] --> OptLocal["LIBGHIDRA_WITH_LOCAL"]
    UserConfig --> OptPython["LIBGHIDRA_BUILD_PYTHON"]
    UserConfig --> OptExamples["LIBGHIDRA_BUILD_EXAMPLES"]
    
    OptLocal -->|ON| CheckDir["Verify GHIDRA_SOURCE_DIR"]
    OptPython -->|ON| SetPIC["Enable CMAKE_POSITION_INDEPENDENT_CODE"]
    
    CheckDir --> FetchDeps["FetchContent: cpp-httplib & protobuf"]
    OptExamples --> BuildEx["Compile Example Targets"]
    
    FetchDeps --> TargetClient["libghidra_client Target"]
    CheckDir --> TargetLocal["libghidra_local Target"]
    SetPIC --> TargetBindings["_libghidra nanobind Module"]

    classDef default font-family:monospace;
```
*Figure 1: CMake configuration flow and option dependency graph.*

Sources: `cpp/CMakeLists.txt:26-131`

---

## Source Partitioning and `GhidraSources.cmake`

The local offline backend compiles Ghidra's decompiler engine directly from source by including `cpp/cmake/GhidraSources.cmake` [cpp/cmake/GhidraSources.cmake:9-12](). This file partitions upstream source files into logical functional groups that mirror Ghidra's native `Makefile` structure under `Ghidra/Features/Decompiler/src/decompile/cpp/`:

- `GHIDRA_CORE`: Fundamental infrastructure files including `xml`, `marshal`, `space`, `float`, `address`, `pcoderaw`, `translate`, `opcodes`, and `globalcontext` [cpp/cmake/GhidraSources.cmake:18-20]().
- `GHIDRA_DECCORE`: Decompiler-specific core files such as `bitfield`, `capability`, `architecture`, `options`, `graph`, `cover`, `block`, `cast`, `typeop`, `database`, `cpool`, `comment`, `stringmanage`, `modelrules`, `fspec`, `action`, `loadimage`, `grammar`, `varnode`, `op`, `type`, `variable`, `varmap`, `jumptable`, `emulate`, `emulateutil`, `flow`, `userop`, `expression`, `multiprecision`, `funcdata`, `funcdata_block`, `funcdata_op`, `funcdata_varnode`, `unionresolve`, `pcodeinject`, `heritage`, `prefersplit`, `rangeutil`, `ruleaction`, `subflow`, `blockaction`, `merge`, `double`, `transform`, `constseq`, `coreaction`, `condexe`, `override`, `dynamic`, `crc32`, `prettyprint`, `printlanguage`, `printc`, `printjava`, `memstate`, `opbehavior`, `paramid`, and `signature` [cpp/cmake/GhidraSources.cmake:23-31]().
- `GHIDRA_SLEIGH`: Sleigh instruction decoder components including `sleigh`, `pcodeparse`, `pcodecompile`, `sleighbase`, `slghsymbol`, `slghpatexpress`, `slghpattern`, `semantics`, `context`, `slaformat`, `compression`, and `filemanage` [cpp/cmake/GhidraSources.cmake:34-37]().
- `GHIDRA_EXTRA`: Additional command-line decompiler modules including `sleigh_arch`, `inject_sleigh`, `raw_arch`, `xml_arch`, `loadimage_xml`, `ifacedecomp`, `ifaceterm`, `interface`, `libdecomp`, `callgraph`, `rulecompile`, `testfunction`, and `unify` [cpp/cmake/GhidraSources.cmake:47-51]().

### BFD Integration and Zlib
On Linux platforms, `GhidraSources.cmake` attempts to discover `bfd.h` and `libbfd.a` (or `.so`) [cpp/cmake/GhidraSources.cmake:64-74](). If found, BFD-dependent files (`bfd_arch`, `loadimage_bfd`, `analyzesigs`, `codedata`) are appended to `GHIDRA_EXTRA`, and `LIBGHIDRA_HAS_BFD` is set to `true` [cpp/cmake/GhidraSources.cmake:72-74](). If `libbfd` is missing, a warning is emitted, falling back to raw or XML architecture loaders [cpp/cmake/GhidraSources.cmake:76-81]().

Additionally, an embedded subset of `zlib` (`adler32`, `deflate`, `inffast`, `inflate`, `inftrees`, `trees`, `zutil`) is compiled as an `OBJECT` library target named `ghidra_zlib` with `NO_GZIP` definitions [cpp/cmake/GhidraSources.cmake:85-111](). The full decompiler object library `ghidra_libdecomp` is assembled from these partitions and linked against `ghidra_zlib` [cpp/cmake/GhidraSources.cmake:130-134]().

Sources: `cpp/cmake/GhidraSources.cmake:9-156`

---

## Bindings CMake and Python Integration

When `LIBGHIDRA_BUILD_PYTHON` is enabled, `cpp/bindings/CMakeLists.txt` builds the `_libghidra` Python extension module [cpp/bindings/CMakeLists.txt:9-28](). 

It uses `find_package(Python 3.12 ...)` requiring interpreter, development module, and stable ABI components [cpp/bindings/CMakeLists.txt:14](). It fetches `nanobind` (`v2.12.0`) via `FetchContent` [cpp/bindings/CMakeLists.txt:16-22]() and declares the extension using `nanobind_add_module` with `STABLE_ABI` and `NB_STATIC` flags [cpp/bindings/CMakeLists.txt:24-28]():

```cmake
nanobind_add_module(_libghidra
    STABLE_ABI
    NB_STATIC
    python_bindings.cpp
)
target_link_libraries(_libghidra PRIVATE libghidra::local_whole)
```
*(Reference: [cpp/bindings/CMakeLists.txt:24-29]())*

The build outputs the resulting shared module (`_libghidra.*.so` or `.pyd`) directly into the Python package directory (`python/src/libghidra/`) so that Python can import it seamlessly during development [cpp/bindings/CMakeLists.txt:34-49]().

```mermaid
graph TD
    FindPy["find_package(Python 3.12)"] --> FetchNB["FetchContent: nanobind v2.12.0"]
    FetchNB --> NanobindMod["nanobind_add_module(_libghidra)"]
    NanobindMod --> LinkLocal["target_link_libraries(_libghidra PRIVATE libghidra::local_whole)"]
    LinkLocal --> OutputDir["Set Output Directory to python/src/libghidra/"]

    classDef default font-family:monospace;
```
*Figure 2: Python nanobind extension compilation and output placement pipeline.*

Sources: `cpp/bindings/CMakeLists.txt:1-50`

---

## Install Layout and Package Export

The C++ build system exports standard CMake package configuration files, allowing downstream consumers to consume `libghidra` via `find_package(libghidra CONFIG)`. 

The install layout places components into standard directories:
- **Headers**: Public headers are installed under `include/libghidra/`.
- **Libraries**: Static and shared libraries (`libghidra_client`, `libghidra_local`) are placed under `lib/`.
- **CMake Config**: Export files (`libghidraConfig.cmake`, `libghidraConfigVersion.cmake`) are generated using `CMakePackageConfigHelpers` and placed in `lib/cmake/libghidra/`.

Sources: `cpp/CMakeLists.txt:22-23`

---

# Page: Language Bindings and Clients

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

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cpp/README.md](cpp/README.md)
- [cpp/src/local_client.cpp](cpp/src/local_client.cpp)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java)
- [python/docs/api_reference.md](python/docs/api_reference.md)
- [python/src/libghidra/async_client.py](python/src/libghidra/async_client.py)
- [python/src/libghidra/client.py](python/src/libghidra/client.py)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)
- [python/src/libghidra/models.py](python/src/libghidra/models.py)
- [rust/docs/api_reference.md](rust/docs/api_reference.md)
- [rust/src/client.rs](rust/src/client.rs)
- [rust/src/local.rs](rust/src/local.rs)

</details>



### Purpose and Scope

The `libghidra` Python package provides a typed, ergonomic client interface to Ghidra program databases and analysis sessions. It exposes both synchronous and asynchronous HTTP transport clients (`GhidraClient` and `AsyncGhidraClient`) targeting the Ghidra Java host extension RPC endpoint, as well as an offline local binding layer via native extensions. 

This is a parent page providing a high-level overview of the Python package structure, domain models, error handling, format detection, and known language registries. For deep technical details on command-line tooling, see [Python CLI Tools](#4.1.1). For details on native FFI compilation, `local.py` wrappers, and ABI3 wheel packaging, see [Python Native Bindings and Wheels](#4.1.2).

Sources: `python/src/libghidra/client.py:238-240`, `python/src/libghidra/async_client.py:197-202`

---

### Client Architecture and Transports

The Python package provides two primary network clients: `GhidraClient` for synchronous operations using the `requests` library [python/src/libghidra/client.py:16-18], and `AsyncGhidraClient` as a drop-in async replacement using `aiohttp` [python/src/libghidra/async_client.py:9-34]. Both clients encapsulate requests into an `RpcRequest` protobuf envelope [python/src/libghidra/client.py:77-80], pack request payloads into Google Protocol Buffer `Any` messages [python/src/libghidra/client.py:79], and execute `POST` requests against the `/rpc` endpoint.

```mermaid
graph TD
    sub5["Python Code Space"]
    sub6["Code Entity Space"]
    
    PyClient["GhidraClient"] -->|Calls| Serialize["SerializeToString"]
    AsyncClient["AsyncGhidraClient"] -->|Async Calls| AioHttp["aiohttp.ClientSession"]
    
    Serialize --> RpcReq["rpc_pb2.RpcRequest"]
    AioHttp --> RpcReq
    
    RpcReq -->|HTTP POST /rpc| JavaHost["LibGhidraHttpServer"]
    JavaHost --> Dispatcher["RpcDispatcher"]
    
    sub5 -.-> sub6
```
Sources: `python/src/libghidra/client.py:238-240`, `python/src/libghidra/async_client.py:197-202`

Client behavior, including connection timeouts, read timeouts, backoff strategies, and retry jitter, is configured via `ClientOptions` [python/src/libghidra/client.py:221-231]:

```python
@dataclass
class ClientOptions:
    base_url: str = "http://127.0.0.1:18080"
    auth_token: str = ""
    connect_timeout: float = 3.0
    read_timeout: float = 120.0
    max_retries: int = 0
    initial_backoff: float = 0.1
    max_backoff: float = 5.0
    jitter: bool = True
```
Sources: `python/src/libghidra/client.py:221-231`

---

### Domain Models and Error Handling

All response records, requests, and domain structures are defined as plain Python dataclasses decoupled from raw protobuf messages [python/src/libghidra/models.py:7-10]. These include structural entities such as `FunctionRecord`, `MemoryBlockRecord`, `InstructionRecord`, `DecompilationRecord`, and `SymbolRecord`. Enums like `ShutdownPolicy`, `CommentKind`, `PcodeMaturity`, and `DecompileTokenKind` map directly to protocol contracts [python/src/libghidra/models.py:21-67].

Errors raised during RPC or local execution are encapsulated in `GhidraError`, which exposes an explicit `ErrorCode` enum mapping transport, parsing, and API error states (such as `NOT_FOUND`, `UNMAPPED_ADDRESS`, `NOT_LOADED`, and `INVALID_ARGUMENT`) [python/src/libghidra/client.py:34].

```mermaid
graph TD
    sub7["Python Error Space"]
    sub8["Code Entity Space"]

    Error["GhidraError"] -->|Exposes| Code["ErrorCode"]
    Code -->|Classifies| NotFound["ErrorCode.NOT_FOUND"]
    Code -->|Classifies| Unmapped["ErrorCode.UNMAPPED_ADDRESS"]
    Code -->|Classifies| Retryable["is_retryable()"]

    sub7 -.-> sub8
```
Sources: `python/src/libghidra/client.py:34`, `python/src/libghidra/models.py:21-67`

---

### Language Registries and Format Detection

To support offline and local analyses without querying a live Ghidra instance, the Python package embeds processor specifications and language registries [python/src/libghidra/known_languages.py:7-11]. The `LANGUAGE_COMPILERS` dictionary maps Ghidra processor specifications (e.g., `'AARCH64:LE:64:v8A'`) to valid compiler spec ID tuples [python/src/libghidra/known_languages.py:12-33]:

```python
LANGUAGE_COMPILERS: dict[str, tuple[str, ...]] = {
    '6502:LE:16:default': ('default',),
    'AARCH64:LE:64:v8A': ('default', 'golang', 'windows',),
    'ARM:LE:32:v7': ('apcs', 'default', 'windows',),
    # ...
}
```
Sources: `python/src/libghidra/known_languages.py:7-33`

For details on how binary format detectors utilize these known registries during local workspace initialization, see [Python Native Bindings and Wheels](#4.1.2).

Sources: `python/src/libghidra/known_languages.py:7-33`

---

### Sub-topics and Child Pages

The Python package functionality is extended across two dedicated child documentation pages:

- **[Python CLI Tools](#4.1.1)**: Covers command-line dispatch via `cli.py`, subcommands (`status`, `functions`, `decompile`), and strict matching semantics (`--require-exact`).
- **[Python Native Bindings and Wheels](#4.1.2)**: Covers `cpp/bindings/python_bindings.cpp`, the `local.py` wrapper, build orchestration scripts (`scripts/build-wheels.py`, `build-python-native.py`), and ABI3 wheel repair.

Sources: `.github/workflows/ci.yml:144-189`

---

# Page: Python CLI Tools

# Python CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/libghidra/tools/cli.py](python/src/libghidra/tools/cli.py)
- [python/src/libghidra/tools/cmd_decompile.py](python/src/libghidra/tools/cmd_decompile.py)

</details>



## Purpose and Scope

This page documents the Python command-line interface (CLI) tools provided by the `libghidra` Python package, located under `python/src/libghidra/tools/` [python/src/libghidra/tools/cli.py:1](). The CLI acts as a swiss-army-knife for reverse engineering tasks, supporting both remote execution via a Ghidra HTTP server (`--url`) and offline static analysis via the local backend (`--local`) [python/src/libghidra/tools/cmd_decompile.py:22-24](). It exposes robust dispatch mechanics, shared argument paradigms, output formatting (`table`, `json`, `csv`), and specialized validation flags such as `--require-exact` for strict decompilation verification [python/src/libghidra/tools/cli.py:27-35](), [python/src/libghidra/tools/cmd_decompile.py:31-34]().

---

## CLI Dispatch and Argument Architecture (`cli.py`)

The main entry point for the CLI is `libghidra.tools.cli:main`, which configures a top-level `argparse` argument parser and routes subcommands [python/src/libghidra/tools/cli.py:56-87](). 

### Shared Parent Parser and `SUPPRESS` Semantics

To allow global options like `--format` and `--debug` to be passed either *before* or *after* the subcommand name (e.g., `libghidra --format json info` vs `libghidra info --format json`), `cli.py` defines a shared parent parser `_common` [python/src/libghidra/tools/cli.py:17-41](). 

```python
_COMMON_DEFAULTS = {"format": "table", "debug": False}
_common = argparse.ArgumentParser(add_help=False)
_common.add_argument(
    "--format", "-f",
    choices=["table", "json", "csv"],
    default=argparse.SUPPRESS,
    help="Output format (default: table)",
)
_common.add_argument(
    "--debug",
    action="store_true",
    default=argparse.SUPPRESS,
    help="Show full tracebacks on error",
)
```
*Cited from [python/src/libghidra/tools/cli.py:27-41]()*

Using `argparse.SUPPRESS` prevents `argparse` from injecting default values at the parent level, which would otherwise override user-supplied subcommand options. Instead, `_apply_common_defaults()` explicitly applies the fallback defaults after parsing completes [python/src/libghidra/tools/cli.py:44-49]().

```mermaid
graph TD
    UserCmd["User Command Line"] --> MainParser["build_parser() (cli.py:56)"]
    MainParser --> Common["_common parent parser (cli.py:29)"]
    Common --> Subparsers["subparsers.add_subparsers() (cli.py:63)"]
    Subparsers --> RegInfo["cmd_info.register() (cli.py:66)"]
    Subparsers --> RegStatus["cmd_status.register() (cli.py:69)"]
    Subparsers --> RegFuncs["cmd_functions.register() (cli.py:70)"]
    Subparsers --> RegDecomp["cmd_decompile.register() (cli.py:71)"]
    MainParser --> ParseArgs["parser.parse_args() (cli.py:78)"]
    ParseArgs --> ApplyDefaults["_apply_common_defaults() (cli.py:44)"]
    ApplyDefaults --> Dispatch["args.func(args) execution (cli.py:86)"]
```
*Diagram 1: CLI Argument Parsing and Dispatch Flow*

Sources: [python/src/libghidra/tools/cli.py:11-87]()

---

## Subcommand Ecosystem

The CLI registers several functional modules via subcommand handlers in `build_parser()` [python/src/libghidra/tools/cli.py:56-73]():

| Subcommand Module | Registered Name | Description |
| :--- | :--- | :--- |
| `cmd_info.py` [python/src/libghidra/tools/cli.py:15]() | `info` | Displays program summary, architecture, memory layout, and compiler headers. |
| `cmd_strings.py` [python/src/libghidra/tools/cli.py:15]() | `strings` | Scans and filters string constants across memory blocks. |
| `cmd_disasm.py` [python/src/libghidra/tools/cli.py:15]() | `disasm` | Disassembles machine code at specific addresses or ranges. |
| `cmd_status.py` [python/src/libghidra/tools/cli.py:15]() | `status` | Queries server health, session state, or local analysis readiness. |
| `cmd_functions.py` [python/src/libghidra/tools/cli.py:15]() | `functions` | Enumerates and queries program functions. |
| `cmd_decompile.py` [python/src/libghidra/tools/cli.py:15]() | `decompile` | Invokes the Ghidra decompiler engine for single functions or batch processing [python/src/libghidra/tools/cmd_decompile.py:20](). |

Sources: [python/src/libghidra/tools/cli.py:11-73](), [python/src/libghidra/tools/cmd_decompile.py:18-36]()

---

## Decompilation and `--require-exact` Semantics (`cmd_decompile.py`)

The `decompile` subcommand offers comprehensive features for target resolution, output formatting, batch iteration (`--all`), and strict validation via `--require-exact` [python/src/libghidra/tools/cmd_decompile.py:18-36]().

```mermaid
graph TD
    DecompCmd["libghidra decompile target"] --> ClientSelect["_get_client(args) (cmd_decompile.py:38)"]
    ClientSelect --> LocalChk{args.local set?}
    LocalChk -- Yes --> LocalInit["local(arch=args.arch).open_program() (cmd_decompile.py:40-42)"]
    LocalChk -- No --> RemoteInit["connect(args.url) (cmd_decompile.py:45)"]
    LocalInit --> TargetRes["_decompile_single / _decompile_all"]
    RemoteInit --> TargetRes
    TargetRes --> ParseTarget["_parse_address or _resolve_function (cmd_decompile.py:84-86)"]
    ParseTarget --> GetDecomp["client.get_decompilation() (cmd_decompile.py:92)"]
    GetDecomp --> StatusEval["_decompilation_status(dec) (cmd_decompile.py:71)"]
    StatusEval --> ExactCheck{"status == 'ok'?"}
    ExactCheck -- Yes --> OutputOk["Output Valid Pseudocode (cmd_decompile.py:101-122)"]
    ExactCheck -- No --> StrictCheck{"--require-exact enabled?"}
    StrictCheck -- Yes --> FailExit["Exit Code 1 (Incomplete/Fallback) (cmd_decompile.py:125-129)"]
    StrictCheck -- No --> OutputFallback["Allow Fallback / Incomplete Output (cmd_decompile.py:116)"]
```
*Diagram 2: Decompilation Subcommand Execution and Exactness Validation*

### Target Resolution

When executing `libghidra decompile <target>`, the CLI accepts either a hexadecimal address (with or without `0x` prefix) or a function symbol name [python/src/libghidra/tools/cmd_decompile.py:21](). 
- `_parse_address()` attempts to parse the target string as hexadecimal [python/src/libghidra/tools/cmd_decompile.py:49-59]().
- If parsing fails, `_resolve_function()` queries `client.list_functions()` to find a matching function name (case-insensitive) and retrieves its entry address [python/src/libghidra/tools/cmd_decompile.py:62-68]().

### Decompilation Status Categories

Decompilation outputs are classified into three distinct states via `_decompilation_status()` [python/src/libghidra/tools/cmd_decompile.py:71-77]():
1. **`ok`**: Completed successfully with exact native semantics (`dec.completed and not dec.is_fallback`).
2. **`fallback`**: Generated using synthetic or placeholder pseudocode (`dec.is_fallback`).
3. **`incomplete`**: Timed out or failed structural analysis without a clean resolution.

### `--require-exact` Semantics

By default, the tool outputs whatever pseudocode the decompiler produces (even if marked as a fallback or incomplete). When `--require-exact` is passed:
- If `status != "ok"`, the tool rejects the decompilation output [python/src/libghidra/tools/cmd_decompile.py:125-129]().
- It prints an error message to `stderr` indicating whether the result was incomplete or a fallback [python/src/libghidra/tools/cmd_decompile.py:126-127]().
- The process terminates with a non-zero exit code (`1`), enabling strict quality gates in automated CI/CD static analysis pipelines [python/src/libghidra/tools/cmd_decompile.py:129]().

Sources: [python/src/libghidra/tools/cmd_decompile.py:1-192]()

---

# Page: Python Native Bindings and Wheels

# Python Native Bindings and Wheels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cpp/bindings/python_bindings.cpp](cpp/bindings/python_bindings.cpp)
- [cpp/bindings/rust_bridge.cpp](cpp/bindings/rust_bridge.cpp)
- [python/VERSION](python/VERSION)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)
- [python/src/libghidra/local.py](python/src/libghidra/local.py)

</details>



This page covers the implementation details of the Python native binding layer for `libghidra`. It details how the C++ offline backend (`LocalClient`) is exposed to Python via nanobind (`cpp/bindings/python_bindings.cpp`), how the Python wrapper layer (`python/src/libghidra/local.py`) translates native records into typed Python dataclasses, and how build scripts and CI pipelines construct ABI3-compliant binary wheels.

---

## 1. Native C++ Bindings (`python_bindings.cpp`)

The native extension `libghidra._libghidra` bridges the C++ SDK core directly to Python without relying on an external RPC server. Implemented using **nanobind**, `cpp/bindings/python_bindings.cpp` exposes data models, status types, and the offline `LocalClient` interface [cpp/bindings/python_bindings.cpp:1-22].

### Core Translation Functions

* **`unwrap(StatusOr<T>&& result)`**: Extracts a value from a C++ `StatusOr<T>` or throws a Python `ValueError` formatted with the error code and message if the operation failed [cpp/bindings/python_bindings.cpp:26-32].
* **`to_dict(...)` Overloads**: Converts C++ record structures (`FunctionRecord`, `SymbolRecord`, `DecompilationRecord`, `MemoryBlockRecord`, etc.) into native `nanobind::dict` objects for consumption by Python [cpp/bindings/python_bindings.cpp:38-223].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["CppLocalClient"] -->|StatusOr<T>| B["unwrap()"]
        B -->|Success| C["to_dict()"]
        C -->|nanobind::dict| D["PythonRuntime"]
        B -->|Error| E["nb::value_error"]
    end
```
*Figure 1: Native C++ to Python conversion flow.*

Sources: `[cpp/bindings/python_bindings.cpp:1-223]()`

---

## 2. Python Local Wrapper (`local.py`)

The high-level Python interface for offline analysis is encapsulated in `python/src/libghidra/local.py`. It defines `LocalClient` and `LocalClientOptions`, offering an API equivalent to the network-based `GhidraClient` [python/src/libghidra/local.py:7-165].

### Key Components

* **`_require_native()`**: Validates that the `_libghidra` extension module is successfully imported. If missing, it raises an `ImportError` detailing the required CMake build invocation [python/src/libghidra/local.py:86-94].
* **`LocalClient`**: Wraps the native client instance, routing method calls and intercepting `ValueError` exceptions to raise structured `GhidraError` instances carrying proper `ErrorCode` values [python/src/libghidra/local.py:161-191].
* **Deserialization Helpers**: Functions such as `_to_function()`, `_to_symbol()`, and `_to_decompilation()` hydrate strongly-typed Python dataclasses from the raw dictionaries returned by `_libghidra` [python/src/libghidra/local.py:101-155].

```mermaid
graph TD
    subgraph "Code Entity Space"
        LA["LocalClient.open_program"] --> LB["_call()"]
        LB --> LC["_libghidra._LocalClient"]
        LC --> LD["_to_decompilation()"]
        LD --> LE["DecompilationRecord"]
    end
```
*Figure 2: Python wrapper invocation and mapping.*

Sources: `[python/src/libghidra/local.py:1-220]()`

---

## 3. Build Scripts and Packaging Pipeline

Native Python wheels containing the compiled `_libghidra` extension are produced via orchestrating build scripts (`build-python-native.py` and `build-wheels.py`) and standard Python build frontends (`.github/workflows/ci.yml`).

### Build Lifecycle

1. **Environment Configuration**: The build scripts locate the target Python interpreter, verify CMake availability, and resolve headers.
2. **CMake Integration**: CMake configures the SDK with `-DLIBGHIDRA_WITH_LOCAL=ON` and compiles `_libghidra` against nanobind.
3. **Artifact Staging**: The compiled `.pyd` or `.so` binary is placed directly inside the `python/src/libghidra/` package layout.
4. **Wheel Generation**: `python -m build python` packs the package into a standard wheel distribution.

Sources: `[.github/workflows/ci.yml:161-189](), [python/src/libghidra/local.py:62-66]()`

---

## 4. ABI3 Tagging and Stable ABI Integration

To avoid compiling separate binary wheels for every minor Python version, `libghidra` leverages **nanobind's stable ABI support** (ABI3).

* **Single Binary Artifact**: By compiling against the limited Python C API subset (`Py_LIMITED_API`), a single generated extension module binary functions across multiple Python versions (Python 3.12+).
* **Wheel Tag Repair**: Packaging tools tag the resulting wheel with an `abi3` specifier (e.g., `cp312-abi3-...` or generic platform tags), ensuring pip installs the prebuilt extension without triggering source compilation on end-user machines.

Sources: `[cpp/bindings/python_bindings.cpp:7-10]()`

---

# Page: Rust Crate

# Rust Crate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/src/convert.rs](rust/src/convert.rs)
- [rust/src/models.rs](rust/src/models.rs)

</details>



The `libghidra` Rust crate provides a typed, ergonomic client interface for interacting with Ghidra program databases [rust/Cargo.toml:7-16](). It mirrors the architectural layout of the C++ and Python SDKs, supporting a dual-backend model: a live HTTP/RPC client for communicating with a running Ghidra instance, and an offline local backend embedding the C++ engine via FFI [rust/README.md:3-12]().

## Overview and Crate Layout

The crate is structured around core functional modules handling client communication, domain models, protocol conversions, pagination, retry policies, and error mapping [rust/Cargo.toml:38-40]():

- `client.rs`: Implements the live HTTP/RPC client responsible for marshalling requests and dispatching them over `ureq` [rust/Cargo.toml:67]() to a Ghidra HTTP server.
- `models.rs`: Defines idiomatic Rust structs and enums representing Ghidra entities such as functions, symbols, memory blocks, stack variables, and analysis configuration [rust/src/models.rs:9-271]().
- `convert.rs`: Implements `From` trait conversions translating generated protobuf message types into idiomatic `models` structures [rust/src/convert.rs:10-211]().
- Error Handling: Leverages `thiserror` to define structured failure modes across transport, serialization, and server-side RPC errors [rust/Cargo.toml:68]().

```mermaid
graph TD
    UserCode["User Code"] --> ClientAPI["libghidra::client.rs"]
    ClientAPI --> ProtoTrans["Protobuf Envelope (prost)"]
    ProtoTrans --> HTTPTransport["ureq HTTP Transport"]
    ClientAPI --> ModelConv["libghidra::convert.rs"]
    ModelConv --> RustModels["libghidra::models.rs"]
```
Sources: `rust/src/models.rs:9-271]`, `rust/src/convert.rs:10-211]`, `rust/Cargo.toml:63-70]`

## Feature Flags and Compilation

The crate utilizes Cargo feature flags to decouple the lightweight live HTTP client from the heavier offline native engine dependencies [rust/Cargo.toml:42-61]():

| Feature | Default | Description | Dependencies / Bridge |
| :--- | :---: | :--- | :--- |
| `live` | ✅ | HTTP/RPC client for communicating with Ghidra Desktop or headless hosts | `prost`, `ureq`, `thiserror`, `rand` [rust/Cargo.toml:58-69]() |
| `local` | ❌ | Offline backend via embedded C++ decompiler engine and Sleigh grammars | `cxx`, `serde`, `serde_json` [rust/Cargo.toml:60]() |
| `all` | ❌ | Enables both live and local backends simultaneously | Combines `live` and `local` features [rust/Cargo.toml:61]() |

```mermaid
graph LR
    CargoToml["Cargo.toml Features"] -->|Default| LiveFeat["live feature"]
    CargoToml -->|Feature Opt-In| LocalFeat["local feature"]
    LiveFeat --> Ureq["ureq + prost"]
    LocalFeat --> CXXBridge["cxx FFI + C++ SDK"]
```
Sources: `rust/Cargo.toml:42-61]`, `rust/README.md:3-12]`

## Child Page References

For granular technical specifications regarding specific subsystems of the Rust crate, consult the following child pages:

- **Local Backend and FFI**: For details on `local.rs`, `local_ffi.rs`, `rust_bridge.cpp`, and compilation configuration via `build.rs`, see [Rust Local Backend and CXX Bridge](#4.2.1).
- **Dependencies and Release Management**: For details on the `prost`/`ureq`/`cxx` dependency graph, `Cargo.lock` pinning, and `cargo-binstall` archive overrides, see [Rust Dependencies and Lockfile](#4.2.2).

Sources: `rust/Cargo.toml:23-36]`, `rust/README.md:39-95]`

---

# Page: Rust Local Backend and CXX Bridge

# Rust Local Backend and CXX Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/bindings/include/libghidra/rust_bridge.hpp](cpp/bindings/include/libghidra/rust_bridge.hpp)
- [cpp/embed_specs.py](cpp/embed_specs.py)
- [rust/build.rs](rust/build.rs)
- [rust/src/local_ffi.rs](rust/src/local_ffi.rs)

</details>



The Rust local backend enables offline, in-process interaction with Ghidra program databases by embedding the native C++ libghidra engine directly inside the Rust application. This is achieved via the `cxx` crate integration, translating high-level Rust requests into C++ engine calls through a narrow FFI boundary and serializing complex domain models via JSON payloads.

---

## 1. CXX Bridge Specification and `local_ffi.rs`

The bridge module `local_ffi.rs` defines the FFI boundary using the `#[cxx::bridge]` macro under the namespace `libghidra::ffi` [rust/src/local_ffi.rs:16-17]. It coordinates the passing of configuration parameters via the `CreateOptions` struct and declares the opaque `LocalClientHandle` type along with its remote-equivalent methods [rust/src/local_ffi.rs:21-34].

```rust
struct CreateOptions {
    ghidra_root: String,
    state_path: String,
    default_arch: String,
    pool_size: i32,
}
```
* `CreateOptions` mirrors the configuration structure required by the underlying C++ initialization engine [rust/src/local_ffi.rs:18-26].

Methods exposed on `LocalClientHandle` cover session management, health diagnostics, function discovery, decompilation, symbol tables, memory manipulation, and type analysis [rust/src/local_ffi.rs:36-180]. Each batch retrieval or complex object method returns a `Result<String>` containing a JSON-encoded payload, which the outer Rust layer parses into strongly typed models [rust/src/local_ffi.rs:11-15].

Sources: [rust/src/local_ffi.rs:1-182]()

---

## 2. C++ Bridge Implementation and JSON Serialization

The corresponding C++ declarations in `rust_bridge.hpp` define `LocalClientHandle`, which encapsulates a standard `std::unique_ptr<libghidra::client::IClient>` instance [cpp/bindings/include/libghidra/rust_bridge.hpp:39-44]. 

To avoid the overhead and complexity of hand-mirroring dozens of record structures (such as functions, symbols, and basic blocks) across the CXX boundary, complex responses are returned as `rust::String` instances containing serialized JSON [cpp/bindings/include/libghidra/rust_bridge.hpp:12-15]. The Rust wrappers deserialize these strings directly into native data models. Errors thrown as standard exceptions (`std::runtime_error`) on the C++ side are automatically caught by the CXX runtime and mapped into Rust `Err(...)` variants [cpp/bindings/include/libghidra/rust_bridge.hpp:17, 142-143].

Sources: [cpp/bindings/include/libghidra/rust_bridge.hpp:1-147]()

---

## 3. Build Script Integration and `LIBGHIDRA_PREBUILT_DIR`

The build script `rust/build.rs` orchestrates both protobuf stub compilation and conditional compilation of the C++ local bridge [rust/build.rs:29-32]. When the `local` cargo feature is enabled (`CARGO_FEATURE_LOCAL`), `build_local_bridge()` executes [rust/build.rs:14-16, 134-137].

The build script inspects environment variables to locate prebuilt C++ engine artifacts and headers:
* `LIBGHIDRA_PREBUILT_DIR`: A single root directory containing both `include/` and `lib/` subfolders [rust/build.rs:18, 160-166].
* `LIBGHIDRA_INCLUDE_DIR` and `LIBGHIDRA_LIB_DIR`: Overrides to specify include paths and library paths separately [rust/build.rs:19-20, 161-166].
* `LIBGHIDRA_NO_LINK`: Bypasses linker directive emission when checking or testing partial builds [rust/build.rs:23-25, 168].

If the required environment variables are missing while the `local` feature is active, a cargo warning is emitted, allowing `cargo check` to succeed while deferring link errors to final executable linking [rust/build.rs:23-25, 170-176].

Sources: [rust/build.rs:1-176]()

---

## 4. Architecture and Request Data Flow

The following diagrams map natural language concepts to their concrete code entities within the Rust crate and CXX bridge layers.

### Bridge Initialization Flow

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Rust Local Client Creation"] --> B["Configure Ghidra Engine Paths"]
    end

    subgraph CodeEntity["Code Entity Space"]
        C["rust/build.rs::build_local_bridge"] --> D["rust/src/local_ffi.rs::ffi::CreateOptions"]
        D --> E["cpp/bindings/include/libghidra/rust_bridge.hpp::create_local_client"]
        E --> F["libghidra::client::IClient"]
    end

    A ==> C
    B ==> D
```
*Sources: [rust/build.rs:134-176](), [rust/src/local_ffi.rs:21-34](), [cpp/bindings/include/libghidra/rust_bridge.hpp:144]()*

### Method Execution and JSON Roundtrip

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        G["Query Function Details"] --> H["Receive JSON Payload & Parse"]
    end

    subgraph CodeEntity["Code Entity Space"]
        I["rust/src/local_ffi.rs::LocalClientHandle::get_function_json"] --> J["cpp/bindings/include/libghidra/rust_bridge.hpp::LocalClientHandle::get_function_json"]
        J --> K["libghidra::client::IClient::get_function"]
        K --> L["Return rust::String JSON"]
    end

    G ==> I
    H ==> L
```
*Sources: [rust/src/local_ffi.rs:59](), [cpp/bindings/include/libghidra/rust_bridge.hpp:66]()*

---

# Page: Rust Dependencies and Lockfile

# Rust Dependencies and Lockfile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and Scope
This page details the Rust dependency architecture, feature flags, lockfile pinning strategy, and `cargo-binstall` release configurations for the `libghidra` Rust crate (`rust/Cargo.toml`). It outlines how live HTTP/RPC transport (`prost`, `ureq`), local offline C++ FFI bridges (`cxx`), and prebuilt artifact distribution interact during compilation and installation.

---

## 1. Dependency Graph and Feature Flags

The `libghidra` crate is distributed via GitHub releases or git repositories rather than published directly to crates.io (`rust/Cargo.toml:11-14`). To accommodate environments with or without a local C++ toolchain, dependencies are partitioned into distinct features: `live`, `local`, and `all` (`rust/Cargo.toml:41-61`).

- **Live Backend (Default):** Relies on `prost` and `prost-types` for Protocol Buffers serialization (`rust/Cargo.toml:65-66`), `ureq` for HTTP transport (`rust/Cargo.toml:67`), `thiserror` for error definitions (`rust/Cargo.toml:68`), and `rand` for backoff jitter (`rust/Cargo.toml:69`).
- **Local Backend (Optional):** Enabled via the `local` feature flag (`rust/Cargo.toml:60`), bringing in `cxx` for safe C++ FFI interop (`rust/Cargo.toml:72`), along with `serde` and `serde_json` (`rust/Cargo.toml:73-74`).
- **Build Dependencies:** Includes `prost-build`, `protoc-bin-vendored` (providing a bundled `protoc` compiler), and `cxx-build` (`rust/Cargo.toml:76-81`).

```mermaid
graph TD
    sub5["CargoManifest [rust/Cargo.toml]"]
    sub5 --> FeatLive["Feature: live [rust/Cargo.toml:59]"]
    sub5 --> FeatLocal["Feature: local [rust/Cargo.toml:60]"]
    
    FeatLive --> DepProst["prost/prost-types [rust/Cargo.toml:65-66]"]
    FeatLive --> DepUreq["ureq [rust/Cargo.toml:67]"]
    FeatLive --> DepThisError["thiserror [rust/Cargo.toml:68]"]
    FeatLive --> DepRand["rand [rust/Cargo.toml:69]"]

    FeatLocal --> DepCxx["cxx [rust/Cargo.toml:72]"]
    FeatLocal --> DepSerde["serde/serde_json [rust/Cargo.toml:73-74]"]

    sub5 --> BuildDep["Build Dependencies [rust/Cargo.toml:76-81]"]
    BuildDep --> BuildProst["prost-build & protoc-bin-vendored [rust/Cargo.toml:77-78]"]
    BuildDep --> BuildCxx["cxx-build [rust/Cargo.toml:81]"]
```
*Figure 1: `libghidra` Rust feature flags and dependency hierarchy.*

Sources: `rust/Cargo.toml:41-82`

---

## 2. Cargo.lock Pinning and Reproducibility

To ensure deterministic builds across development machines and CI pipelines, `libghidra` maintains an explicit `Cargo.lock` file (`rust/Cargo.lock:1-4`). The lockfile pins exact versions, source registries, and cryptographic checksums for all direct and transitive dependencies (such as `cc`, `clap`, `codespan-reporting`, `cxx`, `ureq`, and `prost`).

```mermaid
graph TD
    sub6["CargoLock [rust/Cargo.lock]"]
    sub6 --> PinnedCxx["package: cxx [rust/Cargo.lock:113-125]"]
    sub6 --> PinnedUreq["package: ureq [rust/Cargo.lock]"]
    sub6 --> PinnedProst["package: prost [rust/Cargo.lock]"]
    sub6 --> PinnedCc["package: cc [rust/Cargo.lock:51-58]"]
    
    PinnedCxx --> DepCxxBuild["cxx-build [rust/Cargo.lock:128-140]"]
    PinnedCxx --> DepLink["link-cplusplus [rust/Cargo.lock:124]"]
    PinnedCc --> DepFindMsvc["find-msvc-tools [rust/Cargo.lock:203-207]"]
```
*Figure 2: Transitive pinning layout inside Cargo.lock.*

Sources: `rust/Cargo.lock:1-238`

---

## 3. Cargo-Binstall and Release Archive Overrides

Because `libghidra` is excluded from crates.io publishing (`rust/Cargo.toml:14`), it supports binary/archive installation via `cargo-binstall` (`rust/Cargo.toml:23-28`). The `[package.metadata.binstall]` table specifies a release URL template pointing to GitHub Releases artifacts (`rust/Cargo.toml:29-31`).

Target-specific archive format overrides are configured for Windows MSVC targets to use `.zip` instead of default `.tgz` archives (`rust/Cargo.toml:33-36`):

- Default archive format: `pkg-fmt = "tgz"` (`rust/Cargo.toml:31`)
- Target override (`x86_64-pc-windows-msvc`): `pkg-fmt = "zip"` (`rust/Cargo.toml:33-34`)
- Target override (`aarch64-pc-windows-msvc`): `pkg-fmt = "zip"` (`rust/Cargo.toml:35-36`)

Sources: `rust/Cargo.toml:23-37`

---

# Page: Headless Launch Support

# Headless Launch Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/examples/parallel_headless.cpp](cpp/examples/parallel_headless.cpp)
- [cpp/include/libghidra/headless.hpp](cpp/include/libghidra/headless.hpp)
- [cpp/src/headless.cpp](cpp/src/headless.cpp)
- [python/README.md](python/README.md)
- [python/src/libghidra/headless.py](python/src/libghidra/headless.py)
- [rust/src/headless.rs](rust/src/headless.rs)

</details>



## Purpose and Scope
The headless launch support subsystem enables libghidra clients across C++, Python, and Rust to programmatically spawn, configure, monitor, and tear down background Ghidra headless instances (`analyzeHeadless`) running the `LibGhidraHost` extension. This mechanism automates the lifecycle of Ghidra projects and RPC servers, allowing clients to ingest binaries, perform automated analysis, query program databases over HTTP/Protobuf, and reliably clean up process trees without leaving orphaned Java processes or locked project directories.

Sources: `cpp/include/libghidra/headless.hpp`, `python/src/libghidra/headless.py`, `rust/src/headless.rs`

---

## Architecture and Process Control Flow

Headless launch utilities across all three languages share a common architectural pattern: they locate the Ghidra distribution's `analyzeHeadless` launcher, configure project directories and script arguments, invoke the process with redirected standard output to scan for the `LIBGHIDRA_HEADLESS_READY` banner, and return a connected client wrapper (`HeadlessClient`) that manages process termination and resource clean-up.

```mermaid
graph TD
  A["Client Request"] --> B["libghidra::LaunchHeadlessProject()"]
  B --> C["_find_launcher() / find_launcher()"]
  C --> D["Process Creation (ProcessHandle / subprocess / Command)"]
  D --> E["analyzeHeadless[.bat] Script Execution"]
  E --> F["LibGhidraHost Extension Bootstrap"]
  F --> G["READY_BANNER: LIBGHIDRA_HEADLESS_READY"]
  G --> H["HeadlessClient Connected"]

  style A fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Headless Launch Control Flow*

Sources: `cpp/src/headless.cpp`, `python/src/libghidra/headless.py`, `rust/src/headless.rs`

---

## C++ Headless Implementation

The C++ headless launcher is defined in `cpp/include/libghidra/headless.hpp` and implemented in `cpp/src/headless.cpp`. It exposes `HeadlessProjectOptions` for configuring the underlying Ghidra instance and `HeadlessClient` for smart-pointer access and lifecycle management.

### Configuration and Options
`HeadlessProjectOptions` specifies parameters such as the Ghidra distribution path (`ghidra_dir`), TCP port (`port`), bind address (`bind`), project directory (`project_dir`), project name (`project_name`), shutdown policy (`shutdown`), and startup/read timeouts (`startup_timeout`, `read_timeout`) [cpp/include/libghidra/headless.hpp:21-39].

### Process Handling and Job Objects
On Windows, `ProcessHandle` wraps both the spawned process and a Windows Job Object configured with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` [cpp/src/headless.cpp:49-70]. This guarantees that multi-tier process trees (`cmd.exe` -> `analyzeHeadless.bat` -> `java.exe`) are reaped atomically when the handle is closed or destroyed, preventing orphaned Java processes from holding TCP sockets and project locks [cpp/src/headless.cpp:44-48].

```mermaid
graph TD
  subgraph "ProcessHandle / Job Object"
    PH["ProcessHandle Destructor"] --> J["CloseHandle(job_)"]
    J --> KO["JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE"]
    KO --> JVM["Terminate java.exe Child Tree"]
  end

  style PH fill:none,stroke:#000,stroke-width:2px
  style JVM fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Windows Job Object Cleanup Hierarchy*

Sources: `cpp/include/libghidra/headless.hpp:21-39`, `cpp/src/headless.cpp:49-70`

---

## Python Headless Implementation

The Python client provides headless launch support via `python/src/libghidra/headless.py`. It defines `HeadlessProjectOptions` as a dataclass and `HeadlessClient` as a context manager wrapping a `subprocess.Popen` instance [python/src/libghidra/headless.py:27-143].

### Output Draining and Readiness Detection
The launcher starts a background daemon thread (`_start_output_drain`) that reads standard output lines from the `analyzeHeadless` process, feeding them to an optional `on_output` callback while monitoring for the initialization banner [python/src/libghidra/headless.py:174-192]. 

### Context Management and Cleanup
`HeadlessClient` implements `__enter__` and `__exit__` to ensure that clients cleanly issue a shutdown RPC request (`client.shutdown()`), wait for the endpoint to close, terminate or kill the subprocess if timeouts expire, and optionally remove temporary project directories (`shutil.rmtree`) [python/src/libghidra/headless.py:92-139].

Sources: `python/src/libghidra/headless.py:27-192`

---

## Rust Headless Implementation

The Rust crate implements headless process management in `rust/src/headless.rs`. It provides `HeadlessProjectOptions`, a `HeadlessClient` struct, and associated background output draining threads [rust/src/headless.rs:36-141].

### Deref and Drop Semantics
`HeadlessClient` implements `std::ops::Deref` and `std::ops::DerefMut` targeting `GhidraClient`, allowing transparent invocation of RPC methods on the headless wrapper [rust/src/headless.rs:143-154]. It also implements `Drop` to ensure child processes are forcefully killed and temporary directories purged if the client goes out of scope without an explicit `close()` call [rust/src/headless.rs:156-169].

Sources: `rust/src/headless.rs:36-169`

---

## Lifecycle Summary and Shutdown Policies

Headless instances support three shutdown policies governing project state upon exit:
- `"save"`: Commits all program modifications and database changes to the project storage before shutting down.
- `"discard"`: Discards pending transactions and exits without modifying stored project databases.
- `"none"`: Leaves the project in an uncommitted or neutral state.

Sources: `cpp/include/libghidra/headless.hpp:28`, `python/src/libghidra/headless.py:35`, `rust/src/headless.rs:44`

---

# Page: Ghidra Java Host Extension

# Ghidra Java Host Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/README.md](ghidra-extension/README.md)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java)
- [python/src/libghidra/models.py](python/src/libghidra/models.py)

</details>



The Ghidra Java Host Extension (`ghidra-extension`) is a Ghidra plugin and headless server environment that exposes a typed protobuf RPC API over HTTP [ghidra-extension/README.md:1-5](). It enables external tools—such as the C++, Python, and Rust SDK clients—to interact directly with Ghidra program databases, analysis pipelines, and decompiler engines.

For detailed information on specific subsystems, consult the child pages:
- [Host Bootstrap and HTTP Server](#5.1)
- [RPC Dispatch and Service Handlers](#5.2)
- [Runtime Layer](#5.3)

---

## High-Level Architecture

The Java extension bridges external RPC requests into native Ghidra API operations. Incoming binary protobuf messages arrive via HTTP `POST /rpc`, are routed by the dispatcher, processed by service-specific handlers, and executed against the active program via a thread-safe runtime layer [ghidra-extension/README.md:40-52]().

```mermaid
graph TD
    Client["External Client (C++/Python/Rust)"] -->|POST /rpc| HttpServer["LibGhidraHttpServer\n[ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java]"]
    HttpServer --> Dispatcher["RpcDispatcher"]
    Dispatcher --> Handlers["Service Handlers\n[SessionServiceHandler, FunctionsServiceHandler, ...]"]
    Handlers --> Runtimes["Runtime Bundle\n[RuntimeBundle, HostState]"]
    Runtimes --> GhidraAPI["Ghidra Program & Domain APIs"]

    subgraph "Ghidra Host Extension"
        HttpServer
        Dispatcher
        Handlers
        Runtimes
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 5.1: End-to-end request lifecycle within the Ghidra Java Host Extension.*

Sources: `ghidra-extension/README.md:40-52()`, `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:45-56()`

---

## 5.1 Host Bootstrap and HTTP Server

The host bootstrap layer manages the lifecycle of the extension within both interactive GUI and headless Ghidra environments. 

- **GUI Integration**: `LibGhidraHostPlugin` extends `ProgramPlugin` to bootstrap the server inside the Ghidra user interface [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:31-67](). It tracks program activation and deactivation events to bind or unbind the active session without disrupting the user's workspace [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:111-133]().
- **Headless Launch**: `LibGhidraHeadlessHost` and the `LibGhidraHeadlessServer.java` script provide command-line and programmatic startup wrappers, parsing `HeadlessScriptArgs` for configuration [ghidra-extension/README.md:60]().
- **HTTP Transport**: `LibGhidraHttpServer` listens for incoming HTTP requests, handling connection threading and dispatching binary protobuf payloads to the RPC layer [ghidra-extension/README.md:59]().

For deep technical details, configuration parameters, and startup sequences, see [Host Bootstrap and HTTP Server](#5.1).

Sources: `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:31-185()`, `ghidra-extension/README.md:59-60()`

---

## 5.2 RPC Dispatch and Service Handlers

Once an HTTP request reaches the server, it is routed to the appropriate domain handler via `RpcDispatcher`. The extension implements a complete suite of protobuf service contracts:

| Service Area | Handler Class | Primary Responsibilities |
| :--- | :--- | :--- |
| **Health** | `HealthServiceHandler` | Liveness checks, version reporting (`LibGhidraVersion`), and capability queries [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:49](), [ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java:10-16]() |
| **Session** | `SessionServiceHandler` | Program open/save/close lifecycle, revision tracking, and project exploration [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:52]() |
| **Memory** | `MemoryServiceHandler` | Raw byte reads/writes, batch patching, and memory block management [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:51]() |
| **Functions** | `FunctionsServiceHandler` | Function enumeration, lookup, signatures, and CFG/dominator queries [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:48]() |
| **Symbols** | `SymbolsServiceHandler` | Symbol resolution, namespace manipulation, and renaming [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:53]() |
| **Xrefs** | `XrefsServiceHandler` | Cross-reference lookup and enumeration [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:56]() |
| **Types** | `TypesServiceHandler` | Data type catalog management, structure/union authoring, and signatures [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:55]() |
| **Decompiler** | `DecompilerServiceHandler` | High-level decompilation, token streaming, and local variable mapping [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:54]() |
| **Listing** | `ListingServiceHandler` | Instruction queries, comments, data items, bookmarks, and strings [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:50]() |
| **Analysis** | `AnalysisServiceHandler` | Analyzer configuration and background auto-analysis execution [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:47]() |

For details on dispatcher routing mechanics, method invocation, and contract definitions, see [RPC Dispatch and Service Handlers](#5.2).

Sources: `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:47-56()`, `ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java:10-16()`, `ghidra-extension/README.md:67-89()`

---

## 5.3 Runtime Layer

The runtime layer acts as the underlying execution engine for all service handlers. It enforces thread safety, concurrency control, and transaction boundaries when accessing Ghidra APIs.

```mermaid
graph TD
    Plugin["LibGhidraHostPlugin"] --> Bundle["RuntimeBundle\n[runtimes]"]
    Bundle --> State["HostState\n[Active Program & Rev]"]
    Bundle --> SessionRT["SessionRuntime"]
    Bundle --> FuncRT["FunctionsRuntime"]
    Bundle --> DecompRT["DecompilerRuntime"]
    Bundle --> MemRT["MemoryRuntime"]
    Bundle --> OtherRT["Listing / Symbols / Xrefs / Types / Analysis"]

    subgraph "Runtime Composition"
        Bundle
        State
        SessionRT
        FuncRT
        DecompRT
        MemRT
        OtherRT
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 5.2: Structure of the runtime layer managed by `RuntimeBundle` and `HostState`.*

Key runtime components include:
- **`RuntimeBundle`**: The composition root shared between the GUI plugin and the headless host, instantiating all domain runtimes [ghidra-extension/README.md:77]().
- **`HostState`**: Manages shared bound program references, modification numbers, and synchronization locks [ghidra-extension/README.md:78]().
- **`LockScope` & Concurrency**: Manages read/write locking to prevent concurrent modifications during active analysis or RPC reads [ghidra-extension/README.md:78]().
- **Cancellation**: Integrates task cancellation tokens with Ghidra background processes.

For detailed breakdowns of individual domain runtimes (Session, Functions, Decompiler, Memory, Listing, etc.), see [Runtime Layer](#5.3).

Sources: `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:46-86()`, `ghidra-extension/README.md:75-89()`

---

# Page: Host Bootstrap and HTTP Server

# Host Bootstrap and HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/libghidra/api.hpp](cpp/include/libghidra/api.hpp)
- [cpp/include/libghidra/http.hpp](cpp/include/libghidra/http.hpp)
- [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java](ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java)
- [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java](ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java)
- [python/src/libghidra/models.py](python/src/libghidra/models.py)

</details>



The Host Bootstrap and HTTP Server layer is responsible for initiating, configuring, and running the `libghidra` server environment inside both interactive Ghidra GUI instances and headless batch processes. It exposes a lightweight HTTP transport built on top of the Sun HTTP server (`com.sun.net.httpserver.HttpServer`), dispatches typed Protocol Buffer payloads through service handlers, manages program/project lifetimes, and provides robust error handling, concurrency throttling, and cooperative request cancellation.

Sources:
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:1-1294]()
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:1-1000]()
- `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java` [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:1-556]()
- `ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java` [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:1-167]()

---

## `LibGhidraHostPlugin` (Interactive GUI Bootstrap)

`LibGhidraHostPlugin` integrates `libghidra` directly into the Ghidra GUI workflow as a standard `ProgramPlugin`. It registers actions under the **Tools -> libghidra Host** menu, allowing users to start, stop, and query the status of the local HTTP server inside an active interactive session.

### Configuration Properties
The plugin inspects standard Java system properties during initialization:
- `libghidra.host.bind`: The network interface address to bind to (defaults to `127.0.0.1`) [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:102-102]().
- `libghidra.host.port`: The listening port (defaults to `18080`) [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:103-103]().
- `libghidra.host.token`: Optional authorization token required by clients [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:170-170]().

### Program Lifecycle Integration
When an interactive user switches between open programs in the GUI, `LibGhidraHostPlugin` hooks into `programActivated` and `programDeactivated` events:
- **Activation**: Automatically binds the newly focused `Program` to the underlying GUI `RuntimeBundle` session context (`runtimes.session().bindProgram(program, "gui")`) [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:112-118]().
- **Deactivation**: Attempts to cleanly unbind the program with a brief timeout (`PROGRAM_DEACTIVATE_UNBIND_TIMEOUT_MS`). If RPC readers are actively processing requests against the program, unbinding is safely deferred to a background daemon thread (`libghidra-gui-program-unbind`) to prevent deadlocks [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:121-133]().

Sources:
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:59-158]()

---

## Headless Host and Script Bootstrap (`LibGhidraHeadlessHost` & `LibGhidraHeadlessServer.java`)

For batch automation, continuous integration, and remote headless analysis tiers, `LibGhidraHeadlessHost` and the Ghidra script `LibGhidraHeadlessServer.java` provide a dedicated hosting vehicle.

### `LibGhidraHeadlessServer.java` Script Workflow
The script runs in the context of Ghidra's `analyzeHeadless` postScript execution pipeline:
1. **Transaction Reset**: Ghidra automatically initializes scripts inside an ambient `FlatProgramAPI` transaction. If left open, nested RPC mutations cannot be committed or rolled back independently. The script immediately calls `end(true)` to close this ambient transaction [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:35-41]().
2. **Argument Parsing**: Parses CLI key-value pairs using `HeadlessScriptArgs.parse()` [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:43-55]().
3. **Project and Program Resolution**: Resolves the active project database, verifies declared program paths against project data, and opens target domain files [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:57-97]().
4. **Server Startup with Retry**: Instantiates `LibGhidraHeadlessHost` with a selected `ShutdownPolicy` and starts the HTTP server with exponential backoff and retry parameters [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:99-135]().
5. **Monitoring & Lifecycle Loop**: Polls server liveness and monitors task cancellation or maximum runtime limits (`max_runtime_ms`) before triggering a clean shutdown [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:136-154]().

### Shutdown Policy Semantics
`LibGhidraHeadlessHost` parses and enforces explicit shutdown policies (`SAVE`, `DISCARD`, `NONE`) [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:41-45](). 
The parser features a deliberate fallback strategy: if a raw shutdown policy string is unrecognized, blank, or missing during shutdown, it defaults to `SAVE` rather than `DISCARD` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:59-74](). This ensures that unexpected disruptions do not discard hours of computation.

Sources:
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:39-187]()
- `ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java` [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:1-167]()

---

## HTTP Server Implementation (`LibGhidraHttpServer`)

`LibGhidraHttpServer` implements the core transport mechanism using Sun's HTTP server bindings. It manages concurrency, thread pooling, and protocol dispatching.

### Concurrency and Thread Pools
To prevent resource exhaustion under heavy client loads, `LibGhidraHttpServer` configures bounded execution resources:
- **Workers**: `MAX_WORKERS` is dynamically scaled between 2 and 8 threads based on available processor cores [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:41-42]().
- **Queue Depth**: `MAX_QUEUE_DEPTH` is set to `MAX_WORKERS * 4` using an `ArrayBlockingQueue` [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:43-43]().
- **In-Flight RPC Concurrency**: Bounded to `MAX_WORKERS * 2` via a `Semaphore` to govern active RPC executions [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:44-44]().

### Scoped Request Cancellation
Clients can supply an optional `X-LibGhidra-Client` header (`CLIENT_ID_HEADER`) [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:46-47](). When a client issues a out-of-band cancellation request, the server uses this identifier to abort *only* that specific client's in-flight operations without impacting parallel clients sharing the same host instance.

Sources:
- `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java` [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:1-556]()

---

## Architecture and Bootstrap Diagrams

The following diagrams illustrate the initialization flow and runtime request dispatch path, mapping natural language concepts directly to code entities.

### Server Initialization and Host Bootstrap Flow

```mermaid
graph TD
    A["Ghidra GUI / Headless Runner"] --> B["LibGhidraHostPlugin or LibGhidraHeadlessServer.java"]
    B --> C["LibGhidraHeadlessHost.java / RuntimeBundle"]
    C --> D["LibGhidraHttpServer.java"]
    D --> E["HttpServer (com.sun.net.httpserver)"]
    E --> F["ThreadPoolExecutor (Bound Workers & Queue)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources:
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:100-110]()
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHeadlessHost.java:100-110]()
- `ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java` [ghidra-extension/ghidra_scripts/LibGhidraHeadlessServer.java:31-60]()
- `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java` [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:40-48]()

### HTTP Request and RPC Dispatch Path

```mermaid
graph TD
    Client["HttpClient (C++/Python/Rust)"] -->|HttpPost /rpc| HttpServer["LibGhidraHttpServer.java"]
    HttpServer -->|Semaphore & ThreadPool| Dispatcher["RpcDispatcher.java"]
    Dispatcher -->|Route & Decode| Handlers["Service Handlers (FunctionsServiceHandler, DecompilerServiceHandler, etc.)"]
    Handlers -->|Runtime Execution| Runtimes["RuntimeBundle (Session, Memory, Functions, etc.)"]
    Runtimes -->|Ghidra API Call| Ghidra["Ghidra Program / DomainFile"]

    style Client fill:none,stroke:#000,stroke-width:2px
    style HttpServer fill:none,stroke:#000,stroke-width:2px
    style Dispatcher fill:none,stroke:#000,stroke-width:2px
    style Handlers fill:none,stroke:#000,stroke-width:2px
    style Runtimes fill:none,stroke:#000,stroke-width:2px
    style Ghidra fill:none,stroke:#000,stroke-width:2px
```

Sources:
- `ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java` [ghidra-extension/src/main/java/libghidra/host/http/LibGhidraHttpServer.java:40-130]()
- `ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java` [ghidra-extension/src/main/java/libghidra/host/LibGhidraHostPlugin.java:45-86]()

---

# Page: RPC Dispatch and Service Handlers

# RPC Dispatch and Service Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/contract/SessionContract.java](ghidra-extension/src/main/java/libghidra/host/contract/SessionContract.java)
- [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java](ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java)
- [ghidra-extension/src/main/java/libghidra/host/service/FunctionsServiceHandler.java](ghidra-extension/src/main/java/libghidra/host/service/FunctionsServiceHandler.java)
- [ghidra-extension/src/main/java/libghidra/host/service/MemoryServiceHandler.java](ghidra-extension/src/main/java/libghidra/host/service/MemoryServiceHandler.java)
- [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java](ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java)
- [ghidra-extension/src/main/java/libghidra/host/service/XrefsServiceHandler.java](ghidra-extension/src/main/java/libghidra/host/service/XrefsServiceHandler.java)

</details>



## Purpose and Scope
This section details the server-side RPC routing and service handling architecture within the Ghidra Java host extension. It covers how `libghidra.host.rpc.RpcDispatcher` receives envelope-encapsulated requests, dispatches them based on fully-qualified method strings, and delegates work to service handlers and runtime operations (`libghidra.host.service.*` and `libghidra.host.runtime.*`).

Sources: [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:30-44]()

---

## 1. RpcDispatcher Routing Architecture

The `libghidra.host.rpc.RpcDispatcher` class serves as the central router for all incoming host requests [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:30-44](). It accepts a `LibGhidraHttpServer.Callbacks` instance during construction [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:34-36](). 

When `dispatch(libghidra.RpcRequest request)` is invoked, it validates the request object and ensures the method string is populated [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:38-44](). It then routes the request via a large switch-case statement matching fully-qualified protobuf RPC method names (e.g., `"libghidra.HealthService/GetStatus"`, `"libghidra.SessionService/OpenProject"`, `"libghidra.MemoryService/ReadBytes"`) to dedicated handler methods [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:45-155]().

### RPC Dispatch Routing Map
The diagram below bridges natural language descriptions of the dispatch layer to actual Java classes and methods in the codebase:

```mermaid
graph TD
    Client["Client HTTP Request"] --> Server["libghidra.host.http.LibGhidraHttpServer"]
    Server --> Dispatcher["libghidra.host.rpc.RpcDispatcher.dispatch()"]
    
    Dispatcher -->|"libghidra.HealthService/*"| Health["Health Handlers"]
    Dispatcher -->|"libghidra.SessionService/*"| SessionHandler["libghidra.host.service.SessionServiceHandler"]
    Dispatcher -->|"libghidra.MemoryService/*"| MemoryHandler["libghidra.host.service.MemoryServiceHandler"]
    Dispatcher -->|"libghidra.FunctionsService/*"| FuncHandler["libghidra.host.service.FunctionsServiceHandler"]
    Dispatcher -->|"libghidra.XrefsService/*"| XrefHandler["libghidra.host.service.XrefsServiceHandler"]

    SessionHandler --> SessionOp["libghidra.host.runtime.SessionOperations"]
    MemoryHandler --> MemoryOp["libghidra.host.runtime.MemoryOperations"]
    FuncHandler --> FuncOp["libghidra.host.runtime.FunctionsOperations"]
    XrefHandler --> XrefOp["libghidra.host.runtime.XrefsOperations"]

    sub-graph Sources
        %% Code pointers mapping
    end
```

Sources: [ghidra-extension/src/main/java/libghidra/host/rpc/RpcDispatcher.java:30-155](), [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:12-26]()

---

## 2. Per-Service Handlers and Contract Integration

Service handlers sit between the low-level `RpcDispatcher` and the domain-specific runtimes (`SessionOperations`, `MemoryOperations`, `FunctionsOperations`, `XrefsOperations`). They translate contract records and provide defensive null-safety fallbacks.

### Session Service Handler
`libghidra.host.service.SessionServiceHandler` manages project and program lifecycles, import settings, transaction inspections, and program option configurations [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:12-196](). If an incoming request object is `浦 (null)`, the handler instantiates a default sentinel request record before delegating to the underlying runtime [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:20-26]().

### Memory Service Handler
`libghidra.host.service.MemoryServiceHandler` coordinates byte reading/writing, memory block management, and batch patching [ghidra-extension/src/main/java/libghidra/host/service/MemoryServiceHandler.java:14-94](). For instance, `readBytes` normalizes null requests into an empty read request targeting address `0L` with zero length [ghidra-extension/src/main/java/libghidra/host/service/MemoryServiceHandler.java:22-29]().

### Functions and Xrefs Handlers
`FunctionsServiceHandler` and `XrefsServiceHandler` handle programmatic graph traversals, basic blocks, control flow graph (CFG) edges, dominators, loops, switch tables, and cross-reference queries [ghidra-extension/src/main/java/libghidra/host/service/FunctionsServiceHandler.java:12-185](), [ghidra-extension/src/main/java/libghidra/host/service/XrefsServiceHandler.java:12-37]().

### Request Execution Data Flow
```mermaid
sequenceDiagram
    participant RD as "RpcDispatcher"
    participant SSH as "SessionServiceHandler"
    participant SO as "SessionOperations"
    participant DB as "Ghidra Program Database"

    RD->>SSH: "openProject(OpenProjectRequest)"
    Note over SSH: "Check request != null, apply defaults"
    SSH->>SO: "openProject(request)"
    SO->>DB: "Open domain file / project"
    DB-->>SO: "Project handle"
    SO-->>SSH: "OpenProjectResponse"
    SSH-->>RD: "Response message"
```

Sources: [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:12-166](), [ghidra-extension/src/main/java/libghidra/host/service/MemoryServiceHandler.java:14-94](), [ghidra-extension/src/main/java/libghidra/host/service/FunctionsServiceHandler.java:12-185](), [ghidra-extension/src/main/java/libghidra/host/service/XrefsServiceHandler.java:12-37]()

---

## 3. Defensive Defaults and Diagnostics (Debug Wedges)

Service handlers incorporate defensive null checks to prevent unhandled NullPointerExceptions if malformed RPC payloads are dispatched without required parameter blocks [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:20-24]().

Additionally, the session shutdown path incorporates a deterministic regression testing mechanism via `applyDebugWedge()` [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:153-195](). When the environment variable `LIBGHIDRA_DEBUG_WEDGE_MS` is set to a positive integer, `shutdown()` sleeps for the specified duration before delegating to the runtime [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:153-165](). This allows test suites to simulate and verify host shutdown timeouts and wedge recovery workflows deterministically without depending on Ghidra parser anomalies [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:157-162]().

Sources: [ghidra-extension/src/main/java/libghidra/host/service/SessionServiceHandler.java:20-195]()

---

# Page: Runtime Layer

# Runtime Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java](ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/RequestCancellation.java](ghidra-extension/src/main/java/libghidra/host/runtime/RequestCancellation.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeMappers.java](ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeMappers.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java](ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java)

</details>



The runtime layer (`libghidra.host.runtime`) provides the execution environment, state synchronization, concurrency control, and data mapping required by the Ghidra host extension handlers. It coordinates access to the single active Ghidra `Program` model, manages background analysis tasks, handles cooperative request cancellation, and bridges internal Ghidra API objects to protocol contracts.

Sources: [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:1-50](), [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java:1-43]()

---

## Core Runtime Components

The runtime layer consists of several foundational classes that govern safety, resource lifetime, and contract mapping inside the Java host extension:

*   **`HostState`**: Manages the core lifecycle state, including the currently active `Program`, host mode strings, warm decompiler instances (`DecompInterface`), and exclusive analysis worker locks [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:20-47]().
*   **`RuntimeSupport`**: An abstract base class providing common utility methods for handlers, such as acquiring read/write locks, enforcing that a program is loaded (`requireProgram()`), validating mapped memory addresses (`requireMappedAddress()`), and resolving functions (`requireFunction()`) [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java:20-115]().
*   **`RuntimeMappers`**: Translates native Ghidra domain objects (such as `Instruction`, `Function`, `Symbol`, and data types) into protocol contract record structures [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeMappers.java:37-72]().
*   **`RequestCancellation`**: Propagates request-local cooperative cancellation flags from the HTTP transport down to Ghidra `TaskMonitor` instances [ghidra-extension/src/main/java/libghidra/host/runtime/RequestCancellation.java:15-64]().

### Component Architecture

```mermaid
graph TD
    ClientReq[""Incoming RPC Request""] --> Dispatcher[""RpcDispatcher""]
    Dispatcher --> Handler[""Service Handlers""]
    Handler --> Support[""RuntimeSupport""]
    Support --> State[""HostState""]
    Support --> Mappers[""RuntimeMappers""]
    State --> Lock[""ReentrantReadWriteLock / LockScope""]
    State --> Monitor[""RequestCancellation / TaskMonitor""]
```
Sources: [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:20-58](), [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java:20-43](), [ghidra-extension/src/main/java/libghidra/host/runtime/RequestCancellation.java:15-64]()

---

## Concurrency and Locking Model

`HostState` utilizes a fine-grained gating and locking mechanism to ensure thread safety between concurrent RPC readers, interactive users, and exclusive background analysis jobs. 

*   **Read Locks**: Allow multiple concurrent read operations across listing, memory, and symbol queries.
*   **Write Locks**: Used for modifications (patching memory, renaming symbols, changing data types).
*   **Analysis Isolation**: When an analysis job runs, its worker thread claims exclusive write access, causing other threads to fail fast with an `analysis_running` status rather than blocking indefinitely [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-41]().

### Locking and State Flow

```mermaid
graph TD
    Call[""RPC Invocation""] --> Check{"Analysis Running?"}
    Check -- Yes --> FailFast[""Throw analysis_running Error""]
    Check -- No --> Acquire[""HostState.readLock() / writeLock()""]
    Acquire --> Scope[""LockScope (AutoCloseable)""]
    Scope --> Exec[""Execute Handler Logic""]
    Exec --> Release[""Scope.close() Unlocks State""]
```
Sources: [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:52-85]()

---

## Sub-Domain Runtimes

The runtime layer delegates specific domain operations to specialized handlers and managers. For further technical details, see the child pages:

*   **5.3.1 Session, Health and Analysis Runtimes** — Project and program lifecycle management, single active `Program` model, transaction boundaries, analysis jobs, and host capabilities/health checking.
*   **5.3.2 Functions, Decompiler and Xrefs Runtimes** — `FunctionsRuntime` operations, control flow graphs (CFG), dominators, loops, stack frames, `DecompilerRuntime` with persistent decompiler leases, and `XrefsRuntime`.
*   **5.3.3 Listing, Memory, Symbols and Types Runtimes** — Instructions, comments, data items, strings, bookmarks, breakpoints, memory block management and patching, symbols, data types, and function signatures.

Sources: [ghidra-extension/src/main/java/libghidra/host/runtime/RuntimeSupport.java:1-243]()

---

# Page: Session, Health and Analysis Runtimes

# Session, Health and Analysis Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java](ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java)

</details>



The **Session, Health and Analysis Runtimes** form the core execution and lifecycle control plane within the Ghidra Java host extension (`ghidra-extension`). They coordinate project initialization, program binding, concurrent thread access via readers-writer locks, health reporting, capability discovery, and exclusive background analysis execution. 

---

## 1. Host State & Single Active Program Model (`HostState.java`)

The `HostState` class manages the lifecycle of the single active `Program` instance hosted by the extension [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:20-27](). Because multiple remote or local clients can connect to a single host instance, all client RPCs interact with a shared active program model.

Concurrency is controlled using a non-fair `ReentrantReadWriteLock` (`stateLock`) [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:22-22]() combined with polling acquisition guards (`acquireGated`) [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:62-85](). 
* **Read locks** are acquired for concurrent query operations (such as memory reads, function enumeration, and decompiler queries).
* **Write locks** are acquired exclusively for state-mutating operations (such as memory writes, symbol/type updates, or program binding changes).
* **Analysis exclusive locks** are held by background analysis workers, causing incoming request threads to fail fast with an `analysis_running` error rather than blocking indefinitely [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-41]().

```mermaid
graph TD
    ClientReq[""Client RPC Request""] --> HostStateCheck[""HostState.acquireGated()""]
    HostStateCheck --> IsClosing{""isClosing?""}
    IsClosing -- Yes --> FailClose[""Throw Closing Exception""]
    IsClosing -- No --> IsAnalysis{""isAnalysisRunning?""}
    IsAnalysis -- Yes --> FailAnalysis[""Throw analysis_running Error""]
    IsAnalysis -- No --> AcquireLock[""Acquire stateLock Read/Write""]
    AcquireLock --> ExecuteHandler[""Dispatch to Runtime Handler""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:52-85`*

---

## 2. Session Management and Lifecycle (`SessionRuntime.java`)

`SessionRuntime` implements `SessionOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:40-40]() and manages project-level configuration, program binding, and transactional session boundaries. It operates under one of three `ControlMode` states:
1. `ATTACHED_GUI`: Running inside an interactive Ghidra GUI instance via the host plugin.
2. `FIXED_HEADLESS`: Bound to a pre-loaded program instance passed via command-line arguments.
3. `MANAGED_HEADLESS`: Capable of dynamically opening Ghidra projects and program domain files on demand [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:42-46]().

When a client requests project opening via `openProject()`, `SessionRuntime` validates project parameters, ensures no conflicting program is currently active, and instantiates or loads the requested `ProjectLocator` [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:145-185]().

```mermaid
graph TD
    SessionOp[""SessionRuntime.openProject()""] --> WriteLock[""writeLock()""]
    WriteLock --> CheckManaged[""requireManagedProjectLifecycle()""]
    CheckManaged --> CheckActive[""currentProgram() != null?""]
    CheckActive -- Yes --> ErrConflict[""Throw ACCESS_CONFLICT""]
    CheckActive -- No --> LocateProj[""ProjectLocator(projectPath, projectName)""]
    LocateProj --> OpenSuccess[""Open ProjectData & Bind Session""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:145-185`*

---

## 3. Health Monitoring and Capabilities (`HealthRuntime.java`)

`HealthRuntime` implements `HealthOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:15-15]() and exposes two primary diagnostics contracts:
* `getHealthStatus()`: Inspects host liveness, shutdown flags, analysis ownership states, and active program bindings to return a structured `HealthStatusResponse` complete with warning flags [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:21-47]().
* `getCapabilities()`: Evaluates current endpoint readiness and enumerates supported RPC service capabilities (such as `program.open`, `memory.read_bytes`, `decompiler.function`, and `types.authoring`) [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:49-186]().

Capability discovery is designed to be lock-free, reading volatile program binding markers directly so that clients can query supported features even while background analysis jobs occupy the program [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:50-54]().

*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:15-186`*

---

## 4. Analysis Job Execution and Concurrency Control

To prevent long-running Ghidra auto-analysis tasks from starving client RPC connections, `HostState` enforces exclusive ownership semantics:
* **Job Claiming**: Background analysis workers attempt to claim the program using `HostState.claimAnalysis(Thread worker, long jobId, TaskMonitor monitor)` [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:92-99]().
* **Fail-Fast Semantics**: While an analysis worker holds the analysis thread reference, any incoming thread attempting to acquire `readLock()` or `writeLock()` fails immediately with an `analysis_running` error rather than queueing [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-41]().
* **Job Cancellation**: Clients can cancel running analysis tasks asynchronously via `cancelAnalysis(long jobId)`, which signals the associated `TaskMonitor` and requests cooperative worker termination [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:118-128](). Before program switches or host shutdown, `cancelAnalysisAndWait()` ensures that workers finish or abort safely [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:134-146]().

*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-146`*

---

# Page: Functions, Decompiler and Xrefs Runtimes

# Functions, Decompiler and Xrefs Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java](ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java)

</details>



This page details the implementation and internal architecture of the core analysis runtimes within the Ghidra Java host extension: `FunctionsRuntime`, `DecompilerRuntime`, and `XrefsRuntime`. These runtimes expose high-level binary analysis primitives (functions, control flow graphs, loop analysis, decompilation leases, P-code generation, and cross-references) over the RPC and local invocation layers.

---

## Purpose and Scope

The runtime layer coordinates operations against the active Ghidra `Program` model. Operating under strict concurrency controls via `LockScope` read/write locks, these runtimes map incoming protocol requests to Ghidra API calls, managing iterative sweeps, address translation, and resource leasing (such as decompiler thread pools).

```mermaid
graph TD
    ClientReq[""Incoming RPC Request""] -->|Dispatches| FR[""FunctionsRuntime""]
    ClientReq -->|Dispatches| DR[""DecompilerRuntime""]
    ClientReq -->|Dispatches| XR[""XrefsRuntime""]
    FR -->|Acquires Lock| LS[""LockScope.readLock()""]
    DR -->|Leases Resource| DL[""DecompilerLease""]
    XR -->|Scans References| RM[""ReferenceManager""]
    LS -->|Accesses Program| PG[""Program""]
    DL -->|Uses Interface| DI[""DecompInterface""]
    RM -->|Queries| PG
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:60-81` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:60-81]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:27-52` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:27-52]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:74-77` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:74-77]()

---

## 1. Functions Runtime and Operations

The `FunctionsRuntime` class implements `FunctionsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-62]() and manages function symbols, entry points, signatures, basic blocks, control flow graph (CFG) edges, dominators, loops, switch tables, and stack frames.

### Key Classes and Methods

* `libghidra.host.runtime.FunctionsRuntime`: Implements function lifecycle operations, paging through address ranges, and graph transformations.
* `libghidra.host.runtime.FunctionsOperations`: Interface defining all function-related request handlers [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64]().
* `ghidra.program.model.listing.FunctionManager`: Ghidra API used for function iteration and lookup.

When listing functions (`listFunctions`), `FunctionsRuntime` acquires a read lock, validates range bounds using unsigned comparisons (`Long.compareUnsigned`), and pages through results using Ghidra's `FunctionIterator` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:86-127]().

Similarly, `listLeafFunctions` filters functions that lack outgoing call references by inspecting `ReferenceManager` call sites [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:136-184]().

```mermaid
graph TD
    NL_FuncQuery[""Natural Language: Query Function""] -->|Mapped To| Code_GetFunc[""FunctionsRuntime.getFunction()""]
    NL_ListLeaf[""Natural Language: List Leaf Functions""] -->|Mapped To| Code_ListLeaf[""FunctionsRuntime.listLeafFunctions()""]
    Code_GetFunc -->|Resolves Address| Code_ResFn[""FunctionSupport.resolveFunction()""]
    Code_ListLeaf -->|Iterates Functions| Code_FnMgr[""FunctionManager.getFunctions()""]
    Code_ListLeaf -->|Checks Outgoing Calls| Code_RefMgr[""ReferenceManager""]
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-185` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-185]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64]()

---

## 2. Decompiler Runtime and Lease Management

`DecompilerRuntime` implements `DecompilerOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-24]() and provides high-level function decompilation, P-code extraction (raw or high-level maturity), and bulk decompiler batch generation.

### Lease Mechanics

Because Ghidra's `DecompInterface` instances are stateful and not entirely thread-safe for concurrent analysis of the same program without synchronization, `DecompilerRuntime` acquires transient leases via `state.leaseDecompiler(program)` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46](). 

1. **Lease Acquisition**: The client calls `decompileFunction` or `getPcode`, which requests a `DecompilerLease` from `HostState` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46]().
2. **Decompilation Execution**: The lease yields a configured `DecompInterface` instance [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46]().
3. **P-code Maturity Levels**: `getPcode` supports both `RAW` P-code (direct translation from sleigh instructions) and high-level structural maturity forms [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:70-78]().
4. **Lease Release**: The try-with-resources block automatically returns the decompiler instance to the pool upon completion.

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-148` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-148]()

---

## 3. Xrefs Runtime and Reference Indexing

`XrefsRuntime` implements `XrefsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-26]() and processes cross-references (`Reference` objects) across memory blocks, functions, and symbols.

### Exact Predicate Pushdown and Filtering

The `listXrefs` method supports three mutually exclusive exact filter predicates:
* `exactToAddress`: Queries incoming references to a specific address using `ReferenceManager.getReferencesTo()` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:104-106]().
* `exactFromFunction`: Scans address ranges belonging to a specific function body and extracts outgoing references [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:133-178]().
* `exactToFunction`: Queries references targeting a specific function entry point.

If more than one exact mode flag is set simultaneously, `XrefsRuntime` immediately returns an empty response list to preserve query contract safety [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:78-87]().

### Function Context Enrichment

To provide meaningful metadata for cross-references, `withFunctionContext` inspects both the source and destination addresses, resolving container functions and symbol names via `FunctionManager` and `SymbolTable` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:28-71]().

```mermaid
graph TD
    NL_XrefQuery[""Natural Language: List Cross-References""] -->|Mapped To| Code_ListXrefs[""XrefsRuntime.listXrefs()""]
    Code_ListXrefs -->|Exact To Address| Code_GetRefsTo[""ReferenceManager.getReferencesTo()""]
    Code_ListXrefs -->|Exact From Function| Code_GetRefsFrom[""ReferenceManager.getReferenceSourceIterator()""]
    Code_ListXrefs -->|Enriches Record| Code_WithCtx[""XrefsRuntime.withFunctionContext()""]
    Code_WithCtx -->|Resolves Symbol| Code_SymTable[""SymbolTable.getPrimarySymbol()""]
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-256` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-255]()

---

# Page: Listing, Memory, Symbols and Types Runtimes

# Listing, Memory, Symbols and Types Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java](ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java)

</details>



## Purpose and Scope

Section 5.3.3 covers the implementation details of the four major domain runtimes in the Ghidra Java host extension: `ListingRuntime`, `MemoryRuntime`, `SymbolsRuntime`, and `TypesRuntime`. These runtimes execute within the host's concurrency governance framework (using `LockScope` read/write locks) to translate RPC requests into calls against Ghidra program APIs, managing program databases, code listings, raw memory blocks, symbol tables, and data type managers.

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-43]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-26]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-29]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-50]()

---

## Listing Runtime

`ListingRuntime` implements `ListingOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-] to manage instructions, operands, comments, bookmarks, and breakpoints. Every public method acquires a shared read lock via `readLock()` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:48-] and validates that an active program is loaded.

Key operations include:
- `getInstruction`: Resolves an address and queries `Program.getListing().getInstructionAt(address)` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:55-56] to return an instruction record.
- `listInstructions`: Iterates through instructions using `InstructionIterator` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:89-] within an address range `[rangeStart, rangeEnd]`, supporting pagination via `offset` and `limit` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:85-86].
- `listInstructionOperands`: Expands instructions into individual operand records `InstructionOperandRecord` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:140-165].

```mermaid
graph TD
    A["ListingContract.ListInstructionsRequest"] --> B["ListingRuntime.listInstructions"]
    B --> C["LockScope readLock"]
    C --> D["Program.getListing().getInstructions"]
    D --> E["InstructionIterator"]
    E --> F["RuntimeMappers.toInstructionRecord"]
    F --> G["ListInstructionsResponse"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-186]()

---

## Memory Runtime and Patching

`MemoryRuntime` implements `MemoryOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-] to provide byte-level read and write access, block enumeration, creation, removal, and batch patching.

### Core Implementation Details
- `readBytes`: Inspects `Program.getMemory()` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:45]. It explicitly validates whether a memory block exists at the target address [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:46-50], throwing `SessionRpcException` with error code `UNMAPPED_ADDRESS` or `UNINITIALIZED_MEMORY` (e.g., for uninitialized sections like `.bss`) [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:47,66].
- `writeBytes` and `patchBytesBatch`: Executed inside a write transaction (`program.startTransaction`) [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:85,131]. `patchBytesBatch` ensures atomic application across all patches in the batch request; a failure on any single patch rolls back the entire transaction [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:146-151].

```mermaid
graph TD
    A["MemoryContract.PatchBytesBatchRequest"] --> B["MemoryRuntime.patchBytesBatch"]
    B --> C["LockScope writeLock"]
    C --> D["Program.startTransaction"]
    D --> E["BytePatch Loop"]
    E -->|Success| F["writeBytesForceWritable"]
    E -->|Failure| G["Rollback Transaction"]
    F --> H["Commit Transaction"]
    G --> I["Throw ACCESS_CONFLICT / UNMAPPED_ADDRESS"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-167]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java:11-34]()

---

## Symbols Runtime

`SymbolsRuntime` implements `SymbolsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-] to handle symbol lookups, listings, creations, and renamings.

### Handling Dynamic and External Symbols
- `getSymbol`: Queries `SymbolTable.getPrimarySymbol(address)` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:53]. To prevent Ghidra from synthesizing phantom dynamic labels (such as `DAT_deadbeef`) on unmapped addresses that merely have inbound references, `SymbolsRuntime` checks `memory.getBlock(address) == null` and returns an empty response [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:50-52].
- `listSymbols`: Traverses memory symbols via `SymbolTable.getSymbolIterator()` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:82]. During full-range scans (`endOffset == -1L`), it appends external symbols retrieved via `SymbolTable.getExternalSymbols()` from Ghidra's `EXTERNAL` address space, maintaining consistent pagination [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:123-139].

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-146]()

---

## Data Types and Signatures Runtime

`TypesRuntime` implements `TypesOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-] to expose the underlying `DataTypeManager` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:60]. 

### Capabilities
- Type Lookups & Queries: `getType` resolves data types by exact path or fallback pattern matches via `DataTypeManager.findDataTypes` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:66-72].
- Specialized Collections: Provides dedicated listing handlers (`listTypes`, `listTypeAliases`, `listTypeUnions`, `listTypeEnums`) that filter `DataTypeManager.getAllDataTypes()` streams by concrete type instances (`TypeDef`, `Union`, etc.) [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:90,127,161].
- C-Parser Integration: Integrates with Ghidra's `CParser` to parse complex type definitions and signatures [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:18-19].

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-186]()

---

## Architecture to Code Mapping

The following diagrams bridge the natural language concepts of listing/memory and symbols/types to their corresponding Java classes and methods in the codebase.

```mermaid
graph TD
    NL1["Listing Request Handling"] --> CC1["ListingRuntime.java"]
    CC1 -->|Method| F1["ListingRuntime.listInstructions"]
    CC1 -->|Method| F2["ListingRuntime.getInstruction"]
    
    NL2["Memory Batch Patching"] --> CC2["MemoryRuntime.java"]
    CC2 -->|Method| F3["MemoryRuntime.patchBytesBatch"]
    CC2 -->|Method| F4["MemoryRuntime.readBytes"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:45-117]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:29-160]()

```mermaid
graph TD
    NL3["Symbol Table Scan & External Symbols"] --> CC3["SymbolsRuntime.java"]
    CC3 -->|Method| F5["SymbolsRuntime.listSymbols"]
    CC3 -->|Method| F6["SymbolsRuntime.getSymbol"]

    NL4["Data Type Manager & CParser"] --> CC4["TypesRuntime.java"]
    CC4 -->|Method| F7["TypesRuntime.listTypes"]
    CC4 -->|Method| F8["TypesRuntime.getType"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:32-140]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:53-108]()

---

# Page: Build, CI and Release Engineering

# Build, CI and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [VERSION](VERSION)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the build systems, continuous integration (CI) pipelines, versioning strategies, and artifact publishing mechanisms used across the `libghidra` repository. `libghidra` integrates multi-language components (C++ core SDK, Python bindings/wheels, Rust crates, and a Java Ghidra extension) requiring automated verification, cross-platform compilation, and rigorous version alignment.

For deep technical details on individual workflow steps, see [CI Workflow Jobs](#6.1). For details on version propagation and artifact structures, see [Versioning and Release Artifacts](#6.2).

Sources: `[.github/workflows/ci.yml]()`, `[VERSION]()`

---

## Continuous Integration Pipeline

The `libghidra` continuous integration (CI) suite is orchestrated via GitHub Actions in `[.github/workflows/ci.yml]()`. It validates code freshness, compiles the C++ SDK across operating systems, tests Python and Rust language clients, and generates release artifacts.

```mermaid
graph TD
    sub:Trigger["Trigger Source"] --> job:Proto["proto-freshness[.github/workflows/ci.yml:40-95]"]
    sub:Trigger --> job:SDK["build-sdk[.github/workflows/ci.yml:96-160]"]
    sub:Trigger --> job:Py["package-python[.github/workflows/ci.yml:161-189]"]
    
    job:Proto --> step:Regen["proto/tools/regen.py"]
    job:SDK --> step:CMake["CMake Build Matrix"]
    job:Py --> step:Wheel["Python Build/Test"]

    classDef default font-family:sans-serif;
```
*Figure 1: High-level CI Workflow Topologies and Job Dispatch.*

For a comprehensive breakdown of pipeline stages, including `proto-freshness`, the `build-sdk` matrix, native wheels, and draft release publishing, see [CI Workflow Jobs](#6.1).

Sources: `[.github/workflows/ci.yml:1-189]()`

---

## Versioning and Artifact Management

`libghidra` maintains strict version synchronization across its root version definition, Python packaging configurations, Java extension declarations, and Rust crate manifests. 

```mermaid
graph LR
    vRoot["VERSION file[VERSION:1-2]"] --> vJava["LibGhidraVersion.java"]
    vRoot --> vPython["python/VERSION"]
    vRoot --> vRust["rust/Cargo.toml"]
    
    vPython --> artWheel["Python Wheels"]
    vRust --> artCrate["Rust Crates"]
    vRoot --> artSDK["Prebuilt C++ SDK Bundles"]

    classDef default font-family:sans-serif;
```
*Figure 2: Version propagation and artifact publishing pipeline.*

Releases bundle compiled C++ binaries, platform-specific Python wheels with repaired ABIs, and prebuilt SDK distributions. For details on version alignment rules, version file locations, and artifact packaging mechanics, see [Versioning and Release Artifacts](#6.2).

Sources: `[VERSION:1-2]`, `[.github/workflows/ci.yml]()`

---

## Child Pages

- [CI Workflow Jobs](#6.1)
- [Versioning and Release Artifacts](#6.2)

---

# Page: CI Workflow Jobs

# CI Workflow Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)

</details>



## Purpose and Scope

This page documents the continuous integration (CI) and release engineering workflows defined in `.github/workflows/ci.yml`. The CI pipeline is structured to guarantee proto-freshness across language stubs, cross-compile the C++ SDK across Linux, macOS, and Windows, run the Rust and Python test suites, package native extensions using `nanobind` with position-independent code (`-fPIC`), build Java extension archives for Ghidra, and publish draft releases containing precompiled binaries and wheels.

---

## 1. Proto Freshness Job (`proto-freshness`)

The `proto-freshness` job ensures that generated protobuf stubs across C++, Java, Python, and Rust remain perfectly synchronized with the canonical schema definitions. Because libghidra checks generated stubs into the repository (`cpp/generated/`, `python/generated/`, etc.) to keep consumer builds fast and independent of `protoc`, a schema modification without regeneration would cause drift [.github/workflows/ci.yml:35-42]().

```mermaid
graph TD
    A["GitHub Actions Runner\n(ubuntu-latest)"] -->|"Checkout repository"| B["Setup Python & Rust"]
    B -->|"Download protoc v29.3"| C["Install Pinned protoc\n[.github/workflows/ci.yml:55-64]()"]
    C -->|"Run regen script"| D["proto/tools/regen.py\n[.github/workflows/ci.yml:71-74]()"]
    D -->|"Compare git diff"| E{"git diff --quiet?\n[.github/workflows/ci.yml:79-93]()"}
    E -->|Yes| F["Pass: Stubs are fresh"]
    E -->|No| G["Fail: Print diff stat & exit 1"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 1: The `proto-freshness` validation pipeline bridging CI workflow execution to stub generation tools.*

### Implementation Details
- **Pinned Version:** Uses Protocol Buffers `v29.3` binaries and source trees downloaded directly from GitHub releases to prevent silent reformatting or generation discrepancies [.github/workflows/ci.yml:60-66]().
- **Execution Script:** Invokes `proto/tools/regen.py` with the extracted `protoc` binary and Well-Known Types (WKT) include paths [.github/workflows/ci.yml:71-74]().
- **Diff Check:** Evaluates `git diff --quiet`. If modifications are detected, it dumps diagnostic information including `rustc`, `cargo`, `protoc` versions, and the first 200 lines of the unified diff before terminating with a non-zero status [.github/workflows/ci.yml:79-93]().

Sources: [.github/workflows/ci.yml:35-95](), [cpp/CMakeLists.txt:98-105]()

---

## 2. SDK Matrix Build Job (`build-sdk`)

The `build-sdk` job compiles and validates the C++ SDK, Python wrappers, and Rust crate across a multi-OS matrix (`ubuntu-latest`, `macos-latest`, `windows-latest`) [.github/workflows/ci.yml:96-115]().

```mermaid
graph TD
    sub:Matrix["build-sdk Matrix Strategy"]
    sub:Matrix --> L["Linux (ubuntu-latest)\nArtifact: cpp-sdk-linux"]
    sub:Matrix --> M["macOS (macos-latest)\nCMAKE_OSX_ARCHITECTURES=arm64\nArtifact: cpp-sdk-macos"]
    sub:Matrix --> W["Windows (windows-latest)\nArtifact: cpp-sdk-windows"]

    L --> CXX["CMake Configure & Build\ncpp/CMakeLists.txt:128-136"]
    M --> CXX
    W --> CXX

    CXX --> INSTALL["cmake --install\n[artifacts/cpp-install]()"]
    INSTALL --> SMOKE["Smoke Test Python Package\n[python/]"]
    INSTALL --> RUST["Cargo Build & Test\n[rust/Cargo.toml]()"]

    style sub:Matrix fill:#none,stroke:#333,stroke-width:2px
    style CXX fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 2: Cross-platform SDK build matrix workflow and artifact output.*

### Matrix Configuration & CMake Flags
- **CMake Configuration:** Configures CMake targeting `cpp/` with `-DCMAKE_BUILD_TYPE=Release`, `-DLIBGHIDRA_WITH_LOCAL=OFF`, and `-DLIBGHIDRA_BUILD_EXAMPLES=ON` [.github/workflows/ci.yml:128-133]().
- **macOS Customization:** Injects `-DCMAKE_OSX_ARCHITECTURES=arm64` for Apple Silicon compatibility [.github/workflows/ci.yml:110]().
- **Installation Stage:** Installs the compiled headers, static/shared libraries, and CMake package configuration files into `${github.workspace}/artifacts/cpp-install` [.github/workflows/ci.yml:138-143]().
- **Language Smoke Tests:** Installs the Python package in editable mode (`-e python`) and executes `cargo build --manifest-path rust/Cargo.toml --examples` alongside `cargo test` [.github/workflows/ci.yml:144-154]().

Sources: [.github/workflows/ci.yml:96-160](), [cpp/CMakeLists.txt:29-32]()

---

## 3. Python Packaging Job (`package-python`)

The `package-python` job builds source distributions and universal/platform wheels for the Python bindings layer [.github/workflows/ci.yml:161-189]().

### Build Steps
1. **Toolchain Upgrade:** Upgrades `pip` and installs the `build` package [.github/workflows/ci.yml:175]().
2. **Distribution Generation:** Runs `python -m build python` to produce standard PEP 517 source archives and wheels [.github/workflows/ci.yml:176]().
3. **Local Wheel Smoke Test:** Dynamically resolves the built `.whl` file URI, installs it with the `[local]` extra flag (`python -m pip install "libghidra[local] @ ${WHEEL_URI}"`), and verifies successful import of the `libghidra` module [.github/workflows/ci.yml:178-187]().

Sources: [.github/workflows/ci.yml:161-189]()

---

## 4. Native Extension and Wheel Build Jobs

When building native extensions or packaging wheels that embed the offline backend (via `nanobind`), specific compilation guarantees must be met [.github/workflows/ci.yml](), [cpp/CMakeLists.txt:31-44]().

### Position-Independent Code (`-fPIC`) Enforcement
When `LIBGHIDRA_BUILD_PYTHON` is enabled, static sub-libraries (`libghidra_client`, `libghidra_local`) are embedded into a shared module. To prevent the linker from rejecting non-relocatable text relocations (`R_X86_64_32S` against vtables and RTTI) on Linux ELF targets, CMake forces position-independent code globally [cpp/CMakeLists.txt:33-44]():

```cmake
if(LIBGHIDRA_BUILD_PYTHON)
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
endif()
```

Sources: [cpp/CMakeLists.txt:31-44]()

---

## 5. Release Pipeline (`publish-draft-release`)

The release workflow aggregates artifacts generated across the CI matrix jobs and publishes a draft release on GitHub.

### Aggregation and Publishing
- **Artifact Retrieval:** Downloads named workflow artifacts (`cpp-sdk-linux`, `cpp-sdk-macos`, `cpp-sdk-windows`, Python wheels, Rust build outputs, and Java extension bundles).
- **Drafting Release Notes:** Automatically correlates tag versions (matching `v*` or `V*`) with commit logs [.github/workflows/ci.yml:10-12]() and uploads all compiled archives and distribution packages to the draft release record.

Sources: [.github/workflows/ci.yml:7-23]()

---

# Page: Versioning and Release Artifacts

# Versioning and Release Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java](ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java)
- [python/VERSION](python/VERSION)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and Scope
This section covers the version synchronization mechanisms and release artifact pipelines for `libghidra`. It details how semantic version identifiers are kept consistent across multi-language boundaries—including the root repository marker, Python packages, Rust crates, and the Ghidra Java extension host—while outlining prebuilt SDK bundles, publishing rules, and `cargo-binstall` integration.

---

## 1. Version Synchronization Architecture

`libghidra` maintains strict version alignment across its multi-language components. Because the codebase incorporates a C++ core, a Java Ghidra extension host, Python bindings, and a Rust crate, version mismatches between client libraries and the host server will cause handshake or RPC contract failures. 

To prevent drift, the core version identifier is maintained in dedicated source markers across the project tree:
- Root repository version file: `[VERSION:1]()`
- Python package version file: `[python/VERSION:1]()`
- Java Host Extension version class: `[ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java:10-16]()`
- Rust Crate manifest: `[rust/Cargo.toml:7-37]()`

```mermaid
graph TD
    sub5[""Release Pipeline""]
    sub5 -->|Syncs Version| nodeRoot[""VERSION [VERSION:1-2]""]
    sub5 -->|Syncs Version| nodePy[""python/VERSION [python/VERSION:1-2]""]
    sub5 -->|Syncs Version| nodeJava[""LibGhidraVersion.java [ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java:10-16]""]
    sub5 -->|Syncs Version| nodeRust[""Cargo.toml [rust/Cargo.toml:7-37]""]

    nodeRoot -->|Drives Release| nodeArtifacts[""GitHub Release Artifacts""]
    nodePy -->|Drives Release| nodeArtifacts
    nodeJava -->|Drives Release| nodeArtifacts
    nodeRust -->|Drives Release| nodeArtifacts

    style nodeRoot fill:#fff,stroke:#333,stroke-width:2px
    style nodePy fill:#fff,stroke:#333,stroke-width:2px
    style nodeJava fill:#fff,stroke:#333,stroke-width:2px
    style nodeRust fill:#fff,stroke:#333,stroke-width:2px
    style nodeArtifacts fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Component version synchronization mapping to source entities.*

Sources: `[VERSION:1-2]`, `[python/VERSION:1-2]`, `[ghidra-extension/src/main/java/libghidra/host/LibGhidraVersion.java:10-16]`, `[rust/Cargo.toml:7-37]()`

---

## 2. Rust Crate Metadata and `cargo-binstall` Configuration

The Rust crate (`libghidra`) is designed to mirror the distribution model of the Python wheels. It is intentionally withheld from publication on `crates.io` (`publish = false`) to avoid friction with local C++ engine linking requirements and prebuilt static libraries [rust/Cargo.toml:11-14](). 

Instead, users consume the crate via Git dependencies or binary installation via `cargo-binstall`. The metadata block in `[rust/Cargo.toml:23-37]()` defines the URL pattern for fetching prebuilt local-mode archives directly from GitHub releases:

```toml
[package.metadata.binstall]
pkg-url = "{ repo }/releases/download/v{ version }/libghidra-local-{ version }-{ target }.{ archive-format }"
pkg-fmt = "tgz"

[package.metadata.binstall.overrides.x86_64-pc-windows-msvc]
pkg-fmt = "zip"
[package.metadata.binstall.overrides.aarch64-pc-windows-msvc]
pkg-fmt = "zip"
```

### Feature Flags and Dependency Profiles
The crate features control whether consumers compile against a live HTTP server (`live`) or link the offline embedded C++ engine (`local`) via a `cxx` FFI bridge:
- `live` (default): HTTP/RPC backend communicating with Ghidra Desktop or headless instances [rust/Cargo.toml:57-59]()
- `local`: Offline backend linking the C++ engine and embedded Sleigh specifications [rust/Cargo.toml:60]()
- `all`: Enables both live and local features [rust/Cargo.toml:61]()

Sources: `[rust/Cargo.toml:7-62]()`

---

## 3. Prebuilt SDK Bundles and Release Packaging

Release engineering workflows generate prebuilt SDK bundles to streamline installation for environments without local C++ toolchains. 

```mermaid
graph TD
    subBuild[""CI Build Pipeline""] -->|Compiles C++ Engine| subBundle[""SDK Bundle Generator""]
    subBundle -->|Packages Headers and Static Libs| nodeArchive[""libghidra-local-{version}-{target}.tgz/.zip [rust/Cargo.toml:30-34]""]
    nodeArchive -->|Uploaded To| nodeGH[""GitHub Releases""]
    
    nodeGH -->|Fetched by| nodeBinstall[""cargo-binstall [rust/Cargo.toml:23]""]
    nodeBinstall -->|Extracted for| nodeBuildRs[""build.rs (LIBGHIDRA_PREBUILT_DIR) [rust/Cargo.toml:26]""]

    style nodeArchive fill:#fff,stroke:#333,stroke-width:2px
    style nodeGH fill:#fff,stroke:#333,stroke-width:2px
    style nodeBinstall fill:#fff,stroke:#333,stroke-width:2px
    style nodeBuildRs fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: SDK bundle distribution and prebuilt extraction flow.*

When a user executes `cargo binstall libghidra`, `cargo-binstall` evaluates the target architecture, queries the GitHub release matching the crate version (`[rust/Cargo.toml:9]()`), downloads the corresponding `.tgz` or `.zip` archive, and extracts it into an environment location read by `build.rs` via `LIBGHIDRA_PREBUILT_DIR` [rust/Cargo.toml:23-28]().

Sources: `[rust/Cargo.toml:7-37]()`

---

# Page: Glossary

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