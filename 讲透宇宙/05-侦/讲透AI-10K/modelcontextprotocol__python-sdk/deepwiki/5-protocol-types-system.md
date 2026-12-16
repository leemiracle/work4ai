<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 5 Protocol & Types System · fetched 2026-11-19 -->

# Protocol & Types System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schema/2026-07-28.json](schema/2026-07-28.json)
- [schema/PINNED.json](schema/PINNED.json)
- [schema/README.md](schema/README.md)
- [scripts/gen_surface_types.py](scripts/gen_surface_types.py)
- [src/mcp-types/mcp_types/__init__.py](src/mcp-types/mcp_types/__init__.py)
- [src/mcp-types/mcp_types/_types.py](src/mcp-types/mcp_types/_types.py)
- [src/mcp-types/mcp_types/v2026_07_28/__init__.py](src/mcp-types/mcp_types/v2026_07_28/__init__.py)
- [src/mcp-types/pyproject.toml](src/mcp-types/pyproject.toml)
- [tests/types/test_methods.py](tests/types/test_methods.py)
- [tests/types/test_parity.py](tests/types/test_parity.py)
- [tests/types/test_version.py](tests/types/test_version.py)

</details>



This page documents the core MCP protocol types and message structures. These types form the foundation of all client-server communication in the Model Context Protocol, implementing JSON-RPC 2.0 with MCP-specific extensions. The SDK maintains a dual-layered type system: a version-agnostic "monolith" for application code and schema-exact "surface" packages for wire validation.

For implementation details of how these types are used in sessions, see [Request/Response Patterns](#5.2). For server-side usage, see [Low-Level Server API](#6). For client-side usage, see [Client Framework](#3).

---

## Core Type System

The MCP protocol types are defined across two primary packages: `mcp-types` (the core schema definitions) and the main SDK. The system is built on Pydantic v2, providing compile-time safety through generic type parameters and runtime validation.

### MCPModel Base Class

All protocol types inherit from `MCPModel`, which configures automatic camelCase serialization for the wire format while maintaining snake_case for Python attribute access:

```python
class MCPModel(BaseModel):
    """Base class for all MCP protocol types."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
```
[src/mcp-types/mcp_types/_types.py:45-49]()

### Protocol Eras & Versions

The SDK supports multiple protocol versions to ensure compatibility. These are categorized into two major eras:
- **Legacy (2024-11-05 to 2025-11-25)**: Uses the `initialize` handshake.
- **Modern (2026-07-28+)**: Uses the `server/discover` probe and enhanced metadata.

| Constant | Value | Description |
|----------|-------|-------------|
| `LATEST_PROTOCOL_VERSION` | `"2026-07-28"` | The most recent supported schema version. |
| `DEFAULT_NEGOTIATED_VERSION` | `"2025-03-26"` | Assumed version if none is specified by the client. |

[src/mcp-types/mcp_types/_types.py:26-34](), [src/mcp-types/mcp_types/version.py:4-10]()

### Type Hierarchy Association

The following diagram bridges the natural language protocol concepts to the specific Pydantic models used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        msg["Protocol Message"]
        req["Client Request"]
        res["Server Result"]
        notif["Notification"]
    end

    subgraph "Code Entity Space (mcp_types)"
        MCPModel["MCPModel<br/>(Base Class)"]
        Request["Request[Params, Method]<br/>(Generic Request)"]
        Result["Result<br/>(Base Result)"]
        Notification["Notification[Params, Method]"]
        
        JSONRPCMessage["JSONRPCMessage<br/>(Union Adapter)"]
    end

    msg --- JSONRPCMessage
    req --- Request
    res --- Result
    notif --- Notification
    
    Request --|> MCPModel
    Result --|> MCPModel
    Notification --|> MCPModel
```
Sources: [src/mcp-types/mcp_types/_types.py:45-184](), [src/mcp-types/mcp_types/jsonrpc.py:217-223]()

---

## JSON-RPC Message Layer

The protocol uses JSON-RPC 2.0 as its foundation. The `mcp-types` package handles the low-level envelope validation.

### JSON-RPC Message Types

```mermaid
graph TB
    JSONRPCMessage["JSONRPCMessage<br/>(Union Type)"]
    
    JSONRPCRequest["JSONRPCRequest<br/>jsonrpc: '2.0'<br/>id: RequestId<br/>method: str<br/>params?: dict"]
    JSONRPCNotification["JSONRPCNotification<br/>jsonrpc: '2.0'<br/>method: str<br/>params?: dict"]
    JSONRPCResponse["JSONRPCResponse<br/>jsonrpc: '2.0'<br/>id: RequestId<br/>result: dict"]
    JSONRPCError["JSONRPCError<br/>jsonrpc: '2.0'<br/>id: RequestId | None<br/>error: ErrorData"]
    
    ErrorData["ErrorData<br/>code: int<br/>message: str<br/>data?: Any"]
    
    JSONRPCMessage --> JSONRPCRequest
    JSONRPCMessage --> JSONRPCNotification
    JSONRPCMessage --> JSONRPCResponse
    JSONRPCMessage --> JSONRPCError
    
    JSONRPCError --> ErrorData
```
Sources: [src/mcp-types/mcp_types/jsonrpc.py:215-223]()

### Error Codes

Standard JSON-RPC 2.0 and MCP-specific error codes are defined as constants:

| Code | Constant | Description |
|------|----------|-------------|
| -32700 | `PARSE_ERROR` | Invalid JSON was received. |
| -32601 | `METHOD_NOT_FOUND` | The method does not exist. |
| -32002 | `UNSUPPORTED_PROTOCOL_VERSION` | Handshake failed due to version mismatch. |
| -32001 | `REQUEST_TIMEOUT` | The request timed out. |
| -32042 | `URL_ELICITATION_REQUIRED` | Input required via URL mode. |

[src/mcp-types/mcp_types/jsonrpc.py:203-214]()

---

## MCP Protocol Base Classes

MCP defines generic base classes to enable compile-time type checking across the request/response lifecycle.

### Parameters and Metadata

The protocol uses a reserved `_meta` field (mapped to `meta` in Python) for protocol-level concerns like progress tokens and versioning.

- **RequestParams**: Carries `meta` with `progress_token`. [src/mcp-types/mcp_types/_types.py:96-104]()
- **PaginatedRequestParams**: Adds a `cursor` for list operations. [src/mcp-types/mcp_types/_types.py:107-112]()
- **Result**: Base class for all results, carrying an optional `_meta` map. [src/mcp-types/mcp_types/_types.py:174-184]()

### Reserved Metadata Keys
In the 2026-07-28 version, specific keys in the `_meta` object are reserved for SDK management:
- `io.modelcontextprotocol/protocolVersion`: Matches transport headers.
- `io.modelcontextprotocol/clientInfo`: Identifies the client implementation.
- `io.modelcontextprotocol/serverInfo`: Identifies the server implementation.

[src/mcp-types/mcp_types/_types.py:53-78]()

---

## Content Types & Entities

### Content Block Union
Content in MCP is polymorphic, represented by the `ContentBlock` union. This allows tools and resources to return mixed media.

- `TextContent`: Plain text strings. [src/mcp-types/mcp_types/_types.py:1026-1033]()
- `ImageContent`: Base64 data with a MIME type. [src/mcp-types/mcp_types/_types.py:1036-1045]()
- `AudioContent`: Base64 audio data. [src/mcp-types/mcp_types/_types.py:1048-1057]()
- `EmbeddedResource`: A resource nested directly within a response. [src/mcp-types/mcp_types/_types.py:1060-1066]()

### Core Entities

```mermaid
graph LR
    subgraph "Server Entities"
        Tool["Tool<br/>(Callable logic)"]
        Resource["Resource<br/>(Static/Dynamic data)"]
        Prompt["Prompt<br/>(LLM Templates)"]
    end

    subgraph "Pydantic Models"
        ToolModel["mcp_types.Tool"]
        ResourceModel["mcp_types.Resource"]
        PromptModel["mcp_types.Prompt"]
    end

    Tool --- ToolModel
    Resource --- ResourceModel
    Prompt --- PromptModel
```
Sources: [src/mcp-types/mcp_types/_types.py:767-1302]()

- **Tool**: Includes `input_schema` (JSON Schema) and `output_schema`. [src/mcp-types/mcp_types/_types.py:1273-1302]()
- **Resource**: Identified by a `uri` and `mime_type`. [src/mcp-types/mcp_types/_types.py:767-817]()
- **Prompt**: Reusable templates with `arguments`. [src/mcp-types/mcp_types/_types.py:974-1007]()

---

## Detailed Protocol Aspects (Child Pages)

For more specific information, refer to the following child pages:

- [JSON-RPC Messages & Types](#5.1) — Detailed hierarchy of requests, notifications, and results.
- [Request/Response Patterns](#5.2) — ID correlation, response matching, and dispatchers.
- [Capabilities & Protocol Negotiation](#5.3) — The initialization handshake vs discovery probe.
- [Progress & Notifications](#5.4) — Out-of-band progress reporting and change notifications.
- [Multi-Round-Trip & Input Required](#5.5) — The `InputRequiredResult` and elicitation patterns.
- [Content Types & Structured Output](#5.6) — ContentBlock unions and JSON Schema generation.

---

