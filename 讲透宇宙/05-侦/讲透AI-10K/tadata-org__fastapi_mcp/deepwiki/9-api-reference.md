<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 9 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/__init__.py](fastapi_mcp/__init__.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page provides a comprehensive reference for all public classes, methods, and types in the `fastapi-mcp` library. For detailed documentation on specific components, see:

- [FastApiMCP Class Reference](#9.1) - Complete documentation for the main `FastApiMCP` class
- [Configuration Types Reference](#9.2) - Documentation for `AuthConfig`, `OAuthMetadata`, and other configuration types
- [Utilities Reference](#9.3) - Documentation for utility functions and helper classes

## Public API Overview

The `fastapi-mcp` package exposes three primary public classes through its top-level module:

| Export | Type | Purpose |
|--------|------|---------|
| `FastApiMCP` | Class | Main integration class that creates an MCP server from a FastAPI application |
| `AuthConfig` | Pydantic Model | Configuration for OAuth 2.1 authentication in MCP connections |
| `OAuthMetadata` | Pydantic Model | OAuth 2.0 server metadata structure (RFC 8414) |

Sources: [fastapi_mcp/__init__.py:15-22]()

## API Architecture Diagram

```mermaid
graph TB
    subgraph "Public API (fastapi_mcp.__init__)"
        FastApiMCP["FastApiMCP<br/>Main Class"]
        AuthConfig["AuthConfig<br/>Pydantic Model"]
        OAuthMetadata["OAuthMetadata<br/>Pydantic Model"]
    end
    
    subgraph "Internal Types (fastapi_mcp.types)"
        HTTPRequestInfo["HTTPRequestInfo<br/>Request Context"]
        ClientRegistrationRequest["ClientRegistrationRequest"]
        ClientRegistrationResponse["ClientRegistrationResponse"]
    end
    
    subgraph "Transport Layer"
        FastApiHttpSessionManager["FastApiHttpSessionManager<br/>HTTP Transport"]
        FastApiSseTransport["FastApiSseTransport<br/>SSE Transport"]
    end
    
    subgraph "Core Methods"
        __init__["__init__()<br/>Initialize MCP server"]
        setup_server["setup_server()<br/>Convert OpenAPI to MCP"]
        mount_http["mount_http()<br/>Mount HTTP transport"]
        mount_sse["mount_sse()<br/>Mount SSE transport"]
        _execute_api_tool["_execute_api_tool()<br/>Execute tool calls"]
    end
    
    FastApiMCP --> __init__
    FastApiMCP --> setup_server
    FastApiMCP --> mount_http
    FastApiMCP --> mount_sse
    FastApiMCP --> _execute_api_tool
    
    __init__ -.uses.-> AuthConfig
    mount_http -.creates.-> FastApiHttpSessionManager
    mount_sse -.creates.-> FastApiSseTransport
    _execute_api_tool -.uses.-> HTTPRequestInfo
    
    AuthConfig --> OAuthMetadata
```

Sources: [fastapi_mcp/__init__.py:1-24](), [fastapi_mcp/server.py:22-125]()

## Core Classes

### FastApiMCP

The `FastApiMCP` class is the main entry point for creating an MCP server from a FastAPI application.

**Location**: [fastapi_mcp/server.py:22-657]()

**Key Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `fastapi` | `FastAPI` | The FastAPI application instance |
| `server` | `mcp.server.lowlevel.Server` | The underlying MCP protocol server |
| `tools` | `List[types.Tool]` | List of MCP tools generated from FastAPI endpoints |
| `operation_map` | `Dict[str, Dict[str, Any]]` | Mapping from tool names to OpenAPI operation details |

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize MCP server with configuration options | [fastapi_mcp/server.py:27-124]() |
| `setup_server()` | Convert OpenAPI schema to MCP tools and register handlers | [fastapi_mcp/server.py:126-186]() |
| `mount_http()` | Mount MCP server with HTTP transport | [fastapi_mcp/server.py:312-367]() |
| `mount_sse()` | Mount MCP server with SSE transport | [fastapi_mcp/server.py:368-424]() |
| `mount()` | (Deprecated) Legacy mount method | [fastapi_mcp/server.py:426-482]() |

Sources: [fastapi_mcp/server.py:22-657]()

### Configuration Types

#### AuthConfig

Pydantic model for configuring OAuth 2.1 authentication.

**Location**: [fastapi_mcp/types.py:172-367]()

**Key Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `version` | `Literal["2025-03-26"]` | `"2025-03-26"` | MCP spec version |
| `dependencies` | `Optional[Sequence[params.Depends]]` | `None` | FastAPI authentication dependencies |
| `issuer` | `Optional[str]` | `None` | OAuth issuer URL |
| `client_id` | `Optional[str]` | `None` | OAuth client ID |
| `client_secret` | `Optional[str]` | `None` | OAuth client secret |
| `setup_proxies` | `bool` | `False` | Auto-setup MCP-compliant OAuth proxies |
| `custom_oauth_metadata` | `Optional[OAuthMetadata]` | `None` | Custom OAuth metadata |

Sources: [fastapi_mcp/types.py:172-367]()

#### OAuthMetadata

RFC 8414-compliant OAuth 2.0 server metadata structure.

**Location**: [fastapi_mcp/types.py:31-167]()

**Key Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `issuer` | `StrHttpUrl` | Yes | Authorization server issuer identifier |
| `authorization_endpoint` | `Optional[StrHttpUrl]` | No | Authorization endpoint URL |
| `token_endpoint` | `StrHttpUrl` | Yes | Token endpoint URL |
| `scopes_supported` | `List[str]` | No | Supported OAuth scopes |
| `grant_types_supported` | `List[str]` | No | Supported grant types |
| `code_challenge_methods_supported` | `List[str]` | No | Supported PKCE methods |

Sources: [fastapi_mcp/types.py:31-167]()

#### HTTPRequestInfo

Internal type for capturing HTTP request context during MCP tool execution.

**Location**: [fastapi_mcp/types.py:22-28]()

**Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `method` | `str` | HTTP method (GET, POST, etc.) |
| `path` | `str` | Request path |
| `headers` | `Dict[str, str]` | Request headers |
| `cookies` | `Dict[str, str]` | Request cookies |
| `query_params` | `Dict[str, str]` | Query parameters |
| `body` | `Any` | Request body |

Sources: [fastapi_mcp/types.py:22-28]()

## Method Signatures

### FastApiMCP.__init__()

```mermaid
graph LR
    subgraph "Constructor Parameters"
        fastapi["fastapi: FastAPI<br/>(required)"]
        name["name: Optional[str]<br/>default: app.title"]
        description["description: Optional[str]<br/>default: app.description"]
        describe_all_responses["describe_all_responses: bool<br/>default: False"]
        describe_full_response_schema["describe_full_response_schema: bool<br/>default: False"]
        http_client["http_client: Optional[httpx.AsyncClient]<br/>default: None"]
        include_operations["include_operations: Optional[List[str]]<br/>default: None"]
        exclude_operations["exclude_operations: Optional[List[str]]<br/>default: None"]
        include_tags["include_tags: Optional[List[str]]<br/>default: None"]
        exclude_tags["exclude_tags: Optional[List[str]]<br/>default: None"]
        auth_config["auth_config: Optional[AuthConfig]<br/>default: None"]
        headers["headers: List[str]<br/>default: ['authorization']"]
    end
    
    subgraph "Initialization Process"
        validate["Validate parameters<br/>lines 88-93"]
        setup["Call setup_server()<br/>line 124"]
        create_http_client["Create httpx.AsyncClient<br/>with ASGITransport<br/>lines 115-119"]
    end
    
    fastapi --> validate
    include_operations --> validate
    exclude_operations --> validate
    include_tags --> validate
    exclude_tags --> validate
    
    validate --> create_http_client
    create_http_client --> setup
```

**Parameter Details**:

- **Filtering**: Only one of `include_operations`/`exclude_operations` can be specified, and only one of `include_tags`/`exclude_tags`
- **HTTP Client**: If not provided, creates an `httpx.AsyncClient` with `ASGITransport` pointing to the FastAPI app
- **Headers**: List of header names to forward from MCP requests to FastAPI endpoints (case-insensitive matching)

Sources: [fastapi_mcp/server.py:27-124]()

### FastApiMCP.setup_server()

Converts the FastAPI application's OpenAPI schema into MCP tools and registers protocol handlers.

**Flow**:

```mermaid
sequenceDiagram
    participant setup_server
    participant get_openapi
    participant convert_openapi_to_mcp_tools
    participant _filter_tools
    participant Server
    
    setup_server->>get_openapi: Extract OpenAPI schema<br/>from FastAPI routes
    get_openapi-->>setup_server: openapi_schema
    
    setup_server->>convert_openapi_to_mcp_tools: Convert to MCP tools
    convert_openapi_to_mcp_tools-->>setup_server: (tools, operation_map)
    
    setup_server->>_filter_tools: Apply include/exclude filters
    _filter_tools-->>setup_server: filtered_tools
    
    setup_server->>Server: Create mcp.server.lowlevel.Server
    setup_server->>Server: Register list_tools handler
    setup_server->>Server: Register call_tool handler
```

**Key Operations**:
1. Calls `get_openapi()` from FastAPI to extract the OpenAPI schema ([fastapi_mcp/server.py:127-133]())
2. Calls `convert_openapi_to_mcp_tools()` to generate MCP tools ([fastapi_mcp/server.py:135-139]())
3. Applies filtering based on operation IDs and tags ([fastapi_mcp/server.py:142]())
4. Creates and configures the `mcp.server.lowlevel.Server` ([fastapi_mcp/server.py:144-186]())

Sources: [fastapi_mcp/server.py:126-186]()

### FastApiMCP.mount_http()

Mounts the MCP server using HTTP transport (recommended).

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | Router to mount on (defaults to `self.fastapi`) |
| `mount_path` | `str` | `"/mcp"` | Path to mount the MCP endpoint |

**Implementation Details**:
- Creates a `FastApiHttpSessionManager` instance ([fastapi_mcp/server.py:351]())
- Registers a FastAPI route handling `GET`, `POST`, and `DELETE` methods ([fastapi_mcp/server.py:238-246]())
- Applies authentication dependencies if configured ([fastapi_mcp/server.py:352]())
- Calls `_setup_auth()` to configure OAuth proxies if needed ([fastapi_mcp/server.py:355]())

Sources: [fastapi_mcp/server.py:312-367]()

### FastApiMCP.mount_sse()

Mounts the MCP server using SSE transport (legacy).

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | Router to mount on (defaults to `self.fastapi`) |
| `mount_path` | `str` | `"/sse"` | Path to mount the SSE endpoints |

**Implementation Details**:
- Creates a `FastApiSseTransport` instance ([fastapi_mcp/server.py:410]())
- Registers two endpoints: `GET {mount_path}` for SSE connections and `POST {mount_path}/messages/` for posting messages ([fastapi_mcp/server.py:228-229]())
- Applies authentication dependencies if configured ([fastapi_mcp/server.py:411]())

Sources: [fastapi_mcp/server.py:368-424]()

## Tool Execution Flow

```mermaid
graph TB
    subgraph "MCP Client Request"
        client["Client calls tool"]
        call_tool_request["CallToolRequest<br/>name + arguments"]
    end
    
    subgraph "FastApiMCP.server handlers"
        handle_call_tool["handle_call_tool()<br/>lines 150-184"]
        extract_context["Extract HTTPRequestInfo<br/>from request_context<br/>lines 155-176"]
    end
    
    subgraph "_execute_api_tool()"
        lookup["Lookup operation<br/>in operation_map<br/>lines 501-504"]
        build_request["Build HTTP request<br/>path, query, headers, body<br/>lines 505-540"]
        forward_headers["Forward allowed headers<br/>from HTTPRequestInfo<br/>lines 534-538"]
        make_request["Call _request()<br/>with httpx.AsyncClient<br/>line 544"]
        format_response["Format as MCP TextContent<br/>lines 548-566"]
    end
    
    subgraph "_request()"
        http_method["Route by HTTP method<br/>lines 581-592"]
        asgi_transport["httpx with ASGITransport<br/>calls FastAPI directly"]
    end
    
    client --> call_tool_request
    call_tool_request --> handle_call_tool
    handle_call_tool --> extract_context
    extract_context --> lookup
    lookup --> build_request
    build_request --> forward_headers
    forward_headers --> make_request
    make_request --> http_method
    http_method --> asgi_transport
    asgi_transport --> format_response
    format_response --> client
```

**Key Implementation Details**:

1. **Context Extraction**: Headers and cookies from the original MCP request are extracted via `request_context` ([fastapi_mcp/server.py:155-176]())
2. **Operation Mapping**: Tool name is looked up in `operation_map` to get HTTP method, path, and parameters ([fastapi_mcp/server.py:501-507]())
3. **Parameter Processing**: Path, query, and header parameters are extracted from arguments ([fastapi_mcp/server.py:510-531]())
4. **Header Forwarding**: Only headers in the allowlist are forwarded ([fastapi_mcp/server.py:534-538]())
5. **ASGI Transport**: Uses `httpx.ASGITransport` to call FastAPI internally without network overhead ([fastapi_mcp/server.py:115-119]())

Sources: [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-593]()

## Transport Layer Classes

### FastApiHttpSessionManager

Wrapper around MCP's `StreamableHTTPSessionManager` for HTTP transport.

**Location**: [fastapi_mcp/transport/http.py:12-137]()

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize with MCP server and optional event store | [fastapi_mcp/transport/http.py:17-31]() |
| `_ensure_session_manager_started()` | Lazy initialization of session manager | [fastapi_mcp/transport/http.py:33-78]() |
| `handle_fastapi_request()` | Convert FastAPI Request to ASGI and handle via session manager | [fastapi_mcp/transport/http.py:80-126]() |
| `shutdown()` | Clean up session manager background task | [fastapi_mcp/transport/http.py:128-136]() |

**Architecture**:

```mermaid
graph LR
    subgraph "FastAPI Layer"
        request["FastAPI Request"]
        response["FastAPI Response"]
    end
    
    subgraph "FastApiHttpSessionManager"
        handle_request["handle_fastapi_request()<br/>line 80"]
        convert_request["Convert to ASGI<br/>scope/receive/send"]
        capture_response["Capture ASGI response<br/>via send_callback<br/>lines 101-109"]
    end
    
    subgraph "MCP SDK"
        session_manager["StreamableHTTPSessionManager<br/>line 52"]
        handle_mcp["handle_request()<br/>Process MCP protocol"]
    end
    
    request --> handle_request
    handle_request --> convert_request
    convert_request --> session_manager
    session_manager --> handle_mcp
    handle_mcp --> capture_response
    capture_response --> response
```

Sources: [fastapi_mcp/transport/http.py:12-137]()

## Type Validation and Models

All configuration types use Pydantic for validation:

```mermaid
graph TB
    subgraph "Base Type"
        BaseType["BaseType<br/>BaseModel with<br/>extra='ignore'<br/>lines 18-19"]
    end
    
    subgraph "Configuration Types"
        HTTPRequestInfo_node["HTTPRequestInfo<br/>Request context<br/>lines 22-28"]
        OAuthMetadata_node["OAuthMetadata<br/>RFC 8414 metadata<br/>lines 31-167"]
        AuthConfig_node["AuthConfig<br/>Auth configuration<br/>lines 172-367"]
        ClientRegistrationRequest_node["ClientRegistrationRequest<br/>RFC 7591 request<br/>lines 369-373"]
        ClientRegistrationResponse_node["ClientRegistrationResponse<br/>RFC 7591 response<br/>lines 376-385"]
    end
    
    BaseType --> HTTPRequestInfo_node
    BaseType --> OAuthMetadata_node
    BaseType --> AuthConfig_node
    BaseType --> ClientRegistrationRequest_node
    BaseType --> ClientRegistrationResponse_node
    
    AuthConfig_node -.references.-> OAuthMetadata_node
```

**Validation Features**:

- **AuthConfig**: Validates mutually exclusive options and required field combinations ([fastapi_mcp/types.py:354-366]())
- **OAuthMetadata**: Validates non-empty lists and required endpoints for grant types ([fastapi_mcp/types.py:115-133]())
- **Model Dump**: OAuthMetadata excludes unset and None fields by default ([fastapi_mcp/types.py:135-166]())

Sources: [fastapi_mcp/types.py:1-385]()

## Common Usage Patterns

### Basic Initialization

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)
mcp.mount_http()  # Mounts at /mcp
```

Sources: [fastapi_mcp/server.py:27-87](), [fastapi_mcp/server.py:312-367]()

### With Authentication

```python
from fastapi import FastAPI, Depends, HTTPException
from fastapi_mcp import FastApiMCP, AuthConfig

async def verify_token(token: str = Depends(oauth2_scheme)):
    if not valid_token(token):
        raise HTTPException(status_code=401)
    return token

app = FastAPI()
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        issuer="https://auth.example.com",
        dependencies=[Depends(verify_token)]
    )
)
mcp.mount_http()
```

Sources: [fastapi_mcp/types.py:172-210]()

### With Endpoint Filtering

```python
mcp = FastApiMCP(
    app,
    include_operations=["get_user", "list_users"],  # Only these operations
    # OR
    exclude_tags=["internal", "admin"]  # Exclude these tags
)
```

Sources: [fastapi_mcp/server.py:58-73](), [fastapi_mcp/server.py:594-656]()

### Custom HTTP Client

```python
import httpx

# Custom client with increased timeout
custom_client = httpx.AsyncClient(
    transport=httpx.ASGITransport(app=app),
    timeout=30.0
)

mcp = FastApiMCP(app, http_client=custom_client)
```

Sources: [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:115-119]()

---

