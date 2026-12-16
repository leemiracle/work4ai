# Page: Overview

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

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-quality/SKILL.md](.claude/skills/test-quality/SKILL.md)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/shared.yml](.github/workflows/shared.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASE.md](RELEASE.md)
- [docs/extra.css](docs/extra.css)
- [examples/README.md](examples/README.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/docs/build_config.py](scripts/docs/build_config.py)
- [scripts/update_readme_snippets.py](scripts/update_readme_snippets.py)
- [uv.lock](uv.lock)

</details>



This page covers installing the MCP Python SDK, managing dependencies with the `uv` package manager, and understanding the core and optional dependency groups available. For information about setting up a development environment with testing and documentation tools, see [Development Environment Setup]().

## Python Version Requirements

The MCP Python SDK requires **Python 3.10 or higher**. The SDK is tested and supported on:

- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13
- Python 3.14

**Sources:** [pyproject.toml:6](), [pyproject.toml:20-25](), [pyproject.toml:63]()

## Installing the SDK

### Using uv (Recommended)

The MCP Python SDK uses **`uv`** as its package manager. This is a deliberate design choice for faster dependency resolution and more reliable builds.

To install the SDK:

```bash
uv add mcp
```

To run a server that uses MCP without installing it in your project:

```bash
uv run --with mcp server.py
```

To install with optional features:

```bash
# With CLI tools
uv add "mcp[cli]"

# With Rich terminal formatting
uv add "mcp[rich]"
```

**Sources:** [pyproject.toml:27-29](), [AGENTS.md:19-24]()

### Why uv?

The project leverages `uv` because:

1. **Deterministic builds**: `uv.lock` ensures exact dependency versions across all environments [uv.lock:1-41]().
2. **Faster resolution**: `uv` resolves dependencies significantly faster than legacy tools.
3. **Workspace support**: The SDK uses workspaces for example servers and snippets, managed via `members` in the manifest [uv.lock:9-28]().
4. **Tool Isolation**: Tools are run using `uv run --frozen` to prevent accidental lockfile updates [AGENTS.md:26-27]().

**Sources:** [pyproject.toml:34-36](), [uv.lock:1-41](), [AGENTS.md:19-31]()

## Dependency Architecture

The following diagram maps the high-level dependency categories to the specific libraries defined in `pyproject.toml`.

### Code Entity Mapping: Dependencies

```mermaid
graph TB
    subgraph "Core_SDK_Package"
        MCP["mcp (src/mcp)"]
        
        subgraph "Protocol_&_Validation"
            ANYIO["anyio>=4.9/4.10"]
            PYDANTIC["pydantic>=2.12.0"]
            MCP_TYPES["mcp-types (vendored)"]
            TYPE_EXT["typing-extensions>=4.13.0"]
            TYPE_INSP["typing-inspection>=0.4.1"]
            OPENTELEMETRY["opentelemetry-api>=1.28.0"]
        end
        
        subgraph "Transport_&_Runtime"
            HTTPX2["httpx2>=2.5.0"]
            STARLETTE["starlette>=0.27/0.48"]
            SSE_STARLETTE["sse-starlette>=3.0.0"]
            UVICORN["uvicorn>=0.31.1"]
            MULTIPART["python-multipart>=0.0.9"]
        end
        
        subgraph "Security_&_Schema"
            JSONSCHEMA["jsonschema>=4.20.0"]
            PYJWT["pyjwt[crypto]>=2.10.1"]
            PYDANTIC_SETTINGS["pydantic-settings>=2.5.2"]
        end
        
        subgraph "Platform_Specific"
            PYWIN32["pywin32>=311 (win32 only)"]
        end
        
        MCP --> ANYIO
        MCP --> PYDANTIC
        MCP --> MCP_TYPES
        MCP --> TYPE_EXT
        MCP --> TYPE_INSP
        MCP --> OPENTELEMETRY
        MCP --> HTTPX2
        MCP --> STARLETTE
        MCP --> SSE_STARLETTE
        MCP --> UVICORN
        MCP --> MULTIPART
        MCP --> JSONSCHEMA
        MCP --> PYJWT
        MCP --> PYDANTIC_SETTINGS
        MCP --> PYWIN32
    end
    
    subgraph "Optional_Feature_Groups"
        RICH_OPT["[rich] rich>=13.9.4"]
        CLI_OPT["[cli] typer>=0.16.0, python-dotenv>=1.0.0"]
    end
    
    MCP -.-> RICH_OPT
    MCP -.-> CLI_OPT
```

**Sources:** [pyproject.toml:27-29](), [pyproject.toml:122-139]()

## Core Dependencies

These dependencies are automatically managed via the `uv-dynamic-versioning` hooks and provide the foundation for the SDK:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `anyio` | >=4.9 / 4.10 | Async I/O abstraction layer (4.10 required for Python 3.14) [pyproject.toml:122-123]() |
| `pydantic` | >=2.12.0 | Type validation and protocol data modeling [pyproject.toml:126]() |
| `mcp-types` | `{{ version }}` | Vendored protocol schemas and types [pyproject.toml:125]() |
| `httpx2` | >=2.5.0 | Modern HTTP client for transport implementations [pyproject.toml:124]() |
| `starlette` | >=0.27 / 0.48 | ASGI framework for HTTP-based servers [pyproject.toml:127-128]() |
| `sse-starlette` | >=3.0.0 | Server-Sent Events implementation [pyproject.toml:130]() |
| `uvicorn` | >=0.31.1 | ASGI server runtime [pyproject.toml:132]() |
| `jsonschema` | >=4.20.0 | Validation for tool/prompt schemas [pyproject.toml:133]() |
| `pyjwt[crypto]` | >=2.10.1 | JWT verification for OAuth/Identity Assertion [pyproject.toml:135]() |
| `opentelemetry-api` | >=1.28.0 | Built-in tracing support [pyproject.toml:138]() |
| `pywin32` | >=311 | Windows process management (Windows only) [pyproject.toml:134]() |

**Sources:** [pyproject.toml:122-139]()

### Async Framework: anyio

The SDK uses **`anyio`** instead of `asyncio` directly. This allows the SDK to remain compatible with multiple backends. For Python 3.14, version `4.10` is enforced to avoid `SyntaxWarning` issues in `finally` blocks during stdio communication.

**Sources:** [pyproject.toml:119-123](), [AGENTS.md:55]()

## Optional Dependency Groups

### `[rich]` - Terminal Formatting
```bash
uv add "mcp[rich]"
```
Adds `rich>=13.9.4` for enhanced terminal output, logging, and progress reporting.
**Sources:** [pyproject.toml:28]()

### `[cli]` - Command-Line Interface
```bash
uv add "mcp[cli]"
```
Enables the `mcp` CLI tool, implemented using `typer>=0.16.0` and `python-dotenv>=1.0.0`. The entry point is mapped to `mcp.cli:app`.
**Sources:** [pyproject.toml:29](), [pyproject.toml:32]()

## Development & Documentation Dependencies

For contributors, dependencies are split into specialized groups to keep the environment lean.

### Code Entity Mapping: Development Toolchain

```mermaid
graph LR
    subgraph "Workspace_Management"
        UV["uv >= 0.9.5"]
        HATCH["hatchling == 1.29.0"]
    end
    
    subgraph "Dev_Group"
        PYRIGHT["pyright>=1.1.400"]
        RUFF["ruff>=0.8.5"]
        PYTEST["pytest>=8.4.0"]
        TRIO["trio>=0.26.2"]
    end
    
    subgraph "Docs_Group"
        ZENSICAL["zensical==0.0.50"]
        MKDOCS_STRINGS["mkdocstrings==1.0.4"]
        GRIFFE["griffelib==2.1.0"]
    end
    
    UV --> DEV_GROUP
    UV --> DOCS_GROUP
```

### Development Group (`dev`)
Includes `mcp[cli]` plus:
- **Linting**: `ruff` and `pyright` (strict mode) [pyproject.toml:62-64](), [pyproject.toml:151]().
- **Testing**: `pytest`, `trio`, and `coverage` (100% requirement) [pyproject.toml:63-72](), [AGENTS.md:84]().

### Documentation Group (`docs`)
Uses the **Zensical** toolchain (a Material for MkDocs successor) to build the site:
- `zensical==0.0.50` [pyproject.toml:89]()
- `mkdocstrings` for API reference generation [pyproject.toml:94-95]()

## uv Configuration Details

The SDK uses specific `tool.uv` settings to manage the workspace:
- **Build Isolation**: Uses `build-constraint-dependencies` to pin `hatchling` and `dunamai` for reproducible builds [pyproject.toml:42-54]().
- **Dynamic Versioning**: Versions are derived from Git tags using `uv-dynamic-versioning` [pyproject.toml:112-114]().
- **Monorepo Members**: The `uv.lock` file tracks 27 members including `mcp`, `mcp-types`, and various example servers/clients [uv.lock:9-28]().

**Sources:** [pyproject.toml:34-54](), [pyproject.toml:112-114](), [uv.lock:9-28]()

---

# Page: Key Concepts & Architecture

# Key Concepts & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [schema/2026-07-28.json](schema/2026-07-28.json)
- [schema/PINNED.json](schema/PINNED.json)
- [scripts/gen_surface_types.py](scripts/gen_surface_types.py)
- [src/mcp-types/mcp_types/__init__.py](src/mcp-types/mcp_types/__init__.py)
- [src/mcp-types/mcp_types/_types.py](src/mcp-types/mcp_types/_types.py)
- [src/mcp-types/mcp_types/v2026_07_28/__init__.py](src/mcp-types/mcp_types/v2026_07_28/__init__.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/types/test_methods.py](tests/types/test_methods.py)
- [tests/types/test_parity.py](tests/types/test_parity.py)

</details>



## Purpose and Scope

This page explains the fundamental architecture of the MCP Python SDK, showing how its layers—Client, Server, Protocol, and Transport—work together to implement the Model Context Protocol. It covers the core MCP primitives (Tools, Resources, Prompts), the session-based communication model, and how components interact through JSON-RPC messaging.

The SDK v2 introduces support for the **2026-07-28** protocol era, which features a modern single-exchange initialization path alongside the legacy handshake-driven path [README.md:21]().

**Sources:** [README.md:1-21](), [docs/migration.md:1-27]()

## Core Primitives

The MCP protocol defines three fundamental primitives that servers expose to clients:

### Tools

**Tools** are executable functions that LLMs can invoke to perform actions or computations. They accept structured input arguments and return structured or unstructured results.

```mermaid
graph LR
    LLM["LLM Client"] -->|"call_tool()"| ToolMgr["MCPServer Tool Registry"]
    ToolMgr -->|"validates input"| InputSchema["input_schema<br/>(Pydantic/JSON Schema)"]
    ToolMgr -->|"executes"| ToolFn["@mcp.tool function"]
    ToolFn -->|"returns"| Result["CallToolResult"]
    Result -->|"validates output"| OutputSchema["output_schema<br/>(Optional)"]
    OutputSchema -->|"response"| LLM
```

Tools are registered via the `@mcp.tool()` decorator in `MCPServer` [README.md:60-63](). Each tool has:
- `name`: Identifier for the tool.
- `input_schema`: JSON schema generated from Python type hints [README.md:83]().
- `output_schema`: Optional schema for structured output validation.
- `description`: Human-readable description derived from the function docstring.

**Sources:** [README.md:49-85](), [src/mcp/server/lowlevel/server.py:146-154](), [tests/test_examples.py:31-40]()

### Resources

**Resources** expose data to LLMs through URI-addressable endpoints. They are read-only data sources that provide context without side effects.

```mermaid
graph LR
    Client["Client"] -->|"read_resource()"| ResourceMgr["Resource Registry"]
    ResourceMgr -->|"matches URI"| Template["@mcp.resource<br/>URI pattern"]
    Template -->|"executes"| ReadFn["Resource Function"]
    ReadFn -->|"returns"| Content["TextResourceContents<br/>or BlobResourceContents"]
    Content -->|"ReadResourceResult"| Client
```

Resources can be static or templated (e.g., `greeting://{name}`) [README.md:66-70](). In v2, resource URIs are handled as `str` rather than `AnyUrl` for better compatibility [docs/migration.md:19]().

**Sources:** [README.md:66-70](), [src/mcp/server/lowlevel/server.py:156-170](), [docs/migration.md:19]()

### Prompts

**Prompts** are reusable message templates that help LLMs interact with the server effectively. They can accept arguments and return structured conversation messages.

**Sources:** [src/mcp/server/lowlevel/server.py:186-193](), [tests/client/test_client.py:103-107]()

## Architecture Overview

### System Components

The MCP Python SDK consists of four major layers:

**Title:** MCP Python SDK System Architecture

```mermaid
graph TB
    subgraph ServerStack["Server-Side Stack"]
        MCPServer["MCPServer (FastMCP)<br/>High-level Decorators"]
        LowLevelServer["Server<br/>src/mcp/server/lowlevel/server.py"]
        ServerRunner["ServerRunner<br/>src/mcp/server/runner.py"]
        Connection["Connection<br/>src/mcp/server/connection.py"]
        
        MCPServer --> LowLevelServer
        LowLevelServer --> ServerRunner
        ServerRunner --> Connection
    end
    
    subgraph TransportLayer["Transport Layer"]
        Stdio["stdio_server / stdio_client"]
        StreamableHTTP["StreamableHTTP ASGI App"]
        SSE["SSE Transport"]
    end
    
    subgraph ClientStack["Client-Side Stack"]
        Client["Client<br/>src/mcp/client/client.py"]
        ClientSession["ClientSession<br/>src/mcp/client/session.py"]
        OAuth["OAuthClientProvider"]
        
        Client --> ClientSession
        ClientSession --> OAuth
    end
    
    subgraph ProtocolFoundation["Protocol Foundation"]
        MCPTypes["mcp-types package"]
        JSONRPC["JSON-RPC 2.0 Dispatcher"]
        
        ServerRunner --> JSONRPC
        ClientSession --> JSONRPC
        JSONRPC --> MCPTypes
    end
    
    Connection <==> TransportLayer
    TransportLayer <==> Client
```

### Protocol Eras

The SDK supports two distinct protocol versions:
1.  **Legacy (2025-11-25 and earlier):** Uses a multi-step `initialize` handshake [src/mcp/server/connection.py:9-10]().
2.  **Modern (2026-07-28):** Features a "born ready" single-exchange path where capabilities are sent in the initial request metadata [src/mcp/server/connection.py:8-9]().

**Sources:** [src/mcp/server/connection.py:1-18](), [src/mcp/server/runner.py:49-54](), [docs/migration.md:43]()

## Server Architecture

### Class Hierarchy: MCPServer vs Server

The SDK provides two server APIs:

1.  **MCPServer (formerly FastMCP):** A high-level, decorator-based API. It automatically generates JSON schemas from Python type hints and docstrings [README.md:83]().
2.  **Server (Low-level):** A minimal class where handlers are registered via constructor keyword arguments (e.g., `on_list_tools`, `on_call_tool`) [src/mcp/server/lowlevel/server.py:128-200]().

### The Server Kernel

The `ServerRunner` acts as the per-connection kernel. It bridges the raw JSON-RPC dispatch layer and the typed handler layer [src/mcp/server/runner.py:1-12]().

- **`serve_dual_era_loop`**: A driver that allows a single server to support both legacy and modern protocol versions concurrently [src/mcp/server/lowlevel/server.py:66]().
- **`Connection`**: Stores per-client state, including negotiated `protocol_version`, `client_capabilities`, and an `exit_stack` for cleanup [src/mcp/server/connection.py:136-174]().

**Sources:** [src/mcp/server/lowlevel/server.py:1-35](), [src/mcp/server/runner.py:1-12](), [src/mcp/server/connection.py:136-195]()

## Client Architecture

### Client and ClientSession

- **`Client`**: The high-level entry point that manages transport lifecycle and initialization [src/mcp/client/client.py:41]().
- **`ClientSession`**: The core protocol handler for the client side. It handles request/response correlation and server-initiated notifications [src/mcp/client/session.py:101-140]().

### Initialization Handshake

The client defaults to `mode='auto'`, which attempts to discover server capabilities using the modern `server/discover` probe before falling back to the legacy `initialize` handshake if needed [docs/migration.md:21]().

**Sources:** [src/mcp/client/client.py:41](), [src/mcp/client/session.py:148-191](), [docs/migration.md:21]()

## Transport Layer

Transports abstract the underlying communication medium into `ReadStream` and `WriteStream` protocols [src/mcp/server/lowlevel/server.py:74]().

- **STDIO:** Uses `stdin` and `stdout` for local process communication. The SDK diverts `fd 0/1` to prevent child processes from corrupting the protocol stream [tests/server/test_stdio.py:174-182]().
- **Streamable HTTP:** The modern production transport supporting session management, resumability via `EventStore`, and reconnection [src/mcp/server/lowlevel/server.py:67-72]().
- **SSE:** A Server-Sent Events transport typically used for asymmetric web communication.

**Sources:** [src/mcp/server/stdio.py:26](), [src/mcp/server/streamable_http.py:67](), [tests/server/test_stdio.py:31-76]()

## Protocol & Type System

### mcp-types

Protocol types are defined in the `mcp-types` package, which is exact-pinned to the SDK version [docs/migration.md:69](). This package contains Pydantic models for every version of the MCP specification (e.g., `v2025_11_25`, `v2026_07_28`) [tests/types/test_methods.py:8-14]().

### Metadata Envelope (`_meta`)

In the 2026-07-28 protocol, every outbound request carries a `_meta` envelope. This is used for:
- **OpenTelemetry** trace propagation [src/mcp/server/lowlevel/server.py:57]().
- **Capability Negotiation** in the modern path [src/mcp/server/connection.py:150-156]().
- **Server Info** stamps on results [tests/test_examples.py:18-27]().

**Sources:** [src/mcp/server/runner.py:99-107](), [src/mcp/server/connection.py:150-161](), [docs/migration.md:68-72]()

---

# Page: FastMCP / MCPServer Framework

# FastMCP / MCPServer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [examples/servers/everything-server/mcp_everything_server/server.py](examples/servers/everything-server/mcp_everything_server/server.py)
- [src/mcp/server/context.py](src/mcp/server/context.py)
- [src/mcp/server/mcpserver/context.py](src/mcp/server/mcpserver/context.py)
- [src/mcp/server/mcpserver/server.py](src/mcp/server/mcpserver/server.py)
- [src/mcp/shared/message.py](src/mcp/shared/message.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/issues/test_176_progress_token.py](tests/issues/test_176_progress_token.py)
- [tests/server/mcpserver/test_server.py](tests/server/mcpserver/test_server.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



## Purpose and Scope

The `MCPServer` (formerly `FastMCP`) framework is a high-level, decorator-based API designed for building Model Context Protocol servers with minimal boilerplate. It abstracts the complexities of the low-level protocol, providing automatic JSON schema generation from Python type hints, context injection for server capabilities (like logging and progress), and integrated lifespan management.

This page provides a high-level overview of the framework. For detailed implementation guides, refer to the child pages:
- [Creating a FastMCP Server](#2.1) — Server instantiation, identity, and transports.
- [Tool System](#2.2) — Defining tools with `@mcp.tool()`.
- [Resources & Prompts](#2.3) — Exposing data via URIs and prompt templates.
- [Function Metadata & Schema Generation](#2.4) — How type hints become JSON schemas.
- [Context Injection & Lifespan Management](#2.5) — Logging, progress, and shared resources.
- [Extensions, Apps & Middleware](#2.6) — Bundling behavior and UI extensions.
- [Subscriptions & Caching](#2.7) — Real-time notifications and result freshness.

Sources: [src/mcp/server/mcpserver/server.py:1-41](), [README.md:49-85]()

---

## Architecture Overview

The framework acts as an ergonomic wrapper around the low-level `Server` class. It uses a series of "Managers" to track registered tools, resources, and prompts, and automatically maps incoming JSON-RPC requests to the appropriate decorated Python functions.

### Code Entity Relationship

```mermaid
graph TB
    subgraph "MCPServer Layer"
        MCPS["MCPServer Instance"]
        TM["ToolManager"]
        RM["ResourceManager"]
        PM["PromptManager"]
        CTX["Context Object"]
        
        MCPS --> TM
        MCPS --> RM
        MCPS --> PM
    end
    
    subgraph "Low-Level Protocol Layer"
        LLS["Server (lowlevel)"]
        TRANS["Transport (stdio/SSE/HTTP)"]
        
        MCPS -.->|delegates to| LLS
        LLS --> TRANS
    end
    
    subgraph "User Implementation"
        T_FN["@mcp.tool()"]
        R_FN["@mcp.resource()"]
        P_FN["@mcp.prompt()"]
    end
    
    T_FN -->|registered in| TM
    R_FN -->|registered in| RM
    P_FN -->|registered in| PM
    
    TM -.->|invokes| T_FN
    RM -.->|invokes| R_FN
    PM -.->|invokes| P_FN
    
    CTX -.->|injected into| T_FN
```

**Architecture Flow**: `MCPServer` initializes a low-level `Server` instance [src/mcp/server/mcpserver/server.py:160-184](). When a user decorates a function, the respective manager (`ToolManager`, `ResourceManager`, or `PromptManager`) stores the metadata [src/mcp/server/mcpserver/server.py:172-179](). At runtime, the `Server` receives requests and delegates them back to `MCPServer` handlers, which resolve the correct function and inject a `Context` object if requested [src/mcp/server/mcpserver/context.py:32-63]().

Sources: [src/mcp/server/mcpserver/server.py:159-250](), [src/mcp/server/mcpserver/tools.py:83-83](), [src/mcp/server/mcpserver/resources.py:80-80](), [src/mcp/server/mcpserver/prompts.py:75-75]()

---

## Core Components

### 1. Server Instantiation and Identity
The `MCPServer` class captures metadata like name, version, and icons, which are reported to the client during the initialization handshake.
- **Transports**: Supports `stdio_server` [src/mcp/server/mcpserver/server.py:88-88](), `SseServerTransport` [src/mcp/server/mcpserver/server.py:87-87](), and `StreamableHTTPSessionManager` [src/mcp/server/mcpserver/server.py:90-90]().
- **Settings**: Configuration is managed via the `Settings` class, which supports environment variables with the `MCP_` prefix [src/mcp/server/mcpserver/server.py:101-114]().

For details, see [Creating a FastMCP Server](#2.1).

Sources: [src/mcp/server/mcpserver/server.py:160-184](), [src/mcp/server/mcpserver/server.py:101-136]()

### 2. The Tool System
Tools are defined using the `@mcp.tool()` decorator [src/mcp/server/mcpserver/server.py:534-554](). The framework automatically:
- Converts function docstrings into tool descriptions.
- Translates Python type hints (including Pydantic models) into JSON Schema [src/mcp/server/mcpserver/server.py:541-545]().
- Supports structured outputs via the `output_schema` parameter.

For details, see [Tool System](#2.2) and [Function Metadata & Schema Generation](#2.4).

Sources: [src/mcp/server/mcpserver/server.py:534-560](), [README.md:60-63]()

### 3. Resources and Prompts
- **Resources**: Expose data via URI templates (e.g., `greeting://{name}`) using the `@mcp.resource()` decorator [src/mcp/server/mcpserver/server.py:562-585]().
- **Prompts**: Create reusable templates for LLM interactions using `@mcp.prompt()` [src/mcp/server/mcpserver/server.py:587-606]().

For details, see [Resources & Prompts](#2.3).

Sources: [src/mcp/server/mcpserver/server.py:562-606](), [README.md:66-70]()

### 4. Context and Lifespan
- **Context**: Functions can request a `Context` object to perform logging, report progress, or read other resources [src/mcp/server/mcpserver/context.py:32-63]().
- **Lifespan**: Use the `lifespan` parameter to manage external connections that should persist across the server's life [src/mcp/server/mcpserver/server.py:147-156]().

For details, see [Context Injection & Lifespan Management](#2.5).

Sources: [src/mcp/server/mcpserver/context.py:113-121](), [src/mcp/server/mcpserver/server.py:181-181]()

---

## Natural Language to Code Mapping

This diagram maps common development tasks to the specific classes and methods in the framework.

```mermaid
graph LR
    subgraph "Development Goal"
        START["Start Server"]
        LOG["Log Messages"]
        PROGRESS["Report Progress"]
        SCHEMA["Define Inputs"]
        RESOURCES["Serve Files"]
    end

    subgraph "Code Entity"
        RUN["MCPServer.run()"]
        CTX_LOG["Context.info()"]
        CTX_PROG["Context.report_progress()"]
        HINTS["Python Type Hints"]
        RES_DEC["@mcp.resource()"]
    end

    START --> RUN
    LOG --> CTX_LOG
    PROGRESS --> CTX_PROG
    SCHEMA --> HINTS
    RESOURCES --> RES_DEC
```

**Mapping Logic**:
- Starting a server is handled by the `run()` method of `MCPServer` [src/mcp/server/mcpserver/server.py:465-474]().
- Observability (logging and progress) is provided by the `Context` object injected into handlers [src/mcp/server/mcpserver/context.py:113-121]().
- Argument definitions rely on standard Python type hints, which are processed into tool and resource schemas [README.md:83-84]().

Sources: [src/mcp/server/mcpserver/server.py:465-510](), [src/mcp/server/mcpserver/context.py:32-63](), [README.md:55-70]()

---

# Page: Creating a FastMCP Server

# Creating a FastMCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/everything-server/mcp_everything_server/server.py](examples/servers/everything-server/mcp_everything_server/server.py)
- [examples/servers/simple-prompt/mcp_simple_prompt/server.py](examples/servers/simple-prompt/mcp_simple_prompt/server.py)
- [examples/servers/simple-resource/mcp_simple_resource/server.py](examples/servers/simple-resource/mcp_simple_resource/server.py)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py)
- [examples/servers/simple-tool/mcp_simple_tool/server.py](examples/servers/simple-tool/mcp_simple_tool/server.py)
- [src/mcp/server/context.py](src/mcp/server/context.py)
- [src/mcp/server/mcpserver/context.py](src/mcp/server/mcpserver/context.py)
- [src/mcp/server/mcpserver/server.py](src/mcp/server/mcpserver/server.py)
- [src/mcp/shared/message.py](src/mcp/shared/message.py)
- [tests/issues/test_176_progress_token.py](tests/issues/test_176_progress_token.py)
- [tests/issues/test_88_random_error.py](tests/issues/test_88_random_error.py)
- [tests/server/mcpserver/test_server.py](tests/server/mcpserver/test_server.py)

</details>



This document explains how to instantiate an `MCPServer` (formerly known as `FastMCP`), configure its settings, and run it with different transport mechanisms. The `MCPServer` class provides a high-level, decorator-based API for implementing MCP servers with automatic schema generation, argument validation, and context injection.

## MCPServer Architecture

The `MCPServer` class provides an ergonomic interface that wraps the lower-level protocol `Server`. It manages components like tools, resources, and prompts through dedicated manager classes. The `MCPServer` acts as a facade, coordinating between the high-level developer API and the low-level JSON-RPC protocol implementation.

### Natural Language to Code Entity Mapping: Server Core
This diagram maps high-level server concepts to their specific implementations in the `mcpserver` module.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        S_ID["Server Identity"]
        S_CONF["Server Configuration"]
        S_LIFE["Resource Lifecycle"]
    end

    subgraph "Code Entity Space (mcp.server.mcpserver)"
        MCPS["MCPServer Class<br/>[server.py:159]"]
        SET["Settings Class<br/>[server.py:101]"]
        LIF["lifespan_wrapper<br/>[server.py:147]"]
    end

    S_ID -.-> MCPS
    S_CONF -.-> SET
    S_LIFE -.-> LIF
    
    MCPS --> SET
    MCPS -->|initializes| TM["ToolManager<br/>[tools.py:83]"]
    MCPS -->|initializes| RM["ResourceManager<br/>[resources.py:80]"]
    MCPS -->|initializes| PM["PromptManager<br/>[prompts.py:75]"]
```

**Sources**: [src/mcp/server/mcpserver/server.py:101-183](), [src/mcp/server/mcpserver/tools.py:83](), [src/mcp/server/mcpserver/resources.py:80](), [src/mcp/server/mcpserver/prompts.py:75]()

### Data Flow: Request Handling
The following diagram illustrates how a request flows from a transport through the low-level server into the high-level `MCPServer` managers.

```mermaid
graph LR
    subgraph "Transport Layer"
        STDIO["stdio_server<br/>[stdio.py:88]"]
        SSE["SseServerTransport<br/>[sse.py:87]"]
    end
    
    subgraph "Low-Level Protocol"
        LL_SERVER["Server Class<br/>[lowlevel/server.py:71]"]
        REQ_CTX["ServerRequestContext<br/>[context.py:24]"]
    end
    
    subgraph "MCPServer Layer"
        MCPS["MCPServer<br/>[server.py:159]"]
        H_CTX["Context<br/>[mcpserver/context.py:32]"]
    end
    
    STDIO --> LL_SERVER
    SSE --> LL_SERVER
    LL_SERVER --> REQ_CTX
    REQ_CTX --> H_CTX
    H_CTX --> MCPS
```

**Sources**: [src/mcp/server/mcpserver/server.py:159-183](), [src/mcp/server/context.py:24-42](), [src/mcp/server/mcpserver/context.py:32-63]()

## Creating an MCPServer Instance

The `MCPServer` constructor (formerly `FastMCP`) accepts configuration for server identity, component behavior, and environment settings. Note the rename from `FastMCP` to `MCPServer` in version 2.0.

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer(
    name="my-server",
    version="1.0.0",
    description="A server for data processing"
)
```

### Constructor Parameters

The `MCPServer` constructor [src/mcp/server/mcpserver/server.py:160-205]() configures the server's identity and core behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str \| None` | `None` | Internal name. If `None`, defaults to `"mcp-server"` [src/mcp/server/mcpserver/server.py:207](). |
| `title` | `str \| None` | `None` | Human-readable title for UI clients. |
| `description` | `str \| None` | `None` | Description of server capabilities. |
| `instructions` | `str \| None` | `None` | Usage instructions for the LLM. |
| `version` | `str` | `""` | Semantic version of the server. |
| `debug` | `bool` | `False` | Enable debug logging. |
| `log_level` | `str` | `"INFO"` | Logging severity (DEBUG, INFO, WARNING, ERROR, CRITICAL). |
| `dependencies` | `list[str] \| None` | `None` | List of Python packages required for the server environment [src/mcp/server/mcpserver/server.py:180](). |
| `lifespan` | `Callable` | `None` | Async context manager for startup/shutdown logic [src/mcp/server/mcpserver/server.py:181](). |

**Sources**: [src/mcp/server/mcpserver/server.py:160-205](), [tests/server/mcpserver/test_server.py:70-88]()

## Settings and Environment Variables

`MCPServer` uses a `Settings` class [src/mcp/server/mcpserver/server.py:101-136]() built on `pydantic-settings`. All settings can be configured via environment variables with the `MCP_` prefix.

Key settings include:
- `MCP_DEBUG`: Boolean for debug mode [src/mcp/server/mcpserver/server.py:117]().
- `MCP_LOG_LEVEL`: Log level string [src/mcp/server/mcpserver/server.py:118]().
- `MCP_WARN_ON_DUPLICATE_TOOLS`: Warn if a tool name is reused [src/mcp/server/mcpserver/server.py:124]().
- `MCP_DEPENDENCIES`: List of strings used by `mcp install` CLI [src/mcp/server/mcpserver/server.py:129]().

**Sources**: [src/mcp/server/mcpserver/server.py:101-136](), [tests/server/mcpserver/test_server.py:89-97]()

## DNS Rebinding Protection

The server includes automatic DNS rebinding protection for local development. This is triggered when the server is bound to localhost addresses (`127.0.0.1`, `localhost`, or `::1`). The protection ensures that only requests with expected `Host` and `Origin` headers are processed.

```python
# Protection is configured in sse_app() and streamable_http_app()
app = mcp.sse_app(host="127.0.0.1")
```

**Sources**: [tests/server/mcpserver/test_server.py:175-200]()

## Running the Server

`MCPServer` supports multiple transports. You can run the server directly or integrate it into existing web frameworks via Starlette.

### stdio Transport
Ideal for local integration (e.g., Claude Desktop). The `mcp.run()` method simplifies the stdio loop.

```python
# Simple execution using stdio
if __name__ == "__main__":
    mcp.run()
```

**Sources**: [examples/servers/simple-resource/mcp_simple_resource/server.py:83-89](), [src/mcp/server/stdio.py:88]()

### Streamable HTTP Transport
Recommended for production web deployments. `MCPServer` provides a `streamable_http_app()` method [src/mcp/server/mcpserver/server.py:534]() that returns a `Starlette` application.

```python
import uvicorn

# Returns a Starlette application with /sse and /messages routes
app = mcp.streamable_http_app()
uvicorn.run(app, host="127.0.0.1", port=8000)
```

**Sources**: [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:125-142](), [src/mcp/server/mcpserver/server.py:534-585]()

## Component Registration

The `MCPServer` provides decorators for registering the primary MCP primitives.

| Component | Decorator | Manager |
|-----------|-----------|---------|
| **Tools** | `@mcp.tool()` | `ToolManager` [src/mcp/server/mcpserver/server.py:246]() |
| **Resources** | `@mcp.resource()` | `ResourceManager` [src/mcp/server/mcpserver/server.py:349]() |
| **Prompts** | `@mcp.prompt()` | `PromptManager` [src/mcp/server/mcpserver/server.py:448]() |

### Basic Tool Example
```python
@mcp.tool()
def add(a: int, b: int) -> int:
    """Adds two numbers."""
    return a + b
```
**Sources**: [tests/server/mcpserver/test_server.py:138-146](), [examples/servers/everything-server/mcp_everything_server/server.py:111-115]()

## Lifespan Management

The `lifespan` parameter [src/mcp/server/mcpserver/server.py:132]() allows for setup and teardown of shared resources. The `lifespan_wrapper` [src/mcp/server/mcpserver/server.py:147]() ensures the high-level `MCPServer` instance is passed to the context manager.

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(server: MCPServer):
    # Startup logic
    server.logger.info("Server starting...")
    yield {"state": "initialized"}
    # Shutdown logic
    server.logger.info("Server stopping...")

mcp = MCPServer(lifespan=lifespan)
```

**Sources**: [src/mcp/server/mcpserver/server.py:132-133](), [src/mcp/server/mcpserver/server.py:147-156]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/everything-server/mcp_everything_server/server.py](examples/servers/everything-server/mcp_everything_server/server.py)
- [examples/stories/legacy_elicitation/README.md](examples/stories/legacy_elicitation/README.md)
- [examples/stories/manifest.toml](examples/stories/manifest.toml)
- [examples/stories/mrtr/README.md](examples/stories/mrtr/README.md)
- [examples/stories/refund_desk/README.md](examples/stories/refund_desk/README.md)
- [examples/stories/refund_desk/client.py](examples/stories/refund_desk/client.py)
- [src/mcp/server/context.py](src/mcp/server/context.py)
- [src/mcp/server/elicitation.py](src/mcp/server/elicitation.py)
- [src/mcp/server/mcpserver/context.py](src/mcp/server/mcpserver/context.py)
- [src/mcp/server/mcpserver/resolve.py](src/mcp/server/mcpserver/resolve.py)
- [src/mcp/server/mcpserver/server.py](src/mcp/server/mcpserver/server.py)
- [src/mcp/server/mcpserver/tools/base.py](src/mcp/server/mcpserver/tools/base.py)
- [src/mcp/server/mcpserver/utilities/func_metadata.py](src/mcp/server/mcpserver/utilities/func_metadata.py)
- [src/mcp/shared/message.py](src/mcp/shared/message.py)
- [tests/docs_src/test_dependencies.py](tests/docs_src/test_dependencies.py)
- [tests/issues/test_176_progress_token.py](tests/issues/test_176_progress_token.py)
- [tests/server/mcpserver/test_func_metadata.py](tests/server/mcpserver/test_func_metadata.py)
- [tests/server/mcpserver/test_resolve.py](tests/server/mcpserver/test_resolve.py)
- [tests/server/mcpserver/test_server.py](tests/server/mcpserver/test_server.py)
- [tests/server/test_lowlevel_tool_annotations.py](tests/server/test_lowlevel_tool_annotations.py)

</details>



This page documents how tools are defined and executed in the `MCPServer` (formerly FastMCP) framework. Tools are functions that LLMs can invoke to perform actions, execute computations, or produce side effects. For information about resources (data exposure) and prompts (interaction templates), see [Resources & Prompts](2.3).

## Overview

Tools in MCP allow LLMs to take actions through your server. Unlike resources which provide read-only data, tools are expected to perform computation and have side effects. The `MCPServer` framework provides a decorator-based API for defining tools with automatic JSON schema generation, type validation, and structured output support.

**Sources:** [src/mcp/server/mcpserver/server.py:123-125](), [src/mcp/server/mcpserver/tools/tool_manager.py:23-28]()

## Tool Definition with @mcp.tool()

Tools are defined using the `@mcp.tool()` decorator on async or sync functions. The decorator registers the function with the internal `ToolManager` and generates a JSON schema from the function's type hints.

### Natural Language to Code Entity Space

The following diagram shows how the tool system bridges high-level tool definitions to protocol-level entities.

```mermaid
graph TB
    subgraph "Natural Language Space (Developer API)"
        DECORATOR["@mcp.tool() decorator"]
        FUNC["def my_tool(arg: type) -> ReturnType"]
        DOC["Function Docstring"]
    end
    
    subgraph "Code Entity Space (MCPServer Internals)"
        TM["ToolManager"]
        T_OBJ["Tool (Pydantic Model)"]
        META["FuncMetadata"]
        SCHEMA_GEN["JSON schema generation"]
    end
    
    subgraph "Protocol Space (MCP Types)"
        LIST_RESULT["ListToolsResult"]
        CALL_RESULT["CallToolResult"]
        MCP_TOOL["mcp_types.Tool"]
    end
    
    DECORATOR --> FUNC
    FUNC --> META
    DOC --> META
    META --> SCHEMA_GEN
    SCHEMA_GEN --> T_OBJ
    TM -->|stores| T_OBJ
    
    T_OBJ -->|mapped to| MCP_TOOL
    MCP_TOOL --> LIST_RESULT
    FUNC -->|executed for| CALL_RESULT
```

**Sources:** [src/mcp/server/mcpserver/server.py:160-185](), [src/mcp/server/mcpserver/tools/base.py:58-121](), [src/mcp/server/mcpserver/utilities/func_metadata.py:66-70]()

**Basic tool definition:**

```python
@mcp.tool()
def sum(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b
```

The decorator extracts:
- Function name → tool name [src/mcp/server/mcpserver/tools/base.py:71]()
- Docstring → tool description [src/mcp/server/mcpserver/tools/base.py:78]()
- Type hints → input schema [src/mcp/server/mcpserver/tools/base.py:100]()
- Return type → output schema for structured output [src/mcp/server/mcpserver/tools/base.py:53-55]()

**Sources:** [src/mcp/server/mcpserver/tools/base.py:70-121]()

## Argument Schemas and Type Hints

`MCPServer` automatically generates JSON schemas from Python type hints using Pydantic. The input schema is constructed by analyzing function parameters.

### Schema Generation and Validation

| Component | Role | File Reference |
|-----------|------|----------------|
| `FuncMetadata` | Extracts arguments and return types | [src/mcp/server/mcpserver/utilities/func_metadata.py:66-70]() |
| `ArgModelBase` | Pydantic model representing function arguments | [src/mcp/server/mcpserver/utilities/func_metadata.py:47-64]() |
| `Tool.run` | Handles argument injection and execution | [src/mcp/server/mcpserver/tools/base.py:123-158]() |

**Sources:** [src/mcp/server/mcpserver/tools/base.py:123-158](), [src/mcp/server/mcpserver/utilities/func_metadata.py:47-70]()

## Dependencies and Resolve System

The `Resolve` system allows tool parameters to be filled by server-side functions instead of the LLM. This is useful for injecting sensitive data, user-specific state, or interactive elicitation results.

### Resolver Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        RESOLVE["Resolve(fn)"]
        ELICIT["Elicit(message, schema)"]
        SAMPLE["Sample(messages, ...)"]
        CONTEXT["Context"]
    end

    subgraph "Execution Logic"
        PLAN["build_resolver_plans()"]
        EXEC["resolve_arguments()"]
        BODY["Tool Function Body"]
    end

    RESOLVE --> PLAN
    PLAN --> EXEC
    CONTEXT --> EXEC
    EXEC -->|if result| BODY
    EXEC -->|if pended| ELICIT
```

**Sources:** [src/mcp/server/mcpserver/resolve.py:1-26](), [src/mcp/server/mcpserver/tools/base.py:143-150]()

### Multi-Round Trip (MRTR)
On protocol versions `>= 2026-07-28`, resolvers can trigger an `InputRequiredResult`. This pauses tool execution and asks the client for missing information via `input_requests`.

- **Elicit**: Asks the user for a specific schema [src/mcp/server/mcpserver/resolve.py:109-119]().
- **Sample**: Requests an LLM completion from the client [src/mcp/server/mcpserver/resolve.py:121-158]().
- **ListRoots**: Requests the client's file system roots [src/mcp/server/mcpserver/resolve.py:160-161]().

**Sources:** [src/mcp/server/mcpserver/resolve.py:102-161](), [src/mcp/server/mcpserver/tools/base.py:146-149]()

## Return Types and Structured Output

Tools can return various types. If a tool returns a Pydantic `BaseModel`, `TypedDict`, or dataclass, the framework automatically populates the `structured_content` field of the `CallToolResult`.

### Return Type Processing

```mermaid
graph LR
    subgraph "Execution Flow"
        EXEC["Tool.run()"]
        RES["Raw Function Result"]
    end
    
    subgraph "Conversion Logic"
        IS_CTR{Is CallToolResult?}
        IS_IRR{Is InputRequiredResult?}
        IS_MODEL{Is Pydantic?}
        WRAP_CTR["Return as-is"]
        AUTO_WRAP["Wrap in TextContent"]
        GEN_STRUC["Add to structured_content"]
    end
    
    EXEC --> RES
    RES --> IS_CTR
    IS_CTR -- Yes --> WRAP_CTR
    IS_CTR -- No --> IS_IRR
    IS_IRR -- Yes --> WRAP_CTR
    IS_IRR -- No --> IS_MODEL
    IS_MODEL -- Yes --> GEN_STRUC
    IS_MODEL -- No --> AUTO_WRAP
```

**Sources:** [src/mcp/server/mcpserver/utilities/func_metadata.py:110-144](), [src/mcp/server/mcpserver/tools/base.py:123-158]()

## Context Injection

Tools can receive a `Context` object to access MCP capabilities like logging, progress reporting, and resource reading.

### Context Capabilities

| Method | Description | Source |
|--------|-------------|--------|
| `ctx.report_progress` | Sends progress notifications to the client | [src/mcp/server/mcpserver/context.py:113-121]() |
| `ctx.info/warning/error` | Sends log notifications (Deprecated in SEP-2577) | [src/mcp/server/mcpserver/context.py:44-47]() |
| `ctx.read_resource` | Allows a tool to read an MCP resource | [src/mcp/server/mcpserver/context.py:151-178]() |
| `ctx.elicit` | Interactively ask for additional info (Legacy/Push mode) | [src/mcp/server/mcpserver/context.py:202-213]() |

**Sources:** [src/mcp/server/mcpserver/context.py:32-63](), [src/mcp/server/mcpserver/tools/base.py:136-137]()

## Tool Invocation Flow

The flow from a protocol-level request to the execution of a decorated function:

```mermaid
sequenceDiagram
    participant S as MCPServer
    participant TM as ToolManager
    participant T as Tool (Entity)
    participant F as Decorated Function
    
    S->>S: _handle_call_tool(params)
    S->>TM: get_tool(params.name)
    TM-->>S: Tool Instance
    S->>T: run(params.arguments, context)
    T->>T: resolve_arguments()
    alt Resolver Pended
        T-->>S: InputRequiredResult
    else Ready
        T->>F: call(**args)
        F-->>T: Result
        T->>T: convert_result(Result)
        T-->>S: CallToolResult
    end
    S-->>S: Return to Transport
```

**Sources:** [src/mcp/server/mcpserver/server.py:557-586](), [src/mcp/server/mcpserver/tools/base.py:123-158](), [src/mcp/server/mcpserver/tools/tool_manager.py:61-71]()

## Tool Annotations

Tools can be decorated with `ToolAnnotations` to provide extra metadata to the client, such as icons or titles.

```python
from mcp_types import Icon

@mcp.tool(
    title="Calculator",
    icons=[Icon(src="https://example.com/calc.png", mime_type="image/png")]
)
def add(a: int, b: int) -> int:
    return a + b
```

**Sources:** [src/mcp/server/mcpserver/tools/base.py:49-51](), [src/mcp/server/mcpserver/tools/base.py:58-69]()

---

# Page: Resources & Prompts

# Resources & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/media.md](docs/servers/media.md)
- [docs_src/media/tutorial001.py](docs_src/media/tutorial001.py)
- [docs_src/media/tutorial002.py](docs_src/media/tutorial002.py)
- [docs_src/media/tutorial003.py](docs_src/media/tutorial003.py)
- [docs_src/media/tutorial004.py](docs_src/media/tutorial004.py)
- [src/mcp/server/mcpserver/exceptions.py](src/mcp/server/mcpserver/exceptions.py)
- [src/mcp/server/mcpserver/prompts/base.py](src/mcp/server/mcpserver/prompts/base.py)
- [src/mcp/server/mcpserver/resources/resource_manager.py](src/mcp/server/mcpserver/resources/resource_manager.py)
- [src/mcp/server/mcpserver/resources/templates.py](src/mcp/server/mcpserver/resources/templates.py)
- [src/mcp/server/mcpserver/resources/types.py](src/mcp/server/mcpserver/resources/types.py)
- [src/mcp/shared/_callable_inspection.py](src/mcp/shared/_callable_inspection.py)
- [tests/docs_src/test_media.py](tests/docs_src/test_media.py)
- [tests/issues/test_129_resource_templates.py](tests/issues/test_129_resource_templates.py)
- [tests/issues/test_141_resource_templates.py](tests/issues/test_141_resource_templates.py)
- [tests/issues/test_152_resource_mime_type.py](tests/issues/test_152_resource_mime_type.py)
- [tests/issues/test_342_base64_encoding.py](tests/issues/test_342_base64_encoding.py)
- [tests/server/mcpserver/prompts/test_base.py](tests/server/mcpserver/prompts/test_base.py)
- [tests/server/mcpserver/resources/test_function_resources.py](tests/server/mcpserver/resources/test_function_resources.py)
- [tests/server/mcpserver/resources/test_resource_manager.py](tests/server/mcpserver/resources/test_resource_manager.py)
- [tests/server/mcpserver/resources/test_resource_template.py](tests/server/mcpserver/resources/test_resource_template.py)
- [tests/server/test_read_resource.py](tests/server/test_read_resource.py)

</details>



This document covers the resource and prompt systems in the MCP Python SDK. Resources expose data to LLMs through URI-based templates, while prompts provide reusable message templates for LLM interactions. Both use a function introspection system to generate schemas and validate inputs.

## Overview of Resources and Prompts

Resources and prompts are two of the three core primitives in the Model Context Protocol. While tools execute actions and produce side effects, resources and prompts focus on information provision:

- **Resources**: Data providers accessed via URI patterns (e.g., `file://documents/{name}`).
- **Prompts**: Message template generators with parameterized arguments.

Both primitives:
- Are registered using decorators (e.g., `@mcp.resource`, `@mcp.prompt` in `MCPServer`/`FastMCP`) [src/mcp/server/mcpserver/resources/manager.py:60-87](), [src/mcp/server/mcpserver/prompts/base.py:102-136]().
- Support automatic schema generation from Python type hints [src/mcp/server/mcpserver/resources/templates.py:156-160]().
- Can receive a `Context` parameter for session access [src/mcp/server/mcpserver/utilities/context_injection.py:10-25]().
- Are discoverable by clients through list operations [src/mcp/server/mcpserver/resources/manager.py:129-137]().

### Architecture: Natural Language to Code Entity Space

The following diagram bridges the natural language concepts used by LLMs to the specific code entities in the Python SDK.

```mermaid
graph TB
    subgraph "Natural Language Space (LLM/User)"
        UserQuery["'Show me the logs for server X'"]
        LLMPrompt["'Review this code'"]
    end

    subgraph "Code Entity Space (MCP SDK)"
        subgraph "Resources"
            ResourceTmpl["ResourceTemplate<br/>resources/templates.py"]
            FuncRes["FunctionResource<br/>resources/types.py"]
            ResMgr["ResourceManager<br/>resources/resource_manager.py"]
        end

        subgraph "Prompts"
            PromptObj["Prompt<br/>prompts/base.py"]
            UserMsg["UserMessage<br/>prompts/base.py"]
            AsstMsg["AssistantMessage<br/>prompts/base.py"]
        end

        subgraph "Infrastructure"
            FuncMeta["func_metadata()<br/>utilities/func_metadata.py"]
            CtxInject["inject_context()<br/>utilities/context_injection.py"]
            UriTmpl["UriTemplate<br/>shared/uri_template.py"]
        end
    end

    UserQuery -.->|"matches uri_template"| ResMgr
    ResMgr -->|"delegates to"| ResourceTmpl
    ResourceTmpl -->|"uses"| UriTmpl
    ResourceTmpl -->|"calls fn via"| FuncRes
    
    LLMPrompt -.->|"invokes"| PromptObj
    PromptObj -->|"returns"| UserMsg
    PromptObj -->|"returns"| AsstMsg
    
    ResourceTmpl -->|"uses"| FuncMeta
    PromptObj -->|"uses"| FuncMeta
    ResourceTmpl -->|"uses"| CtxInject
    PromptObj -->|"uses"| CtxInject
```
**Sources:** [src/mcp/server/mcpserver/resources/templates.py:107-122](), [src/mcp/server/mcpserver/prompts/base.py:67-100](), [src/mcp/server/mcpserver/resources/resource_manager.py:28-38](), [src/mcp/server/mcpserver/resources/types.py:15-40]()

---

## Resource System

### Defining Resources

Resources are data sources that clients can read through URI-based addressing. In the high-level `MCPServer` API, they are typically defined using the `@mcp.resource()` decorator.

- **Static Resources**: Use a fixed URI.
- **Dynamic Resources**: Use a `ResourceTemplate` with curly-brace parameters (e.g., `weather://{city}`).

The SDK supports various return types for resources, which are automatically converted into content blocks:

| Return Type | SDK Wrapper | MIME Type Handling |
|-------------|-------------|--------------------|
| `str` | `TextResourceContents` | Defaults to `text/plain` [src/mcp/server/mcpserver/resources/templates.py:114]() |
| `bytes` | `BlobResourceContents` | Encoded as standard Base64 [tests/issues/test_342_base64_encoding.py:48]() |
| `Image` | `ImageContent` | Guessed from path suffix or explicit `format` [docs/servers/media.md:71-76]() |
| `Audio` | `AudioContent` | Guessed from path suffix or explicit `format` [docs/servers/media.md:71-76]() |

**Sources:** [src/mcp/server/mcpserver/resources/types.py:15-60](), [tests/issues/test_152_resource_mime_type.py:29-37](), [docs/servers/media.md:7-61]()

### Resource Templates & Security

When a resource URI contains parameters, the SDK uses the `ResourceTemplate` class, which implements RFC 6570 URI templates [src/mcp/server/mcpserver/resources/templates.py:121]().

1. **Template Matching**: The `matches()` method uses `UriTemplate` to extract parameters [src/mcp/server/mcpserver/resources/templates.py:189-204]().
2. **Resource Security**: The `ResourceSecurity` policy runs after extraction to prevent path traversal (`..`), absolute paths, or null bytes [src/mcp/server/mcpserver/resources/templates.py:32-60]().
3. **Exemptions**: Specific parameters can be exempted from security checks (e.g., for git ranges like `v1..v2`) [src/mcp/server/mcpserver/resources/templates.py:61-62]().

**Sources:** [src/mcp/server/mcpserver/resources/templates.py:107-122](), [tests/server/mcpserver/resources/test_resource_template.py:26-93]()

### Data Flow: Reading a Templated Resource

```mermaid
graph LR
    subgraph "Client Request"
        ReadReq["read_resource('file://docs/main.py')"]
    end

    subgraph "Server Logic"
        TmplMatch["ResourceTemplate.matches()<br/>RFC 6570 Extraction"]
        Security["ResourceSecurity.validate()<br/>Path Traversal Check"]
        Inject["inject_context()<br/>Context Injection"]
        Exec["fn(path='main.py')"]
    end

    subgraph "Response"
        Result["ReadResourceResult<br/>Text/Blob Contents"]
    end

    ReadReq --> TmplMatch
    TmplMatch --> Security
    Security --> Inject
    Inject --> Exec
    Exec --> Result
```
**Sources:** [src/mcp/server/mcpserver/resources/templates.py:189-216](), [src/mcp/server/mcpserver/resources/resource_manager.py:119-126](), [src/mcp/server/mcpserver/utilities/context_injection.py:38-55]()

---

## Prompt System

### Prompt Templates

Prompts are reusable message templates. The `Prompt` class manages the metadata and execution logic.

- **Arguments**: Parameters are defined as `PromptArgument` objects, derived from function signature metadata [src/mcp/server/mcpserver/prompts/base.py:59-65]().
- **Rendering**: The `render()` method validates provided arguments against the generated schema and executes the underlying function [src/mcp/server/mcpserver/prompts/base.py:138-164]().

### Message Types and Roles

Prompts return a sequence of `Message` objects. The SDK provides specialized classes:

- `UserMessage`: Represents input from the user (role: `user`) [src/mcp/server/mcpserver/prompts/base.py:35-38]().
- `AssistantMessage`: Represents a response from the model (role: `assistant`) [src/mcp/server/mcpserver/prompts/base.py:44-47]().

**Sources:** [src/mcp/server/mcpserver/prompts/base.py:53-56](), [src/mcp/server/mcpserver/prompts/base.py:165-184]()

---

## Media Types and Icons

### Returning Binary Media

The SDK provides `Image` and `Audio` helpers to return binary content from tools or resources.

- **From File**: `Image(path="logo.png")` automatically reads the file and determines the MIME type [docs/servers/media.md:9-17]().
- **From Bytes**: `Image(data=raw_bytes, format="png")` handles in-memory data [docs/servers/media.md:65-69]().
- **Wire Format**: On the wire, these are converted to `ImageContent` or `AudioContent` blocks with base64-encoded data [docs/servers/media.md:19-25]().

### Icons

The `Icon` class is metadata used to provide a visual identity to servers, tools, resources, and prompts [docs/servers/media.md:85-97]().

- **Declaration**: `icons=[Icon(src="https://...", mime_type="image/png")]` [docs_src/media/tutorial004.py:5-21]().
- **Discovery**: Clients find icons on the `server_info` object or within the lists of tools/resources/prompts [docs/servers/media.md:98-107]().

**Sources:** [docs/servers/media.md:1-118](), [tests/docs_src/test_media.py:31-104]()

---

## Key Implementation Details

### Context Injection

Both resources and prompts support `Context` injection. The SDK uses `find_context_parameter` to identify if a function expects a context object and `inject_context` to provide it at runtime [src/mcp/server/mcpserver/utilities/context_injection.py:10-25]().

### Binary Data Encoding

When a resource returns `bytes`, the SDK uses standard Base64 encoding. This is critical because URL-safe base64 encoding (which uses `-` and `_`) will fail validation in clients expecting standard `BlobResourceContents` [tests/issues/test_342_base64_encoding.py:1-53]().

### Thread Management

To prevent blocking the main event loop, synchronous resource and prompt functions are executed in a separate worker thread using `anyio.to_thread.run_sync` [src/mcp/server/mcpserver/resources/templates.py:216](), [src/mcp/server/mcpserver/prompts/base.py:164]().

**Sources:** [src/mcp/server/mcpserver/resources/templates.py:216](), [src/mcp/server/mcpserver/prompts/base.py:164](), [tests/issues/test_342_base64_encoding.py:47-49]()

---

# Page: Function Metadata & Schema Generation

# Function Metadata & Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__init__.py](examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__init__.py)
- [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py](examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py)
- [examples/servers/structured-output-lowlevel/pyproject.toml](examples/servers/structured-output-lowlevel/pyproject.toml)
- [src/mcp/server/mcpserver/utilities/func_metadata.py](src/mcp/server/mcpserver/utilities/func_metadata.py)
- [tests/docs_src/test_shape.py](tests/docs_src/test_shape.py)
- [tests/server/mcpserver/test_func_metadata.py](tests/server/mcpserver/test_func_metadata.py)

</details>



This page documents the automatic schema generation and validation system used by `MCPServer` (and its alias `FastMCP`) to convert Python functions into MCP-compliant tools, resources, and prompts. The system introspects function signatures, generates Pydantic models for argument validation, and produces JSON schemas for protocol compliance.

## Overview

The function metadata system bridges Python's type annotation system with the MCP protocol's JSON schema requirements. When a function is registered, the SDK:

1.  **Extracts Parameters**: Uses `inspect.signature` and `get_type_hints` to analyze the function.
2.  **Generates Models**: Creates a dynamic Pydantic model (`ArgModelBase`) representing valid arguments.
3.  **Produces Schemas**: Generates JSON schemas from these models for protocol serialization.
4.  **Validates Outputs**: Optionally creates output models for structured results.
5.  **Runtime Handling**: Provides pre-parsing for JSON strings and type-safe function invocation.

### Code Entity Space Mapping

The following diagram maps natural language concepts to the specific code entities that implement them within the SDK.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["'Tool/Prompt Parameters'"]
        S2["'Argument Validation'"]
        S3["'JSON Schema Generation'"]
        S4["'Return Type Analysis'"]
    end

    subgraph "Code Entity Space (mcp.server.mcpserver.utilities.func_metadata)"
        E1["func_metadata()"]
        E2["ArgModelBase"]
        E3["FuncMetadata.call_fn_with_arg_validation()"]
        E4["StrictJsonSchema"]
    end

    S1 --> E1
    S2 --> E3
    S3 --> E4
    S4 --> E1
    E1 -.-> E2
```
Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:170-171](), [src/mcp/server/mcpserver/utilities/func_metadata.py:43-44](), [src/mcp/server/mcpserver/utilities/func_metadata.py:68-69]()

## The Metadata Pipeline

The core entry point is `func_metadata()`, which returns a `FuncMetadata` object. This object handles the lifecycle of a function from introspection to execution.

**Diagram: Function Metadata and Usage Flow**
```mermaid
graph TB
    subgraph "Function Definition"
        FUNC["Python Function<br/>(Tool, Prompt, or Resource)"]
    end
    
    subgraph "Analysis (func_metadata)"
        INSPECT["inspect.signature()"]
        CREATE_MODEL["pydantic.create_model()"]
        INSPECT_RET["inspect_annotation()"]
    end
    
    subgraph "Generated Artifacts"
        ARG_MODEL["ArgModelBase<br/>(Pydantic Model)"]
        JSON_SCHEMA["JSON Schema<br/>(dict)"]
        OUTPUT_MODEL["Optional Output Model"]
    end
    
    subgraph "Runtime Execution"
        PRE_PARSE["FuncMetadata.pre_parse_json()"]
        VALIDATE["ArgModelBase.model_validate()"]
        CALL["FuncMetadata.call_fn_with_arg_validation()"]
    end
    
    FUNC --> INSPECT
    INSPECT --> CREATE_MODEL
    FUNC --> INSPECT_RET
    
    CREATE_MODEL --> ARG_MODEL
    ARG_MODEL --> JSON_SCHEMA
    INSPECT_RET --> OUTPUT_MODEL
    
    ARG_MODEL --> PRE_PARSE
    PRE_PARSE --> VALIDATE
    VALIDATE --> CALL
    CALL --> FUNC
```
Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:68-164](), [src/mcp/server/mcpserver/utilities/func_metadata.py:170-359]()

## Core Components

### FuncMetadata Class
The `FuncMetadata` class encapsulates the models and logic required to interface a Python function with the MCP protocol.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `arg_model` | `type[ArgModelBase]` | A dynamically generated Pydantic model for function arguments. |
| `output_schema` | `dict[str, Any] \| None` | The JSON schema used for structured output validation. |
| `output_model` | `type[BaseModel] \| None` | The Pydantic model used to validate return values. |
| `wrap_output` | `bool` | If true, primitive return values are wrapped in a `{"result": ...}` object. |

Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:62-66]()

### ArgModelBase
All generated argument models inherit from `ArgModelBase`. It includes a specialized `model_dump_one_level()` method that performs a shallow dump, keeping nested Pydantic models as objects rather than converting them to dicts immediately. This is critical for functions that expect Pydantic models as arguments.

Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:43-59]()

## Schema Generation Logic

The SDK supports a wide range of Python type hints, converting them into JSON Schema via Pydantic's `model_json_schema()`.

### Argument Generation Rules
When `func_metadata` processes a function:
1.  **Skip Parameters**: Parameters listed in `skip_names` (usually the `Context` object) are ignored. [src/mcp/server/mcpserver/utilities/func_metadata.py:220-221]()
2.  **Type Mapping**:
    *   **Annotated Types**: Extracts `Field()` metadata (descriptions, constraints). [src/mcp/server/mcpserver/utilities/func_metadata.py:227-230]()
    *   **Unannotated**: Defaults to `string`. [src/mcp/server/mcpserver/utilities/func_metadata.py:239-240]()
    *   **Pydantic Models/Dataclasses**: Integrated as nested objects. [src/mcp/server/mcpserver/utilities/func_metadata.py:246-248]()
    *   **TypedDicts**: Converted to Pydantic models. [src/mcp/server/mcpserver/utilities/func_metadata.py:246-248]()
3.  **Strict Validation**: `StrictJsonSchema` ensures that if a type cannot be represented in JSON, an error is raised during registration rather than at runtime. [src/mcp/server/mcpserver/utilities/func_metadata.py:32-41]()

### Tool Name Validation (SEP-986)
Tool names are validated against the MCP specification (SEP-986). Valid names must be 1-128 characters and contain only `A-Z, a-z, 0-9, _, -, .`.
Sources: [src/mcp/shared/tool_name_validation.py:1-24](), [src/mcp/server/mcpserver/tools/base.py:59]()

## Structured Output & The Two-Channel Model

The MCP protocol supports a two-channel model for tool results: `content` (unstructured) and `structured_content`.

1.  **Unstructured Channel (`content`)**: Contains a sequence of `ContentBlock` objects (Text, Image, Audio). The SDK automatically converts common return types (strings, images, audio) into these blocks. [src/mcp/server/mcpserver/utilities/func_metadata.py:132-135]()
2.  **Structured Channel (`structured_content`)**: A JSON-serializable object that adheres to the `output_schema`.

If a tool function is annotated with a return type that can be converted to a JSON schema (like a Pydantic model), the SDK generates an `output_schema` and populates `structured_content` in the `CallToolResult`.

**Diagram: Structured Output Data Flow**
```mermaid
graph TD
    subgraph "Function Return"
        RET["Python Object / Pydantic Model"]
    end

    subgraph "convert_result()"
        UNSTRUCT["_convert_to_content()"]
        VALIDATE_OUT["output_model.model_validate()"]
        DUMP_JSON["model_dump(mode='json')"]
    end

    subgraph "CallToolResult"
        C1["content: list[ContentBlock]"]
        C2["structured_content: dict"]
    end

    RET --> UNSTRUCT
    RET --> VALIDATE_OUT
    UNSTRUCT --> C1
    VALIDATE_OUT --> DUMP_JSON
    DUMP_JSON --> C2
```
Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:110-144](), [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py:49-67]()

## Runtime Execution & Validation

The SDK handles the transition from JSON-RPC parameters to Python function arguments through a multi-stage process in `call_fn_with_arg_validation`.

### JSON Pre-Parsing
MCP clients (like Claude Desktop) often send complex arguments as JSON-encoded strings inside the JSON-RPC object. `pre_parse_json` attempts to `json.loads()` string values if the expected Python type is not a string (e.g., for lists or nested models).
Sources: [src/mcp/server/mcpserver/utilities/func_metadata.py:146-163]()

### Context Injection
If a function defines a parameter for the MCP `Context`, the SDK identifies it using `find_context_parameter` and injects the current request context at runtime.
Sources: [src/mcp/server/mcpserver/utilities/context_injection.py:15-16](), [src/mcp/server/mcpserver/tools/base.py:107]()

### Async Support
The SDK automatically detects if a function is a coroutine or an `anyio` compatible callable using `is_async_callable`. Synchronous functions are executed in a worker thread using `anyio.to_thread.run_sync` to prevent blocking the server's event loop.
Sources: [src/mcp/shared/_callable_inspection.py:27-33](), [src/mcp/server/mcpserver/utilities/func_metadata.py:105-108]()

## Integration with MCP Entities

The metadata system is utilized across all high-level MCP entities.

### Tools
Tools use the full metadata suite, including `output_schema` for structured outputs and `input_schema` for parameters.
Sources: [src/mcp/server/mcpserver/tools/base.py:70-75]()

### Prompts
Prompts convert the generated JSON schema properties into a list of `PromptArgument` objects.
Sources: [src/mcp/server/mcpserver/prompts/base.py:106-123]()

### Resource Templates
Resource templates use metadata to validate parameters extracted from URI templates (e.g., `weather://{city}`).
Sources: [src/mcp/server/mcpserver/resources/templates.py:64-68]()

**Diagram: Entity Integration**
```mermaid
graph LR
    subgraph "Metadata Engine"
        MD["func_metadata()"]
    end

    subgraph "MCP Entities"
        TOOL["Tool.from_function()"]
        PROMPT["Prompt.from_function()"]
        RES["ResourceTemplate.from_function()"]
    end

    MD --> TOOL
    MD --> PROMPT
    MD --> RES

    TOOL -->|"JSON Schema"| T_PARAM["Tool.parameters"]
    PROMPT -->|"Properties"| P_ARGS["Prompt.arguments"]
    RES -->|"JSON Schema"| R_PARAM["ResourceTemplate.parameters"]
```
Sources: [src/mcp/server/mcpserver/tools/base.py:70-75](), [src/mcp/server/mcpserver/prompts/base.py:106-110](), [src/mcp/server/mcpserver/resources/templates.py:64-68]()

---

# Page: Context Injection & Lifespan Management

# Context Injection & Lifespan Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/everything-server/mcp_everything_server/server.py](examples/servers/everything-server/mcp_everything_server/server.py)
- [src/mcp/server/context.py](src/mcp/server/context.py)
- [src/mcp/server/mcpserver/context.py](src/mcp/server/mcpserver/context.py)
- [src/mcp/server/mcpserver/server.py](src/mcp/server/mcpserver/server.py)
- [src/mcp/shared/context.py](src/mcp/shared/context.py)
- [src/mcp/shared/message.py](src/mcp/shared/message.py)
- [tests/issues/test_176_progress_token.py](tests/issues/test_176_progress_token.py)
- [tests/issues/test_192_request_id.py](tests/issues/test_192_request_id.py)
- [tests/issues/test_355_type_error.py](tests/issues/test_355_type_error.py)
- [tests/server/mcpserver/test_server.py](tests/server/mcpserver/test_server.py)
- [tests/server/test_lifespan.py](tests/server/test_lifespan.py)

</details>



This page documents the **Context object** that `MCPServer` (and the high-level `FastMCP` interface) automatically provides to tool and resource functions, and the **lifespan management system** for managing shared resources like database connections, configuration, and other application state.

## Overview

The MCP Python SDK provides two key mechanisms for managing server state and capabilities:

1. **Context Injection**: Automatic provision of a `Context` object to decorated functions via type annotations.
2. **Lifespan Management**: An async context manager pattern for initializing and cleaning up shared resources across the server's lifecycle.

These work together to provide clean separation between request-specific state (via `Context`) and application-wide state (via lifespan).

**Sources:** [src/mcp/server/mcpserver/server.py:132-133](), [src/mcp/server/mcpserver/context.py:32-63]()

## Context Injection

### How Context Injection Works

The `MCPServer` framework automatically injects a `Context` object into any tool, resource, or prompt function that declares a parameter with the `Context` type annotation. The parameter name is arbitrary—the framework uses `find_context_parameter` to detect it via inspection of function signatures.

**Context Injection Flow**

```mermaid
graph TB
    subgraph "Function Declaration Space"
        TOOL_DECORATOR["@mcp.tool()"]
        FUNC_DEF["def my_tool(x: int, ctx: Context) -> str"]
        TYPE_HINT["Type hint: ctx: Context"]
    end
    
    subgraph "Code Entity Space (MCPServer Framework)"
        INSPECT["inspect.signature()"]
        DETECT["find_context_parameter()"]
        WRAPPER["Function wrapper in ToolManager"]
        CTX_CREATE["Context object instantiation"]
    end
    
    subgraph "Runtime Request Space"
        INCOMING["Incoming tools/call request"]
        SESS_CTX["ServerRequestContext from ServerRunner"]
        WRAP_CTX["Inject into user function"]
        EXECUTE["Execute user code"]
    end
    
    TOOL_DECORATOR --> FUNC_DEF
    FUNC_DEF --> TYPE_HINT
    TYPE_HINT --> INSPECT
    INSPECT --> DETECT
    DETECT --> WRAPPER
    
    INCOMING --> SESS_CTX
    SESS_CTX --> CTX_CREATE
    CTX_CREATE --> WRAP_CTX
    WRAP_CTX --> EXECUTE
```

**Sources:** [src/mcp/server/mcpserver/utilities/context_injection.py:1-20](), [src/mcp/server/mcpserver/server.py:84-84](), [src/mcp/server/mcpserver/context.py:32-63]()

### Context Type Signature

The `Context` object is generic, allowing type-safe access to both the lifespan context and the underlying request type:

```python
Context[LifespanContextT, RequestT]
```

- `LifespanContextT`: The type of the object yielded by the lifespan context manager.
- `RequestT`: The type of the underlying transport request (e.g., Starlette `Request` for SSE/HTTP).

**Sources:** [src/mcp/server/mcpserver/context.py:32-32](), [src/mcp/server/context.py:19-24]()

## Context Properties and Methods

### Request Metadata Properties

| Property | Type | Description |
|----------|------|-------------|
| `ctx.request_id` | `RequestId` | Unique identifier for the current JSON-RPC request, accessed via `request_context.request_id`. |
| `ctx.request_context` | `ServerRequestContext` | Access to the underlying low-level request context. |
| `ctx.mcp_server` | `MCPServer` | Access to the `MCPServer` instance managing the request. |

**Sources:** [src/mcp/server/mcpserver/context.py:87-99](), [src/mcp/server/context.py:38-38]()

### Logging Methods (Deprecated)

The `Context` object provides methods for sending log notifications to the client. These are sent as `notifications/message`. Note that under SEP-2577 (protocol 2026-07-28), server-initiated logging is deprecated.

| Method | Level | Usage |
|--------|-------|-------|
| `await ctx.debug(data)` | `debug` | Debug-level diagnostics. |
| `await ctx.info(data)` | `info` | Informational messages. |
| `await ctx.warning(data)` | `warning` | Warning messages. |
| `await ctx.error(data)` | `error` | Error messages. |

**Sources:** [src/mcp/server/mcpserver/context.py:211-230](), [src/mcp/server/context.py:98-111]()

### Progress Reporting

For long-running operations, the `Context` provides progress reporting. This delegates to the underlying session, which requires the client to have sent a `progressToken` in the original request `_meta`.

```python
await ctx.report_progress(
    progress: float,      # Current progress value
    total: float | None,  # Optional total value
    message: str | None   # Optional status message
)
```

**Sources:** [src/mcp/server/mcpserver/context.py:113-121](), [tests/issues/test_176_progress_token.py:34-36]()

### Elicitation & Subscriptions

The `Context` object facilitates interaction with the client and notification of state changes.

| Method | Description |
|--------|-------------|
| `ctx.elicit()` | Asks for structured data based on a Pydantic model (InputRequiredResult). |
| `ctx.elicit_url()` | Directs the user to an external URL (e.g., for OAuth flows). |
| `ctx.notify_tools_changed()` | Publishes a `ToolsListChanged` event to the subscription bus. |
| `ctx.notify_resources_changed()`| Publishes a `ResourcesListChanged` event. |

**Sources:** [src/mcp/server/mcpserver/context.py:129-150](), [src/mcp/server/mcpserver/context.py:152-186]()

## Lifespan Management

### Lifespan Context Manager Pattern

The lifespan system manages resources that should be initialized once at startup and cleaned up at shutdown. This is implemented using an `AbstractAsyncContextManager` provided during `MCPServer` initialization.

**Lifespan Architecture**

```mermaid
graph TB
    subgraph "Natural Language Space"
        STARTUP["Server Startup"]
        REQ_PROC["Request Processing"]
        SHUTDOWN["Server Shutdown"]
    end
    
    subgraph "Code Entity Space"
        RUN["MCPServer.run()"]
        LIFESPAN_WRAP["lifespan_wrapper"]
        LL_SERVER["Server[LifespanResultT]"]
        YIELD["yield context_obj"]
        SESS_CTX["ServerRequestContext.lifespan_context"]
        CLEANUP["Finally block in lifespan"]
    end
    
    STARTUP --> RUN
    RUN --> LIFESPAN_WRAP
    LIFESPAN_WRAP --> LL_SERVER
    LL_SERVER --> YIELD
    YIELD --> SESS_CTX
    REQ_PROC --> SESS_CTX
    SHUTDOWN --> CLEANUP
```

**Sources:** [src/mcp/server/mcpserver/server.py:147-156](), [src/mcp/server/lowlevel/server.py:71-72](), [tests/server/test_lifespan.py:127-150]()

### Defining a Lifespan

A lifespan is a callable that takes the `MCPServer` instance and returns an async context manager. The yielded object becomes the `lifespan_context`.

```python
@asynccontextmanager
async def app_lifespan(server: MCPServer) -> AsyncIterator[AppContext]:
    db = await Database.connect()
    try:
        yield AppContext(db=db)
    finally:
        await db.disconnect()

mcp = MCPServer("My App", lifespan=app_lifespan)
```

**Sources:** [src/mcp/server/mcpserver/server.py:132-133](), [tests/issues/test_355_type_error.py:29-42]()

### Accessing Lifespan Context in Tools

The yielded object is available via `ctx.request_context.lifespan_context`.

```python
@mcp.tool()
def query_db(ctx: Context[AppContext]) -> str:
    db = ctx.request_context.lifespan_context.db
    return db.query()
```

**Sources:** [tests/issues/test_355_type_error.py:46-50](), [src/mcp/server/context.py:34-34]()

## ServerRequestContext Architecture

The `ServerRequestContext` is the low-level object created for every incoming request. It bridges the protocol session and the high-level `Context` object.

| Field | Description |
|-------|-------------|
| `request_id` | The JSON-RPC ID of the request. |
| `session` | The `ServerSession` handling the connection. |
| `lifespan_context` | The object yielded by the server's lifespan. |
| `meta` | Metadata from the request (e.g., `progress_token`). |
| `method` | The MCP method being called (e.g., `tools/call`). |

**Sources:** [src/mcp/server/context.py:24-42](), [tests/issues/test_176_progress_token.py:23-30]()

### Natural Language to Code Mapping

| System Concept | Code Entity | File Path |
|----------------|-------------|-----------|
| **Request Context** | `ServerRequestContext` | [src/mcp/server/context.py:24-42]() |
| **User-facing Context** | `Context` | [src/mcp/server/mcpserver/context.py:32-63]() |
| **Progress Reporting** | `ctx.report_progress` | [src/mcp/server/mcpserver/context.py:113-121]() |
| **Lifespan Logic** | `lifespan_wrapper` | [src/mcp/server/mcpserver/server.py:147-156]() |
| **Context Detection** | `find_context_parameter` | [src/mcp/server/mcpserver/utilities/context_injection.py:1-20]() |

**Sources:** [src/mcp/server/mcpserver/server.py:1-185](), [src/mcp/server/mcpserver/context.py:1-100]()

---

# Page: Extensions, Apps & Middleware

# Extensions, Apps & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/advanced/middleware.md](docs/advanced/middleware.md)
- [docs_src/caching/__init__.py](docs_src/caching/__init__.py)
- [docs_src/caching/tutorial001.py](docs_src/caching/tutorial001.py)
- [docs_src/caching/tutorial002.py](docs_src/caching/tutorial002.py)
- [docs_src/opentelemetry/__init__.py](docs_src/opentelemetry/__init__.py)
- [docs_src/opentelemetry/tutorial001.py](docs_src/opentelemetry/tutorial001.py)
- [src/mcp/server/__init__.py](src/mcp/server/__init__.py)
- [src/mcp/server/_otel.py](src/mcp/server/_otel.py)
- [src/mcp/server/extension.py](src/mcp/server/extension.py)
- [src/mcp/shared/_otel.py](src/mcp/shared/_otel.py)
- [tests/docs_src/test_opentelemetry.py](tests/docs_src/test_opentelemetry.py)
- [tests/server/mcpserver/test_extension.py](tests/server/mcpserver/test_extension.py)
- [tests/server/test_apps.py](tests/server/test_apps.py)
- [tests/server/test_otel.py](tests/server/test_otel.py)

</details>



This page documents the extensibility mechanisms of the MCP Python SDK. It covers the **Extension system (SEP-2133)** for bundling reusable behaviors, the **Apps extension** for creating tools with rich HTML interfaces, and the **Server Middleware** chain for low-level request observation and modification.

## 1. Extension System (SEP-2133)

An **Extension** is an opt-in bundle of MCP behavior identified by a reverse-DNS string (e.g., `io.modelcontextprotocol/ui`) [src/mcp/server/extension.py:1-8](). Extensions allow developers to package tools, resources, and custom JSON-RPC methods into reusable units that can be added to any `MCPServer` [src/mcp/server/extension.py:125-135]().

### 1.1 Core Principles
*   **Off by Default**: Extensions must be explicitly opted into by both the server and the client [docs/advanced/extensions.md:9-9]().
*   **Closed Set of Contributions**: Extensions can contribute tools, resources, new request methods, and intercept `tools/call` [src/mcp/server/extension.py:5-7]().
*   **Immutable at Runtime**: Extensions are passed during server construction and cannot be added later to ensure a stable capability map [docs/advanced/extensions.md:25-27]().

### 1.2 Extension Implementation
To create an extension, subclass the `Extension` class and override the desired contribution methods [src/mcp/server/extension.py:96-103]().

| Method | Return Type | Purpose |
| :--- | :--- | :--- |
| `settings()` | `dict[str, Any]` | Advertised under `capabilities.extensions[id]` [src/mcp/server/extension.py:118-123](). |
| `tools()` | `Sequence[ToolBinding]` | Contributes tools via `ToolBinding(fn, meta)` [src/mcp/server/extension.py:125-127](). |
| `resources()` | `Sequence[ResourceBinding]` | Contributes resources via `ResourceBinding(resource)` [src/mcp/server/extension.py:129-131](). |
| `methods()` | `Sequence[MethodBinding]` | Serves new vendor-specific request verbs [src/mcp/server/extension.py:133-135](). |
| `intercept_tool_call()` | `HandlerResult` | Wraps the `tools/call` handler for observation or veto [src/mcp/server/extension.py:137-156](). |

### 1.3 Data Flow: Extension Registration
The following diagram illustrates how `MCPServer` consumes extension definitions to populate its internal dispatchers.

**Extension to Server Entity Mapping**
```mermaid
graph TD
    subgraph "Extension Space"
        EXT["Extension Subclass"]
        TB["ToolBinding"]
        RB["ResourceBinding"]
        MB["MethodBinding"]
    end

    subgraph "MCPServer Entity Space"
        MCS["MCPServer"]
        TM["Tool Manager"]
        RM["Resource Manager"]
        LD["Low-Level Dispatcher"]
    end

    EXT -- "provides" --> TB
    EXT -- "provides" --> RB
    EXT -- "provides" --> MB

    TB -- "mcp.add_tool()" --> TM
    RB -- "mcp.add_resource()" --> RM
    MB -- "Server.add_request_handler()" --> LD
    
    MCS -- "initializes with" --> EXT
```
Sources: [src/mcp/server/extension.py:41-95](), [docs/advanced/extensions.md:60-71]()

---

## 2. MCP Apps (io.modelcontextprotocol/ui)

The `Apps` extension (SEP-2133) provides a reference implementation for "Tools with Faces"—tools that can return rich HTML interfaces to supporting clients [tests/server/test_apps.py:1-8]().

### 2.1 Graceful Degradation
The `Apps` extension is designed to support both modern UI-aware clients and legacy text-only clients. The `client_supports_apps(ctx)` utility allows handlers to branch logic based on client capabilities [tests/server/test_apps.py:39-42]().

*   **UI Client**: Receives a `_meta.ui.resourceUri` stamp on tools and can render the associated `ui://` resource [tests/server/test_apps.py:48-56]().
*   **Text Client**: Receives standard text content; the `ui://` resource remains hidden or inaccessible [tests/server/test_apps.py:94-108]().

### 2.2 Key Components
*   **MIME Type**: Apps use `text/html;profile=mcp-app` [tests/server/test_apps.py:21-27]().
*   **URI Scheme**: Resources must use the `ui://` scheme [tests/server/test_apps.py:154-160]().
*   **Advertisement**: The extension is advertised under the `io.modelcontextprotocol/ui` identifier [tests/server/test_apps.py:22-23]().

Sources: [tests/server/test_apps.py:35-45](), [docs/advanced/extensions.md:22-23]()

---

## 3. Server Middleware

Middleware is a low-level feature of the `Server` class that allows wrapping every inbound message (requests and notifications) in an async function [docs/advanced/middleware.md:3-5]().

### 3.1 The Middleware Chain
Middleware functions follow the signature `async (ctx: ServerRequestContext, call_next: CallNext) -> HandlerResult` [src/mcp/server/_otel.py:17-17](). They are executed in the order they are appended to `server.middleware`, with the first element being the outermost (closest to the transport) [docs/advanced/middleware.md:29-30]().

**Middleware Request Flow**
```mermaid
sequenceDiagram
    participant T as Transport
    participant M1 as Middleware 1 (OTel)
    participant M2 as Middleware 2 (Logging)
    participant H as Handler (Tool/Resource)

    T->>M1: Raw JSON-RPC Message
    Note over M1: Start Span
    M1->>M2: call_next(ctx)
    Note over M2: Start Timer
    M2->>H: call_next(ctx)
    H-->>M2: HandlerResult
    Note over M2: Log Duration
    M2-->>M1: HandlerResult
    Note over M1: End Span
    M1-->>T: Final Response
```
Sources: [docs/advanced/middleware.md:15-30](), [src/mcp/server/_otel.py:14-72]()

### 3.2 Built-in OpenTelemetry Middleware
Every `Server` instance includes `OpenTelemetryMiddleware` by default [tests/server/test_otel.py:51-53](). It automatically creates spans for:
*   **Tools**: Labeled with `gen_ai.tool.name` [src/mcp/server/_otel.py:28-31]().
*   **Prompts**: Labeled with `gen_ai.prompt.name` [src/mcp/server/_otel.py:32-33]().
*   **Errors**: Captures `MCPError` and `ValidationError` to set span status to `ERROR` [src/mcp/server/_otel.py:45-60]().

### 3.3 Capabilities and Limitations
| Action | Description | Risk Level |
| :--- | :--- | :--- |
| **Observe** | Logging, timing, and tracing (e.g., OTel) [docs/advanced/middleware.md:58-58](). | Safe |
| **Refuse** | Raise `MCPError` to block specific requests [docs/advanced/middleware.md:59-60](). | Medium |
| **Rewrite** | Use `dataclasses.replace(ctx, params=...)` to modify inputs [docs/advanced/middleware.md:61-65](). | High (Danger of state desync) |
| **Answer** | Return a result directly to bypass handlers [docs/advanced/middleware.md:66-69](). | High |

> [!WARNING]
> The middleware API is currently **provisional**. The signature and semantics are subject to change before the v2 final release [docs/advanced/middleware.md:7-10]().

Sources: [docs/advanced/middleware.md:54-70](), [src/mcp/server/_otel.py:1-73]()

---

# Page: Subscriptions & Caching

# Subscriptions & Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client/caching.md](docs/client/caching.md)
- [docs/handlers/subscriptions.md](docs/handlers/subscriptions.md)
- [docs/whats-new.md](docs/whats-new.md)
- [docs_src/caching/tutorial003.py](docs_src/caching/tutorial003.py)
- [docs_src/subscriptions/tutorial001.py](docs_src/subscriptions/tutorial001.py)
- [docs_src/subscriptions/tutorial002.py](docs_src/subscriptions/tutorial002.py)
- [examples/stories/subscriptions/README.md](examples/stories/subscriptions/README.md)
- [examples/stories/subscriptions/client.py](examples/stories/subscriptions/client.py)
- [src/mcp-types/mcp_types/methods.py](src/mcp-types/mcp_types/methods.py)
- [src/mcp/client/__init__.py](src/mcp/client/__init__.py)
- [src/mcp/client/caching.py](src/mcp/client/caching.py)
- [src/mcp/server/caching.py](src/mcp/server/caching.py)
- [src/mcp/server/subscriptions.py](src/mcp/server/subscriptions.py)
- [tests/client/test_caching.py](tests/client/test_caching.py)
- [tests/client/test_client_caching.py](tests/client/test_client_caching.py)
- [tests/client/test_subscriptions.py](tests/client/test_subscriptions.py)
- [tests/docs_src/test_caching.py](tests/docs_src/test_caching.py)
- [tests/docs_src/test_subscriptions.py](tests/docs_src/test_subscriptions.py)
- [tests/server/test_caching.py](tests/server/test_caching.py)

</details>



This page documents the mechanisms for real-time server-to-client change notifications (Subscriptions) and the client-side result freshness system (Caching). These features are designed to reduce redundant network traffic and allow clients to maintain synchronized state with the server's evolving catalog of tools, resources, and prompts.

## Subscriptions

Subscriptions enable a client to receive real-time notifications when a server's state changes. Instead of polling, a client opens a long-lived stream via a `subscriptions/listen` request. The response to this request serves as the event stream itself [docs/handlers/subscriptions.md:3-5]().

### Server-Side Implementation

The high-level `MCPServer` (formerly `FastMCP`) manages subscriptions automatically using an internal `SubscriptionBus` [docs/handlers/subscriptions.md:20-21]().

*   **Publishing Changes**: Handlers notify the system of changes using context methods:
    *   `ctx.notify_resource_updated(uri)`: Notifies subscribers of a specific resource [docs/handlers/subscriptions.md:15-15]().
    *   `ctx.notify_tools_changed()`: Notifies that the tool list has changed [docs/handlers/subscriptions.md:16-16]().
    *   `ctx.notify_prompts_changed()` and `ctx.notify_resources_changed()`: Notify of catalog-level changes [docs/handlers/subscriptions.md:17-17]().
*   **The Subscription Bus**: The `SubscriptionBus` protocol defines the fan-out seam. The default `InMemorySubscriptionBus` handles events within a single process [src/mcp/server/subscriptions.py:72-111]().
*   **Scaling**: For multi-replica deployments, a custom `SubscriptionBus` (e.g., Redis-backed) can be provided to `MCPServer` to propagate events across nodes [docs/handlers/subscriptions.md:65-80]().

### Client-Side Consumption

The `Client` provides a high-level `listen()` context manager to subscribe to specific event categories or resource URIs [tests/client/test_subscriptions.py:65-75]().

*   **Filtering**: Clients specify a `SubscriptionFilter` (e.g., `tools_list_changed=True`). The server acknowledges which parts of the filter it honors [src/mcp/server/subscriptions.py:141-154]().
*   **Event Handling**: Entering the `async with client.listen(...)` block sends the request and waits for an acknowledgment. Events are then yielded as typed objects: `ToolsListChanged`, `ResourceUpdated`, etc [tests/client/test_subscriptions.py:82-96]().

### Data Flow: Subscription Event
The following diagram illustrates the flow from a tool call that changes data to a client receiving a notification.

**Subscription Event Sequence**
```mermaid
sequenceDiagram
    participant C as Client
    participant S as MCPServer
    participant B as SubscriptionBus
    participant H as ListenHandler

    C->>S: subscriptions/listen(filter)
    S->>H: handle_listen(params)
    H->>B: subscribe(listener)
    H-->>C: notifications/subscriptions/acknowledged

    Note over S: Tool execution logic
    S->>B: publish(ResourceUpdated("uri"))
    B->>H: invoke listener(event)
    H-->>C: notifications/resources/updated(uri)
```
Sources: [src/mcp/server/subscriptions.py:157-174](), [docs/handlers/subscriptions.md:11-33]()

---

## Caching Hints

The caching system allows servers to declare how long a result should be considered fresh (`ttlMs`) and whether it can be shared across different authorization contexts (`cacheScope`) [docs/client/caching.md:3-5]().

### Cacheable Methods
Only specific idempotent methods support caching hints [src/mcp/server/caching.py:17-18]():
*   `tools/list`
*   `prompts/list`
*   `resources/list`
*   `resources/templates/list`
*   `resources/read`
*   `server/discover`

### Server Configuration

Servers can define default hints globally or override them per handler.

1.  **Global Hints**: Passed to the `MCPServer` or `Server` constructor via the `cache_hints` mapping [src/mcp/server/caching.py:61-85]().
2.  **Per-Handler Overrides**: Handlers can return results with explicit `ttl_ms` or `cache_scope` fields. These always take precedence over global hints [src/mcp/server/caching.py:45-58]().

| Field | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `ttl_ms` | `int` | Milliseconds the result remains fresh. | `0` (stale) |
| `cache_scope` | `Literal["public", "private"]` | `"public"` allows sharing across users; `"private"` restricts to the current context. | `"private"` |

Sources: [src/mcp/server/caching.py:22-40](), [docs/client/caching.md:7-16]()

### Client Cache Logic

The `Client` honors these hints by default using an internal response cache [docs/client/caching.md:38-41]().

*   **Cache Modes**:
    *   `"use"` (Default): Serves from cache if fresh, otherwise fetches [docs/client/caching.md:48-48]().
    *   `"refresh"`: Forces a fetch and updates the cache [docs/client/caching.md:49-49]().
    *   `"bypass"`: Fetches without reading or writing to the cache [docs/client/caching.md:50-50]().
*   **Automatic Eviction**: If the client is listening for subscriptions, arriving notifications (like `list_changed` or `resources/updated`) automatically evict corresponding entries from the cache [docs/client/caching.md:56-57]().

### Entity Map: Caching System
This diagram maps the natural language concepts of caching to the specific classes and methods in the codebase.

**Caching Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HINT["Freshness Hint"]
        STORE["Cache Storage"]
        MODE["Fetch Strategy"]
    end

    subgraph "Code Entity Space"
        HINT --> CH["CacheHint (mcp.server.caching)"]
        STORE --> RCS["ResponseCacheStore (mcp.client.caching)"]
        STORE --> IMCS["InMemoryResponseCacheStore"]
        MODE --> CM["CacheMode (mcp.client.caching)"]
        
        CH -- "applies to" --> CRM["CacheableMethod (mcp_types.methods)"]
        RCS -- "managed by" --> CRC["ClientResponseCache (mcp.client.caching)"]
    end
```
Sources: [src/mcp/server/caching.py:22-30](), [src/mcp/client/caching.py:1-20](), [src/mcp-types/mcp_types/methods.py:26-30]()

### Implementation Detail: Cache Key Partitioning
To ensure security, `"private"` cache entries are partitioned by an authorization-context label. This prevents one user from receiving another user's cached data [docs/client/caching.md:68-79]().

```mermaid
graph LR
    subgraph "CacheKey Construction"
        Method["Method Name"]
        Params["Request Params"]
        Partition["Partition (Principal ID)"]
    end

    Method & Params & Partition --> Key["Unique Cache Key"]
    Key --> Store["ResponseCacheStore"]
```
Sources: [src/mcp/client/caching.py:48-53](), [docs/client/caching.md:75-79]()

---

# Page: Client Framework

# Client Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [src/mcp/client/client.py](src/mcp/client/client.py)
- [src/mcp/client/session.py](src/mcp/client/session.py)
- [tests/client/test_session.py](tests/client/test_session.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



The Client Framework provides the core API for building MCP clients that connect to and interact with MCP servers. It handles protocol initialization, request/response correlation, callback routing, and transport abstraction through the high-level `Client` class and the underlying `ClientSession`.

For information about making specific requests (tools, resources, prompts), see [Making Requests](#3.2). For authentication flows, see [Authentication & Authorization](#3.4). For managing multiple concurrent connections, see [ClientSessionGroup](#3.5).

## High-Level Client API

The `Client` class is a high-level wrapper that manages both the transport lifecycle and the protocol session. It provides a simplified interface for common operations like calling tools or reading resources. In v2, it supports multiple connection modes, including a "modern" mode that uses a direct dispatcher for in-process communication.

```python
from mcp import Client
from server import mcp # An MCPServer instance

async def main():
    # Client manages transport and session initialization
    async with Client(mcp) as client:
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result.structured_content) # {'result': 3}

import asyncio
asyncio.run(main())
```

**Sources:** [src/mcp/client/client.py:91-120](), [README.md:91-106]()

### Unified Transport Management
The `Client` class automatically selects the appropriate transport or dispatcher based on the input provided to its constructor:
- **`Server` or `MCPServer` instance**: Uses `_connect_inproc`. In `mode="legacy"`, it uses `InMemoryTransport`. In other modes, it uses a `DirectDispatcher` peer pair for zero-overhead, JSON-less communication.
- **URL string (`http://` or `https://`)**: Uses `streamable_http_client`.
- **`Transport` instance**: Uses `_connect_transport` to wrap the stream-backed path.

**Sources:** [src/mcp/client/client.py:92-120](), [src/mcp/client/client.py:76-79]()

## ClientSession Architecture

The `ClientSession` class is the central component for protocol-level interaction. It handles the state of the connection, including protocol version negotiation and capability exchange.

### Class Structure

```mermaid
graph TB
    subgraph "ClientSession Core"
        CS["ClientSession"]
        TC["TransportContext"]
        
        CS --> TC
    end
    
    subgraph "Configuration & Callbacks"
        CLIENTINFO["client_info<br/>Implementation"]
        SAMPLING["sampling_callback<br/>SamplingFnT"]
        ELICIT["elicitation_callback<br/>ElicitationFnT"]
        LISTROOTS["list_roots_callback<br/>ListRootsFnT"]
        LOGGING["logging_callback<br/>LoggingFnT"]
        MSGHANDLER["message_handler<br/>MessageHandlerFnT"]
    end
    
    subgraph "State Management"
        INITRES["_initialize_result<br/>InitializeResult"]
        SUBCACHE["_subscription_cache<br/>dict[str, MemoryObjectSendStream]"]
    end
    
    subgraph "Message Dispatching"
        DISP["Dispatcher"]
        JSONDISP["JSONRPCDispatcher"]
        DIRDISP["DirectDispatcher"]
    end
    
    CS --> CLIENTINFO
    CS --> SAMPLING
    CS --> ELICIT
    CS --> LISTROOTS
    CS --> LOGGING
    CS --> MSGHANDLER
    CS --> INITRES
    CS --> SUBCACHE
    CS --> DISP
    DISP -.-> JSONDISP
    DISP -.-> DIRDISP
```

**Sources:** [src/mcp/client/session.py:140-250](), [src/mcp/client/client.py:102-120]()

### Client Callbacks

The `ClientSession` constructor accepts optional callbacks that define how the client responds to server-initiated requests. In v2, these are passed through `ClientRequestContext`.

| Callback | Type | Purpose |
|----------|------|---------|
| `sampling_callback` | `SamplingFnT` | Handles server requests for LLM sampling (e.g. `CreateMessageRequest`) |
| `elicitation_callback` | `ElicitationFnT` | Handles server requests for user input (`ElicitRequest`) |
| `list_roots_callback` | `ListRootsFnT` | Handles server requests for filesystem roots |
| `logging_callback` | `LoggingFnT` | Receives log messages from server |
| `message_handler` | `MessageHandlerFnT` | Receives all incoming messages (requests, notifications, or exceptions) |

**Sources:** [src/mcp/client/session.py:149-180](), [src/mcp/client/session.py:207-220]()

## Initialization and Negotiation

The client supports two primary eras of the MCP protocol: the legacy handshake (2025-11-25) and the modern discover probe (2026-07-28). The `Client` class can automatically negotiate the best version using `mode="auto"`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client"
    participant Probe as "negotiate_auto"
    participant Server as "Server"
    
    App->>Client: async with Client(...)
    Client->>Probe: Start negotiation
    
    rect loop
        Probe->>Server: server/discover (Modern Probe)
        alt Success
            Server-->>Probe: DiscoverResult
        else MethodNotFound / Timeout
            Probe->>Server: initialize (Legacy Handshake)
            Server-->>Probe: InitializeResult
        end
    end
    
    Probe-->>Client: Resolved Version & Session
    Client-->>App: Ready
```

**Sources:** [src/mcp/client/client.py:76-80](), [src/mcp/client/_probe.py:1-50](), [src/mcp/client/session.py:29-34]()

### Capability Exchange
During initialization, the client and server exchange capabilities. The client's capabilities are automatically derived from the presence of callback functions. For example, if a `sampling_callback` is provided, the client advertises `sampling` support in the `InitializeRequest` or `server/discover` metadata.

**Sources:** [src/mcp/client/session.py:140-162](), [src/mcp/client/session.py:103-134]()

## Request and Notification Routing

The `ClientSession` routes incoming messages from the server via its `_run` loop. Server-initiated requests are wrapped in a `RequestResponder` and passed to the `message_handler` or specific functional callbacks.

| Incoming Message | Code Entity | Action |
|------------------|-------------|--------|
| `CreateMessageRequest` | `SamplingFnT` | Calls `sampling_callback` |
| `ElicitRequest` | `ElicitationFnT` | Calls `elicitation_callback` |
| `LoggingMessageNotification` | `LoggingFnT` | Calls `logging_callback` |
| `NotificationsCancelled` | `JSONRPCDispatcher` | Aborts pending request task |

**Sources:** [src/mcp/client/session.py:414-458](), [src/mcp/shared/jsonrpc_dispatcher.py:54-55]()

## Tool Output Schema Validation

A key feature of the v2 Client is the automatic validation of tool results. If a server provides an `output_schema` for a tool, the client will validate the `structured_content` of the `CallToolResult` against that schema.

```mermaid
graph LR
    subgraph "ClientSession.call_tool"
        CT["call_tool()"]
        VAL["_validate_tool_result()"]
    end
    
    subgraph "Validation"
        SCHEMA["_tool_output_schemas"]
        JS["jsonschema.validate"]
    end
    
    CT --> VAL
    VAL -->|lookup| SCHEMA
    VAL --> JS
    JS -->|Invalid| ERR["raise MCPError(INTERNAL_ERROR)"]
    JS -->|Valid| CT
```

**Sources:** [src/mcp/client/session.py:298-347](), [src/mcp/client/session.py:688-720]()

## Caching and Subscriptions

The Client Framework in v2 introduces client-side caching and a formal subscription mechanism for real-time updates.

- **Caching**: The `Client` can be configured with a `ClientResponseCache` to store `CacheableResult` objects (like tool calls or resource reads) based on `ttlMs` hints from the server.
- **Subscriptions**: The `listen()` API allows clients to subscribe to server events (like `tools/list_changed`) and receive updates via an `anyio` stream.

**Sources:** [src/mcp/client/client.py:49-50](), [src/mcp/client/subscriptions.py:40-62](), [src/mcp/client/session.py:67-72]()

For details on specific interaction patterns, see:
- [Making Requests](#3.2) for tool invocation and resource reading.
- [Handling Server Notifications & Subscriptions](#3.3) for the `listen()` API and event streams.
- [Authentication & Authorization](#3.4) for OAuth 2.1 and Identity Assertion.
- [ClientSessionGroup](#3.5) for managing multiple concurrent server connections.

---

# Page: Client & ClientSession API

# Client & ClientSession API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client/index.md](docs/client/index.md)
- [src/mcp/client/_probe.py](src/mcp/client/_probe.py)
- [src/mcp/client/client.py](src/mcp/client/client.py)
- [src/mcp/client/session.py](src/mcp/client/session.py)
- [tests/client/test_probe.py](tests/client/test_probe.py)
- [tests/client/test_send_request_mcp_name.py](tests/client/test_send_request_mcp_name.py)
- [tests/client/test_session.py](tests/client/test_session.py)
- [tests/client/test_session_claims.py](tests/client/test_session_claims.py)
- [tests/docs_src/test_client.py](tests/docs_src/test_client.py)

</details>



## Purpose and Scope

The `Client` and `ClientSession` classes form the primary interface for MCP clients to interact with servers. 

*   **`Client`**: A high-level, unified entry point that manages transport lifecycle and wraps a `ClientSession`. It simplifies connecting to servers via in-process servers, URL strings (HTTP/SSE), or explicit transport objects. [src/mcp/client/client.py:1-60]()
*   **`ClientSession`**: The core protocol handler that manages the initialization handshake, protocol negotiation (modern vs. legacy), request/response correlation, and bidirectional communication via callbacks. [src/mcp/client/session.py:141-181]()

This page covers session management, the discovery-based initialization policy, and core capability discovery. For details on making specific requests (tools, resources, prompts), see **3.2 Making Requests**.

---

## Architecture Overview

The following diagram illustrates how the high-level `Client` orchestrates the transport and the `ClientSession`.

```mermaid
graph TB
    subgraph "High-Level Wrapper"
        CLIENT["Client<br/>(client.py)"]
        TRANS_MGMT["Transport Management<br/>__aenter__ / __aexit__"]
    end
    
    subgraph "Session Layer"
        CSESS["ClientSession<br/>(session.py)"]
        PROBE["negotiate_auto()<br/>(probe.py)"]
        INIT["initialize()<br/>Handshake"]
        REQ_METHODS["Core Methods<br/>call_tool(), read_resource(),<br/>list_tools(), etc."]
    end
    
    subgraph "Base Protocol"
        DISP["Dispatcher<br/>(shared/dispatcher.py)"]
        JSONRPC["JSONRPCDispatcher<br/>(shared/jsonrpc_dispatcher.py)"]
    end
    
    subgraph "Transport Implementations"
        STDIO["stdio_client"]
        HTTP["streamable_http_client"]
        MEM["InMemoryTransport"]
    end
    
    CLIENT --> TRANS_MGMT
    TRANS_MGMT --> STDIO
    TRANS_MGMT --> HTTP
    TRANS_MGMT --> MEM
    CLIENT --> CSESS
    CSESS --> PROBE
    PROBE --> INIT
    CSESS --> REQ_METHODS
    CSESS --> DISP
    DISP --> JSONRPC
```

**Diagram: Unified Client Architecture**

**Sources:** [src/mcp/client/client.py:92-120](), [src/mcp/client/session.py:141-181](), [src/mcp/client/_probe.py:52-66]()

---

## High-Level Client

The `Client` class provides a simplified interface by automatically selecting and managing the appropriate transport and negotiation strategy based on the input provided to its constructor. [src/mcp/client/client.py:92-120]()

### Constructor and Transport Selection

| Input Type | Selected Connector | Description |
| :--- | :--- | :--- |
| `Server` \| `MCPServer` | `_connect_inproc` | Direct in-process communication. Uses `InMemoryTransport` for legacy mode or `DirectDispatcher` for modern. [src/mcp/client/client.py:102-120]() |
| `str` (URL) | `streamable_http_client` | Connects via Streamable HTTP (SSE with session management). [src/mcp/client/client.py:60-60]() |
| `Transport` | `_connect_transport` | Uses a provided transport (e.g., `stdio_client`) with a `JSONRPCDispatcher`. [src/mcp/client/client.py:92-99]() |

### Connection Modes

The `Client` supports different protocol negotiation modes via the `mode` parameter: [src/mcp/client/client.py:76-79]()
*   **`auto` (Default)**: Probes the server with `server/discover`. Adopts modern protocol if supported, otherwise falls back to the legacy `initialize` handshake. [src/mcp/client/_probe.py:52-66]()
*   **`legacy`**: Skips discovery and performs the classic `initialize` handshake immediately. [src/mcp/client/client.py:108-111]()
*   **Version String**: Directly adopts a specific modern protocol version (e.g., `"2026-07-28"`). [src/mcp/client/client.py:76-79]()

**Sources:** [src/mcp/client/client.py:76-120](), [src/mcp/client/_probe.py:52-66]()

---

## ClientSession Initialization & Probing

`ClientSession` manages the wire-level interaction. For `mode="auto"`, it utilizes the logic in `_probe.py` to determine the server's era.

### The Discovery Probe (`negotiate_auto`)

When connecting in `auto` mode, the client performs a "probe" to detect modern protocol support: [src/mcp/client/_probe.py:52-113]()

1.  **Probe**: Sends a `server/discover` request at the latest modern version. [src/mcp/client/_probe.py:67-70]()
2.  **Modern Adoption**: If the server returns a valid `DiscoverResult` containing modern versions, the session calls `adopt()` and skips initialization. [src/mcp/client/_probe.py:112-113]()
3.  **Legacy Fallback**: If the server returns a JSON-RPC error (e.g., `Method not found`) or an unparseable result, the client falls back to the `initialize()` handshake. [src/mcp/client/_probe.py:80-81]()
4.  **Disjoint Modern**: If the server reports it *only* supports modern versions that the client does not speak (Error `-32022`), an `MCPError` is raised. [src/mcp/client/_probe.py:78-79]()

**Sources:** [src/mcp/client/_probe.py:52-113](), [tests/client/test_probe.py:103-156]()

### Initialization Handshake (Legacy)

The `initialize()` method performs the classic MCP handshake for older servers. [src/mcp/client/session.py:772-817]()

```mermaid
sequenceDiagram
    participant App as Application
    participant CS as ClientSession
    participant Server as MCP Server
    
    App->>CS: initialize()
    CS->>Server: initialize (protocolVersion, capabilities, clientInfo)
    Server-->>CS: InitializeResult (protocolVersion, capabilities, serverInfo)
    CS->>Server: notifications/initialized
    CS-->>App: InitializeResult
```

**Diagram: Legacy Initialization Handshake**

**Sources:** [src/mcp/client/session.py:772-817](), [tests/client/test_session.py:77-157]()

---

## Core API Methods

### Capability Discovery

Once connected, the client exposes the server's identity and capabilities via properties. These are populated during the handshake or discovery phase. [docs/client/index.md:29-38]()

| Property | Source | Purpose |
| :--- | :--- | :--- |
| `client.server_info` | `InitializeResult` or `DiscoverResult` | Server name and version. [src/mcp/client/client.py:123-132]() |
| `client.server_capabilities` | `ServerCapabilities` | Map of supported features (tools, resources, etc). [src/mcp/client/client.py:123-132]() |
| `client.protocol_version` | Negotiation | The agreed protocol version string. [src/mcp/client/client.py:123-132]() |

### Core Methods

The `Client` class wraps session methods into high-level async calls:

| Method | Protocol Verb | Purpose |
| :--- | :--- | :--- |
| `list_tools()` | `tools/list` | Returns available tools and their JSON schemas. [src/mcp/client/client.py:228-232]() |
| `call_tool()` | `tools/call` | Executes a tool with arguments. [src/mcp/client/client.py:234-275]() |
| `list_resources()` | `resources/list` | Returns concrete resources (fixed URIs). [src/mcp/client/client.py:324-328]() |
| `read_resource()` | `resources/read` | Fetches the content of a specific URI. [src/mcp/client/client.py:339-343]() |
| `list_prompts()` | `prompts/list` | Returns available prompt templates. [src/mcp/client/client.py:356-360]() |

**Sources:** [src/mcp/client/client.py:228-360](), [docs/client/index.md:44-140]()

---

## Server-Initiated Callbacks

The `ClientSession` (and `Client`) accepts callbacks to handle requests initiated by the server. These must be provided during initialization/construction. [src/mcp/client/session.py:149-181]()

*   **Sampling (`sampling_callback`)**: Allows the server to request LLM completions from the client. [src/mcp/client/session.py:149-154]()
*   **Elicitation (`elicitation_callback`)**: Used for interactive flows where the server requires user input or form completion. [src/mcp/client/session.py:157-162]()
*   **Roots (`list_roots_callback`)**: Allows the server to request a list of filesystem roots the client is willing to expose. [src/mcp/client/session.py:165-169]()
*   **Logging (`logging_callback`)**: Receives log notifications emitted by the server. [src/mcp/client/session.py:171-172]()

**Sources:** [src/mcp/client/session.py:141-181](), [src/mcp/client/client.py:51-59]()

---

# Page: Making Requests

# Making Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-pagination/mcp_simple_pagination/__init__.py](examples/servers/simple-pagination/mcp_simple_pagination/__init__.py)
- [examples/servers/simple-pagination/mcp_simple_pagination/__main__.py](examples/servers/simple-pagination/mcp_simple_pagination/__main__.py)
- [examples/snippets/clients/pagination_client.py](examples/snippets/clients/pagination_client.py)
- [examples/snippets/servers/pagination_example.py](examples/snippets/servers/pagination_example.py)
- [src/mcp/client/client.py](src/mcp/client/client.py)
- [src/mcp/client/session.py](src/mcp/client/session.py)
- [tests/client/test_list_methods_cursor.py](tests/client/test_list_methods_cursor.py)
- [tests/client/test_session.py](tests/client/test_session.py)
- [tests/client/transports/test_memory.py](tests/client/transports/test_memory.py)
- [tests/server/lowlevel/__init__.py](tests/server/lowlevel/__init__.py)
- [tests/server/lowlevel/test_server_listing.py](tests/server/lowlevel/test_server_listing.py)
- [tests/server/lowlevel/test_server_pagination.py](tests/server/lowlevel/test_server_pagination.py)
- [tests/server/mcpserver/test_integration.py](tests/server/mcpserver/test_integration.py)
- [tests/server/test_cancel_handling.py](tests/server/test_cancel_handling.py)

</details>



This page documents the request methods available on `ClientSession` and the high-level `Client` for interacting with MCP servers. These methods send JSON-RPC requests to the server and return typed responses.

For information about initializing a session, see [ClientSession API](3.1). For handling incoming server notifications, see [Handling Server Notifications](3.3).

## Request Pattern Overview

All request methods in the SDK follow a common pattern:

1. They are async methods that send a request to the server.
2. They use a `Dispatcher` (often `JSONRPCDispatcher`) to handle the wire protocol [src/mcp/client/client.py:92-99]().
3. They receive a typed response that is validated against protocol models using Pydantic [src/mcp/client/session.py:137-137]().
4. They support optional features like progress reporting and request metadata [src/mcp/shared/dispatcher.py:42-43]().

The underlying mechanism uses JSON-RPC 2.0 message correlation. Each request is assigned a unique `RequestId`, and the client waits for a response with the matching ID [src/mcp/shared/dispatcher.py:42-42]().

**Sources:** [src/mcp/client/session.py:137-147](), [src/mcp/client/client.py:92-99](), [src/mcp/shared/dispatcher.py:42-43]()

## Request Methods and Protocol Types

The following diagram maps the high-level `Client` methods to their corresponding MCP protocol types:

```mermaid
graph TB
    subgraph "Client Methods"
        list_tools["list_tools(cursor?)"]
        call_tool["call_tool(name, arguments)"]
        list_resources["list_resources(cursor?)"]
        read_resource["read_resource(uri)"]
        list_prompts["list_prompts(cursor?)"]
        get_prompt["get_prompt(name, arguments?)"]
    end
    
    subgraph "mcp_types Models"
        ListToolsResult["types.ListToolsResult"]
        CallToolResult["types.CallToolResult"]
        ListResourcesResult["types.ListResourcesResult"]
        ReadResourceResult["types.ReadResourceResult"]
        ListPromptsResult["types.ListPromptsResult"]
        GetPromptResult["types.GetPromptResult"]
    end
    
    list_tools --> ListToolsResult
    call_tool --> CallToolResult
    list_resources --> ListResourcesResult
    read_resource --> ReadResourceResult
    list_prompts --> ListPromptsResult
    get_prompt --> GetPromptResult
```

**Sources:** [src/mcp/client/client.py:15-41](), [src/mcp/client/session.py:268-538]()

## Tool Requests

### Calling Tools
The `call_tool()` method executes a server-provided tool. This is the primary mechanism for enabling LLMs to perform actions.

```python
async def call_tool(
    self,
    name: str,
    arguments: dict[str, Any] | None = None,
    read_timeout_seconds: float | None = None,
    progress_callback: ProgressFnT | None = None,
) -> types.CallToolResult
```

**Parameters:**
- `name`: The name of the tool to call [src/mcp/client/client.py:19]().
- `arguments`: Dictionary of arguments passed to the tool [src/mcp/client/client.py:321]().
- `progress_callback`: Optional callback for `notifications/progress` [src/mcp/client/client.py:323]().

**Return Value:**
A `CallToolResult` containing `content` (list of `TextContent`, `ImageContent`, or `EmbeddedResouce`) and an `isError` flag [src/mcp/client/client.py:19]().

**Sources:** [src/mcp/client/client.py:318-340](), [tests/server/mcpserver/test_integration.py:105-122]()

### Tool Output Validation
`ClientSession` can validate `structured_content` against a tool's declared `output_schema`.

1. **Schema Cache**: During `list_tools()`, the client populates `_tool_output_schemas` [src/mcp/client/session.py:535-537]().
2. **Validation**: If a schema is present, the client verifies the response using `jsonschema.validate` [src/mcp/client/session.py:410-422]().

**Sources:** [src/mcp/client/session.py:398-422]()

## Resource and Prompt Requests

### Resources
Resources represent data exposed by the server via URIs.
- `list_resources(cursor=...)`: Retrieves available resources [src/mcp/client/client.py:270-279]().
- `read_resource(uri)`: Fetches the content for a specific URI [src/mcp/client/client.py:288-298]().

### Prompts
Prompts are reusable templates for LLM interactions.
- `list_prompts(cursor=...)`: Returns available templates [src/mcp/client/client.py:243-252]().
- `get_prompt(name, arguments)`: Instantiates a template into a list of messages [src/mcp/client/client.py:254-268]().

**Sources:** [src/mcp/client/client.py:243-298](), [tests/server/mcpserver/test_integration.py:123-177]()

## Pagination Support

List methods support cursor-based pagination via `PaginatedRequestParams`.

```python
# Fetch first page
result = await client.list_tools()

# Fetch subsequent pages using the next_cursor
if result.next_cursor:
    next_page = await client.list_tools(cursor=result.next_cursor)
```

The client passes the `cursor` parameter to the server, which uses it to determine the next slice of data [tests/client/test_list_methods_cursor.py:81-87]().

**Sources:** [src/mcp/client/client.py:34-34](), [tests/client/test_list_methods_cursor.py:47-96]()

## Protocol Version Negotiation

The SDK handles protocol version negotiation during the connection phase.

1. **Auto Mode**: The client first attempts a `server/discover` probe. If the server doesn't support the modern protocol (2026-07-28), it falls back to the `initialize` handshake (2025-11-25) [src/mcp/client/client.py:77-79]().
2. **Modern Protocol**: In modern mode, requests include versioning metadata in the JSON-RPC `_meta` field, such as `protocolVersion` and `clientInfo` [src/mcp/client/session.py:111-114]().
3. **Legacy Protocol**: In legacy mode, versioning is established once during the `initialize` request [src/mcp/client/session.py:77-78]().

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    
    Note over C: ConnectMode="auto"
    C->>S: server/discover
    alt Modern Server
        S-->>C: DiscoverResult (2026-07-28)
        Note over C: Use modern framing (_meta)
    else Legacy Server
        S-->>C: Error (Method Not Found)
        C->>S: initialize (2025-11-25)
        S-->>C: InitializeResult
    end
```

**Sources:** [src/mcp/client/client.py:76-80](), [src/mcp/client/session.py:103-134](), [src/mcp/client/_probe.py:1-50]()

---

# Page: Handling Server Notifications & Subscriptions

# Handling Server Notifications & Subscriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client/caching.md](docs/client/caching.md)
- [docs/handlers/subscriptions.md](docs/handlers/subscriptions.md)
- [docs/whats-new.md](docs/whats-new.md)
- [docs_src/subscriptions/tutorial001.py](docs_src/subscriptions/tutorial001.py)
- [docs_src/subscriptions/tutorial002.py](docs_src/subscriptions/tutorial002.py)
- [examples/snippets/clients/oauth_client.py](examples/snippets/clients/oauth_client.py)
- [examples/snippets/clients/streamable_basic.py](examples/snippets/clients/streamable_basic.py)
- [examples/snippets/clients/url_elicitation_client.py](examples/snippets/clients/url_elicitation_client.py)
- [examples/snippets/pyproject.toml](examples/snippets/pyproject.toml)
- [examples/stories/subscriptions/README.md](examples/stories/subscriptions/README.md)
- [examples/stories/subscriptions/client.py](examples/stories/subscriptions/client.py)
- [src/mcp/server/subscriptions.py](src/mcp/server/subscriptions.py)
- [src/mcp/shared/_httpx_utils.py](src/mcp/shared/_httpx_utils.py)
- [tests/client/test_client_caching.py](tests/client/test_client_caching.py)
- [tests/client/test_http_unicode.py](tests/client/test_http_unicode.py)
- [tests/client/test_notification_response.py](tests/client/test_notification_response.py)
- [tests/client/test_subscriptions.py](tests/client/test_subscriptions.py)
- [tests/docs_src/test_caching.py](tests/docs_src/test_caching.py)
- [tests/docs_src/test_subscriptions.py](tests/docs_src/test_subscriptions.py)

</details>



## Purpose and Scope

This page documents how MCP clients receive and handle notifications and real-time event streams from servers. Server notifications are one-way messages that do not expect a response, used for logging, progress updates, and state change events.

With the 2026-07-28 protocol revision (v2), the SDK introduces a formal **Subscriptions** API (`subscriptions/listen`) that replaces legacy server-initiated requests. This page covers both the standard JSON-RPC notifications and the modern subscription-based event streams.

**Sources:** [src/mcp/client/session.py:1-519](), [src/mcp/shared/session.py:1-519](), [docs/whats-new.md:1-47]()

## Notification Architecture

```mermaid
graph TB
    subgraph "Server-Side Entities"
        MCPServer["MCPServer / Server"]
        SubBus["SubscriptionBus<br/>(InMemorySubscriptionBus)"]
        Context["Context / ServerRequestContext"]
        
        MCPServer --> SubBus
        Context --> MCPServer
    end
    
    subgraph "Protocol Layer (JSON-RPC)"
        Notif["JSONRPCNotification"]
        ListenReq["subscriptions/listen Request"]
        ListenAck["notifications/subscriptions/acknowledged"]
        
        Context -- "notify_*()" --> Notif
        SubBus -- "publish()" --> Notif
    end
    
    subgraph "Client-Side Processing"
        ClientSession["ClientSession"]
        Dispatcher["JSONRPCDispatcher"]
        MsgHandler["message_handler callback"]
        ListenAPI["client.listen() Context Manager"]
        
        Notif --> Dispatcher
        Dispatcher --> ClientSession
        ClientSession --> MsgHandler
        ClientSession --> ListenAPI
    end

    subgraph "Event Consumers"
        Progress["progress_callback"]
        Logging["logging_callback"]
        AsyncIter["Async Iterator (ServerEvent)"]
        
        MsgHandler --> Progress
        MsgHandler --> Logging
        ListenAPI --> AsyncIter
    end
```

**Sources:** [src/mcp/client/session.py:460-479](), [src/mcp/shared/session.py:371-405](), [src/mcp/server/subscriptions.py:1-67](), [src/mcp/client/subscriptions.py:1-28]()

## Subscriptions (2026-07-28 / SEP-2575)

In the 2026-07-28 protocol, clients opt-in to server events by opening a `subscriptions/listen` stream. Unlike the 2025-11-25 era, where the server might initiate requests, the modern protocol uses a dedicated stream where the response *is* the long-lived event channel.

### The Client-Side `listen()` API

The high-level `Client` provides a `listen()` context manager that returns a `Subscription` object, which acts as an asynchronous iterator for `ServerEvent` objects.

```python
async with client.listen(
    tools_list_changed=True, 
    resource_subscriptions=["note://todo"]
) as sub:
    async for event in sub:
        match event:
            case ToolsListChanged():
                await refresh_tools()
            case ResourceUpdated(uri=uri):
                print(f"Resource {uri} changed!")
```

**Behavioral Rules:**
1. **Acknowledgement:** Entering the context manager waits for the server's `notifications/subscriptions/acknowledged` frame [tests/client/test_subscriptions.py:62-75]().
2. **Coalescing:** Duplicate pending events (e.g., multiple tool changes) coalesce into a single event to avoid overwhelming the client [tests/client/test_subscriptions.py:98-112]().
3. **Loss Handling:** If the stream ends abruptly without a graceful result, the SDK raises `SubscriptionLost` [tests/client/test_subscriptions.py:129-149]().
4. **Legacy Steering:** Calling `listen()` on a 2025-era connection raises `ListenNotSupportedError`, steering users toward legacy `subscribe_resource` methods [tests/client/test_subscriptions.py:151-160]().

**Sources:** [src/mcp/client/subscriptions.py:14-28](), [tests/client/test_subscriptions.py:1-160](), [docs/handlers/subscriptions.md:55-63]()

### Server-Side Publishing

Servers use the `SubscriptionBus` to fan out events to all active listen streams. The `MCPServer` framework provides high-level context methods for this.

| Context Method | Event Type | Purpose |
|----------------|------------|---------|
| `ctx.notify_tools_changed()` | `ToolsListChanged` | Signals tool catalog update |
| `ctx.notify_resources_changed()` | `ResourcesListChanged` | Signals resource catalog update |
| `ctx.notify_prompts_changed()` | `PromptsListChanged` | Signals prompt catalog update |
| `ctx.notify_resource_updated(uri)` | `ResourceUpdated` | Signals content change for specific URI |

**Sources:** [src/mcp/server/subscriptions.py:46-55](), [docs/handlers/subscriptions.md:7-21]()

## Response Caching & Eviction

Notifications in the 2026 era are tightly coupled with the client's response cache. When a notification arrives via a `listen()` stream, the `Client` automatically evicts stale entries from its cache before the application sees the event.

* **List Changes:** A `tools/list_changed` notification evicts all cached `tools/list` results.
* **Resource Updates:** A `resources/updated` notification evicts the cached `resources/read` result for that specific URI [docs/client/caching.md:56-59]().

**Sources:** [docs/client/caching.md:38-60](), [tests/client/test_client_caching.py:95-108]()

## Standard Notifications (JSON-RPC)

Standard notifications continue to function for metadata like logging and progress, which are not part of the state-change subscription system.

### Progress Notifications

Progress reporting uses a `progressToken` to correlate updates with specific requests.

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as ClientSession
    participant Server as ServerSession
    
    App->>Client: call_tool(..., progress_callback=cb)
    Client->>Server: call_tool Request (id: 42, meta: {progressToken: 42})
    Server->>Client: Progress Notification (token: 42, progress: 50)
    Client->>App: cb(50, 100, "message")
    Server->>Client: call_tool Result (id: 42)
```

**Implementation:** The client automatically sets the `progressToken` to match the `request_id` [src/mcp/shared/session.py:233-290]().

**Sources:** [src/mcp/shared/session.py:48-53](), [src/mcp/shared/session.py:384-398]()

### Logging Notifications

Servers emit logs that clients can consume via a `logging_callback` registered on the `ClientSession`.

```python
async def logging_callback(params: types.LoggingMessageNotificationParams):
    print(f"[{params.level}] {params.data}")

session = ClientSession(read, write, logging_callback=logging_callback)
```

**Sources:** [src/mcp/client/session.py:46-47](), [src/mcp/server/session.py:206-223]()

## Summary of Notification Types

| Type | Protocol Era | SDK API | Purpose |
|------|--------------|---------|---------|
| **Logging** | All | `logging_callback` | Server log streams |
| **Progress** | All | `progress_callback` | Incremental request status |
| **List Changed** | 2025 | `message_handler` | Legacy state change signal |
| **Subscriptions** | 2026 | `client.listen()` | Modern, filtered state changes |
| **Cancellation** | All | Internal | Stops in-flight requests |

**Sources:** [src/mcp/types.py:1-100](), [docs/whats-new.md:3-47](), [src/mcp/server/subscriptions.py:1-23]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client/oauth-clients.md](docs/client/oauth-clients.md)
- [docs_src/identity_assertion/__init__.py](docs_src/identity_assertion/__init__.py)
- [docs_src/identity_assertion/tutorial001.py](docs_src/identity_assertion/tutorial001.py)
- [docs_src/identity_assertion/tutorial002.py](docs_src/identity_assertion/tutorial002.py)
- [docs_src/oauth_clients/tutorial002.py](docs_src/oauth_clients/tutorial002.py)
- [examples/stories/README.md](examples/stories/README.md)
- [examples/stories/_shared/auth.py](examples/stories/_shared/auth.py)
- [examples/stories/identity_assertion/README.md](examples/stories/identity_assertion/README.md)
- [examples/stories/identity_assertion/__init__.py](examples/stories/identity_assertion/__init__.py)
- [examples/stories/identity_assertion/client.py](examples/stories/identity_assertion/client.py)
- [examples/stories/oauth_client_credentials/client.py](examples/stories/oauth_client_credentials/client.py)
- [src/mcp/client/auth/__init__.py](src/mcp/client/auth/__init__.py)
- [src/mcp/client/auth/exceptions.py](src/mcp/client/auth/exceptions.py)
- [src/mcp/client/auth/extensions/__init__.py](src/mcp/client/auth/extensions/__init__.py)
- [src/mcp/client/auth/extensions/client_credentials.py](src/mcp/client/auth/extensions/client_credentials.py)
- [src/mcp/client/auth/oauth2.py](src/mcp/client/auth/oauth2.py)
- [src/mcp/client/auth/utils.py](src/mcp/client/auth/utils.py)
- [src/mcp/shared/auth.py](src/mcp/shared/auth.py)
- [src/mcp/shared/auth_utils.py](src/mcp/shared/auth_utils.py)
- [tests/client/auth/extensions/test_client_credentials.py](tests/client/auth/extensions/test_client_credentials.py)
- [tests/client/test_auth.py](tests/client/test_auth.py)
- [tests/docs_src/test_oauth_clients.py](tests/docs_src/test_oauth_clients.py)
- [tests/interaction/auth/test_lifecycle.py](tests/interaction/auth/test_lifecycle.py)

</details>



This page documents the client-side OAuth 2.1 authentication implementation for connecting to protected MCP servers. It covers the `OAuthClientProvider` class, token management, the discovery chain (WWW-Authenticate → Protected Resource Metadata → OAuth Authorization Server Metadata), and integration with `httpx2.AsyncClient`.

**Note**: For server-side authentication (implementing a protected MCP server), see [7. Server-Side Authentication]().

## Purpose and Scope

The MCP Python SDK implements OAuth 2.1 authorization code flow with PKCE for client authentication. When an MCP client connects to a protected server, it must:

1. Discover the authorization server through a multi-step fallback chain.
2. Register as an OAuth client (via CIMD or DCR).
3. Obtain access tokens through the authorization code grant or specialized extensions.
4. Refresh tokens when they expire.
5. Handle step-up authentication when additional scopes are required.

This authentication system follows [RFC 9728 (Protected Resource Metadata)](https://datatracker.ietf.org/doc/html/rfc9728), [RFC 8414 (OAuth 2.0 Authorization Server Metadata)](https://datatracker.ietf.org/doc/html/rfc8414), and the [MCP Authorization Specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization).

Sources: [src/mcp/client/auth/oauth2.py:1-4](), [src/mcp/client/auth/utils.py:61-95]()

## Core Components

### OAuthClientProvider

The `OAuthClientProvider` class orchestrates the entire OAuth flow. It implements `httpx2.Auth` for seamless integration with `httpx2.AsyncClient`.

**Key responsibilities**:
- Manages the discovery chain for authorization server metadata. [src/mcp/client/auth/oauth2.py:284-315]()
- Handles client registration (CIMD or DCR). [src/mcp/client/auth/oauth2.py:326-368]()
- Performs PKCE-secured authorization code exchange. [src/mcp/client/auth/oauth2.py:370-419]()
- Stores and refreshes tokens. [src/mcp/client/auth/oauth2.py:532-557]()
- Validates protected resource metadata. [src/mcp/client/auth/oauth2.py:284-301]()

**Initialization parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `server_url` | `str` | MCP server URL being accessed. |
| `client_metadata` | `OAuthClientMetadata` | Client application metadata (name, redirect URIs). |
| `storage` | `TokenStorage` | Protocol for persisting tokens and client info. |
| `redirect_handler` | `Callable` | Opens browser for user authorization. |
| `callback_handler` | `Callable` | Receives authorization code from callback. |
| `client_metadata_url` | `str \| None` | HTTPS URL for Client ID Metadata Document (CIMD). |

Sources: [src/mcp/client/auth/oauth2.py:255-274](), [src/mcp/client/auth/oauth2.py:92-101]()

### OAuthContext

The `OAuthContext` class (accessed via `provider.context`) maintains state during authentication:

**State management**:
- `current_tokens`: `OAuthToken | None` - Current access/refresh tokens.
- `token_expiry_time`: `float | None` - Calculated expiration timestamp.
- `client_info`: `OAuthClientInformationFull | None` - Registered client credentials.
- `oauth_metadata`: `OAuthMetadata | None` - Authorization server capabilities.
- `protected_resource_metadata`: `ProtectedResourceMetadata | None` - Resource server metadata.

**Methods**:
- `is_token_valid()`: Checks if access token is not expired [src/mcp/client/auth/oauth2.py:134-140]().
- `can_refresh_token()`: Checks if refresh token is available [src/mcp/client/auth/oauth2.py:142-144]().
- `clear_tokens()`: Removes token data from context [src/mcp/client/auth/oauth2.py:146-149]().
- `get_resource_url()`: Returns canonical resource URL for token requests per RFC 8707 [src/mcp/client/auth/oauth2.py:151-164]().

Sources: [src/mcp/client/auth/oauth2.py:98-123]()

### TokenStorage Protocol

The `TokenStorage` protocol defines the persistence interface for tokens and client information:

```python
class TokenStorage(Protocol):
    async def get_tokens(self) -> OAuthToken | None: ...
    async def set_tokens(self, tokens: OAuthToken) -> None: ...
    async def get_client_info(self) -> OAuthClientInformationFull | None: ...
    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None: ...
```

Sources: [src/mcp/client/auth/oauth2.py:77-95]()

## Discovery Chain

The client performs a multi-step discovery process with fallback mechanisms to locate the authorization server and understand its capabilities.

### Discovery Flow

```mermaid
graph TB
    Start["Client attempts request"]
    Start --> Initial["Send initial request<br/>without Authorization header"]
    
    Initial --> Check401["Response status?"]
    Check401 -->|200 OK| Success["Request succeeds"]
    Check401 -->|401 Unauthorized| WWWAuth["Extract WWW-Authenticate header"]
    
    WWWAuth --> PRMHint{"resource_metadata<br/>parameter present?"}
    
    PRMHint -->|Yes| PRMHintURL["Try PRM URL from header"]
    PRMHint -->|No| PRMPath["Try path-based PRM:<br/>{origin}/.well-known/<br/>oauth-protected-resource/{path}"]
    
    PRMHintURL --> PRMHintResult{"Success?"}
    PRMHintResult -->|No| PRMPath
    PRMHintResult -->|Yes| ParsePRM["Parse ProtectedResourceMetadata"]
    
    PRMPath --> PRMPathResult{"Success?"}
    PRMPathResult -->|No| PRMRoot["Try root PRM:<br/>{origin}/.well-known/<br/>oauth-protected-resource"]
    PRMPathResult -->|Yes| ParsePRM
    
    PRMRoot --> PRMRootResult{"Success?"}
    PRMRootResult -->|No| FallbackOAuth["Fallback: Use server URL<br/>as auth_server_url"]
    PRMRootResult -->|Yes| ParsePRM
    
    ParsePRM --> ValidateResource["Validate resource field<br/>matches server_url"]
    ValidateResource --> ExtractAuthServer["Extract authorization_servers[0]"]
    ExtractAuthServer --> OAuthDiscovery["OAuth metadata discovery"]
    FallbackOAuth --> OAuthDiscovery
    
    OAuthDiscovery --> HasPath{"auth_server_url<br/>has path?"}
    
    HasPath -->|Yes| PathBased["Try path-based URLs:<br/>1. /.well-known/oauth-authorization-server/{path}<br/>2. /.well-known/openid-configuration/{path}<br/>3. {path}/.well-known/openid-configuration"]
    HasPath -->|No| RootBased["Try root URLs:<br/>1. /.well-known/oauth-authorization-server<br/>2. /.well-known/openid-configuration"]
    
    PathBased --> OAuthResult{"Success?"}
    RootBased --> OAuthResult
    
    OAuthResult -->|No| FallbackEndpoints["Use fallback endpoints:<br/>/authorize, /token, /register"]
    OAuthResult -->|Yes| ParseOAuth["Parse OAuthMetadata"]
    
    ParseOAuth --> ClientReg["Client registration"]
    FallbackEndpoints --> ClientReg
    
    ClientReg --> Authorize["Authorization code grant"]
    Authorize --> Token["Token exchange"]
    Token --> Retry["Retry original request<br/>with Authorization: Bearer {token}"]
    Retry --> Success
```

**Discovery URL Priority**:

1. **Protected Resource Metadata** (RFC 9728):
   - WWW-Authenticate header `resource_metadata` parameter (highest priority). [src/mcp/client/auth/utils.py:79-80]()
   - Path-based: `https://server/.well-known/oauth-protected-resource/path/to/mcp`. [src/mcp/client/auth/utils.py:87-89]()
   - Root-based: `https://server/.well-known/oauth-protected-resource`. [src/mcp/client/auth/utils.py:92]()

2. **OAuth Authorization Server Metadata** (RFC 8414):
   - If `auth_server_url` has a path, the SDK tries RFC 8414 and OIDC fallbacks including `/.well-known/oauth-authorization-server/{path}`, `/.well-known/openid-configuration/{path}`, and `{path}/.well-known/openid-configuration`. [src/mcp/client/auth/utils.py:175-182]()
   - If no path, it tries root-based `/.well-known/oauth-authorization-server` and `/.well-known/openid-configuration`. [src/mcp/client/auth/utils.py:186-189]()

Sources: [src/mcp/client/auth/utils.py:61-95](), [src/mcp/client/auth/utils.py:156-193]()

## PKCE Security

All authorization flows use PKCE (Proof Key for Code Exchange) per OAuth 2.1 requirements.

### PKCEParameters Generation

The `PKCEParameters.generate()` method creates:
- `code_verifier`: 128-character random string using `[A-Za-z0-9-._~]`.
- `code_challenge`: Base64url-encoded SHA-256 hash of code_verifier (no padding).

```mermaid
sequenceDiagram
    participant Client as OAuthClientProvider
    participant PKCE as PKCEParameters
    participant Browser as User Browser
    participant AS as Authorization Server
    
    Client->>PKCE: generate()
    PKCE->>PKCE: code_verifier = random(128)
    PKCE->>PKCE: code_challenge = base64url(sha256(verifier))
    PKCE-->>Client: (code_verifier, code_challenge)
    
    Client->>Browser: /authorize?code_challenge={challenge}&<br/>code_challenge_method=S256
    Browser->>AS: User authorizes
    AS-->>Browser: Redirect with code
    Browser-->>Client: authorization_code
    
    Client->>AS: POST /token<br/>code={authorization_code}<br/>code_verifier={verifier}
    AS->>AS: Verify: sha256(verifier) == challenge
    AS-->>Client: access_token, refresh_token
```

Sources: [src/mcp/client/auth/oauth2.py:62-74]()

## OAuth Extensions

The SDK provides extensions for machine-to-machine (M2M) authentication flows, bypassing user interaction.

### ClientCredentialsOAuthProvider

Used when you already have a `client_id` and `client_secret`. It skips dynamic registration and user redirection by providing a `_fixed_client_info`. [src/mcp/client/auth/extensions/client_credentials.py:71-78]()

```python
provider = ClientCredentialsOAuthProvider(
    server_url="https://api.example.com",
    storage=my_token_storage,
    client_id="my-client-id",
    client_secret="my-client-secret",
)
```

Sources: [src/mcp/client/auth/extensions/client_credentials.py:25-79]()

### PrivateKeyJWTOAuthProvider

Used for authentication with private keys, often in workload identity federation. It uses an `assertion_provider` callback to generate or retrieve a JWT. [src/mcp/client/auth/extensions/client_credentials.py:223-239]()

**Signed JWT Parameters**:
The `SignedJWTParameters` class helps create assertions signed by the SDK:

```python
jwt_params = SignedJWTParameters(
    issuer="my-client-id",
    subject="my-client-id",
    signing_key=private_key_pem,
)
provider = PrivateKeyJWTOAuthProvider(
    server_url="https://api.example.com",
    storage=my_token_storage,
    client_id="my-client-id",
    assertion_provider=jwt_params.create_assertion_provider(),
)
```

Sources: [src/mcp/client/auth/extensions/client_credentials.py:140-167](), [src/mcp/client/auth/extensions/client_credentials.py:169-184]()

### Identity Assertion (SEP-990)

The SDK supports the **Identity Assertion JWT Authorization Grant** (SEP-990). This flow allows a client to present a JWT (ID-JAG) to an authorization server to obtain an access token without user interaction, typically for enterprise service-to-service communication.

The `RFC7523OAuthClientProvider` (now deprecated in favor of `PrivateKeyJWTOAuthProvider` or `ClientCredentialsOAuthProvider`) specifically handled the `urn:ietf:params:oauth:grant-type:jwt-bearer` grant type. [src/mcp/client/auth/extensions/client_credentials.py:269-271]()

Sources: [src/mcp/shared/auth.py:5-6](), [src/mcp/client/auth/extensions/client_credentials.py:7-8]()

## Token Management

### Obtaining Tokens

The provider manages the token lifecycle. Access tokens are obtained via the authorization code grant or client credentials grant.

**Token Response** (`OAuthToken`):
- `access_token`: Bearer token for API requests.
- `expires_in`: Lifetime in seconds.
- `refresh_token`: Optional, for obtaining new access tokens.

Sources: [src/mcp/shared/auth.py:9-16]()

### Token Expiration and Refresh

The provider calculates expiration using `calculate_token_expiry`. [src/mcp/shared/auth_utils.py:68-81]() It automatically refreshes tokens when `is_token_valid()` is false but `can_refresh_token()` is true. [src/mcp/client/auth/oauth2.py:532-557]()

Sources: [src/mcp/shared/auth_utils.py:68-81](), [src/mcp/client/auth/oauth2.py:134-144]()

### Resource Parameter (RFC 8707)

The `resource` parameter specifies the target resource server.
- Included if `protected_resource_metadata` exists. [src/mcp/client/auth/oauth2.py:174-175]()
- Included if protocol version ≥ `2025-06-18`. [src/mcp/client/auth/oauth2.py:181]()

Sources: [src/mcp/client/auth/oauth2.py:166-182]()

## Authentication Methods

The SDK supports multiple authentication methods for the token endpoint:

1. **`client_secret_basic`**: Credentials in the `Authorization` header (Basic Auth). [src/mcp/client/auth/oauth2.py:203-207]()
2. **`client_secret_post`**: Credentials in the POST body. [src/mcp/client/auth/oauth2.py:209-211]()
3. **`private_key_jwt`**: Assertion-based authentication. [src/mcp/client/auth/oauth2.py:213-215]()
4. **`none`**: Public clients (CIMD). [src/mcp/client/auth/oauth2.py:217-219]()

Sources: [src/mcp/client/auth/oauth2.py:183-221]()

## Client Registration

The SDK supports two registration patterns:

1. **Client ID Metadata Document (CIMD)**: Uses an HTTPS URL as the `client_id`. Enabled if the server supports it and a `client_metadata_url` is provided. [src/mcp/client/auth/oauth2.py:330-348]()
2. **Dynamic Client Registration (DCR)**: Performs a POST to the `registration_endpoint` to obtain credentials. [src/mcp/client/auth/oauth2.py:350-368]()

Sources: [src/mcp/client/auth/utils.py:116-131](), [src/mcp/client/auth/oauth2.py:330-368]()

## Integration with httpx2

`OAuthClientProvider` implements the `httpx2.Auth` protocol, enabling seamless integration with `httpx2.AsyncClient`.

```python
async with httpx2.AsyncClient(auth=provider) as client:
    # Provider handles discovery, registration, and token management
    response = await client.get("https://api.example.com/v1/mcp")
```

The provider handles:
- Injecting `Authorization: Bearer {token}`. [src/mcp/client/auth/oauth2.py:421-435]()
- Handling `401 Unauthorized` by initiating discovery/authorization. [src/mcp/client/auth/oauth2.py:441-459]()
- Handling `403 Forbidden` for step-up authentication (insufficient scope). [src/mcp/client/auth/oauth2.py:461-482]()

Sources: [src/mcp/client/auth/oauth2.py:421-482]()

---

# Page: ClientSessionGroup

# ClientSessionGroup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/client/session_group.py](src/mcp/client/session_group.py)
- [src/mcp/client/stdio.py](src/mcp/client/stdio.py)
- [tests/client/test_session_group.py](tests/client/test_session_group.py)

</details>



`ClientSessionGroup` is a high-level client abstraction designed to manage multiple concurrent MCP server connections. It aggregates capabilities—tools, resources, and prompts—from all connected servers into a single interface, while providing mechanisms to handle naming collisions that may occur across different servers.

[src/mcp/client/session_group.py:1-7]()

## Architecture and Data Flow

The `ClientSessionGroup` maintains a registry of all discovered components and maps them back to their originating `ClientSession`. This allows a unified call to `call_tool` or `read_resource` to be routed to the correct server connection.

### Component Aggregation Diagram

This diagram illustrates how `ClientSessionGroup` acts as an aggregator between the "Natural Language Space" (where an LLM or user requests a tool by name) and the "Code Entity Space" (the specific `ClientSession` and transport).

"Component Aggregation and Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / LLM Request"]
    end

    subgraph "ClientSessionGroup (Aggregator)"
        CSG["ClientSessionGroup"]
        TMap["_tool_to_session: dict[str, ClientSession]"]
        PMap["_prompts: dict[str, Prompt]"]
        RMap["_resources: dict[str, Resource]"]
    end

    subgraph "Code Entity Space (Server Connections)"
        S1["ClientSession (Server A)"]
        S2["ClientSession (Server B)"]
        T1["stdio_client / sse_client"]
        T2["streamable_http_client"]
    end

    User -->| "call_tool('server_a_tool')" | CSG
    CSG --> TMap
    TMap -->| "Lookup Session" | S1
    S1 --> T1
    
    CSG -->| "Aggregates" | PMap
    CSG -->| "Aggregates" | RMap
    PMap -.-> S1
    PMap -.-> S2
```
Sources: [src/mcp/client/session_group.py:112-120](), [src/mcp/client/session_group.py:203-204]()

## Connection Management

Connecting to a server via the group requires defining `ServerParameters` (specifying the transport) and `ClientSessionParameters` (specifying session-level callbacks).

### Server Parameter Types
| Class | Purpose | Key Fields |
|-------|---------|------------|
| `StdioServerParameters` | Local process communication | `command`, `args`, `env` |
| `SseServerParameters` | Server-Sent Events | `url`, `headers`, `timeout` |
| `StreamableHttpParameters` | Stateful HTTP connections | `url`, `headers`, `terminate_on_close` |

Sources: [src/mcp/client/session_group.py:32-67](), [src/mcp/client/stdio.py:93-111]()

### Session Initialization Flow
When `connect_to_server` is called, the group performs the following:
1. Establishes the transport-specific connection (e.g., `stdio_client`).
2. Initializes a `ClientSession`.
3. Performs the MCP initialization handshake.
4. Lists all tools, resources, and prompts from the server.
5. Applies the `component_name_hook` to resolve naming and adds them to the internal registries.

"Session Establishment Flow"
```mermaid
sequenceDiagram
    participant App as Application
    participant CSG as ClientSessionGroup
    participant S as ClientSession
    participant T as Transport (stdio/sse/http)

    App->>CSG: connect_to_server(params)
    CSG->>T: Create Transport
    CSG->>S: Initialize ClientSession(transport)
    S->>S: initialize() Handshake
    CSG->>S: list_tools()
    CSG->>S: list_resources()
    CSG->>S: list_prompts()
    CSG->>CSG: _component_name_hook(name, info)
    CSG->>App: Connection Ready
```
Sources: [src/mcp/client/session_group.py:255-300](), [tests/client/test_session_group.py:107-143]()

## Naming Collision Handling

Since multiple servers might define a tool with the same name (e.g., `read_file`), `ClientSessionGroup` uses a `_component_name_hook` to namespace components.

- **Type**: `Callable[[str, types.Implementation], str]`
- **Logic**: It receives the original component name and the server's `Implementation` info (name/version), returning a unique string.
- **Default**: If no hook is provided, the original name is used, and subsequent servers with the same name will overwrite previous entries in the registry.

Example hook implementation:
```python
def name_fn(name, server_info):
    return f"{server_info.name}_{name}"

group = ClientSessionGroup(component_name_hook=name_fn)
```
Sources: [src/mcp/client/session_group.py:96-102](), [src/mcp/client/session_group.py:125-126]()

## Resource Lifecycle and Cleanup

`ClientSessionGroup` manages resources using `contextlib.AsyncExitStack`. It maintains a global exit stack for the group itself and individual exit stacks for each session to ensure that transport processes (like `stdio` subprocesses) and HTTP connections are closed cleanly.

### Key Methods
- `__aenter__` / `__aexit__`: Manages the lifecycle of the group and its owned `AsyncExitStack`. [src/mcp/client/session_group.py:150-172]()
- `connect_to_server`: Establishes a new connection and registers it for cleanup. [src/mcp/client/session_group.py:255-275]()
- `disconnect_from_server`: Removes a server's components from the registries and closes its specific session stack. [src/mcp/client/session_group.py:324-345]()

### Core API for Operations
| Method | Description | Source |
|--------|-------------|--------|
| `call_tool(name, ...)` | Routes a tool call to the appropriate session. | [src/mcp/client/session_group.py:194-215]() |
| `read_resource(uri, ...)` | Reads a resource from a specific server. | [src/mcp/client/session_group.py:217-234]() |
| `get_prompt(name, ...)` | Retrieves a prompt template by its aggregated name. | [src/mcp/client/session_group.py:236-253]() |

Sources: [src/mcp/client/session_group.py:194-253](), [tests/client/test_session_group.py:177-200]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/client/__main__.py](src/mcp/client/__main__.py)
- [src/mcp/client/sse.py](src/mcp/client/sse.py)
- [src/mcp/client/streamable_http.py](src/mcp/client/streamable_http.py)
- [src/mcp/server/sse.py](src/mcp/server/sse.py)
- [src/mcp/server/stdio.py](src/mcp/server/stdio.py)
- [src/mcp/server/streamable_http.py](src/mcp/server/streamable_http.py)
- [src/mcp/shared/memory.py](src/mcp/shared/memory.py)
- [tests/client/test_logging_callback.py](tests/client/test_logging_callback.py)
- [tests/shared/test_sse.py](tests/shared/test_sse.py)
- [tests/shared/test_streamable_http.py](tests/shared/test_streamable_http.py)

</details>



## Purpose and Scope

The transport layer provides the communication backbone for MCP, abstracting network protocols into a uniform interface based on memory object streams. This layer enables MCP clients and servers to exchange JSON-RPC messages over different communication channels (stdio, SSE, HTTP) without requiring protocol-aware code in the application layer.

This page covers the general transport architecture, memory stream abstraction, and the `SessionMessage` envelope format. For implementation details of specific transports, see:
- [STDIO Transport](#4.1) — Process-based communication via standard I/O.
- [SSE Transport](#4.2) — Server-Sent Events with asymmetric HTTP POST.
- [StreamableHTTP Transport](#4.3) — Bidirectional HTTP with resumability and session management.
- [Transport Security & Configuration](#4.4) — DNS rebinding protection and request validation.

For information about session management and message handling above the transport layer, see [Client & ClientSession API](#3.1) and [ServerSession Management](#6.2).

## Transport Abstraction Model

The transport layer uses **memory object streams** (primarily from the `anyio` library) to decouple message exchange from the underlying network protocol. All transports expose the same interface: a pair of streams for reading and writing `SessionMessage` objects.

### Memory Stream Architecture

```mermaid
graph TB
    subgraph "Application Space"
        APP["Application Logic<br/>(ClientSession / ServerSession)"]
    end
    
    subgraph "Transport Abstraction (Code Entities)"
        READ_STREAM["ContextReceiveStream[SessionMessage | Exception]<br/>(mcp.shared._context_streams)"]
        WRITE_STREAM["ContextSendStream[SessionMessage]<br/>(mcp.shared._context_streams)"]
        SESSION_MSG["SessionMessage<br/>(mcp.shared.message)"]
    end
    
    subgraph "Transport Implementations (Code Entities)"
        STDIO["stdio_client()<br/>stdio_server()"]
        SSE["sse_client()<br/>SseServerTransport"]
        HTTP["StreamableHTTPTransport<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Physical Layer"
        STDIO_IO["stdin / stdout pipes"]
        SSE_NET["HTTP GET (SSE)<br/>HTTP POST (messages)"]
        HTTP_NET["HTTP POST (requests)<br/>HTTP GET (server messages)"]
    end
    
    APP --> READ_STREAM
    APP --> WRITE_STREAM
    
    READ_STREAM --> SESSION_MSG
    WRITE_STREAM --> SESSION_MSG
    
    SESSION_MSG --> STDIO
    SESSION_MSG --> SSE
    SESSION_MSG --> HTTP
    
    STDIO --> STDIO_IO
    SSE --> SSE_NET
    HTTP --> HTTP_NET
```

**Sources:** [src/mcp/client/sse.py:62-63](), [src/mcp/server/sse.py:138-139](), [src/mcp/client/streamable_http.py:35-36](), [src/mcp/server/stdio.py:181-182]()

### Stream Interface Contract

All transport implementations provide a consistent stream interface, typically created via `create_context_streams`:

| Stream | Type | Direction | Contents |
|--------|------|-----------|----------|
| **read_stream** | `ContextReceiveStream[SessionMessage \| Exception]` | Incoming | Messages received from remote peer, or exceptions (validation/network) |
| **write_stream** | `ContextSendStream[SessionMessage]` | Outgoing | Messages to send to remote peer |

The application layer (sessions) reads from `read_stream` and writes to `write_stream`. The transport implementation handles serialization, network I/O, and error recovery.

**Sources:** [src/mcp/shared/_context_streams.py:1-20](), [src/mcp/server/stdio.py:181-182](), [src/mcp/client/sse.py:62-63]()

## SessionMessage Envelope

The `SessionMessage` class wraps JSON-RPC messages. This envelope format is consistent across all transports, ensuring that protocol-level concerns (like request context) can be attached without modifying the core message.

### SessionMessage Structure

```mermaid
graph LR
    SESSION["mcp.shared.message.SessionMessage"]
    MESSAGE["message: JSONRPCMessage"]
    METADATA["metadata: ClientMessageMetadata | ServerMessageMetadata?"]
    
    MESSAGE_TYPES["JSONRPCRequest<br/>JSONRPCResponse<br/>JSONRPCNotification<br/>JSONRPCError"]
    
    META_FIELDS["request_context<br/>(Starlette Request/Scope)"]
    
    SESSION --> MESSAGE
    SESSION --> METADATA
    MESSAGE --> MESSAGE_TYPES
    METADATA --> META_FIELDS
```

**Sources:** [src/mcp/shared/message.py:39-48](), [src/mcp/client/streamable_http.py:23-26]()

### Key Components

*   **JSONRPCMessage**: A Pydantic union type containing `JSONRPCRequest`, `JSONRPCResponse`, `JSONRPCError`, or `JSONRPCNotification`.
*   **Metadata**: `ServerMessageMetadata` is attached to incoming messages by server-side transports (like SSE). It can contain a `request_context` providing access to the underlying ASGI scope or HTTP request.

**Sources:** [src/mcp/shared/message.py:47-48](), [src/mcp/server/sse.py:59-61]()

## Transport Integration Points

### Client-Side Usage

Client transports are typically implemented as async context managers. For example, the `sse_client` and `stdio_client` yield a stream pair:

```python
# SSE client example
async with sse_client(url) as (read_stream, write_stream):
    async with ClientSession(read_stream, write_stream) as session:
        await session.initialize()
```

The transport manages the lifecycle of the connection, including `sse_reader` and `post_writer` tasks that bridge the network to the memory streams.

**Sources:** [src/mcp/client/sse.py:30-158](), [src/mcp/client/stdio.py:37-45]()

### Server-Side Usage

Server transports integrate with ASGI frameworks (like Starlette) or standard process pipes.

*   **SseServerTransport**: Provides `connect_sse` (for the GET stream) and `handle_post_message` (for client-to-server POSTs).
*   **stdio_server**: Uses `anyio.wrap_file` to wrap claimed `sys.stdin` and `sys.stdout` into async streams while isolating descriptors.
*   **StreamableHTTPServerTransport**: Handles JSON-RPC messages in HTTP POST requests with SSE streaming and resumability support via an `EventStore`.

**Sources:** [src/mcp/server/sse.py:64-73](), [src/mcp/server/stdio.py:162-180](), [src/mcp/server/streamable_http.py:142-147]()

## Choosing a Transport

| Transport | Use Case | Connection Model | Resumability |
|-----------|----------|------------------|--------------|
| **stdio** | Local tools, CLI, Claude Desktop | Process pipes (stdin/stdout) | No |
| **SSE** | Web dashboards, browser clients | Long-lived GET + POST | No |
| **StreamableHTTP** | Production APIs, microservices | HTTP POST + GET | Yes (Event Store) |

**stdio**: Best for local development and desktop integrations where the server is a subprocess. It uses descriptor isolation to prevent stray output from corrupting the wire.
**SSE**: A standard choice for server-to-client streaming in web environments, using an asymmetric GET/POST pattern.
**StreamableHTTP**: The recommended production transport. It uses `mcp-session-id` and `last-event-id` headers to support session resumption and reconnection logic.

**Sources:** [src/mcp/server/stdio.py:163-168](), [src/mcp/client/sse.py:31-39](), [src/mcp/client/streamable_http.py:89-106]()

## Transport-Agnostic Session Design

The `ClientSession` and `ServerSession` classes are designed to be transport-agnostic. They interact only with `read_stream` and `write_stream`.

```mermaid
graph TB
    subgraph "Protocol Layer (Agnostic)"
        CLIENT["ClientSession"]
        SERVER["ServerSession"]
        BASE["BaseSession"]
    end
    
    subgraph "Abstraction"
        STREAMS["MemoryObjectStreams<br/>(ContextSend/Receive)"]
    end
    
    subgraph "Implementations"
        STDIO["stdio"]
        SSE["sse"]
        HTTP["streamable_http"]
    end
    
    CLIENT --> BASE
    SERVER --> BASE
    BASE --> STREAMS
    STREAMS -.-> STDIO
    STREAMS -.-> SSE
    STREAMS -.-> HTTP
```

This separation ensures that transport-specific logic (like stdio's `_claim_fd` or SSE's endpoint announcement) does not leak into the protocol handling logic.

**Sources:** [src/mcp/server/stdio.py:106-118](), [src/mcp/client/sse.py:62-63](), [src/mcp/client/streamable_http.py:45-47]()

## Error Handling & Cleanup

Transports are responsible for propagating network and validation errors through the `read_stream`.

*   **Validation Errors**: If a transport receives malformed JSON, it validates the message using `jsonrpc_message_adapter` and sends any resulting `Exception` into the `read_stream`.
*   **Cleanup**: Transports use `try...finally` blocks to ensure that stream writers are closed (e.g., `read_stream_writer.aclose()`) and descriptors are restored (e.g., `_restore_fd`).

**Sources:** [src/mcp/client/sse.py:98-102](), [src/mcp/client/sse.py:116](), [src/mcp/server/stdio.py:94-103]()

## Next Steps

- [STDIO Transport](#4.1) — Local process communication.
- [SSE Transport](#4.2) — Server-Sent Events implementation.
- [StreamableHTTP Transport](#4.3) — Resumable production transport.
- [Transport Security & Configuration](#4.4) — Security settings and middleware.

---

# Page: STDIO Transport

# STDIO Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get-started/real-host.md](docs/get-started/real-host.md)
- [docs/handlers/logging.md](docs/handlers/logging.md)
- [docs/run/index.md](docs/run/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/mcp/client/__main__.py](src/mcp/client/__main__.py)
- [src/mcp/client/sse.py](src/mcp/client/sse.py)
- [src/mcp/os/win32/utilities.py](src/mcp/os/win32/utilities.py)
- [src/mcp/server/sse.py](src/mcp/server/sse.py)
- [src/mcp/server/stdio.py](src/mcp/server/stdio.py)
- [src/mcp/shared/memory.py](src/mcp/shared/memory.py)
- [tests/client/test_input_required.py](tests/client/test_input_required.py)
- [tests/client/test_logging_callback.py](tests/client/test_logging_callback.py)
- [tests/client/test_stdio.py](tests/client/test_stdio.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/interaction/lowlevel/test_timeouts.py](tests/interaction/lowlevel/test_timeouts.py)
- [tests/interaction/transports/test_stdio.py](tests/interaction/transports/test_stdio.py)
- [tests/shared/test_sse.py](tests/shared/test_sse.py)
- [tests/transports/stdio/test_lifecycle.py](tests/transports/stdio/test_lifecycle.py)
- [tests/transports/stdio/test_windows.py](tests/transports/stdio/test_windows.py)

</details>



## Overview

The STDIO transport enables MCP communication between a client and server through standard input/output streams. This is the primary transport mechanism for local process communication where a client spawns a server as a subprocess and communicates via stdin/stdout pipes using newline-delimited JSON-RPC messages [src/mcp/server/stdio.py:1-12](), [src/mcp/client/stdio.py:1-12]().

STDIO transport is ideal for:
- Desktop application integrations (e.g., Claude Desktop) [docs/run/index.md:124-132]().
- Command-line tools and local scripts [docs/run/index.md:11-12]().
- Local development using the MCP Inspector [docs/run/index.md:103-109]().

Sources: [src/mcp/server/stdio.py:1-12](), [src/mcp/client/stdio.py:1-12](), [docs/run/index.md:11-132]()

## Architecture

### Process Model

```mermaid
graph TB
    subgraph "Client Process"
        ClientApp["Client Application"]
        stdio_client["stdio_client()"]
        ClientSession["ClientSession"]
    end
    
    subgraph "Subprocess Communication"
        StdinPipe["stdin pipe (fd 0)"]
        StdoutPipe["stdout pipe (fd 1)"]
    end
    
    subgraph "Server Process (spawned)"
        stdio_server["stdio_server()"]
        ServerSession["ServerSession"]
        ServerApp["Server Implementation"]
    end
    
    ClientApp --> stdio_client
    stdio_client --> ClientSession
    ClientSession -->|"JSON-RPC messages"| StdinPipe
    StdoutPipe -->|"JSON-RPC messages"| ClientSession
    
    StdinPipe --> stdio_server
    stdio_server --> ServerSession
    ServerSession --> ServerApp
    ServerApp --> ServerSession
    ServerSession --> stdio_server
    stdio_server --> StdoutPipe
    
    stdio_client -.->|"spawns via _create_platform_compatible_process"| stdio_server
```

**Diagram: STDIO Transport Process Architecture**

The client establishes bidirectional communication through pipe streams. The `stdio_server` implementation re-wraps standard streams to ensure UTF-8 encoding and platform compatibility [src/mcp/server/stdio.py:170-179]().

### Message Flow

```mermaid
sequenceDiagram
    participant Client as Client Process
    participant stdin as stdin pipe
    participant stdout as stdout pipe
    participant Server as Server Process
    
    Note over Client,Server: Process Startup
    Client->>Server: spawn subprocess (stdio_client)
    Server->>stdout: ready (streams established)
    
    Note over Client,Server: Initialization Handshake
    Client->>stdin: JSONRPCRequest(initialize)
    stdin->>Server: deliver message
    Server->>stdout: JSONRPCResponse(InitializeResult)
    stdout->>Client: deliver message
    
    Note over Client,Server: Operation
    Client->>stdin: JSONRPCRequest(tools/call)
    stdin->>Server: deliver message
    Server->>stdout: JSONRPCResponse(CallToolResult)
    stdout->>Client: deliver message
    
    Note over Client,Server: Cleanup
    Client->>Client: exit context
    Client->>Server: SIGTERM / SIGKILL (via _terminate_process_tree)
    Server->>Server: process exits
```

**Diagram: STDIO Message Exchange Sequence**

Each message is a complete JSON-RPC object serialized to a single line and terminated with a newline character [tests/interaction/transports/test_stdio.py:113-120]().

Sources: [src/mcp/server/stdio.py:184-192](), [tests/interaction/transports/test_stdio.py:113-120](), [src/mcp/client/stdio.py:284-306]()

## Server-Side Implementation

### stdio_server and Descriptor Isolation

The `stdio_server()` function is an async context manager that provides the transport layer for MCP servers. It includes a sophisticated "stream-claim" mechanism to protect the protocol wire from stray output [src/mcp/server/stdio.py:161-169]().

**Location**: [src/mcp/server/stdio.py:161]()

**Implementation Details**:
- **Descriptor Diversion**: While serving, the SDK diverts `fd 0` (stdin) to `/dev/null` and `fd 1` (stdout) to `stderr`. This ensures that stray `print()` calls or child process output do not corrupt the JSON-RPC stream [src/mcp/server/stdio.py:174-179]().
- **Private Descriptors**: The actual protocol communication is moved to private descriptors duplicated from the original `fd 0/1` before diversion [src/mcp/server/stdio.py:130-158]().
- **Stream Wrapping**: It wraps the binary buffers in `_UnownedTextWrapper` to ensure UTF-8 handling without closing the underlying system handles on garbage collection [src/mcp/server/stdio.py:52-64]().
- **Concurrency**: It runs a `stdin_reader` and `stdout_writer` concurrently using an `anyio.create_task_group` [src/mcp/server/stdio.py:207-209]().

Sources: [src/mcp/server/stdio.py:34-43](), [src/mcp/server/stdio.py:130-183](), [src/mcp/server/stdio.py:207-209]()

## Client-Side Implementation

### stdio_client and Process Management

The `stdio_client()` function manages the lifecycle of the server subprocess [src/mcp/client/stdio.py:192]().

**Cleanup Strategy**:
The SDK implements a robust cleanup strategy to prevent "zombie" processes [src/mcp/client/stdio.py:284-306]():
1. **Graceful Exit**: Attempts to close the process's stdin to trigger an orderly shutdown [src/mcp/client/stdio.py:287-291]().
2. **Termination**: If the process doesn't exit within `PROCESS_TERMINATION_TIMEOUT` (default 2s), it initiates `_terminate_process_tree` [src/mcp/client/stdio.py:296-300]().
3. **Escalation**: It sends `SIGTERM` (or equivalent) followed by `SIGKILL` if the process remains alive after the timeout [src/mcp/client/stdio.py:117-142]().
4. **Process Trees**: On POSIX, it uses process groups (`os.killpg`) to ensure children are reaped [src/mcp/os/posix/utilities.py:27-40](). On Windows, it uses Job Objects for the same purpose [src/mcp/os/win32/utilities.py:151-152]().

### StdioServerParameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `command` | `str` | The executable to run [src/mcp/client/stdio.py:34]() |
| `args` | `list[str]` | Arguments passed to the command [src/mcp/client/stdio.py:35]() |
| `env` | `dict[str, str]` | Environment variables for the subprocess [src/mcp/client/stdio.py:36]() |
| `cwd` | `str` | Working directory for the process [src/mcp/client/stdio.py:37]() |

Sources: [src/mcp/client/stdio.py:30-41](), [src/mcp/client/stdio.py:117-142](), [src/mcp/client/stdio.py:284-306]()

## Platform Specifics (Windows)

On Windows, standard async process management can be unreliable. The SDK provides `_create_platform_compatible_process` which may use `FallbackProcess` to wrap `subprocess.Popen` with async-compatible streams [src/mcp/client/stdio.py:145-189](), [src/mcp/os/win32/utilities.py:65-81]().

It also handles command normalization, ensuring that extensions like `.cmd` or `.bat` are correctly resolved for commands like `uvx` [src/mcp/os/win32/utilities.py:34-62]().

Sources: [src/mcp/client/stdio.py:145-189](), [src/mcp/os/win32/utilities.py:65-81](), [src/mcp/os/win32/utilities.py:137-163]()

## Error Handling

### Transport Errors
Errors during message parsing (e.g., invalid JSON) are captured in the `stdin_reader` and sent as exceptions into the `read_stream` [src/mcp/server/stdio.py:188-191](). This prevents a single malformed message from crashing the entire transport.

### Connection Closure
If the subprocess exits, the transport detects EOF on the streams. The `ClientSession` will subsequently raise exceptions for any pending or new requests [tests/client/test_stdio.py:74-86]().

Sources: [src/mcp/server/stdio.py:188-191](), [tests/client/test_stdio.py:74-86]()

---

# Page: SSE Transport

# SSE Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clients/sse-polling-client/mcp_sse_polling_client/main.py](examples/clients/sse-polling-client/mcp_sse_polling_client/main.py)
- [src/mcp/client/__main__.py](src/mcp/client/__main__.py)
- [src/mcp/client/sse.py](src/mcp/client/sse.py)
- [src/mcp/server/auth/middleware/bearer_auth.py](src/mcp/server/auth/middleware/bearer_auth.py)
- [src/mcp/server/sse.py](src/mcp/server/sse.py)
- [src/mcp/server/stdio.py](src/mcp/server/stdio.py)
- [src/mcp/server/transport_security.py](src/mcp/server/transport_security.py)
- [src/mcp/shared/memory.py](src/mcp/shared/memory.py)
- [tests/client/test_logging_callback.py](tests/client/test_logging_callback.py)
- [tests/interaction/transports/__init__.py](tests/interaction/transports/__init__.py)
- [tests/server/auth/middleware/test_bearer_auth.py](tests/server/auth/middleware/test_bearer_auth.py)
- [tests/server/test_sse_security.py](tests/server/test_sse_security.py)
- [tests/server/test_streamable_http_security.py](tests/server/test_streamable_http_security.py)
- [tests/server/test_transport_security.py](tests/server/test_transport_security.py)
- [tests/shared/test_sse.py](tests/shared/test_sse.py)

</details>



The SSE (Server-Sent Events) transport provides bidirectional communication between MCP clients and servers using a combination of HTTP Server-Sent Events for server-to-client streaming and HTTP POST for client-to-server messages. This transport is suitable for web-based integrations and scenarios where HTTP-based communication is preferred over stdio.

For information about other transport mechanisms, see [STDIO Transport](#4.1) and [StreamableHTTP Transport](#4.3). For transport security features shared across HTTP-based transports, see [Transport Security & Configuration](#4.4).

## Architecture Overview

The SSE transport implements bidirectional communication through two distinct HTTP channels:

1.  **Server-to-Client**: Long-lived GET request using Server-Sent Events (SSE).
2.  **Client-to-Server**: Individual HTTP POST requests to a session-specific endpoint.

**SSE Transport Communication Pattern**

```mermaid
graph TB
    Client["Client<br/>(sse_client)"]
    Server["Server<br/>(SseServerTransport)"]
    
    subgraph "Server-to-Client Stream"
        SSEConnection["SSE Connection<br/>GET /sse"]
        EndpointEvent["endpoint event<br/>POST URL with session_id"]
        MessageEvents["message events<br/>JSON-RPC messages"]
    end
    
    subgraph "Client-to-Server Messages"
        POSTEndpoint["POST /messages/<br/>?session_id={uuid}"]
        JSONRPCBody["JSON-RPC message body"]
    end
    
    subgraph "Session Management"
        SessionDict["_read_stream_writers<br/>dict[UUID, ContextSendStream]"]
        SessionID["session_id: UUID"]
    end
    
    Client -->|"1. GET request"| SSEConnection
    SSEConnection -->|"2. Send endpoint"| EndpointEvent
    EndpointEvent -->|"3. Contains"| SessionID
    Server -->|"4. Store"| SessionDict
    MessageEvents -->|"5. Stream"| Client
    
    Client -->|"6. POST messages"| POSTEndpoint
    POSTEndpoint -->|"7. Lookup"| SessionDict
    JSONRPCBody -->|"8. Forward to"| SessionDict
    
    style Client fill:none
    style Server fill:none
    style SSEConnection fill:none
    style SessionDict fill:none
```

Sources: [src/mcp/server/sse.py:64-73](), [src/mcp/server/sse.py:124-199](), [src/mcp/client/sse.py:31-53]()

## Client-Side Implementation

### sse_client Context Manager

The `sse_client()` function in [src/mcp/client/sse.py:31-165]() provides a context manager that establishes an SSE connection and returns memory object streams for bidirectional communication.

**Key Components**:

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `sse_reader` | Async task | Reads SSE events and forwards to `read_stream` |
| `post_writer` | Async task | Sends messages via HTTP POST |
| `read_stream` | MemoryObjectReceiveStream | Server messages to client |
| `write_stream` | MemoryObjectSendStream | Client messages to server |

**Function Signature**:

```python
async with sse_client(
    url: str,
    headers: dict[str, Any] | None = None,
    timeout: float = 5.0,
    sse_read_timeout: float = 300.0,
    httpx_client_factory: McpHttpClientFactory = create_mcp_http_client,
    auth: httpx2.Auth | None = None,
    on_session_created: Callable[[str], None] | None = None,
) as (read_stream, write_stream):
    ...
```

Sources: [src/mcp/client/sse.py:31-53]()

### SSE Event Handling

The client processes three types of SSE events:

1.  **endpoint**: Initial event containing the POST endpoint URL with `session_id`.
2.  **message**: JSON-RPC messages from the server.
3.  **Keep-alive pings**: Empty data events to maintain connection.

The `sse_reader` task [src/mcp/client/sse.py:65-116]() handles event parsing and validation:

```python
async for sse in event_source:
    match sse.event:
        case "endpoint":
            # Extract POST endpoint and session_id
            endpoint_url = urljoin(url, sse.data)
            # Validate origin matches
            # Start post_writer with endpoint_url
        case "message":
            # Skip empty data (keep-alive)
            if not sse.data:
                continue
            # Parse JSON-RPC message
            message = types.jsonrpc_message_adapter.validate_json(sse.data, by_name=False)
            # Forward to read_stream
```

Sources: [src/mcp/client/sse.py:65-116](), [tests/shared/test_sse.py:112-127]()

### Session ID Extraction

The client can extract the session ID from the endpoint URL using `_extract_session_id_from_endpoint()` [src/mcp/client/sse.py:25-27](), which checks for both `sessionId` and `session_id` query parameters. This enables the optional `on_session_created` callback for tracking sessions.

Sources: [src/mcp/client/sse.py:25-27](), [tests/shared/test_sse.py:160-173]()

## Server-Side Implementation

### SseServerTransport Class

The `SseServerTransport` class [src/mcp/server/sse.py:64-266]() provides two ASGI application methods for handling SSE connections and message POSTs.

**Class Structure**:

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `_endpoint` | str | Relative path for POST messages (e.g., "/messages/") |
| `_read_stream_writers` | `dict[UUID, ContextSendStream]` | Maps session IDs to stream writers |
| `_session_owners` | `dict[UUID, AuthorizationContext]` | Tracks identity that created the session |
| `_security` | `TransportSecurityMiddleware` | DNS rebinding protection |

Sources: [src/mcp/server/sse.py:75-80](), [src/mcp/server/sse.py:82-122]()

### Endpoint Path Validation

The constructor validates that `endpoint` is a relative path, not a full URL [src/mcp/server/sse.py:107-111]():

```python
# Validate that endpoint is a relative path and not a full URL
if "://" in endpoint or endpoint.startswith("//") or "?" in endpoint or "#" in endpoint:
    raise ValueError(
        f"Given endpoint: {endpoint} is not a relative path"
    )
```

This ensures security by preventing cross-origin POST targets and maintaining portability across deployment environments.

Sources: [src/mcp/server/sse.py:107-117]()

### connect_sse Method

The `connect_sse()` method [src/mcp/server/sse.py:124-199]() is an async context manager that:

1.  Validates the request using `TransportSecurityMiddleware`.
2.  Creates memory object streams for bidirectional communication.
3.  Generates a UUID session ID and tracks session ownership if authenticated.
4.  Sends the `endpoint` event with the POST URL.
5.  Streams server messages as SSE events via the `sse_writer` task.
6.  Yields streams for the MCP server to use.

**SSE Connection Setup Flow**

```mermaid
sequenceDiagram
    participant Client
    participant ConnectSSE["SseServerTransport.connect_sse"]
    participant Security["TransportSecurityMiddleware"]
    participant Streams["create_context_streams"]
    participant SSEWriter["sse_writer task"]
    participant EventSource["EventSourceResponse"]
    
    Client->>ConnectSSE: GET /sse
    ConnectSSE->>Security: validate_request()
    Security-->>ConnectSSE: validation result
    
    ConnectSSE->>Streams: create memory streams
    ConnectSSE->>ConnectSSE: session_id = uuid4()
    ConnectSSE->>ConnectSSE: store in _read_stream_writers
    
    ConnectSSE->>SSEWriter: start sse_writer()
    SSEWriter->>EventSource: "endpoint" event
    EventSource-->>Client: data: /messages/?session_id=abc123
    
    loop Server Messages
        ConnectSSE->>SSEWriter: write_stream message
        SSEWriter->>EventSource: "message" event
        EventSource-->>Client: data: {JSON-RPC}
    end
    
    Client->>Client: Disconnects
    EventSource-->>SSEWriter: Connection closed
    SSEWriter->>Streams: close streams
```

Sources: [src/mcp/server/sse.py:124-199]()

### handle_post_message Method

The `handle_post_message()` ASGI application [src/mcp/server/sse.py:201-266]() processes incoming client messages:

**Request Processing Steps**:

1.  Validate request headers via `TransportSecurityMiddleware` [src/mcp/server/sse.py:206-210]().
2.  Extract `session_id` from query parameters [src/mcp/server/sse.py:215-217]().
3.  Parse UUID from session_id parameter [src/mcp/server/sse.py:221-224]().
4.  Lookup session in `_read_stream_writers` and verify credential ownership if applicable [src/mcp/server/sse.py:226-247]().
5.  Parse JSON-RPC message from request body [src/mcp/server/sse.py:249-258]().
6.  Create `SessionMessage` with request context metadata [src/mcp/server/sse.py:260-262]().
7.  Send message to the `read_stream_writer` [src/mcp/server/sse.py:263-264]().
8.  Return HTTP 202 Accepted response [src/mcp/server/sse.py:265-266]().

Sources: [src/mcp/server/sse.py:201-266]()

## Session Management

### Session Lifecycle

**Session State Diagram**

```mermaid
stateDiagram-v2
    [*] --> Created: connect_sse() called
    Created --> Active: endpoint event sent
    Active --> Active: message events
    Active --> Disconnected: client closes connection
    Active --> Removed: session_id not found in POST
    Disconnected --> [*]: streams closed
    Removed --> [*]: 404 response
    
    note right of Created
        session_id = uuid4()
        stored in _read_stream_writers
    end note
    
    note right of Active
        Messages flow bidirectionally
        POST uses session_id parameter
    end note
```

Sources: [src/mcp/server/sse.py:124-199](), [src/mcp/server/sse.py:226-231]()

### Session ID Format

Session IDs are UUIDs generated via `uuid4()` [src/mcp/server/sse.py:141]() and included in the POST endpoint URL as a query parameter:

```python
session_id = uuid4()
client_post_uri_data = f"{quote(full_message_path_for_client)}?session_id={session_id.hex}"
```

The `.hex` format provides a URL-safe string representation without hyphens.

Sources: [src/mcp/server/sse.py:141-161]()

### Path Resolution with Mounted Apps

The server resolves the full message path by combining the ASGI `root_path` with the configured `_endpoint`:

```python
root_path = scope.get("root_path", "")
full_message_path_for_client = root_path.rstrip("/") + self._endpoint
```

This enables mounting SSE servers at different paths without configuration changes. For example, if mounted at `/api_prefix`, the endpoint `/messages/` becomes `/api_prefix/messages/`.

Sources: [src/mcp/server/sse.py:152-158]()

## Message Flow

### Complete Message Exchange

**End-to-End Message Flow**

```mermaid
sequenceDiagram
    participant App["Application"]
    participant ClientSession["ClientSession"]
    participant SSEClient["sse_client"]
    participant HTTP["HTTP/SSE"]
    participant SSEServer["SseServerTransport"]
    participant ServerSession["ServerSession"]
    
    Note over App,ServerSession: Connection Establishment
    App->>SSEClient: sse_client(url)
    SSEClient->>HTTP: GET /sse
    HTTP->>SSEServer: connect_sse()
    SSEServer->>SSEServer: session_id = uuid4()
    SSEServer->>HTTP: "endpoint" event
    HTTP->>SSEClient: data: /messages/?session_id=xyz
    SSEClient->>SSEClient: extract session_id
    SSEClient->>App: return (read_stream, write_stream)
    
    Note over App,ServerSession: Initialize Request (Client to Server)
    App->>ClientSession: initialize()
    ClientSession->>SSEClient: write_stream.send(InitializeRequest)
    SSEClient->>HTTP: POST /messages/?session_id=xyz
    HTTP->>SSEServer: handle_post_message()
    SSEServer->>SSEServer: lookup session_id
    SSEServer->>ServerSession: read_stream.send(SessionMessage)
    
    Note over App,ServerSession: Initialize Response (Server to Client)
    ServerSession->>SSEServer: write_stream.send(InitializeResult)
    SSEServer->>HTTP: "message" event
    HTTP->>SSEClient: data: {InitializeResult}
    SSEClient->>ClientSession: read_stream.send(SessionMessage)
    ClientSession->>App: return InitializeResult
```

Sources: [src/mcp/client/sse.py:31-165](), [src/mcp/server/sse.py:64-266](), [tests/shared/test_sse.py:130-141]()

### Request Context Propagation

The server implementation captures request context from POST requests and attaches it to `SessionMessage` metadata [src/mcp/server/sse.py:260-262]():

```python
# Pass the ASGI scope for framework-agnostic access to request data
metadata = ServerMessageMetadata(request_context=request)
session_message = SessionMessage(message, metadata=metadata)
```

This enables server handlers to access HTTP headers, authentication information, and other request-specific data. The context is accessible via `ServerRequestContext` in handler functions.

Sources: [src/mcp/server/sse.py:260-262](), [src/mcp/server/sse.py:39]()

## Security Considerations

### Transport Security Middleware

The SSE transport integrates with `TransportSecurityMiddleware` [src/mcp/server/sse.py:120]() to protect against DNS rebinding attacks:

```python
self._security = TransportSecurityMiddleware(security_settings)
```

Both `connect_sse()` and `handle_post_message()` validate requests:

*   **connect_sse**: Validates GET request headers [src/mcp/server/sse.py:129-134]().
*   **handle_post_message**: Validates POST request headers [src/mcp/server/sse.py:206-210]().

For detailed information about security features, see [Transport Security & Configuration](#4.4).

Sources: [src/mcp/server/sse.py:120](), [src/mcp/server/sse.py:129-134](), [src/mcp/server/sse.py:206-210]()

### Origin Validation

The client validates that the endpoint URL received in the SSE stream matches the connection origin [src/mcp/client/sse.py:74-84]():

```python
url_parsed = urlparse(url)
endpoint_parsed = urlparse(endpoint_url)
if (
    url_parsed.netloc != endpoint_parsed.netloc
    or url_parsed.scheme != endpoint_parsed.scheme
):
    error_msg = f"Endpoint origin does not match connection origin: {endpoint_url}"
    raise ValueError(error_msg)
```

This prevents the server from redirecting POST messages to a different origin.

Sources: [src/mcp/client/sse.py:74-84]()

## Usage Example

### Basic Server Setup

The following pattern demonstrates typical SSE server integration with Starlette:

```python
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import Response
from mcp.server.sse import SseServerTransport
from mcp.server import Server

# Create SSE transport
sse = SseServerTransport("/messages/")
server = Server("my-server")

# Define SSE endpoint handler
async def handle_sse(request):
    async with sse.connect_sse(
        request.scope, request.receive, request._send
    ) as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, 
            server.create_initialization_options()
        )
    return Response()  # Required to avoid NoneType error

# Create Starlette app with routes
app = Starlette(
    routes=[
        Route("/sse", endpoint=handle_sse, methods=["GET"]),
        Mount("/messages/", app=sse.handle_post_message),
    ]
)
```

**Important**: The `handle_sse` function must return a `Response()` to avoid "TypeError: 'NoneType' object is not callable" when the client disconnects [src/mcp/server/sse.py:32-34]().

Sources: [src/mcp/server/sse.py:5-37](), [tests/shared/test_sse.py:85-104]()

### Client Connection

Connecting to an SSE server and initializing a session:

```python
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

async with sse_client("http://localhost:8000/sse") as streams:
    async with ClientSession(*streams) as session:
        # Initialize connection
        result = await session.initialize()
        
        # Use session for MCP operations
        ping_result = await session.send_ping()
```

Sources: [tests/shared/test_sse.py:130-141]()

### Custom Headers and Authentication

The `sse_client` supports custom headers and authentication:

```python
custom_headers = {
    "Authorization": "Bearer token",
    "X-Custom-Header": "value"
}

async with sse_client(
    url="http://localhost:8000/sse",
    headers=custom_headers,
    timeout=10.0,
    sse_read_timeout=600.0
) as streams:
    async with ClientSession(*streams) as session:
        await session.initialize()
```

Headers are propagated to both the initial GET request and subsequent POST requests via the `httpx2.AsyncClient` created by the factory.

Sources: [src/mcp/client/sse.py:31-57]()

---

# Page: StreamableHTTP Transport

# StreamableHTTP Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/stories/legacy_routing/README.md](examples/stories/legacy_routing/README.md)
- [src/mcp/client/streamable_http.py](src/mcp/client/streamable_http.py)
- [src/mcp/server/_streamable_http_modern.py](src/mcp/server/_streamable_http_modern.py)
- [src/mcp/server/streamable_http.py](src/mcp/server/streamable_http.py)
- [src/mcp/server/streamable_http_manager.py](src/mcp/server/streamable_http_manager.py)
- [src/mcp/shared/inbound.py](src/mcp/shared/inbound.py)
- [tests/docs_src/test_asgi.py](tests/docs_src/test_asgi.py)
- [tests/docs_src/test_legacy_clients.py](tests/docs_src/test_legacy_clients.py)
- [tests/interaction/transports/test_hosting_http_modern.py](tests/interaction/transports/test_hosting_http_modern.py)
- [tests/interaction/transports/test_hosting_resume.py](tests/interaction/transports/test_hosting_resume.py)
- [tests/server/test_streamable_http_manager.py](tests/server/test_streamable_http_manager.py)
- [tests/server/test_streamable_http_modern.py](tests/server/test_streamable_http_modern.py)
- [tests/server/test_streamable_http_router.py](tests/server/test_streamable_http_router.py)
- [tests/shared/test_inbound.py](tests/shared/test_inbound.py)
- [tests/shared/test_streamable_http.py](tests/shared/test_streamable_http.py)

</details>



## Purpose and Scope

This page documents the StreamableHTTP transport, the recommended production transport for MCP servers and clients. StreamableHTTP provides session-based HTTP communication with Server-Sent Events (SSE) for streaming responses, optional resumability via event stores, and automatic reconnection logic. It also supports the modern protocol era (2026-07-28) via a stateless single-exchange mechanism.

For local development and process communication, see [STDIO Transport](#4.1). For simpler HTTP-based SSE communication without session management, see [SSE Transport](#4.2). For security configuration including DNS rebinding protection and CORS, see [Transport Security & Configuration](#4.4).

**Sources**: [src/mcp/client/streamable_http.py:1-80](), [src/mcp/server/streamable_http.py:1-120]()

## Core Concepts

### Session-Based Communication (Legacy Era)

StreamableHTTP uses session IDs to maintain stateful connections across multiple HTTP requests. The server assigns a session ID during initialization, which the client includes in subsequent requests via the `mcp-session-id` header. Sessions enable request correlation, server-initiated messages, and connection resumability.

**Session ID Format**: Must contain only visible ASCII characters (0x21-0x7E), validated by `SESSION_ID_PATTERN` regex [src/mcp/server/streamable_http.py:68-70]().

### Bidirectional Communication Pattern

The transport uses an asymmetric HTTP pattern:

- **POST requests**: Client sends JSON-RPC messages to server.
- **SSE streams**: Server sends responses and notifications via `text/event-stream`.

Two types of SSE streams exist:
1. **Request-specific streams**: Created per POST request containing a `JSONRPCRequest`, carry the response and related notifications.
2. **Standalone GET stream**: Established after initialization via `notifications/initialized`, carries server-initiated notifications.

**Sources**: [src/mcp/server/streamable_http.py:384-392](), [src/mcp/client/streamable_http.py:102-109](), [src/mcp/server/streamable_http.py:62-64]()

### Resumability via Event Stores

When an `EventStore` is configured, the server assigns event IDs to SSE messages and stores them. If a client disconnects, it can reconnect using the `last-event-id` header to receive missed events. This enables reliable message delivery over unreliable network connections.

**Priming events**: Empty SSE events with IDs sent at stream start to enable resumability for new streams (protocol version >= 2025-11-25).

**Sources**: [src/mcp/server/streamable_http.py:80-112](), [src/mcp/client/streamable_http.py:129-180]()

### Modern Protocol Era (2026-07-28)

The modern era introduces a stateless single-exchange POST pattern. In this mode, there is no `initialize` handshake and no `mcp-session-id`. Each request is self-contained, carrying a `_meta` envelope with protocol version and client capabilities.

**Key Differences**:
- **Stateless**: No session tracking between requests.
- **Self-Contained**: Every request carries negotiation metadata.
- **Closed Back-Channel**: Servers cannot initiate requests to clients in this mode [src/mcp/server/_streamable_http_modern.py:80-86]().

**Sources**: [src/mcp/server/_streamable_http_modern.py:7-17](), [src/mcp/shared/inbound.py:1-12]()

## Client Transport Architecture

### StreamableHTTPTransport Class

The `StreamableHTTPTransport` class implements the client-side logic for managing HTTP requests, SSE stream consumption, and session headers.

**Client Entity Mapping**
```mermaid
graph TB
    subgraph "Client Entry Point"
        streamable_http_client["streamable_http_client()<br/>AsyncContextManager"]
    end
    
    subgraph "Transport Class"
        Transport["StreamableHTTPTransport"]
        url["url: str"]
        session_id["session_id: str | None"]
        protocol_version["protocol_version: str | None"]
        
        Transport --> url
        Transport --> session_id
        Transport --> protocol_version
    end
    
    subgraph "HTTP Operations"
        _prepare_headers["_prepare_headers()"]
        _handle_post_request["_handle_post_request()"]
        _handle_sse_response["_handle_sse_response()"]
        _handle_reconnection["_handle_reconnection()"]
        handle_get_stream["handle_get_stream()"]
        post_writer["post_writer()"]
        terminate_session["terminate_session()"]
    end
    
    subgraph "Stream Management"
        read_stream["read_stream<br/>MemoryObjectReceiveStream"]
        write_stream["write_stream<br/>MemoryObjectSendStream"]
    end
    
    subgraph "HTTP Client"
        httpx_client["httpx.AsyncClient"]
        create_mcp_http_client["create_mcp_http_client()"]
    end
    
    streamable_http_client --> Transport
    streamable_http_client --> read_stream
    streamable_http_client --> write_stream
    
    Transport --> _prepare_headers
    Transport --> _handle_post_request
    Transport --> _handle_sse_response
    Transport --> _handle_reconnection
    Transport --> handle_get_stream
    Transport --> post_writer
    Transport --> terminate_session
    
    post_writer --> httpx_client
    _handle_post_request --> httpx_client
    handle_get_stream --> httpx_client
    
    streamable_http_client -.->|creates if not provided| create_mcp_http_client
    create_mcp_http_client --> httpx_client
```

**Sources**: [src/mcp/client/streamable_http.py:72-108](), [src/mcp/client/streamable_http.py:513-580]()

### Session and Protocol Headers

The client maintains three critical headers throughout the session lifecycle:

| Header | Purpose | When Set |
|--------|---------|----------|
| `mcp-session-id` | Identifies the session | After initialization response [src/mcp/client/streamable_http.py:141-147]() |
| `mcp-protocol-version` | Protocol version in use | After initialization negotiation [src/mcp/client/streamable_http.py:102-107]() |
| `last-event-id` | Resume point for reconnection | When resuming SSE streams [src/mcp/client/streamable_http.py:50-50]() |

**Sources**: [src/mcp/client/streamable_http.py:44-50](), [src/mcp/client/streamable_http.py:85-100]()

### Reconnection Logic

The client implements automatic reconnection with exponential backoff:

1. **Detection**: SSE stream closes unexpectedly.
2. **Delay**: Wait for `retry` interval from server (or default 1000ms [src/mcp/client/streamable_http.py:53-53]()).
3. **Reconnect**: Send GET with `last-event-id` header.
4. **Replay**: Server replays events after last received ID.
5. **Retry limit**: Max 2 attempts before giving up [src/mcp/client/streamable_http.py:54-54]().

**Sources**: [src/mcp/client/streamable_http.py:48-54](), [src/mcp/client/streamable_http.py:374-431]()

## Server Transport Architecture

### StreamableHTTPServerTransport Class

The `StreamableHTTPServerTransport` handles the ASGI interface and manages the mapping between MCP session messages and HTTP responses.

**Server Entity Mapping**
```mermaid
graph TB
    subgraph "Transport Configuration"
        Transport["StreamableHTTPServerTransport"]
        mcp_session_id["mcp_session_id: str | None"]
        is_json_response_enabled["is_json_response_enabled: bool"]
        event_store["event_store: EventStore | None"]
        retry_interval["retry_interval: int | None"]
    end
    
    subgraph "Request Handlers"
        handle_request["handle_request()<br/>ASGI entry point"]
        _handle_post_request["_handle_post_request()"]
        _handle_get_request["_handle_get_request()"]
        _handle_delete_request["_handle_delete_request()"]
    end
    
    subgraph "Response Types"
        _create_json_response["_create_json_response()"]
        EventSourceResponse["EventSourceResponse<br/>(SSE)"]
        _maybe_send_priming_event["_maybe_send_priming_event()"]
    end
    
    subgraph "Stream Management"
        _request_streams["_request_streams<br/>dict[RequestId, tuple[Send, Receive]]"]
        _sse_stream_writers["_sse_stream_writers<br/>dict[RequestId, SendStream]"]
        close_sse_stream["close_sse_stream()"]
    end
    
    Transport --> mcp_session_id
    Transport --> is_json_response_enabled
    Transport --> event_store
    Transport --> retry_interval
    
    handle_request --> _handle_post_request
    handle_request --> _handle_get_request
    handle_request --> _handle_delete_request
    
    _handle_post_request --> _create_json_response
    _handle_post_request --> EventSourceResponse
    _handle_post_request --> _maybe_send_priming_event
    
    _handle_post_request --> _request_streams
    _handle_get_request --> _request_streams
```

**Sources**: [src/mcp/server/streamable_http.py:114-174](), [src/mcp/server/streamable_http.py:364-392]()

### Response Modes

The server supports two response modes controlled by `is_json_response_enabled`:

#### SSE Streaming Mode (Default)

- **Accept header required**: `application/json, text/event-stream`
- **Response type**: `text/event-stream` with Server-Sent Events.
- **Use case**: Long-running operations, progress notifications, multiple notifications per request.
- **Event format**: Each message is an SSE event with optional ID for resumability.

#### JSON Response Mode

- **Accept header required**: `application/json`.
- **Response type**: `application/json` with single response.
- **Use case**: Simple request-response, no streaming needed.
- **Limitation**: Cannot send progress notifications or multiple messages per request.

**Sources**: [src/mcp/server/streamable_http.py:393-431](), [src/mcp/server/streamable_http.py:523-565]()

### EventStore Interface

**EventStore Methods**:
- `store_event(stream_id, message)`: Store a message and return its event ID. `message` can be `None` for priming events [src/mcp/server/streamable_http.py:111-122]().
- `replay_events_after(last_event_id, send_callback)`: Replay events after the specified ID, calling `send_callback` for each [src/mcp/server/streamable_http.py:124-139]().

**Sources**: [src/mcp/server/streamable_http.py:108-112](), [src/mcp/server/streamable_http.py:259-284]()

## Session Manager

### StreamableHTTPSessionManager

The `StreamableHTTPSessionManager` abstracts session lifecycle management, supporting both stateful and stateless deployment modes. It also implements the `RequestBodyLimitMiddleware` to protect against oversized payloads.

**Key Responsibilities**:
- **Session tracking**: Maps session IDs to transport instances [src/mcp/server/streamable_http_manager.py:107-107]().
- **Idle cleanup**: Automatically terminates sessions after a period of inactivity [src/mcp/server/streamable_http_manager.py:85-86]().
- **Era selection**: Routes requests to either the legacy stateful handler or the modern stateless `handle_modern_request` [src/mcp/server/streamable_http_manager.py:171-182]().

**Sources**: [src/mcp/server/streamable_http_manager.py:32-88](), [src/mcp/server/streamable_http_manager.py:99-138]()

### Modern Request Handling

Modern requests (2026-07-28) are handled by `handle_modern_request` in a stateless manner. The server validates the request using an "inbound ladder" that checks headers and the `_meta` envelope.

**Inbound Ladder (Rungs)**:
1. **Envelope Validation**: Checks for required `_meta` keys (protocol version, client capabilities) [src/mcp/shared/inbound.py:130-140]().
2. **Header Matching**: Ensures advisory headers (`mcp-method`, `mcp-name`) match the body content [src/mcp/shared/inbound.py:210-220]().
3. **Capability Check**: Verifies the client possesses required capabilities for the requested method [src/mcp/shared/inbound.py:222-235]().

**Sources**: [src/mcp/server/_streamable_http_modern.py:21-64](), [src/mcp/shared/inbound.py:49-57]()

## Communication Patterns

### Modern Stateless Exchange

```mermaid
sequenceDiagram
    participant C as "Client"
    participant H as "handle_modern_request"
    participant L as "Inbound Ladder"
    participant S as "Server Handler"
    
    C->>H: POST /mcp (with _meta)
    H->>L: classify_inbound_request(body)
    L-->>H: InboundModernRoute
    H->>L: validate_mcp_param_headers()
    H->>S: serve_one(context, request)
    S-->>H: Result
    H->>C: 200 OK (JSON Response)
```

**Sources**: [src/mcp/server/_streamable_http_modern.py:180-200](), [src/mcp/shared/inbound.py:49-57]()

### Resumption with Event Replay

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport"
    participant ES as "EventStore"
    participant SSE as "SSE Writer"
    
    Note over C,SSE: Initial connection
    SSE->>C: Event ID: 1 (priming)
    SSE->>C: Event ID: 2 (progress)
    Note over C: Connection lost
    
    C->>C: Store last received: ID = 2
    
    Note over C: Reconnect attempt
    C->>T: GET with last-event-id: 2
    T->>ES: replay_events_after("2")
    ES->>ES: Find events after ID 2
    ES->>SSE: Event ID: 3 (result)
    SSE->>C: Event ID: 3
```

**Sources**: [src/mcp/client/streamable_http.py:226-253](), [src/mcp/server/streamable_http.py:666-669]()

## Configuration Reference

### Client Configuration

**`streamable_http_client` Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `str` | Required | Server endpoint URL |
| `http_client` | `httpx.AsyncClient \| None` | `None` | Pre-configured HTTP client [src/mcp/client/streamable_http.py:516-516]() |
| `terminate_on_close` | `bool` | `True` | Send DELETE to terminate session on context exit [src/mcp/client/streamable_http.py:518-518]() |

**Sources**: [src/mcp/client/streamable_http.py:513-535](), [src/mcp/shared/_httpx_utils.py:17-32]()

### Server Configuration

**`StreamableHTTPSessionManager` Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `app` | `Server` | Required | MCP server instance |
| `event_store` | `EventStore \| None` | `None` | Event store for resumability |
| `json_response` | `bool` | `False` | Use JSON responses instead of SSE |
| `stateless` | `bool` | `False` | Enable stateless mode |
| `session_idle_timeout` | `float \| None` | `None` | Idle timeout in seconds [src/mcp/server/streamable_http_manager.py:85-86]() |
| `max_request_body_size` | `int` | 4 MiB | Max body size for POST requests [src/mcp/server/streamable_http_manager.py:86-86]() |

**Sources**: [src/mcp/server/streamable_http_manager.py:77-87]()

### HTTP Headers Reference

| Header | When Required | Purpose |
|--------|---------------|---------|
| `Accept` | All requests | `application/json, text/event-stream` [src/mcp/client/streamable_http.py:124-124]() |
| `mcp-session-id` | Legacy (after init) | Session identification [src/mcp/client/streamable_http.py:128-128]() |
| `mcp-protocol-version` | Modern (all) / Legacy (after init) | Protocol version negotiated [src/mcp/client/streamable_http.py:130-130]() |
| `last-event-id` | Resumption | Resume point for SSE [src/mcp/client/streamable_http.py:50-50]() |
| `mcp-method` | Modern | Advisory header for routing [src/mcp/shared/inbound.py:62-63]() |
| `mcp-name` | Modern | Advisory header for resource name [src/mcp/shared/inbound.py:65-66]() |

**Sources**: [src/mcp/server/streamable_http.py:48-56](), [src/mcp/client/streamable_http.py:44-50](), [src/mcp/shared/inbound.py:59-69]()

---

# Page: Transport Security & Configuration

# Transport Security & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clients/sse-polling-client/mcp_sse_polling_client/main.py](examples/clients/sse-polling-client/mcp_sse_polling_client/main.py)
- [src/mcp/server/auth/middleware/bearer_auth.py](src/mcp/server/auth/middleware/bearer_auth.py)
- [src/mcp/server/transport_security.py](src/mcp/server/transport_security.py)
- [src/mcp/shared/direct_dispatcher.py](src/mcp/shared/direct_dispatcher.py)
- [src/mcp/shared/dispatcher.py](src/mcp/shared/dispatcher.py)
- [src/mcp/shared/jsonrpc_dispatcher.py](src/mcp/shared/jsonrpc_dispatcher.py)
- [tests/client/test_streamable_http.py](tests/client/test_streamable_http.py)
- [tests/interaction/lowlevel/test_wire.py](tests/interaction/lowlevel/test_wire.py)
- [tests/interaction/transports/__init__.py](tests/interaction/transports/__init__.py)
- [tests/interaction/transports/test_client_transport_http.py](tests/interaction/transports/test_client_transport_http.py)
- [tests/server/auth/middleware/test_bearer_auth.py](tests/server/auth/middleware/test_bearer_auth.py)
- [tests/server/test_sse_security.py](tests/server/test_sse_security.py)
- [tests/server/test_streamable_http_security.py](tests/server/test_streamable_http_security.py)
- [tests/server/test_transport_security.py](tests/server/test_transport_security.py)
- [tests/shared/test_dispatcher.py](tests/shared/test_dispatcher.py)
- [tests/shared/test_jsonrpc_dispatcher.py](tests/shared/test_jsonrpc_dispatcher.py)

</details>



This document covers security and configuration features for MCP transport layers, including DNS rebinding protection, CORS configuration, `httpx` client setup, timeout configuration, and authentication middleware integration. These features enable secure deployment of MCP servers while providing flexible client configuration options.

For transport implementations, see pages 4.1-4.3. For authentication details, see page 3.4 (client OAuth) and Chapter 7 (server authentication).

## Server-Side Security Architecture

The transport security system implements a middleware-based architecture that validates incoming HTTP requests before they reach the MCP protocol handlers. The system supports DNS rebinding protection, CORS validation, and authentication middleware integration.

**Server-Side Security Flow**

```mermaid
graph TB
    subgraph "Request_Processing"
        ClientReq["Client HTTP Request"]
        SecurityMW["TransportSecurityMiddleware"]
        CORS["CORS Middleware<br/>(Starlette)"]
        AuthMW["RequireAuthMiddleware<br/>BearerAuthBackend"]
        TransportLayer["Transport Handler<br/>StreamableHTTPSessionManager"]
        MCPServer["Server.run()"]
    end
    
    subgraph "Security_Validation"
        HostVal["Host Header Validation"]
        OriginVal["Origin Header Validation"] 
        ContentTypeVal["Content-Type Validation"]
        DNSRebindCheck["DNS Rebinding Protection"]
        TokenVerify["TokenVerifier.verify_token"]
    end
    
    subgraph "Configuration_Entities"
        TransportSec["TransportSecuritySettings"]
        AllowedHosts["allowed_hosts[]"]
        AllowedOrigins["allowed_origins[]"]
        AuthSettings["AuthSettings"]
        TokenVerifier["TokenVerifier"]
    end
    
    ClientReq --> SecurityMW
    SecurityMW --> HostVal
    SecurityMW --> OriginVal
    SecurityMW --> ContentTypeVal
    HostVal --> DNSRebindCheck
    OriginVal --> DNSRebindCheck
    
    TransportSec --> SecurityMW
    AllowedHosts --> HostVal
    AllowedOrigins --> OriginVal
    
    SecurityMW --> CORS
    CORS --> AuthMW
    AuthMW --> TokenVerify
    AuthSettings --> AuthMW
    TokenVerifier --> TokenVerify
    
    AuthMW --> TransportLayer
    TransportLayer --> MCPServer
    
    SecurityMW -.->|"Error Response"| ClientReq
    AuthMW -.->|"401/403"| ClientReq
```

Sources: [src/mcp/server/transport_security.py:36-116](), [src/mcp/server/streamable_http_manager.py:28-32](), [src/mcp/server/auth/middleware/bearer_auth.py:69-111]()

## DNS Rebinding Protection

DNS rebinding attacks occur when malicious websites trick browsers into making requests to local servers using specially crafted DNS responses. The MCP security system prevents these attacks by validating request headers that browsers automatically include.

### Threat Model

| Attack Vector | Validation Method | HTTP Status | Error Message |
|---------------|-------------------|-------------|---------------|
| Malicious Host header | Host whitelist validation | 421 | "Invalid Host header" |
| Cross-origin requests | Origin header validation | 403 | "Invalid Origin header" |
| Wrong content type | Content-Type validation | 400 | "Invalid Content-Type header" |

Sources: [src/mcp/server/transport_security.py:43-63](), [src/mcp/server/transport_security.py:91-114](), [tests/server/test_streamable_http_security.py:56-78]()

## Configuration Settings

The `TransportSecuritySettings` class provides configuration for security features.

### Basic Configuration

```python
TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=["localhost", "127.0.0.1:8080"],
    allowed_origins=["http://localhost", "http://127.0.0.1:8080"]
)
```

### Wildcard Port Patterns

The system supports wildcard port patterns for development environments. The logic in `_validate_host` and `_validate_origin` checks for the `: *` suffix to permit any port on a specific host.

| Pattern | Matches | Example |
|---------|---------|---------|
| `"localhost:*"` | Any port on localhost | `localhost:3000`, `localhost:8080` |
| `"127.0.0.1:*"` | Any port on 127.0.0.1 | `127.0.0.1:5000`, `127.0.0.1:9999` |
| `"http://localhost:*"` | Any port in origins | `http://localhost:3000` |

Sources: [src/mcp/server/transport_security.py:13-33](), [src/mcp/server/transport_security.py:54-60](), [tests/server/test_sse_security.py:158-163]()

## Security Middleware Implementation

The `TransportSecurityMiddleware` class implements the core validation logic for Host, Origin, and Content-Type headers.

### Validation Flow

```mermaid
graph TD
    Request["Incoming Starlette Request"]
    IsPost{"is_post flag?"}
    ContentTypeCheck["_validate_content_type()"]
    ContentTypeFail["Return 400<br/>Invalid Content-Type"]
    
    ProtectionEnabled{"DNS Protection<br/>Enabled?"}
    HostCheck["_validate_host()"]
    HostFail["Return 421<br/>Invalid Host"]
    
    OriginCheck["_validate_origin()"]
    OriginFail["Return 403<br/>Invalid Origin"]
    
    Success["Return None<br/>(Validation Passed)"]
    
    Request --> IsPost
    IsPost -->|Yes| ContentTypeCheck
    IsPost -->|No| ProtectionEnabled
    ContentTypeCheck -->|Invalid| ContentTypeFail
    ContentTypeCheck -->|Valid| ProtectionEnabled
    
    ProtectionEnabled -->|No| Success
    ProtectionEnabled -->|Yes| HostCheck
    HostCheck -->|Invalid| HostFail
    HostCheck -->|Valid| OriginCheck
    OriginCheck -->|Invalid| OriginFail
    OriginCheck -->|Valid| Success
```

Sources: [src/mcp/server/transport_security.py:91-116](), [src/mcp/server/transport_security.py:87-89]()

## HTTPX Client Configuration

Clients using `streamable_http_client` or `sse_client` can provide a custom `httpx2.AsyncClient`. This allows for fine-grained control over timeouts, headers, and proxies.

### Custom Headers and Metadata
The `streamable_http_client` merges `ClientMessageMetadata.headers` into outgoing POST requests. This is used for propagating trace IDs or authentication tokens at the message level.

```python
# Metadata propagation in streamable_http_client
# SessionMessage metadata is merged into HTTP headers
await write.send(
    SessionMessage(
        message=JSONRPCRequest(...),
        metadata=ClientMessageMetadata(headers={"x-test": "v"}),
    )
)
```

Sources: [tests/client/test_streamable_http.py:85-110](), [src/mcp/client/streamable_http.py:37-38]()

## Authentication Middleware

The SDK provides `BearerAuthBackend` and `RequireAuthMiddleware` for securing MCP endpoints.

| Component | Role | Logic |
|-----------|------|-------|
| `BearerAuthBackend` | Authenticator | Extracts "Bearer " token and calls `TokenVerifier.verify_token`. |
| `RequireAuthMiddleware` | Authorization | Checks `scope["auth"]` for `required_scopes`. |
| `AuthenticatedUser` | Principal | Stores `AccessToken` and associated scopes in the ASGI scope. |

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:41-66](), [src/mcp/server/auth/middleware/bearer_auth.py:69-111]()

## Transport Security Integration

Security middleware is typically integrated at the entry point of the transport manager.

| Transport | Integration |
|-----------|-------------|
| **StreamableHTTP** | `StreamableHTTPSessionManager` receives `security_settings` and applies `TransportSecurityMiddleware.validate_request` in its `handle_request` method. |
| **SSE** | `SseServerTransport` applies validation within the `connect_sse` context manager. |

Sources: [src/mcp/server/streamable_http_manager.py:28-32](), [tests/server/test_sse_security.py:46-57]()

## Serving Legacy Clients

The `JSONRPCDispatcher` handles request-id correlation and provides compatibility for protocol version `2025-11-25`.

- **Protocol Negotiation**: Clients like `Client` support a `mode` parameter (`legacy` vs `modern`).
- **Error Mapping**: Handlers use `handler_exception_to_error_data` to ensure exceptions are mapped to standard JSON-RPC error codes (e.g., `INVALID_PARAMS` for Pydantic `ValidationError`).

Sources: [src/mcp/shared/jsonrpc_dispatcher.py:86-101](), [tests/interaction/lowlevel/test_wire.py:69-73]()

---

# Page: Protocol & Types System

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

# Page: JSON-RPC Messages & Types

# JSON-RPC Messages & Types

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
- [tests/test_types.py](tests/test_types.py)
- [tests/types/test_methods.py](tests/types/test_methods.py)
- [tests/types/test_parity.py](tests/types/test_parity.py)
- [tests/types/test_version.py](tests/types/test_version.py)

</details>



## Purpose & Scope

This page documents the JSON-RPC message types and Pydantic models defined in the `mcp-types` package that form the foundation of all MCP protocol communication. These types provide type-safe parsing, validation, and serialization of protocol messages across multiple protocol versions.

For information about:
- How these messages are used in request/response patterns and correlation, see [Request/Response Patterns](5.2)
- Protocol version negotiation and capability exchange, see [Capabilities & Protocol Negotiation](5.3)
- Specific content types like text, image, and audio, see [Content Types & Structured Output](5.6)

## JSON-RPC 2.0 Foundation

The MCP protocol uses JSON-RPC 2.0 as its message format. All messages include a `jsonrpc: "2.0"` field for version identification [src/mcp-types/mcp_types/jsonrpc.py:208]().

### Core Message Types

**JSON-RPC Message Hierarchy**

```mermaid
graph TB
    JSONRPCMessage["JSONRPCMessage<br/>Union type alias<br/>jsonrpc.py:217"]
    
    JSONRPCRequest["JSONRPCRequest<br/>BaseModel<br/>Expects response<br/>jsonrpc.py:219"]
    JSONRPCResponse["JSONRPCResponse<br/>BaseModel<br/>Success response<br/>jsonrpc.py:220"]
    JSONRPCNotification["JSONRPCNotification<br/>BaseModel<br/>One-way message<br/>jsonrpc.py:218"]
    JSONRPCError["JSONRPCError<br/>BaseModel<br/>Error response<br/>jsonrpc.py:216"]
    
    ErrorData["ErrorData<br/>BaseModel<br/>code, message, data<br/>jsonrpc.py:215"]
    
    Adapter["jsonrpc_message_adapter<br/>TypeAdapter[JSONRPCMessage]<br/>jsonrpc.py:222"]
    
    JSONRPCMessage -->|"union of"| JSONRPCRequest
    JSONRPCMessage -->|"union of"| JSONRPCResponse
    JSONRPCMessage -->|"union of"| JSONRPCNotification
    JSONRPCMessage -->|"union of"| JSONRPCError
    
    JSONRPCError -->|"contains"| ErrorData
    
    Adapter -->|"validates"| JSONRPCMessage
```

Sources: [src/mcp-types/mcp_types/jsonrpc.py:215-223]()

### JSONRPCRequest
A request that expects a response. It contains a unique `id` of type `RequestId` (strict integer or string) [src/mcp-types/mcp_types/jsonrpc.py:219-221]().

### JSONRPCResponse
A successful response to a request. The `id` field correlates this response with its originating request [src/mcp-types/mcp_types/jsonrpc.py:220]().

### JSONRPCNotification
A one-way message that does not expect a response and lacks an `id` field [src/mcp-types/mcp_types/jsonrpc.py:218]().

### JSONRPCError
An error response containing an `ErrorData` object with a `code`, `message`, and optional `data` [src/mcp-types/mcp_types/jsonrpc.py:215-216]().

Sources: [src/mcp-types/mcp_types/jsonrpc.py:208-223]()

## MCPModel Base Class

All MCP protocol types inherit from `MCPModel`, which configures consistent serialization behavior [src/mcp-types/mcp_types/_types.py:45-48]().

```python
class MCPModel(BaseModel):
    """Base class for all MCP protocol types."""
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
```

- **Automatic camelCase serialization**: Python snake_case field names are automatically converted to camelCase in JSON (e.g., `protocol_version` → `protocolVersion`) [src/mcp-types/mcp_types/_types.py:48]().
- **Bidirectional naming**: Fields can be populated using either snake_case or camelCase names via `populate_by_name=True` [src/mcp-types/mcp_types/_types.py:48]().

Sources: [src/mcp-types/mcp_types/_types.py:45-49]()

## Generic Base Classes

The SDK provides generic base classes to enable type-safe message definitions across different protocol methods.

### Request Base Class
[src/mcp-types/mcp_types/_types.py:128-142]()
Specialized by parameters (`RequestParamsT`) and method name (`MethodT`). Subclasses like `InitializeRequest` use this to define specific wire shapes [src/mcp-types/mcp_types/__init__.py:78]().

### Notification Base Class
[src/mcp-types/mcp_types/_types.py:153-157]()
Generic base for one-way messages like `ProgressNotification` [src/mcp-types/mcp_types/__init__.py:112]().

### Result Base Class
[src/mcp-types/mcp_types/_types.py:174-185]()
Base for all response result objects. Includes a `_meta` field for implementation-specific metadata. Concrete subclasses often include a `result_type` field (e.g., `"complete"` or `"input_required"`) to aid client parsing [src/mcp-types/mcp_types/_types.py:162-168]().

Sources: [src/mcp-types/mcp_types/_types.py:128-185]()

## The mcp-types Package & Versioned Schemas

The protocol implementation is split between a "superset" model and version-specific "surface" models.

### Superset vs. Surface Models
- **Superset (`mcp_types._types`)**: A single set of Pydantic models containing every field from every supported protocol version. Application code typically interacts with these [src/mcp-types/mcp_types/_types.py:1-7]().
- **Surface (`mcp_types.v*`)**: Schema-exact wire shapes generated directly from the MCP JSON Schemas. These are used for strict validation against specific protocol versions [src/mcp-types/mcp_types/v2026_07_28/__init__.py:1-4]().

### Versioned Protocol Schemas
The SDK vendors official schemas in the `schema/` directory and uses `scripts/gen_surface_types.py` to regenerate the surface packages [schema/README.md:1-7]().

**Type System Architecture**

```mermaid
graph TB
    subgraph "Superset Models (mcp_types._types)"
        MCPModel["MCPModel<br/>Base class<br/>_types.py:45"]
        SupersetRequest["Request<br/>Generic base<br/>_types.py:128"]
        SupersetResult["Result<br/>Generic base<br/>_types.py:174"]
    end

    subgraph "Surface Models (mcp_types.v2026_07_28)"
        WireModel["WireModel<br/>Internal base<br/>v2026_07_28/__init__.py:11"]
        V2026Result["Result<br/>Wire-exact Result<br/>v2026_07_28/__init__.py:165"]
    end

    subgraph "Validation Logic"
        Adapter["jsonrpc_message_adapter<br/>TypeAdapter[JSONRPCMessage]<br/>jsonrpc.py:222"]
    end

    MCPModel --> SupersetRequest
    MCPModel --> SupersetResult
    WireModel --> V2026Result
    Adapter -->|"validates wire to"| WireModel
    V2026Result -.->|"subset of"| SupersetResult
```

Sources: [src/mcp-types/mcp_types/_types.py:1-185](), [src/mcp-types/mcp_types/v2026_07_28/__init__.py:1-187](), [tests/types/test_parity.py:1-60]()

## Error Handling System

### Standard Error Codes
[src/mcp-types/mcp_types/jsonrpc.py:203-214]()

| Code | Constant | Meaning |
|------|----------|---------|
| -32700 | `PARSE_ERROR` | Invalid JSON received |
| -32600 | `INVALID_REQUEST` | Not a valid JSON-RPC request |
| -32601 | `METHOD_NOT_FOUND` | Method does not exist |
| -32602 | `INVALID_PARAMS` | Invalid method parameters |
| -32000 | `CONNECTION_CLOSED` | Connection was closed |
| -32001 | `REQUEST_TIMEOUT` | Request timed out |
| -32020 | `URL_ELICITATION_REQUIRED` | User interaction via URL required |

Sources: [src/mcp-types/mcp_types/jsonrpc.py:203-214]()

## Metadata & _meta Fields

The protocol uses `_meta` fields to carry out-of-band information that should not be processed as primary request/result data.

### Request Metadata (`RequestParamsMeta`)
[src/mcp-types/mcp_types/_types.py:80-93]()
- `progress_token`: Used to associate progress notifications with a request [src/mcp-types/mcp_types/_types.py:87]().
- `io.modelcontextprotocol/protocolVersion`: Managed by the SDK to track negotiated versions [src/mcp-types/mcp_types/_types.py:53]().
- `io.modelcontextprotocol/clientCapabilities`: Carries per-request capabilities [src/mcp-types/mcp_types/_types.py:62]().

### Result Metadata
[src/mcp-types/mcp_types/_types.py:72-77]()
- `io.modelcontextprotocol/serverInfo`: The server's self-reported identity stamp, intended for display and debugging only [src/mcp-types/mcp_types/_types.py:72]().

Sources: [src/mcp-types/mcp_types/_types.py:45-104]()

## Type Adapters for Union Validation

The SDK uses Pydantic `TypeAdapter` instances to handle the complex unions in the protocol. These adapters automatically discriminate between different message types based on the `method` field.

| Adapter | Target Union | Purpose |
|---------|--------------|---------|
| `jsonrpc_message_adapter` | `JSONRPCMessage` | Top-level wire message validation [src/mcp-types/mcp_types/jsonrpc.py:222]() |
| `client_request_adapter` | `ClientRequest` | Validates requests sent by clients [src/mcp-types/mcp_types/__init__.py:194]() |
| `server_notification_adapter` | `ServerNotification` | Validates notifications sent by servers [src/mcp-types/mcp_types/__init__.py:196]() |

Sources: [src/mcp-types/mcp_types/__init__.py:193-222](), [tests/test_types.py:36-37, 55]()

---

# Page: Request/Response Patterns

# Request/Response Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/shared/direct_dispatcher.py](src/mcp/shared/direct_dispatcher.py)
- [src/mcp/shared/dispatcher.py](src/mcp/shared/dispatcher.py)
- [src/mcp/shared/exceptions.py](src/mcp/shared/exceptions.py)
- [src/mcp/shared/jsonrpc_dispatcher.py](src/mcp/shared/jsonrpc_dispatcher.py)
- [tests/client/test_streamable_http.py](tests/client/test_streamable_http.py)
- [tests/interaction/lowlevel/test_wire.py](tests/interaction/lowlevel/test_wire.py)
- [tests/interaction/transports/test_client_transport_http.py](tests/interaction/transports/test_client_transport_http.py)
- [tests/server/test_stateless_mode.py](tests/server/test_stateless_mode.py)
- [tests/shared/test_dispatcher.py](tests/shared/test_dispatcher.py)
- [tests/shared/test_jsonrpc_dispatcher.py](tests/shared/test_jsonrpc_dispatcher.py)

</details>



## Purpose and Scope

This document explains how the MCP SDK correlates requests with their responses, manages request IDs, and handles timeouts and cancellations. It focuses on the dispatcher architecture—specifically `JSONRPCDispatcher` and `DirectDispatcher`—which provides the call/return boundary between transports and handlers [src/mcp/shared/dispatcher.py:1-17]().

## Dispatcher Architecture

The SDK uses a dispatcher pattern to turn duplex message channels into an outbound API and an inbound pump [src/mcp/shared/dispatcher.py:3-7](). Dispatchers are deliberately not MCP-aware; they handle raw strings and dictionaries, leaving capability negotiation and protocol logic to higher layers [src/mcp/shared/dispatcher.py:9-12]().

### Core Components

| Component | Role | Implementation |
| :--- | :--- | :--- |
| `Outbound` | Interface for sending requests and notifications. | [src/mcp/shared/dispatcher.py:132-159]() |
| `DispatchContext` | Per-request context providing a back-channel for responses/notifications. | [src/mcp/shared/dispatcher.py:161-190]() |
| `JSONRPCDispatcher` | Production implementation using JSON-RPC 2.0 framing over streams. | [src/mcp/shared/jsonrpc_dispatcher.py:40-68]() |
| `DirectDispatcher` | In-memory implementation for testing or in-process servers. | [src/mcp/shared/direct_dispatcher.py:96-109]() |

### Data Flow Diagram: Natural Language to Code Entity

This diagram bridges high-level request/response concepts to the specific classes and methods that implement them in the SDK.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Request["Client Request"]
        Response["Server Response"]
        Notification["Fire-and-Forget"]
        Timeout["Request Timeout"]
    end

    subgraph "Code Entity Space (mcp.shared)"
        SendReq["Outbound.send_raw_request()"]
        RunPump["Dispatcher.run()"]
        JSONRPC["JSONRPCDispatcher"]
        Pending["_Pending (Internal State)"]
        Opts["CallOptions"]
    end

    Request --> SendReq
    SendReq --> JSONRPC
    JSONRPC --> Pending
    Pending --> Opts
    Response --> RunPump
    RunPump --> JSONRPC
    Notification --> JSONRPC
    Timeout --> Opts
```
Sources: [src/mcp/shared/dispatcher.py:35-159](), [src/mcp/shared/jsonrpc_dispatcher.py:40-132]()

## Request/Response Correlation

### Request ID Management
Every request carries a unique `RequestId` (string or integer). The SDK performs **ID Coercion** to ensure that stringified integers (e.g., `"7"`) correlate correctly with integer IDs (e.g., `7`), matching the behavior of the TypeScript SDK [src/mcp/shared/dispatcher.py:56-67]().

### Correlation Mechanism
In `JSONRPCDispatcher`, correlation is managed via an internal map of pending requests:

1.  **Outbound**: `send_raw_request` mints a new ID (or uses one from `CallOptions`), creates a `_Pending` entry with a memory stream, and writes the message to the transport [src/mcp/shared/jsonrpc_dispatcher.py:118-122](), [src/mcp/shared/jsonrpc_dispatcher.py:550-565]().
2.  **Inbound**: The `run()` loop receives a message. If it is a response or error, the dispatcher looks up the ID in its pending map [src/mcp/shared/jsonrpc_dispatcher.py:389-405]().
3.  **Completion**: The result is sent through the internal memory stream, waking the original caller [src/mcp/shared/jsonrpc_dispatcher.py:404-405]().

Sources: [src/mcp/shared/jsonrpc_dispatcher.py:118-122](), [src/mcp/shared/jsonrpc_dispatcher.py:389-405](), [src/mcp/shared/dispatcher.py:56-67]()

## Request Lifecycle and Timeouts

### Request Flow Sequence

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Disp as "JSONRPCDispatcher"
    participant Task as "Receive Loop"
    participant Peer as "Remote Peer"
    
    Caller->>Disp: send_raw_request(method, params, opts)
    Disp->>Disp: Mint RequestId
    Disp->>Disp: Register _Pending(id)
    Disp->>Peer: JSONRPCRequest
    
    alt Timeout occurs
        Disp->>Caller: raise MCPError(REQUEST_TIMEOUT)
        Disp->>Peer: notify("notifications/cancelled", {requestId})
    else Response arrives
        Peer->>Task: JSONRPCResponse
        Task->>Disp: Lookup _Pending(id)
        Disp->>Caller: Return Result
    end
```
Sources: [src/mcp/shared/jsonrpc_dispatcher.py:530-580](), [src/mcp/shared/jsonrpc_dispatcher.py:389-405]()

### Timeout Mechanism
Timeouts are configured per-call via `CallOptions["timeout"]` [src/mcp/shared/dispatcher.py:94-95](). If a timeout is reached:
- The dispatcher raises `MCPError` with code `REQUEST_TIMEOUT` [src/mcp/shared/jsonrpc_dispatcher.py:567-573]().
- A `notifications/cancelled` is sent to the peer (if `cancel_on_abandon` is `True`) to allow the peer to stop processing [src/mcp/shared/dispatcher.py:97-102]().

## Error Handling

The dispatcher serves as the primary **exception-to-wire boundary**. Exceptions raised in handlers are mapped to JSON-RPC error objects:

1.  **MCPError**: Carries explicit `ErrorData` (code/message/data) directly to the wire [src/mcp/shared/jsonrpc_dispatcher.py:96-97]().
2.  **ValidationError**: Mapped to `INVALID_PARAMS` (-32602) [src/mcp/shared/jsonrpc_dispatcher.py:98-99]().
3.  **Other Exceptions**: Typically mapped to `INTERNAL_ERROR` or a generic code 0 for legacy compatibility [src/mcp/shared/jsonrpc_dispatcher.py:86-100]().

Sources: [src/mcp/shared/jsonrpc_dispatcher.py:86-100](), [src/mcp/shared/exceptions.py:19-30]()

## The DispatchContext Back-channel

When a request is handled, the dispatcher provides a `DispatchContext`. This context is crucial for protocols that require the server to call back into the client (e.g., tool elicitation or progress reporting).

### Context Capabilities
- **`send_raw_request`**: Sends a request back to the peer. If the transport is stateless (e.g., standard HTTP POST without SSE), this raises `NoBackChannelError` [src/mcp/shared/dispatcher.py:161-168](), [src/mcp/shared/exceptions.py:55-72]().
- **`progress`**: Sends `notifications/progress` updates correlated to the inbound request [src/mcp/shared/jsonrpc_dispatcher.py:171-179]().
- **`cancel_requested`**: An `anyio.Event` that is set if the peer sends a `notifications/cancelled` for the current request [src/mcp/shared/jsonrpc_dispatcher.py:145]().

Sources: [src/mcp/shared/dispatcher.py:161-190](), [src/mcp/shared/jsonrpc_dispatcher.py:135-180](), [src/mcp/shared/exceptions.py:55-72]()

## DirectDispatcher Implementation

`DirectDispatcher` wires two peers together in-process without serialization or JSON-RPC framing [src/mcp/shared/direct_dispatcher.py:1-11]().

- **Direct Invocation**: A `send_raw_request` on one side directly invokes `on_request` on the other side [src/mcp/shared/direct_dispatcher.py:149]().
- **Exception Chaining**: Supports `raise_handler_exceptions` to chain handler errors as `__cause__` for easier debugging in-process [src/mcp/shared/direct_dispatcher.py:12-16]().
- **Lifecycle**: Mirrors `JSONRPCDispatcher` by requiring `run()` to be called before requests can be sent [src/mcp/shared/direct_dispatcher.py:147-148]().

Sources: [src/mcp/shared/direct_dispatcher.py:1-16](), [src/mcp/shared/direct_dispatcher.py:96-124]()

---

# Page: Capabilities & Protocol Negotiation

# Capabilities & Protocol Negotiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client/session-groups.md](docs/client/session-groups.md)
- [docs/get-started/testing.md](docs/get-started/testing.md)
- [docs/migration.md](docs/migration.md)
- [docs/protocol-versions.md](docs/protocol-versions.md)
- [src/mcp/client/_probe.py](src/mcp/client/_probe.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/client/test_probe.py](tests/client/test_probe.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page documents how MCP clients and servers negotiate capabilities and protocol versions. Version 2 of the SDK introduces a significant protocol evolution, moving from a multi-round-trip handshake to a single-exchange discovery probe for modern connections.

## Purpose and Scope

Capability negotiation allows clients and servers to:
- Advertise supported features (tools, resources, prompts, sampling, etc.).
- Agree on a mutually supported protocol version.
- Determine if a connection supports "push-style" features (server-initiated requests).
- Enable zero-round-trip reconnection using cached server identity.

## The Two Protocol Eras

The Model Context Protocol is divided into two distinct eras based on how sessions begin.

| Era | Protocol Version | Handshake Mechanism | Features |
|---|---|---|---|
| **Legacy** | `2025-11-25` (and older) | `initialize` request + `notifications/initialized` | Supports server-initiated requests (sampling, roots, elicitation push). |
| **Modern** | `2026-07-28` | `server/discover` probe | Optimized for performance; server-initiated requests are replaced by multi-round-trip returns. |

Sources: [docs/protocol-versions.md:3-7](), [src/mcp_types/version.py:48-54]()

## Protocol Negotiation (Client-Side)

The `Client` class handles negotiation automatically based on the `mode` parameter in its constructor [docs/protocol-versions.md:7-10]().

### Negotiation Modes

1.  **`mode="auto"` (Default)**: The client sends a `server/discover` probe at the newest modern version. If the server rejects it (legacy server), the client falls back to the `initialize` handshake [docs/protocol-versions.md:15-18](), [src/mcp/client/_probe.py:52-66]().
2.  **`mode="legacy"`**: Forces the `initialize` handshake immediately. Required if the application uses sampling or elicitation callbacks that require a server-to-client request channel [docs/protocol-versions.md:33-53]().
3.  **Version Pin (e.g., `"2026-07-28"`)**: The client assumes the server supports this version. No probe or handshake is sent. `server_info` and `server_capabilities` will be `None` unless `prior_discover` is provided [docs/protocol-versions.md:56-78]().

### The Discovery Probe (`mode="auto"`)

The `negotiate_auto` function drives the connection policy [src/mcp/client/_probe.py:52-66](). It uses a "denylist" approach where most JSON-RPC errors from the probe trigger a fallback to the legacy handshake [src/mcp/client/_probe.py:1-13]().

**Diagram: `negotiate_auto` Logic Flow**

```mermaid
graph TD
    "START[Client.connect()]" --> "Probe[send_discover: 2026-07-28]"
    "Probe" --> "Result{Response?}"
    
    "Result" -- "Success (DiscoverResult)" --> "CheckVersions{Modern version supported?}"
    "CheckVersions" -- "Yes" --> "Adopt[session.adopt(result)]"
    "CheckVersions" -- "No (Legacy Only)" --> "Fallback[session.initialize()]"
    
    "Result" -- "MCPError (-32601/etc)" --> "Fallback"
    
    "Result" -- "MCPError (-32022)" --> "CheckMutual{Mutual modern version?}"
    "CheckMutual" -- "Yes" --> "Retry[send_discover: mutual_version]"
    "CheckMutual" -- "No" --> "Fallback"
    
    "Adopt" --> "READY"
    "Fallback" --> "READY"
    "Retry" --> "Result"
```

Sources: [src/mcp/client/_probe.py:52-113](), [tests/client/test_probe.py:100-156]()

## Capability Exchange

Capabilities are exchanged as part of the initial handshake or probe.

### ClientCapabilities
Advertises features the client provides to the server [src/mcp_types/__init__.py:417-435]():
- `sampling`: Execute LLM sampling requests.
- `elicitation`: Prompt users for input.
- `roots`: List filesystem roots.

### ServerCapabilities
Advertises features the server provides to the client [src/mcp_types/__init__.py:506-524]():
- `prompts`: Prompt templates.
- `resources`: Data exposed via URIs.
- `tools`: Executable functions.
- `logging`: Log message stream.

Sources: [src/mcp_types/__init__.py:417-524]()

## Server-Side Implementation

The low-level `Server` and high-level `MCPServer` (formerly `FastMCP`) handle negotiation via `serve_dual_era_loop` [src/mcp/server/runner.py:66-85]().

### Connection State Management

The `Connection` object tracks the negotiated state for each client [src/mcp/server/connection.py:136-166]().

- **`protocol_version`**: The version string (e.g., `2025-11-25` or `2026-07-28`) [src/mcp/server/connection.py:158-161]().
- **`outbound`**: A channel for server-initiated messages. For modern connections, this is a `NotifyOnlyOutbound` which forbids requests but allows notifications [src/mcp/server/connection.py:120-134]().
- **`initialized`**: An `anyio.Event` set when the session is fully ready [src/mcp/server/connection.py:163-166]().

**Diagram: Server Runner Dispatch Logic**

```mermaid
graph TB
    subgraph "ServerRunner[_on_request]"
        "Inbound[JSON-RPC Request]" --> "Extract[Extract _meta]"
        "Extract" --> "Lookup[Handler Lookup]"
        "Lookup" --> "InitGate{Initialized?}"
        
        "InitGate" -- "No" --> "MethodCheck{Is 'initialize' or 'ping'?}"
        "MethodCheck" -- "No" --> "Error[-32002: Not Initialized]"
        "MethodCheck" -- "Yes" --> "Execute[Invoke Handler]"
        
        "InitGate" -- "Yes" --> "Execute"
    end
```

Sources: [src/mcp/server/runner.py:175-210](), [src/mcp/server/connection.py:136-190]()

## Zero-Round-Trip Reconnection

To avoid the cost of the discovery probe on every connection, clients can cache the `DiscoverResult` and provide it as `prior_discover` in subsequent connections [docs/protocol-versions.md:86-101]().

```python
# Example: Reconnecting with cached discovery
saved_result = client.session.discover_result
async with Client(transport, mode="2026-07-28", prior_discover=saved_result) as client:
    # Connected immediately with full server info and capabilities
    print(client.server_info.name)
```

Sources: [docs/protocol-versions.md:92-101](), [src/mcp/client/session.py:112-120]()

## Feature Detection Summary

| Feature | Legacy (`2025-11-25`) | Modern (`2026-07-28`) |
|---|---|---|
| **Negotiation** | `initialize` (1.5 RTT) | `server/discover` (1 RTT) |
| **Server Identity** | Exchanged in `InitializeResult` | Exchanged in `DiscoverResult` |
| **Server Requests** | Allowed (Sampling, Roots) | Forbidden (use Multi-Round-Trip) |
| **Notifications** | Duplex (both directions) | Duplex (both directions) |
| **Reconnection** | Full handshake required | Instant via `prior_discover` |

Sources: [docs/protocol-versions.md:109-117](), [src/mcp/server/connection.py:120-134](), [src/mcp/server/runner.py:48-54]()

---

# Page: Progress & Notifications

# Progress & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server/session.py](src/mcp/server/session.py)
- [src/mcp/shared/session.py](src/mcp/shared/session.py)
- [tests/interaction/lowlevel/test_flows.py](tests/interaction/lowlevel/test_flows.py)
- [tests/interaction/lowlevel/test_initialize.py](tests/interaction/lowlevel/test_initialize.py)
- [tests/interaction/lowlevel/test_logging.py](tests/interaction/lowlevel/test_logging.py)
- [tests/interaction/lowlevel/test_progress.py](tests/interaction/lowlevel/test_progress.py)
- [tests/interaction/lowlevel/test_roots.py](tests/interaction/lowlevel/test_roots.py)
- [tests/interaction/transports/_stdio_server.py](tests/interaction/transports/_stdio_server.py)
- [tests/interaction/transports/test_hosting_http.py](tests/interaction/transports/test_hosting_http.py)
- [tests/server/test_session.py](tests/server/test_session.py)

</details>



This page documents the notification system in the MCP Python SDK, covering progress reporting, logging, list change notifications, and request correlation. Notifications are one-way messages that do not expect responses, unlike the request/response patterns covered in [JSON-RPC Messages & Types](#5.1).

## Overview

The MCP protocol supports several types of notifications for asynchronous communication. Notifications use the JSON-RPC notification format (omitting the `id` field) as defined in the protocol specification [mcp/shared/session.py:10-23]().

| Notification Type | Direction | Purpose |
|------------------|-----------|---------|
| `ProgressNotification` | Bidirectional | Report incremental progress during long-running operations. |
| `LoggingMessageNotification` | Server → Client | Send log messages for debugging or monitoring (Deprecated SEP-2577). |
| `ResourceUpdatedNotification` | Server → Client | Notify when a subscribed resource changes. |
| `ResourceListChangedNotification` | Server → Client | Notify when available resources change. |
| `ToolListChangedNotification` | Server → Client | Notify when available tools change. |
| `PromptListChangedNotification` | Server → Client | Notify when available prompts change. |
| `RootsListChangedNotification` | Client → Server | Notify when client roots change (Deprecated SEP-2577). |
| `CancelledNotification` | Bidirectional | Notify that a previously sent request has been cancelled. |
| `InitializedNotification` | Client → Server | Confirm initialization handshake is complete. |

**Sources:** [src/mcp/server/session.py:103-143](), [src/mcp/server/session.py:205-224](), [src/mcp/shared/session.py:10-23]()

## Progress Notifications

### Architecture & Correlation

Progress notifications allow servers to report status during operations. They are correlated using a `progressToken` (or `RequestId`) passed in the request's metadata [src/mcp/shared/session.py:7-10]().

```mermaid
sequenceDiagram
    participant C as "ClientSession"
    participant S as "ServerSession"
    participant H as "Handler (e.g. call_tool)"
    
    Note over C,H: Request with Progress Token
    C->>S: Request (method="tools/call", meta={"progress_token": "2"})
    S->>H: ServerRequestContext (meta={"progress_token": "2"})
    
    loop Work in Progress
        H->>S: report_progress(progress=1.0, total=3.0)
        S->>C: ProgressNotification (params={"progress_token": "2", "progress": 1.0, ...})
        C->>C: Invoke progress_callback
    end
    
    H->>S: Return CallToolResult
    S->>C: JSONRPCResponse (id=2)
```

**Diagram: Progress Correlation Flow**

**Sources:** [tests/interaction/lowlevel/test_progress.py:31-56](), [tests/interaction/lowlevel/test_progress.py:59-83](), [src/mcp/server/session.py:39-42]()

### Server-Side Implementation

Servers report progress via `ServerSession.report_progress`. This method delegates to the request-scoped `DispatchContext` to ensure the notification is routed correctly, especially over Streamable HTTP where progress should ride the originating POST's response stream [src/mcp/server/session.py:205-212]().

```python
# Server-side implementation in ServerSession
async def report_progress(
    self, progress: float, total: float | None = None, message: str | None = None
) -> None:
    """Report progress for the current request."""
    await self._request_outbound.progress(progress, total, message)
```

**Sources:** [src/mcp/server/session.py:205-212](), [tests/server/test_session.py:161-172]()

### Client-Side Implementation

Clients provide a `progress_callback` when sending requests. The SDK automatically attaches a `progress_token` (usually the request ID) to the outgoing request metadata [tests/interaction/lowlevel/test_progress.py:86-109]().

```python
# Client-side usage
result = await client.call_tool(
    "download", 
    {}, 
    progress_callback=my_handler
)
```

**Sources:** [tests/interaction/lowlevel/test_progress.py:31-56](), [tests/server/test_session.py:82-98]()

## Logging & Deprecations (SEP-2577)

Under **SEP-2577**, several server-initiated capabilities and notifications are deprecated in favor of client-driven patterns.

### Deprecated Notifications
*   **Logging**: `send_log_message` is deprecated [src/mcp/server/session.py:117-135](). Servers should transition to standard logging or return logs as part of tool results.
*   **Sampling**: `create_message` (server-initiated sampling) is deprecated [src/mcp/server/session.py:146-163]().
*   **Roots**: `list_roots` (server requesting client roots) is deprecated [src/mcp/server/session.py:192-203]().

### Logging Implementation (Legacy)
The `ServerSession.send_log_message` method allows attaching a `related_request_id`. If provided, the notification is routed through the request-specific channel (`_request_outbound`); otherwise, it uses the connection's standalone channel [src/mcp/server/session.py:88-90]().

```python
# Legacy logging with request correlation
await ctx.session.send_log_message(
    level="info",
    data="processing...",
    related_request_id=ctx.request_id
)
```

**Sources:** [src/mcp/server/session.py:118-135](), [tests/interaction/lowlevel/test_logging.py:50-94]()

## List Change Notifications

List change notifications inform the remote party that capabilities have changed, triggering a refresh.

| Method | Notification | Description |
|--------|--------------|-------------|
| `send_resource_list_changed()` | `notifications/resources/list_changed` | Resources added/removed [src/mcp/server/session.py:226-231](). |
| `send_tool_list_changed()` | `notifications/tools/list_changed` | Tools added/removed [src/mcp/server/session.py:233-238](). |
| `send_prompt_list_changed()` | `notifications/prompts/list_changed` | Prompts added/removed [src/mcp/server/session.py:240-245](). |
| `send_resource_updated(uri)` | `notifications/resources/updated` | Content of a specific URI changed [src/mcp/server/session.py:137-143](). |

**Sources:** [src/mcp/server/session.py:226-245](), [tests/server/test_session.py:149-158]()

## Data Flow: Channel Routing

The `ServerSession` acts as a proxy over two `Outbound` channels:
1.  **Request-Scoped Channel (`_request_outbound`)**: Used for notifications related to a specific in-flight request (e.g., progress, correlated logs).
2.  **Standalone Channel (`_connection.outbound`)**: Used for global notifications (e.g., list changes).

```mermaid
graph TD
    subgraph "ServerSession Entities"
        SS["ServerSession"]
        RO["_request_outbound (DispatchContext)"]
        CO["_connection.outbound (Standalone)"]
    end

    subgraph "Routing Logic"
        Check{"Has related_request_id?"}
    end

    SS -->|"send_notification(..., related_request_id)"| Check
    Check -- "Yes" --> RO
    Check -- "No" --> CO

    RO -->|"Streamable HTTP"| POST_Stream["POST Response Stream"]
    CO -->|"Streamable HTTP"| SSE_Stream["SSE GET Stream"]
```

**Diagram: Notification Routing Logic**

**Sources:** [src/mcp/server/session.py:27-42](), [src/mcp/server/session.py:103-111](), [tests/server/test_session.py:121-147]()

---

# Page: Multi-Round-Trip & Input Required

# Multi-Round-Trip & Input Required

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/stories/legacy_elicitation/README.md](examples/stories/legacy_elicitation/README.md)
- [examples/stories/manifest.toml](examples/stories/manifest.toml)
- [examples/stories/mrtr/README.md](examples/stories/mrtr/README.md)
- [examples/stories/refund_desk/README.md](examples/stories/refund_desk/README.md)
- [examples/stories/refund_desk/client.py](examples/stories/refund_desk/client.py)
- [src/mcp/server/elicitation.py](src/mcp/server/elicitation.py)
- [src/mcp/server/mcpserver/resolve.py](src/mcp/server/mcpserver/resolve.py)
- [src/mcp/server/mcpserver/tools/base.py](src/mcp/server/mcpserver/tools/base.py)
- [tests/docs_src/test_dependencies.py](tests/docs_src/test_dependencies.py)
- [tests/interaction/lowlevel/test_elicitation.py](tests/interaction/lowlevel/test_elicitation.py)
- [tests/server/mcpserver/test_resolve.py](tests/server/mcpserver/test_resolve.py)

</details>



The MCP Python SDK implements a sophisticated multi-round-trip (MRTR) system to handle long-running operations and interactive user requirements. This system allows tools to pause execution, request additional information from a user or client, and resume once that information is provided.

## Overview and Purpose

Multi-round-trips are primarily driven by two mechanisms:
1.  **Direct Elicitation**: Explicitly calling `ctx.elicit()` or `ctx.elicit_url()` within a tool body [src/mcp/server/elicitation.py:102-190]().
2.  **Resolver Dependency Injection**: Using the `Resolve` marker to automatically fill tool parameters from functions that may themselves require input [src/mcp/server/mcpserver/resolve.py:1-26]().

The SDK supports two protocol eras for these interactions:
-   **Handshake Era (<= 2025-11-25)**: Uses "push" elicitation where the server sends a standalone request to the client mid-call [examples/stories/legacy_elicitation/README.md:1-19]().
-   **Modern Era (>= 2026-07-28)**: Uses `InputRequiredResult`, where the server returns a specific result type containing `input_requests` and an opaque `request_state`. The client then retries the original call with `input_responses` [examples/stories/mrtr/README.md:1-14]().

Sources: [src/mcp/server/elicitation.py:102-107](), [src/mcp/server/mcpserver/resolve.py:1-26](), [examples/stories/mrtr/README.md:1-14]()

## The InputRequiredResult Lifecycle

When a tool requires input in the modern protocol era, it does not block the connection. Instead, it yields control back to the client.

### Lifecycle State Machine

| State | Description |
| :--- | :--- |
| **Working** | The tool or resolver is executing logic. |
| **Input Required** | Execution is suspended; the server returns `InputRequiredResult` [src/mcp/server/mcpserver/resolve.py:56](). |
| **Resuming** | The client retries the `tools/call` with `input_responses` and the echoed `request_state` [examples/stories/mrtr/README.md:3-7](). |
| **Completed** | The tool finishes and returns a standard `CallToolResult`. |

### Natural Language to Code Entity Mapping (MRTR)

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_REQ["'I need your API key to continue'"]
        NL_ANS["'Here is the key: ABC-123'"]
    end

    subgraph "Code Entity Space (Server)"
        TS["Tool.run()"]
        RES["resolve_arguments()"]
        IRR["InputRequiredResult"]
        RSB["RequestStateBoundary"]
        
        TS -- "calls" --> RES
        RES -- "returns" --> IRR
        IRR -- "sealed by" --> RSB
    end

    NL_REQ -- "requested via" --> IRR
    NL_ANS -- "provided to" --> TS
```

**Entity Mapping**: Links the conceptual requirement for user input to the specific SDK classes that manage the round-trip state and result types.

Sources: [src/mcp/server/mcpserver/resolve.py:145-150](), [src/mcp/server/mcpserver/tools/base.py:123-150](), [examples/stories/mrtr/README.md:1-14]()

## Resolver System & Dependency Injection

The `Resolve` system allows tool parameters to be filled by "resolvers" instead of the LLM. If a resolver returns an `Elicit` marker, the framework handles the round-trip logic automatically [src/mcp/server/mcpserver/resolve.py:102-120]().

### Key Resolver Components

-   **`Resolve(fn)`**: An annotation marker that directs the SDK to run `fn` to provide the parameter value [src/mcp/server/mcpserver/resolve.py:102-107]().
-   **`Elicit(message, schema)`**: A marker returned by a resolver to signal that the user must provide data matching the schema [src/mcp/server/mcpserver/resolve.py:109-120]().
-   **`Sample`**: A marker to request sampling from the client's LLM [src/mcp/server/mcpserver/resolve.py:121-158]().
-   **`ListRoots`**: A marker to request the client's filesystem roots [src/mcp/server/mcpserver/resolve.py:160-161]().

### Dependency Resolution Flow

```mermaid
sequenceDiagram
    participant T as Tool Body
    participant R as Resolver (fn)
    participant S as SDK Infrastructure
    participant C as Client

    T->>S: Invoke Tool
    S->>R: Execute Resolver
    R-->>S: Return Elicit(message, schema)
    S-->>C: Return InputRequiredResult (Round 1)
    C->>S: Retry Tool + input_responses (Round 2)
    S->>R: Re-run Resolver (consults request_state)
    R-->>S: Return Validated Data
    S->>T: Execute Tool Body with Resolved Data
    T-->>C: Final CallToolResult
```

Sources: [src/mcp/server/mcpserver/resolve.py:3-26](), [src/mcp/server/mcpserver/tools/base.py:143-158](), [examples/stories/refund_desk/README.md:1-14]()

## Server-Side Elicitation API

The SDK provides two primary modes for elicitation, accessible via the `Context` object in `MCPServer` or `ServerSession` in the low-level API.

### 1. Form Mode (`elicit_form`)
Used for structured data collection. The server provides a JSON schema (often derived from a Pydantic model), and the client returns a matching JSON object [src/mcp/server/elicitation.py:102-142]().

### 2. URL Mode (`elicit_url`)
Used for out-of-band interactions like OAuth flows or payments. The server provides a URL for the user to visit. The actual data transfer happens outside of MCP, and the server sends an `ElicitCompleteNotification` when finished [src/mcp/server/elicitation.py:145-190]().

Sources: [src/mcp/server/elicitation.py:102-190](), [src/mcp/server/session.py:16-17]()

## Security and Request State

In the modern protocol era, the server must track state across retries. Since MCP servers can be stateless or load-balanced, the SDK uses a `request_state` field to pass opaque, encrypted state back to the client, which the client must echo back [examples/stories/mrtr/README.md:28-34]().

-   **`RequestStateBoundary`**: Middleware that seals (encrypts/signs) the internal server state before sending it to the client and unseals it upon return [examples/stories/mrtr/README.md:53-56]().
-   **`RequestStateSecurity`**: Manages the keys used for sealing. By default, it uses an ephemeral process-local key [examples/stories/mrtr/README.md:28-32]().
-   **Validation**: If the `request_state` is tampered with or expired, the server returns a `-32602` (Invalid Request) error with the reason `invalid_request_state` [examples/stories/mrtr/README.md:47-49]().

Sources: [examples/stories/mrtr/README.md:28-56](), [src/mcp/server/mcpserver/resolve.py:82-83]()

## Client-Side Implementation

The high-level `Client` class manages the multi-round-trip loop automatically if an `elicitation_callback` is provided [examples/stories/mrtr/README.md:39-42]().

-   **Auto-Loop**: The `Client` detects `InputRequiredResult`, invokes the user callback, and retries the call up to `input_required_max_rounds` (default 10) [examples/stories/mrtr/README.md:60-62]().
-   **Manual Loop**: For applications needing to persist state (e.g., across user sessions), `client.session.call_tool(..., allow_input_required=True)` returns the raw `InputRequiredResult` for manual handling [examples/stories/mrtr/README.md:43-46]().

Sources: [examples/stories/mrtr/README.md:39-62](), [src/mcp/client/session.py:1-20]()

---

# Page: Content Types & Structured Output

# Content Types & Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/media.md](docs/servers/media.md)
- [docs_src/media/tutorial001.py](docs_src/media/tutorial001.py)
- [docs_src/media/tutorial002.py](docs_src/media/tutorial002.py)
- [docs_src/media/tutorial003.py](docs_src/media/tutorial003.py)
- [docs_src/media/tutorial004.py](docs_src/media/tutorial004.py)
- [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__init__.py](examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__init__.py)
- [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py](examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py)
- [examples/servers/structured-output-lowlevel/pyproject.toml](examples/servers/structured-output-lowlevel/pyproject.toml)
- [examples/snippets/servers/elicitation.py](examples/snippets/servers/elicitation.py)
- [examples/snippets/servers/notifications.py](examples/snippets/servers/notifications.py)
- [examples/snippets/servers/sampling.py](examples/snippets/servers/sampling.py)
- [examples/snippets/servers/tool_progress.py](examples/snippets/servers/tool_progress.py)
- [src/mcp/__init__.py](src/mcp/__init__.py)
- [tests/docs_src/test_media.py](tests/docs_src/test_media.py)

</details>



## Purpose and Scope

This document describes the MCP protocol's content type system and how the Python SDK handles structured output from tools. It covers:

- **ContentBlock types**: The discriminated union of content types (text, image, audio, tool use/result, resources) used throughout the protocol.
- **Resource content types**: Special content types for resource responses (text/blob resources, embedded resources, resource links).
- **Structured output**: How `MCPServer` (formerly FastMCP) automatically generates schemas and validates tool return values.
- **Media Helpers**: SDK-specific classes (`Image`, `Audio`, `Icon`) for simplified binary handling.
- **Direct result control**: Using `CallToolResult` directly for full control over tool responses.

For protocol-level type definitions and validation, see [JSON-RPC Messages & Types](5.1). For tool implementation patterns, see [Tool System](2.2). For resource implementation, see [Resources & Prompts](2.3).

---

## ContentBlock Union Type

MCP uses a discriminated union type called `ContentBlock` for all content passed through the protocol. The `type` field discriminates between variants, enabling type-safe parsing and validation.

### ContentBlock Hierarchy

```mermaid
graph TB
    subgraph "mcp_types"
        ContentBlock["ContentBlock<br/>(Discriminated Union)"]
        
        subgraph "Tool Response Content"
            TextContent["TextContent<br/>type: 'text'<br/>text: str"]
            ImageContent["ImageContent<br/>type: 'image'<br/>data: str (base64)<br/>mime_type: str"]
            AudioContent["AudioContent<br/>type: 'audio'<br/>data: str (base64)<br/>mime_type: str"]
        end
        
        subgraph "Sampling Content"
            ToolUseContent["ToolUseContent<br/>type: 'tool_use'<br/>id: str<br/>name: str<br/>input: dict"]
            ToolResultContent["ToolResultContent<br/>type: 'tool_result'<br/>tool_use_id: str<br/>content: list[ContentBlock]"]
        end
        
        subgraph "Resource Reference Content"
            ResourceLink["ResourceLink<br/>type: 'resource'<br/>uri: str"]
            EmbeddedResource["EmbeddedResource<br/>type: 'resource'<br/>resource: TextResourceContents | BlobResourceContents"]
        end
    end
    
    ContentBlock --> TextContent
    ContentBlock --> ImageContent
    ContentBlock --> AudioContent
    ContentBlock --> ToolUseContent
    ContentBlock --> ToolResultContent
    ContentBlock --> ResourceLink
    ContentBlock --> EmbeddedResource
```

**Sources:** [src/mcp/__init__.py:1-58](), [docs/servers/media.md:32-34]()

The `ContentBlock` type is used in:
- `CallToolResult.content` - Tool response content [src/mcp/__init__.py:54]()
- `SamplingMessage.content` - Sampling request/response content [src/mcp/__init__.py:119]()
- `ToolResultContent.content` - Nested content in tool results (recursive) [src/mcp/__init__.py:54]()

---

## Tool Response Content Types

Tool responses use `CallToolResult`, which contains a list of `ContentBlock` items. The most common pattern is returning text, but tools can also return images, audio, or combinations of content types.

### TextContent

Text content is the most basic content type for tool responses:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `Literal["text"]` | Content type discriminator |
| `text` | `str` | The actual text content |

**Sources:** [examples/snippets/servers/sampling.py:17-18]()

### ImageContent & AudioContent

Binary content is base64-encoded in the protocol. The SDK provides high-level helpers to handle this encoding automatically.

| Protocol Type | SDK Helper | Fields | Description |
|-------|------|-------------|-------------|
| `ImageContent` | `Image` | `data`, `mime_type` | Base64 image + MIME (e.g., `image/png`) |
| `AudioContent` | `Audio` | `data`, `mime_type` | Base64 audio + MIME (e.g., `audio/wav`) |

**Sources:** [docs/servers/media.md:19-24](), [docs/servers/media.md:54-59]()

---

## Media Helpers (SDK Layer)

The SDK provides `Image`, `Audio`, and `Icon` classes to simplify returning media from tools. These are not protocol types themselves but are converted to `ImageContent` or `AudioContent` blocks when returned from an `@mcp.tool()`.

### SDK Media Flow

```mermaid
graph TD
    subgraph "Python Server Logic"
        File["File on Disk<br/>(logo.png)"]
        Bytes["Raw Bytes<br/>(Pillow/DB)"]
        SDKImage["mcp.server.mcpserver.Image"]
        SDKAudio["mcp.server.mcpserver.Audio"]
    end

    subgraph "Wire Conversion"
        B64["Base64 Encoding"]
        Mime["MIME Type Guessing"]
    end

    subgraph "MCP Protocol (mcp_types)"
        ImageContent["ImageContent"]
        AudioContent["AudioContent"]
    end

    File --> SDKImage
    Bytes --> SDKImage
    SDKImage --> B64
    SDKImage --> Mime
    B64 --> ImageContent
    Mime --> ImageContent
```

**Sources:** [docs/servers/media.md:9-19](), [docs/servers/media.md:50-54](), [tests/docs_src/test_media.py:77-83]()

### Usage Patterns
- **From Path**: `Image(path="logo.png")` guesses MIME type from the suffix [docs/servers/media.md:71-74]().
- **From Bytes**: `Image(data=raw_bytes, format="png")` requires an explicit format [docs/servers/media.md:79-83]().
- **Icons**: Metadata pointers used to decorate servers, tools, and resources. They use a `src` URI rather than carrying data [docs/servers/media.md:86-96]().

---

## Structured Output in Tools

The high-level `MCPServer` automatically converts typed tool return values into structured output, generating JSON schemas from type hints and validating responses.

### Two-Channel Model

Tool results are delivered via two parallel channels:
1. **`content`**: A list of `ContentBlock` items (usually text/media) intended for the Model to "see".
2. **`structured_content`**: A raw dictionary intended for the Client Application to "parse".

**Sources:** [docs/servers/media.md:21-29](), [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py:64-67]()

### Automatic Schema Generation

`MCPServer` uses Pydantic to generate an `output_schema` for tools based on their return type annotations.

| Return Annotation | `output_schema` | `structured_content` |
|-------------------|-----------------|----------------------|
| `str` | `None` (TextContent) | `None` |
| `Image` / `Audio` | `None` (MediaContent) | `None` |
| `Pydantic Model` | JSON Schema | Dict representation |
| `TypedDict` | JSON Schema | Dict representation |

**Sources:** [docs/servers/media.md:29-30](), [tests/docs_src/test_media.py:42-50](), [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py:33-43]()

### Low-Level Implementation
In the low-level `Server` API, developers must manually define the `output_schema` in the `Tool` definition and populate `structured_content` in the `CallToolResult`.

**Sources:** [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py:33-43](), [examples/servers/structured-output-lowlevel/mcp_structured_output_lowlevel/__main__.py:64-67]()

---

## Elicitation and Input Required

When a tool requires additional user input (e.g., confirmation or missing parameters), it uses the elicitation system.

### Elicitation Types

1. **Form Mode**: Collects structured data via a Pydantic schema using `ctx.elicit()`.
2. **URL Mode**: Directs the user to a browser for sensitive operations (OAuth, Payments) using `ctx.elicit_url()`.
3. **Error Pattern**: Raising `UrlElicitationRequiredError` to signal the client must complete a flow before the tool can be called successfully.

**Sources:** [examples/snippets/servers/elicitation.py:1-6](), [examples/snippets/servers/elicitation.py:38-41](), [examples/snippets/servers/elicitation.py:62-66](), [examples/snippets/servers/elicitation.py:89-98]()

---

## Key Classes & Functions

| Entity | Role | Source |
|--------|------|--------|
| `ContentBlock` | Union of all possible content types on the wire. | [src/mcp/__init__.py:1-58]() |
| `Image` / `Audio` | SDK helpers for binary tool results. | [src/mcp/server/mcpserver.py:11]() |
| `Icon` | Metadata for UI branding (URI-based). | [src/mcp/__init__.py:131]() |
| `CallToolResult` | The container for tool outputs (`content` + `structured_content`). | [src/mcp/__init__.py:72]() |
| `UrlElicitationRequiredError` | Exception to trigger client-side URL flows. | [src/mcp/__init__.py:138]() |

**Sources:** [src/mcp/__init__.py:71-142](), [docs/servers/media.md:1-118]()

---

# Page: Low-Level Server API

# Low-Level Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration.md](docs/migration.md)
- [docs_src/caching/__init__.py](docs_src/caching/__init__.py)
- [docs_src/caching/tutorial001.py](docs_src/caching/tutorial001.py)
- [docs_src/caching/tutorial002.py](docs_src/caching/tutorial002.py)
- [src/mcp/server/__init__.py](src/mcp/server/__init__.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page provides an overview of the low-level server API (`mcp.server.lowlevel.Server`, `mcp.server.runner.ServerRunner`, and `mcp.server.session.ServerSession`) for building custom MCP servers with direct protocol control. These classes form the foundation of the MCP server implementation and are wrapped by `MCPServer` (formerly `FastMCP`) for convenience.

**When to use the low-level API:**
- Custom request/response processing logic.
- Integration with existing frameworks.
- Protocol-level debugging and testing.
- Implementing non-standard server behaviors or manual result construction.

**When to use MCPServer instead:** Most use cases are better served by [FastMCP / MCPServer Framework](#2), which provides automatic schema generation, decorator-based APIs, and built-in validation. Only use the low-level API when you need direct protocol access.

**Related sections:**
- For detailed architecture, see [Server Architecture & Handler Registration](#6.1)
- For session lifecycle management, see [ServerSession Management](#6.2)
- For handler implementation, see [Implementing Request Handlers](#6.3)
- For stream and message routing details, see [Session & Stream Management](#6.4)

## Architecture Overview

The low-level server API consists of three primary layers that work together to bridge raw transport streams to typed Python handlers.

**Two-Layer Server Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        Handlers["Request Handlers<br/>(ctx, params)"]
    end
    
    subgraph "Registry Layer (mcp.server.lowlevel.server.Server)"
        Server["Server Class"]
        OnListTools["on_list_tools"]
        OnCallTool["on_call_tool"]
    end
    
    subgraph "Execution Layer (mcp.server.runner.ServerRunner)"
        Runner["ServerRunner"]
        Conn["Connection State"]
        DualEra["serve_dual_era_loop"]
    end
    
    subgraph "Session Layer (mcp.server.session.ServerSession)"
        Session["ServerSession"]
        SendMethods["send_log_message()<br/>create_message()"]
    end
    
    subgraph "Transport Layer"
        ReadStream["ReadStream"]
        WriteStream["WriteStream"]
    end
    
    Handlers --> Server
    Server --> Runner
    Runner --> DualEra
    DualEra --> Session
    Session --> ReadStream
    Session --> WriteStream
```

Sources: [src/mcp/server/lowlevel/server.py:128-187](), [src/mcp/server/runner.py:157-165](), [src/mcp/server/session.py:62-105]()

**Component Responsibilities**

| Component | Purpose | Details |
|-----------|---------|---------|
| `Server` | Registry for request handlers and server metadata. | See [Server Architecture & Handler Registration](#6.1) |
| `ServerRunner` | The per-connection kernel that bridges dispatching to typed handlers. | See [ServerSession Management](#6.2) |
| `Connection` | Holds per-client state, protocol version, and capabilities. | See [Session & Stream Management](#6.4) |
| `ServerRequestContext` | Context object passed to handlers for progress, logging, and elicitation. | See [Implementing Request Handlers](#6.3) |

Sources: [src/mcp/server/lowlevel/server.py:128-200](), [src/mcp/server/runner.py:1-12](), [src/mcp/server/connection.py:136-175]()

## The Server Class

The `Server` class is the central registry for request handlers. Unlike the high-level `MCPServer`, the low-level `Server` registers handlers via its constructor keyword arguments.

**Core Responsibilities:**
1. **Handler Registration**: Constructor arguments like `on_list_tools`, `on_call_tool`, and `on_read_resource` [src/mcp/server/lowlevel/server.py:145-175]().
2. **Capability Derivation**: Automatically generates `ServerCapabilities` based on provided handlers [src/mcp/server/lowlevel/server.py:206-237]().
3. **Lifespan Management**: Provides a `lifespan` hook for resource initialization/cleanup (e.g., database connections) [src/mcp/server/lowlevel/server.py:114-121]().
4. **Middleware Chain**: Supports `ServerMiddleware` for observing or rewriting requests [src/mcp/server/lowlevel/server.py:64-64]().

**Basic Initialization**

```python
from mcp.server.lowlevel import Server
import mcp_types as types

async def my_list_tools(ctx, params):
    return types.ListToolsResult(tools=[...])

server = Server(
    "my_server_name",
    version="1.0.0",
    on_list_tools=my_list_tools
)
```

Sources: [src/mcp/server/lowlevel/server.py:8-20]()

For detailed architecture including handler signatures and return type requirements, see [Server Architecture & Handler Registration](#6.1).

## The ServerRunner and Connection

In v2, `ServerRunner` acts as the execution kernel for a single client connection. It bridges the untyped `JSONRPCDispatcher` to the typed user handlers.

**Core Responsibilities:**
1. **Protocol Negotiation**: Manages the initialization handshake and commits the `protocol_version` [src/mcp/server/runner.py:182-186]().
2. **Context Injection**: Builds `ServerRequestContext` for every request, including OpenTelemetry metadata [src/mcp/server/runner.py:181-183]().
3. **Dual-Era Support**: Drives the `serve_dual_era_loop` to support both legacy (2025-11-25) and modern (2026-07-28) protocol versions [src/mcp/server/runner.py:66-66]().
4. **State Persistence**: The `Connection` object provides a `state` dictionary that persists across all requests from a specific client [src/mcp/server/connection.py:168-169]().

**Key Lifecycle States**

| State | Entity | Description |
|----------|---------|---------|
| `initialized` | `anyio.Event` | Set when `notifications/initialized` arrives from client [src/mcp/server/connection.py:163-166](). |
| `exit_stack` | `AsyncExitStack` | Per-connection teardown, unwound when the connection closes [src/mcp/server/connection.py:171-174](). |

Sources: [src/mcp/server/runner.py:1-12](), [src/mcp/server/connection.py:136-175]()

For detailed session lifecycle and cancellation support, see [ServerSession Management](#6.2).

## Request Handler Pattern

In the low-level API, handlers receive a `ServerRequestContext` and a parameters object (e.g., `CallToolRequestParams`). They must return specific MCP result types or a dictionary.

**Handler Registration and Dispatch**

```mermaid
graph TB
    HandlerFunc["async def my_handler(ctx, params)"]
    
    ServerInit["Server(on_method=my_handler)"]
    
    Runner["ServerRunner(server, connection)"]
    
    IncomingReq["JSON-RPC Request"]
    
    Dispatch["ServerRunner._on_request()"]
    
    Middleware["Middleware Chain"]
    
    Execute["Execute handler callable"]
    
    HandlerFunc --> ServerInit
    ServerInit --> Runner
    IncomingReq --> Dispatch
    Dispatch --> Middleware
    Middleware --> Execute
```

Sources: [src/mcp/server/lowlevel/server.py:128-187](), [src/mcp/server/runner.py:175-200]()

For detailed implementation guidance including `ServerRequestContext` usage and notification sending, see [Implementing Request Handlers](#6.3).

## Running the Server

The `server.run()` method ties the `Server` instance to a transport, creating the necessary session and runner to process messages.

**Example with stdio Transport**

```python
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )
```

Sources: [src/mcp/server/lowlevel/server.py:23-31](), [src/mcp/server/lowlevel/server.py:251-290]()

**run() Method Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `read_stream` | `ReadStream` | Stream for receiving messages from transport [src/mcp/server/lowlevel/server.py:252-252](). |
| `write_stream` | `WriteStream` | Stream for sending messages to transport [src/mcp/server/lowlevel/server.py:253-253](). |
| `initialization_options` | `InitializationOptions` | Server identity and capability configuration [src/mcp/server/lowlevel/server.py:254-254](). |

Sources: [src/mcp/server/lowlevel/server.py:251-255]()

For details on how sessions interact with read/write streams and message routing, see [Session & Stream Management](#6.4).

---

# Page: Server Architecture & Handler Registration

# Server Architecture & Handler Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration.md](docs/migration.md)
- [docs_src/caching/__init__.py](docs_src/caching/__init__.py)
- [docs_src/caching/tutorial001.py](docs_src/caching/tutorial001.py)
- [docs_src/caching/tutorial002.py](docs_src/caching/tutorial002.py)
- [src/mcp/server/__init__.py](src/mcp/server/__init__.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/server/test_lowlevel_exception_handling.py](tests/server/test_lowlevel_exception_handling.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page documents the low-level `Server` class architecture and constructor-based handler registration. The `Server` class provides minimal, explicit control over the MCP protocol without automatic wrapping or magic.

**Scope:** This page covers the `Server` class from [src/mcp/server/lowlevel/server.py](). For the high-level decorator-based API, see [FastMCP / MCPServer Framework](#2). For implementing specific handlers, see [Implementing Request Handlers](#6.3). For session lifecycle management, see [ServerSession Management](#6.2).

## Server Class Overview

The `Server` class is defined in [src/mcp/server/lowlevel/server.py:128-724](). It is a minimal server implementation that:

- Requires explicit handler registration via constructor parameters [src/mcp/server/lowlevel/server.py:129-231]().
- Accepts handlers that receive typed `(ctx, params)` arguments [src/mcp/server/lowlevel/server.py:84-88]().
- Requires handlers to return fully-constructed result types (e.g., `ListToolsResult`) [src/mcp/server/lowlevel/server.py:148-148]().
- Provides no automatic wrapping, validation, or schema generation.
- Derives capabilities directly from registered handlers [src/mcp/server/lowlevel/server.py:333-379]().

**Key Design Principle:** The `Server` class is intentionally minimal. If you want automatic result wrapping, schema generation, or decorator-based registration, use `MCPServer` (see [FastMCP / MCPServer Framework](#2)) which builds on top of `Server`.

```mermaid
graph TB
    subgraph "Constructor Parameters"
        NAME["name: str"]
        VERSION["version: str"]
        ON_LIST_TOOLS["on_list_tools:<br/>Callable[[ctx, params], Awaitable[ListToolsResult]]"]
        ON_CALL_TOOL["on_call_tool:<br/>Callable[[ctx, params], Awaitable[CallToolResult]]"]
        ON_LIST_RESOURCES["on_list_resources:<br/>Callable[[ctx, params], Awaitable[ListResourcesResult]]"]
        ON_READ_RESOURCE["on_read_resource:<br/>Callable[[ctx, params], Awaitable[ReadResourceResult]]"]
        OTHER_HANDLERS["... other on_* handlers"]
    end
    
    subgraph "Server Instance"
        SERVER["Server[LifespanResultT]"]
        REQ_HANDLERS["_request_handlers:<br/>dict[str, HandlerEntry]"]
        NOTIF_HANDLERS["_notification_handlers:<br/>dict[str, HandlerEntry]"]
    end
    
    subgraph "Internal Mapping"
        MAP1["'tools/list' → on_list_tools"]
        MAP2["'tools/call' → on_call_tool"]
        MAP3["'resources/list' → on_list_resources"]
        MAP4["'resources/read' → on_read_resource"]
    end
    
    NAME --> SERVER
    VERSION --> SERVER
    ON_LIST_TOOLS --> MAP1
    ON_CALL_TOOL --> MAP2
    ON_LIST_RESOURCES --> MAP3
    ON_READ_RESOURCE --> MAP4
    OTHER_HANDLERS --> REQ_HANDLERS
    
    MAP1 --> REQ_HANDLERS
    MAP2 --> REQ_HANDLERS
    MAP3 --> REQ_HANDLERS
    MAP4 --> REQ_HANDLERS
    
    SERVER --> REQ_HANDLERS
    SERVER --> NOTIF_HANDLERS
```

**Figure 1: Server Constructor Flow**

Sources: [src/mcp/server/lowlevel/server.py:128-261](), [src/mcp/server/lowlevel/server.py:91-105]()

## Handler Registration via Constructor

Handlers are registered exclusively through constructor keyword arguments. All `on_*` parameters after `name` are keyword-only [src/mcp/server/lowlevel/server.py:133-231]().

The constructor populates internal dictionaries that map method strings to `HandlerEntry` objects:

- `_request_handlers`: Handlers that return results (e.g., `on_list_tools`) [src/mcp/server/lowlevel/server.py:241-255]().
- `_notification_handlers`: Handlers for fire-and-forget notifications (e.g., `on_progress`) [src/mcp/server/lowlevel/server.py:256-261]().

**Constructor Mapping Logic** [src/mcp/server/lowlevel/server.py:241-261]():

```python
# Request handlers are mapped from on_* kwargs to method strings
self._request_handlers: dict[str, HandlerEntry[LifespanResultT]] = {
    "ping": HandlerEntry(types.RequestParams, on_ping or _ping_handler),
    "prompts/list": HandlerEntry(types.PaginatedRequestParams, on_list_prompts),
    "prompts/get": HandlerEntry(types.GetPromptRequestParams, on_get_prompt),
    # ...
    "tools/list": HandlerEntry(types.PaginatedRequestParams, on_list_tools),
    "tools/call": HandlerEntry(types.CallToolRequestParams, on_call_tool),
}
```

**No Decorator-Based Registration:** In the low-level `Server` class, decorators are no longer used for registration. All handlers must be passed to the constructor or added via `add_request_handler` [src/mcp/server/lowlevel/server.py:537-543](). This is a breaking change from v1 [docs/migration.md:24-24]().

Sources: [src/mcp/server/lowlevel/server.py:128-261](), [docs/migration.md:24-24]()

## Handler Signature Requirements

All handlers must follow strict signature requirements defined by their `on_*` parameter type annotations.

### Request Handler Signature

```python
async def handler(
    ctx: ServerRequestContext[LifespanResultT],
    params: RequestParamsType | None
) -> HandlerResult:
```

**Components:**

1. **First argument: `ctx: ServerRequestContext[LifespanResultT]`** - provides access to:
   - `ctx.request_id`: Unique request identifier [src/mcp/server/context.py:34-34]().
   - `ctx.meta`: Request metadata including progress tokens [src/mcp/server/context.py:35-35]().
   - `ctx.session`: The active `ServerSession` [src/mcp/server/context.py:36-36]().
   - `ctx.lifespan_context`: Shared resources from lifespan manager [src/mcp/server/context.py:64-64]().

2. **Second argument: `params: TypedParams | None`** - the typed request parameters:
   - `CallToolRequestParams` for `on_call_tool` [src/mcp/server/lowlevel/server.py:152-152]().
   - `ReadResourceRequestParams` for `on_read_resource` [src/mcp/server/lowlevel/server.py:167-167]().

3. **Return type: `HandlerResult`** - fully constructed result object:
   - `CallToolResult` or `InputRequiredResult` for `on_call_tool` [src/mcp/server/lowlevel/server.py:153-153]().
   - `ListToolsResult` for `on_list_tools` [src/mcp/server/lowlevel/server.py:148-148]().

### Notification Handler Signature

```python
async def handler(
    ctx: ServerRequestContext[LifespanResultT],
    params: NotificationParamsType | None
) -> None:
```

**Key Difference:** Notification handlers return `None` instead of a result type [src/mcp/server/lowlevel/server.py:87-88]().

Sources: [src/mcp/server/lowlevel/server.py:84-88](), [src/mcp/server/context.py:32-71]()

## ServerRequestContext Structure

The `ServerRequestContext` is defined in [src/mcp/server/context.py:61-71]() and provides the execution context for handlers:

```mermaid
graph TB
    subgraph "ServerRequestContext[LifespanResultT]"
        BASE["RequestContext[ServerSession]<br/>━━━━━━━━━━━━━━━━<br/>request_id: RequestId | None<br/>meta: RequestParamsMeta | None<br/>session: ServerSession"]
        
        LIFESPAN["lifespan_context:<br/>LifespanResultT"]
        METHOD["method: str"]
        PARAMS["params: Mapping[str, Any] | None"]
    end
    
    BASE --> LIFESPAN
    BASE --> METHOD
    BASE --> PARAMS
    
    LIFESPAN --> LIFESPAN_DESC["Shared resources from<br/>lifespan context manager<br/>(e.g. database connection)"]
    METHOD --> METHOD_DESC["The JSON-RPC method name"]
    PARAMS --> PARAMS_DESC["Raw request parameters"]
```

**Figure 2: ServerRequestContext Hierarchy**

**Field Purposes:**

| Field | Type | Purpose |
|-------|------|---------|
| `request_id` | `RequestId \| None` | Unique identifier for requests; `None` for notifications [src/mcp/server/context.py:34-34](). |
| `meta` | `RequestParamsMeta \| None` | Request metadata including `progressToken` [src/mcp/server/context.py:35-35](). |
| `session` | `ServerSession` | Active session for sending notifications and progress [src/mcp/server/context.py:36-36](). |
| `lifespan_context` | `LifespanResultT` | Shared resources (DB, config, etc.) from lifespan manager [src/mcp/server/context.py:64-64](). |

Sources: [src/mcp/server/context.py:32-71](), [src/mcp/server/lowlevel/server.py:461-482]()

## Middleware Chain

The `Server` class supports a middleware chain for observing or rewriting requests [src/mcp/server/lowlevel/server.py:199-201](). Middleware are registered via the `middleware` constructor argument.

A middleware is a callable with the signature:
`Callable[[ServerRequestContext[LifespanResultT], CallNext], Awaitable[HandlerResult]]` [src/mcp/server/context.py:28-28]().

```mermaid
graph LR
    REQ["Incoming Request"] --> MW1["Middleware 1"]
    MW1 --> MW2["Middleware 2"]
    MW2 --> HANDLER["Final Handler"]
    HANDLER --> MW2
    MW2 --> MW1
    MW1 --> RES["Outgoing Result"]
```

**Figure 3: Middleware Execution Chain**

Sources: [src/mcp/server/lowlevel/server.py:199-201](), [src/mcp/server/context.py:25-30]()

## Handler Dispatch Flow

The `ServerRunner` class acts as the per-connection kernel that bridges the dispatch layer and the user's handler layer [src/mcp/server/runner.py:1-12]().

```mermaid
sequenceDiagram
    participant Stream as "ReadStream"
    participant Runner as "ServerRunner"
    participant MW as "Middleware Chain"
    participant Handler as "User Handler"
    
    Stream->>Runner: JSON-RPC Request
    Runner->>Runner: _make_context()
    Runner->>MW: _apply_middleware()
    MW->>Handler: handler(ctx, params)
    Handler-->>MW: HandlerResult
    MW-->>Runner: HandlerResult
    Runner->>Runner: _dump_result()
    Runner-->>Stream: JSON-RPC Response
```

**Figure 4: Message Dispatch Sequence**

**Key Steps:**
1. **`ServerRunner._on_request`**: Entry point for requests [src/mcp/server/runner.py:175-214]().
2. **Context Construction**: Creates `ServerRequestContext` with peer metadata [src/mcp/server/runner.py:228-245]().
3. **Middleware Application**: Wraps the final handler in the middleware chain [src/mcp/server/runner.py:202-206]().
4. **Result Dumping**: Validates and serializes the handler's return value [src/mcp/server/runner.py:110-124]().

Sources: [src/mcp/server/runner.py:157-245](), [src/mcp/server/lowlevel/server.py:461-482]()

## Capability Derivation

The `Server` derives its `ServerCapabilities` from registered handlers in `get_capabilities()` [src/mcp/server/lowlevel/server.py:333-379]().

- If `on_list_tools` is provided → `ToolsCapability` is enabled [src/mcp/server/lowlevel/server.py:346-348]().
- If `on_list_resources` is provided → `ResourcesCapability` is enabled [src/mcp/server/lowlevel/server.py:350-353]().
- If `on_list_prompts` is provided → `PromptsCapability` is enabled [src/mcp/server/lowlevel/server.py:342-344]().

**Notification Options:** Flags like `tools_changed` for tools or resources must be explicitly set via `NotificationOptions` [src/mcp/server/lowlevel/server.py:107-111]().

Sources: [src/mcp/server/lowlevel/server.py:333-379](), [src/mcp/server/lowlevel/server.py:107-111]()

## Lifespan Context Management

The `Server` accepts a `lifespan` parameter [src/mcp/server/lowlevel/server.py:141-144] that manages shared resources across the server lifetime.

```python
@asynccontextmanager
async def app_lifespan(server: Server[dict[str, Any]]) -> AsyncIterator[dict[str, Any]]:
    # Setup: initialize resources (e.g., DB connection)
    db = await Database.connect()
    try:
        yield {"db": db}
    finally:
        # Teardown: cleanup resources
        await db.disconnect()

server = Server("my-server", lifespan=app_lifespan)
```

**Access in Handlers:** Handlers receive this yielded context via `ctx.lifespan_context` [src/mcp/server/context.py:64-64]().

Sources: [src/mcp/server/lowlevel/server.py:114-121](), [src/mcp/server/runner.py:333-345](), [src/mcp/server/context.py:64-64]()

---

# Page: ServerSession Management

# ServerSession Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration.md](docs/migration.md)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [src/mcp/server/session.py](src/mcp/server/session.py)
- [src/mcp/shared/session.py](src/mcp/shared/session.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_session.py](tests/server/test_session.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page documents the **ServerSession** class and its core mechanisms for managing communication between MCP servers and clients. In version 2 of the SDK, ServerSession has evolved into a per-request proxy pattern that bridges the connection-level state with request-scoped outbound channels.

For information about the high-level Server API that uses ServerSession internally, see [Server Architecture & Handler Registration](6.1). For details on implementation details of request handlers, see [Implementing Request Handlers](6.3).

## Overview

The `ServerSession` class ([src/mcp/server/session.py:27-37]()) is a per-request proxy built by the kernel (`ServerRunner`) for each inbound request. It exposes the request-scoped outbound channel and the connection's standalone channel to handlers via the `ServerRequestContext`.

Key responsibilities include:
- **Proxying Outbound Messages**: Routing requests and notifications to either the request-specific channel (e.g., a streamable HTTP POST response) or the connection's standalone channel ([src/mcp/server/session.py:88-90]()).
- **Client Capability Access**: Providing access to the negotiated protocol version and client capabilities ([src/mcp/server/session.py:48-70]()).
- **Typed Helpers**: Providing high-level methods for common server-to-client interactions like logging, progress reporting, and elicitation ([src/mcp/server/session.py:118-135]()).
- **Progress Reporting**: Delegating progress updates to the request's specific dispatch context ([src/mcp/server/session.py:449-454]()).

**Sources:** [src/mcp/server/session.py:1-41](), [src/mcp/server/runner.py:62](), [src/mcp/server/runner.py:183]()

## ServerSession Architecture

### Code Entity Mapping
The following diagram maps high-level session concepts to the specific code entities in the v2 SDK.

**Diagram: ServerSession Entity Mapping**
```mermaid
graph TB
    subgraph "ServerRunner (The Kernel)"
        SR_MAKE["_make_context()"]
        SR_RUNNER["ServerRunner"]
    end
    
    subgraph "Connection (Per-Client State)"
        C_OUT["outbound: Outbound"]
        C_CAPS["client_capabilities: ClientCapabilities"]
        C_VER["protocol_version: str"]
    end
    
    subgraph "DispatchContext (Per-Request Channel)"
        DC_OUT["request_outbound"]
        DC_PROG["progress()"]
    end
    
    subgraph "ServerSession (The Proxy)"
        SS_CLASS["ServerSession"]
        SS_SEND_REQ["send_request()"]
        SS_SEND_NOTIF["send_notification()"]
    end
    
    SR_MAKE -->|"Instantiates"| SS_CLASS
    SS_CLASS -->|"Wraps"| DC_OUT
    SS_CLASS -->|"Wraps"| C_OUT
    SS_CLASS -->|"Accesses"| C_CAPS
    SS_CLASS -->|"Accesses"| C_VER
    
    SS_SEND_REQ -->|"If related_request_id present"| DC_OUT
    SS_SEND_REQ -->|"Otherwise"| C_OUT
```

**Sources:** [src/mcp/server/session.py:27-41](), [src/mcp/server/connection.py:136-162](), [src/mcp/server/runner.py:183](), [src/mcp/server/runner.py:228-232]()

## Lifecycle and DispatchContext

Unlike v1, where `ServerSession` was a long-lived object managing the transport, v2 `ServerSession` is ephemeral. It is created during the `_make_context` phase of request processing ([src/mcp/server/runner.py:183]()).

### The Per-Request Proxy Pattern
Each `ServerSession` holds two `Outbound` channels ([src/mcp/server/session.py:30-37]()):
1. **`_request_outbound`**: A `DispatchContext` that represents the channel specific to the current inbound request. On Streamable HTTP, this routes onto the originating POST's response stream ([src/mcp/server/session.py:31-33]()).
2. **`_connection.outbound`**: The standalone channel for the entire connection (e.g., the SSE GET stream or the duplex stdio stream) ([src/mcp/server/session.py:33-34]()).

### Request Routing
When sending a request or notification, the session uses `related_request_id` as a selector ([src/mcp/server/session.py:88-89](), [src/mcp/server/session.py:109]()):
- **Present**: The message is sent via the request-scoped `DispatchContext`.
- **Absent**: The message is sent via the connection's standalone `Outbound` channel.

**Sources:** [src/mcp/server/session.py:28-41](), [src/mcp/server/session.py:88-90](), [src/mcp/server/session.py:109-111](), [tests/server/test_session.py:121-134]()

## Client Capabilities and Protocol Version

`ServerSession` provides read-only access to the connection's negotiated state:

| Property | Description | Source |
|----------|-------------|--------|
| `protocol_version` | The protocol version negotiated during handshake (e.g., `2024-11-05`). | [src/mcp/server/session.py:64-70]() |
| `client_capabilities` | The capabilities declared by the client (prompts, resources, etc.). | [src/mcp/server/session.py:48-56]() |
| `can_send_request` | Whether the current request's channel supports back-channel requests. | [src/mcp/server/session.py:59-61]() |

The `check_client_capability()` method ([src/mcp/server/session.py:113-115]()) allows handlers to verify feature support before attempting an operation.

**Sources:** [src/mcp/server/session.py:48-70](), [src/mcp/server/session.py:113-115](), [src/mcp/server/connection.py:150-161]()

## Server-to-Client Requests and Notifications

The session provides typed methods for interacting with the client.

### Sending Requests
The `send_request` method ([src/mcp/server/session.py:72-101]()) handles JSON-RPC request serialization and result validation:
```python
# Internal implementation detail
result = await channel.send_raw_request(data["method"], data.get("params"), opts)
_methods.validate_client_result(request.method, self.protocol_version, result)
return result_type.model_validate(result)
```

### Cancellation and Progress
- **Cancellation**: Request cancellation is handled at the transport and dispatcher level. `ServerRunner` uses `anyio.CancelScope` to manage the execution of the handler.
- **Progress**: The `report_progress()` method ([src/mcp/server/session.py:449-454]()) delegates to the `DispatchContext`. It ensures that progress notifications are correctly routed to the client via the specific request channel.

### Deprecated Capabilities (SEP-2577)
Following SEP-2577, several server-initiated capabilities are marked as deprecated in the 2026-07-28 protocol era:
- **Logging**: `send_log_message()` ([src/mcp/server/session.py:118-135]()).
- **Sampling**: `create_message()` ([src/mcp/server/session.py:147-198]()).

**Sources:** [src/mcp/server/session.py:72-101](), [src/mcp/server/session.py:117-135](), [src/mcp/server/session.py:449-454](), [src/mcp/server/runner.py:24-36](), [docs/migration.md:27]()

## RequestResponder

In the v2 SDK, the low-level `RequestResponder` ([src/mcp/shared/session.py:16-23]()) is a compatibility stub. The lifecycle of a request is now managed by the `ServerRunner` kernel ([src/mcp/server/runner.py:175-226]()) using a middleware-based execution chain.

When a request arrives:
1. `ServerRunner._on_request` is called by the dispatcher ([src/mcp/server/runner.py:175-180]()).
2. A `ServerRequestContext` is created, which includes the `ServerSession` proxy ([src/mcp/server/runner.py:183]()).
3. The handler is executed within the context of any registered middleware ([src/mcp/server/runner.py:192-202]()).

**Sources:** [src/mcp/server/runner.py:175-202](), [src/mcp/shared/session.py:16-23]()

## Summary of Data Flow

**Diagram: Request-Scoped Data Flow**
```mermaid
graph LR
    subgraph "Inbound"
        REQ["JSONRPCRequest"]
    end
    
    subgraph "Kernel (ServerRunner)"
        CTX["ServerRequestContext"]
        SESS["ServerSession (Proxy)"]
    end
    
    subgraph "Outbound Routing"
        D_CTX["DispatchContext<br/>(Request Channel)"]
        CONN_OUT["Connection.outbound<br/>(Standalone Channel)"]
    end
    
    REQ --> CTX
    CTX --> SESS
    SESS -->|"related_request_id set"| D_CTX
    SESS -->|"related_request_id None"| CONN_OUT
```

**Sources:** [src/mcp/server/session.py:27-41](), [src/mcp/server/runner.py:181-183](), [src/mcp/server/session.py:88-90]()

---

# Page: Implementing Request Handlers

# Implementing Request Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/low-level-server.md](docs/advanced/low-level-server.md)
- [examples/snippets/servers/lowlevel/__init__.py](examples/snippets/servers/lowlevel/__init__.py)
- [examples/snippets/servers/lowlevel/basic.py](examples/snippets/servers/lowlevel/basic.py)
- [examples/snippets/servers/lowlevel/lifespan.py](examples/snippets/servers/lowlevel/lifespan.py)
- [examples/snippets/servers/lowlevel/structured_output.py](examples/snippets/servers/lowlevel/structured_output.py)
- [tests/docs_src/test_mrtr.py](tests/docs_src/test_mrtr.py)
- [tests/interaction/lowlevel/test_flows.py](tests/interaction/lowlevel/test_flows.py)
- [tests/interaction/lowlevel/test_initialize.py](tests/interaction/lowlevel/test_initialize.py)
- [tests/interaction/lowlevel/test_logging.py](tests/interaction/lowlevel/test_logging.py)
- [tests/interaction/lowlevel/test_progress.py](tests/interaction/lowlevel/test_progress.py)
- [tests/interaction/lowlevel/test_roots.py](tests/interaction/lowlevel/test_roots.py)
- [tests/interaction/transports/_stdio_server.py](tests/interaction/transports/_stdio_server.py)
- [tests/interaction/transports/test_hosting_http.py](tests/interaction/transports/test_hosting_http.py)

</details>



This page explains how to implement custom request handlers using the low-level `Server` class. Request handlers are the core mechanism for responding to client requests in the MCP protocol. Unlike the high-level `MCPServer` (FastMCP) framework which uses decorators, the low-level `Server` uses constructor-based handler registration for explicit control over protocol behavior.

## Overview

The `Server` class uses **constructor-based handler registration** via `on_*` keyword arguments. Each handler is a callable that receives a `ServerRequestContext` and request parameters, then returns an appropriate result type. Handlers are stored internally in `_request_handlers` and `_notification_handlers` dictionaries that map method strings to handler callables.

**Handler Categories:**
- **Request handlers**: Process client requests and return typed `*Result` objects (e.g., `ListToolsResult`, `CallToolResult`).
- **Notification handlers**: Process client notifications and return `None`.

**Key Differences from FastMCP:**
- Handlers are registered via constructor parameters, not decorators [docs/advanced/low-level-server.md:23-23]().
- Handlers must construct fully-typed result objects manually; nothing is wrapped or inferred from return annotations [docs/advanced/low-level-server.md:25-25]().
- Handlers receive `ServerRequestContext[LifespanResultT]` for accessing session, metadata, and lifespan state [docs/advanced/low-level-server.md:27-27]().
- Input validation is not performed automatically by the `Server` class; handlers must validate `params.arguments` themselves [docs/advanced/low-level-server.md:66-67]().

Sources: [docs/advanced/low-level-server.md:1-30](), [tests/interaction/transports/_stdio_server.py:56-60]()

## Handler Function Signatures

All request handlers follow a consistent signature pattern:

```python
async def handler_name(
    ctx: ServerRequestContext[LifespanResultT],
    params: RequestParamsType | None
) -> ResultType:
    # Handler implementation
    pass
```

**Parameters:**
- `ctx`: `ServerRequestContext[LifespanResultT]` — provides access to request metadata, the active session, and lifespan context [docs/advanced/low-level-server.md:27-27]().
- `params`: Request-specific parameters type (e.g., `CallToolRequestParams`, `PaginatedRequestParams`) or `None` for parameter-less requests [tests/interaction/transports/_stdio_server.py:30-30]().

**Return Type:**
- Must be a fully-constructed result type from `mcp_types` (e.g., `CallToolResult`, `ListToolsResult`, `EmptyResult`) [tests/interaction/transports/_stdio_server.py:31-31]().

Sources: [docs/advanced/low-level-server.md:23-27](), [tests/interaction/transports/_stdio_server.py:30-53]()

## Registering Handlers via Constructor

The `Server` constructor accepts handler callables as keyword arguments. Each `on_*` parameter corresponds to a specific MCP protocol method.

| Constructor Parameter | MCP Method | Params Type | Result Type |
|----------------------|------------|-------------|-------------|
| `on_list_tools` | `tools/list` | `PaginatedRequestParams \| None` | `ListToolsResult` |
| `on_call_tool` | `tools/call` | `CallToolRequestParams` | `CallToolResult` |
| `on_list_resources` | `resources/list` | `PaginatedRequestParams \| None` | `ListResourcesResult` |
| `on_read_resource` | `resources/read` | `ReadResourceRequestParams` | `ReadResourceResult` |
| `on_subscribe_resource` | `resources/subscribe` | `SubscribeRequestParams` | `EmptyResult` |
| `on_list_prompts` | `prompts/list` | `PaginatedRequestParams \| None` | `ListPromptsResult` |
| `on_get_prompt` | `prompts/get` | `GetPromptRequestParams` | `GetPromptResult` |
| `on_set_logging_level` | `logging/setLevel` | `SetLevelRequestParams` | `EmptyResult` |
| `on_progress` | `notifications/progress` | `ProgressNotificationParams` | `None` |

**Registration Logic:**

Title: Low-level Handler Registration Data Flow
```mermaid
graph TB
    subgraph "InitializationSpace"
        Constructor["Server.__init__"]
        Params["on_* keyword arguments"]
    end

    subgraph "CodeEntitySpace"
        ReqDict["_request_handlers: dict[str, Callable]"]
        NotifDict["_notification_handlers: dict[str, Callable]"]
    end
    
    Constructor -->|"receives"| Params
    Params -->|"Populate internal maps"| Pop["Mapping Logic"]
    Pop -->|"method string -> callable"| ReqDict
    Pop -->|"method string -> callable"| NotifDict
    
    ReqDict -.->|"'tools/list'"| TList["on_list_tools"]
    NotifDict -.->|"'notifications/progress'"| PNotif["on_progress"]
```

Sources: [tests/interaction/transports/_stdio_server.py:56-60](), [tests/interaction/transports/test_hosting_http.py:76-83](), [tests/interaction/lowlevel/test_progress.py:118-122]()

## ServerRequestContext

The `ServerRequestContext[LifespanResultT]` object provides handlers with access to request-specific state and server capabilities.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `request_id` | `RequestId \| None` | Unique identifier for this request [docs/advanced/low-level-server.md:27-27](). |
| `meta` | `RequestParamsMeta \| None` | Request metadata, including `progress_token` [tests/interaction/lowlevel/test_progress.py:70-71](). |
| `session` | `ServerSession` | Active session for sending logs, progress, or notifications [docs/advanced/low-level-server.md:27-27](). |
| `lifespan_context` | `LifespanResultT` | Shared resources (e.g. DB connections) yielded by the lifespan manager [examples/snippets/servers/lowlevel/lifespan.py:75-75](). |

**Accessing Context in Handlers:**

```python
async def handle_call_tool(
    ctx: ServerRequestContext[AppContext],
    params: CallToolRequestParams
) -> CallToolResult:
    # Access lifespan context
    db = ctx.lifespan_context["db"]
    
    # Report progress if a token is present
    if ctx.meta and ctx.meta.get("progress_token"):
        await ctx.session.report_progress(0.5, total=1.0, message="Querying...")

    # Access session to send logs
    await ctx.session.send_log_message(level="info", data="Processing tool call")
    
    return CallToolResult(content=[TextContent(text="Result")])
```

Sources: [docs/advanced/low-level-server.md:27-27](), [examples/snippets/servers/lowlevel/lifespan.py:68-78](), [tests/interaction/lowlevel/test_progress.py:43-48]()

## Implementing Tool Handlers

### Listing Tools
The `on_list_tools` handler returns available tools with their JSON schemas. Unlike the high-level API, schemas must be defined manually as dictionaries.

```python
async def list_tools(ctx: ServerRequestContext, params: PaginatedRequestParams | None) -> ListToolsResult:
    return ListToolsResult(
        tools=[
            Tool(
                name="echo",
                input_schema={
                    "type": "object", 
                    "properties": {"text": {"type": "string"}}, 
                    "required": ["text"]
                },
            )
        ]
    )
```

Sources: [tests/interaction/transports/_stdio_server.py:30-38](), [docs/advanced/low-level-server.md:24-24]()

### Calling Tools
The `on_call_tool` handler is the single entry point for all tools. Dispatching to specific logic is typically handled by checking `params.name`.

```python
async def call_tool(ctx: ServerRequestContext, params: CallToolRequestParams) -> CallToolResult:
    if params.name == "echo":
        text = params.arguments["text"]
        return CallToolResult(content=[TextContent(text=text)])
    
    # Return structured content alongside text
    if params.name == "get_weather":
        weather_data = {"temp": 22}
        return CallToolResult(
            content=[TextContent(text="It is 22 degrees")],
            structured_content=weather_data
        )
    
    raise ValueError(f"Unknown tool: {params.name}")
```

Sources: [tests/interaction/transports/_stdio_server.py:41-48](), [docs/advanced/low-level-server.md:83-85](), [examples/snippets/servers/lowlevel/structured_output.py:43-59]()

## Multi-Round-Trip and Pagination

### Pagination
Handlers for `list_tools`, `list_resources`, and `list_prompts` receive `PaginatedRequestParams`, which may contain a `cursor`. The result can include a `nextCursor` to enable client-side pagination.

Sources: [tests/interaction/transports/_stdio_server.py:30-30](), [mcp_types/index.py:19-19]() (PaginatedRequestParams)

### Input Required (Multi-Round-Trip)
In protocol version `2026-07-28`, a tool or prompt handler can return an `InputRequiredResult` to pause execution and request information from the user via elicitation.

```python
async def handle_get_prompt(ctx, params):
    # If audience is missing, return InputRequiredResult
    return InputRequiredResult(
        result_type="input_required",
        input_requests={
            "audience": ElicitRequest(
                method="elicitation/create",
                params=ElicitRequestFormParams(
                    mode="form",
                    message="Who is the briefing for?",
                    requested_schema={"type": "object", "properties": {"audience": {"type": "string"}}}
                )
            )
        }
    )
```

Sources: [tests/docs_src/test_mrtr.py:31-55](), [tests/docs_src/test_mrtr.py:124-148]()

## Dual-Era Support

The MCP Python SDK supports both the legacy `2025-11-25` and modern `2026-07-28` protocol versions. The `Server.run()` loop handles protocol negotiation and ensures the correct era is used based on the client's capabilities.

Title: Dual-Era Protocol Negotiation
```mermaid
sequenceDiagram
    participant Client
    participant Server as Server.run()
    participant Session as ServerSession

    Client->>Server: initialize (params)
    Note over Server: Negotiate version (auto/legacy/modern)
    Server-->>Client: initialize (result with protocol_version)
    
    alt Modern Era (2026-07-28)
        Note over Session: Support InputRequiredResult & Structured Content
    else Legacy Era (2025-11-25)
        Note over Session: Strip modern fields or fail on modern results
    end
```

Sources: [tests/interaction/transports/test_hosting_http.py:160-162](), [tests/docs_src/test_mrtr.py:102-115]()

## Notifications and Logging

Handlers can use `ctx.session` to send asynchronous notifications back to the client, such as log messages or resource updates.

```python
async def call_tool(ctx: ServerRequestContext, params: CallToolRequestParams) -> CallToolResult:
    # Send a related log message (tied to this request ID)
    await ctx.session.send_log_message(
        level="info", 
        data="Starting work", 
        related_request_id=ctx.request_id
    )
    
    # Notify that a resource has changed
    await ctx.session.send_resource_updated("file:///watched.txt")
    
    return CallToolResult(content=[TextContent(text="Done")])
```

Sources: [tests/interaction/transports/test_hosting_http.py:58-62](), [tests/interaction/lowlevel/test_logging.py:68-73]()

---

# Page: Session & Stream Management

# Session & Stream Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server/session.py](src/mcp/server/session.py)
- [src/mcp/shared/direct_dispatcher.py](src/mcp/shared/direct_dispatcher.py)
- [src/mcp/shared/dispatcher.py](src/mcp/shared/dispatcher.py)
- [src/mcp/shared/jsonrpc_dispatcher.py](src/mcp/shared/jsonrpc_dispatcher.py)
- [src/mcp/shared/session.py](src/mcp/shared/session.py)
- [tests/client/test_streamable_http.py](tests/client/test_streamable_http.py)
- [tests/interaction/lowlevel/test_wire.py](tests/interaction/lowlevel/test_wire.py)
- [tests/interaction/transports/test_client_transport_http.py](tests/interaction/transports/test_client_transport_http.py)
- [tests/interaction/transports/test_streamable_http.py](tests/interaction/transports/test_streamable_http.py)
- [tests/server/test_connection.py](tests/server/test_connection.py)
- [tests/server/test_session.py](tests/server/test_session.py)
- [tests/shared/test_dispatcher.py](tests/shared/test_dispatcher.py)
- [tests/shared/test_jsonrpc_dispatcher.py](tests/shared/test_jsonrpc_dispatcher.py)

</details>



This page documents the low-level session and stream management system in the MCP Python SDK. The architecture has evolved from the `BaseSession` model to a decoupled **Dispatcher** and **Connection** model to support modern protocol features like multiplexed HTTP streams and protocol versioning.

## Core Session Architecture

The SDK uses a tiered architecture to manage communication. The **Transport** handles raw bytes/frames, the **Dispatcher** handles JSON-RPC message correlation and task isolation, and the **Connection** maintains protocol state.

### The Dispatcher Protocol

The `Dispatcher` protocol [src/mcp/shared/dispatcher.py:132-160]() is the call/return boundary. It turns a duplex message channel into an outbound API and an inbound pump. It is deliberately MCP-agnostic, treating methods as strings and params as dictionaries [src/mcp/shared/dispatcher.py:9-17]().

There are two primary implementations:
1.  `JSONRPCDispatcher`: The production implementation for STDIO, SSE, and HTTP [src/mcp/shared/jsonrpc_dispatcher.py:64-68]().
2.  `DirectDispatcher`: An in-memory implementation for testing and embedded servers [src/mcp/shared/direct_dispatcher.py:96-109]().

### Connection State Container

The `Connection` class [src/mcp/server/connection.py:27-38]() (and its counterpart `ClientSession`) acts as the state container for a session. It tracks:
*   **Protocol Version**: Negotiated during handshake (e.g., `2025-11-25`) [src/mcp/server/connection.py:64-70]().
*   **Capabilities**: The client or server capabilities declared during initialization [src/mcp/server/connection.py:49-56]().
*   **Outbound Channel**: The `Outbound` implementation used to send standalone requests [src/mcp/server/connection.py:40-41]().

Title: Session & Dispatcher Architecture
```mermaid
graph LR
    subgraph "Application Layer"
        S["Server / Client"]
        SS["ServerSession / ClientSession"]
    end
    
    subgraph "Protocol Layer"
        C["Connection<br/>(State: protocol_version, caps)"]
        D["JSONRPCDispatcher<br/>(Correlation, Cancellation)"]
    end
    
    subgraph "Transport Layer"
        T["Transport<br/>(stdio, SSE, HTTP)"]
    end
    
    S --> SS
    SS --> C
    C --> D
    D --> T
    T --> D
    D --> SS
```
**Sources:** [src/mcp/shared/dispatcher.py:1-17](), [src/mcp/server/connection.py:27-41](), [src/mcp/shared/jsonrpc_dispatcher.py:64-68]()

## Stream-Based Communication

All sessions operate on a pair of streams defined by `ReadStream` and `WriteStream` protocols [src/mcp/shared/_stream_protocols.py:5-18]().

### SessionMessage Wrapper

Messages crossing the transport boundary are wrapped in `SessionMessage` [src/mcp/shared/message.py:72-75](). This allows the SDK to attach transport-layer metadata, such as HTTP headers or OpenTelemetry spans, without modifying the JSON-RPC payload [src/mcp/shared/message.py:11-23]().

### Read and Write Flow

1.  **Read**: The `JSONRPCDispatcher.run` method [src/mcp/shared/jsonrpc_dispatcher.py:202-225]() pulls `SessionMessage` items from the `ReadStream`.
2.  **Dispatch**: Requests are spawned into new tasks; notifications are routed to handlers.
3.  **Write**: Outbound requests and responses are wrapped in `SessionMessage` and sent via `WriteStream` [src/mcp/shared/jsonrpc_dispatcher.py:286-304]().

**Sources:** [src/mcp/shared/message.py:72-75](), [src/mcp/shared/jsonrpc_dispatcher.py:202-225](), [src/mcp/shared/_stream_protocols.py:5-18]()

## Request/Response Correlation

The `JSONRPCDispatcher` manages concurrent requests using unique IDs and internal response streams.

### Correlation Logic

When `send_raw_request` is called [src/mcp/shared/jsonrpc_dispatcher.py:234-284]():
1.  An ID is minted (or a caller-supplied one is used) [src/mcp/shared/jsonrpc_dispatcher.py:245-255]().
2.  A `_Pending` record is created containing a memory stream [src/mcp/shared/jsonrpc_dispatcher.py:118-123]().
3.  The ID is registered in `_pending_requests` [src/mcp/shared/jsonrpc_dispatcher.py:261]().
4.  The dispatcher waits for the response.

### ID Normalization

The SDK implements `coerce_request_id` [src/mcp/shared/dispatcher.py:56-67]() to handle peers that might stringify integer IDs. This ensures that a request sent with ID `7` matches a response received with ID `"7"` [src/mcp/shared/dispatcher.py:59-61]().

Title: Request Correlation Flow
```mermaid
sequenceDiagram
    participant App as "Application"
    participant D as "JSONRPCDispatcher"
    participant T as "Transport"
    
    App->>D: send_raw_request(method, params)
    D->>D: Mint ID (e.g., 1)
    D->>D: Register _pending_requests[1]
    D->>T: send(JSONRPCRequest(id=1))
    
    Note over T: Peer processes...
    
    T->>D: receive(JSONRPCResponse(id=1, result=...))
    D->>D: Lookup _pending_requests[1]
    D->>App: Return result
```
**Sources:** [src/mcp/shared/jsonrpc_dispatcher.py:234-284](), [src/mcp/shared/dispatcher.py:56-67](), [tests/shared/test_jsonrpc_dispatcher.py:84-107]()

## Cancellation & Progress

### Cancellation Routing

The dispatcher supports two cancellation modes:
*   **Interrupt**: Cancels the `anyio.CancelScope` of the handler task [src/mcp/shared/jsonrpc_dispatcher.py:82]().
*   **Signal**: Only sets the `ctx.cancel_requested` event [src/mcp/shared/jsonrpc_dispatcher.py:83]().

When a `notifications/cancelled` message arrives, the dispatcher identifies the target `requestId` and applies the cancellation to the corresponding `_InFlight` task [src/mcp/shared/jsonrpc_dispatcher.py:349-360]().

### Progress Reporting

Progress notifications (`notifications/progress`) are routed back to the specific `send_raw_request` caller via the `on_progress` callback provided in `CallOptions` [src/mcp/shared/dispatcher.py:104-105](). The dispatcher uses the `progressToken` in the message params to correlate the update to the active request [src/mcp/shared/jsonrpc_dispatcher.py:362-376]().

**Sources:** [src/mcp/shared/jsonrpc_dispatcher.py:81-83](), [src/mcp/shared/jsonrpc_dispatcher.py:349-376](), [src/mcp/shared/dispatcher.py:104-105]()

## Connection Closure Handling

### Graceful Shutdown

When the `JSONRPCDispatcher.run` loop ends (e.g., due to transport closure), it enters a cleanup phase [src/mcp/shared/jsonrpc_dispatcher.py:221-225]().

### In-Flight Cleanup

1.  **Pending Requests**: All waiting `send_raw_request` calls are failed with a `CONNECTION_CLOSED` error [src/mcp/shared/jsonrpc_dispatcher.py:223]().
2.  **In-Flight Handlers**: All active handler tasks are cancelled via their scopes [src/mcp/shared/jsonrpc_dispatcher.py:224]().

This ensures that the application layer does not hang indefinitely if the underlying pipe or socket is severed [tests/interaction/lowlevel/test_wire.py:151-163]().

**Sources:** [src/mcp/shared/jsonrpc_dispatcher.py:221-225](), [tests/interaction/lowlevel/test_wire.py:151-163](), [src/mcp_types/__init__.py:22]() (CONNECTION_CLOSED constant)

## Summary of Key Entities

| Code Entity | Responsibility |
|:---|:---|
| `JSONRPCDispatcher` | Manages JSON-RPC 2.0 framing, ID correlation, and task lifecycle [src/mcp/shared/jsonrpc_dispatcher.py:64](). |
| `DispatchContext` | Per-request interface providing a back-channel for notifications and sub-requests [src/mcp/shared/dispatcher.py:161](). |
| `Connection` | Tracks session-wide state like protocol version and negotiated capabilities [src/mcp/server/connection.py:27](). |
| `ServerSession` | High-level server proxy that routes requests to either the request-scoped or standalone channel [src/mcp/server/session.py:27](). |
| `SessionMessage` | Transport-agnostic envelope for JSON-RPC messages and metadata [src/mcp/shared/message.py:72](). |

**Sources:** [src/mcp/shared/jsonrpc_dispatcher.py:64](), [src/mcp/shared/dispatcher.py:161](), [src/mcp/server/connection.py:27](), [src/mcp/server/session.py:27](), [src/mcp/shared/message.py:72]()

---

# Page: Server-Side Authentication

# Server-Side Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-auth/README.md](examples/servers/simple-auth/README.md)
- [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py](examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/server.py](examples/servers/simple-auth/mcp_simple_auth/server.py)
- [src/mcp/server/auth/handlers/authorize.py](src/mcp/server/auth/handlers/authorize.py)
- [src/mcp/server/auth/handlers/register.py](src/mcp/server/auth/handlers/register.py)
- [src/mcp/server/auth/handlers/revoke.py](src/mcp/server/auth/handlers/revoke.py)
- [src/mcp/server/auth/handlers/token.py](src/mcp/server/auth/handlers/token.py)
- [src/mcp/server/auth/middleware/client_auth.py](src/mcp/server/auth/middleware/client_auth.py)
- [src/mcp/server/auth/provider.py](src/mcp/server/auth/provider.py)
- [src/mcp/server/auth/routes.py](src/mcp/server/auth/routes.py)
- [src/mcp/server/auth/settings.py](src/mcp/server/auth/settings.py)
- [tests/server/auth/test_routes.py](tests/server/auth/test_routes.py)

</details>



Server-side authentication enables MCP servers to protect resources and tools with OAuth 2.1 authentication. MCP servers act as **Resource Servers (RS)** that validate access tokens issued by separate **Authorization Servers (AS)**. This architecture follows the [MCP Authorization Specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization) and implements RFC 9728 (Protected Resource Metadata) for discovery.

For client-side OAuth implementation, see [Authentication & Authorization](#3.4). For handler-level authorization patterns, see [Token Verification & Authorization](#7.1). For AS configuration details, see [Authorization Server Configuration](#7.2).

## OAuth 2.1 Resource Server Architecture

MCP servers implement the Resource Server role in the OAuth 2.1 architecture. Servers validate bearer tokens but delegate user authentication and token issuance to an external Authorization Server.

### Component Architecture

```mermaid
graph TB
    subgraph "External Systems"
        AS["Authorization Server<br/>(OAuth AS)"]
        Client["MCP Client<br/>(with OAuthClientProvider)"]
    end
    
    subgraph "MCP Server Stack"
        subgraph "Middleware Chain"
            AuthMW["ClientAuthenticator<br/>client_auth.py:19-119"]
            TokenH["TokenHandler<br/>token.py:84-180"]
        end
        
        subgraph "Auth Components"
            Verifier["TokenVerifier<br/>provider.py:123-129<br/>(Protocol)"]
            AccessTok["AccessToken<br/>provider.py:52-60"]
            AuthProv["OAuthAuthorizationServerProvider<br/>provider.py:137-214"]
        end
        
        subgraph "Configuration"
            AuthSettings["AuthSettings<br/>settings.py:15-43"]
            RegOpts["ClientRegistrationOptions<br/>settings.py:4-9"]
        end
        
        subgraph "Discovery Endpoints"
            PRMRoute["/.well-known/oauth-protected-resource<br/>routes.py:202"]
            OAuthMetaRoute["/.well-known/oauth-authorization-server<br/>routes.py:94"]
        end
        
        subgraph "Handlers"
            RegH["RegistrationHandler<br/>register.py:28-148"]
            AuthH["AuthorizationHandler<br/>authorize.py:67-214"]
            RevH["RevocationHandler<br/>revoke.py:32-87"]
        end
    end
    
    Client -->|"1. Token Request"| TokenH
    TokenH -->|"2. Authenticate Client"| AuthMW
    AuthMW -->|"3. Verify Credentials"| AuthProv
    AuthProv -->|"4. Return Client Info"| AuthMW
    TokenH -->|"5. Issue AccessToken"| AuthProv
    
    Client -.->|"Discovery: GET"| PRMRoute
    Client -.->|"Discovery: GET"| OAuthMetaRoute
    
    AuthSettings -.->|"Configures"| PRMRoute
    AuthSettings -.->|"Configures"| OAuthMetaRoute
    
    AS -.->|"Introspection/Verification"| Verifier
```

**Sources**: [src/mcp/server/auth/provider.py:52-214](), [src/mcp/server/auth/settings.py:15-43](), [src/mcp/server/auth/routes.py:67-150](), [src/mcp/server/auth/middleware/client_auth.py:19-119]()

### Key Components

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `TokenVerifier` | Protocol defining token validation interface for Resource Servers | [src/mcp/server/auth/provider.py:123-129]() |
| `OAuthAuthorizationServerProvider` | Protocol for implementing an Authorization Server (AS) | [src/mcp/server/auth/provider.py:137-214]() |
| `ClientAuthenticator` | Validates client credentials (secret basic/post) during token exchange | [src/mcp/server/auth/middleware/client_auth.py:19-119]() |
| `AuthSettings` | Configuration for issuer, scopes, and resource identifiers | [src/mcp/server/auth/settings.py:15-43]() |
| `TokenHandler` | Processes `/token` requests for code, refresh, and JWT-bearer grants | [src/mcp/server/auth/handlers/token.py:84-180]() |

**Sources**: [src/mcp/server/auth/provider.py:123-214](), [src/mcp/server/auth/middleware/client_auth.py:19-119](), [src/mcp/server/auth/settings.py:15-43](), [src/mcp/server/auth/handlers/token.py:84-180]()

## Token Verification Flow

MCP servers can operate in two modes: as a standalone **Resource Server (RS)** validating external tokens, or as a combined **Authorization Server (AS)**. In RS mode, the server uses a `TokenVerifier` to check bearer tokens provided by clients.

### Introspection Sequence (Resource Server Mode)

```mermaid
sequenceDiagram
    participant Client
    participant RS as MCPServer (Resource Server)
    participant Verifier as IntrospectionTokenVerifier
    participant AS as Authorization Server
    
    Client->>RS: Call Tool / Read Resource<br/>Authorization: Bearer <token>
    RS->>Verifier: verify_token(token)
    Verifier->>AS: POST /introspect (RFC 7662)
    AS-->>Verifier: { active: true, scope: "user", ... }
    Verifier-->>RS: AccessToken(client_id, scopes, ...)
    RS->>RS: Check required_scopes
    RS-->>Client: Tool Result
```

**Sources**: [examples/servers/simple-auth/mcp_simple_auth/server.py:48-96](), [src/mcp/server/auth/provider.py:123-129]()

## Authorization Server Implementation

When acting as an Authorization Server, the SDK provides handlers for the full OAuth 2.1 lifecycle, including dynamic client registration (RFC 7591) and token revocation (RFC 7009).

### Authorization & Token Handlers
- **`AuthorizationHandler`**: Implements the `/authorize` endpoint supporting the `code` grant type with mandatory PKCE (`S256`) [src/mcp/server/auth/handlers/authorize.py:67-214]().
- **`TokenHandler`**: Handles `/token` exchanges. It supports `authorization_code`, `refresh_token`, and the `jwt-bearer` grant for SEP-990 Identity Assertion [src/mcp/server/auth/handlers/token.py:142-180]().
- **`RegistrationHandler`**: Implements dynamic client registration, allowing clients to obtain `client_id` and `client_secret` programmatically [src/mcp/server/auth/handlers/register.py:32-148]().

**Sources**: [src/mcp/server/auth/handlers/authorize.py:67-214](), [src/mcp/server/auth/handlers/token.py:84-180](), [src/mcp/server/auth/handlers/register.py:32-148]()

## Discovery and Metadata

MCP servers expose discovery endpoints to enable client auto-configuration. These follow RFC 9728 (Protected Resource Metadata) and RFC 8414 (OAuth Authorization Server Metadata).

### Discovery Endpoints
- **Protected Resource Metadata**: `/.well-known/oauth-protected-resource` identifies the AS that protects the MCP server [src/mcp/server/auth/routes.py:202]().
- **Authorization Server Metadata**: `/.well-known/oauth-authorization-server` advertises endpoints for authorization, token, and registration [src/mcp/server/auth/routes.py:94]().

### Identity Assertion (SEP-990)
The SDK supports **Identity Assertion JWT Authorization Grants** (ID-JAG). This allows enterprise identity providers to issue a JWT that the MCP AS exchanges for a local access token [src/mcp/server/auth/provider.py:19-30](). This is advertised in metadata via the `urn:ietf:params:oauth:grant-profile:id-jag` profile [src/mcp/server/auth/routes.py:51]().

**Sources**: [src/mcp/server/auth/routes.py:51-187](), [src/mcp/server/auth/provider.py:19-30](), [src/mcp/shared/auth.py:150-171]()

## Example Implementations

The codebase includes reference implementations for different auth architectures:
- **Split AS/RS**: `mcp-simple-auth-as` and `mcp-simple-auth-rs` demonstrate separate servers communicating via introspection [examples/servers/simple-auth/README.md:9-40]().
- **Legacy Combined**: `mcp-simple-auth-legacy` shows an MCP server acting as its own AS [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py:46-104]().

**Sources**: [examples/servers/simple-auth/README.md:1-136](), [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py:46-104]()

---

# Page: Token Verification & Authorization

# Token Verification & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clients/sse-polling-client/mcp_sse_polling_client/main.py](examples/clients/sse-polling-client/mcp_sse_polling_client/main.py)
- [examples/servers/simple-auth/mcp_simple_auth/auth_server.py](examples/servers/simple-auth/mcp_simple_auth/auth_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/simple_auth_provider.py](examples/servers/simple-auth/mcp_simple_auth/simple_auth_provider.py)
- [examples/servers/simple-auth/mcp_simple_auth/token_verifier.py](examples/servers/simple-auth/mcp_simple_auth/token_verifier.py)
- [src/mcp/server/auth/middleware/bearer_auth.py](src/mcp/server/auth/middleware/bearer_auth.py)
- [src/mcp/server/transport_security.py](src/mcp/server/transport_security.py)
- [tests/client/test_output_schema_validation.py](tests/client/test_output_schema_validation.py)
- [tests/interaction/transports/__init__.py](tests/interaction/transports/__init__.py)
- [tests/server/auth/middleware/test_auth_context.py](tests/server/auth/middleware/test_auth_context.py)
- [tests/server/auth/middleware/test_bearer_auth.py](tests/server/auth/middleware/test_bearer_auth.py)
- [tests/server/auth/test_error_handling.py](tests/server/auth/test_error_handling.py)
- [tests/server/auth/test_protected_resource.py](tests/server/auth/test_protected_resource.py)
- [tests/server/auth/test_provider.py](tests/server/auth/test_provider.py)
- [tests/server/lowlevel/test_helper_types.py](tests/server/lowlevel/test_helper_types.py)
- [tests/server/mcpserver/auth/test_auth_integration.py](tests/server/mcpserver/auth/test_auth_integration.py)
- [tests/server/test_sse_security.py](tests/server/test_sse_security.py)
- [tests/server/test_streamable_http_security.py](tests/server/test_streamable_http_security.py)
- [tests/server/test_transport_security.py](tests/server/test_transport_security.py)
- [tests/server/test_validation.py](tests/server/test_validation.py)
- [tests/shared/test_auth.py](tests/shared/test_auth.py)
- [tests/shared/test_auth_utils.py](tests/shared/test_auth_utils.py)
- [tests/shared/test_exceptions.py](tests/shared/test_exceptions.py)

</details>



This page documents the server-side token verification and authorization system for protecting MCP servers. It covers the middleware stack, token validation interface, and scope enforcement mechanisms that enable MCP servers to act as OAuth 2.1 Resource Servers (RS).

**Scope**: This page focuses on *server-side* token validation and authorization. For client-side OAuth authentication flows, see [Authentication & Authorization (3.4)](). For configuring the authorization server metadata and endpoints, see [Authorization Server Configuration (7.2)]().

## Overview

The MCP Python SDK implements OAuth 2.1 resource server functionality through a layered middleware architecture built on Starlette's authentication system. When a client makes a request to a protected MCP server, the request passes through multiple middleware layers that extract the bearer token, validate it, and enforce scope requirements before reaching the MCP endpoint.

The authentication system consists of four primary components:

- **`TokenVerifier`**: A protocol interface that implementers provide to validate bearer tokens [src/mcp/server/auth/provider.py:10-10]().
- **`BearerAuthBackend`**: Starlette authentication backend that extracts tokens and delegates validation [src/mcp/server/auth/middleware/bearer_auth.py:41-41]().
- **`AuthenticatedUser`**: A user object containing the `AccessToken` and granted scopes [src/mcp/server/auth/middleware/bearer_auth.py:13-13]().
- **`RequireAuthMiddleware`**: ASGI middleware that enforces scope requirements and returns RFC 6750-compliant error responses [src/mcp/server/auth/middleware/bearer_auth.py:69-69]().

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:1-144](), [src/mcp/server/auth/provider.py:1-10]()

## Authentication Middleware Architecture

The following diagram shows the complete middleware stack for an authenticated MCP request:

### Auth Middleware Flow
```mermaid
sequenceDiagram
    participant Client
    participant RequireAuth as "RequireAuthMiddleware"
    participant Starlette as "AuthenticationMiddleware"
    participant BearerAuth as "BearerAuthBackend"
    participant TokenVerif as "TokenVerifier"
    participant MCPApp as "Server"
    
    Client->>RequireAuth: POST /mcp<br/>Authorization: Bearer <token>
    
    Note over RequireAuth: Check if endpoint requires auth
    RequireAuth->>Starlette: Forward to auth middleware
    
    Starlette->>BearerAuth: authenticate(request)
    BearerAuth->>BearerAuth: Extract token from<br/>Authorization header
    
    BearerAuth->>TokenVerif: verify_token(token)
    Note over TokenVerif: Custom validation logic<br/>(e.g., JWT verification,<br/>introspection)
    TokenVerif-->>BearerAuth: AccessToken or None
    
    alt Token is invalid or expired
        BearerAuth-->>Starlette: None
        Starlette-->>RequireAuth: request.user is AnonymousUser
        RequireAuth-->>Client: 401 Unauthorized<br/>WWW-Authenticate: Bearer
    else Token is valid
        BearerAuth-->>Starlette: AuthCredentials(scopes),<br/>AuthenticatedUser(AccessToken)
        Starlette->>Starlette: Set request.auth<br/>and request.user
        Starlette->>RequireAuth: Forward request
        
        RequireAuth->>RequireAuth: Check required_scopes<br/>against request.auth.scopes
        
        alt Insufficient scopes
            RequireAuth-->>Client: 403 Forbidden<br/>WWW-Authenticate: Bearer<br/>error="insufficient_scope"
        else Authorized
            RequireAuth->>MCPApp: Forward to MCP endpoint
            MCPApp->>MCPApp: Process MCP request
            MCPApp-->>Client: 200 OK with response
        end
    end
```

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:41-66](), [src/mcp/server/auth/middleware/bearer_auth.py:93-111]()

## TokenVerifier Interface

The `TokenVerifier` defines the interface that server implementations must provide to validate bearer tokens. This is the primary extension point where custom token validation logic is implemented.

### Interface Definition

```python
class TokenVerifier(Protocol):
    async def verify_token(self, token: str) -> AccessToken | None:
        ...
```
[src/mcp/server/auth/provider.py:10-12]()

The `verify_token` method receives the raw token string (after "Bearer " prefix is stripped [src/mcp/server/auth/middleware/bearer_auth.py:55-55]()) and must return:

- **`AccessToken` object**: Contains token metadata including `client_id`, `scopes` (list of granted permissions), and `expires_at` [src/mcp/server/auth/provider.py:10-10]().
- **`None`**: Indicates the token is invalid.

### AccessToken Structure

The `AccessToken` object provides structured information about the authenticated principal. It can be populated from a local database or a remote introspection endpoint [examples/servers/simple-auth/mcp_simple_auth/simple_auth_provider.py:110-112]().

| Field | Type | Description |
|-------|------|-------------|
| `token` | `str` | The raw token string. |
| `client_id` | `str` | OAuth client identifier. |
| `scopes` | `list[str]` | List of OAuth scopes granted to this token. |
| `expires_at` | `int \| None` | Unix timestamp for token expiration. |
| `subject` | `str \| None` | The principal (user) identifier (RFC 7662 `sub`). |
| `claims` | `dict[str, Any]` | Additional JWT claims or introspection data. |

Sources: [src/mcp/server/auth/provider.py:10-10](), [examples/servers/simple-auth/mcp_simple_auth/auth_server.py:114-126]()

## BearerAuthBackend

`BearerAuthBackend` is a Starlette `AuthenticationBackend` that integrates `TokenVerifier` into the Starlette authentication middleware stack. It handles extraction and validation delegation.

### Token Extraction and Validation

The backend performs the following steps in `authenticate()`:
1. Extracts the `Authorization` header from the `HTTPConnection` [src/mcp/server/auth/middleware/bearer_auth.py:48-51]().
2. Verifies the scheme is "Bearer" (case-insensitive) [src/mcp/server/auth/middleware/bearer_auth.py:52-53]().
3. Calls `token_verifier.verify_token(token)` [src/mcp/server/auth/middleware/bearer_auth.py:58-58]().
4. Checks if the token is expired using `expires_at` against current `time.time()` [src/mcp/server/auth/middleware/bearer_auth.py:63-64]().

### Authentication Result

If successful, it returns a tuple of `AuthCredentials` and `AuthenticatedUser` [src/mcp/server/auth/middleware/bearer_auth.py:66-66]().
- **`AuthCredentials`**: Initialized with the scopes from the token [src/mcp/server/auth/middleware/bearer_auth.py:66-66]().
- **`AuthenticatedUser`**: Stores the `AccessToken` in `user.access_token` and sets `user.scopes` [src/mcp/server/auth/middleware/bearer_auth.py:18-19]().

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:41-66]()

## RequireAuthMiddleware

`RequireAuthMiddleware` enforces authorization by checking scopes and handling error responses.

### Scope Enforcement

The middleware checks that **all** scopes in `required_scopes` are present in the `AuthCredentials` object found in the ASGI scope [src/mcp/server/auth/middleware/bearer_auth.py:103-109]().

### Error Responses

The middleware returns RFC 6750-compliant error responses using the `_send_auth_error` method [src/mcp/server/auth/middleware/bearer_auth.py:113-144]().

| Error | Status Code | Header: `WWW-Authenticate` |
|-------|-------------|---------------------------|
| Unauthenticated | 401 | `Bearer error="invalid_token", description="Authentication required"` [src/mcp/server/auth/middleware/bearer_auth.py:96-98]() |
| Forbidden | 403 | `Bearer error="insufficient_scope", description="Required scope: ..."` [src/mcp/server/auth/middleware/bearer_auth.py:106-109]() |

If `resource_metadata_url` is provided during initialization, it is included in the `WWW-Authenticate` header as a hint for the client to discover the authorization server [src/mcp/server/auth/middleware/bearer_auth.py:117-118]().

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:69-144]()

## Code Entity Mapping

The following diagrams map high-level authentication concepts to specific classes and methods.

### Authentication Entity Map
```mermaid
graph LR
    subgraph "Auth Flow Entities"
        Verifier["TokenVerifier<br/>(Protocol)"]
        Backend["BearerAuthBackend<br/>(AuthenticationBackend)"]
        User["AuthenticatedUser<br/>(SimpleUser)"]
        Middleware["RequireAuthMiddleware<br/>(ASGI Middleware)"]
    end

    subgraph "Data Structures"
        Token["AccessToken<br/>(BaseModel)"]
        Creds["AuthCredentials<br/>(Starlette)"]
    end

    Verifier -- "returns" --> Token
    Backend -- "uses" --> Verifier
    Backend -- "creates" --> User
    Backend -- "creates" --> Creds
    Middleware -- "checks" --> Creds
    Middleware -- "checks" --> User
    
    style Verifier stroke-dasharray: 5 5
```

### Authorization Context Mapping
```mermaid
graph TD
    subgraph "Principal Identification"
        PComp["principal_components()"]
        ACtx["authorization_context()"]
    end

    subgraph "Entities"
        AToken["AccessToken"]
        AuthUser["AuthenticatedUser"]
        Context["AuthorizationContext<br/>(TypedDict)"]
    end

    AToken -- "input to" --> PComp
    PComp -- "extracts" --> ID["client_id, issuer, subject"]
    AuthUser -- "input to" --> ACtx
    ACtx -- "uses" --> PComp
    ACtx -- "returns" --> Context
```

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:13-38](), [src/mcp/server/auth/provider.py:3-10]()

## AuthContext and Principal Identification

To ensure session security, especially for stateful transports like SSE or StreamableHTTP, the SDK provides utilities to identify the principal represented by a token.

- **`principal_components(token)`**: Extracts the triple of `(client_id, issuer, subject)` from an `AccessToken` [src/mcp/server/auth/provider.py:3-3]().
- **`authorization_context(user)`**: Converts an `AuthenticatedUser` into an `AuthorizationContext` (a `TypedDict` containing `client_id`, `issuer`, and `subject`) [src/mcp/server/auth/middleware/bearer_auth.py:28-38]().

This context is used by transports to compare the principal that created a session against the principal making subsequent requests, preventing session hijacking [src/mcp/server/auth/middleware/bearer_auth.py:29-32]().

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:22-38](), [src/mcp/server/auth/provider.py:3-3]()

## Resource Server Role (RFC 8707)

In the OAuth triangle, the MCP server acts as the **Resource Server**. It uses the following utilities to handle Resource Indicators:

- **`resource_url_from_server_url(url)`**: Generates a canonical resource indicator by removing fragments and lowercasing components [tests/shared/test_auth_utils.py:10-48]().
- **`check_resource_allowed(requested, authorized)`**: Performs hierarchical path matching to determine if a token authorized for a parent path (e.g., `https://example.com/api`) is valid for a specific resource (e.g., `https://example.com/api/v1/tools`) [tests/shared/test_auth_utils.py:77-110]().

Sources: [tests/shared/test_auth_utils.py:1-124]()

## Summary of Key Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `TokenVerifier` | [src/mcp/server/auth/provider.py:10]() | Protocol for custom token validation logic (JWT/Introspection). |
| `BearerAuthBackend` | [src/mcp/server/auth/middleware/bearer_auth.py:41]() | Starlette backend to bridge tokens to `request.user`. |
| `RequireAuthMiddleware` | [src/mcp/server/auth/middleware/bearer_auth.py:69]() | ASGI middleware for scope-based access control. |
| `AuthenticatedUser` | [src/mcp/server/auth/middleware/bearer_auth.py:13]() | User object containing the validated `AccessToken`. |
| `AuthorizationContext` | [src/mcp/server/auth/middleware/bearer_auth.py:22]() | TypedDict used for principal comparison across requests. |

Sources: [src/mcp/server/auth/middleware/bearer_auth.py:1-144](), [src/mcp/server/auth/provider.py:1-10]()

---

# Page: Authorization Server Configuration

# Authorization Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-auth/README.md](examples/servers/simple-auth/README.md)
- [examples/servers/simple-auth/mcp_simple_auth/auth_server.py](examples/servers/simple-auth/mcp_simple_auth/auth_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py](examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/server.py](examples/servers/simple-auth/mcp_simple_auth/server.py)
- [examples/servers/simple-auth/mcp_simple_auth/simple_auth_provider.py](examples/servers/simple-auth/mcp_simple_auth/simple_auth_provider.py)
- [examples/servers/simple-auth/mcp_simple_auth/token_verifier.py](examples/servers/simple-auth/mcp_simple_auth/token_verifier.py)
- [src/mcp/server/auth/handlers/authorize.py](src/mcp/server/auth/handlers/authorize.py)
- [src/mcp/server/auth/handlers/register.py](src/mcp/server/auth/handlers/register.py)
- [src/mcp/server/auth/handlers/revoke.py](src/mcp/server/auth/handlers/revoke.py)
- [src/mcp/server/auth/handlers/token.py](src/mcp/server/auth/handlers/token.py)
- [src/mcp/server/auth/middleware/client_auth.py](src/mcp/server/auth/middleware/client_auth.py)
- [src/mcp/server/auth/provider.py](src/mcp/server/auth/provider.py)
- [src/mcp/server/auth/routes.py](src/mcp/server/auth/routes.py)
- [src/mcp/server/auth/settings.py](src/mcp/server/auth/settings.py)
- [tests/server/auth/test_routes.py](tests/server/auth/test_routes.py)
- [tests/server/mcpserver/auth/test_auth_integration.py](tests/server/mcpserver/auth/test_auth_integration.py)

</details>



This page documents the configuration of OAuth 2.1 authorization servers for MCP servers, including `AuthSettings`, issuer configuration, OAuth metadata endpoints, and integration with authorization servers. It covers the implementation of the `OAuthAuthorizationServerProvider`, related handlers, and support for the Identity Assertion JWT Authorization Grant (SEP-990). For token verification and middleware, see [7.1 Token Verification & Authorization]().

## Overview

MCP servers support two primary OAuth deployment modes:

1.  **Resource Server (RS) Mode**: The MCP server validates tokens issued by a separate Authorization Server. This is the modern architecture recommended by SEP-990 and RFC 9728 [examples/servers/simple-auth/mcp_simple_auth/server.py:48-75]().
2.  **Authorization Server (AS) Mode**: The MCP server acts as both AS and RS, handling OAuth flows, client registration, and token issuance [examples/servers/simple-auth/mcp_simple_auth/auth_server.py:54-78]().

Configuration is centralized in `AuthSettings`, while behavior is defined by implementing the `OAuthAuthorizationServerProvider` protocol.

**Sources:** [src/mcp/server/auth/settings.py:15-43](), [src/mcp/server/auth/provider.py:137-230]()

## Configuration Architecture

The following diagram bridges the high-level configuration concepts to the specific code entities used to generate the OAuth infrastructure.

### Configuration to Code Entity Mapping
```mermaid
graph TB
    subgraph "Configuration Space"
        AuthSettings["AuthSettings"]
        ClientRegOpts["ClientRegistrationOptions"]
        RevocationOpts["RevocationOptions"]
        
        AuthSettings --> ClientRegOpts
        AuthSettings --> RevocationOpts
    end
    
    subgraph "Code Entity Space (Handlers & Providers)"
        Provider["OAuthAuthorizationServerProvider"]
        AuthHandler["AuthorizationHandler"]
        TokenHandler["TokenHandler"]
        RegHandler["RegistrationHandler"]
        RevokeHandler["RevocationHandler"]
        MetaHandler["MetadataHandler"]
        PRMetaHandler["ProtectedResourceMetadataHandler"]
    end
    
    subgraph "Transport Space (Routes)"
        WellKnownAS["/.well-known/oauth-authorization-server"]
        WellKnownRS["/.well-known/oauth-protected-resource"]
        AuthRoute["/authorize"]
        TokenRoute["/token"]
        RegRoute["/register"]
        RevokeRoute["/revoke"]
    end

    AuthSettings --> MetaHandler
    AuthSettings --> PRMetaHandler
    ClientRegOpts --> RegHandler
    RevocationOpts --> RevokeHandler
    
    Provider --> AuthHandler
    Provider --> TokenHandler
    Provider --> RegHandler
    Provider --> RevokeHandler

    MetaHandler --> WellKnownAS
    PRMetaHandler --> WellKnownRS
    AuthHandler --> AuthRoute
    TokenHandler --> TokenRoute
    RegHandler --> RegRoute
    RevokeHandler --> RevokeRoute
```
**Sources:** [src/mcp/server/auth/routes.py:67-149](), [src/mcp/server/auth/provider.py:137-162](), [src/mcp/server/auth/handlers/metadata.py:12-13]()

## OAuth Authorization Server Provider

The `OAuthAuthorizationServerProvider` is a `Protocol` that defines the interface for an MCP server acting as an Authorization Server. Implementations must handle client lifecycle, authorization codes, and token exchange.

### Key Protocol Methods
| Method | Purpose | Source |
| :--- | :--- | :--- |
| `get_client` | Retrieves `OAuthClientInformationFull` by ID. | [src/mcp/server/auth/provider.py:138-149]() |
| `register_client` | Saves client metadata during dynamic registration. | [src/mcp/server/auth/provider.py:151-162]() |
| `authorize` | Handles `/authorize` and returns a redirect URL. | [src/mcp/server/auth/provider.py:164-204]() |
| `load_authorization_code` | Retrieves an `AuthorizationCode` for validation. | [src/mcp/server/auth/provider.py:207-219]() |
| `exchange_authorization_code` | Converts a code into an `OAuthToken`. | [src/mcp/server/auth/provider.py:221-236]() |
| `exchange_identity_assertion` | Exchanges an ID-JAG (SEP-990) for a token. | [src/mcp/server/auth/provider.py:255-267]() |
| `load_refresh_token` | Loads a `RefreshToken` for rotation. | [src/mcp/server/auth/provider.py:238-246]() |
| `refresh_token` | Issues new tokens using a refresh token. | [src/mcp/server/auth/provider.py:248-261]() |

**Sources:** [src/mcp/server/auth/provider.py:137-270]()

## Authorization Server Routes

The function `create_auth_routes` generates the Starlette routes required for a compliant OAuth 2.1 server.

### Route Generation Logic
1.  **Issuer Validation**: The `issuer_url` must be HTTPS (except for loopback) and cannot contain fragments or queries [src/mcp/server/auth/routes.py:24-43]().
2.  **Metadata**: Generates the RFC 8414 metadata endpoint at `/.well-known/oauth-authorization-server` [src/mcp/server/auth/routes.py:93-100]().
3.  **Core Endpoints**: Always mounts `/authorize` and `/token` [src/mcp/server/auth/routes.py:102-118]().
4.  **Conditional Endpoints**: Mounts `/register` and `/revoke` only if enabled in `AuthSettings` [src/mcp/server/auth/routes.py:120-147]().

### Data Flow: Token Request Handling
The `TokenHandler` processes `POST` requests to the `/token` endpoint, supporting `authorization_code`, `refresh_token`, and `jwt-bearer` (Identity Assertion) grants.

```mermaid
sequenceDiagram
    participant Client
    participant TH as "TokenHandler"
    participant Auth as "ClientAuthenticator"
    participant Prov as "OAuthAuthorizationServerProvider"

    Client->>TH: POST /token (grant_type, code/refresh_token/assertion, client_auth)
    TH->>Auth: authenticate_request(request)
    Auth-->>TH: OAuthClientInformationFull
    
    alt grant_type == "authorization_code"
        TH->>Prov: load_authorization_code(client, code)
        Prov-->>TH: AuthorizationCode
        Note over TH: Verify PKCE (S256), expiry, & redirect_uri
        TH->>Prov: exchange_authorization_code(client, code)
        Prov-->>TH: OAuthToken
    else grant_type == "refresh_token"
        TH->>Prov: load_refresh_token(client, refresh_token)
        Prov-->>TH: RefreshToken
        TH->>Prov: refresh_token(client, refresh_token)
        Prov-->>TH: OAuthToken
    else grant_type == "jwt-bearer" (SEP-990)
        Note over TH: Validate Identity Assertion enabled
        TH->>Prov: exchange_identity_assertion(client, params)
        Prov-->>TH: OAuthToken
    end
    
    TH-->>Client: 200 OK (JSON OAuthToken)
```
**Sources:** [src/mcp/server/auth/handlers/token.py:103-210](), [src/mcp/server/auth/routes.py:109-117]()

## Metadata Management

The SDK implements RFC 8414 (Authorization Server Metadata), RFC 7591 (Dynamic Client Registration Metadata), and RFC 9728 (Protected Resource Metadata).

### OAuth Metadata (RFC 8414)
The `build_metadata` function constructs the `OAuthMetadata` model. Key fields include:
*   **Issuer**: The base URL of the AS. Comparison is exact string-based, so trailing slashes are preserved based on configuration [src/mcp/server/auth/settings.py:16-20]().
*   **Endpoints**: Hardcoded to `/authorize` and `/token` [src/mcp/server/auth/routes.py:159-160]().
*   **Identity Assertion**: If `supports_identity_assertion` is true, the `jwt-bearer` grant and `id-jag` profile are advertised [src/mcp/server/auth/routes.py:166-168]().

**Sources:** [src/mcp/server/auth/routes.py:152-192]()

### Protected Resource Metadata (RFC 9728)
When operating in Resource Server mode, the server exposes metadata at `/.well-known/oauth-protected-resource`. This allows clients to discover which Authorization Servers are trusted by the MCP server.

**Sources:** [src/mcp/server/auth/handlers/metadata.py:40-52](), [examples/servers/simple-auth/mcp_simple_auth/server.py:52-75]()

## Dynamic Client Registration (DCR)

The `RegistrationHandler` implements RFC 7591 Section 3.1.

### Registration Requirements
*   **Grant Types**: Must include `authorization_code`. `jwt-bearer` (Identity Assertion) is explicitly forbidden for self-registered clients to prevent unauthorized access to enterprise hooks [src/mcp/server/auth/handlers/register.py:73-95]().
*   **Response Types**: Must include `code` [src/mcp/server/auth/handlers/register.py:99-106]().
*   **Client Secrets**: The handler generates a cryptographically secure 32-byte hex string if the auth method is not `none` [src/mcp/server/auth/handlers/register.py:54-57]().

**Sources:** [src/mcp/server/auth/handlers/register.py:32-148]()

## Revocation Handler

The `RevocationHandler` implements RFC 7009 for invalidating access or refresh tokens. It requires client authentication via the `ClientAuthenticator` before allowing revocation of a token associated with that client.

**Sources:** [src/mcp/server/auth/handlers/revoke.py:22-50](), [src/mcp/server/auth/routes.py:136-147]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clients/simple-auth-client/pyproject.toml](examples/clients/simple-auth-client/pyproject.toml)
- [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py](examples/clients/simple-chatbot/mcp_simple_chatbot/main.py)
- [examples/clients/simple-chatbot/pyproject.toml](examples/clients/simple-chatbot/pyproject.toml)
- [examples/servers/simple-prompt/mcp_simple_prompt/server.py](examples/servers/simple-prompt/mcp_simple_prompt/server.py)
- [examples/servers/simple-resource/mcp_simple_resource/server.py](examples/servers/simple-resource/mcp_simple_resource/server.py)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py)
- [examples/servers/simple-tool/mcp_simple_tool/server.py](examples/servers/simple-tool/mcp_simple_tool/server.py)
- [tests/issues/test_88_random_error.py](tests/issues/test_88_random_error.py)

</details>



This page provides a high-level overview of practical, working examples for building MCP servers and clients using the Python SDK. Each example demonstrates core patterns and best practices for common use cases, ranging from simple local scripts to production-grade HTTP applications.

For in-depth walkthroughs of specific example categories, please refer to the following child pages:
- **[Simple Server Examples](#8.1)** — Basic usage of resources, tools, and prompts using both the low-level `Server` class and high-level `MCPServer`/`FastMCP` decorators.
- **[StreamableHTTP Server Examples](#8.2)** — Production-ready stateful and stateless HTTP servers with event stores and session management.
- **[Client Integration Examples](#8.3)** — Building clients, managing transports, and handling server capabilities via `ClientSession`.
- **[OAuth Authentication Flow Example](#8.4)** — End-to-end authentication implementation using `OAuthClientProvider` and identity assertion.

## Overview of Example Projects

The SDK includes several reference implementations located in the `examples/` directory. These projects serve as the primary documentation for implementing protocol features like tool calling, resource exposure, and notification streams.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level MCP concepts to the specific code entities used across the examples.

**Entity Association Diagram**:
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Resource (Data)"]
        T["Tool (Action)"]
        P["Prompt (Template)"]
        TR["Transport (Channel)"]
    end

    subgraph "Code Entity Space (SDK)"
        R_CODE["mcp.server.Server(on_read_resource=...)<br/>types.TextResourceContents"]
        T_CODE["mcp.server.Server(on_call_tool=...)<br/>types.CallToolResult"]
        P_CODE["mcp.server.Server(on_get_prompt=...)<br/>types.PromptMessage"]
        TR_CODE["stdio_server<br/>app.streamable_http_app()"]
    end

    R --- R_CODE
    T --- T_CODE
    P --- P_CODE
    TR --- TR_CODE
```
**Sources**: [examples/servers/simple-resource/mcp_simple_resource/server.py:72-76](), [examples/servers/simple-tool/mcp_simple_tool/server.py:61-65](), [examples/servers/simple-prompt/mcp_simple_prompt/server.py:79-83]()

## Server Example Categories

### Simple Server Examples
These examples demonstrate the fundamental building blocks of MCP using the low-level `Server` API. They are ideal for learning how the protocol handles individual capabilities like static data exposure and dynamic function calling.
- **simple-resource**: Demonstrates `handle_list_resources` and `handle_read_resource` patterns, returning `types.TextResourceContents` [examples/servers/simple-resource/mcp_simple_resource/server.py:24-60]().
- **simple-tool**: Shows how to define manual `input_schema` and handle `call_tool` requests for a website fetcher [examples/servers/simple-tool/mcp_simple_tool/server.py:18-50]().
- **simple-prompt**: Illustrates generating `PromptMessage` sequences with optional arguments [examples/servers/simple-prompt/mcp_simple_prompt/server.py:32-68]().

For details, see [Simple Server Examples](#8.1).

### StreamableHTTP Server Examples
These examples focus on the `StreamableHTTP` transport, which is recommended for production web deployments and supports advanced features like resumability.
- **Stateful**: Uses `InMemoryEventStore` to support session resumability, allowing clients to replay missed events via `Last-Event-ID` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:115-129]().
- **Stateless**: Configured with `stateless_http=True` for serverless environments where session state is not preserved on the server [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:101-105]().

For details, see [StreamableHTTP Server Examples](#8.2).

## Client & Integration Examples

### Client Implementation
The SDK provides a `ClientSession` for managing communication with servers.
- **simple-chatbot**: A terminal-based client demonstrating how to initialize a `stdio_client`, list tools, and execute them with a retry mechanism [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:76-161]().
- **Session Groups**: Examples showing how to aggregate multiple servers into a single interface for complex LLM workflows.

For details, see [Client Integration Examples](#8.3).

### Authentication
The `mcp-simple-auth` examples provide a complete implementation of protected MCP communication.
- **simple-auth-client**: Demonstrates using `OAuthClientProvider` to handle the authentication handshake [examples/clients/simple-auth-client/pyproject.toml:17-20]().

For details, see [OAuth Authentication Flow Example](#8.4).

## Architecture & Data Flow

The following diagram illustrates how the examples interact with the core SDK components to facilitate communication between "Natural Language" requests and "Code" execution.

**System Data Flow**:
```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Client as "ClientSession"
    participant Transport as "stdio_server / StreamableHTTP"
    participant Server as "Server Class"
    participant Code as "Handler (e.g. handle_call_tool)"

    User->>Client: "Fetch example.com"
    Client->>Transport: JSON-RPC: call_tool("fetch", {"url": "..."})
    Transport->>Server: Receive JSON-RPC Request
    Server->>Code: Invoke registered handler function
    Code-->>Server: Return types.CallToolResult
    Server-->>Transport: Serialize to JSON-RPC Result
    Transport-->>Client: Receive Response
    Client-->>User: Display types.TextContent
```
**Sources**: [examples/servers/simple-tool/mcp_simple_tool/server.py:42-49](), [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:141-150]()

## Example Feature Matrix

The following table maps protocol features to the example projects that implement them.

| Feature | Example Project | Key Code Entity |
| :--- | :--- | :--- |
| **Tool Calling** | `simple-tool` | `handle_call_tool` [examples/servers/simple-tool/mcp_simple_tool/server.py:42]() |
| **Resources** | `simple-resource` | `handle_read_resource` [examples/servers/simple-resource/mcp_simple_resource/server.py:41]() |
| **Prompts** | `simple-prompt` | `handle_get_prompt` [examples/servers/simple-prompt/mcp_simple_prompt/server.py:58]() |
| **Notifications** | `simple-streamablehttp` | `ctx.session.send_log_message` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:57]() |
| **Resumability** | `simple-streamablehttp` | `InMemoryEventStore` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:123]() |
| **STDIO Client** | `simple-chatbot` | `stdio_client` [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:88]() |

**Sources**: [examples/servers/simple-resource/mcp_simple_resource/server.py:41-60](), [examples/servers/simple-tool/mcp_simple_tool/server.py:42-49](), [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:54-67]()

---

# Page: Simple Server Examples

# Simple Server Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-auth/mcp_simple_auth/__init__.py](examples/servers/simple-auth/mcp_simple_auth/__init__.py)
- [examples/servers/simple-auth/mcp_simple_auth/__main__.py](examples/servers/simple-auth/mcp_simple_auth/__main__.py)
- [examples/servers/simple-pagination/README.md](examples/servers/simple-pagination/README.md)
- [examples/servers/simple-pagination/mcp_simple_pagination/server.py](examples/servers/simple-pagination/mcp_simple_pagination/server.py)
- [examples/servers/simple-prompt/README.md](examples/servers/simple-prompt/README.md)
- [examples/servers/simple-prompt/mcp_simple_prompt/__main__.py](examples/servers/simple-prompt/mcp_simple_prompt/__main__.py)
- [examples/servers/simple-prompt/mcp_simple_prompt/server.py](examples/servers/simple-prompt/mcp_simple_prompt/server.py)
- [examples/servers/simple-resource/README.md](examples/servers/simple-resource/README.md)
- [examples/servers/simple-resource/mcp_simple_resource/__main__.py](examples/servers/simple-resource/mcp_simple_resource/__main__.py)
- [examples/servers/simple-resource/mcp_simple_resource/server.py](examples/servers/simple-resource/mcp_simple_resource/server.py)
- [examples/servers/simple-streamablehttp-stateless/README.md](examples/servers/simple-streamablehttp-stateless/README.md)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/__main__.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/__main__.py)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py)
- [examples/servers/simple-streamablehttp/README.md](examples/servers/simple-streamablehttp/README.md)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/__init__.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/__init__.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/__main__.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/__main__.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py)
- [examples/servers/simple-tool/README.md](examples/servers/simple-tool/README.md)
- [examples/servers/simple-tool/mcp_simple_tool/__main__.py](examples/servers/simple-tool/mcp_simple_tool/__main__.py)
- [examples/servers/simple-tool/mcp_simple_tool/server.py](examples/servers/simple-tool/mcp_simple_tool/server.py)
- [tests/issues/test_88_random_error.py](tests/issues/test_88_random_error.py)

</details>



This page demonstrates basic MCP server implementations using the low-level `Server` API. These examples illustrate minimal working servers for resources, tools, and prompts using different transport mechanisms (stdio and StreamableHTTP), including advanced notification patterns.

For high-level server development using decorators and automatic schema generation, see [FastMCP / MCPServer Framework](). For low-level server architecture and advanced customization, see [Low-Level Server API]().

## Overview of Low-Level Server Examples

The example servers demonstrate direct use of the `Server` class. Each example shows:

- **Handler registration** via constructor arguments like `on_list_tools` and `on_call_tool` [examples/servers/simple-tool/mcp_simple_tool/server.py:61-65]().
- **Transport configuration** supporting both `stdio` and `streamable-http` [examples/servers/simple-resource/mcp_simple_resource/server.py:78-89]().
- **Manual schema definition** for tool arguments and resource metadata [examples/servers/simple-tool/mcp_simple_tool/server.py:27-36]().

**Low-Level Server Architecture**

```mermaid
graph TB
    SERVER["Server('name')"]
    HANDLERS["Request Handlers"]
    LIST_RES["on_list_resources"]
    READ_RES["on_read_resource"]
    LIST_TOOLS["on_list_tools"]
    CALL_TOOL["on_call_tool"]
    LIST_PROMPTS["on_list_prompts"]
    GET_PROMPT["on_get_prompt"]
    
    TRANSPORT["Transport Selection"]
    STDIO["stdio_server()"]
    STREAMABLE["app.streamable_http_app()"]
    
    RUN["app.run(read_stream, write_stream, init_options)"]
    
    SERVER --> HANDLERS
    HANDLERS --> LIST_RES
    HANDLERS --> READ_RES
    HANDLERS --> LIST_TOOLS
    HANDLERS --> CALL_TOOL
    HANDLERS --> LIST_PROMPTS
    HANDLERS --> GET_PROMPT
    
    SERVER --> TRANSPORT
    TRANSPORT --> STDIO
    TRANSPORT --> STREAMABLE
    
    TRANSPORT --> RUN
    HANDLERS --> RUN
```

Sources: [examples/servers/simple-resource/mcp_simple_resource/server.py:72-76](), [examples/servers/simple-tool/mcp_simple_tool/server.py:61-65](), [examples/servers/simple-prompt/mcp_simple_prompt/server.py:79-83]()

## Common Server Patterns

All example servers share a consistent structure that separates handler definition from transport setup.

**Server Initialization Pattern**

```mermaid
graph LR
    MAIN["main(port, transport)"]
    CREATE["Server('name', handlers...)"]
    CHECK{"transport?"}
    STDIO_PATH["stdio_server() + anyio.run()"]
    HTTP_PATH["app.streamable_http_app() + uvicorn"]
    
    MAIN --> CREATE
    CREATE --> CHECK
    CHECK -->|"stdio"| STDIO_PATH
    CHECK -->|"streamable-http"| HTTP_PATH
```

Each server follows this pattern defined in the `main` function:

1. **CLI Entry Point**: Uses `@click.command()` with `--port` and `--transport` options [examples/servers/simple-resource/mcp_simple_resource/server.py:63-71]().
2. **Server Creation**: Instantiates `Server` passing handlers to the constructor [examples/servers/simple-tool/mcp_simple_tool/server.py:61-65]().
3. **Transport Selection**: Conditional logic routes to stdio or StreamableHTTP based on CLI argument [examples/servers/simple-prompt/mcp_simple_prompt/server.py:85-96]().
4. **Server Execution**:
    - For stdio: Uses `stdio_server()` context manager and `app.run()` [examples/servers/simple-resource/mcp_simple_resource/server.py:83-89]().
    - For HTTP: Uses `app.streamable_http_app()` with `uvicorn.run()` [examples/servers/simple-resource/mcp_simple_resource/server.py:78-81]().

Sources: [examples/servers/simple-resource/mcp_simple_resource/server.py:63-91](), [examples/servers/simple-tool/mcp_simple_tool/server.py:52-80](), [examples/servers/simple-prompt/mcp_simple_prompt/server.py:70-98]()

## Simple Resource Server

The resource server demonstrates listing and reading static text resources.

**Resource Server Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Server["Server('mcp-simple-resource')"]
    participant Handler["handle_list_resources / handle_read_resource"]
    participant Data["SAMPLE_RESOURCES dict"]
    
    Client->>Server: ListResourcesRequest
    Server->>Handler: handle_list_resources(ctx, params)
    Handler->>Data: iterate keys
    Handler-->>Server: ListResourcesResult
    Server-->>Client: JSON-RPC Result
    
    Client->>Server: ReadResourceRequest(uri='file:///greeting.txt')
    Server->>Handler: handle_read_resource(ctx, params)
    Handler->>Handler: parsed = urlparse(params.uri)
    Handler->>Data: lookup SAMPLE_RESOURCES[name]
    Handler-->>Server: ReadResourceResult
    Server-->>Client: JSON-RPC Result
```

**Implementation Details**

The server defines static resources in a dictionary [examples/servers/simple-resource/mcp_simple_resource/server.py:8-21]():

| Resource Key | URI Pattern | Title |
|-------------|-------------|-------|
| `greeting` | `file:///greeting.txt` | Welcome Message |
| `help` | `file:///help.txt` | Help Documentation |
| `about` | `file:///about.txt` | About This Server |

**Handlers**

- `handle_list_resources`: Maps keys in `SAMPLE_RESOURCES` to `types.Resource` objects [examples/servers/simple-resource/mcp_simple_resource/server.py:24-38]().
- `handle_read_resource`: Parses the URI path, validates existence, and returns `types.TextResourceContents` [examples/servers/simple-resource/mcp_simple_resource/server.py:41-60]().

Sources: [examples/servers/simple-resource/mcp_simple_resource/server.py:1-91]()

## Simple Tool Server

The tool server demonstrates a single tool that fetches website content via HTTP.

**Tool Server Request Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Server["Server('mcp-website-fetcher')"]
    participant Handler["handle_call_tool"]
    participant FetchFn["fetch_website(url)"]
    participant HTTP["httpx.AsyncClient"]
    
    Client->>Server: CallToolRequest(name='fetch', arguments={'url': '...'})
    Server->>Handler: handle_call_tool(ctx, params)
    Handler->>Handler: validate params.name == 'fetch'
    Handler->>FetchFn: fetch_website(params.arguments['url'])
    FetchFn->>HTTP: client.get(url)
    HTTP-->>FetchFn: response.text
    FetchFn-->>Handler: list[types.ContentBlock]
    Handler-->>Server: CallToolResult
    Server-->>Client: JSON-RPC Result
```

**Implementation Details**

- **Schema Definition**: The `handle_list_tools` function returns a `types.Tool` with a manually defined JSON Schema in `input_schema` [examples/servers/simple-tool/mcp_simple_tool/server.py:18-39]().
- **Tool Execution**: `handle_call_tool` extracts arguments from `params.arguments` and calls the helper `fetch_website` [examples/servers/simple-tool/mcp_simple_tool/server.py:42-49]().
- **HTTP Client**: Uses `create_mcp_http_client` to perform the fetch, returning content as a list of `types.ContentBlock` [examples/servers/simple-tool/mcp_simple_tool/server.py:8-15]().

Sources: [examples/servers/simple-tool/mcp_simple_tool/server.py:1-80]()

## Simple Prompt Server

The prompt server demonstrates parameterized prompt templates.

**Prompt Server Architecture**

```mermaid
graph TB
    SERVER["Server('mcp-simple-prompt')"]
    
    LIST["handle_list_prompts"]
    LIST_RESULT["types.Prompt with arguments list"]
    
    GET["handle_get_prompt"]
    CREATE["create_messages(context, topic)"]
    MESSAGES["list[types.PromptMessage]"]
    
    SERVER --> LIST
    LIST --> LIST_RESULT
    
    SERVER --> GET
    GET --> CREATE
    CREATE --> MESSAGES
```

**Implementation Details**

- **Arguments**: The `simple` prompt defines two optional arguments: `context` and `topic` [examples/servers/simple-prompt/mcp_simple_prompt/server.py:32-55]().
- **Prompt Generation**: `handle_get_prompt` retrieves these arguments from the request and passes them to `create_messages` [examples/servers/simple-prompt/mcp_simple_prompt/server.py:58-67]().
- **Message Construction**: `create_messages` builds a list of `types.PromptMessage` with `role="user"`, conditionally adding context if provided [examples/servers/simple-prompt/mcp_simple_prompt/server.py:7-29]().

Sources: [examples/servers/simple-prompt/mcp_simple_prompt/server.py:1-98]()

## Simple StreamableHTTP Examples

The `simple-streamablehttp` examples demonstrate advanced transport features like resumability and notifications.

### Stateful vs. Stateless
- **Stateful**: Uses `InMemoryEventStore` to support resumability. Clients can use the `Last-Event-ID` header to replay missed events after a reconnection [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:115-129]().
- **Stateless**: Configured with `stateless_http=True`. Each request creates an ephemeral connection with no session state maintained [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:101-105]().

### Notification Streaming
The `start-notification-stream` tool demonstrates sending asynchronous notifications related to a specific request using `related_request_id` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:47-67]().

```mermaid
sequenceDiagram
    participant Client
    participant Server["Server"]
    participant Context["ServerRequestContext"]
    
    Client->>Server: CallTool(name='start-notification-stream')
    Server->>Context: ctx.request_id
    loop count times
        Context->>Server: ctx.session.send_log_message(..., related_request_id=ctx.request_id)
        Server-->>Client: SSE event (log message)
    end
    Server-->>Client: CallToolResult
```

Sources: [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:47-82](), [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:44-68]()

## Running the Examples

Each example can be run using `uv` with the transport of choice.

| Server | Default Command | HTTP Command |
|--------|-----------------|--------------|
| Resource | `uv run mcp-simple-resource` | `uv run mcp-simple-resource --transport streamable-http` |
| Tool | `uv run mcp-simple-tool` | `uv run mcp-simple-tool --transport streamable-http` |
| Prompt | `uv run mcp-simple-prompt` | `uv run mcp-simple-prompt --transport streamable-http` |
| Stateful HTTP | `uv run mcp-simple-streamablehttp` | N/A (HTTP Only) |
| Stateless HTTP | `uv run mcp-simple-streamablehttp-stateless` | N/A (HTTP Only) |

Sources: [examples/servers/simple-resource/README.md:10-14](), [examples/servers/simple-tool/README.md:9-13](), [examples/servers/simple-prompt/README.md:10-14](), [examples/servers/simple-streamablehttp/README.md:12-26]()

---

# Page: StreamableHTTP Server Examples

# StreamableHTTP Server Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-prompt/mcp_simple_prompt/server.py](examples/servers/simple-prompt/mcp_simple_prompt/server.py)
- [examples/servers/simple-resource/mcp_simple_resource/server.py](examples/servers/simple-resource/mcp_simple_resource/server.py)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py)
- [examples/servers/simple-tool/mcp_simple_tool/server.py](examples/servers/simple-tool/mcp_simple_tool/server.py)
- [examples/snippets/servers/oauth_server.py](examples/snippets/servers/oauth_server.py)
- [examples/snippets/servers/streamable_config.py](examples/snippets/servers/streamable_config.py)
- [examples/snippets/servers/streamable_http_basic_mounting.py](examples/snippets/servers/streamable_http_basic_mounting.py)
- [examples/snippets/servers/streamable_http_host_mounting.py](examples/snippets/servers/streamable_http_host_mounting.py)
- [examples/snippets/servers/streamable_http_multiple_servers.py](examples/snippets/servers/streamable_http_multiple_servers.py)
- [examples/snippets/servers/streamable_http_path_config.py](examples/snippets/servers/streamable_http_path_config.py)
- [examples/snippets/servers/streamable_starlette_mount.py](examples/snippets/servers/streamable_starlette_mount.py)
- [tests/issues/test_88_random_error.py](tests/issues/test_88_random_error.py)

</details>



This page demonstrates practical examples of building MCP servers using the StreamableHTTP transport. It covers stateful servers with resumability, stateless request handling, session management, and notification patterns.

For information about the StreamableHTTP transport protocol itself, see [StreamableHTTP Transport](#4.3). For basic server patterns using stdio and SSE transports, see [Simple Server Examples](#8.1). For deployment considerations, see [Running Servers](#9.1).

## Overview of StreamableHTTP Architecture

The StreamableHTTP server architecture uses the `streamable_http_app` factory method (available on both `Server` and `MCPServer`) to create an ASGI-compatible application. This application handles session lifecycle, event storage, and request routing.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        Server["Server / MCPServer<br/>(mcp.server.Server)"]
        Handlers["Request Handlers<br/>(e.g., handle_call_tool)"]
    end
    
    subgraph "Transport Management"
        Manager["StreamableHTTPSessionManager<br/>(mcp.server.streamable_http_manager)"]
        Transport["StreamableHTTPServerTransport<br/>(mcp.server.streamable_http)"]
        EventStore["EventStore<br/>(e.g., InMemoryEventStore)"]
    end
    
    subgraph "ASGI Integration"
        Starlette["Starlette Application"]
        Mount["Mount('/mcp')"]
        Lifespan["lifespan context manager"]
    end
    
    subgraph "Runtime"
        Uvicorn["uvicorn.run()"]
    end
    
    Server -->|"provides"| Handlers
    Manager -->|"creates"| Transport
    Manager -->|"uses"| EventStore
    Manager -->|"runs"| Server
    
    Starlette -->|"routes via"| Mount
    Mount -->|"handles with"| Manager
    Starlette -->|"manages via"| Lifespan
    Lifespan -->|"calls run() on"| Manager
    
    Uvicorn -->|"serves"| Starlette
```

**Sources:** [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:109-140](), [examples/snippets/servers/streamable_http_basic_mounting.py:15-38]()

## Stateful Server with Event Store

Stateful mode maintains persistent sessions between requests, enabling resumability through event replay. This is achieved by providing an `event_store` to the `streamable_http_app` method.

### Implementation Pattern

The stateful example demonstrates how to configure a server with an `InMemoryEventStore` for resumability.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Server** | `Server` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:109]() | The core protocol implementation. |
| **Event Store** | `InMemoryEventStore` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:123]() | Stores SSE events for replay on reconnection. |
| **ASGI App** | `streamable_http_app` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:125]() | Generates the Starlette/ASGI app with session management. |
| **CORS** | `CORSMiddleware` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:133]() | Exposes `Mcp-Session-Id` for browser clients. |

### Notification Handling with related_request_id

In StreamableHTTP, notifications must be routed correctly to either a specific request stream or a standalone GET stream.

```mermaid
graph TB
    subgraph "Tool Execution"
        Handler["handle_call_tool"]
        Ctx["ServerRequestContext"]
    end
    
    subgraph "Routing Logic"
        Send["ctx.session.send_log_message"]
        RelatedID["related_request_id=ctx.request_id"]
    end
    
    subgraph "Client Streams"
        POST_Stream["POST Response Stream<br/>(Specific to Request)"]
        GET_Stream["GET SSE Stream<br/>(Standalone Session Stream)"]
    end
    
    Handler --> Ctx
    Ctx --> Send
    Send --> RelatedID
    
    RelatedID -->|"Matches Request ID"| POST_Stream
    Send -.->|"If related_request_id is None"| GET_Stream
```

As seen in [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:54-67](), setting `related_request_id=ctx.request_id` ensures that log messages are sent back through the same HTTP response stream that initiated the tool call.

**Sources:** [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:47-82]()

## Stateless Server Example

Stateless servers do not maintain session state between requests. Each request creates an ephemeral connection, making this mode ideal for multi-node deployments (e.g., behind a load balancer).

### Stateless Configuration

To enable stateless mode, set `stateless_http=True` when calling `streamable_http_app`.

```python
# From examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:101-105
starlette_app = app.streamable_http_app(
    stateless_http=True,
    json_response=json_response,
    debug=True,
)
```

In this mode, no `Mcp-Session-Id` is generated or tracked. Each `POST` request to the `/mcp` endpoint is treated as a standalone interaction.

**Sources:** [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:101-116]()

## Advanced Mounting and Routing

The SDK supports mounting MCP servers into existing Starlette or FastAPI applications using various routing strategies.

### Mounting Multiple Servers

You can mount multiple `MCPServer` instances in a single ASGI application. This requires a shared lifespan to run the session managers for all servers.

```mermaid
graph LR
    subgraph "Starlette App"
        Mount1["Mount('/echo', echo_app)"]
        Mount2["Mount('/math', math_app)"]
    end
    
    subgraph "MCP Servers"
        Echo["EchoServer<br/>(MCPServer)"]
        Math["MathServer<br/>(MCPServer)"]
    end
    
    subgraph "Lifespan Management"
        Stack["AsyncExitStack"]
        Mgr1["echo_mcp.session_manager.run()"]
        Mgr2["math_mcp.session_manager.run()"]
    end
    
    Mount1 --> Echo
    Mount2 --> Math
    Stack --> Mgr1
    Stack --> Mgr2
```

In [examples/snippets/servers/streamable_starlette_mount.py:34-48](), an `AsyncExitStack` is used within the lifespan context to ensure all session managers are started and stopped correctly.

### Path Configuration

By default, `streamable_http_app` expects requests at `/mcp`. This can be customized using the `streamable_http_path` parameter.

- **Default:** If mounted at `/api`, the endpoint is `/api/mcp`.
- **Custom:** If `streamable_http_path="/"` is set, and it is mounted at `/process`, the endpoint is simply `/process` [examples/snippets/servers/streamable_http_path_config.py:22-30]().

**Sources:** [examples/snippets/servers/streamable_starlette_mount.py:1-48](), [examples/snippets/servers/streamable_http_multiple_servers.py:32-48](), [examples/snippets/servers/streamable_http_path_config.py:12-31]()

## Error Handling and Timeouts

The transport layer is designed to handle client timeouts gracefully without breaking the server state.

### Timeout Resilience

The test case in [tests/issues/test_88_random_error.py:26-125]() verifies that if a client request times out (e.g., using `read_timeout_seconds` in `ClientSession.call_tool`), the server:
1. Remains alive and responsive.
2. Can process subsequent requests from the same or different clients.
3. Does not leak resources.

This is critical for `StreamableHTTP` where long-running tools might exceed client-side timeouts.

**Sources:** [tests/issues/test_88_random_error.py:26-125](), [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:69-70]()

## Authentication Integration

StreamableHTTP servers can be protected using OAuth 2.1. The `MCPServer` instance can be configured as a Resource Server by providing a `token_verifier` and `AuthSettings`.

```python
# From examples/snippets/servers/oauth_server.py:20-30
mcp = MCPServer(
    "Weather Service",
    token_verifier=SimpleTokenVerifier(),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl("https://auth.example.com"),
        resource_server_url=AnyHttpUrl("http://localhost:3001"),
        required_scopes=["user"],
    ),
)
```

When running with `transport="streamable-http"`, the server will enforce token validation for incoming requests [examples/snippets/servers/oauth_server.py:45]().

**Sources:** [examples/snippets/servers/oauth_server.py:1-46]()

---

# Page: Client Integration Examples

# Client Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [examples/clients/simple-auth-client/pyproject.toml](examples/clients/simple-auth-client/pyproject.toml)
- [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py](examples/clients/simple-chatbot/mcp_simple_chatbot/main.py)
- [examples/clients/simple-chatbot/pyproject.toml](examples/clients/simple-chatbot/pyproject.toml)
- [examples/snippets/clients/__init__.py](examples/snippets/clients/__init__.py)
- [examples/snippets/clients/completion_client.py](examples/snippets/clients/completion_client.py)
- [examples/snippets/clients/display_utilities.py](examples/snippets/clients/display_utilities.py)
- [examples/snippets/clients/stdio_client.py](examples/snippets/clients/stdio_client.py)
- [examples/snippets/servers/__init__.py](examples/snippets/servers/__init__.py)
- [examples/snippets/servers/direct_execution.py](examples/snippets/servers/direct_execution.py)
- [examples/snippets/servers/images.py](examples/snippets/servers/images.py)
- [examples/snippets/servers/lifespan_example.py](examples/snippets/servers/lifespan_example.py)
- [examples/snippets/servers/structured_output.py](examples/snippets/servers/structured_output.py)
- [src/mcp/client/session_group.py](src/mcp/client/session_group.py)
- [src/mcp/client/stdio.py](src/mcp/client/stdio.py)
- [tests/client/test_session_group.py](tests/client/test_session_group.py)

</details>



This page demonstrates practical patterns for building MCP clients that connect to servers via different transports. It covers connection establishment, request handling, callback registration, and management of multiple server connections using the SDK's client-side APIs.

## Overview

The MCP Python SDK provides several layers for building clients, ranging from high-level convenience classes to advanced multi-server management.

| Approach | Primary Class | Use Case |
|----------|-----|----------|
| **High-Level Unified** | `mcp.client.client.Client` | Recommended for most users. Wraps transport management and session lifecycle. [src/mcp/client/client.py:37-60]() |
| **Session-Level** | `mcp.client.session.ClientSession` | For users managing their own transports or requiring fine-grained control over initialization. [src/mcp/client/session.py:53-54]() |
| **Group Management** | `ClientSessionGroup` | Aggregating tools, resources, and prompts across multiple concurrent server connections. [src/mcp/client/session_group.py:85-102]() |

**Sources:** [src/mcp/client/client.py:1-109](), [src/mcp/client/session.py:53-150](), [src/mcp/client/session_group.py:85-102]()

## High-Level Client API

The `Client` class in `src/mcp/client/client.py` provides the simplest integration path. It automatically detects the appropriate transport based on the input:
- **In-Memory**: Pass a `Server` or `MCPServer` instance. [src/mcp/client/client.py:103-104]()
- **Streamable HTTP**: Pass a URL string. [src/mcp/client/client.py:105-106]()
- **Custom**: Pass a `Transport` instance. [src/mcp/client/client.py:107-108]()

### Basic Usage with MCPServer

```python
from mcp.client.client import Client
from mcp.server.mcpserver import MCPServer

server = MCPServer("test")

@server.tool()
def add(a: int, b: int) -> int:
    return a + b

async def main():
    # Client handles transport setup and initialization automatically
    async with Client(server) as client:
        result = await client.call_tool("add", {"a": 1, "b": 2})
        # result.content contains the standard MCP content blocks
        # result.structured_content contains the parsed return value
```

**Sources:** [src/mcp/client/client.py:43-59](), [src/mcp/client/client.py:110-136]()

### Bridging Natural Language to Code: Client Interaction

The following diagram illustrates how a high-level `Client` call translates into protocol-level interactions with a server entity.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "mcp.client.client.Client"
    participant Transport as "InMemoryTransport"
    participant Session as "ClientSession"
    participant Server as "MCPServer"

    App->>Client: "async with Client(server_instance)"
    Client->>Transport: "Initialize with MCPServer"
    Client->>Session: "Create ClientSession"
    Client->>Session: "initialize()"
    Session->>Server: "JSON-RPC: initialize"
    Server-->>Session: "InitializeResult"
    Client-->>App: "Yield client"

    App->>Client: "call_tool('greet', {'name': 'World'})"
    Client->>Session: "call_tool('greet', ...)"
    Session->>Server: "JSON-RPC: mcp.call_tool"
    Server-->>Session: "CallToolResult"
    Session-->>Client: "CallToolResult"
    Client-->>App: "CallToolResult"
```

**Sources:** [src/mcp/client/client.py:110-136](), [src/mcp/client/_memory.py:18-79](), [src/mcp/client/session.py:175-200]()

## Transport-Specific Integration

### STDIO Transport (Process-based)

The `stdio_client` is used to connect to local servers running as sub-processes. This is common for CLI-based tools and local LLM integrations.

```python
from mcp import StdioServerParameters, ClientSession
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="uv",
    args=["run", "mcp-server-example"],
    env={"DEBUG": "1"}
)

async def run_client():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print(f"Tools: {[t.name for t in tools.tools]}")
```

**Sources:** [examples/snippets/clients/stdio_client.py:12-44](), [src/mcp/client/stdio.py:113-131]()

### Entity Mapping: STDIO Client Architecture

This diagram shows the relationship between the client process and the server sub-process.

```mermaid
graph TB
    subgraph "Client Process"
        App["main.py"]
        Session["ClientSession"]
        StdioClient["stdio_client()"]
        ReadStream["read_stream"]
        WriteStream["write_stream"]
    end

    subgraph "Server Sub-process"
        Server["MCPServer"]
        Stdin["stdin"]
        Stdout["stdout"]
    end

    App --> StdioClient
    StdioClient -->|"_create_platform_compatible_process"| Server
    Session --> WriteStream
    WriteStream -->|"stdin_writer"| Stdin
    Stdout -->|"stdout_reader"| ReadStream
    ReadStream --> Session
```

**Sources:** [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:76-96](), [src/mcp/client/stdio.py:125-182]()

## Advanced Integration Examples

### Multi-Server Management with ClientSessionGroup

`ClientSessionGroup` provides a unified view of multiple MCP servers. It handles naming collisions via a `component_name_hook` and aggregates all capabilities. [src/mcp/client/session_group.py:85-102]()

```python
from mcp.client.session_group import ClientSessionGroup, StdioServerParameters

# Custom hook to prefix names with server identity
def name_hook(name, server_info):
    return f"{server_info.name}_{name}"

async with ClientSessionGroup(component_name_hook=name_hook) as group:
    # Connect to multiple servers
    await group.connect_to_server(StdioServerParameters(command="npx", args=["server-1"]))
    await group.connect_to_server(StdioServerParameters(command="uv", args=["run", "server-2"]))
    
    # Tools from both servers are now in group.tools
    print(group.tools.keys())
    
    # Execute tool without knowing which server it belongs to
    result = await group.call_tool("server-1_my_tool", arguments={})
```

**Sources:** [src/mcp/client/session_group.py:125-131](), [src/mcp/client/session_group.py:194-210](), [tests/client/test_session_group.py:60-90]()

### Simple Chatbot (Robust Integration)

The `simple-chatbot` example demonstrates a production-ready client pattern:
- **Server Lifecycle**: Uses `AsyncExitStack` to manage server connections and ensure clean shutdown. [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:74-96]()
- **Retry Mechanism**: Implements a retry loop for tool execution to handle transient failures. [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:119-161]()
- **Metadata Handling**: Uses `get_display_name` to prefer human-readable titles over technical identifiers when presenting to users. [examples/snippets/clients/display_utilities.py:20-30]()

### Structured Output and Argument Completion

Clients can leverage the rich type information provided by MCP servers.

```python
# Calling a tool with structured output support
result = await session.call_tool("get_weather", {"city": "London"})
if result.structured_content:
    # Access Pydantic model or TypedDict data directly
    print(result.structured_content["temperature"])

# Requesting completions for a prompt argument
from mcp_types import PromptReference
result = await session.complete(
    ref=PromptReference(type="ref/prompt", name="greet_user"),
    argument={"name": "style", "value": "frie"},
)
# suggestions: ["friendly"]
```

**Sources:** [examples/snippets/servers/structured_output.py:22-31](), [examples/snippets/clients/completion_client.py:60-70]()

## Summary of Client Methods

The following table summarizes core interaction methods available in `Client`, `ClientSession`, and `ClientSessionGroup`.

| Method | Description | Implementation |
|--------|-------------|----------------|
| `initialize()` | Performs the MCP handshake | [src/mcp/client/session.py:175]() |
| `list_tools()` | Lists available tools | [src/mcp/client/session.py:348]() |
| `call_tool()` | Executes a tool | [src/mcp/client/session.py:375]() |
| `list_resources()`| Lists available resources | [src/mcp/client/session.py:246]() |
| `read_resource()` | Reads resource content | [src/mcp/client/session.py:285]() |
| `list_prompts()` | Lists prompt templates | [src/mcp/client/session.py:417]() |
| `get_prompt()` | Resolves a prompt | [src/mcp/client/session.py:444]() |
| `complete()` | Requests argument suggestions | [src/mcp/client/session.py:537]() |

**Sources:** [src/mcp/client/session.py:175-550](), [src/mcp/client/session_group.py:194-250]()

---

# Page: OAuth Authentication Flow Example

# OAuth Authentication Flow Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [docs_src/identity_assertion/__init__.py](docs_src/identity_assertion/__init__.py)
- [docs_src/identity_assertion/tutorial001.py](docs_src/identity_assertion/tutorial001.py)
- [docs_src/identity_assertion/tutorial002.py](docs_src/identity_assertion/tutorial002.py)
- [examples/clients/simple-auth-client/README.md](examples/clients/simple-auth-client/README.md)
- [examples/clients/simple-auth-client/mcp_simple_auth_client/main.py](examples/clients/simple-auth-client/mcp_simple_auth_client/main.py)
- [examples/clients/simple-chatbot/README.MD](examples/clients/simple-chatbot/README.MD)
- [examples/servers/simple-auth/README.md](examples/servers/simple-auth/README.md)
- [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py](examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/server.py](examples/servers/simple-auth/mcp_simple_auth/server.py)
- [examples/stories/README.md](examples/stories/README.md)
- [examples/stories/_shared/auth.py](examples/stories/_shared/auth.py)
- [examples/stories/identity_assertion/README.md](examples/stories/identity_assertion/README.md)
- [examples/stories/identity_assertion/__init__.py](examples/stories/identity_assertion/__init__.py)
- [examples/stories/identity_assertion/client.py](examples/stories/identity_assertion/client.py)
- [src/mcp/server/auth/routes.py](src/mcp/server/auth/routes.py)
- [src/mcp/server/auth/settings.py](src/mcp/server/auth/settings.py)
- [tests/server/auth/test_routes.py](tests/server/auth/test_routes.py)

</details>



This page provides a complete end-to-end example of implementing OAuth 2.1 authentication between an MCP client and a protected MCP server. For details on the client-side OAuth API, see [Authentication & Authorization](#3.4). For server-side token verification and authorization middleware, see [Server-Side Authentication](#7).

## Overview

The MCP Python SDK implements OAuth 2.1 with the authorization code + PKCE flow for secure authentication. The architecture follows a three-party model:

- **Authorization Server (AS)**: Issues tokens and manages user authentication.
- **Resource Server (RS)**: The protected MCP server that validates tokens via introspection (RFC 7662) or local verification.
- **Client**: The MCP client that obtains and uses tokens via `OAuthClientProvider`.

This example demonstrates a complete implementation with all three components based on the `simple-auth` example.

## Component Architecture

```mermaid
graph TB
    subgraph "Client Application [mcp_simple_auth_client/main.py]"
        CLIENT["OAuthClientProvider"]
        STORAGE["InMemoryTokenStorage"]
        CALLBACK["CallbackServer"]
        METADATA["OAuthClientMetadata"]
        
        CLIENT --> STORAGE
        CLIENT --> CALLBACK
        CLIENT --> METADATA
    end
    
    subgraph "Authorization Server [mcp_simple_auth/auth_server.py]"
        AS_ROUTES["create_auth_routes"]
        AS_PROVIDER["SimpleAuthProvider"]
        AS_INTROSPECT["introspect_handler"]
        
        AS_ROUTES --> AS_PROVIDER
        AS_ROUTES --> AS_INTROSPECT
    end
    
    subgraph "Resource Server [mcp_simple_auth/server.py]"
        RS_APP["MCPServer"]
        RS_VERIFIER["IntrospectionTokenVerifier"]
        RS_SETTINGS["AuthSettings"]
        
        RS_APP --> RS_SETTINGS
        RS_SETTINGS --> RS_VERIFIER
    end
    
    CLIENT -->|"1. Authenticated Request"| RS_APP
    RS_VERIFIER -->|"2. Token Introspection (RFC 7662)"| AS_INTROSPECT
    CLIENT -->|"3. Discover Metadata (RFC 9728/8414)"| AS_ROUTES
    CLIENT -->|"4. Authorize/Token"| AS_ROUTES
    AS_ROUTES -->|"5. Issue tokens"| CLIENT
```

**Sources:** [examples/servers/simple-auth/mcp_simple_auth/server.py:48-75](), [examples/clients/simple-auth-client/mcp_simple_auth_client/main.py:171-215](), [src/mcp/server/auth/routes.py:67-118]()

## Setting Up the Authorization Server

The Authorization Server handles user authentication and token issuance. In the split architecture, it provides a metadata endpoint and an introspection endpoint for the Resource Server.

### Authorization Server Implementation

The example uses `create_auth_routes` to set up standard OAuth endpoints.

```python
# From src/mcp/server/auth/routes.py
def create_auth_routes(
    provider: OAuthAuthorizationServerProvider[Any, Any, Any],
    issuer_url: AnyHttpUrl,
    service_documentation_url: AnyHttpUrl | None = None,
    client_registration_options: ClientRegistrationOptions | None = None,
    revocation_options: RevocationOptions | None = None,
    identity_assertion_enabled: bool = False,
) -> list[Route]:
    # ... validation and metadata building ...
    routes = [
        Route("/.well-known/oauth-authorization-server", ...),
        Route(AUTHORIZATION_PATH, ...),
        Route(TOKEN_PATH, ...),
    ]
    # ... registration and revocation routes ...
    return routes
```

**Sources:** [src/mcp/server/auth/routes.py:67-149](), [src/mcp/server/auth/routes.py:152-188]()

## Setting Up the Protected Resource Server

The Resource Server is the MCP server hosting tools and resources. It validates tokens by calling the Authorization Server's introspection endpoint.

### Resource Server Configuration

The `MCPServer` is initialized with a `token_verifier` and `AuthSettings` defining the issuer and required scopes.

```python
# From examples/servers/simple-auth/mcp_simple_auth/server.py
def create_resource_server(settings: ResourceServerSettings) -> MCPServer:
    token_verifier = IntrospectionTokenVerifier(
        introspection_endpoint=settings.auth_server_introspection_endpoint,
        server_url=str(settings.server_url),
        validate_resource=settings.oauth_strict,
    )

    app = MCPServer(
        name="MCP Resource Server",
        token_verifier=token_verifier,
        auth=AuthSettings(
            issuer_url=settings.auth_server_url,
            required_scopes=[settings.mcp_scope],
            resource_server_url=settings.server_url,
        ),
    )
    # ...
```

**Sources:** [examples/servers/simple-auth/mcp_simple_auth/server.py:48-75](), [src/mcp/server/auth/settings.py:15-43]()

## Setting Up the OAuth Client

The client uses `OAuthClientProvider` to handle the complete discovery and authentication flow.

### Client Implementation with Local Callback Server

For a CLI client, a local HTTP server (`CallbackServer`) is used to capture the redirect from the Authorization Server.

```python
# From examples/clients/simple-auth-client/mcp_simple_auth_client/main.py
class InMemoryTokenStorage(TokenStorage):
    async def get_tokens(self) -> OAuthToken | None: return self._tokens
    async def set_tokens(self, tokens: OAuthToken): self._tokens = tokens

async def connect(self):
    callback_server = CallbackServer(port=3030)
    callback_server.start()

    async def callback_handler() -> AuthorizationCodeResult:
        auth_code = callback_server.wait_for_callback(timeout=300)
        return AuthorizationCodeResult(code=auth_code, state=callback_server.state, iss=callback_server.iss)

    oauth_provider = OAuthClientProvider(
        server_url=self.server_url,
        storage=InMemoryTokenStorage(),
        redirect_handler=lambda url: webbrowser.open(url),
        callback_handler=callback_handler
    )
```

**Sources:** [examples/clients/simple-auth-client/mcp_simple_auth_client/main.py:30-49](), [examples/clients/simple-auth-client/mcp_simple_auth_client/main.py:185-215]()

## Complete OAuth Flow Sequence

The flow supports both the new split architecture (RFC 9728) and legacy combined servers.

```mermaid
sequenceDiagram
    participant Client as OAuthClientProvider
    participant RS as Resource Server (RS)
    participant AS as Auth Server (AS)
    participant User as User Browser
    
    Note over Client,RS: 1. Initial Discovery (RFC 9728)
    Client->>RS: GET /.well-known/oauth-protected-resource
    RS->>Client: 200 OK (PRM: {authorization_servers: [AS_URL]})
    
    Note over Client,AS: 2. AS Metadata Discovery (RFC 8414)
    Client->>AS: GET /.well-known/oauth-authorization-server
    AS->>Client: 200 OK (OAuthMetadata: {token_endpoint, ...})
    
    Note over Client,User: 3. Authorization Code Flow + PKCE
    Client->>User: Open AS_URL/authorize?code_challenge=...
    User->>AS: Login & Consent
    AS->>User: Redirect to localhost:3030?code=AUTH_CODE
    User->>Client: Capture AUTH_CODE via CallbackServer
    
    Note over Client,AS: 4. Token Exchange
    Client->>AS: POST /token (code, code_verifier, resource)
    AS->>Client: 200 OK (OAuthToken: {access_token})
    
    Note over Client,RS: 5. Authenticated Request
    Client->>RS: POST /mcp (Authorization: Bearer access_token)
    RS->>AS: Token Verification (Introspection)
    AS->>RS: Token Valid
    RS->>Client: 200 OK (MCP Response)
```

**Sources:** [examples/servers/simple-auth/README.md:49-78](), [examples/clients/simple-auth-client/mcp_simple_auth_client/main.py:185-215](), [examples/servers/simple-auth/mcp_simple_auth/server.py:57-75]()

## Identity Assertion (SEP-990) Enterprise Flow

The Identity Assertion flow (ID-JAG) allows a client to exchange an identity token from an enterprise IdP for an MCP access token. This is advertised via the `urn:ietf:params:oauth:grant-profile:id-jag` profile.

```mermaid
graph LR
    subgraph "Enterprise Domain"
        IDP["Enterprise IdP"]
        AGENT["MCP Client (Agent)"]
    end
    
    subgraph "MCP Infrastructure"
        AS["Authorization Server"]
        RS["Resource Server (MCP)"]
    end
    
    AGENT -->|"1. Request ID-JAG"| IDP
    IDP -->|"2. Issue ID-JAG (JWT)"| AGENT
    AGENT -->|"3. POST /token (grant_type=jwt-bearer)"| AS
    AS -->|"4. Validate ID-JAG & Issue Token"| AGENT
    AGENT -->|"5. Call MCP Tool (Bearer Token)"| RS
```

**Sources:** [src/mcp/server/auth/routes.py:50-51](), [docs_src/identity_assertion/tutorial001.py:33-61](), [src/mcp/server/auth/settings.py:30-35]()

### Identity Assertion Client Example

The `IdentityAssertionOAuthProvider` automates the exchange of an enterprise assertion for an MCP token.

```python
# From docs_src/identity_assertion/tutorial001.py
oauth = IdentityAssertionOAuthProvider(
    server_url="http://localhost:8001/mcp",
    storage=InMemoryTokenStorage(),
    client_id="finance-agent",
    client_secret="finance-agent-secret",
    issuer="https://auth.example.com/",
    assertion_provider=fetch_id_jag, # Function to get JWT from enterprise IdP
    scope="notes:read",
)

async def main():
    async with httpx2.AsyncClient(auth=oauth) as http_client:
        transport = streamable_http_client("http://localhost:8001/mcp", http_client=http_client)
        async with Client(transport) as client:
            await client.list_tools()
```

**Sources:** [docs_src/identity_assertion/tutorial001.py:49-70](), [src/mcp/server/auth/routes.py:166-169]()

## Key OAuth Classes and Roles

| Class | Location | Role |
| :--- | :--- | :--- |
| `OAuthClientProvider` | `mcp.client.auth` | Main client-side orchestrator for discovery and auth code flow. |
| `IdentityAssertionOAuthProvider` | `mcp.client.auth.extensions.identity_assertion` | Specialized provider for SEP-990 ID-JAG enterprise flows. |
| `OAuthAuthorizationServerProvider` | `mcp.server.auth.provider` | Interface for implementing the AS logic (token minting, client registration). |
| `IntrospectionTokenVerifier` | `examples/servers/simple-auth` | Example RS-side verifier that calls AS `/introspect`. |
| `AuthSettings` | `mcp.server.auth.settings` | Configuration model for server-side auth parameters. |

**Sources:** [src/mcp/client/auth/oauth2.py:71-117](), [src/mcp/server/auth/provider.py:75-77](), [src/mcp/server/auth/settings.py:15-43](), [examples/servers/simple-auth/mcp_simple_auth/server.py:57-61]()

---

# Page: Deployment & Integration

# Deployment & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/snippets/servers/oauth_server.py](examples/snippets/servers/oauth_server.py)
- [examples/snippets/servers/streamable_config.py](examples/snippets/servers/streamable_config.py)
- [examples/snippets/servers/streamable_http_basic_mounting.py](examples/snippets/servers/streamable_http_basic_mounting.py)
- [examples/snippets/servers/streamable_http_host_mounting.py](examples/snippets/servers/streamable_http_host_mounting.py)
- [examples/snippets/servers/streamable_http_multiple_servers.py](examples/snippets/servers/streamable_http_multiple_servers.py)
- [examples/snippets/servers/streamable_http_path_config.py](examples/snippets/servers/streamable_http_path_config.py)
- [examples/snippets/servers/streamable_starlette_mount.py](examples/snippets/servers/streamable_starlette_mount.py)
- [src/mcp/cli/claude.py](src/mcp/cli/claude.py)
- [src/mcp/cli/cli.py](src/mcp/cli/cli.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_claude.py](tests/cli/test_claude.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)

</details>



This page documents how to deploy and integrate MCP servers built with the Python SDK. It covers transport selection, runtime configuration, integration with client applications like Claude Desktop, and production deployment patterns including ASGI server mounting and cloud function deployment.

For details on building servers and implementing tools/resources, see [FastMCP / MCPServer Framework](#2). For client-side integration patterns, see [Client Framework](#3).

---

## Running MCP Servers

### The `run()` Method

The `MCPServer.run()` method provides a unified interface for launching servers with different transport protocols:

```python
mcp.run(
    transport: Literal["stdio", "sse", "streamable-http"] = "stdio",
    # Transport-specific keyword arguments follow...
)
```

[src/mcp/server/mcpserver/server.py:279-301]()

**Implementation Details:**

The method validates the transport type and delegates to async runners using `anyio.run()`:

[src/mcp/server/mcpserver/server.py:290-301]()

| Transport | Async Runner Method | Use Case |
|-----------|-------------------|----------|
| `"stdio"` | `run_stdio_async()` | Local subprocess communication (Claude Desktop) |
| `"sse"` | `run_sse_async()` | Legacy HTTP with Server-Sent Events |
| `"streamable-http"` | `run_streamable_http_async()` | Production HTTP with resumability |

**Sources:** [src/mcp/server/mcpserver/server.py:279-301]()

### MCP CLI Development Tools

The SDK provides CLI commands for development and installation workflows via the `mcp` entry point:

[src/mcp/cli/cli.py:34-39]()

```bash
# Show version
uv run mcp version

# Run a server file (discovers 'mcp', 'server', or 'app' variables)
uv run mcp run server.py

# Install server to Claude Desktop configuration
uv run mcp install server.py
```

The CLI (implemented in `src/mcp/cli/cli.py`) handles server discovery and transport execution. It specifically validates that discovered objects are instances of `MCPServer`.

[src/mcp/cli/cli.py:152-157]()

**Sources:** [src/mcp/cli/cli.py:1-208](), [src/mcp/cli/cli.py:152-157]()

### Transport Selection Decision Tree

```mermaid
graph TD
    Start["Deploy MCPServer"]
    
    Start --> Q1{"Where is<br/>the client?"}
    
    Q1 -->|"Same machine<br/>(Claude Desktop)"| STDIO["Use stdio transport<br/>mcp.run('stdio')"]
    Q1 -->|"Remote/Web"| Q2{"Server<br/>architecture?"}
    
    Q2 -->|"Stateful sessions<br/>with resume"| StreamableHTTP["Use streamable-http<br/>mcp.run('streamable-http')"]
    Q2 -->|"Legacy/Simple"| SSE["Use sse<br/>mcp.run('sse')"]
    
    StreamableHTTP --> Q3{"Deployment<br/>target?"}
    
    Q3 -->|"Long-running<br/>server"| Uvicorn["Run with uvicorn<br/>mcp.run_streamable_http_async()"]
    Q3 -->|"Serverless<br/>functions"| Stateless["Enable stateless mode<br/>stateless_http=True"]
    Q3 -->|"Existing web app"| Mount["Mount to ASGI app<br/>mcp.streamable_http_app()"]
    
    STDIO --> Claude["Client spawns subprocess<br/>JSON-RPC over stdin/stdout"]
    SSE --> Web1["Clients use SSE + POST<br/>dual-channel communication"]
    Uvicorn --> Web2["Clients use HTTP<br/>bidirectional streaming"]
    Stateless --> Lambda["Each request creates<br/>new session"]
    Mount --> Starlette["Integrate with<br/>Starlette/FastAPI"]
```

**Sources:** [src/mcp/server/mcpserver/server.py:279-301](), [src/mcp/server/mcpserver/server.py:903-908]()

---

## STDIO Transport

The stdio transport is designed for local subprocess communication, primarily used by Claude Desktop for server integration.

### Development Mode

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("My Server")

@mcp.tool()
def calculate(x: int, y: int) -> int:
    return x + y

# Run in stdio mode (blocks until terminated)
mcp.run(transport="stdio")
```

The `run_stdio_async()` method creates connected read/write streams using `stdio_server()` from the transport layer:

[src/mcp/server/mcpserver/server.py:729-736]()

**Sources:** [src/mcp/server/mcpserver/server.py:729-736]()

### Claude Desktop Integration

Claude Desktop can discover and manage MCP servers through configuration files. The SDK provides the `mcp install` CLI command which calls `update_claude_config`.

[src/mcp/cli/claude.py:62-69]()

**Configuration Logic:**
1. Locates the platform-specific Claude config directory (e.g., `AppData/Roaming/Claude` on Windows, `Library/Application Support/Claude` on macOS). [src/mcp/cli/claude.py:35-48]()
2. Updates `claude_desktop_config.json`. [src/mcp/cli/claude.py:92-108]()
3. Configures a `uv run` command to execute the server, pinning the `mcp` version to match the current environment. [src/mcp/cli/claude.py:119-149]()

**Configuration Example (Generated):**

```json
{
  "mcpServers": {
    "my-server": {
      "command": "/path/to/uv",
      "args": ["run", "--frozen", "--with", "mcp[cli]==1.2.3", "mcp", "run", "/absolute/path/to/server.py:mcp"],
      "env": {
        "MY_VAR": "value"
      }
    }
  }
}
```

**Sources:** [src/mcp/cli/claude.py:1-170](), [src/mcp/cli/claude.py:119-149]()

---

## StreamableHTTP Transport

StreamableHTTP is the modern transport for production HTTP deployments, supporting stateful sessions with resumability and stateless cloud function deployment.

### Standalone Deployment

The `run_streamable_http_async()` method:
1. Calls `streamable_http_app()` to create a Starlette application.
2. Configures uvicorn with host, port, and log level from settings.
3. Starts the ASGI server.

[src/mcp/server/mcpserver/server.py:753-766]()

**Sources:** [src/mcp/server/mcpserver/server.py:753-766]()

### ASGI Application Factory

The `streamable_http_app()` method returns a Starlette application that can be mounted in existing ASGI frameworks:

[src/mcp/server/mcpserver/server.py:864-956]()

**Application Structure - Code Entity Mapping:**

```mermaid
graph TB
    Client["HTTP Client"]
    
    subgraph "MCPServer.streamable_http_app()"
        StarlettApp["Starlette(routes, middleware)"]
        
        subgraph "Middleware Stack"
            M1["AuthenticationMiddleware<br/>(if token_verifier)"]
            M2["RequireAuthMiddleware<br/>(if token_verifier)"]
            TransportSecMW["TransportSecurityMiddleware<br/>(always added)"]
        end
        
        subgraph "Routes List"
            MainRoute["Route<br/>path=settings.streamable_http_path<br/>endpoint=_handle_streamable_http"]
            MetadataRoute["Route (conditional)<br/>path='/.well-known/oauth-protected-resource'"]
            CustomRoutes["self._custom_starlette_routes<br/>(from @custom_route)"]
        end
        
        subgraph "Session Management"
            SessionMgr["StreamableHTTPSessionManager"]
            LowLevelServer["Server"]
        end
    end
    
    Client --> StarlettApp
    StarlettApp --> M1
    M1 --> M2
    M2 --> TransportSecMW
    TransportSecMW --> MainRoute
    
    MainRoute --> SessionMgr
    SessionMgr --> LowLevelServer
```

**Key Code Entities:**

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `StreamableHTTPSessionManager` | Class | `mcp.server.streamable_http_manager` | Manages HTTP sessions and routing |
| `TransportSecurityMiddleware` | Class | `mcp.server.transport_security` | DNS rebinding protection |
| `_handle_streamable_http` | Method | [src/mcp/server/mcpserver/server.py:968-1032]() | StreamableHTTP endpoint handler |

**Sources:** [src/mcp/server/mcpserver/server.py:864-1032]()

### Mounting in FastAPI/Starlette

Multiple `MCPServer` instances can be mounted at different paths in a single ASGI application. Use the `lifespan` context to run the session managers.

[examples/snippets/servers/streamable_http_basic_mounting.py:24-38]()

**Sources:** [examples/snippets/servers/streamable_http_basic_mounting.py:1-38](), [examples/snippets/servers/streamable_http_multiple_servers.py:1-48]()

### Stateless Mode

For serverless deployments (AWS Lambda, Cloud Functions), enable stateless mode:

```python
mcp = MCPServer("Serverless API", stateless_http=True)
```

[src/mcp/server/mcpserver/server.py:107-108]()

When `stateless_http=True`, the `StreamableHTTPSessionManager` is initialized with `stateless=True`, which bypasses session persistence for incoming requests.

[src/mcp/server/mcpserver/server.py:903-908]()

**Sources:** [src/mcp/server/mcpserver/server.py:107-108](), [src/mcp/server/mcpserver/server.py:903-908]()

---

## Configuration & Settings

### Settings Class

`MCPServer` uses a Pydantic `BaseSettings` model for configuration, supporting environment variables with the `FASTMCP_` prefix:

[src/mcp/server/mcpserver/server.py:78-130]()

**Key Settings:**

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `debug` | `bool` | `False` | Enable debug mode |
| `log_level` | `str` | `"INFO"` | Logging level |
| `host` | `str` | `"127.0.0.1"` | Bind address |
| `port` | `int` | `8000` | Bind port |
| `stateless_http` | `bool` | `False` | Enable stateless mode |
| `auth` | `AuthSettings` | `None` | OAuth configuration |

**Sources:** [src/mcp/server/mcpserver/server.py:78-130]()

---

## Custom Routes & Middleware

### Adding Custom HTTP Endpoints

The `@custom_route()` decorator allows adding arbitrary HTTP endpoints to the Starlette application created by `streamable_http_app()` or `sse_app()`.

[src/mcp/server/mcpserver/server.py:734-743]()

**Sources:** [src/mcp/server/mcpserver/server.py:734-743](), [src/mcp/server/mcpserver/server.py:938-948]()

### Authentication Middleware

When a `token_verifier` is provided to the `MCPServer` constructor, `streamable_http_app()` automatically configures the authentication middleware stack.

[src/mcp/server/mcpserver/server.py:913-930]()

**Middleware Order:**
1. `AuthenticationMiddleware` with `BearerAuthBackend`.
2. `RequireAuthMiddleware` to enforce token presence.
3. `AuthContextMiddleware` to provide user context to handlers.

**Sources:** [src/mcp/server/mcpserver/server.py:913-930](), [examples/snippets/servers/oauth_server.py:12-30]()

---

## Child Pages

For detailed implementation guides, see:
- [Running Servers](#9.1) — Detailed guide on `mcp.run()`, transport internals, and uvicorn configuration.
- [Claude Desktop Integration](#9.2) — Deep dive into the `mcp install` command and manual configuration.
- [Production Deployment](#9.3) — Scaling patterns, stateful vs stateless trade-offs, and security hardening.

---

# Page: Running Servers

# Running Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/snippets/servers/oauth_server.py](examples/snippets/servers/oauth_server.py)
- [examples/snippets/servers/streamable_config.py](examples/snippets/servers/streamable_config.py)
- [examples/snippets/servers/streamable_http_basic_mounting.py](examples/snippets/servers/streamable_http_basic_mounting.py)
- [examples/snippets/servers/streamable_http_host_mounting.py](examples/snippets/servers/streamable_http_host_mounting.py)
- [examples/snippets/servers/streamable_http_multiple_servers.py](examples/snippets/servers/streamable_http_multiple_servers.py)
- [examples/snippets/servers/streamable_http_path_config.py](examples/snippets/servers/streamable_http_path_config.py)
- [examples/snippets/servers/streamable_starlette_mount.py](examples/snippets/servers/streamable_starlette_mount.py)
- [examples/stories/legacy_routing/README.md](examples/stories/legacy_routing/README.md)
- [src/mcp/server/streamable_http_manager.py](src/mcp/server/streamable_http_manager.py)
- [src/mcp/shared/exceptions.py](src/mcp/shared/exceptions.py)
- [tests/docs_src/test_asgi.py](tests/docs_src/test_asgi.py)
- [tests/docs_src/test_legacy_clients.py](tests/docs_src/test_legacy_clients.py)
- [tests/server/test_stateless_mode.py](tests/server/test_stateless_mode.py)
- [tests/server/test_streamable_http_manager.py](tests/server/test_streamable_http_manager.py)

</details>



This page documents the methods for running MCP servers built with the Python SDK, including transport selection, production configuration with Uvicorn, and mounting servers within Starlette or FastAPI applications.

## Overview

MCP servers can be run using several transport mechanisms, each suited for different deployment scenarios. The high-level `MCPServer` (and its alias `FastMCP`) provides ergonomic methods to start these transports.

| Transport | Method | Use Case | Connection Type |
|-----------|--------|----------|----------------|
| **stdio** | `mcp.run(transport="stdio")` | Local development, Claude Desktop | Standard input/output pipes |
| **sse** | `mcp.run(transport="sse")` | Web deployments (Legacy) | Server-Sent Events + HTTP POST |
| **streamable-http** | `mcp.run(transport="streamable-http")` | Production HTTP deployments | Bidirectional streaming via SSE |

### Server Architecture to Transport Mapping

The following diagram shows how the high-level `MCPServer` entities map to the underlying transport implementations.

**Code Entity Mapping: Server to Transports**

```mermaid
graph TB
    subgraph "Application Space"
        App["MCPServer / FastMCP"]
        LowLevel["mcp.server.lowlevel.Server"]
    end
    
    subgraph "Transport Implementations"
        Stdio["stdio_server()"]
        SSE["SseServerTransport"]
        Streamable["StreamableHTTPSessionManager"]
    end
    
    subgraph "Execution Methods"
        mcp_run["mcp.run()"]
        mcp_sse_app["mcp.sse_app()"]
        mcp_http_app["mcp.streamable_http_app()"]
    end
    
    App -->|wraps| LowLevel
    mcp_run -->|selects| Stdio
    mcp_run -->|selects| mcp_sse_app
    mcp_run -->|selects| mcp_http_app
    
    mcp_sse_app --> SSE
    mcp_http_app --> Streamable
```

**Sources:** [src/mcp/server/mcpserver/server.py:129-152](), [src/mcp/server/mcpserver/server.py:170-186](), [src/mcp/server/mcpserver/server.py:729-767]()

## The `run()` Method

The `run()` method is the primary entry point for starting a server. It is a synchronous wrapper that handles the event loop and transport selection.

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("My Server")

# Run using standard I/O (default)
mcp.run(transport="stdio")

# Run as an HTTP server with StreamableHTTP
mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
```

**Sources:** [src/mcp/server/mcpserver/server.py:265-287]()

## Production HTTP Deployment

For production, the `streamable-http` transport is recommended. It uses `StreamableHTTPSessionManager` to handle sessions, resumability, and event streaming [src/mcp/server/streamable_http_manager.py:41-75]().

### Session Management & Lifecycle

The `StreamableHTTPSessionManager` handles session tracking and resumability via an optional `EventStore` [src/mcp/server/streamable_http_manager.py:96-98](). It must be run within a lifespan context to manage its internal task group [src/mcp/server/streamable_http_manager.py:120-150]().

*   **Initialization:** `run()` can only be called once per instance [src/mcp/server/streamable_http_manager.py:137-143]().
*   **Timeouts:** `session_idle_timeout` allows automatic termination of inactive stateful sessions [src/mcp/server/streamable_http_manager.py:68-72]().
*   **Body Limits:** `max_request_body_size` (default 4 MiB) protects against oversized payloads [src/mcp/server/streamable_http_manager.py:37-38](). Requests exceeding this limit receive a `413 Payload Too Large` response [src/mcp/server/streamable_http_manager.py:73-75]().

**Sources:** [src/mcp/server/streamable_http_manager.py:41-150](), [tests/server/test_streamable_http_manager.py:29-44]()

### Running with Uvicorn

The `run()` method internally uses `uvicorn` when an HTTP transport is selected. It configures the server based on `MCPServer.settings`.

```python
async def run_streamable_http_async(self) -> None:
    import uvicorn
    starlette_app = self.streamable_http_app()
    config = uvicorn.Config(
        starlette_app,
        host=self.settings.host,
        port=self.settings.port,
        log_level=self.settings.log_level.lower(),
    )
    server = uvicorn.Server(config)
    await server.serve()
```

**Sources:** [src/mcp/server/mcpserver/server.py:753-767](), [src/mcp/server/mcpserver/server.py:846-931]()

## Stateless HTTP Mode

In `stateless_http` mode, the server creates a fresh transport for every request with no persistence or session tracking [src/mcp/server/streamable_http_manager.py:82-84](). 

*   **Back-channel limitations:** Because there is no persistent connection, the server cannot initiate requests (e.g., sampling, elicitation, or resource list notifications) unless they are related to an active incoming request [src/mcp/shared/exceptions.py:55-62]().
*   **Errors:** Attempting to send a standalone server-initiated request in this mode raises `NoBackChannelError` [src/mcp/shared/exceptions.py:63-72]().
*   **Legacy Behavior:** Legacy (2025-11-25) clients do not receive an `Mcp-Session-Id` header in stateless mode [tests/docs_src/test_legacy_clients.py:79-90]().

**Sources:** [src/mcp/server/streamable_http_manager.py:82-91](), [src/mcp/shared/exceptions.py:55-72](), [tests/server/test_stateless_mode.py:72-114]()

## Mounting in Starlette/FastAPI

You can mount one or more MCP servers into an existing Starlette or FastAPI application. This is useful for combining multiple services or adding custom authentication middleware.

### Single Server Mounting

```python
from starlette.applications import Starlette
from starlette.routing import Mount
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("My App")

@mcp.tool()
def hello() -> str:
    return "Hello from MCP!"

@contextlib.asynccontextmanager
async def lifespan(app: Starlette):
    # session_manager.run() must be entered in lifespan
    async with mcp.session_manager.run():
        yield

app = Starlette(
    routes=[
        Mount("/", app=mcp.streamable_http_app(json_response=True)),
    ],
    lifespan=lifespan
)
```

**Sources:** [examples/snippets/servers/streamable_http_basic_mounting.py:1-38](), [src/mcp/server/mcpserver/server.py:846-931](), [tests/docs_src/test_asgi.py:52-57]()

### Multiple Server Mounting

When mounting multiple servers, use a combined lifespan to ensure all session managers are started correctly.

```python
from starlette.applications import Starlette
from starlette.routing import Mount
import contextlib

api_mcp = MCPServer("API Server")
chat_mcp = MCPServer("Chat Server")

@contextlib.asynccontextmanager
async def lifespan(app: Starlette):
    async with contextlib.AsyncExitStack() as stack:
        await stack.enter_async_context(api_mcp.session_manager.run())
        await stack.enter_async_context(chat_mcp.session_manager.run())
        yield

app = Starlette(
    routes=[
        # Use streamable_http_path="/" to avoid /mcp suffix on the mount
        Mount("/api", app=api_mcp.streamable_http_app(streamable_http_path="/")),
        Mount("/chat", app=chat_mcp.streamable_http_app(streamable_http_path="/")),
    ],
    lifespan=lifespan,
)
```

**Sources:** [examples/snippets/servers/streamable_http_multiple_servers.py:1-48](), [examples/snippets/servers/streamable_starlette_mount.py:1-48]()

## Data Flow: HTTP Request to Tool Execution

The following diagram illustrates the data flow when a client calls a tool on a server running via `streamable-http`.

**Code Entity Data Flow: Tool Call via HTTP**

```mermaid
sequenceDiagram
    participant Client
    participant SM as StreamableHTTPSessionManager
    participant SS as ServerSession
    participant TM as ToolManager
    participant Tool as Tool.run()

    Client->>SM: POST /mcp (CallToolRequest)
    SM->>SS: Route to session
    SS->>TM: call_tool(name, arguments)
    TM->>Tool: Execute function
    Tool-->>TM: Return result
    TM-->>SS: CallToolResult
    SS-->>SM: JSON-RPC Response
    SM-->>Client: HTTP 200 (Result)
```

**Sources:** [src/mcp/server/mcpserver/server.py:846-931](), [src/mcp/server/mcpserver/tools/tool_manager.py:74-86](), [src/mcp/server/streamable_http_manager.py:1-43]()

## Configuration Settings

The `Settings` class manages server configuration. These can be set via environment variables with the `MCP_` prefix.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `debug` | `bool` | - | Enable debug mode and detailed logging. |
| `log_level` | `Literal` | `"INFO"` | Log level (DEBUG, INFO, etc.). |
| `warn_on_duplicate_tools` | `bool` | `True` | Warn if multiple tools share a name. |
| `lifespan` | `Callable` | `None` | Custom async context manager for server lifecycle. |

**Sources:** [src/mcp/server/mcpserver/server.py:80-115](), [src/mcp/server/mcpserver/server.py:153-162]()

---

# Page: Claude Desktop Integration

# Claude Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/cli/claude.py](src/mcp/cli/claude.py)
- [src/mcp/cli/cli.py](src/mcp/cli/cli.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_claude.py](tests/cli/test_claude.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)

</details>



This page provides a technical guide for integrating MCP servers with Claude Desktop. It covers the `mcp install` command, manual configuration, and the underlying transport mechanisms. For information about creating MCP servers, see [Creating a FastMCP Server](2.1). For details about the stdio transport protocol, see [STDIO Transport](4.1).

## Overview

Claude Desktop is an LLM client application that can connect to MCP servers to access tools, resources, and prompts. The integration primarily uses the **stdio transport**, where Claude Desktop spawns the MCP server as a subprocess and communicates with it over stdin/stdout using JSON-RPC messages.

The SDK provides utilities in `mcp.cli.claude` to automate the configuration of Claude Desktop.

### Claude Integration Architecture

```mermaid
graph TB
    CLI["mcp install command<br/>(mcp.cli.cli:install)"]
    ClaudeUtils["update_claude_config()<br/>(mcp.cli.claude:update_claude_config)"]
    Config["claude_desktop_config.json<br/>Configuration File"]
    CD["Claude Desktop<br/>(MCP Client)"]
    ServerProc["Server Process<br/>(uv run mcp run ...)"]
    
    CLI -->|"calls"| ClaudeUtils
    ClaudeUtils -->|"writes to"| Config
    CD -->|"reads"| Config
    CD -->|"spawns"| ServerProc
    
    subgraph "Process Management"
        UV["get_uv_path()<br/>shutil.which('uv')"]
        Paths["get_claude_config_path()<br/>Platform-specific paths"]
    end
    
    ClaudeUtils -->|"uses"| UV
    ClaudeUtils -->|"uses"| Paths
```

**Sources:** [src/mcp/cli/claude.py:62-162](), [src/mcp/cli/cli.py:255-321]()

## Automated Installation (`mcp install`)

The MCP CLI provides an `install` command ([src/mcp/cli/cli.py:255-321]()) that automatically detects the Claude Desktop configuration path and adds a server entry.

### Command Behavior
When running `mcp install server.py`, the CLI performs the following:
1.  **Path Resolution**: Resolves the server file to an absolute path, splitting off any `:object` suffix first [src/mcp/cli/claude.py:134-145]().
2.  **UV Integration**: Locates the `uv` executable using `shutil.which` [src/mcp/cli/claude.py:51-59]().
3.  **Requirement Pinning**: Generates a requirement string pinning the environment to the running SDK version via `mcp_requirement()` [src/mcp/cli/claude.py:16-33]().
4.  **Config Update**: Reads the existing `claude_desktop_config.json`, merges the new server configuration, and writes it back [src/mcp/cli/claude.py:84-162]().

### Generated Command Structure
The installer configures Claude to run the server using `uv run`. This ensures the server runs in an isolated environment with its dependencies. The generated command typically looks like:
`uv run --frozen --with mcp[cli]==<version> mcp run <path_to_server_file>`

**Sources:** [src/mcp/cli/claude.py:16-33](), [src/mcp/cli/claude.py:119-149](), [src/mcp/cli/cli.py:255-321]()

## Configuration File Location

Claude Desktop reads server configurations from a JSON file. The `get_claude_config_path` function ([src/mcp/cli/claude.py:35-48]()) identifies these locations:

| Platform | Configuration Path |
|----------|-------------------|
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Linux** | `~/.config/Claude/claude_desktop_config.json` |

**Sources:** [src/mcp/cli/claude.py:35-48]()

## Configuration Format

The configuration file uses the `mcpServers` object. Each entry defines how to launch the server:

```json
{
  "mcpServers": {
    "my-server": {
      "command": "/path/to/uv",
      "args": [
        "run",
        "--frozen",
        "--with",
        "mcp[cli]==1.2.3",
        "mcp",
        "run",
        "/absolute/path/to/server.py:app"
      ],
      "env": {
        "API_KEY": "secret-value"
      }
    }
  }
}
```

### Environment Variable Merging
The `update_claude_config` function implements specific merging logic for environment variables:
- If a server already exists in the config, its existing `env` block is preserved [src/mcp/cli/claude.py:111-112]().
- New environment variables provided during installation take precedence over existing ones [src/mcp/cli/claude.py:113-115]().

**Sources:** [src/mcp/cli/claude.py:110-118](), [tests/cli/test_claude.py:121-131]()

## Transport Considerations: Stdio vs HTTP

While the `mcp install` command focuses on **stdio** (Standard Input/Output) transport for local integration, the SDK also supports **HTTP** (SSE/StreamableHTTP).

### Stdio Transport (Local)
- **Mechanism**: Claude Desktop spawns the server as a child process.
- **Data Flow**: JSON-RPC messages are sent over `stdin` and received over `stdout`.
- **Use Case**: Development, local tools, and private scripts.
- **Lifecycle**: The server process is managed by Claude Desktop; closing Claude terminates the server.

### HTTP Transport (Remote/Production)
- **Mechanism**: Server runs independently (e.g., via `uvicorn`). Claude Desktop connects via Server-Sent Events (SSE) or StreamableHTTP.
- **Use Case**: Shared tools, cloud-hosted servers, and multi-user environments.

```mermaid
graph LR
    subgraph "Stdio Transport"
        CD1["Claude Desktop"] <-->|"stdin/stdout"| LocalProc["Local Python Process"]
    end
    
    subgraph "HTTP Transport"
        CD2["Claude Desktop"] <-->|"SSE / POST"| RemoteServer["Remote MCP Server<br/>(Starlette/FastAPI)"]
    end
```

**Sources:** [src/mcp/cli/claude.py:149-155](), [src/mcp/cli/cli.py:84-85]()

## The `mcp run` Command

When Claude Desktop launches a server configured via `mcp install`, it invokes the `mcp run` CLI command.

### Server Discovery Logic
The `_import_server` function ([src/mcp/cli/cli.py:119-207]()) handles locating the `MCPServer` instance within a file:
1.  **Implicit Search**: If no object name is provided, it looks for variables named `mcp`, `server`, or `app` [src/mcp/cli/cli.py:160-167]().
2.  **Explicit Specification**: Supports `path/to/file.py:object_name` or `module:object` syntax [src/mcp/cli/cli.py:181-194]().
3.  **Validation**: The `_check_server_object` helper ensures the discovered object is an instance of `MCPServer`. It warns that the low-level `Server` class is not supported by this command [src/mcp/cli/cli.py:143-157]().

### Code Entity Mapping

```mermaid
graph TD
    File["Python File<br/>(server.py)"]
    Import["_import_server()<br/>(mcp.cli.cli:119)"]
    Check["_check_server_object()<br/>(mcp.cli.cli:143)"]
    MCPServerClass["MCPServer Class<br/>(mcp.server:MCPServer)"]
    LowLevelServer["Server Class<br/>(mcp.server:Server)"]

    File -->|"loaded by"| Import
    Import -->|"validates via"| Check
    Check -->|"Accepts"| MCPServerClass
    Check -->|"Rejects & Warns"| LowLevelServer
```

**Sources:** [src/mcp/cli/cli.py:119-207](), [src/mcp/cli/cli.py:143-157]()

## Debugging Integration

To debug servers running inside Claude Desktop:

1.  **Logs**: Claude Desktop logs stderr from MCP servers. Use `get_logger` from `mcp.server.mcpserver.utilities.logging` to ensure logs are directed correctly [src/mcp/cli/claude.py:11-13]().
2.  **Direct Execution**: Run the command found in `claude_desktop_config.json` directly in your terminal to see if it starts without errors.
3.  **MCP Inspector**: Use the `npx` utility (located via `_get_npx_command`) to run the `@modelcontextprotocol/inspector` tool for testing the server independently [src/mcp/cli/cli.py:42-53]().

**Sources:** [src/mcp/cli/cli.py:42-53](), [src/mcp/server/mcpserver/utilities/logging.py:11-13]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/middleware.md](docs/advanced/middleware.md)
- [docs_src/opentelemetry/__init__.py](docs_src/opentelemetry/__init__.py)
- [docs_src/opentelemetry/tutorial001.py](docs_src/opentelemetry/tutorial001.py)
- [examples/stories/legacy_routing/README.md](examples/stories/legacy_routing/README.md)
- [src/mcp/server/_otel.py](src/mcp/server/_otel.py)
- [src/mcp/server/streamable_http_manager.py](src/mcp/server/streamable_http_manager.py)
- [src/mcp/shared/_otel.py](src/mcp/shared/_otel.py)
- [tests/docs_src/test_asgi.py](tests/docs_src/test_asgi.py)
- [tests/docs_src/test_legacy_clients.py](tests/docs_src/test_legacy_clients.py)
- [tests/docs_src/test_opentelemetry.py](tests/docs_src/test_opentelemetry.py)
- [tests/interaction/transports/test_hosting_resume.py](tests/interaction/transports/test_hosting_resume.py)
- [tests/server/test_otel.py](tests/server/test_otel.py)
- [tests/server/test_streamable_http_manager.py](tests/server/test_streamable_http_manager.py)
- [tests/server/test_streamable_http_router.py](tests/server/test_streamable_http_router.py)

</details>



This page covers deploying MCP servers to production environments, focusing on the `StreamableHTTP` transport, session management, security hardening, scaling patterns, and OpenTelemetry integration.

## Purpose and Scope

Deploying MCP servers for production requires moving beyond the simple `stdio` transport used in local development. This guide details the implementation of `StreamableHTTP` for web-scale deployments, the use of `EventStore` for resumability, and the configuration of `StreamableHTTPSessionManager` for stateful or stateless operations, including support for legacy clients.

## Stateful vs Stateless Modes

The MCP Python SDK supports two primary modes for HTTP-based deployments, controlled by the `stateless` parameter in the `StreamableHTTPSessionManager` [src/mcp/server/streamable_http_manager.py:82-82]().

### Stateless Mode
In stateless mode, the server creates a completely fresh transport for every incoming HTTP request [src/mcp/server/streamable_http_manager.py:98-98]().
*   **Scaling**: Ideal for horizontal scaling behind standard load balancers without session affinity.
*   **Back-channel Limitations**: Does not support server-to-client requests (e.g., sampling, roots, elicitation) because there is no persistent back-channel [tests/docs_src/test_legacy_clients.py:112-115]().
*   **Protocol Support**: Modern clients (2026-07-28) function normally for request-response, but legacy clients (2025-11-25) lose all server-initiated notification/request capabilities [tests/docs_src/test_legacy_clients.py:92-95]().

### Stateful Mode
Stateful mode tracks client sessions using a unique `Mcp-Session-Id` header [src/mcp/server/streamable_http_manager.py:25-25]().
*   **Persistence**: Maintains a `StreamableHTTPServerTransport` instance for each session in an internal registry `_server_instances` [src/mcp/server/streamable_http_manager.py:107-107]().
*   **Cleanup**: Sessions are automatically cleaned up if an exception occurs or via `session_idle_timeout` [src/mcp/server/streamable_http_manager.py:68-72]().
*   **Security**: The manager tracks `_session_owners` to ensure only the credential that created a session can send subsequent requests for it [src/mcp/server/streamable_http_manager.py:110-110]().

Sources: [src/mcp/server/streamable_http_manager.py:41-110](), [tests/docs_src/test_legacy_clients.py:79-115]()

## Event Store and Resumability

For production environments where network stability is not guaranteed, the `EventStore` interface allows for message resumability [src/mcp/server/streamable_http_manager.py:47-48]().

### Data Flow: Message Persistence
When an `EventStore` is provided, every SSE event is stamped with an ID [tests/interaction/transports/test_hosting_resume.py:3-4](). The POST handler stores a "priming" row before dispatching the request to ensure a resumption anchor exists [tests/interaction/transports/test_hosting_resume.py:117-122]().

```mermaid
sequenceDiagram
    participant "MCPServer" as S
    participant "StreamableHTTPServerTransport" as T
    participant "EventStore" as ES
    participant "Client" as C

    S->>T: [SessionMessage]
    T->>ES: store_event(stream_id, message)
    ES-->>T: return [EventId]
    T->>C: SSE "data" with id: [EventId]
```

### Data Flow: Reconnection and Replay
If a client disconnects, it can reconnect using the `Last-Event-ID` header [tests/interaction/transports/test_hosting_resume.py:3-5](). The server then replays missed events from that specific stream [tests/interaction/transports/test_hosting_resume.py:156-162]().

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "StreamableHTTPSessionManager" as SM
    participant "EventStore" as ES
    participant "StreamableHTTPServerTransport" as T

    C->>SM: GET /sse (Header: Last-Event-ID)
    SM->>ES: replay_events_after(last_event_id, callback)
    ES->>SM: Replay [JSONRPCMessage]
    SM->>T: Attach to existing session
    T->>C: Stream resumed with missed events
```

Sources: [src/mcp/server/streamable_http_manager.py:58-61](), [tests/interaction/transports/test_hosting_resume.py:1-162]()

## OpenTelemetry Tracing Integration

The SDK ships with `OpenTelemetryMiddleware` enabled by default at the head of the `Server.middleware` chain [src/mcp/server/_otel.py:14-14]().

### Tracing Behavior
*   **Automatic Spans**: Every inbound message (requests and notifications) is wrapped in a span [src/mcp/server/_otel.py:15-17]().
*   **Semantic Conventions**: Spans follow GenAI conventions, setting `gen_ai.operation.name` to `execute_tool` for `tools/call` [src/mcp/server/_otel.py:28-31]().
*   **Error Tracking**: Tool errors (where `isError: True`) are captured and set the span status to `StatusCode.ERROR` [src/mcp/server/_otel.py:61-70]().
*   **Context Propagation**: Supports W3C trace context (traceparent/tracestate) extracted from the `_meta` field of MCP messages [src/mcp/shared/_otel.py:39-45]().

Sources: [src/mcp/server/_otel.py:1-72](), [src/mcp/shared/_otel.py:1-61](), [tests/server/test_otel.py:51-53]()

## Security and Hardening

### Request Body Limits
The `RequestBodyLimitMiddleware` enforces a maximum size for POST bodies (default 4 MiB) [src/mcp/server/streamable_http_manager.py:37-38](). Oversized requests are rejected with HTTP 413 before the body is fully read or a session is created [tests/server/test_streamable_http_manager.py:95-97]().

### Transport Security
The `TransportSecuritySettings` (and associated middleware) protect against DNS rebinding by validating the `Host` header and enforcing `allowed_origins` for CORS [src/mcp/server/streamable_http_manager.py:83-83](), [tests/docs_src/test_asgi.py:138-140]().

### Authentication
Production servers should use `RequireAuthMiddleware` combined with a `TokenVerifier` to protect endpoints [src/mcp/server/auth/middleware/bearer_auth.py:22-22]().

Sources: [src/mcp/server/streamable_http_manager.py:102-103](), [tests/server/test_streamable_http_manager.py:95-124](), [tests/docs_src/test_asgi.py:60-68]()

## Serving Legacy and Modern Clients

The SDK provides built-in dual-era support, allowing 2025-11-25 (Legacy) and 2026-07-28 (Modern) clients to connect to the same endpoint [examples/stories/legacy_routing/README.md:6-8]().

| Client Era | Transport Mode | Session Behavior | Back-channel |
|------------|----------------|------------------|--------------|
| **Legacy** | Sessionful | Mints `Mcp-Session-Id` | Supported via standalone SSE |
| **Modern** | Sessionless/Stateful | Optional session tracking | Supported via POST-response stream |

### Era Classification
The SDK uses `classify_inbound_request` to distinguish eras based on body content and headers like `Mcp-Protocol-Version` [examples/stories/legacy_routing/README.md:3-5](). In `stateless_http` mode, legacy sessions are no longer minted, effectively disabling their back-channel [tests/docs_src/test_legacy_clients.py:79-81]().

Sources: [tests/docs_src/test_legacy_clients.py:28-35](), [examples/stories/legacy_routing/README.md:1-50]()

## Implementation Detail: StreamableHTTPSessionManager

```mermaid
classDiagram
    class StreamableHTTPSessionManager {
        +Server app
        +EventStore event_store
        +bool stateless
        +float session_idle_timeout
        +run() ContextManager
        +handle_request(scope, receive, send)
    }
    class StreamableHTTPServerTransport {
        +str mcp_session_id
        +handle_post_request(request)
        +handle_sse_request(request)
    }
    class RequestBodyLimitMiddleware {
        +int max_body_size
        +__call__(scope, receive, send)
    }

    StreamableHTTPSessionManager --> "1" RequestBodyLimitMiddleware : wraps with
    StreamableHTTPSessionManager "1" o-- "*" StreamableHTTPServerTransport : tracks
    StreamableHTTPSessionManager --> "1" Server : dispatches to
```

### Lifecycle Management
The manager must be run within an async context manager to initialize the `anyio.TaskGroup` required for session operations [src/mcp/server/streamable_http_manager.py:120-135](). It can only be called once per instance [src/mcp/server/streamable_http_manager.py:138-142]().

Sources: [src/mcp/server/streamable_http_manager.py:41-150](), [tests/server/test_streamable_http_manager.py:29-32]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-quality/SKILL.md](.claude/skills/test-quality/SKILL.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASE.md](RELEASE.md)
- [examples/README.md](examples/README.md)
- [scripts/test](scripts/test)
- [scripts/update_readme_snippets.py](scripts/update_readme_snippets.py)

</details>



This page provides an overview of the development practices, tooling, and workflows for contributing to the MCP Python SDK. It covers the core development cycle, code quality standards, testing requirements, and CI/CD pipeline architecture.

For detailed setup instructions, see [Development Environment Setup](#10.1). For comprehensive testing practices, see [Testing Guidelines](#10.2). For CI/CD workflow details, see [CI/CD Pipeline](#10.3).

## Development Workflow Overview

The MCP Python SDK follows a strict, automated development workflow centered on the `uv` package manager. All pull requests require a corresponding issue, and developers are encouraged to validate ideas with maintainers before starting work [CONTRIBUTING.md:9-13](). The repository currently uses `main` for V2 development and `v1.x` for stable releases [AGENTS.md:7-15]().

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Local Development"
        EDIT["Edit Code"]
        UV["uv Package Manager"]
        PRECOMMIT["pre-commit Hooks"]
        
        EDIT --> PRECOMMIT
        PRECOMMIT --> UV
    end
    
    subgraph "Code Quality Checks"
        RUFF["ruff format/check"]
        PYRIGHT["pyright"]
        PYTEST["pytest + coverage"]
        
        UV --> RUFF
        UV --> PYRIGHT
        UV --> PYTEST
    end
    
    subgraph "Git Operations"
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Pull Request"]
        
        PRECOMMIT --> COMMIT
        COMMIT --> PUSH
        PUSH --> PR
    end
    
    subgraph "CI Pipeline"
        CHECK_WF["check.yml workflow"]
        CONF_WF["conformance.yml"]
        
        PR --> CHECK_WF
        PR --> CONF_WF
    end
    
    subgraph "Automated Actions"
        CHECKS["Pre-commit + Tests"]
        CONF_TEST["Protocol Conformance"]
        MERGE["Merge"]
        
        CHECK_WF --> CHECKS
        CONF_WF --> CONF_TEST
        CHECKS --> MERGE
        CONF_TEST --> MERGE
    end
    
    DEV --> EDIT
```

**Sources:** [CLAUDE.md:1-2](), [CONTRIBUTING.md:42-108](), [AGENTS.md:7-15](), [RELEASE.md:10-17]()

## Package Management with uv

The SDK uses `uv` as the sole package manager; `pip` is forbidden [AGENTS.md:19](). The environment is synchronized using `uv sync` which respects the lockfile and installs all optional dependencies [CONTRIBUTING.md:63-65]().

### Core uv Commands

| Operation | Command | Notes |
|-----------|---------|-------|
| Install dependencies | `uv sync --frozen --all-extras --dev` | Standard dev setup [CONTRIBUTING.md:64]() |
| Run tests | `uv run --frozen pytest` | Executes test suite [AGENTS.md:54]() |
| Run type checking | `uv run pyright` | Mandatory type validation [CONTRIBUTING.md:98]() |
| Run linting | `uv run ruff check .` | Checks style and logic [CONTRIBUTING.md:104]() |
| Run with Python version | `uv run --frozen --python 3.10 pytest` | Cross-version testing [AGENTS.md:28-29]() |

### Development Rules
- **Python Version**: 3.10+ is required [CONTRIBUTING.md:57]().
- **Lockfile**: The `uv.lock` file must be kept up to date. Updates are performed with `uv lock --upgrade-package <package>` [AGENTS.md:30]().
- **Dependency Floors**: Floors are not raised for CVEs alone unless new functionality is required [AGENTS.md:32-35]().

**Sources:** [AGENTS.md:19-35](), [CONTRIBUTING.md:57-65]()

## Code Quality Standards

All code must pass automated quality checks. Type hints are required for all code, and public APIs must include docstrings with `Raises:` sections where appropriate [AGENTS.md:39-42]().

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        HOOK[".pre-commit-config.yaml"]
        PRETTIER["prettier<br/>(YAML/JSON)"]
        RUFF_HOOK["ruff-format / ruff<br/>(Python)"]
        SNIPPETS["readme-snippets<br/>(Doc Sync)"]
    end
    
    subgraph "Ruff Tools"
        FORMAT["ruff format"]
        CHECK["ruff check --fix"]
    end
    
    subgraph "Type System"
        PYRIGHT_RUN["pyright"]
    end
    
    subgraph "CI Enforcement"
        CHECK_WF["check.yml"]
        TEST_SCRIPT["scripts/test"]
    end

    HOOK --> PRETTIER
    HOOK --> RUFF_HOOK
    HOOK --> SNIPPETS
    RUFF_HOOK --> FORMAT
    RUFF_HOOK --> CHECK
    HOOK --> PYRIGHT_RUN
    CHECK_WF --> TEST_SCRIPT
```

### Ruff and Pyright
- **Ruff**: Used for linting and formatting. It follows PEP 8 and project-specific rules [.pre-commit-config.yaml:31-44]().
- **Pyright**: Mandatory type checking. `uv run pyright` must pass before submission [CONTRIBUTING.md:98]().

### Pre-commit Hooks
The [.pre-commit-config.yaml]() configures several local hooks:
- **ruff-format**: Formats Python code using `uv run --frozen ruff format` [.pre-commit-config.yaml:31-37]().
- **pyright**: Runs type checks [.pre-commit-config.yaml:45-50]().
- **readme-snippets**: Ensures code examples in `README.md` match source files in `docs_src/` via `scripts/update_readme_snippets.py` [.pre-commit-config.yaml:57-62]().

**Sources:** [AGENTS.md:37-49](), [CONTRIBUTING.md:122-128](), [.pre-commit-config.yaml:1-63]()

## Testing Requirements

The SDK enforces a 100% coverage requirement (`fail_under = 100`) [AGENTS.md:84](). Tests must be fast, deterministic, and prefer in-memory execution [AGENTS.md:59-60]().

### Coverage and Frameworks
- **Framework**: `pytest` is used. Async tests must use `anyio`, not `asyncio` [AGENTS.md:54-55]().
- **No Test Classes**: Write plain top-level `test_*` functions; do not use `Test` prefixed classes [AGENTS.md:56-58]().
- **Determinism**: `anyio.sleep()` is forbidden except for testing time-based features. Use `anyio.Event` or stream synchronization instead [AGENTS.md:67-70]().

### Test Execution Script
The `./scripts/test` script manages the coverage lifecycle:
- **Execution**: Runs `pytest -n auto` for parallel execution [scripts/test:6]().
- **Strict Coverage**: Uses `strict-no-cover` to fail if lines marked `# pragma: no cover` are actually executed [scripts/test:11]().
- **Frozen Environment**: Sets `UV_FROZEN=1` to ensure `uv` does not touch the lockfile during test runs [scripts/test:11]().

### Protocol Conformance
Features from the 2026-07-28 specification must have matching tests in the [conformance suite](https://github.com/modelcontextprotocol/conformance) [AGENTS.md:76-80]().

**Sources:** [AGENTS.md:51-81](), [scripts/test:1-12](), [.claude/skills/test-quality/SKILL.md:1-85]()

## CI/CD Pipeline & Releases

The SDK uses GitHub Actions to validate every commit across a matrix of Python versions (3.10–3.14) and platforms [AGENTS.md:29,87-89]().

### Release Process
- **Stable Releases**: Cut from the `v1.x` branch. The package version is set automatically from the git tag `vX.Y.Z` [RELEASE.md:12-19]().
- **v2 Pre-releases**: Cut from `main` using PEP 440 tags like `v2.0.0aN` [RELEASE.md:23-25]().
- **Distribution**: Every release publishes two distributions, `mcp` and `mcp-types`, which are exact-pinned to each other [RELEASE.md:26-27]().
- **Yanking**: Broken releases are yanked on PyPI; version numbers are never reused [RELEASE.md:65-66]().

**Sources:** [RELEASE.md:1-70](), [AGENTS.md:87-89]()

## Contribution Guidelines

The SDK prioritizes maintainability and consistency over adding capabilities [CONTRIBUTING.md:30]().

### PR Checklist
1. **Issue First**: PRs without a linked issue will be closed [CONTRIBUTING.md:9]().
2. **AI Disclosure**: Contributions using AI must be disclosed in the PR description [CONTRIBUTING.md:17-27]().
3. **Migration Documentation**: Breaking changes must be documented in `docs/migration.md` [AGENTS.md:126-136]().
4. **Target Branch**: Use `main` for new features/v2 rework and `v1.x` for v1 bug fixes [CONTRIBUTING.md:75-83]().

**Sources:** [CONTRIBUTING.md:1-161](), [AGENTS.md:1-15]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-quality/SKILL.md](.claude/skills/test-quality/SKILL.md)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/shared.yml](.github/workflows/shared.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASE.md](RELEASE.md)
- [docs/extra.css](docs/extra.css)
- [examples/README.md](examples/README.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/docs/build_config.py](scripts/docs/build_config.py)
- [scripts/test](scripts/test)
- [scripts/update_readme_snippets.py](scripts/update_readme_snippets.py)
- [uv.lock](uv.lock)

</details>



This page explains the development environment setup for the MCP Python SDK, covering the `uv` package manager, the monorepo workspace structure (including `mcp` and `mcp-types`), project configuration via `pyproject.toml`, and the integrated toolchain for linting and type checking.

## Package Manager: uv

The MCP Python SDK uses `uv` as its primary package manager. `uv` handles dependency resolution, virtual environment management, and execution of tools and scripts in a single, high-performance interface.

### Core uv Commands

| Command | Purpose |
|---------|---------|
| `uv sync` | Synchronizes the local environment with the `uv.lock` file [CONTRIBUTING.md:63-65](). |
| `uv run <command>` | Runs a command within the managed virtual environment [AGENTS.md:26-27](). |
| `uv lock --check` | Verifies that the `uv.lock` file is up to date with `pyproject.toml` [.pre-commit-config.yaml:51-56](). |
| `uv run --frozen pytest` | Recommended execution for tests to avoid lockfile rewrites [AGENTS.md:54](). |

### uv Configuration

The `uv` configuration is defined in the `[tool.uv]` section of `pyproject.toml`.

```toml
[tool.uv]
default-groups = ["dev", "docs"]
required-version = ">=0.9.5"
build-constraint-dependencies = [
    "hatchling==1.29.0",
    "uv-dynamic-versioning==0.14.0",
    # ... other build constraints
]
```

**Key Settings:**
- **`default-groups`**: Automatically installs `dev` and `docs` dependency groups during a standard sync [pyproject.toml:35]().
- **`required-version`**: Enforces a minimum `uv` version (>=0.9.5) to ensure compatibility with workspace features [pyproject.toml:36]().
- **`build-constraint-dependencies`**: Pins specific versions of build-time dependencies like `hatchling` and `uv-dynamic-versioning` to ensure reproducible builds [pyproject.toml:42-54]().

**Sources:** [pyproject.toml:34-54](), [AGENTS.md:19-30](), [CONTRIBUTING.md:55-65]()

## Monorepo Workspace Structure

The SDK is organized as a workspace, allowing the main `mcp` package, the core `mcp-types` package, and various examples to be developed together.

### Workspace Members
The workspace includes the core SDK and a variety of example servers and clients used for testing and documentation:
- **`mcp`**: The main SDK package [uv.lock:11]().
- **`mcp-types`**: The core protocol types and schemas [uv.lock:27]().
- **Examples**: A suite of specialized packages like `mcp-everything-server`, `mcp-simple-tool`, and `mcp-sse-polling-client` [uv.lock:12-26]().

### Dependency Resolution
The `uv.lock` file ensures that all workspace members use consistent versions of shared dependencies like `pydantic` and `anyio` [uv.lock:53-65](). The `mcp` wheel is configured to exact-pin the corresponding version of `mcp-types` [RELEASE.md:26-28]().

**Sources:** [uv.lock:9-28](), [RELEASE.md:26-28](), [pyproject.toml:147-148]()

## Project Configuration

The `pyproject.toml` file follows PEP 621 standards for project metadata and configuration, utilizing `hatchling` as the build backend [pyproject.toml:105-107]().

### Project Metadata
- **`requires-python`**: The SDK supports Python 3.10 through 3.14 [pyproject.toml:6-25]().
- **Dynamic Versioning**: Versioning is managed via `uv-dynamic-versioning` based on Git tags [pyproject.toml:109-115]().
- **Entry Points**: The `mcp` CLI is defined via `mcp.cli:app` [pyproject.toml:32]().

### Dependency Groups
- **`dev`**: Includes testing tools (`pytest`, `trio`), linting (`ruff`), and type checking (`pyright`) [pyproject.toml:57-77]().
- **`docs`**: Includes `zensical`, `mkdocstrings`, and `griffelib` for documentation generation [pyproject.toml:78-102]().
- **`codegen`**: Used for generating protocol types from schemas [pyproject.toml:103]().

**Sources:** [pyproject.toml:1-146](), [.github/workflows/shared.yml:44-48]()

## Development Toolchain

The SDK utilizes a modern toolchain for linting, type checking, and formatting, integrated via `uv` and `pre-commit`.

### Toolchain Integration

"Development Toolchain Integration"
```mermaid
graph TB
    subgraph "Configuration Space"
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
        PRECOMMIT_CFG[".pre-commit-config.yaml"]
    end

    subgraph "Code Quality Entities"
        RUFF["ruff (Linter/Formatter)"]
        PYRIGHT["pyright (Type Checker)"]
        PYTEST["pytest (Test Runner)"]
    end

    subgraph "Execution Contexts"
        UV_SYNC["uv sync"]
        UV_RUN["uv run --frozen"]
        PRECOMMIT_HOOKS["pre-commit hooks"]
    end

    PYPROJ -- "defines [tool.ruff]" --> RUFF
    PYPROJ -- "defines [tool.pyright]" --> PYRIGHT
    PYPROJ -- "defines [tool.pytest]" --> PYTEST
    
    UV_SYNC -- "resolves" --> UVLOCK
    UV_RUN -- "executes" --> RUFF
    UV_RUN -- "executes" --> PYRIGHT
    UV_RUN -- "executes" --> PYTEST

    PRECOMMIT_CFG -- "configures" --> PRECOMMIT_HOOKS
    PRECOMMIT_HOOKS -- "triggers" --> RUFF
    PRECOMMIT_HOOKS -- "triggers" --> PYRIGHT
```

### Ruff & Pyright
- **`ruff`**: Handles linting and formatting. Configured to run `check` and `format` [.pre-commit-config.yaml:31-44]().
- **`pyright`**: Used in `strict` mode to ensure type safety [pyproject.toml:151](). It includes source paths for `mcp`, `mcp-types`, and all example directories [pyproject.toml:152-161]().

**Sources:** [pyproject.toml:150-185](), [.pre-commit-config.yaml:31-50](), [AGENTS.md:37-49]()

## Pre-commit Hooks

The project uses `pre-commit` to enforce quality standards before code is committed.

| Hook ID | Tool | Function |
|---------|------|----------|
| `ruff-format` | `ruff` | Formats Python code [ .pre-commit-config.yaml:31-37 ](). |
| `ruff` | `ruff` | Runs linting and auto-fixes [ .pre-commit-config.yaml:38-44 ](). |
| `pyright` | `pyright` | Performs static type checking [ .pre-commit-config.yaml:45-50 ](). |
| `uv-lock-check` | `uv` | Ensures `uv.lock` is synchronized [ .pre-commit-config.yaml:51-56 ](). |
| `readme-snippets` | `python` | Validates README code snippets [ .pre-commit-config.yaml:57-62 ](). |

**Sources:** [.pre-commit-config.yaml:1-63](), [CONTRIBUTING.md:67-71]()

## CI/CD Pipeline Integration

The development environment is mirrored in GitHub Actions to ensure consistency across different platforms and Python versions.

### Shared Checks Workflow
The `Shared Checks` workflow validates every PR by running the full suite of tools:
1. **Install uv**: Uses `astral-sh/setup-uv` [.github/workflows/shared.yml:22-35]().
2. **Sync Dependencies**: Runs `uv sync --frozen --all-extras` [.github/workflows/shared.yml:38]().
3. **Pre-commit**: Executes `pre-commit/action` to run all local hooks [.github/workflows/shared.yml:40-43]().
4. **Test Matrix**: Runs `pytest` across Python 3.10–3.14 on both Ubuntu and Windows [.github/workflows/shared.yml:56-69]().

### Testing and Coverage
Tests require 100% branch coverage, enforced by `coverage[toml]` and `strict-no-cover` [AGENTS.md:82-84]().

"CI Testing Data Flow"
```mermaid
graph LR
    subgraph "CI Environment"
        UV_SYNC["uv sync --frozen"]
        COV_RUN["coverage run -m pytest"]
        COV_COMBINE["coverage combine"]
        STRICT_CHECK["strict-no-cover"]
    end

    subgraph "Artifacts"
        PYTEST_RESULTS["Pytest Output"]
        COV_DATA[".coverage"]
        REPORT["Coverage Report"]
    end

    UV_SYNC --> COV_RUN
    COV_RUN --> PYTEST_RESULTS
    COV_RUN --> COV_DATA
    COV_DATA --> COV_COMBINE
    COV_COMBINE --> REPORT
    REPORT --> STRICT_CHECK
```

**Sources:** [.github/workflows/shared.yml:1-111](), [AGENTS.md:50-106](), [RELEASE.md:42-44]()

---

# Page: Testing Guidelines

# Testing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/conformance/client.py](.github/actions/conformance/client.py)
- [.github/actions/conformance/expected-failures.2026-07-28.yml](.github/actions/conformance/expected-failures.2026-07-28.yml)
- [.github/actions/conformance/expected-failures.yml](.github/actions/conformance/expected-failures.yml)
- [.github/actions/conformance/run-server.sh](.github/actions/conformance/run-server.sh)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [tests/interaction/README.md](tests/interaction/README.md)
- [tests/interaction/_connect.py](tests/interaction/_connect.py)
- [tests/interaction/_requirements.py](tests/interaction/_requirements.py)
- [tests/interaction/conftest.py](tests/interaction/conftest.py)
- [tests/interaction/lowlevel/test_cancellation.py](tests/interaction/lowlevel/test_cancellation.py)
- [tests/interaction/test_coverage.py](tests/interaction/test_coverage.py)

</details>



This document describes the testing framework, practices, and requirements for the MCP Python SDK. It covers the interaction-model test suite, async testing patterns, 100% coverage requirements, and the conformance test harness for protocol compliance.

## Testing Framework Overview

The MCP Python SDK uses a comprehensive testing stack designed for async code and high protocol fidelity.

### Testing Infrastructure
| Component | Implementation | Role |
|-----------|----------------|------|
| **Test Runner** | `pytest` | Primary execution environment. |
| **Async Support** | `anyio` | Cross-backend async support for `asyncio`. |
| **Snapshots** | `inline-snapshot` | Validating complex JSON-RPC responses and wire output. |
| **Coverage** | `coverage.py` | Enforcing 100% line/branch coverage via `scripts/test`. |
| **Conformance** | `@modelcontextprotocol/conformance` | NPM-based harness for cross-SDK protocol compliance. |

**Sources**: [tests/interaction/README.md:9-14](), [tests/interaction/lowlevel/test_cancellation.py:10-13](), [scripts/test:5-11]()

## Interaction-Model Test Suite

The interaction-model suite (located in `tests/interaction/`) enumerates every user-facing behavior the SDK must satisfy. It is designed to pin observable behavior—every request type, notification, and error plane—through the public API.

### Ground Rules
- **Public API Only**: Tests drive a `Client` connected to a `Server` or `MCPServer`. They do not reach into session internals [tests/interaction/README.md:18-21]().
- **No Sleeps**: Concurrency is coordinated with `anyio.Event`. Every wait is bounded by `anyio.fail_after(5)` [tests/interaction/README.md:29-32]().
- **Deterministic Quiescence**: Tests use `anyio.wait_all_tasks_blocked()` to let in-flight deliveries settle [tests/interaction/README.md:31-33]().

### The Transport Matrix
The suite uses a `connect` fixture to run transport-agnostic tests across a matrix of transports and protocol versions [tests/interaction/conftest.py:38-44]().

**Transport-Protocol Interaction Matrix**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Verify tool call works on all transports'"]
    end

    subgraph "Code Entity Space"
        TEST["test_function(connect)"]
        FACTORY["_FACTORIES"]
        VER["SPEC_VERSIONS"]
        
        TEST -- "parametrized by" --> FACTORY
        TEST -- "parametrized by" --> VER
        
        FACTORY --> MEM["in-memory"]
        FACTORY --> SSE["sse"]
        FACTORY --> HTTP["streamable-http"]
        FACTORY --> HTTP_S["streamable-http-stateless"]
        
        VER --> V25["2025-11-25"]
        VER --> V26["2026-07-28"]
    end

    REQ -.-> TEST
```

**Sources**: [tests/interaction/conftest.py:30-35](), [tests/interaction/_requirements.py:47-48](), [tests/interaction/README.md:58-66]()

## Requirements & Coverage Enforcement

The SDK uses a "Requirements Manifest" in `tests/interaction/_requirements.py` to map behaviors to specification sections or SDK guarantees [tests/interaction/_requirements.py:1-8]().

### The Manifest Contract
`tests/interaction/test_coverage.py` enforces a two-way contract:
1. Every non-deferred requirement must have at least one test [tests/interaction/test_coverage.py:71-76]().
2. Every test must carry at least one `@requirement("<id>")` decorator [tests/interaction/test_coverage.py:86-97]().

### Requirement Example
[tests/interaction/_requirements.py:84-87]()
```python
"tools:call:content:text": Requirement(
    source=f"{SPEC_BASE_URL}/server/tools#text-content",
    behavior="tools/call delivers arguments to the tool handler and returns its text content.",
)
```

**Sources**: [tests/interaction/_requirements.py:138-152](), [tests/interaction/test_coverage.py:1-8]()

## Async Testing Patterns

All async tests are marked with `pytest.mark.anyio` and follow strict cancellation and timeout patterns.

### Cancellation Interactions
Tests for cancellation script `CancelledNotification` objects manually to verify that handlers are interrupted and resources are cleaned up.

[tests/interaction/lowlevel/test_cancellation.py:46-67]()
```python
@requirement("protocol:cancel:in-flight")
async def test_cancellation_stops_in_flight_handler(connect: Connect) -> None:
    started = anyio.Event()
    handler_cancelled = anyio.Event()
    
    async def call_tool(ctx: ServerRequestContext, params: types.CallToolRequestParams):
        started.set()
        try:
            await anyio.Event().wait()
        except anyio.get_cancelled_exc_class():
            handler_cancelled.set()
            raise
```

**Sources**: [tests/interaction/lowlevel/test_cancellation.py:1-8](), [tests/interaction/README.md:29-33]()

## Conformance Test Harness

The SDK integrates with the official MCP Conformance Harness to ensure protocol compliance across different implementations.

### Conformance Workflow
The harness runs against a live server (usually `mcp-everything-server`) and a specialized conformance client (`.github/actions/conformance/client.py`) [github/actions/conformance/run-server.sh:19-21]().

**Conformance Testing Architecture**
```mermaid
graph LR
    subgraph "External Harness"
        HARNESS["@modelcontextprotocol/conformance"]
    end

    subgraph "Python SDK Entities"
        CLIENT_PY[".github/actions/conformance/client.py"]
        EV_SERVER["mcp-everything-server"]
        SDK_CLIENT["mcp.client.Client"]
        SDK_SERVER["mcp.server.Server"]
    end

    HARNESS -- "CLI / Env Vars" --> CLIENT_PY
    CLIENT_PY -- "JSON-RPC" --> SDK_CLIENT
    SDK_CLIENT -- "Transport" --> SDK_SERVER
    SDK_SERVER --> EV_SERVER
    HARNESS -- "Validation" --> EV_SERVER
```

### Burn-down Mechanism
Known failures are tracked in `expected-failures.yml`. As features are implemented, these entries are removed. The CI fails if a test passes that is marked as a "known failure" (stale entry) [github/actions/conformance/expected-failures.yml:9-11]().

**Sources**: [.github/workflows/conformance.yml:64-99](), [.github/actions/conformance/expected-failures.yml:1-11](), [.github/actions/conformance/client.py:1-30]()

## Coverage Requirements

The SDK enforces **100% code coverage**, including branch coverage.

### Coverage Workflow
The `scripts/test` script handles the full lifecycle:
1. `coverage erase`: Clears previous data.
2. `pytest -n auto`: Runs tests in parallel.
3. `coverage combine`: Merges parallel results.
4. `coverage report`: Enforces the 100% threshold.

**Sources**: [scripts/test:5-11](), [tests/interaction/README.md:5-7]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/conformance/client.py](.github/actions/conformance/client.py)
- [.github/actions/conformance/expected-failures.2026-07-28.yml](.github/actions/conformance/expected-failures.2026-07-28.yml)
- [.github/actions/conformance/expected-failures.yml](.github/actions/conformance/expected-failures.yml)
- [.github/actions/conformance/run-server.sh](.github/actions/conformance/run-server.sh)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the MCP Python SDK. It covers the GitHub Actions workflows, automated testing strategy, protocol conformance validation, publishing process, and the burn-down mechanism for tracking protocol implementation gaps.

## Workflow Architecture

The CI/CD pipeline is built on GitHub Actions with a reusable workflow pattern. All workflows use pinned action versions with SHA hashes for security.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>opened, synchronize"]
        PUSH["Push<br/>main, v1.x, tags"]
        RELEASE["Release<br/>published"]
        SCHEDULE["Weekly Schedule<br/>Thursday 8:00 UTC"]
        COMMENT["Issue/PR Comment<br/>@claude mentions"]
    end
    
    subgraph "Core Quality Workflows"
        MAIN["main.yml<br/>CI Entry Point"]
        SHARED["shared.yml<br/>Reusable Checks"]
        CONF["conformance.yml<br/>MCP Protocol Validation"]
        ZIZMOR["zizmor.yml<br/>GHA Security Audit"]
        
        MAIN --> SHARED
    end
    
    subgraph "Publishing & Deployment"
        PUBLISH["publish-pypi.yml<br/>PyPI Release"]
        DOCS["deploy-docs.yml<br/>GitHub Pages"]
        
        PUBLISH --> SHARED
    end
    
    subgraph "Maintenance & AI"
        LOCKFILE["weekly-lockfile-update.yml<br/>uv lock --upgrade"]
        COMMENT_WF["comment-on-release.yml<br/>PR notification"]
        CLAUDE["claude.yml<br/>Interactive assistant"]
    end
    
    PR --> MAIN
    PUSH --> MAIN
    PUSH --> DOCS
    PR --> CONF
    PR --> ZIZMOR
    RELEASE --> PUBLISH
    RELEASE --> COMMENT_WF
    SCHEDULE --> LOCKFILE
    COMMENT --> CLAUDE
```

**Diagram: CI/CD Workflow Structure**

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/publish-pypi.yml:1-14](), [.github/workflows/conformance.yml:1-8]()

## Protocol Conformance Validation

The `conformance.yml` workflow ensures the SDK adheres to the Model Context Protocol specification by running both server and client conformance suites against a pinned version of the `@modelcontextprotocol/conformance` harness [.github/workflows/conformance.yml:1-35]().

### Server Conformance
The `server-conformance` job tests the `mcp-everything-server` reference implementation [.github/workflows/conformance.yml:37-63](). It uses `run-server.sh` to spin up the server on a local port and execute `npx @modelcontextprotocol/conformance server` [.github/actions/conformance/run-server.sh:1-51]().

### Client Conformance
The `client-conformance` job uses a specialized Python script, `client.py`, which acts as a unified conformance client [.github/workflows/conformance.yml:109-148](). This script implements specific scenario handlers for testing various protocol features like `sse-retry`, `auth/client-credentials-jwt`, and `elicitation` [.github/actions/conformance/client.py:16-30]().

```mermaid
graph TB
    subgraph "Conformance Runner"
        HARNESS["@modelcontextprotocol/conformance<br/>(Node.js)"]
    end

    subgraph "Python SDK Components"
        EVERYTHING["mcp-everything-server<br/>(Reference Server)"]
        CLIENT_WRAPPER["client.py<br/>(Conformance Client)"]
        SDK_CLIENT["mcp.client.client.Client"]
    end

    HARNESS -- "HTTP/JSON-RPC" --> EVERYTHING
    CLIENT_WRAPPER -- "Uses" --> SDK_CLIENT
    HARNESS -- "Spawns" --> CLIENT_WRAPPER
```

**Diagram: Conformance Testing Data Flow**

Sources: [.github/workflows/conformance.yml:37-150](), [.github/actions/conformance/client.py:1-56](), [.github/actions/conformance/run-server.sh:1-51]()

### Burn-down Mechanism (Expected Failures)
The SDK uses a "burn-down" mechanism to track known protocol gaps. CI exits with status 0 if only these pre-defined scenarios fail, but fails if an unexpected failure occurs or if a listed failure starts passing (stale entry) [.github/actions/conformance/expected-failures.yml:1-11]().

*   **`expected-failures.yml`**: Tracks failures for the active protocol version (2025-11-25) and extension scenarios like `SEP-2663` (tasks) [.github/actions/conformance/expected-failures.yml:13-52]().
*   **`expected-failures.2026-07-28.yml`**: Tracks failures for the forward-looking protocol version [.github/actions/conformance/expected-failures.2026-07-28.yml:1-11]().

Sources: [.github/actions/conformance/expected-failures.yml:1-52](), [.github/actions/conformance/expected-failures.2026-07-28.yml:1-26]()

## Publishing Pipeline

The `publish-pypi.yml` workflow orchestrates the release process when a GitHub release is published [.github/workflows/publish-pypi.yml:1-5]().

### Build and Publish Flow
1.  **Checks**: Triggers the `shared.yml` workflow (reusable quality checks) [.github/workflows/publish-pypi.yml:40-41]().
2.  **Build**: Installs `uv` and runs `uv build` for both the core `mcp` package and the `mcp-types` package [.github/workflows/publish-pypi.yml:20-33]().
3.  **Upload**: Publishes the distributions to PyPI using Trusted Publishing (OIDC). This requires the `id-token: write` permission [.github/workflows/publish-pypi.yml:43-65]().

```mermaid
graph LR
    RELEASE["Release Published"]
    BUILD["uv build --package mcp<br/>uv build --package mcp-types"]
    ARTIFACT["Upload release-dists"]
    PYPI["pypi-publish job<br/>(Trusted Publishing)"]

    RELEASE --> BUILD --> ARTIFACT --> PYPI
```

**Diagram: Release Publishing Flow**

Sources: [.github/workflows/publish-pypi.yml:1-65]()

## Security and Analysis

### GitHub Actions Security
The `zizmor.yml` workflow performs static analysis on the GitHub Actions YAML files to detect security vulnerabilities, such as insecure use of secrets or overly broad permissions [.github/workflows/zizmor.yml:1-26]().

### AI Assistance (Claude Code)
The `claude.yml` workflow integrates the `claude-code-action` to provide interactive assistance within GitHub issues and pull requests [.github/workflows/claude.yml:1-13](). It is granted `actions: read` permissions so it can analyze CI results to help debug failures [.github/workflows/claude.yml:27, 41-43]().

Sources: [.github/workflows/zizmor.yml:1-26](), [.github/workflows/claude.yml:1-43]()

---

# Page: Migration & API Changes

# Migration & API Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers breaking changes between major versions of the MCP Python SDK and provides migration guidance for upgrading existing code. Each section describes what changed, why it changed, and how to update your code.

For information about specific SDK features and their current APIs, see the relevant feature pages: [FastMCP / MCPServer Framework](#2), [Client Framework](#3), [Transport Layer](#4), [Protocol & Types System](#5), and [Low-Level Server API](#6).

## High-Level Migration Strategy

Version 2 of the MCP Python SDK is a major rework to support the [2026-07-28 MCP specification](https://modelcontextprotocol.io/specification/latest) and resolve architectural debt.

For a detailed step-by-step walkthrough of all breaking changes, see **[v1 to v2 Migration Guide](#11.1)**.
For a catalog of deprecated APIs and their modern alternatives, see **[Deprecated Patterns & Replacements](#11.2)**.

### Quick Migration Checklist
1. **Dependency Floors:** v2 raises minimum versions for `anyio` (>=4.9), `pydantic` (>=2.12), and `sse-starlette` (>=3.0.0). It adds `mcp-types` and `httpx2` as new requirements.
2. **Package Structure:** `mcp.types` has moved to the standalone `mcp-types` package.
3. **Renames:** `FastMCP` is now `MCPServer`. `McpError` is now `MCPError`.
4. **Snake Case:** All protocol fields have transitioned from `camelCase` to `snake_case` for Python attribute access.

**Sources:** [docs/migration.md:1-27](), [docs/migration.md:57-73](), [README.md:16-21]()

## Key Breaking Changes in v2.0

### Transport Layer Changes

#### streamable_http_client Configuration
The `streamablehttp_client` function has been removed in favor of `streamable_http_client`. Configuration now happens via a required `httpx.AsyncClient` instance rather than individual parameters.

**Migration:** Move `headers`, `timeout`, and `auth` to the `httpx.AsyncClient` constructor.

**Sources:** [docs/migration.md:465-498](), [docs/migration.md:500-519]()

```mermaid
graph TB
    subgraph "v1_API_Pattern" ["v1 API Pattern"]
        V1_FUNC["streamablehttp_client()"]
        V1_PARAMS["headers, timeout, sse_read_timeout, auth"]
        V1_RETURN["(read, write, get_session_id)"]
        
        V1_PARAMS --> V1_FUNC
        V1_FUNC --> V1_RETURN
    end
    
    subgraph "v2_API_Pattern" ["v2 API Pattern"]
        V2_HTTP["httpx2.AsyncClient"]
        V2_CONFIG["headers, timeout, auth"]
        V2_FUNC["streamable_http_client()"]
        V2_HTTP_PARAM["http_client param"]
        V2_RETURN["(read, write)"]
        V2_HOOKS["event_hooks for session_id"]
        
        V2_CONFIG --> V2_HTTP
        V2_HTTP --> V2_HTTP_PARAM
        V2_HTTP_PARAM --> V2_FUNC
        V2_FUNC --> V2_RETURN
        V2_HOOKS -.->|optional| V2_HTTP
    end
```

**Diagram: Transport Client API Migration Pattern**

**Sources:** [docs/migration.md:465-542]()

### Type System & Protocol Changes

#### Field Renaming (camelCase to snake_case)
All Pydantic model fields in `mcp_types` now use `snake_case` names for Python attribute access (e.g., `inputSchema` becomes `input_schema`). Serialization still uses `camelCase` via aliases for wire compatibility.

**Sources:** [docs/migration.md:134-170](), [src/mcp/server/lowlevel/server.py:48-48]()

#### Removed Type Aliases
Several aliases were removed to improve type safety:
- `Content` → `ContentBlock`
- `ResourceReference` → `ResourceTemplateReference`
- `Cursor` → `str`

**Sources:** [docs/migration.md:104-127]()

```mermaid
graph LR
    subgraph "v1_Validation_Pattern" ["v1 Validation Pattern"]
        V1_DATA["Raw Dict"]
        V1_ROOT["RootModel Instance"]
        V1_VAL["request.root"]
        V1_TYPE["Actual Request Type"]
        
        V1_DATA -->|".model_validate()"| V1_ROOT
        V1_ROOT -->|".root"| V1_VAL
        V1_VAL --> V1_TYPE
    end
    
    subgraph "v2_Validation_Pattern" ["v2 Validation Pattern"]
        V2_DATA["Raw Dict"]
        V2_ADAPT["TypeAdapter Instance"]
        V2_TYPE["Actual Request Type"]
        
        V2_DATA -->|"adapter.validate_python()"| V2_ADAPT
        V2_ADAPT --> V2_TYPE
    end
```

**Diagram: Union Type Validation Migration**

**Sources:** [docs/migration.md:322-374]()

### Server Architecture Changes

#### MCPServer (formerly FastMCP)
The high-level server now requires explicit `Context` injection for accessing server capabilities like logging or progress. The `get_context()` method has been removed.

**Sources:** [docs/migration.md:204-222](), [docs/migration.md:291-321]()

#### Low-Level Server Registration
The `Server` class has replaced decorator-based handlers (`@server.list_tools()`) with `on_*` constructor parameters. Handlers now receive a unified `(ctx, params)` signature.

**Sources:** [src/mcp/server/lowlevel/server.py:128-233](), [docs/migration.md:556-635]()

```mermaid
graph TB
    subgraph "v1_Handler_Registration" ["v1 Handler Registration"]
        V1_SERVER["Server('name')"]
        V1_DEC1["@server.list_tools()"]
        V1_FUNC1["def handle() -> list[Tool]"]
        
        V1_SERVER --> V1_DEC1
        V1_DEC1 --> V1_FUNC1
    end
    
    subgraph "v2_Handler_Registration" ["v2 Handler Registration"]
        V2_FUNC1["async def handle_list_tools(ctx, params) -> ListToolsResult"]
        V2_SERVER["Server('name', on_list_tools=handle_list_tools)"]
        
        V2_FUNC1 --> V2_SERVER
    end
```

**Diagram: Low-Level Server Handler Registration Migration**

**Sources:** [docs/migration.md:556-635]()

## Deprecated Patterns

### SEP-2577: Server-to-Client Capability Deprecation
The following methods are deprecated and will be removed in a future release as part of the transition to client-driven protocol patterns:
- `roots/list` (Server-initiated sampling)
- `sampling/createMessage`
- `logging/setLevel`

For recommended alternatives and rationale, see **[Deprecated Patterns & Replacements](#11.2)**.

**Sources:** [docs/migration.md:688-745](), [src/mcp/server/connection.py:46-46]()

---

# Page: v1 to v2 Migration Guide

# v1 to v2 Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This guide documents the breaking changes introduced in version 2 of the MCP Python SDK. Version 2 focuses on supporting the **2026-07-28 MCP specification**, improving API consistency, and providing better type safety through snake_case field naming and refined transport interfaces [README.md:16-21]().

## MCPServer (formerly FastMCP)

The high-level framework for building servers has been renamed and its initialization has been simplified.

### 1. `FastMCP` renamed to `MCPServer`
The `FastMCP` class has been renamed to `MCPServer`. The old import path `mcp.server.fastmcp` is removed; use `mcp.server.MCPServer` [docs/migration.md:15]().

### 2. Constructor Signature Changes
Transport-specific parameters (like `port` for SSE) have been moved from the constructor to the `.run()` or `.run_app()` methods [docs/migration.md:22]().

**Migration Example:**
[docs/migration.md:22-24]()

### 3. Sync Handlers and Worker Threads
Synchronous handler functions (defined with `def` instead of `async def`) now run on a worker thread to avoid blocking the event loop [docs/migration.md:23]().

## Low-level Server Changes

### 1. Constructor-based Handlers
The low-level `Server` class has replaced decorator-based registration (`@server.list_tools()`) with constructor keyword arguments (`on_list_tools=...`) [docs/migration.md:24](), [src/mcp/server/lowlevel/server.py:16-20]().

### 2. Automatic Wrapping Removed
The SDK no longer automatically wraps bare lists or dicts returned from low-level handlers. Handlers must now return the explicit result type (e.g., `ListToolsResult`) [docs/migration.md:25]().

### 3. Tool Exceptions
Exceptions raised in tool handlers no longer automatically become `is_error: True` results. They now surface as JSON-RPC errors unless explicitly handled [docs/migration.md:26]().

## Streamable HTTP Client Changes

The `streamable_http_client` has been refactored to delegate HTTP lifecycle management to the caller, requiring an external `httpx2.AsyncClient` [docs/migration.md:72]().

### 1. Removal of `streamablehttp_client` Alias
The deprecated `streamablehttp_client` (all lowercase) function has been removed. You must now use `streamable_http_client` [docs/migration.md:20]().

### 2. Manual `httpx` Management
In v2, the transport managed an internal HTTP client. In v2, you must provide an `httpx2.AsyncClient` instance. This change removes the `headers`, `timeout`, and `auth` parameters from the function itself [docs/migration.md:70-72]().

**HTTP Transport Lifecycle**
```mermaid
graph TD
    subgraph ["Application Space"]
        AC["httpx2.AsyncClient"]
        SHC["streamable_http_client"]
    end

    subgraph ["Code Entity Space"]
        RS["read_stream (ReadStream)"]
        WS["write_stream (WriteStream)"]
    end

    AC -->|"passed to"| SHC
    SHC -->|"returns"| RS
    SHC -->|"returns"| WS
    RS -.->|"used by"| CS["ClientSession"]
    WS -.->|"used by"| CS
```
Sources: [docs/migration.md:20](), [src/mcp/server/lowlevel/server.py:74](), [src/mcp/server/runner.py:64]()

---

## Type System & Field Naming

### 1. `mcp.types` moved to `mcp-types`
The protocol types have been moved to a standalone `mcp-types` package. Import from `mcp_types` instead of `mcp.types` [docs/migration.md:17]().

### 2. CamelCase to snake_case
All Pydantic model fields have been renamed from `camelCase` to `snake_case` for Python attribute access [docs/migration.md:16]().

| v1 (camelCase) | v2 (snake_case) | Source |
|----------------|-----------------|--------|
| `isError` | `is_error` | [docs/migration.md:16]() |
| `inputSchema` | `input_schema` | [docs/migration.md:16]() |
| `nextCursor` | `next_cursor` | [docs/migration.md:16]() |

### 3. Removed Type Aliases
| Removed | Replacement | Source |
|---------|-------------|--------|
| `Content` | `ContentBlock` | [docs/migration.md:114]() |
| `McpError` | `MCPError` | [docs/migration.md:18]() |

**Entity Mapping: Type System**
```mermaid
graph LR
    subgraph ["Natural Language Concepts"]
        T["Tool"]
        RB["Resource Block"]
        P["Pagination"]
    end

    subgraph ["Code Entity Space (mcp_types)"]
        TC["Tool (class)"]
        CBC["ContentBlock (union)"]
        PRP["PaginatedRequestParams (class)"]
    end

    T --> TC
    RB --> CBC
    P --> PRP

    TC -->|"has field"| IS["input_schema"]
    PRP -->|"has field"| CR["cursor (str)"]
```
Sources: [src/mcp/server/runner.py:26-47](), [tests/server/test_runner.py:21-47](), [docs/migration.md:16-18]()

---

## Client API Refinements

### 1. `Client` defaults to `mode='auto'`
The high-level `Client` now defaults to `mode='auto'`, which attempts a `server/discover` request (2026 spec) before falling back to a legacy `initialize` handshake [docs/migration.md:21]().

### 2. Pagination Changes
The `cursor` parameter has been removed from the direct signatures of `list_resources()`, `list_tools()`, and `list_prompts()`. Pagination must now be handled via the `params` argument using `PaginatedRequestParams` [docs/migration.md:197-205]().

## Deprecations (SEP-2577)

The following features are deprecated in v2 and will be removed in a future release [docs/migration.md:27]():
- **Roots**: Use server-side configuration instead.
- **Sampling**: LLMs should handle orchestration.
- **Logging**: Use standard OpenTelemetry/structured logging.
- **Client-to-Server Progress**: Progress is now server-to-client only.

Sources: [docs/migration.md:1-73](), [src/mcp/server/lowlevel/server.py:1-180](), [README.md:1-50]()

---

# Page: Deprecated Patterns & Replacements

# Deprecated Patterns & Replacements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/handlers/subscriptions.md](docs/handlers/subscriptions.md)
- [docs/migration.md](docs/migration.md)
- [docs/whats-new.md](docs/whats-new.md)
- [docs_src/subscriptions/tutorial001.py](docs_src/subscriptions/tutorial001.py)
- [docs_src/subscriptions/tutorial002.py](docs_src/subscriptions/tutorial002.py)
- [examples/stories/subscriptions/README.md](examples/stories/subscriptions/README.md)
- [examples/stories/subscriptions/client.py](examples/stories/subscriptions/client.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [src/mcp/server/subscriptions.py](src/mcp/server/subscriptions.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_subscriptions.py](tests/docs_src/test_subscriptions.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page catalogs deprecated APIs, their recommended replacements, and the rationale behind these changes in the MCP Python SDK. These updates primarily occurred during the transition from v1 to v2 to improve type safety, align with the Model Context Protocol specification (including SEP-2577), and provide a more ergonomic developer experience.

## FastMCP to MCPServer Rename

The high-level, decorator-based server API previously known as `FastMCP` has been renamed to `MCPServer` [docs/migration.md:15-15](). This change clarifies the framework's purpose as a dedicated implementation of the Model Context Protocol server. The internal module `mcp.server.fastmcp` has similarly moved to `mcp.server.mcpserver` [docs/whats-new.md:27-28]().

### Transitioning to MCPServer
The `MCPServer` class provides the same ergonomic interface for defining tools, resources, and prompts using decorators [src/mcp/server/mcpserver/server.py:130-152]().

| Feature | Deprecated Pattern | Replacement Pattern |
|---------|--------------------|---------------------|
| Class Name | `FastMCP` | `MCPServer` |
| Initialization | `FastMCP("my-server")` | `MCPServer("my-server")` |
| Context Access | `get_context()` | Declare `ctx: Context` parameter [docs/whats-new.md:27-28]() |
| Exception | `FastMCPError` | `MCPServerError` [docs/whats-new.md:27-28]() |

**Sources:**
- [docs/migration.md:15-15]()
- [docs/whats-new.md:17-28]()
- [src/mcp/server/mcpserver/server.py:1-152]()

## SEP-2577: Roots, Sampling, and Logging Deprecations

Under the 2026-07-28 protocol era (SEP-2577), server-initiated requests are removed. This affects how servers request roots, sampling, and set logging levels.

### Deprecated Methods
The following methods on `ServerSession` and `Connection` are now deprecated and will raise `MCPDeprecationWarning` [src/mcp/server/connection.py:46-49]().

| Deprecated Method | Rationale | Modern Alternative |
|-------------------|-----------|--------------------|
| `list_roots()` | Servers can no longer initiate requests. | Return `InputRequiredResult` from a tool [docs/migration.md:42-43](). |
| `create_message()` | Sampling requests from server to client are deprecated. | Use `InputRequiredResult` or the `Resolve` system [docs/whats-new.md:29-31](). |
| `set_logging_level()` | Client-to-server logging configuration is legacy. | Handled via initialization or transport-specific config. |

### Modern Elicitation Data Flow
Instead of a server "pinging" the client mid-request, the server returns a result indicating that more input is required.

**Server-to-Client Elicitation Flow (2026 Era)**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "MCPServer"
    C->>S: call_tool("process_data", {...})
    Note over S: Needs user confirmation
    S-->>C: InputRequiredResult(requestId="req-1", ...)
    C->>S: call_tool("process_data", {..., _meta: {requestId: "req-1"}})
    Note over S: Completes with confirmation
    S-->>C: CallToolResult(...)
```

**Sources:**
- [docs/migration.md:27-27]()
- [src/mcp/server/connection.py:41-50]()
- [docs/whats-new.md:29-38]()

## Protocol & Transport Removals

### Ping Removal
The explicit `send_ping()` method on `Client` is deprecated [tests/client/test_client.py:144-147](). While the protocol still supports a JSON-RPC `ping` method for connection keep-alive, it is now largely handled internally by transports.

### Client-to-Server Progress Removal
In previous versions, clients could report progress to servers. This directionality has been removed; progress reporting is now strictly server-to-client via `notifications/progress` [docs/migration.md:42-43]().

### Streamable HTTP Client Changes
The `streamablehttp_client` function has been removed in favor of `streamable_http_client` [docs/migration.md:20-20](). The new implementation requires an explicit `httpx2.AsyncClient` [docs/migration.md:70-72]().

**Sources:**
- [docs/migration.md:20-20]()
- [docs/migration.md:70-72]()
- [tests/client/test_client.py:144-147]()

## Low-level Server Handler Registration

The low-level `Server` class no longer uses decorators (e.g., `@server.list_tools()`) for handler registration. Instead, handlers must be passed to the constructor or added via `add_request_handler` [docs/migration.md:24-24]().

### Implementation Comparison
**Deprecated (v1):**
```python
server = Server("my-server")
@server.list_tools()
async def handle_list(ctx, params): ...
```

**Replacement (v2):**
```python
server = Server(
    "my-server",
    on_list_tools=handle_list
)
```

**Code Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        H["Request Handler"]
        N["Notification Handler"]
    end

    subgraph "Code Entity Space"
        S["Server class"]
        HE["HandlerEntry"]
        SRC["ServerRequestContext"]
        
        S -- "uses" --> HE
        HE -- "wraps" --> H
        HE -- "wraps" --> N
        H -- "receives" --> SRC
    end
    
    style S stroke-width:2px
    style SRC stroke-width:2px
```

**Sources:**
- [src/mcp/server/lowlevel/server.py:82-105]()
- [src/mcp/server/lowlevel/server.py:128-155]()
- [docs/migration.md:24-25]()

## Type System & Schema Updates

The SDK has transitioned from `camelCase` to `snake_case` for Python attribute access [docs/migration.md:16-16]().

| Deprecated Field | Replacement | Rationale |
|------------------|-------------|-----------|
| `inputSchema` | `input_schema` | PEP 8 compliance [docs/migration.md:16]() |
| `isError` | `is_error` | PEP 8 compliance [docs/migration.md:26]() |
| `Content` | `ContentBlock` | Clarity [docs/whats-new.md:84-88]() |
| `McpError` | `MCPError` | Naming consistency [docs/migration.md:18]() |

**Sources:**
- [docs/migration.md:16-26]()
- [docs/whats-new.md:84-103]()

---

# Page: Glossary

# Glossary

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
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/docs/build_config.py](scripts/docs/build_config.py)
- [src/mcp/client/auth/oauth2.py](src/mcp/client/auth/oauth2.py)
- [src/mcp/client/auth/utils.py](src/mcp/client/auth/utils.py)
- [src/mcp/client/streamable_http.py](src/mcp/client/streamable_http.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [src/mcp/server/streamable_http.py](src/mcp/server/streamable_http.py)
- [src/mcp/shared/auth.py](src/mcp/shared/auth.py)
- [tests/client/test_auth.py](tests/client/test_auth.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/shared/test_streamable_http.py](tests/shared/test_streamable_http.py)
- [tests/test_examples.py](tests/test_examples.py)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and architectural components specific to the MCP Python SDK. It bridges high-level protocol definitions with specific implementation details found in the v2 codebase.

## Core Protocol Concepts

### Server
An application that provides context, tools, or resources to a client. In the Python SDK, servers can be implemented using the high-level `MCPServer` (formerly `FastMCP`) or the low-level `Server` class [src/mcp/server/lowlevel/server.py:128-187](). The `Server` class dispatches incoming requests and notifications to registered handler callables [src/mcp/server/lowlevel/server.py:33-35]().

### Client
An application that connects to one or more MCP servers to consume their capabilities. The high-level `Client` class manages transport and session lifecycles [src/mcp/client/session.py:101-124]().

### Transport
The mechanism for moving JSON-RPC messages between client and server. v2 supports three primary transports:
*   **Stdio**: Local process communication via standard input/output.
*   **SSE**: Server-Sent Events for web-based streaming.
*   **Streamable HTTP**: The recommended production transport featuring session management, resumability via `EventStore`, and modern cancellation support [src/mcp/server/streamable_http.py:142-182]().

---

## Technical Terms & Jargon

### Handshake / Initialization
The process of negotiating protocol versions and exchanging capabilities. This begins with an `initialize` request and concludes with a `notifications/initialized` notification [src/mcp/client/streamable_http.py:133-140](). v2 introduces `mode='auto'` to automatically negotiate between legacy and modern protocol eras [docs/migration.md:21-21]().

### RequestResponder
A context manager used by the session to manage the lifecycle of an incoming request. It ensures that a response is sent and handles cancellation logic [src/mcp/shared/session.py:60-76]().

### Context (ServerRequestContext)
A container passed to server handlers providing access to session-specific metadata, logging, progress reporting, and elicitation. It bridges the protocol layer to user-defined functions [src/mcp/server/lowlevel/server.py:64-64]().

### Elicitation
A mechanism allowing a server to request additional information or interaction from the user via the client during a long-running task. This is often implemented via `InputRequiredResult` [src/mcp/server/lowlevel/server.py:153-153]().

### Event Store
An interface used by `StreamableHTTP` to provide resumability. It stores outgoing messages so they can be replayed if a client disconnects and reconnects using a `last-event-id` [src/mcp/server/streamable_http.py:108-140]().

---

## Code Entity Space Mapping

The following diagrams bridge protocol concepts to their specific implementations in the v2 codebase.

### Protocol Message Flow
This diagram shows how a message flows from a Transport into the Session and finally to a Handler, highlighting the `SessionMessage` wrapper used in v2.

```mermaid
graph TD
    subgraph "Transport Layer"
        T["TransportStreams [src/mcp/client/streamable_http.py]"]
    end

    subgraph "Session Layer"
        BS["BaseSession [src/mcp/shared/session.py]"]
        RR["RequestResponder [src/mcp/shared/session.py]"]
        Router["ResponseRouter [src/mcp/shared/session.py]"]
    end

    subgraph "Logic Layer"
        S["Server [src/mcp/server/lowlevel/server.py]"]
        H["User Handler (e.g. on_call_tool)"]
    end

    T -- "SessionMessage" --> BS
    BS -- "Correlation ID" --> Router
    BS -- "New Request" --> RR
    RR -- "Dispatch" --> S
    S -- "Invoke" --> H
    H -- "Result" --> RR
    RR -- "JSON-RPC Response" --> T
```
**Sources:** [src/mcp/shared/session.py:166-200](), [src/mcp/server/lowlevel/server.py:128-187]()

### OAuth Client Authentication Flow
Mapping of the entities involved in the refactored v2 OAuth client implementation.

```mermaid
graph LR
    subgraph "Client Entities"
        OP["OAuthClientProvider [src/mcp/client/auth/oauth2.py]"]
        OC["OAuthContext [src/mcp/client/auth/oauth2.py]"]
        TS["TokenStorage (Protocol)"]
    end

    subgraph "Protocol Handlers"
        RH["redirect_handler"]
        CH["callback_handler"]
    end

    OP -- "manages" --> OC
    OC -- "persists to" --> TS
    OC -- "triggers" --> RH
    CH -- "returns" --> OP
```
**Sources:** [src/mcp/client/auth/oauth2.py:77-124](), [tests/client/test_auth.py:93-108]()

---

## Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | The core protocol specification [pyproject.toml:1-4](). |
| **SSE** | Server-Sent Events | A standard for real-time server-to-client communication over HTTP [src/mcp/server/streamable_http.py:58-58](). |
| **PKCE** | Proof Key for Code Exchange | An extension to OAuth 2.0 to prevent interception attacks [src/mcp/client/auth/oauth2.py:62-74](). |
| **PRM** | Protected Resource Metadata | Metadata used during OAuth discovery to identify auth servers for a resource [src/mcp/client/auth/oauth2.py:50-50](). |
| **OTEL** | OpenTelemetry | Used for tracing protocol requests and spans; v2 includes `OpenTelemetryMiddleware` [src/mcp/server/lowlevel/server.py:57-57](). |
| **ASGI** | Asynchronous Server Gateway Interface | The standard for Python asynchronous web servers used by `StreamableHTTPASGIApp` [src/mcp/server/lowlevel/server.py:70-70](). |

---

## Implementation Details

### Message Routing
The `ResponseRouter` manages the mapping between JSON-RPC request IDs and the asynchronous futures waiting for their responses. In v2, this is integrated into `BaseSession` [src/mcp/shared/session.py:20-20]().

### Lifespan Management
Servers support a `lifespan` context manager, which allows developers to manage the lifecycle of external resources (like database pools). v2 uses a `LifespanResultT` type variable to provide type safety for the yielded context [src/mcp/server/lowlevel/server.py:80-121]().

### Session Resumability
In `StreamableHTTP`, resumability is achieved by the client providing a `last-event-id` header. The `EventStore` then uses `replay_events_after` to catch the client up on missed notifications [src/mcp/server/streamable_http.py:125-140]().

**Sources:**
*   [src/mcp/server/lowlevel/server.py:128-187]()
*   [src/mcp/shared/session.py:60-165]()
*   [src/mcp/server/streamable_http.py:142-182]()
*   [src/mcp/client/auth/oauth2.py:62-124]()
*   [docs/migration.md:15-27]()