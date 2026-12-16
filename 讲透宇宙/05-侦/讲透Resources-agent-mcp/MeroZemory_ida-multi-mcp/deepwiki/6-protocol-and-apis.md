<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 6 Protocol and APIs · fetched 2026-11-16 -->

# Protocol and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py](src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This section describes the protocol layer and API interfaces used by ida-multi-mcp. It covers the MCP (Model Context Protocol) implementation, transport mechanisms, JSON-RPC message formats, and how the protocol integrates with the multi-instance routing architecture.

For implementation details of specific components, see:
- MCP server implementation: [MCP Server](#6.1)
- HTTP endpoints and security: [HTTP Interface](#6.2)
- Schema generation from type hints: [Tool Schema Generation](#6.3)
- IDA-specific tool APIs: [IDA Tool APIs](#6.4)

## MCP Protocol Foundation

The Model Context Protocol (MCP) is a JSON-RPC 2.0 based protocol for communication between AI assistants and context providers. ida-multi-mcp implements MCP as both a server (aggregating IDA instances) and a client (forwarding requests to individual IDA instances).

### JSON-RPC 2.0 Base Layer

All MCP communication uses JSON-RPC 2.0 message format:

| Message Type | Required Fields | Optional Fields | Returns Response |
|-------------|----------------|-----------------|------------------|
| Request | `jsonrpc`, `method`, `id` | `params` | Yes |
| Notification | `jsonrpc`, `method` | `params` | No |
| Response | `jsonrpc`, `id` | `result` or `error` | N/A |

The `JsonRpcRegistry` class handles request dispatch, parameter validation, and error mapping:

```mermaid
graph TB
    Request["JSON-RPC Request<br/>{jsonrpc, method, params, id}"]
    Registry["JsonRpcRegistry<br/>.dispatch()"]
    Validation["Parameter Validation<br/>Type checking from hints"]
    Method["Registered Method<br/>func(**validated_params)"]
    Response["JSON-RPC Response<br/>{jsonrpc, result/error, id}"]
    
    Request --> Registry
    Registry --> Validation
    Validation --> Method
    Method --> Response
    
    Registry -.->|"Notification<br/>(no id)"| NoResponse["Returns None"]
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-186](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:199-373]()

### Protocol Versions

The MCP server supports multiple protocol versions based on transport:

| Transport | Protocol Version | Set At |
|-----------|-----------------|--------|
| stdio | Client's `protocolVersion` | [vendor/zeromcp/mcp.py:461]() |
| HTTP (streamable) | `2025-06-18` | [vendor/zeromcp/mcp.py:280]() |
| SSE | `2024-11-05` | [vendor/zeromcp/mcp.py:246]() |

The version is stored in thread-local storage `_protocol_version` and returned during initialization.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:317-319](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

## Transport Mechanisms

```mermaid
graph LR
    subgraph "MCP Clients"
        Claude["Claude Desktop<br/>Cursor, VS Code"]
    end
    
    subgraph "McpServer"
        StdioHandler["stdio()<br/>sys.stdin/stdout"]
        HttpServer["HTTP Server<br/>ThreadingHTTPServer"]
        RequestHandler["McpHttpRequestHandler"]
    end
    
    subgraph "Endpoints"
        McpPost["/mcp<br/>POST: Streamable HTTP"]
        SseGet["/sse<br/>GET: SSE connection"]
        SsePost["/sse?session=X<br/>POST: Send request"]
    end
    
    subgraph "Registry"
        JsonRpc["JsonRpcRegistry<br/>.dispatch()"]
    end
    
    Claude -->|"stdin/stdout<br/>newline-delimited"| StdioHandler
    Claude -->|"HTTP POST"| HttpServer
    
    HttpServer --> RequestHandler
    RequestHandler --> McpPost
    RequestHandler --> SseGet
    RequestHandler --> SsePost
    
    StdioHandler --> JsonRpc
    McpPost --> JsonRpc
    SsePost --> JsonRpc
    
    SseGet -.->|"Long-lived connection<br/>Sends responses"| Claude
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-449](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:155-186](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-233]()

### stdio Transport

Line-delimited JSON over stdin/stdout. Used by most MCP clients (Claude Desktop, Cursor).

- **Input:** Read from `sys.stdin.buffer`, max line size 10MB
- **Output:** Write to `sys.stdout.buffer` with `\n` delimiter
- **Security:** Size limit enforced at [vendor/zeromcp/mcp.py:432-437]()

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-449]()

### HTTP Streamable Transport

Single request-response over HTTP POST to `/mcp`:

- **Endpoint:** `POST /mcp` with `Content-Type: application/json`
- **Response:** Immediate JSON response with status 200 (success) or 202 (notification)
- **Security:** Host header validation, Content-Type enforcement, 10MB size limit

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:155-186](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300]()

### SSE (Server-Sent Events) Transport

Two-endpoint pattern for bidirectional communication:

1. **`GET /sse`:** Establishes long-lived SSE connection, sends session ID
2. **`POST /sse?session={id}`:** Client sends requests, responses come via SSE stream

The SSE connection sends periodic pings every 30 seconds to keep the connection alive.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-233](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:234-273]()

## Core MCP Methods

The `McpServer` class registers handlers for all standard MCP protocol methods:

```mermaid
graph TB
    subgraph "Initialization"
        Ping["ping<br/>Health check"]
        Initialize["initialize<br/>Handshake + capabilities"]
    end
    
    subgraph "Tools"
        ToolsList["tools/list<br/>Enumerate available tools"]
        ToolsCall["tools/call<br/>Execute a tool"]
    end
    
    subgraph "Resources"
        ResourcesList["resources/list<br/>Static resources"]
        ResourceTemplates["resources/templates/list<br/>Parameterized URIs"]
        ResourcesRead["resources/read<br/>Fetch resource content"]
    end
    
    subgraph "Prompts"
        PromptsList["prompts/list<br/>Available prompt templates"]
        PromptsGet["prompts/get<br/>Render prompt"]
    end
    
    subgraph "Notifications"
        NotifInit["notifications/initialized<br/>Client ready"]
        NotifCancel["notifications/cancelled<br/>Cancel request"]
    end
    
    Registry["JsonRpcRegistry<br/>.methods"]
    
    Ping --> Registry
    Initialize --> Registry
    ToolsList --> Registry
    ToolsCall --> Registry
    ResourcesList --> Registry
    ResourceTemplates --> Registry
    ResourcesRead --> Registry
    PromptsList --> Registry
    PromptsGet --> Registry
    NotifInit --> Registry
    NotifCancel --> Registry
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:322-333]()

### Method Details

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `ping` | None | `{}` | Health check, always succeeds |
| `initialize` | `protocolVersion`, `capabilities`, `clientInfo` | Server capabilities + info | Initial handshake |
| `tools/list` | None | `{tools: [ToolSchema]}` | List all available tools with schemas |
| `tools/call` | `name`, `arguments` | `{content, structuredContent, isError}` | Execute a tool by name |
| `resources/list` | None | `{resources: [Resource]}` | List static resources (no URI params) |
| `resources/templates/list` | None | `{resourceTemplates: [Template]}` | List URI templates with `{param}` |
| `resources/read` | `uri` | `{contents: [Content]}` | Read resource by URI |
| `prompts/list` | None | `{prompts: [PromptSchema]}` | List prompt templates |
| `prompts/get` | `name`, `arguments` | `{messages: [Message]}` | Render prompt with args |
| `notifications/initialized` | None | None (notification) | Client signals init complete |
| `notifications/cancelled` | `requestId`, `reason` | None (notification) | Cancel in-flight request |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:454-551]()

### Initialize Response Structure

The `initialize` method returns server capabilities:

```json
{
  "protocolVersion": "2025-06-18",
  "capabilities": {
    "tools": {"listChanged": false},
    "resources": {
      "subscribe": false,
      "listChanged": false
    },
    "prompts": {}
  },
  "serverInfo": {
    "name": "ida-multi-mcp",
    "version": "1.0.0"
  }
}
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

## Protocol Message Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "McpServer"
    participant Registry as "JsonRpcRegistry"
    participant Tools as "tools registry"
    
    Note over Client,Server: Initialization Phase
    Client->>Server: initialize(protocolVersion, capabilities, clientInfo)
    Server->>Client: {protocolVersion, capabilities, serverInfo}
    Client->>Server: notifications/initialized
    
    Note over Client,Server: Discovery Phase
    Client->>Server: tools/list
    Server->>Tools: Enumerate registered methods
    Tools-->>Server: [func1, func2, ...]
    Server->>Server: _generate_tool_schema() for each
    Server->>Client: {tools: [schema1, schema2, ...]}
    
    Note over Client,Server: Execution Phase
    Client->>Server: tools/call(name="decompile", args={addr: "0x401000"})
    Server->>Registry: dispatch({method: "decompile", params: {addr: "0x401000"}})
    Registry->>Registry: Validate params against type hints
    Registry->>Tools: decompile(addr="0x401000")
    Tools-->>Registry: {code: "int main() {...}"}
    Registry-->>Server: {result: {...}}
    Server->>Client: {content: [...], structuredContent: {...}}
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-540](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:115-186]()

## Extension Mechanism

The MCP server supports optional tool groups via the `?ext=` query parameter:

### Extension Registration

Extensions are registered during server initialization:

```python
McpServer(
    name="ida-multi-mcp",
    extensions={
        "dbg": {"step", "continue", "breakpoint"},  # Debugging tools
        "experimental": {"ai_analyze", "pattern_search"}
    }
)
```

### Extension Activation

Query parameter: `POST /mcp?ext=dbg,experimental`

The extension set is stored in thread-local storage and checked during `tools/list` and `tools/call`:

```mermaid
graph TB
    Request["HTTP Request<br/>?ext=dbg,experimental"]
    Parse["_parse_extensions()<br/>Returns set{'dbg', 'experimental'}"]
    ThreadLocal["Thread-local storage<br/>_enabled_extensions.data"]
    ToolsList["_mcp_tools_list()"]
    Filter["Skip tools not in enabled extensions"]
    
    Request --> Parse
    Parse --> ThreadLocal
    ThreadLocal --> ToolsList
    ToolsList --> Filter
    
    Filter -->|"Tool in extension"| Include["Include in response"]
    Filter -->|"Tool not enabled"| Skip["Skip tool"]
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:276-277](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-486]()

## Instance Routing Integration

ida-multi-mcp extends the MCP protocol by injecting an `instance_id` parameter into all tool schemas. This enables routing requests to specific IDA instances.

### Schema Injection

The `IdaMultiMcpServer` wraps the base MCP server and modifies tool schemas during `tools/list`:

```mermaid
graph LR
    Client["MCP Client"]
    MultiServer["IdaMultiMcpServer"]
    IDA1["IDA Instance 1<br/>McpServer"]
    IDA2["IDA Instance 2<br/>McpServer"]
    
    Client -->|"tools/list"| MultiServer
    MultiServer -->|"GET /mcp<br/>{method: 'tools/list'}"| IDA1
    MultiServer -->|"GET /mcp<br/>{method: 'tools/list'}"| IDA2
    
    IDA1 -->|"Original schema<br/>{name: 'decompile', params: [addr]}"| MultiServer
    IDA2 -->|"Original schema"| MultiServer
    
    MultiServer -->|"Modified schema<br/>{name: 'decompile', params: [instance_id, addr]}"| Client
```

The modified schema adds `instance_id` as a required first parameter with an enum of available instance IDs.

### Request Routing

During `tools/call`, the server extracts `instance_id` and routes to the appropriate IDA instance:

```mermaid
graph TB
    ToolCall["tools/call<br/>{name: 'decompile', args: {instance_id: 'k7m2', addr: '0x401000'}}"]
    Extract["Extract instance_id"]
    Router["InstanceRouter.route_request()"]
    Registry["InstanceRegistry.get_instance('k7m2')"]
    HTTP["POST http://127.0.0.1:49152/mcp<br/>{method: 'tools/call', params: {name: 'decompile', args: {addr: '0x401000'}}}"]
    
    ToolCall --> Extract
    Extract --> Router
    Router --> Registry
    Registry --> HTTP
    
    HTTP -.->|"instance_id removed"| Note["Original args forwarded<br/>without instance_id"]
```

The `instance_id` parameter is removed before forwarding to preserve compatibility with the underlying ida-pro-mcp implementation.

**Sources:** This routing mechanism is implemented in the IdaMultiMcpServer class (documented in [MCP Server](#6.1))

## Security Model

The HTTP interface implements multiple security layers:

### Host Header Validation

All endpoints validate the `Host` header to prevent DNS rebinding attacks:

```python
def _check_host_header(self) -> bool:
    host_header = self.headers.get("Host", "")
    hostname = host_header.split(":")[0] if host_header else ""
    if hostname not in ("127.0.0.1", "localhost", "::1", ""):
        self.send_error(403, "Forbidden: invalid Host header")
        return False
    return True
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:124-132]()

### CORS Policy

CORS is restricted to localhost origins by default via `cors_localhost()`:

```python
def cors_localhost(self, origin: str) -> bool:
    """Allow CORS requests from localhost on ANY port."""
    return urlparse(origin).hostname in ("localhost", "127.0.0.1", "::1")
```

The policy can be customized by setting `McpServer.cors_allowed_origins` to:
- `None` - No CORS allowed
- Callable - Custom validation function
- List of origins - Explicit allowlist
- `"*"` - Allow all (not recommended)

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:450-452](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:83-109]()

### Content-Type Enforcement

The `/mcp` endpoint requires `Content-Type: application/json` to force CORS preflight:

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:134-140](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:182-184]()

### Request Size Limits

| Transport | Limit | Enforced At |
|-----------|-------|-------------|
| HTTP POST | 10MB | [vendor/zeromcp/mcp.py:171-175]() |
| stdio | 10MB per line | [vendor/zeromcp/mcp.py:424](), [vendor/zeromcp/mcp.py:434-436]() |
| SSE connections | Max 10 concurrent | [vendor/zeromcp/mcp.py:196](), [vendor/zeromcp/mcp.py:202-206]() |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:307]()

### Private Network Access

Private Network Access (PNA) headers are only sent for localhost CORS origins:

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:104-107]()

## Error Handling

### JSON-RPC Error Codes

| Code | Meaning | Usage |
|------|---------|-------|
| -32700 | Parse error | Invalid JSON |
| -32600 | Invalid Request | Missing required fields |
| -32601 | Method not found | Unknown method name |
| -32602 | Invalid params | Type mismatch or missing params |
| -32603 | Internal error | Unhandled exception |
| -32000 | MCP Tool Error | `McpToolError` exception |
| -32800 | Request cancelled | `RequestCancelledError` |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:77-93](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:21-29]()

### Exception Mapping

The `McpRpcRegistry` maps Python exceptions to JSON-RPC errors:

```python
def map_exception(self, e: Exception) -> JsonRpcError:
    if isinstance(e, McpToolError):
        return {
            "code": -32000,
            "message": e.args[0] or "MCP Tool Error",
        }
    return super().map_exception(e)  # Generic -32603
```

By default, exception details are redacted (only type name shown). Set `registry.redact_exceptions = False` for full tracebacks during development.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:21-29](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:188-197]()

## Request Cancellation

The protocol supports cancelling in-flight requests via `notifications/cancelled`:

```mermaid
graph TB
    Client["MCP Client"]
    Request["tools/call<br/>id: 42"]
    Registry["JsonRpcRegistry"]
    Thread["Worker Thread<br/>Executing tool"]
    Cancel["notifications/cancelled<br/>{requestId: 42}"]
    Event["threading.Event<br/>_pending_requests[42]"]
    
    Client -->|"1. Send request"| Request
    Request --> Registry
    Registry -->|"2. Register in pending"| Event
    Registry -->|"3. Execute"| Thread
    
    Client -->|"4. Cancel"| Cancel
    Cancel -->|"5. Set cancel event"| Event
    
    Thread -.->|"6. Check event"| Event
    Event -.->|"7. Raise RequestCancelledError"| Thread
```

Tools can check for cancellation using:

```python
from ida_multi_mcp.vendor.zeromcp.jsonrpc import get_current_cancel_event

def long_running_tool():
    event = get_current_cancel_event()
    for chunk in large_dataset:
        if event and event.is_set():
            raise RequestCancelledError("Cancelled by client")
        process(chunk)
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:14-54](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:506-540]()

---

