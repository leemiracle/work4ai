<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 9 Deployment & Integration · fetched 2026-11-13 -->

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

