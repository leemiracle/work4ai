<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 3 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shared/__init__.py](examples/shared/__init__.py)
- [fastapi_mcp/openapi/convert.py](fastapi_mcp/openapi/convert.py)
- [fastapi_mcp/openapi/utils.py](fastapi_mcp/openapi/utils.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This document covers all configuration options available in `FastApiMCP` for controlling server behavior, endpoint filtering, response schemas, authentication, and HTTP client settings. Configuration is specified through constructor parameters when instantiating the `FastApiMCP` class.

For detailed authentication configuration, see [Authentication Configuration](#3.3). For HTTP client customization, see [HTTP Client Configuration](#3.4). For deployment-related configuration, see [Deployment Patterns](#4).

## Configuration Architecture

The `FastApiMCP` class constructor accepts configuration parameters that control tool generation, server behavior, and runtime execution. Configuration parameters are processed during initialization in the `__init__` method.

**FastApiMCP Constructor Configuration**

```mermaid
graph TD
    subgraph "FastApiMCP.__init__ Parameters"
        PARAM_FASTAPI["fastapi: FastAPI"]
        PARAM_NAME["name: Optional[str]"]
        PARAM_DESC["description: Optional[str]"]
        PARAM_RESPONSES["describe_all_responses: bool"]
        PARAM_SCHEMA["describe_full_response_schema: bool"]
        PARAM_HTTP["http_client: Optional[httpx.AsyncClient]"]
        PARAM_INC_OPS["include_operations: Optional[List[str]]"]
        PARAM_EXC_OPS["exclude_operations: Optional[List[str]]"]
        PARAM_INC_TAGS["include_tags: Optional[List[str]]"]
        PARAM_EXC_TAGS["exclude_tags: Optional[List[str]]"]
        PARAM_AUTH["auth_config: Optional[AuthConfig]"]
        PARAM_HEADERS["headers: List[str]"]
    end
    
    subgraph "Internal State (fastapi_mcp/server.py)"
        STATE_OPERATION_MAP["self.operation_map: Dict"]
        STATE_TOOLS["self.tools: List[types.Tool]"]
        STATE_SERVER["self.server: Server"]
        STATE_HTTP_CLIENT["self._http_client: httpx.AsyncClient"]
        STATE_FORWARD_HEADERS["self._forward_headers: Set[str]"]
    end
    
    subgraph "Processing Functions"
        FUNC_SETUP["self.setup_server()"]
        FUNC_CONVERT["convert_openapi_to_mcp_tools()"]
        FUNC_FILTER["self._filter_tools()"]
    end
    
    PARAM_FASTAPI --> FUNC_SETUP
    PARAM_NAME --> STATE_SERVER
    PARAM_DESC --> STATE_SERVER
    PARAM_RESPONSES --> FUNC_CONVERT
    PARAM_SCHEMA --> FUNC_CONVERT
    PARAM_HTTP --> STATE_HTTP_CLIENT
    PARAM_INC_OPS --> FUNC_FILTER
    PARAM_EXC_OPS --> FUNC_FILTER
    PARAM_INC_TAGS --> FUNC_FILTER
    PARAM_EXC_TAGS --> FUNC_FILTER
    PARAM_AUTH --> STATE_SERVER
    PARAM_HEADERS --> STATE_FORWARD_HEADERS
    
    FUNC_SETUP --> FUNC_CONVERT
    FUNC_CONVERT --> STATE_OPERATION_MAP
    FUNC_CONVERT --> FUNC_FILTER
    FUNC_FILTER --> STATE_TOOLS
```

Sources: [fastapi_mcp/server.py:27-124]()

## Basic Configuration Parameters

The `FastApiMCP` constructor accepts fundamental configuration parameters that control server identity and basic behavior.

### Server Identity Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fastapi` | `FastAPI` | Required | The FastAPI application instance to create MCP server from |
| `name` | `Optional[str]` | `app.title` | Name for the MCP server (defaults to FastAPI app title) |
| `description` | `Optional[str]` | `app.description` | Description for the MCP server (defaults to FastAPI app description) |

**Configuration Processing:**

When `name` or `description` are not provided, the values are pulled from the FastAPI application instance:

```python
self.name = name or self.fastapi.title or "FastAPI MCP"
self.description = description or self.fastapi.description
```

**Example Usage:**

```python
# Default configuration uses FastAPI app metadata
mcp_server = FastApiMCP(app)
assert mcp_server.name == app.title
assert mcp_server.description == app.description

# Custom configuration overrides defaults
mcp_server = FastApiMCP(
    app,
    name="Custom MCP Server",
    description="A custom MCP server for testing"
)
```

Sources: [fastapi_mcp/server.py:99-101](), [tests/test_configuration.py:7-20](), [tests/test_configuration.py:21-42]()

## Response Schema Configuration

Response schema configuration controls how detailed response information is included in MCP tool descriptions.

### Schema Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `describe_all_responses` | `bool` | `False` | Include all HTTP response codes (including errors) |
| `describe_full_response_schema` | `bool` | `False` | Include full JSON schema for response bodies |

```mermaid
graph LR
    subgraph "Response Configuration Impact"
        DEFAULT["Default Behavior<br/>describe_all_responses=False<br/>describe_full_response_schema=False"]
        ALL_RESPONSES["All Responses<br/>describe_all_responses=True<br/>describe_full_response_schema=False"]
        FULL_SCHEMA["Full Schema<br/>describe_all_responses=False<br/>describe_full_response_schema=True"]
        BOTH["Complete Documentation<br/>describe_all_responses=True<br/>describe_full_response_schema=True"]
    end
    
    subgraph "Tool Description Content"
        SUCCESS_ONLY["Success responses only<br/>**200** status codes<br/>Example responses"]
        ALL_STATUS["All status codes<br/>**200**, **422**, **404**, etc.<br/>Multiple example responses"]
        SCHEMA_DOCS["Response schemas<br/>**Output Schema:** sections<br/>JSON schema documentation"]
        COMPLETE_DOCS["Complete documentation<br/>All status codes + schemas<br/>Full response details"]
    end
    
    DEFAULT --> SUCCESS_ONLY
    ALL_RESPONSES --> ALL_STATUS
    FULL_SCHEMA --> SCHEMA_DOCS
    BOTH --> COMPLETE_DOCS
```

Sources: [tests/test_configuration.py:44-175]()

### Response Configuration Examples

The configuration affects tool descriptions generated by `convert_openapi_to_mcp_tools()` in `fastapi_mcp/openapi/convert.py` as follows:

- **Default**: Only successful responses (200, 201, etc.) with example responses
- **`describe_all_responses=True`**: Includes error responses (422, 404, etc.) with examples
- **`describe_full_response_schema=True`**: Adds JSON schema documentation for responses  
- **Both enabled**: Complete documentation with all responses and full schemas

The response information is appended to the tool description at lines [fastapi_mcp/openapi/convert.py:72-155](), using schema utilities from `fastapi_mcp/openapi/utils.py` to clean and generate examples.

Sources: [tests/test_configuration.py:177-344](), [fastapi_mcp/openapi/convert.py:17-34]()

## Endpoint Filtering Configuration

Filtering configuration controls which FastAPI endpoints are exposed as MCP tools using operation IDs and tags.

### Filtering Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `include_operations` | `List[str]` | Include only endpoints with these operation IDs |
| `exclude_operations` | `List[str]` | Exclude endpoints with these operation IDs |
| `include_tags` | `List[str]` | Include only endpoints with these tags |
| `exclude_tags` | `List[str]` | Exclude endpoints with these tags |

### Filtering Logic

```mermaid
flowchart TD
    START["FastAPI Routes"] --> CHECK_OPERATIONS{"Include/Exclude Operations"}
    CHECK_OPERATIONS -->|include_operations provided| INCLUDE_OPS["Filter to included operations"]
    CHECK_OPERATIONS -->|exclude_operations provided| EXCLUDE_OPS["Remove excluded operations"]
    CHECK_OPERATIONS -->|no operation filtering| CHECK_TAGS{"Include/Exclude Tags"}
    
    INCLUDE_OPS --> CHECK_TAGS
    EXCLUDE_OPS --> CHECK_TAGS
    
    CHECK_TAGS -->|include_tags provided| INCLUDE_TAGS["Filter to included tags"]
    CHECK_TAGS -->|exclude_tags provided| EXCLUDE_TAGS["Remove excluded tags"]
    CHECK_TAGS -->|no tag filtering| RESULT["Final Tool Set"]
    
    INCLUDE_TAGS --> RESULT
    EXCLUDE_TAGS --> RESULT
    
    RESULT --> TOOLS["FastApiMCP.tools"]
```

Sources: [tests/test_configuration.py:346-406]()

### Filtering Validation Rules

The configuration validates filtering parameters to prevent conflicting specifications:

- Cannot specify both `include_operations` and `exclude_operations`
- Cannot specify both `include_tags` and `exclude_tags`  
- Can combine operation filtering with tag filtering (e.g., `include_operations` + `include_tags`)

```python
# Valid combinations
FastApiMCP(app, include_operations=["get_item"], include_tags=["read"])
FastApiMCP(app, exclude_operations=["delete_item"], exclude_tags=["admin"])

# Invalid combinations - raise ValueError
FastApiMCP(app, include_operations=["get_item"], exclude_operations=["delete_item"])
FastApiMCP(app, include_tags=["read"], exclude_tags=["write"])
```

Sources: [tests/test_configuration.py:400-406]()

## HTTP Client Configuration

The `http_client` parameter allows customization of the HTTP client used for internal communication between the MCP server and FastAPI endpoints.

### HTTP Client Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `http_client` | `Optional[httpx.AsyncClient]` | `None` | Custom HTTP client for API calls. Must be an `httpx.AsyncClient` instance. |

**Default HTTP Client:**

If no custom client is provided, `FastApiMCP` creates a default `httpx.AsyncClient` with `ASGITransport` for efficient in-process communication:

```python
self._http_client = http_client or httpx.AsyncClient(
    transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False),
    base_url=self._base_url,
    timeout=10.0,
)
```

The default client uses `ASGITransport` to make direct ASGI calls to the FastAPI app without network overhead. The `base_url` is set to `"http://apiserver"` and the default timeout is `10.0` seconds.

**Custom HTTP Client Usage:**

You can provide a custom `httpx.AsyncClient` to:
- Customize timeouts
- Add retry logic
- Use different transport mechanisms
- Modify request/response behavior

```python
import httpx
from fastapi_mcp import FastApiMCP

# Custom client with longer timeout
custom_client = httpx.AsyncClient(
    timeout=30.0,
    limits=httpx.Limits(max_connections=100)
)

mcp = FastApiMCP(app, http_client=custom_client)
```

The custom HTTP client is used in `_execute_api_tool()` method at [fastapi_mcp/server.py:484-592]() to make requests to FastAPI endpoints.

Sources: [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:115-119](), [fastapi_mcp/server.py:484-592]()

## Headers Configuration

The `headers` parameter controls which HTTP headers are forwarded from incoming MCP requests to FastAPI endpoint invocations.

### Headers Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `headers` | `List[str]` | `["authorization"]` | List of HTTP header names to forward from MCP requests to tool invocations. Only headers in this allowlist are forwarded. |

**Header Forwarding Process:**

Header names are normalized to lowercase and stored in `self._forward_headers`:

```python
self._forward_headers = {h.lower() for h in headers}
```

During tool execution in `_execute_api_tool()`, headers from the incoming MCP request are checked against this allowlist:

```python
if http_request_info and http_request_info.headers:
    for name, value in http_request_info.headers.items():
        # case-insensitive check for allowed headers
        if name.lower() in self._forward_headers:
            headers[name] = value
```

**Example Usage:**

```python
# Forward authorization and custom headers
mcp = FastApiMCP(
    app,
    headers=["authorization", "x-api-key", "x-request-id"]
)
```

This enables FastAPI's authentication dependencies and middleware to receive the necessary headers from MCP clients.

Sources: [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:121](), [fastapi_mcp/server.py:533-538]()

## Configuration Edge Cases

The filtering system handles various edge cases robustly:

### Empty Configuration Handling

| Configuration | Behavior |
|---------------|----------|
| `include_operations=[]` | No tools generated (empty set) |
| `exclude_operations=[]` | All operations included |
| `include_tags=[]` | No tools generated (empty set) |
| `exclude_tags=[]` | All operations included |

### Missing Operation IDs

FastAPI automatically generates operation IDs for endpoints without explicit `operation_id` parameters. These auto-generated IDs (typically in format `{function_name}_{path}_{method}`) are visible in the OpenAPI schema and can be used in filtering configuration.

```python
# Endpoint without operation_id
@app.get("/no-op-id/")
async def no_op_id():
    return {"result": "success"}

# Auto-generated operation ID will be discoverable
mcp = FastApiMCP(app)
# Check mcp.tools to find the auto-generated operation ID
for tool in mcp.tools:
    print(tool.name)  # Will include the auto-generated ID
```

### Endpoints with No Tags

Endpoints without tags are handled correctly:
- `include_tags` will not include them (since they have no matching tags)
- `exclude_tags` will not exclude them (since they have no tags to match)

Sources: [tests/test_configuration.py:482-527](), [tests/test_configuration.py:408-481](), [tests/test_configuration.py:556-584]()

## Configuration Examples

### Minimal Configuration
```python
# Zero configuration - uses FastAPI app defaults
mcp = FastApiMCP(app)
```

### Complete Response Documentation
```python
# Full documentation with all responses and schemas
mcp = FastApiMCP(
    app,
    name="Comprehensive API Server",
    describe_all_responses=True,
    describe_full_response_schema=True
)
```

### Selective Endpoint Exposure
```python
# Only expose read operations with specific tags
mcp = FastApiMCP(
    app,
    include_operations=["get_item", "list_items"],
    include_tags=["public", "read-only"]
)
```

### Filtered Operations
```python
# Exclude admin and dangerous operations
mcp = FastApiMCP(
    app,
    exclude_operations=["delete_user", "reset_database"],
    exclude_tags=["admin", "dangerous"]
)
```

Sources: [tests/test_configuration.py:346-554]()

---

