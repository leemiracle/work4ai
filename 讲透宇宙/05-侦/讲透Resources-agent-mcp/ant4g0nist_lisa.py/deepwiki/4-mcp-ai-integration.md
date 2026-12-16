<!-- source: DeepWiki mcp.deepwiki.com · repo ant4g0nist/lisa.py · page 4 MCP / AI Integration · fetched 2026-11-16 -->

# MCP / AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lldb_mcp.py](lldb_mcp.py)

</details>



## Purpose and Scope

The Model-Context Protocol (MCP) and AI integration layer in `lisa.py` bridges natural language AI assistants (such as Claude Desktop) with low-level LLDB debugging operations [README.md:1-13](). The subsystem consists of two primary components: an embedded JSON-RPC HTTP server running inside the LLDB process via `lisa.py`, and an external MCP bridge process (`lldb_mcp.py`) that translates MCP tool calls into JSON-RPC requests [README.md:7-12](). 

As a parent page, this section provides a high-level architectural overview of the AI integration pipeline. For deep technical details, refer to the respective child pages.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Claude["ClaudeDesktopClient"]
    end

    subgraph BridgeSpace["Bridge Process Space"]
        FastMCP["lldb_mcp.py:FastMCP"]
        Visitor["lldb_mcp.py:MCPVisitor"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Server["lisa.py:JSONRPCHandler"]
        Decorator["lisa.py:@jsonrpc"]
    end

    Claude -->|"MCP Tool Call"| FastMCP
    FastMCP -->|"HTTP POST /mcp"| Server
    Server -->|"Dispatch"| Decorator
    Visitor -.->|"AST Parse"| Server

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `README.md:1-13`, `lldb_mcp.py:1-57`

---

## 4.1 Embedded JSON-RPC Server

The embedded JSON-RPC server runs directly within the LLDB Python environment when started via the interactive command interface [README.md:85-90](). It listens on port `13338` and exposes a `/mcp` HTTP endpoint that handles incoming JSON-RPC 2.0 payloads [README.md:90](), [lldb_mcp.py:23-35](). Methods exposed to the bridge are registered using the `@jsonrpc` decorator, which marks functions for remote dispatch [lldb_mcp.py:65-67]().

For detailed information on command registration (`MCPCommand`), HTTP handling (`JSONRPCHandler`), and specific exposed debugger primitives, see [Embedded JSON-RPC Server](#4.1).

Sources: `README.md:80-91`, `lldb_mcp.py:20-56`

---

## 4.2 MCP Bridge and Code Generation

The MCP bridge process (`lldb_mcp.py`) acts as the intermediary between external MCP clients and the LLDB core [README.md:7-12](). It uses an AST-based visitor (`MCPVisitor`) to statically parse `lisa.py`, extracting type annotations and decorated function signatures to automatically generate wrapper definitions (`server_generated.py`) [lldb_mcp.py:58-160](). It also implements `make_jsonrpc_request` to dispatch network calls over HTTP [lldb_mcp.py:20-56]().

For details on the AST parsing visitor, `FastMCP` server configuration, and generation modes (`--generate-only`, `--install-plugin`), see [MCP Bridge and Code Generation](#4.2).

Sources: `lldb_mcp.py:1-169`

---

## 4.3 Generated Tool Surface and Data Models

To satisfy strict typing requirements for AI tool exposure, `server_generated.py` defines structured data models (`TypedDict` schemas like `FrameInfo`, `BreakpointInfo`, and `VariableInfo`) along with dynamic `@mcp.tool()` wrappers [lldb_mcp.py:130-160](). These models structure data returned by LLDB introspective commands so that LLMs can reliably parse state.

For a comprehensive catalog of the generated TypedDict models and tool wrappers, see [Generated Tool Surface and Data Models](#4.3).

Sources: `lldb_mcp.py:130-160`

---

```mermaid
graph LR
    subgraph Bridge["lldb_mcp.py"]
        Req["make_jsonrpc_request"]
    end

    subgraph LLDB["lisa.py"]
        Handler["JSONRPCHandler"]
        Func["@jsonrpc Method"]
    end

    Req -->|"HTTP POST localhost:13338"| Handler
    Handler -->|"Dispatch"| Func

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `README.md:7-12`, `lldb_mcp.py:20-35`

---

