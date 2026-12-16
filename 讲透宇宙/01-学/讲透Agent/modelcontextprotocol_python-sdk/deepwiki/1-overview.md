<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/shared.yml](.github/workflows/shared.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/extra.css](docs/extra.css)
- [docs/index.md](docs/index.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/docs/build_config.py](scripts/docs/build_config.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/test_examples.py](tests/test_examples.py)
- [uv.lock](uv.lock)

</details>



The MCP Python SDK is a Python implementation of the Model Context Protocol (MCP), providing both server and client components for building LLM-integrated applications. This document introduces the SDK's architecture, core components, and development model.

For details on getting started, see **[Installation & Dependencies](#1.1)**. For conceptual background on MCP primitives (resources, tools, prompts) and the protocol handshake, see **[Key Concepts & Architecture](#1.2)**.

## System Architecture

The SDK is organized into four major layers that work together to implement the MCP specification. It uses `anyio` for asynchronous I/O abstraction [pyproject.toml:122-123]().

```mermaid
graph TB
    subgraph "Server Layer"
        FastMCP["MCPServer / FastMCP<br/>src/mcp/server/fastmcp"]
        Server["Server<br/>src/mcp/server/lowlevel/server.py"]
        FastMCP -->|"delegates to"| Server
    end
    
    subgraph "Transport Layer"
        stdio["stdio<br/>src/mcp/server/stdio.py<br/>src/mcp/client/stdio.py"]
        SSE["sse<br/>src/mcp/server/sse.py<br/>src/mcp/client/sse.py"]
        StreamableHTTP["streamable_http<br/>src/mcp/server/streamable_http.py<br/>src/mcp/client/streamable_http.py"]
    end
    
    subgraph "Client Layer"
        ClientSession["ClientSession<br/>src/mcp/client/session.py"]
        OAuthProvider["OAuthClientProvider<br/>src/mcp/client/auth.py"]
        OAuthProvider --> ClientSession
    end
    
    subgraph "Protocol Foundation"
        mcp_types["mcp-types package<br/>src/mcp-types/mcp_types/"]
        BaseSession["BaseSession<br/>src/mcp/shared/session.py"]
        MCPModel["MCPModel<br/>Pydantic base classes"]
        
        mcp_types --> MCPModel
        mcp_types --> BaseSession
    end
    
    Server --> stdio
    Server --> SSE
    Server --> StreamableHTTP
    
    ClientSession --> stdio
    ClientSession --> SSE
    ClientSession --> StreamableHTTP
    
    BaseSession -.->|"used by"| Server
    BaseSession -.->|"used by"| ClientSession
    mcp_types -.->|"defines messages"| BaseSession
```

**Sources**: [README.md:31-36](), [pyproject.toml:125-139](), [src/mcp/server/lowlevel/server.py:1-36]()

## Core Components

### Server Implementations

The SDK provides two server APIs with different abstraction levels. `MCPServer` (formerly `FastMCP`) is the recommended high-level entry point [README.md:55-70]().

| Component | Module | Purpose | API Style |
|-----------|--------|---------|-----------|
| `MCPServer` / `FastMCP` | `src/mcp/server/fastmcp` | High-level decorator-based server | `@mcp.tool()`, `@mcp.resource()`, `@mcp.prompt()` |
| `Server` | `src/mcp/server/lowlevel/server.py` | Low-level handler-based server | Constructor parameters: `on_list_tools=...`, `on_call_tool=...` |

`MCPServer` automatically generates JSON schemas from Python type hints and docstrings [README.md:83-84](). The low-level `Server` requires explicit construction of result types like `CallToolResult` [tests/test_examples.py:18-28]().

```mermaid
graph LR
    subgraph "MCPServer (High-Level)"
        decorator["@mcp.tool()"]
        func["def add(a: int, b: int) -> int"]
        decorator --> func
    end
    
    subgraph "Server (Low-Level)"
        constructor["Server(on_call_tool=handler)"]
        handler["async def handler(ctx, params)<br/>returns CallToolResult"]
        constructor --> handler
    end
    
    subgraph "Internal Flow"
        func -->|"auto-wraps"| CallToolResult["CallToolResult"]
        handler -->|"returns"| CallToolResult
    end
```

**Sources**: [README.md:49-84](), [src/mcp/server/lowlevel/server.py:98-183]()

### Transport Abstraction

All transports expose a uniform interface, allowing application code to be transport-agnostic. The SDK supports `stdio` for local processes, `SSE` (Server-Sent Events), and the modern `StreamableHTTP` transport [README.md:35]().

**Recommended for production**: `StreamableHTTP` provides session management and resumability via event stores [pyproject.toml:130]().

**Sources**: [src/mcp/server/lowlevel/server.py:356-371](), [README.md:89-108]()

### Protocol & Type System

The protocol layer is built on JSON-RPC 2.0 with Pydantic models. In v2, core types are vendored in the `mcp-types` package to ensure standalone stability [pyproject.toml:125]().

```mermaid
graph TB
    subgraph "Protocol Messages"
        Request["Request<br/>discriminated by method"]
        Notification["Notification<br/>e.g. progress, logging"]
        Result["Result<br/>e.g. CallToolResult"]
    end
    
    subgraph "Client Operations"
        call_tool["client.call_tool()"]
        read_resource["client.read_resource()"]
    end
    
    subgraph "Validation"
        Pydantic["Pydantic v2<br/>Schema enforcement"]
    end
    
    call_tool --> Request
    read_resource --> Request
    Request --> Pydantic
    Pydantic --> Result
```

The SDK handles two protocol eras: the legacy `2025-11-25` and the modern `2026-07-28` specification [README.md:21]().

**Sources**: [pyproject.toml:125-126](), [tests/test_examples.py:12-28]()

## Development Workflow

The SDK leverages the `uv` package manager for fast, reproducible environments [pyproject.toml:34-41]().

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `uv` | Dependency management & execution | `pyproject.toml` |
| `mcp` CLI | Dev server & Claude integration | `src/mcp/cli.py` |
| `pytest` | Testing with coverage | `tests/` |

The `mcp dev` command launches the **MCP Inspector**, a web-based UI for testing tools and resources without writing a client [README.md:75-81]().

**Sources**: [pyproject.toml:31-32](), [README.md:43-47](), [.github/workflows/shared.yml:96-107]()

---

