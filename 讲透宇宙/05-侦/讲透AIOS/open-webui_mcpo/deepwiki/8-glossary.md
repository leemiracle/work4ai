<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/auth.py](src/mcpo/utils/auth.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)
- [src/mcpo/utils/oauth.py](src/mcpo/utils/oauth.py)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the **MCPO** codebase. It is intended to help onboarding engineers navigate the system architecture and implementation details.

## Core Concepts

### MCP (Model Context Protocol)
The underlying protocol that MCPO proxies. It allows LLM applications to interact with external tools and data sources through a standardized interface.
*   **Implementation**: MCPO uses the `mcp` Python SDK to implement client-side communication [src/mcpo/main.py:17-20]().

### Gateway / Proxy
MCPO acts as a gateway that translates between **OpenAPI (HTTP/REST)** and **MCP (stdio/SSE/Streamable-HTTP)**.
*   **Data Flow**: 
    1.  Client sends HTTP POST to a generated FastAPI route.
    2.  MCPO validates the payload using Pydantic models.
    3.  MCPO forwards the request to the MCP server via the `ClientSession`.
    4.  MCPO processes the `CallToolResult` and returns JSON to the client.

### Dynamic Endpoint Generation
The process where MCPO inspects an MCP server's tool definitions and programmatically creates FastAPI routes and Pydantic models at runtime.
*   **Key Function**: `get_model_fields` and `create_model` are used to build request schemas from JSON Schema definitions [src/mcpo/utils/main.py:24](), [src/mcpo/utils/main.py:236-258]().

---

## Technical Terms & Abbreviations

### ClientSession
An MCP SDK class that represents an active connection to an MCP server. It handles the low-level JSON-RPC communication.
*   **Location**: [src/mcpo/main.py:81]().
*   **Lifecycle**: Managed by the `MCPConnectionManager` [src/mcpo/main.py:56-60]().

### Connection Manager (`MCPConnectionManager`)
A wrapper class that manages the lifecycle of `ClientSession` and its underlying transport. It handles initialization, heartbeat/connection checks, and transparent reconnection if the transport fails (e.g., `ClosedResourceError`).
*   **Location**: [src/mcpo/main.py:56-187]().
*   **Key Method**: `reconnect()` handles closing the old session and opening a new one [src/mcpo/main.py:113-118]().

### Hot Reload
A feature that monitors the `config.json` file for changes and updates the running FastAPI application (adding/removing sub-apps) without restarting the main process.
*   **Implementation**: Handled by `ConfigWatcher` using the `watchfiles` library [src/mcpo/utils/config_watcher.py:12-16]().
*   **Trigger**: The `on_config_change` callback in `main.py` [src/mcpo/main.py:565-594]().

### SSE (Server-Sent Events)
A transport type where the MCP server provides a persistent HTTP connection for sending events to the client.
*   **Implementation**: Utilizes `sse_client` from the `mcp` package [src/mcpo/main.py:173-179]().

### Streamable-HTTP
A modern MCP transport that uses standard HTTP requests, often requiring session management and authentication (like OAuth).
*   **Implementation**: Utilizes `streamablehttp_client` [src/mcpo/main.py:180-185]().

### Sub-Application Pattern
MCPO uses FastAPI's `Mount` feature to host multiple MCP servers on a single HTTP port. Each MCP server in the config gets its own isolated FastAPI instance mounted under a path prefix (e.g., `/server-name`).
*   **Implementation**: `app.mount(path_prefix, sub_app)` [src/mcpo/main.py:527]().

---

## Mapping Natural Language to Code Entities

### Connection Lifecycle Diagram
This diagram maps the logical states of an MCP connection to the specific class methods and variables in `MCPConnectionManager`.

Title: MCP Connection Management Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Server"]
        B["First Request"]
        C["Connection Drop"]
        D["Auto Recovery"]
    end

    subgraph "Code Entity Space (src/mcpo/main.py)"
        E["_create_client_context()"]
        F["ensure_initialized()"]
        G["_session.initialize()"]
        H["ClosedResourceError"]
        I["reconnect()"]
    end

    A --> E
    E --> F
    F --> G
    G --> B
    B -- "Network Error" --> H
    H --> I
    I --> F
    I --> D
```
**Sources:** [src/mcpo/main.py:56-187](), [src/mcpo/main.py:250-280]()

### Schema Translation Diagram
This diagram bridges the concept of "JSON Schema to OpenAPI" to the internal utility functions that perform the conversion.

Title: Schema Transformation Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        JS["MCP Tool JSON Schema"]
        PM["Pydantic Model"]
        EP["FastAPI Endpoint"]
    end

    subgraph "Code Entity Space (src/mcpo/utils/main.py)"
        F1["_process_schema_property()"]
        F2["get_model_fields()"]
        F3["create_model()"]
        F4["get_tool_handler()"]
    end

    JS --> F1
    F1 --> F2
    F2 --> F3
    F3 --> PM
    PM --> F4
    F4 --> EP
```
**Sources:** [src/mcpo/utils/main.py:91-230](), [src/mcpo/utils/main.py:236-258](), [src/mcpo/utils/main.py:261-300]()

---

## Configuration Jargon

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **`root-path`** | The base URL path if MCPO is behind a reverse proxy. | [src/mcpo/main.py:465]() |
| **`disabledTools`** | A list of tool names to exclude from the generated OpenAPI schema. | [src/mcpo/main.py:504-508]() |
| **`sse_read_timeout`** | Maximum time to wait for data on an SSE connection. | [src/mcpo/main.py:177]() |
| **`dynamic registration`** | OAuth flow where MCPO registers itself as a client to the MCP server at runtime. | [src/mcpo/utils/oauth.py:202-230]() |

**Sources:** [src/mcpo/main.py:177](), [src/mcpo/main.py:465](), [src/mcpo/main.py:504-508](), [src/mcpo/utils/oauth.py:202-230]()