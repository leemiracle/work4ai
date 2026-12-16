<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 2 MCP Server Layer · fetched 2026-11-16 -->

# MCP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)

</details>



## Purpose and Scope

The MCP Server Layer serves as the communication and orchestration boundary for `binary-ninja-headless-mcp`. At its core is `SimpleMcpServer`, defined in `binary_ninja_headless_mcp/server.py`, which implements a lightweight, dependency-minimized JSON-RPC protocol handler. It exposes Binary Ninja's reverse-engineering capabilities as structured tools to AI agents and CLI clients over standard I/O (`stdio`) or TCP sockets [binary_ninja_headless_mcp/server.py:1-33]().

This parent page provides a high-level overview of how the server manages transport mechanics, tool registries, and request routing. For complete technical details, refer to the child pages:
- [JSON-RPC Protocol and Transports](#2.1)
- [Tool Catalog and Definitions](#2.2)
- [Tool Handler Routing](#2.3)

---

## 2.1 JSON-RPC Protocol and Transports

The server handles incoming JSON-RPC messages by parsing standard requests such as `initialize`, `ping`, `shutdown`, `tools.list`, and `tools.call`. It supports dual transport mechanisms: synchronous stdio via `serve_stdio` and threaded TCP connections via `_ThreadingTcpServer` [binary_ninja_headless_mcp/server.py:25-32](). Special attention is paid to stdout isolation to ensure diagnostic logging does not corrupt the JSON-RPC wire format.

For full implementation details, pagination, filtering, error codes, and thread safety behavior, see [JSON-RPC Protocol and Transports](#2.1).

```mermaid
graph TD
    sub5["NaturalLanguageSpace: ClientRequest"] --> sub6["CodeEntitySpace: SimpleMcpServer"]
    sub6 --> sub7["CodeEntitySpace: _ThreadingTcpServer"]
    sub6 --> sub8["CodeEntitySpace: serve_stdio"]
    
    sub6[""SimpleMcpServer""] --> sub9[""JsonRpcError""]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Transport and Protocol Routing to Server Entities*

Sources: [binary_ninja_headless_mcp/server.py:17-33]()

---

## 2.2 Tool Catalog and Definitions

Tool declarations are decoupled from their execution logic. The system defines its capabilities via `TOOL_DEFINITIONS` imported from the catalog module [binary_ninja_headless_mcp/server.py:13](). This catalog covers 36 distinct feature groups, providing strict JSON schemas for every exposed operation, defining whether responses return structured content (`structuredContent`) or raw text strings, and ensuring schema consistency across the registry.

For a complete breakdown of the catalog structure, feature groups, and validation rules, see [Tool Catalog and Definitions](#2.2).

Sources: [binary_ninja_headless_mcp/server.py:13-14]()

---

## 2.3 Tool Handler Routing

Incoming `tools.call` requests are dispatched by `SimpleMcpServer` through an internal routing dictionary (`self._tool_handlers`) that maps tool names (e.g., `health.ping`, `binja.info`, `binary.functions`, `memory.read`) directly to corresponding backend wrapper methods [binary_ninja_headless_mcp/server.py:35-133](). The handler layer is responsible for argument validation, automatic `session_id` injection for stateful operations, and error trapping.

For detailed information on method mappings, argument coercion, and server-level unit tests, see [Tool Handler Routing](#2.3).

```mermaid
graph TD
    sub10["NaturalLanguageSpace: ToolExecution"] --> sub11["CodeEntitySpace: SimpleMcpServer"]
    sub11 --> sub12["CodeEntitySpace: _tool_handlers"]
    sub12 --> sub13["CodeEntitySpace: BinjaBackend"]
    
    sub12[""MappingRegistry""] --> sub14[""TOOL_DEFINITIONS""]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Tool Dispatch and Backend Mapping*

Sources: [binary_ninja_headless_mcp/server.py:35-133]()

---

