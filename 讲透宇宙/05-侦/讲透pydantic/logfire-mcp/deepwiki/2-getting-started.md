<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a quick-start guide for setting up and using the logfire-mcp server. It covers the essential steps to get from installation to making your first query, with links to detailed documentation for each topic.

For detailed installation instructions, see [Installation](#2.1). For authentication configuration details, see [Authentication and Configuration](#2.2). For integrating with specific MCP clients, see [MCP Client Integration](#3).

## Prerequisites Overview

Before using logfire-mcp, you need:

| Requirement | Purpose | Details |
|-------------|---------|---------|
| Python 3.11+ | Runtime environment | Required by [pyproject.toml:22]() |
| `uv` package manager | Server execution | Used by `uvx` to run the server |
| Logfire read token | API authentication | Project-specific token from Logfire settings |
| MCP-compatible client | Tool invocation interface | Cursor, Claude Desktop, VS Code, etc. |

The server has three runtime dependencies defined in [pyproject.toml:33]():
- `logfire>=3.7.1` - Pydantic Logfire SDK
- `mcp[cli]>=1.10.0` - Model Context Protocol implementation with CLI support
- `python-dotenv>=1.1.1` - Environment variable management from `.env` files

**Sources:** [pyproject.toml:22-33](), [README.md:36-51]()

## Setup Flow

The following diagram shows the complete setup process from prerequisites to a working server:

```mermaid
graph TB
    Start["User starts setup"]
    
    subgraph "Step 1: Install uv"
        InstallUV["Install uv package manager"]
        VerifyUV["Verify: uv --version"]
    end
    
    subgraph "Step 2: Obtain Token"
        LogfireUI["Visit Logfire project settings"]
        CreateToken["Create read token under<br/>Read Tokens section"]
        CopyToken["Copy token value<br/>(starts with pylf_v1_)"]
    end
    
    subgraph "Step 3: Configure Environment"
        ChooseMethod{"Choose configuration method"}
        EnvVar["Set LOGFIRE_READ_TOKEN<br/>environment variable"]
        EnvFile["Create .env file with<br/>LOGFIRE_READ_TOKEN=..."]
        CLIFlag["Use --read-token flag"]
    end
    
    subgraph "Step 4: Test Server"
        RunServer["uvx logfire-mcp@latest"]
        MainPy["logfire_mcp.__main__.main()"]
        AppFactory["app_factory() creates FastMCP"]
        StdioReady["Server listening on stdio"]
    end
    
    subgraph "Step 5: Configure Client"
        ChooseClient{"Choose MCP client"}
        ConfigFile["Create client config file<br/>(.cursor/mcp.json,<br/>.vscode/mcp.json, etc.)"]
        ClientLaunch["Client launches server<br/>via uvx command"]
    end
    
    Success["Server operational<br/>Tools available to LLM"]
    
    Start --> InstallUV
    InstallUV --> VerifyUV
    VerifyUV --> LogfireUI
    LogfireUI --> CreateToken
    CreateToken --> CopyToken
    CopyToken --> ChooseMethod
    ChooseMethod --> EnvVar
    ChooseMethod --> EnvFile
    ChooseMethod --> CLIFlag
    EnvVar --> RunServer
    EnvFile --> RunServer
    CLIFlag --> RunServer
    RunServer --> MainPy
    MainPy --> AppFactory
    AppFactory --> StdioReady
    StdioReady --> ChooseClient
    ChooseClient --> ConfigFile
    ConfigFile --> ClientLaunch
    ClientLaunch --> Success
```

**Sources:** [README.md:36-95](), [pyproject.toml:35-36]()

## Quick Start

### 1. Install uv

```bash
# Visit https://docs.astral.sh/uv/getting-started/installation/
# For macOS/Linux:
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verify installation:
uv --version
```

If you have an older version, update it:
```bash
uv self update
```

### 2. Obtain Read Token

Navigate to your Logfire project settings:
```
https://logfire.pydantic.dev/-/redirect/latest-project/settings/read-tokens
```

Create a new read token. The token format is `pylf_v1_us_...` or similar. This token is **project-specific**.

### 3. Run the Server

You have three options for providing your token:

**Option A: Environment Variable**
```bash
export LOGFIRE_READ_TOKEN=pylf_v1_us_...
uvx logfire-mcp@latest
```

**Option B: .env File**
Create a `.env` file in your working directory:
```bash
LOGFIRE_READ_TOKEN=pylf_v1_us_...
```
Then run:
```bash
uvx logfire-mcp@latest
```

**Option C: CLI Flag**
```bash
uvx logfire-mcp@latest --read-token=pylf_v1_us_...
```

For self-hosted Logfire instances, also specify `LOGFIRE_BASE_URL` or use `--base-url`:
```bash
uvx logfire-mcp@latest --read-token=YOUR_TOKEN --base-url=https://logfire.my-company.com
```

**Sources:** [README.md:44-94](), [pyproject.toml:35-36]()

## Configuration Components

The following diagram maps the configuration methods to the code that processes them:

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvVar["LOGFIRE_READ_TOKEN<br/>environment variable"]
        EnvFile[".env file"]
        CLIArg["--read-token argument"]
        BaseURL["LOGFIRE_BASE_URL or<br/>--base-url argument"]
    end
    
    subgraph "logfire_mcp.__main__"
        MainFunc["main() function"]
        ArgParser["ArgumentParser"]
        LoadDotenv["load_dotenv()"]
    end
    
    subgraph "logfire_mcp.main"
        AppFactory["app_factory(token, base_url)"]
        Client["AsyncLogfireQueryClient"]
        Headers["headers with Authorization"]
    end
    
    subgraph "Server Initialization"
        FastMCP["FastMCP instance"]
        Lifespan["lifespan context manager"]
        MCPState["MCPState(logfire_client)"]
    end
    
    EnvFile --> LoadDotenv
    LoadDotenv --> EnvVar
    EnvVar --> MainFunc
    CLIArg --> ArgParser
    ArgParser --> MainFunc
    BaseURL --> MainFunc
    
    MainFunc --> AppFactory
    AppFactory --> Client
    Client --> Headers
    
    AppFactory --> FastMCP
    FastMCP --> Lifespan
    Lifespan --> MCPState
    MCPState --> Client
```

The `main()` function in [logfire_mcp/__main__.py]() handles argument parsing and calls `load_dotenv()` from the `python-dotenv` package to load environment variables from `.env` files. The `app_factory()` function in [logfire_mcp/main.py]() creates the `AsyncLogfireQueryClient` with the provided token and optional base URL.

**Sources:** [logfire_mcp/__main__.py](), [logfire_mcp/main.py](), [pyproject.toml:33]()

## Verifying Your Setup

### Test Mode

The server includes a built-in test mode to verify functionality:

```bash
uvx logfire-mcp@latest --test --read-token=YOUR_TOKEN
```

This executes the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant CLI as __main__.main()
    participant Server as Server subprocess
    participant Session as Client session
    participant Tools as Registered tools
    
    User->>CLI: --test flag
    CLI->>Server: Spawn subprocess<br/>with token config
    CLI->>Session: Initialize MCP client session
    CLI->>Session: list_tools() request
    Session->>Server: JSON-RPC call
    Server->>Tools: Query registered tools
    Tools-->>Server: Tool definitions
    Server-->>Session: Tool list response
    Session-->>CLI: Tools available
    CLI->>CLI: Verify tool presence
    CLI->>Session: Close connection
    CLI-->>User: Test results
```

The test verifies that all four tools are registered:
- `find_exceptions_in_file`
- `arbitrary_query`
- `logfire_link`
- `schema_reference`

**Sources:** [logfire_mcp/__main__.py](), [README.md:15-32]()

### Manual Verification

You can also verify the server is working by:

1. **Check server startup**: The server should start without errors when you run `uvx logfire-mcp@latest`
2. **Configure a client**: Set up any MCP client (see [MCP Client Integration](#3))
3. **Test a tool**: Ask your LLM client to invoke `schema_reference` (this tool requires no arguments)

## First Query Example

Once configured with an MCP client, you can test with this simple query:

**Natural Language Prompt:**
```
Get the database schema for Logfire
```

**Tool Invocation (handled by LLM):**
```json
{
  "name": "schema_reference",
  "arguments": {}
}
```

**Server Processing:**

```mermaid
sequenceDiagram
    participant LLM as MCP Client LLM
    participant FastMCP
    participant Tool as schema_reference
    participant Client as AsyncLogfireQueryClient
    participant API as Logfire API<br/>/v1/schemas
    
    LLM->>FastMCP: Invoke schema_reference
    FastMCP->>Tool: Execute tool function
    Tool->>Client: get_schema()
    Client->>API: GET request with<br/>Authorization header
    API-->>Client: Schema JSON response
    Client-->>Tool: Parsed schema data
    Tool->>Tool: Format as TextContent
    Tool-->>FastMCP: Return formatted response
    FastMCP-->>LLM: Schema documentation
```

The response includes the DataFusion database schema with table definitions, column types, and descriptions for querying traces and metrics.

**Sources:** [logfire_mcp/main.py](), [README.md:31-32]()

## Common Configuration Patterns

### Development Setup

For local development with `.env` file:

```bash
# .env file in project root
LOGFIRE_READ_TOKEN=pylf_v1_us_...
# Optional for self-hosted:
# LOGFIRE_BASE_URL=https://logfire.my-company.com
```

MCP client config (e.g., `.cursor/mcp.json`):
```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": ["logfire-mcp@latest"]
    }
  }
}
```

### Production Setup

For production or CI/CD environments, use explicit configuration:

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": [
        "logfire-mcp@latest",
        "--read-token=pylf_v1_us_...",
        "--base-url=https://logfire.production.example.com"
      ]
    }
  }
}
```

### Multiple Projects

To access multiple Logfire projects, configure separate server instances with different tokens:

```json
{
  "mcpServers": {
    "logfire-prod": {
      "command": "uvx",
      "args": ["logfire-mcp@latest", "--read-token=PROD_TOKEN"]
    },
    "logfire-staging": {
      "command": "uvx",
      "args": ["logfire-mcp@latest", "--read-token=STAGING_TOKEN"]
    }
  }
}
```

**Sources:** [README.md:56-94](), [README.md:98-197]()

## Configuration Resolution Order

The server resolves configuration in this priority order (highest to lowest):

| Priority | Source | Example |
|----------|--------|---------|
| 1 | CLI arguments | `--read-token=...` |
| 2 | Environment variables | `LOGFIRE_READ_TOKEN=...` |
| 3 | `.env` file | `LOGFIRE_READ_TOKEN=...` in `.env` |

For base URL configuration:
1. `--base-url` CLI argument
2. `LOGFIRE_BASE_URL` environment variable
3. Default: `https://logfire.pydantic.dev` (implied)

**Sources:** [logfire_mcp/__main__.py](), [pyproject.toml:33]()

## Next Steps

After completing the setup:

1. **Choose your client** - See [MCP Client Integration](#3) for platform-specific configuration
2. **Explore available tools** - See [Available Tools](#5) for detailed tool documentation
3. **Understand the architecture** - See [Architecture](#4) to learn how the system works internally
4. **Run queries** - Try the example interactions from [README.md:199-249]()

The server is now ready to provide your LLM with access to your Logfire telemetry data through the four registered tools.

**Sources:** [README.md:199-263]()

---

