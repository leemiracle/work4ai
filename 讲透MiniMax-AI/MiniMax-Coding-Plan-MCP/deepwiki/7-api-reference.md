<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 7 API Reference · fetched 2026-12-14 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This page provides technical reference documentation for the internal APIs, classes, and data structures used within the `minimax-coding-plan-mcp` codebase. It covers the programmatic interfaces that developers working on the server implementation will interact with, including the API client, exception types, tool registration mechanisms, and response formats.

For detailed documentation of the exposed MCP tools (`web_search` and `understand_image`), see [Tools](#4). For utility function reference, see [Utility Functions](#7.1). For configuration constants, see [Constants and Configuration](#7.2).

---

## MinimaxAPIClient

The `MinimaxAPIClient` class is the core HTTP client that manages all communication with Minimax backend services. It handles authentication, session management, and error processing for API requests.

### Class Overview

**Class Diagram: MinimaxAPIClient Architecture**

```mermaid
classDiagram
    class MinimaxAPIClient {
        -str api_key
        -str api_host
        -Session session
        +__init__(api_key, api_host)
        +get(endpoint, **kwargs) Dict
        +post(endpoint, **kwargs) Dict
        -_make_request(method, endpoint, **kwargs) Dict
    }
    
    class Session {
        +headers
        +request(method, url, **kwargs)
    }
    
    class MinimaxAuthError {
        +message: str
    }
    
    class MinimaxRequestError {
        +message: str
    }
    
    MinimaxAPIClient --> Session : manages
    MinimaxAPIClient ..> MinimaxAuthError : raises
    MinimaxAPIClient ..> MinimaxRequestError : raises
```

**Sources:** [minimax_mcp/client.py:1-95]()

### Initialization

The client is initialized with API credentials and immediately configures a persistent session with authentication headers.

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | `str` | Bearer token for API authentication |
| `api_host` | `str` | Base URL for API endpoints (e.g., `https://api.minimax.io`) |

**Implementation Details:**

```python
# From minimax_mcp/client.py:10-23
self.session = requests.Session()
self.session.headers.update({
    'Authorization': f'Bearer {api_key}',
    'MM-API-Source': 'Minimax-MCP'
})
```

The `MM-API-Source` header identifies requests as originating from the MCP server for analytics and debugging purposes.

**Sources:** [minimax_mcp/client.py:10-23]()

### HTTP Methods

The client exposes convenience methods for HTTP operations:

| Method | Signature | Description |
|--------|-----------|-------------|
| `get()` | `get(endpoint: str, **kwargs) -> Dict[str, Any]` | Execute GET request |
| `post()` | `post(endpoint: str, **kwargs) -> Dict[str, Any]` | Execute POST request |

Both methods delegate to the internal `_make_request()` method, which implements the core request/response handling logic.

**Sources:** [minimax_mcp/client.py:89-95]()

### Request Processing Flow

**Diagram: API Request Lifecycle**

```mermaid
sequenceDiagram
    participant Tool as "Tool Function"
    participant Client as "MinimaxAPIClient"
    participant Session as "requests.Session"
    participant API as "Minimax API"
    
    Tool->>Client: post("/v1/coding_plan/search", json=payload)
    Client->>Client: _make_request("POST", endpoint, **kwargs)
    
    alt Has files parameter
        Client->>Session: Remove Content-Type header
    else No files
        Client->>Session: Set Content-Type: application/json
    end
    
    Client->>Session: request(method, url, **kwargs)
    Session->>API: HTTP POST with Bearer token
    
    alt Success (status_code=0)
        API-->>Session: JSON response
        Session-->>Client: response.json()
        Client-->>Tool: Dict[str, Any]
    else Auth Error (status_code=1004)
        API-->>Session: Error response
        Session-->>Client: response.json()
        Client->>Client: Raise MinimaxAuthError
        Client-->>Tool: Exception
    else Request Error (status_code=2038 or other)
        API-->>Session: Error response
        Session-->>Client: response.json()
        Client->>Client: Raise MinimaxRequestError
        Client-->>Tool: Exception
    end
```

**Sources:** [minimax_mcp/client.py:25-87]()

### Content-Type Handling

The client automatically manages the `Content-Type` header based on request payload type:

- **JSON requests:** Sets `Content-Type: application/json` [minimax_mcp/client.py:50]()
- **Multipart requests:** Removes the header, allowing `requests` to set appropriate boundary [minimax_mcp/client.py:52-54]()

**Sources:** [minimax_mcp/client.py:48-54]()

### Error Code Processing

The client inspects the `base_resp.status_code` field in API responses and maps specific error codes to appropriate exception types:

| Status Code | Exception Type | Description |
|-------------|----------------|-------------|
| `0` | None (success) | Request completed successfully |
| `1004` | `MinimaxAuthError` | Authentication failure - invalid API key or key/host mismatch |
| `2038` | `MinimaxRequestError` | Real-name verification required on platform |
| Other | `MinimaxRequestError` | Generic API error with status code and message |

All exceptions include the `Trace-Id` response header for debugging purposes.

**Sources:** [minimax_mcp/client.py:64-82]()

---

## Exception Hierarchy

The codebase defines a custom exception hierarchy for precise error handling across different failure modes.

**Diagram: Exception Type Hierarchy**

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    
    class MinimaxAPIError {
        +message: str
        +__init__(message)
    }
    
    class MinimaxAuthError {
        +message: str
        +__init__(message)
    }
    
    class MinimaxRequestError {
        +message: str
        +__init__(message)
    }
    
    Exception <|-- MinimaxAPIError
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
```

**Sources:** [minimax_mcp/server.py:24](), [minimax_mcp/client.py:5](), [minimax_mcp/utils.py:5]()

### Exception Types

| Exception | Parent | Usage Context | Raised By |
|-----------|--------|---------------|-----------|
| `MinimaxAPIError` | `Exception` | Base exception for all Minimax API errors | N/A (base class) |
| `MinimaxAuthError` | `MinimaxAPIError` | Authentication failures (status code 1004) | `MinimaxAPIClient._make_request()` |
| `MinimaxRequestError` | `MinimaxAPIError` | Request validation errors, API errors, I/O failures | `MinimaxAPIClient._make_request()`, tool functions, utility functions |

### Exception Handling Pattern

All tool functions implement consistent exception handling that converts errors to `TextContent` responses:

```python
# Pattern from minimax_mcp/server.py:97-101, 165-169
try:
    # ... tool logic ...
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to perform operation: {str(e)}"
    )
```

This ensures that all errors are returned to the MCP client as structured text rather than causing server crashes.

**Sources:** [minimax_mcp/server.py:97-101](), [minimax_mcp/server.py:165-169]()

---

## Tool Registration System

Tools are registered with the FastMCP framework using the `@mcp.tool()` decorator pattern. This declarative approach automatically handles MCP protocol serialization and routing.

**Diagram: Tool Registration and Invocation Flow**

```mermaid
graph TB
    subgraph "Server Initialization"
        ServerPy["minimax_mcp/server.py:37"]
        FastMCPInit["mcp = FastMCP('Minimax')"]
        APIClientInit["api_client = MinimaxAPIClient()"]
    end
    
    subgraph "Tool Definition Layer"
        WebSearchDef["@mcp.tool(description=...)"]
        WebSearchFunc["def web_search(query: str)"]
        
        ImageDef["@mcp.tool(description=...)"]
        ImageFunc["def understand_image(prompt, image_source)"]
    end
    
    subgraph "Tool Registry"
        ToolRegistry["FastMCP Tool Registry"]
        WebSearchEntry["web_search -> Callable"]
        ImageEntry["understand_image -> Callable"]
    end
    
    subgraph "Runtime Invocation"
        MCPClient["MCP Client Request"]
        Dispatcher["FastMCP Dispatcher"]
        ToolExec["Tool Function Execution"]
        ResponseSer["TextContent Serialization"]
    end
    
    ServerPy --> FastMCPInit
    ServerPy --> APIClientInit
    
    FastMCPInit --> WebSearchDef
    FastMCPInit --> ImageDef
    
    WebSearchDef --> WebSearchFunc
    ImageDef --> ImageFunc
    
    WebSearchFunc -.->|registers| ToolRegistry
    ImageFunc -.->|registers| ToolRegistry
    
    ToolRegistry --> WebSearchEntry
    ToolRegistry --> ImageEntry
    
    MCPClient --> Dispatcher
    Dispatcher --> ToolRegistry
    ToolRegistry --> ToolExec
    ToolExec --> ResponseSer
    ResponseSer --> MCPClient
```

**Sources:** [minimax_mcp/server.py:37-38](), [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

### Decorator Usage

The `@mcp.tool()` decorator accepts a `description` parameter that serves as the tool's schema documentation for MCP clients:

```python
# From minimax_mcp/server.py:40-75
@mcp.tool(
    description="""
    A web search API that works just like Google Search.
    
    Args:
        query (str): The search query...
    
    Returns:
        A JSON object containing the search results...
    """
)
def web_search(query: str) -> TextContent:
    # Implementation
```

The description field is critical - it's presented to LLM clients to guide tool selection and parameter construction.

**Sources:** [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

### Function Signatures

All tool functions must conform to this signature pattern:

| Component | Type | Purpose |
|-----------|------|---------|
| Parameters | Typed arguments | Input schema for the tool |
| Return type | `TextContent` | MCP-compatible response wrapper |

**Example:**
```python
def web_search(query: str) -> TextContent
def understand_image(prompt: str, image_source: str) -> TextContent
```

**Sources:** [minimax_mcp/server.py:76-78](), [minimax_mcp/server.py:131-134]()

---

## Response Data Structures

### TextContent

The `TextContent` type from `mcp.types` is the standard response wrapper for all tool functions. It encapsulates text responses in a structure compatible with the MCP protocol.

**Structure:**

| Field | Type | Value | Description |
|-------|------|-------|-------------|
| `type` | `str` | `"text"` | Indicates text content type |
| `text` | `str` | Variable | The actual response content |

**Usage Patterns:**

```python
# Success response with JSON data
return TextContent(
    type="text",
    text=json.dumps(response_data, ensure_ascii=False, indent=2)
)

# Success response with extracted text
return TextContent(
    type="text",
    text=content
)

# Error response
return TextContent(
    type="text",
    text=f"Failed to perform operation: {str(e)}"
)
```

**Sources:** [minimax_mcp/server.py:18](), [minimax_mcp/server.py:92-95](), [minimax_mcp/server.py:160-163]()

### API Response Formats

#### web_search Response

The `web_search` tool returns the raw API response as JSON-serialized text with the following structure:

```json
{
  "organic": [
    {
      "title": "string",
      "link": "string",
      "snippet": "string",
      "date": "string"
    }
  ],
  "related_searches": [
    {
      "query": "string"
    }
  ],
  "base_resp": {
    "status_code": 0,
    "status_msg": "string"
  }
}
```

**Sources:** [minimax_mcp/server.py:54-73]()

#### understand_image Response

The `understand_image` tool extracts the `content` field from the API response and returns it as plain text:

```python
# From minimax_mcp/server.py:154
content = response_data.get("content", "")
```

The tool does not expose the full API response structure - only the analyzed content text.

**Sources:** [minimax_mcp/server.py:151-163]()

---

## Internal API Patterns

### Request Payload Construction

All tools follow a consistent pattern for building API request payloads:

**web_search Payload:**
```python
# From minimax_mcp/server.py:84-86
payload = {
    "q": query
}
```

**understand_image Payload:**
```python
# From minimax_mcp/server.py:145-148
payload = {
    "prompt": prompt,
    "image_url": processed_image_url
}
```

Both payloads are passed to `api_client.post()` via the `json` parameter for automatic JSON serialization.

**Sources:** [minimax_mcp/server.py:84-86](), [minimax_mcp/server.py:145-148]()

### Validation Pattern

Tools perform client-side validation before making API calls:

```python
# From minimax_mcp/server.py:80-81, 136-139
if not query:
    raise MinimaxRequestError("Query is required")

if not prompt:
    raise MinimaxRequestError("Prompt is required")
if not image_source:
    raise MinimaxRequestError("Image source is required")
```

These validations prevent unnecessary API calls and provide immediate feedback for invalid inputs.

**Sources:** [minimax_mcp/server.py:80-81](), [minimax_mcp/server.py:136-139]()

---

## Module Initialization

### Environment Variable Loading

The server module uses `dotenv` to load environment variables at import time:

```python
# From minimax_mcp/server.py:27-30
load_dotenv()
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"
```

**Required Variables:**
- `MINIMAX_API_KEY` - API authentication token
- `MINIMAX_API_HOST` - Base URL for API endpoints

**Optional Variables:**
- `FASTMCP_LOG_LEVEL` - Log verbosity (default: `"WARNING"`)

For the complete list of constants, see [Constants and Configuration](#7.2).

**Sources:** [minimax_mcp/server.py:14-30]()

### Validation

The module performs startup validation to ensure required configuration is present:

```python
# From minimax_mcp/server.py:32-35
if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")
```

Missing configuration causes immediate startup failure with a clear error message.

**Sources:** [minimax_mcp/server.py:32-35]()

### Global Instances

The module creates singleton instances of the FastMCP server and API client:

```python
# From minimax_mcp/server.py:37-38
mcp = FastMCP("Minimax", log_level=fastmcp_log_level)
api_client = MinimaxAPIClient(api_key, api_host)
```

These instances are shared across all tool functions to maintain connection pooling and configuration consistency.

**Sources:** [minimax_mcp/server.py:37-38]()

---

## Entry Point

### main Function

The `main()` function serves as the entry point for server execution:

```python
# From minimax_mcp/server.py:172-175
def main():
    print("Starting Minimax MCP server")
    """Run the Minimax MCP server"""
    mcp.run()
```

This function is invoked by:
- Direct execution: `python -m minimax_mcp.server`
- Package entry point: `uvx minimax-coding-plan-mcp`
- Script execution: `if __name__ == "__main__"`

The `mcp.run()` call starts the FastMCP server's event loop, which handles MCP protocol communication over stdio or SSE transport.

**Sources:** [minimax_mcp/server.py:172-179]()

---

## Import Dependencies

### External Dependencies

| Module | Purpose | Usage |
|--------|---------|-------|
| `dotenv` | Environment variable loading | Load `.env` file at startup |
| `mcp.server.fastmcp` | FastMCP framework | Server instance and tool decorators |
| `mcp.types` | MCP protocol types | `TextContent` response wrapper |
| `requests` | HTTP client | Session management in `MinimaxAPIClient` |

### Internal Modules

| Module | Exports | Purpose |
|--------|---------|---------|
| `minimax_mcp.utils` | `process_image_url()` | Image format conversion (see [Utility Functions](#7.1)) |
| `minimax_mcp.const` | Constants | Environment variable names, configuration values (see [Constants and Configuration](#7.2)) |
| `minimax_mcp.exceptions` | Exception classes | Error type definitions |
| `minimax_mcp.client` | `MinimaxAPIClient` | API communication layer |

**Sources:** [minimax_mcp/server.py:14-25](), [minimax_mcp/client.py:3-5](), [minimax_mcp/utils.py:1-5]()

---

