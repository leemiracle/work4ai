<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 3 Configuration & Usage · fetched 2026-11-16 -->

# Configuration & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcpo/__init__.py](src/mcpo/__init__.py)

</details>



This document provides a comprehensive guide to configuring and using MCPO in various deployment scenarios. It covers both operational modes (single server via CLI, multi-server via config file), environment variables, server type configuration, and common usage patterns.

For detailed CLI flag reference, see [Command-Line Interface](#3.1). For configuration file structure and schema, see [Configuration Files](#3.2). For runtime configuration updates, see [Hot Reload System](#3.3). For security-specific configuration (API keys, OAuth, CORS), see [Security](#4).

---

## Operational Modes

MCPO supports two distinct operational modes, selected based on the presence of the `--config` flag:

| Mode | Trigger | Use Case | Configuration Source |
|------|---------|----------|---------------------|
| **Single Server** | No `--config` flag | Development, simple deployments, single MCP server | CLI arguments + `--` separator |
| **Multi Server** | `--config` flag present | Production, multiple MCP servers, centralized config | JSON config file |

### Single Server Mode

In single server mode, the MCP server command is specified directly on the command line after the `--` separator. This mode is configured entirely through CLI flags.

```bash
uvx mcpo --port 8000 --api-key "secret" -- uvx mcp-server-time
```

The `--` separator is mandatory in this mode and parsed at [src/mcpo/__init__.py:82-91](). The command after `--` is captured as `server_command` and passed to the main application.

### Multi Server Mode

In multi server mode, MCPO reads server definitions from a JSON configuration file that follows the [Claude Desktop format](https://modelcontextprotocol.io/quickstart/user).

```bash
mcpo --config /path/to/config.json --port 8000 --api-key "secret"
```

Each server in the config gets its own sub-application mounted at a unique path prefix (e.g., `/memory`, `/time`). See [Configuration Files](#3.2) for detailed config schema.

**Configuration Mode Selection Diagram**

```mermaid
flowchart TD
    Start["mcpo command invoked"]
    CheckConfig{"--config flag<br/>present?"}
    ParseCLI["Parse CLI arguments<br/>src/mcpo/__init__.py:14-78"]
    
    CheckSeparator{"'--' separator<br/>found in sys.argv?"}
    ExtractCommand["Extract server_command<br/>sys.argv after '--'<br/>__init__.py:86-87"]
    
    LoadConfigFile["Read config.json<br/>validate_server_config()"]
    
    CreateApp["Create FastAPI app<br/>run() in main.py"]
    SingleMode["Single server mode<br/>One sub-app mounted"]
    MultiMode["Multi server mode<br/>mount_config_servers()"]
    
    Error1["Error: No '--' separator"]
    Error2["Error: No command after '--'"]
    
    Start --> ParseCLI
    ParseCLI --> CheckConfig
    
    CheckConfig -->|No| CheckSeparator
    CheckSeparator -->|No| Error1
    CheckSeparator -->|Yes| ExtractCommand
    ExtractCommand -->|Empty command| Error2
    ExtractCommand -->|Valid| CreateApp
    CreateApp --> SingleMode
    
    CheckConfig -->|Yes| LoadConfigFile
    LoadConfigFile --> CreateApp
    CreateApp --> MultiMode
```

**Sources:** [src/mcpo/__init__.py:14-156](), [README.md:28-141]()

---

## Environment Variables

MCPO supports three methods for setting environment variables, processed in the following order:

### Environment Variable Processing Pipeline

```mermaid
flowchart LR
    CLI["--env flag<br/>key=value pairs"]
    EnvFile["--env-path flag<br/>Points to .env file"]
    SystemEnv["System environment"]
    
    ParseEnv["Parse --env values<br/>Split on '='<br/>__init__.py:104-107"]
    LoadDotenv["load_dotenv(env_path)<br/>__init__.py:111"]
    MergeDict["Merge into env_dict<br/>__init__.py:112"]
    SetOsEnv["os.environ[key] = value<br/>__init__.py:115-116"]
    
    CLI --> ParseEnv
    EnvFile --> LoadDotenv
    ParseEnv --> SetOsEnv
    LoadDotenv --> MergeDict
    MergeDict --> SetOsEnv
    SystemEnv -.->|"Already available"| SetOsEnv
```

**Sources:** [src/mcpo/__init__.py:103-118]()

### CLI Environment Variables

Individual environment variables can be set via the `--env` flag:

```bash
mcpo --env "API_TOKEN=secret123" --env "DEBUG=true" -- your_command
```

Each `--env` argument is split on the first `=` character at [src/mcpo/__init__.py:106]().

### Environment File Loading

Load variables from a `.env` file using `--env-path`:

```bash
mcpo --env-path /path/to/.env -- your_command
```

The file is loaded using `dotenv.load_dotenv()` at [src/mcpo/__init__.py:111](). Variables from the file are merged with the system environment at [src/mcpo/__init__.py:112]().

### Log Level Configuration

The `--log-level` flag sets the `LOG_LEVEL` environment variable:

```bash
mcpo --log-level DEBUG -- your_command
```

Valid values: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. This is set at [src/mcpo/__init__.py:132-133]().

**Sources:** [src/mcpo/__init__.py:35-41](), [src/mcpo/__init__.py:75-77](), [src/mcpo/__init__.py:103-133]()

---

## Server Types

MCPO supports three MCP server transport protocols. The server type determines how MCPO communicates with the backend MCP server.

| Type | Transport | Use Case | CLI Flag Value |
|------|-----------|----------|----------------|
| **stdio** | Standard input/output | Local process servers (Node.js, Python) | `--server-type stdio` (default) |
| **SSE** | Server-Sent Events over HTTP | Remote HTTP MCP servers | `--server-type sse` |
| **streamable-http** | HTTP with bidirectional streaming | OAuth-protected MCP servers | `--server-type streamable-http` |

### stdio Server Type

Default transport for local MCP servers that communicate via standard input/output. MCPO spawns the command as a child process.

**CLI Usage:**
```bash
mcpo --server-type stdio -- npx @modelcontextprotocol/server-memory
```

**Config File:**
```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    }
  }
}
```

The `type` field is optional and defaults to `stdio` when `command` is present [README.md:111-115]().

### SSE Server Type

For MCP servers exposed via HTTP with Server-Sent Events. The URL is specified after the `--` separator or in the `url` field.

**CLI Usage:**
```bash
mcpo --server-type sse -- http://127.0.0.1:8001/sse
```

**With Custom Headers:**
```bash
mcpo --server-type sse --header '{"Authorization": "Bearer token"}' -- http://127.0.0.1:8001/sse
```

**Config File:**
```json
{
  "mcpServers": {
    "remote": {
      "type": "sse",
      "url": "http://127.0.0.1:8001/sse",
      "headers": {
        "Authorization": "Bearer token"
      }
    }
  }
}
```

### streamable-http Server Type

For MCP servers using bidirectional HTTP streaming, typically with OAuth 2.1 authentication [README.md:143-159]().

**CLI Usage:**
```bash
mcpo --server-type streamable-http -- http://127.0.0.1:8002/mcp
```

**Config File:**
```json
{
  "mcpServers": {
    "oauth_server": {
      "type": "streamable-http",
      "url": "http://127.0.0.1:8002/mcp",
      "oauth": {
        "server_url": "http://127.0.0.1:8002"
      }
    }
  }
}
```

**Server Type Configuration Flow**

```mermaid
flowchart TD
    Input["Server configuration<br/>CLI or config.json"]
    
    CheckType{"Determine type"}
    
    StdioConfig["type: 'stdio'<br/>or command present"]
    SSEConfig["type: 'sse'<br/>url present"]
    StreamConfig["type: 'streamable-http'<br/>url present"]
    
    CreateStdio["Create stdio_client<br/>StdioServerParameters"]
    CreateSSE["Create sse_client<br/>SSEServerParameters"]
    CreateStream["Create streamablehttp_client<br/>StreamableHTTPServerParameters"]
    
    SpawnProcess["Spawn child process<br/>subprocess communication"]
    HTTPConnection["HTTP/SSE connection<br/>to remote URL"]
    OAuthFlow["OAuth 2.1 flow<br/>if oauth config present"]
    
    SessionInit["ClientSession.initialize()"]
    ListTools["session.list_tools()"]
    CreateEndpoints["create_dynamic_endpoints()"]
    
    Input --> CheckType
    
    CheckType -->|"stdio (default)"| StdioConfig
    CheckType -->|"sse"| SSEConfig
    CheckType -->|"streamable-http"| StreamConfig
    
    StdioConfig --> CreateStdio
    SSEConfig --> CreateSSE
    StreamConfig --> CreateStream
    
    CreateStdio --> SpawnProcess
    CreateSSE --> HTTPConnection
    CreateStream --> OAuthFlow
    
    SpawnProcess --> SessionInit
    HTTPConnection --> SessionInit
    OAuthFlow --> SessionInit
    
    SessionInit --> ListTools
    ListTools --> CreateEndpoints
```

**Sources:** [README.md:42-59](), [README.md:121-132](), [src/mcpo/__init__.py:42-44]()

---

## Path and Routing Configuration

MCPO provides several options for controlling URL routing and path structure.

### Root Path (`--root-path`)

Sets the root path for the entire application, useful when MCPO is served behind a reverse proxy:

```bash
mcpo --root-path "/api/mcpo" --port 8000 -- your_command
```

All routes will be served under this prefix: `http://localhost:8000/api/mcpo/tool_name` [README.md:86]().

### Path Prefix (`--path-prefix`)

The `--path-prefix` option controls the URL prefix for dynamically generated endpoints. This is normalized to always start and end with `/` at [src/mcpo/__init__.py:120-129]():

```python
# Normalization logic
if path_prefix is None:
    path_prefix = "/"
if not path_prefix.endswith("/"):
    path_prefix = f"{path_prefix}/"
if not path_prefix.startswith("/"):
    path_prefix = f"/{path_prefix}"
```

### Multi-Server Routing

In multi-server mode, each server gets its own path prefix based on the config key [README.md:137-141]():

Routes:
- `/memory/create_memory`
- `/time/get_current_time`
- `/memory/docs` (OpenAPI docs)
- `/time/docs` (OpenAPI docs)

**Routing Architecture**

```mermaid
graph TB
    Client["HTTP Client<br/>Request"]
    
    MainApp["Main FastAPI App<br/>root_path configuration"]
    
    RootDocs["GET /<br/>Root documentation"]
    
    SubApp1["Sub-App: memory<br/>Mounted at /memory"]
    SubApp2["Sub-App: time<br/>Mounted at /time"]
    
    Routes1["POST /memory/create_memory<br/>POST /memory/recall_memory<br/>GET /memory/docs"]
    Routes2["POST /time/get_current_time<br/>POST /time/get_timezone<br/>GET /time/docs"]
    
    Client --> MainApp
    MainApp --> RootDocs
    MainApp -->|"mount('/memory')"| SubApp1
    MainApp -->|"mount('/time')"| SubApp2
    
    SubApp1 --> Routes1
    SubApp2 --> Routes2
```

**Sources:** [README.md:78-87](), [README.md:136-141](), [src/mcpo/__init__.py:63-129]()

---

## TLS/SSL Configuration

MCPO supports HTTPS via TLS/SSL certificates configured with `--ssl-certfile` and `--ssl-keyfile` flags at [src/mcpo/__init__.py:57-62]():

```bash
mcpo --ssl-certfile /path/to/cert.pem --ssl-keyfile /path/to/key.pem -- your_command
```

**Certificate Paths:**
- `--ssl-certfile`: Path to the SSL certificate file
- `--ssl-keyfile`: Path to the SSL private key file

**Sources:** [src/mcpo/__init__.py:57-62]()

---

## Next Steps

- For complete CLI reference including all flags and options, see [Command-Line Interface](#3.1)
- For detailed config file schema and advanced options, see [Configuration Files](#3.2)
- For runtime configuration updates without restart, see [Hot Reload System](#3.3)
- For security configuration (API keys, OAuth, CORS), see [Security](#4)
- For deployment examples and patterns, see [Deployment](#5)

---

