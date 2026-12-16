<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/shared.yml](.github/workflows/shared.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/extra.css](docs/extra.css)
- [docs/index.md](docs/index.md)
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/docs/build_config.py](scripts/docs/build_config.py)
- [src/mcp/client/auth/oauth2.py](src/mcp/client/auth/oauth2.py)
- [src/mcp/client/auth/utils.py](src/mcp/client/auth/utils.py)
- [src/mcp/client/streamable_http.py](src/mcp/client/streamable_http.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [src/mcp/server/streamable_http.py](src/mcp/server/streamable_http.py)
- [src/mcp/shared/auth.py](src/mcp/shared/auth.py)
- [tests/client/test_auth.py](tests/client/test_auth.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/shared/test_streamable_http.py](tests/shared/test_streamable_http.py)
- [tests/test_examples.py](tests/test_examples.py)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and architectural components specific to the MCP Python SDK. It bridges high-level protocol definitions with specific implementation details found in the v2 codebase.

## Core Protocol Concepts

### Server
An application that provides context, tools, or resources to a client. In the Python SDK, servers can be implemented using the high-level `MCPServer` (formerly `FastMCP`) or the low-level `Server` class [src/mcp/server/lowlevel/server.py:128-187](). The `Server` class dispatches incoming requests and notifications to registered handler callables [src/mcp/server/lowlevel/server.py:33-35]().

### Client
An application that connects to one or more MCP servers to consume their capabilities. The high-level `Client` class manages transport and session lifecycles [src/mcp/client/session.py:101-124]().

### Transport
The mechanism for moving JSON-RPC messages between client and server. v2 supports three primary transports:
*   **Stdio**: Local process communication via standard input/output.
*   **SSE**: Server-Sent Events for web-based streaming.
*   **Streamable HTTP**: The recommended production transport featuring session management, resumability via `EventStore`, and modern cancellation support [src/mcp/server/streamable_http.py:142-182]().

---

## Technical Terms & Jargon

### Handshake / Initialization
The process of negotiating protocol versions and exchanging capabilities. This begins with an `initialize` request and concludes with a `notifications/initialized` notification [src/mcp/client/streamable_http.py:133-140](). v2 introduces `mode='auto'` to automatically negotiate between legacy and modern protocol eras [docs/migration.md:21-21]().

### RequestResponder
A context manager used by the session to manage the lifecycle of an incoming request. It ensures that a response is sent and handles cancellation logic [src/mcp/shared/session.py:60-76]().

### Context (ServerRequestContext)
A container passed to server handlers providing access to session-specific metadata, logging, progress reporting, and elicitation. It bridges the protocol layer to user-defined functions [src/mcp/server/lowlevel/server.py:64-64]().

### Elicitation
A mechanism allowing a server to request additional information or interaction from the user via the client during a long-running task. This is often implemented via `InputRequiredResult` [src/mcp/server/lowlevel/server.py:153-153]().

### Event Store
An interface used by `StreamableHTTP` to provide resumability. It stores outgoing messages so they can be replayed if a client disconnects and reconnects using a `last-event-id` [src/mcp/server/streamable_http.py:108-140]().

---

## Code Entity Space Mapping

The following diagrams bridge protocol concepts to their specific implementations in the v2 codebase.

### Protocol Message Flow
This diagram shows how a message flows from a Transport into the Session and finally to a Handler, highlighting the `SessionMessage` wrapper used in v2.

```mermaid
graph TD
    subgraph "Transport Layer"
        T["TransportStreams [src/mcp/client/streamable_http.py]"]
    end

    subgraph "Session Layer"
        BS["BaseSession [src/mcp/shared/session.py]"]
        RR["RequestResponder [src/mcp/shared/session.py]"]
        Router["ResponseRouter [src/mcp/shared/session.py]"]
    end

    subgraph "Logic Layer"
        S["Server [src/mcp/server/lowlevel/server.py]"]
        H["User Handler (e.g. on_call_tool)"]
    end

    T -- "SessionMessage" --> BS
    BS -- "Correlation ID" --> Router
    BS -- "New Request" --> RR
    RR -- "Dispatch" --> S
    S -- "Invoke" --> H
    H -- "Result" --> RR
    RR -- "JSON-RPC Response" --> T
```
**Sources:** [src/mcp/shared/session.py:166-200](), [src/mcp/server/lowlevel/server.py:128-187]()

### OAuth Client Authentication Flow
Mapping of the entities involved in the refactored v2 OAuth client implementation.

```mermaid
graph LR
    subgraph "Client Entities"
        OP["OAuthClientProvider [src/mcp/client/auth/oauth2.py]"]
        OC["OAuthContext [src/mcp/client/auth/oauth2.py]"]
        TS["TokenStorage (Protocol)"]
    end

    subgraph "Protocol Handlers"
        RH["redirect_handler"]
        CH["callback_handler"]
    end

    OP -- "manages" --> OC
    OC -- "persists to" --> TS
    OC -- "triggers" --> RH
    CH -- "returns" --> OP
```
**Sources:** [src/mcp/client/auth/oauth2.py:77-124](), [tests/client/test_auth.py:93-108]()

---

## Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | The core protocol specification [pyproject.toml:1-4](). |
| **SSE** | Server-Sent Events | A standard for real-time server-to-client communication over HTTP [src/mcp/server/streamable_http.py:58-58](). |
| **PKCE** | Proof Key for Code Exchange | An extension to OAuth 2.0 to prevent interception attacks [src/mcp/client/auth/oauth2.py:62-74](). |
| **PRM** | Protected Resource Metadata | Metadata used during OAuth discovery to identify auth servers for a resource [src/mcp/client/auth/oauth2.py:50-50](). |
| **OTEL** | OpenTelemetry | Used for tracing protocol requests and spans; v2 includes `OpenTelemetryMiddleware` [src/mcp/server/lowlevel/server.py:57-57](). |
| **ASGI** | Asynchronous Server Gateway Interface | The standard for Python asynchronous web servers used by `StreamableHTTPASGIApp` [src/mcp/server/lowlevel/server.py:70-70](). |

---

## Implementation Details

### Message Routing
The `ResponseRouter` manages the mapping between JSON-RPC request IDs and the asynchronous futures waiting for their responses. In v2, this is integrated into `BaseSession` [src/mcp/shared/session.py:20-20]().

### Lifespan Management
Servers support a `lifespan` context manager, which allows developers to manage the lifecycle of external resources (like database pools). v2 uses a `LifespanResultT` type variable to provide type safety for the yielded context [src/mcp/server/lowlevel/server.py:80-121]().

### Session Resumability
In `StreamableHTTP`, resumability is achieved by the client providing a `last-event-id` header. The `EventStore` then uses `replay_events_after` to catch the client up on missed notifications [src/mcp/server/streamable_http.py:125-140]().

**Sources:**
*   [src/mcp/server/lowlevel/server.py:128-187]()
*   [src/mcp/shared/session.py:60-165]()
*   [src/mcp/server/streamable_http.py:142-182]()
*   [src/mcp/client/auth/oauth2.py:62-124]()
*   [docs/migration.md:15-27]()