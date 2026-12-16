<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 6 MCP Protocol Implementation · fetched 2026-11-16 -->

# MCP Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/r2mcp.c](src/r2mcp.c)

</details>



## Purpose and Scope

This document describes the JSON-RPC 2.0-based Model Context Protocol (MCP) implementation in `r2mcp`. It covers the wire protocol format, message lifecycle, capability negotiation, method routing, and response formatting.

For details about individual tool implementations, see [Tool System](#4). For prompt system details, see [Prompt System](#5). For the event loop implementation, see [Event Loop and Message Processing](#3.2).

---

## JSON-RPC 2.0 Foundation

`r2mcp` implements MCP on top of JSON-RPC 2.0, using stdin/stdout as the transport layer. The protocol follows the JSON-RPC 2.0 specification with MCP-specific method names and structures.

### Protocol Version Constants

[src/r2mcp.c:11-17]()

```c
#define R2MCP_VERSION "1.7.2"
#define LATEST_PROTOCOL_VERSION "2025-06-18"
```

The MCP protocol version `2025-06-18` represents the specification date that `r2mcp` implements. This version string is communicated during the `initialize` handshake to ensure client-server compatibility.

Sources: [src/r2mcp.c:11-17]()

---

## Message Format Structures

### Request Format

All client requests follow the JSON-RPC 2.0 request structure. The server extracts the `id`, `method`, and `params` fields during processing.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be "2.0" |
| `id` | string/number | No | Request identifier (omit for notifications) |
| `method` | string | Yes | MCP method name |
| `params` | object | No | Method-specific parameters |

**Request Processing**: [src/r2mcp.c:417-439]() (in `process_mcp_message`)

The `process_mcp_message()` function extracts these fields using `r_json_get`. The `id` field can be either a string or integer, handled by checking the `RJson` type [src/r2mcp.c:432-439]().

### Response Format

**Success Response**: [src/jsonrpc.c:91-119]()

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": { ... }
}
```

**Error Response**: [src/jsonrpc.c:62-88]()

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32601,
    "message": "Method not found",
    "data": { "uri": "..." }
  }
}
```

Sources: [src/r2mcp.c:417-439](), [src/jsonrpc.c:62-119]()

---

## Communication Model

### stdin/stdout Transport

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant STDIN as "STDIN_FILENO"
    participant Buffer as "ReadBuffer"
    participant Loop as "r2mcp_eventloop()"
    participant Processor as "process_mcp_message()"
    participant STDOUT as "STDOUT_FILENO"

    Client->>STDIN: "Write JSON-RPC request"
    Loop->>STDIN: "read(STDIN_FILENO, chunk, 32KB)"
    STDIN-->>Loop: "bytes_read"
    Loop->>Buffer: "read_buffer_append(buffer, chunk, bytes_read)"
    Loop->>Buffer: "read_buffer_get_message(buffer)"
    Buffer-->>Loop: "Complete JSON message"
    Loop->>Processor: "process_mcp_message(ss, msg)"
    Processor->>STDOUT: "send_response(ss, response)"
    STDOUT->>Client: "Write JSON-RPC response + newline"
```

**Event Loop Implementation**: [src/r2mcp.c:472-515]()

The main event loop operates with these characteristics:

1. **I/O Setup**: [src/r2mcp.c:80-103]() - `set_nonblocking_io` configures the streams based on the platform.
2. **Chunk reading**: [src/r2mcp.c:482]() - Reads up to 32KB chunks using `READ_CHUNK_SIZE`.
3. **Message buffering**: [src/r2mcp.c:490]() - Accumulates bytes until complete JSON messages are extracted.
4. **Message extraction**: [src/r2mcp.c:494-499]() - Loops to process all complete messages in the buffer.

**Response Sending**: [src/r2mcp.c:396-410]()

The `send_response()` function writes responses with a newline appended if missing [src/r2mcp.c:404-406]() and performs a `fsync` for immediate delivery [src/r2mcp.c:407-409]().

Sources: [src/r2mcp.c:80-103](), [src/r2mcp.c:472-515](), [src/r2mcp.c:396-410]()

---

## Capability Negotiation

### Initialize Method

The `initialize` method is the first request sent by clients to negotiate capabilities and protocol version.

**Handler Implementation**: [src/r2mcp.c:232-263]()

```mermaid
graph TD
    Request["initialize request"] --> Extract["Extract client capabilities<br/>client_info"]
    Extract --> Build["Build serverInfo object"]
    Build --> ToolsCap["Add tools capability<br/>{listChanged: false}"]
    ToolsCap --> PromptsCap["Add prompts capability<br/>{listChanged: false}"]
    PromptsCap --> ResourcesCap["Add resources capability<br/>{} (empty)"]
    ResourcesCap --> SetFlag["Set ss->initialized = true"]
    SetFlag --> Response["Return initialized response"]
```

**Capability Storage**: [src/r2mcp.c:236-237]()

Client capabilities and info are stored in `ServerState` for future checks:
- `ss->client_capabilities` - Parsed from `params.capabilities`
- `ss->client_info` - Parsed from `params.clientInfo`

**Capability Verification**: [src/r2mcp.c:187-226]()

The server uses `check_capabilities` to ensure both client and server support the requested method prefix (e.g., `tools/`, `prompts/`).

Sources: [src/r2mcp.c:187-263]()

---

## Request Processing Lifecycle

```mermaid
graph TB
    Read["read() from STDIN"] --> Accumulate["ReadBuffer accumulates bytes"]
    Accumulate --> Extract["Extract complete JSON"]
    Extract --> Parse["r_json_parse()"]
    Parse --> ExtractFields["Extract id, method, params"]
    
    ExtractFields --> CheckMethod{"method present?"}
    CheckMethod -->|No| ErrorInvalid["Error -32600<br/>Invalid Request"]
    CheckMethod -->|Yes| CheckID{"id present?"}
    
    CheckID -->|No| Notification["Handle as notification<br/>No response"]
    CheckID -->|Yes| CheckInit{"Initialized?"}
    
    CheckInit -->|initialize| HandleInit["handle_initialize()"]
    CheckInit -->|Other| CapCheck["check_capabilities()"]
    
    CapCheck -->|Fail| ErrorCap["Error -32601<br/>Capability missing"]
    CapCheck -->|Pass| Route{"Route by method"}
    
    Route -->|"tools/list"| ListTools["handle_list_tools()"]
    Route -->|"tools/call"| CallTool["handle_call_tool()"]
    Route -->|"prompts/list"| ListPrompts["handle_list_prompts()"]
    Route -->|"prompts/get"| GetPrompt["handle_get_prompt()"]
    Route -->|"ping"| Ping["Return {}"]
    Route -->|Unknown| ErrorMethod["Error -32601<br/>Method not found"]
    
    HandleInit --> Success["jsonrpc_success_response()"]
    ListTools --> Success
    CallTool --> Success
    ListPrompts --> Success
    GetPrompt --> Success
    Ping --> Success
    
    Success --> Send["send_response()"]
    ErrorInvalid --> Send
    ErrorCap --> Send
    ErrorMethod --> Send
    
    Send --> Write["write() to STDOUT"]
```

**Method Routing**: [src/r2mcp.c:296-393]()

The `handle_mcp_request()` function implements method routing with:

1. **Capability Assertion**: [src/r2mcp.c:300-304]() - Calls `check_capabilities()` to validate protocol support.
2. **Method Dispatch**: [src/r2mcp.c:306-388]() - String comparison to route to appropriate handler.
3. **Response Generation**: [src/r2mcp.c:390-392]() - Handler returns a result string which is wrapped in `jsonrpc_success_response()`.

Sources: [src/r2mcp.c:296-393](), [src/r2mcp.c:413-469]()

---

## Supported Methods

### Method Registry

| Method | Handler Function | Purpose |
|--------|-----------------|---------|
| `initialize` | `handle_initialize()` | Capability negotiation |
| `ping` | Inline | Health check |
| `tools/list` | `handle_list_tools()` | List available tools |
| `tools/call` | `handle_call_tool()` | Execute a tool |
| `prompts/list` | `handle_list_prompts()` | List available prompts |
| `prompts/get` | `handle_get_prompt()` | Retrieve prompt template |
| `resources/list` | Inline | List resources (returns empty) |

**tools/call logic**: [src/r2mcp.c:315-377]()

The `tools/call` handler includes special logic for supervisor integration. If `ss->svc_baseurl` is set, the request is proxied to the supervisor service [src/r2mcp.c:324-374]().

Sources: [src/r2mcp.c:265-393]()

---

## Response Builders

The `jsonrpc.c` module provides standardized builders for responses.

### Tool Response Formats

- **Simple Text**: `jsonrpc_tooltext_response(text)` [src/jsonrpc.c:6-18]()
- **Paginated**: `jsonrpc_tooltext_response_paginated(text, has_more, next_cursor)` [src/jsonrpc.c:21-44]()
- **Line-Based**: `jsonrpc_tooltext_response_lines(text)` [src/jsonrpc.c:47-59]()

### Success and Error Builders

- **Success**: `jsonrpc_success_response(ss, result, id)` [src/jsonrpc.c:91-119]()
- **Error**: `jsonrpc_error_response(code, message, id, uri)` [src/jsonrpc.c:62-88]()

**Standardized Error Helpers**: [src/jsonrpc.c:122-139]()
- `jsonrpc_error_missing_param(param_name)`
- `jsonrpc_error_tool_not_allowed(tool_name)`
- `jsonrpc_error_file_required()`

Sources: [src/jsonrpc.c:6-139](), [src/jsonrpc.h:1-15]()

---

## Pagination Support

Methods like `tools/list` and `prompts/list` support cursor-based pagination.

- **tools/list**: [src/r2mcp.c:265-269]() - Uses a default page size of 32.
- **prompts/list**: [src/r2mcp.c:271-275]() - Uses a default page size of 32.

The response includes a `pagination` object if more results are available [src/jsonrpc.c:31-41]().

Sources: [src/r2mcp.c:265-275](), [src/jsonrpc.c:31-41]()

---

