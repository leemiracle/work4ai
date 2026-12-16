<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 5 Ghidra Java Host Extension · fetched 2026-11-16 -->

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

