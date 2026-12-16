<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 8 Cobra: Remote Method Invocation Framework · fetched 2026-11-16 -->

# Cobra: Remote Method Invocation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cobra/__init__.py](cobra/__init__.py)
- [cobra/cluster.py](cobra/cluster.py)
- [cobra/devent.py](cobra/devent.py)
- [cobra/http.py](cobra/http.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)
- [vqt/main.py](vqt/main.py)
- [vqt/qpython.py](vqt/qpython.py)

</details>



Cobra is a "pythony" Remote Method Invocation (RMI) interface designed to be slimmer and safer than alternatives like Pyro. It allows developers to call methods and get/set attributes on objects residing on a remote system as if they were local Python objects. Within the Vivisect ecosystem, Cobra provides the foundational transport layer for collaborative analysis and remote workspace access.

### Core Architecture

The framework is built around a client-server model where a `CobraDaemon` exports local objects and a `CobraProxy` on the client side intercepts attribute access and method calls to forward them over a `CobraSocket`.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Daemon** | Manages shared objects and handles incoming RMI requests. | `cobra.CobraDaemon` [cobra/__init__.py:603-605]() |
| **Proxy** | A local "ghost" object that transparently routes calls to the server. | `cobra.CobraProxy` [cobra/__init__.py:1264-1266]() |
| **Socket** | Handles message framing, serialization, and transport security. | `cobra.CobraSocket` [cobra/__init__.py:200-202]() |
| **Server** | High-level workspace sharing and event distribution. | `vivisect.remote.server.VivServer` [vivisect/remote/server.py:164-166]() |

**Sources:** [cobra/__init__.py:1-9](), [vivisect/remote/server.py:164-166]()

### System Entity Map: Cobra RMI Flow

The following diagram illustrates how high-level Python calls are translated into network messages through the Cobra stack.

```mermaid
graph TD
    subgraph "Client Process"
        A["User Code"] -- "calls method" --> B["CobraProxy"]
        B -- "intercepts __getattr__" --> C["CobraMethod.__call__"]
        C -- "requests socket" --> D["CobraSocketPool"]
        D -- "provides" --> E["CobraSocket"]
        E -- "serialize (Msgpack/Pickle)" --> F["Network"]
    end

    subgraph "Server Process"
        F -- "12-byte header + data" --> G["CobraSocket"]
        G -- "deserialize" --> H["CobraDaemon"]
        H -- "lookup shared object" --> I["Shared Instance"]
        I -- "execute" --> J["Result"]
        J -- "return via COBRA_CALL" --> G
    end

    style A stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [cobra/__init__.py:167-189](), [cobra/__init__.py:236-258](), [cobra/__init__.py:1086-1120]()

### Transport and Serialization

Cobra uses a custom 12-byte header for message framing, followed by a serialized payload. It supports multiple serialization formats, prioritized by efficiency and security:

1.  **Msgpack**: The preferred high-performance binary format (requires `msgpack` module) [cobra/__init__.py:208-222]().
2.  **JSON**: Used for interoperability or when Msgpack is unavailable [cobra/__init__.py:223-225]().
3.  **Pickle**: The default fallback for complex Python objects [cobra/__init__.py:205-206]().

The protocol includes built-in support for SSL/TLS via `CobraSSL` and socket pooling to minimize connection overhead during rapid-fire method calls [cobra/__init__.py:1163-1175]().

For details, see [Cobra Core: Daemon, Proxy, and Transport](#8.1).

**Sources:** [cobra/__init__.py:58-80](), [cobra/__init__.py:200-225]()

### VivServer: Distributed Analysis

The `VivServer` is a specialized implementation of a Cobra-shared object designed for collaborative reverse engineering. It manages multiple `VivWorkspace` instances and distributes analysis events to connected clients.

#### Key Distributed Features:
*   **Event Channels**: Clients create event channels to receive real-time updates (e.g., a new function identified by another user) [vivisect/remote/server.py:87-96]().
*   **Chunked Streaming**: Large workspaces are transmitted in chunks to prevent UI hangs and manage memory [vivisect/remote/server.py:142-148]().
*   **Leader/Follower**: Shared session state allowing users to "follow" a leader's navigation through the code [vivisect/remote/server.py:149-161]().

### System Entity Map: VivServer Event Loop

This diagram shows the relationship between the remote server and the local workspace client.

```mermaid
graph LR
    subgraph "VivServer (Remote)"
        VS["VivServer"] -- "manages" --> WD["wsdict (Workspaces)"]
        VS -- "manages" --> CD["chandict (Channels)"]
        WD -- "appends" --> EQ["VivChunkQueue"]
    end

    subgraph "VivServerClient (Local)"
        VSC["VivServerClient"] -- "calls" --> GNE["getNextEvents()"]
        GNE -- "pulls from" --> EQ
        VSC -- "spawns" --> ESE["_eatServerEvents Thread"]
        ESE -- "populates" --> LQ["Local Queue"]
        LQ -- "updates" --> VW["Local VivWorkspace"]
    end
```
**Sources:** [vivisect/remote/server.py:40-75](), [vivisect/remote/server.py:164-183](), [envi/threads.py:56-71]()

For details, see [VivServer: Collaborative Workspace Sharing](#8.2).

### Configuration and Timeouts

Cobra behavior is tunable via the `EnviConfig` system. Important parameters include:
*   `cobra.base_timeout`: Default timeout for connections [cobra/__init__.py:43-49]().
*   `viv.remote.timeout_aban`: Time before the server abandons an inactive event channel [vivisect/remote/server.py:34-35]().
*   `viv.server.queue_chunksize`: Maximum number of events sent in a single network transaction [vivisect/defconfig.py:56-58]().

**Sources:** [vivisect/defconfig.py:51-58](), [envi/config.py:48-64]()

---

