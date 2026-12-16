<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 1 Overview · fetched 2026-11-16 -->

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

