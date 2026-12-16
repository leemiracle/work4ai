<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 4 MCP Server · fetched 2026-11-16 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP.md](MCP.md)
- [cli/commands/auth/__init__.py](cli/commands/auth/__init__.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [tests/auth/test_analyze_logout.py](tests/auth/test_analyze_logout.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)

</details>



The **MCP Server** is a Model Context Protocol (MCP) implementation that exposes business capabilities discovered during the analysis pipeline as executable tools for AI agents. Unlike traditional documentation (e.g., OpenAPI), the MCP server provides a "live" interface where an LLM can invoke tools directly. The server handles request templating, argument validation, and the authentication cascade automatically.

### Conceptual Overview

The server operates on the principle of **executable tools** rather than static documentation [MCP.md:11-14](). By using the `stdio` transport, it allows agents like Claude to interact with captured APIs without requiring the agent to manually construct complex HTTP requests or manage authentication tokens.

#### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how the MCP Server maps high-level AI agent requests to the underlying code entities and stored tool definitions.

| Concept | Code Entity | Description |
|:---|:---|:---|
| **Registry** | `_registry` [cli/commands/mcp/server.py:16]() | In-memory map of `mcp_name` to `(app_name, ToolDefinition)`. |
| **Tool Definition** | `ToolDefinition` [cli/formats/mcp_tool.py]() | Pydantic model containing the JSON schema and request template. |
| **Request Template** | `ToolRequest` [cli/formats/mcp_tool.py]() | Defines the method, URL, and body structure with `$param` markers. |
| **Execution** | `_handle_call` [cli/commands/mcp/server.py:41-86]() | The core logic that assembles and executes the HTTP request. |

**Sources:** [cli/commands/mcp/server.py:1-188](), [MCP.md:1-113]()

### Architecture and Data Flow

The MCP server acts as a middle layer between the LLM and the target API. It transforms structured tool calls into valid HTTP traffic.

```mermaid
graph TD
    subgraph "AI Agent Space"
        A["LLM Agent (e.g. Claude)"]
    end

    subgraph "Spectral MCP Server"
        B["handle_list_tools"]
        C["handle_call_tool"]
        D["_coerce_arguments"]
        E["jsonschema.validate"]
        F["_handle_call"]
        G["build_request"]
    end

    subgraph "Managed Storage"
        H[(".local/share/spectral/apps/.../tools/*.json")]
    end

    subgraph "External API"
        I["Target Endpoint"]
    end

    A -- "List Tools" --> B
    B -- "Load" --> H
    A -- "Call Tool (args)" --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -- "Constructed HTTP" --> I
    I -- "Raw Response" --> F
    F -- "Text Content" --> A
```

**Sources:** [cli/commands/mcp/server.py:128-166](), [cli/commands/mcp/request.py:79-124]()

### Core Components

#### Tool Registry and Discovery
The server populates an internal registry by scanning the managed storage directory for `ToolDefinition` files [cli/commands/mcp/server.py:19-28](). Each tool is namespaced by its application name (e.g., `myapp_search_routes`) to prevent collisions across different analyzed apps [cli/commands/mcp/server.py:26]().
*   For details on registry management and tool registration, see **[Server Internals and Tool Registry](#4.1)**.

#### Request Transformation
When a tool is called, the server uses a recursive substitution engine to replace `$param` markers in the `ToolRequest` template with values provided by the LLM [cli/commands/mcp/request.py:53-76](). This system supports path parameters, query strings, and complex nested JSON bodies [cli/commands/mcp/request.py:91-115]().
*   For details on the templating DSL and HTTP execution, see **[Request Construction and Execution](#4.2)**.

#### Authentication Cascade
The server integrates with the **[Authentication Framework](#5)**. Before executing a request, it checks if the tool requires authentication [cli/commands/mcp/server.py:50](). If so, it attempts to retrieve a valid token via `get_auth(app_name)`, which may trigger a refresh if the token is expired [cli/commands/mcp/server.py:52](). The resulting headers and body parameters are then injected into the final request [cli/commands/mcp/request.py:102-123]().

### Server Lifecycle

The server is typically started via the CLI command `spectral mcp stdio` [cli/commands/mcp/server.py:179-187]().

1.  **Initialization**: The `Server` instance is created and decorated with handlers [cli/commands/mcp/server.py:134-142]().
2.  **Discovery**: Upon a `list_tools` request, the server calls `_build_registry()` to refresh the available tools from disk [cli/commands/mcp/server.py:138]().
3.  **Validation**: Incoming arguments are coerced from strings to their declared JSON Schema types (e.g., `integer`, `boolean`) before being validated against the tool's schema [cli/commands/mcp/server.py:101-125]().
4.  **Execution**: The server executes the HTTP request using the `requests` library and returns the status code and raw response body to the agent [cli/commands/mcp/server.py:71-86]().

**Sources:** [cli/commands/mcp/server.py:128-177](), [tests/mcp/test_server.py:109-140]()

---

### Child Pages
*   **[Server Internals and Tool Registry](#4.1)**: Deep dive into `_build_registry`, argument coercion logic, and `jsonschema` validation.
*   **[Request Construction and Execution](#4.2)**: Detailed explanation of the `build_request` function, recursive `$param` resolution, and optional field omission.

---

