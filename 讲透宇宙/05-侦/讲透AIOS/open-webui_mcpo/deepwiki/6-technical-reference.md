<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 6 Technical Reference · fetched 2026-11-16 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for MCPO's internal architecture, data structures, and core systems. It covers the foundational patterns and implementation details that power MCPO's ability to dynamically expose Model Context Protocol (MCP) servers as OpenAPI endpoints.

For specific subsystem details, see:
- Schema processing and Pydantic model generation: [Schema Processing Pipeline](#6.1)
- Tool response parsing and formatting: [Tool Response Processing](#6.2)
- Exception handling and HTTP status mapping: [Error Handling & Status Codes](#6.3)

For configuration options and usage patterns, see [Configuration & Usage](#3).

---

## Core Architecture Patterns

### Connection Management and Lifecycle

MCPO manages the lifecycle of MCP sessions through the `MCPConnectionManager` class [src/mcpo/main.py:56-79](). This component handles the complexity of underlying transports (stdio, SSE, streamable-http) and provides transparent reconnection logic.

**Connection Flow:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
    end

    subgraph "Code Entity Space"
        Manager["MCPConnectionManager"]
        Session["mcp.ClientSession"]
        Transport["Transport (stdio/sse/http)"]
        
        Manager -->|"get_session()"| Session
        Manager -->|"_create_client_context()"| Transport
        Session -->|"initialize()"| Transport
    end

    User --> Manager
    Manager -.->|"reconnect()"| Transport
```

**Key Implementation Details:**

The `MCPConnectionManager` [src/mcpo/main.py:56-187]() ensures that connections are initialized only once and handles failures gracefully:

- **Lazy Initialization**: The session is opened only when `get_session()` is called [src/mcpo/main.py:92-97]().
- **Thread Safety**: Uses `asyncio.Lock` to prevent race conditions during session creation and initialization [src/mcpo/main.py:83-84]().
- **Transport Selection**: The `_create_client_context()` method [src/mcpo/main.py:165-186]() maps server types to specific MCP client implementations:
    - `stdio`: `stdio_client` [src/mcpo/main.py:166-172]()
    - `sse`: `sse_client` [src/mcpo/main.py:173-179]()
    - `streamable-http`: `streamablehttp_client` [src/mcpo/main.py:180-185]()

Sources: [src/mcpo/main.py:56-187]()

---

### Dynamic Endpoint Generation

MCPO automatically generates FastAPI endpoints from MCP tool schemas. This process bridges the gap between the dynamic JSON schemas provided by MCP servers and the static type requirements of OpenAPI/FastAPI.

**Schema to Route Mapping:**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Tool["MCP Tool Definition"]
        Schema["JSON Schema"]
    end

    subgraph "Code Entity Space"
        GetFields["get_model_fields()"]
        Handler["get_tool_handler()"]
        FastAPIRoute["app.post()"]
        
        Tool --> Schema
        Schema --> GetFields
        GetFields --> Handler
        Handler --> FastAPIRoute
    end
```

**Implementation Steps:**

1. **Schema Parsing**: `_process_schema_property` [src/mcpo/utils/main.py:91-274]() recursively converts JSON schema properties into Pydantic-compatible types.
2. **Field Generation**: `get_model_fields` [src/mcpo/utils/main.py:277-316]() constructs a dictionary of field definitions for `pydantic.create_model`.
3. **Handler Creation**: `get_tool_handler` [src/mcpo/utils/main.py:319-437]() creates the async function that FastAPI calls when the endpoint is hit. This handler:
    - Extracts headers if configured [src/mcpo/utils/main.py:377-384]().
    - Forwards the call to the MCP `session.call_tool` [src/mcpo/utils/main.py:386-390]().
    - Processes the response via `process_tool_response` [src/mcpo/utils/main.py:393-395]().

Sources: [src/mcpo/utils/main.py:91-437]()

---

## State Management and Constants

### MCP Error Mapping

MCPO maps MCP JSON-RPC error codes to standard HTTP status codes to provide a familiar REST experience.

| MCP Error Constant | Code | HTTP Status |
|--------------------|------|-------------|
| `PARSE_ERROR` | -32700 | 400 Bad Request |
| `INVALID_REQUEST` | -32600 | 400 Bad Request |
| `METHOD_NOT_FOUND` | -32601 | 404 Not Found |
| `INVALID_PARAMS` | -32602 | 422 Unprocessable Entity |
| `INTERNAL_ERROR` | -32603 | 500 Internal Server Error |

This mapping is defined in `MCP_ERROR_TO_HTTP_STATUS` [src/mcpo/utils/main.py:26-32]().

### Tool Response Processing

The `process_tool_response` function [src/mcpo/utils/main.py:44-62]() acts as a universal adapter for MCP content types:

- **TextContent**: Returns the raw string or parses it as JSON if possible [src/mcpo/utils/main.py:48-55]().
- **ImageContent**: Converts image data to a base64 Data URI [src/mcpo/utils/main.py:56-58]().
- **EmbeddedResource**: Currently returns a "not supported" message [src/mcpo/utils/main.py:59-61]().

Sources: [src/mcpo/utils/main.py:26-62]()

---

## Graceful Shutdown

MCPO implements a `GracefulShutdown` class [src/mcpo/main.py:38-54]() to ensure that when the proxy stops, all child processes (for stdio servers) and network connections are closed cleanly.

- **Signal Handling**: `handle_signal` [src/mcpo/main.py:43-49]() catches `SIGINT` and `SIGTERM`.
- **Task Tracking**: `track_task` [src/mcpo/main.py:50-54]() allows the system to wait for active requests to finish before shutting down the event loop.

Sources: [src/mcpo/main.py:38-54]()

---

## Configuration Validation

Before starting, MCPO validates the server configuration using `validate_server_config` [src/mcpo/main.py:189-211](). This ensures that:
- `sse` and `streamable-http` servers have a `url` [src/mcpo/main.py:193-197]().
- `stdio` servers have a valid `command` string and `args` list [src/mcpo/main.py:198-203]().

Sources: [src/mcpo/main.py:189-211]()

---

