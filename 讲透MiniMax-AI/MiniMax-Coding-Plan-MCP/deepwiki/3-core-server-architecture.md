<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 3 Core Server Architecture · fetched 2026-12-14 -->

# Core Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the `minimax-coding-plan-mcp` server's internal architecture, component organization, and execution model. It explains how the server integrates the FastMCP framework, manages API communication, and orchestrates tool execution flows.

For detailed information about specific aspects:
- Server startup sequence and environment configuration: see [Server Initialization](#3.1)
- FastMCP framework integration details: see [FastMCP Integration](#3.2)
- API client implementation and HTTP communication: see [API Client](#3.3)
- Tool-specific implementation details: see [Tools](#4)

## Architecture Overview

The server follows a layered architecture pattern with clear separation of concerns:

**Component Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Entry Point Layer"
        main["main()<br/>[server.py:172-175]"]
        moduleInit["Module-level Initialization<br/>[server.py:27-38]"]
    end
    
    subgraph "Framework Layer"
        mcpInstance["FastMCP('Minimax')<br/>[server.py:37]"]
        toolRegistry["Tool Registry<br/>@mcp.tool decorators"]
    end
    
    subgraph "Tool Implementation Layer"
        webSearchTool["web_search()<br/>[server.py:76-101]"]
        understandImageTool["understand_image()<br/>[server.py:131-169]"]
    end
    
    subgraph "Business Logic Layer"
        payloadBuilder["Payload Construction"]
        imageProcessor["process_image_url()<br/>[utils.py]"]
    end
    
    subgraph "API Communication Layer"
        apiClient["MinimaxAPIClient<br/>[server.py:38]"]
        httpSession["requests.Session<br/>[client.py]"]
    end
    
    subgraph "External Services"
        searchAPI["/v1/coding_plan/search"]
        vlmAPI["/v1/coding_plan/vlm"]
    end
    
    main --> mcpInstance
    moduleInit --> mcpInstance
    moduleInit --> apiClient
    
    mcpInstance --> toolRegistry
    toolRegistry --> webSearchTool
    toolRegistry --> understandImageTool
    
    webSearchTool --> payloadBuilder
    understandImageTool --> imageProcessor
    understandImageTool --> payloadBuilder
    
    payloadBuilder --> apiClient
    imageProcessor --> understandImageTool
    
    apiClient --> httpSession
    httpSession --> searchAPI
    httpSession --> vlmAPI
```

**Sources:** [minimax_mcp/server.py:1-180]()

## Component Responsibilities

### Module-Level Components

The server initializes critical components at module load time, before any tool execution:

| Component | Code Location | Responsibility |
|-----------|---------------|----------------|
| `load_dotenv()` | [server.py:27]() | Loads environment variables from `.env` file |
| `api_key` | [server.py:28]() | Extracts `MINIMAX_API_KEY` from environment |
| `api_host` | [server.py:29]() | Extracts `MINIMAX_API_HOST` from environment |
| `fastmcp_log_level` | [server.py:30]() | Configures FastMCP logging verbosity |
| `mcp` | [server.py:37]() | FastMCP server instance named "Minimax" |
| `api_client` | [server.py:38]() | Shared `MinimaxAPIClient` for all API calls |

The module performs validation at initialization [server.py:32-35](), raising `ValueError` if required credentials are missing. This fail-fast approach prevents runtime errors during tool execution.

**Sources:** [minimax_mcp/server.py:27-38]()

### Tool Registration Architecture

Tools are registered using the `@mcp.tool` decorator pattern:

```mermaid
graph LR
    decorator["@mcp.tool(description=...)"]
    function["Tool Function"]
    registry["FastMCP Tool Registry"]
    
    decorator --> function
    function --> registry
    
    registry --> clientAccess["Exposed to MCP Clients"]
```

Each tool function receives typed parameters and returns `TextContent` objects [server.py:78, 134](). The decorator automatically handles:
- Parameter validation and type conversion
- MCP protocol serialization
- Tool metadata exposure to clients

**Sources:** [minimax_mcp/server.py:40-75, 104-129]()

## Initialization Flow

**Module Load Sequence Diagram**

```mermaid
sequenceDiagram
    participant Python
    participant Module as server.py
    participant dotenv
    participant FastMCP
    participant APIClient as MinimaxAPIClient
    
    Python->>Module: Import module
    Module->>dotenv: load_dotenv()
    dotenv-->>Module: Environment loaded
    
    Module->>Module: Read MINIMAX_API_KEY
    Module->>Module: Read MINIMAX_API_HOST
    Module->>Module: Read FASTMCP_LOG_LEVEL
    
    alt Missing api_key
        Module->>Module: raise ValueError
    end
    
    alt Missing api_host
        Module->>Module: raise ValueError
    end
    
    Module->>FastMCP: FastMCP("Minimax", log_level)
    FastMCP-->>Module: mcp instance
    
    Module->>APIClient: MinimaxAPIClient(api_key, api_host)
    APIClient-->>Module: api_client instance
    
    Module->>Module: Register @mcp.tool decorators
    
    Note over Module: Module ready for main()
```

The initialization flow is synchronous and blocking—if any validation fails, the module raises an exception before tools can be registered. This ensures the server never enters an inconsistent state.

When `main()` is called [server.py:172-175](), it delegates directly to `mcp.run()` [server.py:175](), which starts the FastMCP event loop and handles MCP protocol communication.

**Sources:** [minimax_mcp/server.py:27-38, 172-175]()

## Request-Response Lifecycle

**Tool Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant FastMCP as FastMCP Instance
    participant Tool as Tool Function
    participant Logic as Business Logic
    participant APIClient as MinimaxAPIClient
    participant API as Minimax API
    
    Client->>FastMCP: Tool invocation request
    FastMCP->>FastMCP: Deserialize parameters
    FastMCP->>Tool: Call tool function(params)
    
    Tool->>Tool: Validate inputs
    
    alt Validation fails
        Tool->>Tool: raise MinimaxRequestError
        Tool->>FastMCP: return TextContent(error)
        FastMCP->>Client: Error response
    end
    
    Tool->>Logic: Process inputs
    Logic-->>Tool: Processed data
    
    Tool->>APIClient: post(endpoint, json=payload)
    APIClient->>API: HTTP POST request
    
    alt API error
        API-->>APIClient: Error response
        APIClient->>APIClient: raise MinimaxAPIError
        APIClient-->>Tool: Exception
        Tool->>FastMCP: return TextContent(error)
        FastMCP->>Client: Error response
    end
    
    API-->>APIClient: Success response
    APIClient-->>Tool: response_data dict
    
    Tool->>Tool: Extract/serialize response
    Tool->>FastMCP: return TextContent(result)
    FastMCP->>Client: Success response
```

### Response Processing Patterns

The two tools implement different response processing strategies:

| Tool | API Endpoint | Response Processing | Return Format |
|------|-------------|---------------------|---------------|
| `web_search` | `/v1/coding_plan/search` | Full JSON serialization via `json.dumps()` [server.py:92-95]() | Complete API response as JSON string |
| `understand_image` | `/v1/coding_plan/vlm` | Content extraction via `response_data.get("content")` [server.py:154]() | Extracted text analysis only |

This difference reflects the distinct use cases: `web_search` clients need structured data for parsing, while `understand_image` clients need natural language text.

**Sources:** [minimax_mcp/server.py:76-101, 131-169]()

## Error Handling Architecture

**Exception Flow Diagram**

```mermaid
graph TB
    toolExecution["Tool Execution"]
    
    validationCheck{"Input Validation"}
    reqError["raise MinimaxRequestError"]
    
    apiCall["api_client.post()"]
    apiCheck{"API Success?"}
    apiError["raise MinimaxAPIError"]
    
    processing["Response Processing"]
    successReturn["return TextContent(result)"]
    
    catchBlock["except MinimaxAPIError"]
    errorReturn["return TextContent(error_msg)"]
    
    toolExecution --> validationCheck
    validationCheck -->|Invalid| reqError
    validationCheck -->|Valid| apiCall
    reqError --> catchBlock
    
    apiCall --> apiCheck
    apiCheck -->|Error| apiError
    apiCheck -->|Success| processing
    apiError --> catchBlock
    
    processing --> successReturn
    catchBlock --> errorReturn
```

### Exception Handling Strategy

Both tools implement try-except blocks that catch `MinimaxAPIError` exceptions [server.py:97-101, 165-169](). The error handling follows a consistent pattern:

1. **Early validation**: Check required parameters before API calls [server.py:80-81, 136-139]()
2. **Raise descriptive errors**: Use `MinimaxRequestError` for client-side validation failures
3. **Catch API errors**: Handle `MinimaxAPIError` from `api_client.post()`
4. **Convert to TextContent**: Always return `TextContent` objects, even for errors

This ensures the MCP protocol contract is maintained—tools never throw exceptions to clients, always returning serializable `TextContent` responses.

**Error Message Format:**
- Success: Tool-specific formatted data
- Request validation failure: `"<Field> is required"` [server.py:81, 137, 139]()
- API failure: `"Failed to perform <operation>: <error details>"` [server.py:100, 168]()
- Missing response data: `"No content returned from VLM API"` [server.py:157]()

**Sources:** [minimax_mcp/server.py:79-101, 135-169]()

## Shared State and Thread Safety

The server uses module-level singleton instances for `mcp` and `api_client` [server.py:37-38](). These are shared across all tool invocations.

**Shared State Diagram**

```mermaid
graph TB
    subgraph "Shared Instances"
        mcpSingleton["mcp: FastMCP<br/>(single instance)"]
        apiClientSingleton["api_client: MinimaxAPIClient<br/>(single instance)"]
    end
    
    subgraph "Tool Invocations"
        call1["web_search() call #1"]
        call2["web_search() call #2"]
        call3["understand_image() call #1"]
        call4["understand_image() call #2"]
    end
    
    call1 --> apiClientSingleton
    call2 --> apiClientSingleton
    call3 --> apiClientSingleton
    call4 --> apiClientSingleton
    
    mcpSingleton --> call1
    mcpSingleton --> call2
    mcpSingleton --> call3
    mcpSingleton --> call4
```

The `MinimaxAPIClient` internally uses `requests.Session` for connection pooling (see [API Client](#3.3)). While `Session` objects are not thread-safe by default, the MCP server architecture uses stdio transport, which processes requests sequentially in a single thread, eliminating concurrency concerns.

**Sources:** [minimax_mcp/server.py:37-38]()

## Dependency Injection Pattern

The server demonstrates implicit dependency injection through module-level initialization:

```
Environment Variables
    ↓
Module-level variables (api_key, api_host)
    ↓
MinimaxAPIClient instance
    ↓
Tool functions
    ↓
MCP client responses
```

This pattern simplifies tool implementation by eliminating the need to pass credentials through function parameters. Tools access the shared `api_client` directly [server.py:89, 151](), which encapsulates authentication and base URL configuration.

**Alternative approaches not used:**
- ❌ Passing `api_client` as tool parameter (would complicate MCP protocol)
- ❌ Creating new `MinimaxAPIClient` per request (would lose connection pooling)
- ✅ Module-level singleton with validated credentials

**Sources:** [minimax_mcp/server.py:27-38, 89, 151]()

---

